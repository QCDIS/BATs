#!/usr/bin/env python3
"""
edna_biodiversity.py - marine biodiversity from eDNA metabarcoding results (PEMA / pema_edna.py).

Takes the ASV/OTU table with taxonomy that pema_edna.py writes (<crest|rdp>_assignment/tax_assigned_table.tsv,
or any table with sample columns and a Taxonomy column) and turns it into ecological results:

    ASV/OTU x sample reads + Taxonomy
      -> taxonomy parsed into ranks (domain ... species; RDP ranks + bootstrap confidence when available,
         crest4 best-hit identity, NCBI taxids if pema_edna.py mapped them)
      -> community composition: reads and relative abundance per sample at every rank
      -> diversity: alpha (richness, Shannon, Simpson, inverse Simpson, Pielou, Chao1, Good's coverage),
         beta (Bray-Curtis, Jaccard) + PCoA, rarefaction curves; optional rarefaction to an even depth
      -> species presence: detection (presence/absence) table with read / relative-abundance /
         confidence / identity thresholds, per-species detection list
      -> species distribution: Darwin Core occurrence records joined to sample metadata (coordinates, date,
         depth, site), DNA-derived data extension, presence points for SDMs, WoRMS AphiaIDs and MPA Europe SDM
         availability (offline species list), EU protected species flags (offline protected list)
      => tables (TSV/CSV), summary.json, summary.csv, plots (PNG) in the output folder

Parameters: defaults < --config (YAML/JSON) < environment variables EDNA_BIO_<NAME> < command-line options.
Run with --help, or --print-config to see the resolved parameters. No network access is needed.

Usage:
    python edna_biodiversity.py --input results/ --outdir biodiversity
    python edna_biodiversity.py --input results/ --metadata samples.csv --protected-list eu_protected_marine_species.csv \
        --species-list species-details.csv --rarefy min

How to read this file (top to bottom = the order of a run; run() calls the steps, main() handles errors):
    PARAMETERS          OPTIONS table -> CLI flags, EDNA_BIO_* env vars and config keys; resolve/validate_params()
    LOGGING, FILES      log(), step(), small readers/writers
    STEP 1  input       locate_inputs(), read_abundance_table(): the ASV/OTU x sample table + PEMA's side files
    STEP 2  ranks       parse_taxonomy(): each ASV's name at domain ... species (+ RDP confidence, crest4 identity)
    STEP 3  composition reads and % per taxon, sample and rank
    STEP 4  diversity   alpha, beta (Bray-Curtis, Jaccard), PCoA, rarefaction
    STEP 5  lists       offline reference lists (protected species, MPA Europe species with AphiaIDs)
    STEP 6  metadata    sample coordinates, dates, depths, sites
    STEP 7  detection   presence/absence per taxon and sample; Darwin Core occurrence records
    STEP 8  plots       PNG quick-looks
    MAIN                run(): the steps in order + consistency checks + summary.json; main(): exit codes

Data passed between the steps:
    table     dict from read_abundance_table(): ids (ASV/OTU names), samples, counts (one list of reads per ASV,
              in sample order), taxonomy (the Taxonomy text), extra (other columns)
    parsed    list (same order as table['ids']) of dicts: ranks {rank: name}, confidence {rank: RDP bootstrap},
              identity (crest4 best hit %), ncbi_taxid, seed (SHA1 of the sequence), method (how ranks were found)
    comp      {rank: {taxon: {counts, n, lineage, relative}}} from composition()
    det       dict from detections(): taxa {name: reads per sample, ASVs, detected flags, AphiaID, ...}
    p         the resolved parameters; written to <outdir>/parameters_used.json
"""

import argparse
import csv
import datetime as _dt
import json
import math
import os
import re
import sys
import time
from collections import OrderedDict, defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

__version__ = "1.0.0"
ENV_PREFIX = "EDNA_BIO_"
EXIT_OK, EXIT_ERROR, EXIT_OPTION, EXIT_CHECKS = 0, 1, 2, 3

RANKS = ["domain", "kingdom", "phylum", "class", "order", "family", "genus", "species"]
UNASSIGNED = "Unassigned"

# Categorical palette (fixed order, colour-blind checked; see the dataviz reference palette) + neutrals
PALETTE = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
OTHER_COLOR, UNASSIGNED_COLOR, INK, MUTED = "#8c8c8c", "#d0d0d0", "#1f1f1e", "#6b6b66"
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
GRID_COLOR, AXIS_ZERO_COLOR, STEM_COLOR = "#e6e6e3", "#d6d6d2", "#c9c9c4"
MANY_CURVES_COLOR = "#7a9cc6"          # one colour for all rarefaction curves when there are more than len(PALETTE)

# ---------------------------------------------------------------------------------------------
# FIXED SETTINGS: numbers used by the steps below. These are not user options (those are in OPTIONS);
# they are gathered here so that every number in the code has a name.
# ---------------------------------------------------------------------------------------------
PEMA_RDP_CONFIDENCE = 0.8              # pema_edna.py's rdp.confidence, used when parameters_used.json does not give it
RAREFACTION_CURVE_POINTS = 40          # read depths per sample on a rarefaction curve (+ the full depth)
SUMMARY_TOP_PHYLA = 5                  # phyla listed per sample in summary.json
DECIMALS = 6                           # rounding of floats in the output tables and summary.json
CURVE_DECIMALS = 4                     # rounding of expected richness on the rarefaction curves
DELIMITER_SNIFF_CHARS = 4096           # characters read to guess the delimiter of a metadata/table file
LATITUDE_RANGE, LONGITUDE_RANGE = (-90.0, 90.0), (-180.0, 180.0)   # decimal degrees, WGS84

# Numerical tolerances
PCOA_EIGENVALUE_TOL = 1e-10            # eigenvalues below this x the largest one count as 0 (axis left out)
CHECK_PERCENT_TOL = 1e-6               # relative abundances of a sample must sum to 100 % within this
CHECK_DISTANCE_TOL = 1e-12             # distance matrices must be symmetric and within 0..1 within this

# Plots
PLOT_DPI = 150
PLOT_FONT_SIZE = 9
LEGEND_LABEL_MAX_CHARS = 40            # longer taxon names are shortened with '...' in the legend
UPRIGHT_LABELS_MAX_COMPOSITION = 6     # more samples than this: x labels of the composition chart are rotated
UPRIGHT_LABELS_MAX_ALPHA = 4           # ... and of the alpha diversity chart
LABEL_ROTATION = 60                    # degrees
PCOA_LABELS_MAX_SAMPLES = 30           # samples are named on the PCoA plot up to this many
TITLE_FONT_SIZE, PANEL_TITLE_FONT_SIZE, SMALL_FONT_SIZE, ANNOTATION_FONT_SIZE = 10, 9, 8, 7.5
FIGSIZE_PCOA = (5.6, 4.6)              # inches; the composition and alpha charts grow with the number of samples
FIGSIZE_RAREFACTION = (6.4, 4.2)

# Rounding and list lengths in the outputs and messages
DETECTION_PERCENT_DECIMALS = 4         # max_relative_abundance in <rank>_detections.tsv
CONFIDENCE_DECIMALS = 3                # mean_confidence in <rank>_detections.tsv
LOG_MAX_SAMPLES = 10                   # samples named in the log line about the input table
ERROR_MAX_SAMPLES = 5                  # samples named in a metadata error
ERROR_MAX_COLUMNS = 8                  # header columns shown when the Taxonomy column is missing

# ---------------------------------------------------------------------------------------------
# FILE NAMES
# ---------------------------------------------------------------------------------------------
# Input: pema_edna.py's output layout (the same names as in pema_edna.py)
PEMA_ASSIGNMENT_DIRS = {"rdp": "rdp_assignment", "crest": "crest_assignment"}
PEMA_TAX_TABLE_FILE = "tax_assigned_table.tsv"           # ASV/OTU, reads per sample, Taxonomy
PEMA_PARAMS_FILE = "parameters_used.json"
PEMA_RUN_SUMMARY_FILE = "run_summary.json"
PEMA_HASH_TABLE_FILES = ("asvs_contingency_hash.tsv", "otus_contingency_hash.tsv")     # ASV/OTU -> seed hash
PEMA_REPRESENTATIVES_FILES = ("asvs_representatives.fa", "otus_representatives.fa")
PEMA_RDP_ASSIGNMENTS_FILE = "rdp_assignments.txt"        # RDP ranks + bootstrap confidences
PEMA_CREST_HITS_FILE = "search.hits"                     # crest4's BLAST/VSEARCH hits
PEMA_NCBI_DIR, PEMA_NCBI_TAX_TABLE_FILE = "ncbi_taxonomy", "tax_assigned_with_ncbi.tsv"

# Output folders and files in <outdir> (per-rank files are named <rank>_*.tsv, e.g. phylum_counts.tsv)
LOG_FILE = "edna_biodiversity.log"
PARAMS_FILE = "parameters_used.json"
SUMMARY_JSON_FILE, SUMMARY_CSV_FILE = "summary.json", "summary.csv"
ASV_RANKS_FILE = "asv_taxonomy_ranks.tsv"                # each ASV's name at every rank
COMPOSITION_DIR, DIVERSITY_DIR, DETECTION_DIR, OCCURRENCE_DIR, PLOTS_DIR = (
    "composition", "diversity", "detection", "occurrence", "plots")
ASSIGNED_SHARE_FILE = "assigned_share_by_rank.tsv"
RAREFIED_TABLE_FILE = "rarefied_table.tsv"
ALPHA_FILE = "alpha_diversity.tsv"
RAREFACTION_CURVES_FILE = "rarefaction_curves.tsv"
PROTECTED_DETECTED_FILE = "protected_species_detected.tsv"
OCCURRENCES_FILE = "occurrences_dwc.csv"                 # Darwin Core occurrence records
DNA_DERIVED_FILE = "dna_derived_data.csv"                # GBIF/OBIS DNA-derived data extension
SDM_POINTS_FILE = "sdm_presence_points.csv"              # presence points for BAT-SDM_MPAEU
ALPHA_PLOT_FILE, RAREFACTION_PLOT_FILE = "alpha_diversity.png", "rarefaction_curves.png"


class BioError(Exception):
    """A problem with the input data: reported as an ERROR line, exit code 1."""


class OptionError(BioError):
    """An invalid option value: reported as an ERROR line, exit code 2."""


# ---------------------------------------------------------------------------------------------
# PARAMETERS: one table drives the CLI, the environment variables, the config file and the checks
# ---------------------------------------------------------------------------------------------
# key, type, default, help
OPTIONS = [
    ("input", "path", None, "PEMA output folder (with rdp_assignment/ or crest_assignment/), an *_assignment folder, "
                            "or a tax_assigned_table.tsv-like file (ID, sample columns, Taxonomy)"),
    ("outdir", "path", "biodiversity", "output folder"),
    ("classifier", "str", "auto", "which assignment to read when both exist, and how to parse ranks: "
                                  "auto | rdp | crest | generic"),
    ("metadata", "path", None, "sample metadata CSV/TSV: sample ID, latitude, longitude, date, depth, site, "
                               "ecosystem (+ any other columns)"),
    ("protected_list", "path", None, "EU protected marine species list (BAT-eu_protected_marine_lists/"
                                     "eu_protected_marine_species.csv) to flag protected species"),
    ("species_list", "path", None, "species list with AphiaIDs, e.g. BAT-SDM_MPAEU/data/species-details.csv "
                                   "(AphiaID, species): WoRMS IDs and MPA Europe SDM availability"),
    ("rank_labels", "str", None, "comma-separated rank of each Taxonomy level ('-' = skip), for databases with "
                                 "fixed-rank lineages, e.g. '-,domain,phylum,class,order,family,genus,species'"),
    ("diversity_level", "str", "asv", "unit of the diversity analysis: asv (ASVs/OTUs) or a rank (e.g. genus)"),
    ("rarefy", "str", None, "rarefy to an even depth before diversity: an integer, 'min' (smallest sample), "
                            "or none"),
    ("seed", "int", 42, "random seed of the rarefaction"),
    ("min_reads", "int", 2, "detection: minimum reads of a species in a sample"),
    ("min_relative_abundance", "float", 0.0, "detection: minimum reads of a species as %% of the sample's reads"),
    ("min_confidence", "float", 0.0, "detection: minimum RDP bootstrap confidence (0-1) at the detection rank"),
    ("min_identity", "float", 0.0, "detection: minimum %% identity of the crest4 best hit (0-100)"),
    ("detection_rank", "str", "species", "rank of the presence/absence table and occurrences: species | genus"),
    ("group_column", "str", None, "metadata column used to colour the plots (default: ecosystem, else site)"),
    ("plot_ranks", "str", "phylum,genus", "ranks of the composition bar charts (comma-separated)"),
    ("top_taxa", "int", 8, "taxa shown in the composition charts (1-8, the rest is 'Other')"),
    ("plots", "bool", True, "write the PNG plots"),
    ("marker_gene", "str", None, "marker gene for the occurrence records (default: from parameters_used.json)"),
    ("dataset_name", "str", None, "datasetName of the occurrence records (default: the input folder name)"),
]
OPTION_TYPES = {k: t for k, t, _, _ in OPTIONS}
DEFAULTS = OrderedDict((k, d) for k, _, d, _ in OPTIONS)
TRUE_WORDS, FALSE_WORDS = {"true", "1", "yes", "on"}, {"false", "0", "no", "off"}


def convert(key, value):
    """Convert a value from the CLI, an env var or the config file to the option's type."""
    if value is None:
        return None
    t = OPTION_TYPES[key]
    if isinstance(value, str) and value.strip().lower() in ("", "none", "null") and t != "bool":
        return None
    try:
        if t == "bool":
            if isinstance(value, bool):
                return value
            v = str(value).strip().lower()
            if v in TRUE_WORDS:
                return True
            if v in FALSE_WORDS:
                return False
            raise ValueError
        if t == "int":
            if isinstance(value, float) and not value.is_integer():
                raise ValueError
            return int(str(value).strip()) if not isinstance(value, (int, float)) else int(value)
        if t == "float":
            return float(value)
        return str(value).strip()
    except (TypeError, ValueError):
        raise OptionError(f"{key}: '{value}' is not a valid {t}.")


def load_config_file(path):
    """Read a YAML or JSON config whose keys are option names (dashes allowed: min-reads = min_reads).

    An unknown key is an error (exit 2) so that a typo is not silently ignored; a list value becomes comma-separated
    text (e.g. plot_ranks: [phylum, genus]).
    """
    p = Path(path)
    if not p.is_file():
        raise OptionError(f"Config file '{path}' not found.")
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".json":
        data = json.loads(text)
    else:
        if yaml is None:
            raise OptionError("PyYAML is needed to read a YAML config, or use a .json config.")
        data = yaml.safe_load(text)
    data = data or {}
    if not isinstance(data, dict):
        raise OptionError(f"Config file '{path}' must contain a mapping of parameters.")
    out = {}
    for k, v in data.items():
        key = str(k).replace("-", "_")
        if key not in DEFAULTS:
            raise OptionError(f"Config file '{path}': unknown parameter '{k}' (known: {', '.join(DEFAULTS)}).")
        if isinstance(v, (list, tuple)):
            v = ",".join(str(x) for x in v)
        out[key] = v
    return out


def build_parser():
    """Command-line options, generated from OPTIONS: --<key> for every option, plus --no-<key> for booleans.

    All defaults are None here so that resolve_params() can tell 'not given on the command line' from a real value.
    """
    ap = argparse.ArgumentParser(
        prog="edna_biodiversity.py",
        description="Community composition, diversity, species detections and Darwin Core occurrences from an "
                    "eDNA ASV/OTU table with taxonomy (pema_edna.py output). Every option can also be set with the "
                    f"environment variable {ENV_PREFIX}<NAME> (e.g. {ENV_PREFIX}MIN_READS=5) or in --config.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Precedence: defaults < --config < environment variables < command-line options. "
               "Exit codes: 0 ok, 1 error (ERROR line in the log), 2 invalid option, 3 finished but a consistency "
               "check in summary.json failed.")
    ap.add_argument("-c", "--config", help="YAML or JSON file with any of the parameters below (keys with _)")
    for key, t, default, help_text in OPTIONS:
        flag = "--" + key.replace("_", "-")
        env = ENV_PREFIX + key.upper()
        h = f"{help_text} [env {env}; default {default}]"
        if t == "bool":
            ap.add_argument(flag, dest=key, action="store_true", default=None, help=h)
            ap.add_argument("--no-" + key.replace("_", "-"), dest=key, action="store_false",
                            help=f"turn {key} off")
        else:
            ap.add_argument(flag, dest=key, default=None, help=h,
                            metavar=key.upper() if t != "path" else "PATH")
    ap.add_argument("--print-config", action="store_true", help="print the resolved parameters as JSON and exit")
    ap.add_argument("--version", action="version", version=f"edna_biodiversity {__version__}")
    return ap


def resolve_params(args, environ=None):
    """Merge the parameters in order of precedence: DEFAULTS < config file < EDNA_BIO_* env vars < CLI options, then
    convert each value to its type and validate it (OptionError -> exit 2).
    """
    environ = os.environ if environ is None else environ
    cfg = OrderedDict(DEFAULTS)
    config_path = args.config or environ.get(ENV_PREFIX + "CONFIG")
    if config_path:
        cfg.update(load_config_file(config_path))
    for key in DEFAULTS:
        env = environ.get(ENV_PREFIX + key.upper())
        if env is not None:
            cfg[key] = env
        cli = getattr(args, key, None)
        if cli is not None:
            cfg[key] = cli
    p = OrderedDict((k, convert(k, v)) for k, v in cfg.items())
    return validate_params(p)


def validate_params(p):
    """Check the ranges and choices of the parameters and normalise them (lower case; rarefy -> int, 'min' or None;
    cleaned rank lists). Raises OptionError with a message that names the parameter.
    """
    if not p["input"]:
        raise OptionError(f"input is required (--input or {ENV_PREFIX}INPUT).")
    p["classifier"] = (p["classifier"] or "auto").lower()
    if p["classifier"] not in ("auto", "rdp", "crest", "generic"):
        raise OptionError(f"classifier must be auto, rdp, crest or generic, not '{p['classifier']}'.")
    p["diversity_level"] = (p["diversity_level"] or "asv").lower()
    if p["diversity_level"] not in ["asv", "otu"] + RANKS[1:]:
        raise OptionError(f"diversity_level must be asv or one of {', '.join(RANKS[1:])}, not '{p['diversity_level']}'.")
    if p["diversity_level"] == "otu":
        p["diversity_level"] = "asv"
    r = p["rarefy"]
    if r is not None:
        r = str(r).lower()
        if r in FALSE_WORDS:
            p["rarefy"] = None
        elif r == "min":
            p["rarefy"] = "min"
        else:
            try:
                p["rarefy"] = int(r)
            except ValueError:
                raise OptionError(f"rarefy must be a positive integer, 'min' or none, not '{r}'.")
            if p["rarefy"] < 1:
                raise OptionError("rarefy must be a positive integer.")
    if p["min_reads"] < 1:
        raise OptionError("min_reads must be at least 1.")
    if not 0 <= p["min_relative_abundance"] <= 100:
        raise OptionError("min_relative_abundance is a percentage (0-100).")
    if not 0 <= p["min_confidence"] <= 1:
        raise OptionError("min_confidence is a bootstrap confidence (0-1).")
    if not 0 <= p["min_identity"] <= 100:
        raise OptionError("min_identity is a percentage (0-100).")
    p["detection_rank"] = (p["detection_rank"] or "species").lower()
    if p["detection_rank"] not in ("species", "genus"):
        raise OptionError(f"detection_rank must be species or genus, not '{p['detection_rank']}'.")
    ranks = [x.strip().lower() for x in (p["plot_ranks"] or "").split(",") if x.strip()]
    bad = [x for x in ranks if x not in RANKS]
    if bad:
        raise OptionError(f"plot_ranks: unknown rank(s) {', '.join(bad)} (use {', '.join(RANKS)}).")
    p["plot_ranks"] = ",".join(ranks)
    if not 1 <= p["top_taxa"] <= len(PALETTE):
        raise OptionError(f"top_taxa must be between 1 and {len(PALETTE)} (one colour per taxon, the rest is 'Other').")
    if p["rank_labels"]:
        labels = [x.strip().lower() for x in p["rank_labels"].split(",")]
        bad = [x for x in labels if x not in RANKS + ["-", ""]]
        if bad:
            raise OptionError(f"rank_labels: unknown rank(s) {', '.join(bad)} (use {', '.join(RANKS)} or -).")
        p["rank_labels"] = ",".join(x or "-" for x in labels)
    if p["marker_gene"]:
        p["marker_gene"] = p["marker_gene"].strip()
    return p


# ---------------------------------------------------------------------------------------------
# LOGGING
# ---------------------------------------------------------------------------------------------
LOG_HANDLE = None
WARNINGS = []


def log(msg, level="INFO"):
    """Write a timestamped line '[date time] LEVEL message' to stderr and to <outdir>/edna_biodiversity.log; WARN lines
    are also collected in WARNINGS for summary.json.
    """
    line = f"[{_dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {level:5s} {msg}"
    print(line, file=sys.stderr, flush=True)
    if LOG_HANDLE:
        LOG_HANDLE.write(line + "\n")
        LOG_HANDLE.flush()
    if level == "WARN":
        WARNINGS.append(msg)


def step(title):
    """Log a section banner (===== title =====) so that each step is easy to find in the log."""
    log("=" * 12 + f" {title} " + "=" * 12)


# ---------------------------------------------------------------------------------------------
# FILES
# ---------------------------------------------------------------------------------------------
def read_delimited(path):
    """Read a CSV/TSV file (delimiter from the extension, else sniffed) into a header and a list of dicts."""
    path = Path(path)
    with open(path, newline="", encoding="utf-8-sig") as f:
        text = f.read()
    if not text.strip():
        raise BioError(f"'{path}' is empty.")
    if path.suffix.lower() in (".tsv", ".tab", ".txt"):
        delim = "\t"
    elif path.suffix.lower() == ".csv":
        delim = ","
    else:
        try:
            delim = csv.Sniffer().sniff(text[:DELIMITER_SNIFF_CHARS], delimiters=",;\t").delimiter
        except csv.Error:
            delim = ","
    rows = list(csv.reader(text.splitlines(), delimiter=delim))
    header = [h.strip() for h in rows[0]]
    records = []
    for r in rows[1:]:
        if not any(x.strip() for x in r):
            continue
        records.append({h: (r[i].strip() if i < len(r) else "") for i, h in enumerate(header)})
    return header, records


def write_tsv(path, header, rows, delimiter="\t"):
    """Write a table (tab-separated, or `delimiter`), creating its folder; each cell is formatted with fmt()."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delimiter, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow(["" if x is None else fmt(x) for x in r])
    return path


def fmt(x):
    """Format one cell: booleans as true/false, NaN as NA, floats with 6 significant digits, anything else with str().
    """
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, float):
        if math.isnan(x):
            return "NA"
        return f"{x:.6g}" if abs(x) < 1e15 else str(x)
    return str(x)


def fasta_dict(path):
    """Read a FASTA file into {id: sequence}; the id is the first word of the header, without ';size=...'."""
    seqs, name, buf = {}, None, []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line.startswith(">"):
                if name:
                    seqs[name] = "".join(buf)
                name, buf = line[1:].split()[0].split(";")[0], []
            elif line:
                buf.append(line)
    if name:
        seqs[name] = "".join(buf)
    return seqs


def load_json(path):
    """Read a JSON file; None if it is missing or invalid (PEMA's side files are optional)."""
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------------------------------------
# STEP 1: locate and read the PEMA outputs
# ---------------------------------------------------------------------------------------------
def locate_inputs(p):
    """Find the abundance table and PEMA's optional side files for --input.

    --input may be a PEMA outdir, an rdp_assignment/ or crest_assignment/ folder, or a table file. Returns a dict
    with: table, run_dir (the PEMA outdir, or None), classifier (rdp / crest / generic), params
    (parameters_used.json), run_summary (run_summary.json), hash_table (ASV id -> Seed hash), representatives
    (sequences by Seed), rdp_assignments (RDP ranks + confidences), crest_hits (crest4 search hits), ncbi_table
    (NCBI taxids). A side file that does not exist is None; only the table is required.
    """
    src = Path(p["input"])
    found = OrderedDict(table=None, run_dir=None, classifier=None)
    if src.is_file():
        found["table"] = src
        if src.parent.name in PEMA_ASSIGNMENT_DIRS.values():
            found["run_dir"] = src.parent.parent
            found["classifier"] = src.parent.name.split("_")[0]
        elif src.parent.name == PEMA_NCBI_DIR:
            found["run_dir"] = src.parent.parent
    elif src.is_dir():
        if src.name in PEMA_ASSIGNMENT_DIRS.values() and (src / PEMA_TAX_TABLE_FILE).is_file():
            found["table"], found["run_dir"] = src / PEMA_TAX_TABLE_FILE, src.parent
            found["classifier"] = src.name.split("_")[0]
        else:
            avail = [c for c in ("rdp", "crest") if (src / PEMA_ASSIGNMENT_DIRS[c] / PEMA_TAX_TABLE_FILE).is_file()]
            if not avail:
                if (src / PEMA_TAX_TABLE_FILE).is_file():
                    found["table"] = src / PEMA_TAX_TABLE_FILE
                else:
                    raise BioError(f"input: no rdp_assignment/ or crest_assignment/tax_assigned_table.tsv in '{src}'.")
            else:
                params = load_json(src / PEMA_PARAMS_FILE) or {}
                if p["classifier"] in avail:
                    c = p["classifier"]
                elif p["classifier"] in ("rdp", "crest"):
                    raise BioError(f"input: no {p['classifier']}_assignment/tax_assigned_table.tsv in '{src}'.")
                elif params.get("classifier") in avail:
                    c = params["classifier"]
                else:
                    c = avail[0]
                    if len(avail) > 1:
                        log(f"Both rdp and crest assignments in {src}; using {c} (set --classifier).", "WARN")
                found["table"], found["run_dir"], found["classifier"] = \
                    src / PEMA_ASSIGNMENT_DIRS[c] / PEMA_TAX_TABLE_FILE, src, c
    else:
        raise BioError(f"input: '{src}' not found.")
    if p["classifier"] in ("rdp", "crest", "generic"):
        found["classifier"] = p["classifier"]
    found["classifier"] = found["classifier"] or "generic"

    run = found["run_dir"]
    for key, rel in (("params", PEMA_PARAMS_FILE), ("run_summary", PEMA_RUN_SUMMARY_FILE)):
        found[key] = load_json(run / rel) if run and (run / rel).is_file() else None
    found["hash_table"] = next((run / f for f in PEMA_HASH_TABLE_FILES
                                if run and (run / f).is_file()), None)
    found["representatives"] = next((run / f for f in PEMA_REPRESENTATIVES_FILES
                                     if run and (run / f).is_file()), None)
    found["rdp_assignments"] = run / PEMA_ASSIGNMENT_DIRS["rdp"] / PEMA_RDP_ASSIGNMENTS_FILE \
        if run and (run / PEMA_ASSIGNMENT_DIRS["rdp"] / PEMA_RDP_ASSIGNMENTS_FILE).is_file() else None
    found["crest_hits"] = run / PEMA_ASSIGNMENT_DIRS["crest"] / PEMA_CREST_HITS_FILE \
        if run and (run / PEMA_ASSIGNMENT_DIRS["crest"] / PEMA_CREST_HITS_FILE).is_file() else None
    ncbi = run / PEMA_NCBI_DIR / PEMA_NCBI_TAX_TABLE_FILE if run else None
    found["ncbi_table"] = ncbi if ncbi and ncbi.is_file() else None
    return found


def read_abundance_table(path):
    """ID column, sample columns, Taxonomy, (optional extra columns, e.g. ncbi_taxid)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.reader(f, delimiter="\t") if r and any(x.strip() for x in r)]
    if not rows:
        raise BioError(f"'{path}' is empty.")
    header = [h.strip() for h in rows[0]]
    tcol = next((i for i, h in enumerate(header) if h.lower() == "taxonomy"), None)
    if tcol is None:
        raise BioError(f"'{path}': no Taxonomy column (header: {', '.join(header[:ERROR_MAX_COLUMNS])}...).")
    samples = header[1:tcol]
    if not samples:
        raise BioError(f"'{path}': no sample columns between '{header[0]}' and 'Taxonomy'.")
    if len(set(samples)) != len(samples):
        raise BioError(f"'{path}': duplicated sample names.")
    ids, counts, taxonomy, extra = [], [], [], []
    for n, r in enumerate(rows[1:], start=2):
        r = r + [""] * (len(header) - len(r))
        try:
            vals = [float(x) if x.strip() else 0.0 for x in r[1:tcol]]
        except ValueError:
            raise BioError(f"'{path}' line {n}: non-numeric read count in {r[1:tcol]}.")
        if any(v < 0 for v in vals):
            raise BioError(f"'{path}' line {n}: negative read count.")
        ids.append(r[0].strip())
        counts.append([int(round(v)) for v in vals])
        taxonomy.append(r[tcol].strip())
        extra.append({h: r[i] for i, h in enumerate(header) if i > tcol})
    if not ids:
        raise BioError(f"'{path}': no ASV/OTU rows.")
    return OrderedDict(ids=ids, samples=samples, counts=counts, taxonomy=taxonomy, extra=extra,
                       id_label=header[0] or "ASV")


# ---------------------------------------------------------------------------------------------
# STEP 2: taxonomy -> ranks
# ---------------------------------------------------------------------------------------------
DOMAINS = {"bacteria": "Bacteria", "archaea": "Archaea", "eukaryota": "Eukaryota", "eukarya": "Eukaryota"}
KINGDOMS = {"metazoa": "Metazoa", "animalia": "Animalia", "fungi": "Fungi", "plantae": "Plantae",
            "viridiplantae": "Viridiplantae", "chromista": "Chromista", "protozoa": "Protozoa"}
PHYLA = set("""
Acanthocephala Annelida Arthropoda Brachiopoda Bryozoa Chaetognatha Chordata Cnidaria Ctenophora Cycliophora
Dicyemida Echinodermata Entoprocta Gastrotricha Gnathostomulida Hemichordata Kinorhyncha Loricifera Micrognathozoa
Mollusca Nematoda Nematomorpha Nemertea Onychophora Orthonectida Phoronida Placozoa Platyhelminthes Porifera
Priapulida Rotifera Sipuncula Tardigrada Xenacoelomorpha
Chlorophyta Charophyta Rhodophyta Streptophyta Tracheophyta Bryophyta Marchantiophyta Glaucophyta Cryptophyta
Haptophyta Ochrophyta Bacillariophyta Myzozoa Dinoflagellata Ciliophora Cercozoa Foraminifera Radiozoa Apicomplexa
Oomycota Bigyra Euglenozoa Amoebozoa Choanozoa Picozoa Telonemia Katablepharidophyta Labyrinthulomycetes
Ascomycota Basidiomycota Chytridiomycota Mucoromycota Zoopagomycota Glomeromycota Cryptomycota Blastocladiomycota
Proteobacteria Pseudomonadota Bacteroidetes Bacteroidota Firmicutes Bacillota Actinobacteria Actinobacteriota
Actinomycetota Cyanobacteria Cyanobacteriota Chloroflexi Chloroflexota Planctomycetes Planctomycetota
Verrucomicrobia Verrucomicrobiota Spirochaetes Spirochaetota Acidobacteria Acidobacteriota Chlamydiae Fusobacteria
Fusobacteriota Deinococcus-Thermus Nitrospirae Nitrospirota Gemmatimonadetes Gemmatimonadota Thermotogae Aquificae
Campylobacterota Desulfobacterota Myxococcota Bdellovibrionota Patescibacteria Dependentiae Latescibacterota
Marinimicrobia Tenericutes Mycoplasmatota Lentisphaerae Elusimicrobia Fibrobacteres Armatimonadetes Synergistetes
Thaumarchaeota Euryarchaeota Crenarchaeota Nanoarchaeota Thermoproteota Halobacteriota Methanobacteriota
Asgardarchaeota Cyanobacteria/Chloroplast
""".split())
# Name patterns used by parse_lineage_heuristic() to give a rank to the levels of a lineage without rank labels
PHYLUM_SUFFIX = re.compile(r"(ota|mycota|phyta)$")
FAMILY_SUFFIX = re.compile(r"(idae|aceae)$")
ORDER_SUFFIX = re.compile(r"(iformes|ales)$")
# levels that are not taxa: database roots, 'No hits', UNITE species-hypothesis codes, clades without a rank
NOT_A_TAXON = re.compile(r"(?i)^(root|meta|main genome|cellular organisms|no hits|unassigned|unclassified.*|"
                         r"sh\d+\.\d+fu|unknown.*|incertae sedis|environmental samples|.*\b(group|clade|superphylum|"
                         r"subkingdom|superkingdom)\b.*)$")
# a binomial: 'Genus epithet' (optionally a third, subspecies word); NOT_SPECIES_EPITHET rules out 'Gadus sp.' etc.
SPECIES_RE = re.compile(r"^[A-Z][a-z]+(?:-[a-z]+)? [a-z][a-z-]+(?: [a-z][a-z-]+)?$")
NOT_SPECIES_EPITHET = {"sp", "spp", "cf", "aff", "environmental", "uncultured", "bacterium", "metagenome",
                       "symbiont", "endosymbiont", "unidentified", "incertae", "clone", "sample"}


def clean_name(name):
    """Normalise a taxon name: drop RDP/UNITE rank prefixes (g__, s__), the UNITE '|SH...' suffix, underscores and
    repeated spaces.
    """
    name = re.sub(r"^[a-z]{1,3}__", "", name.strip())     # RDP/UNITE prefixes s__, g__ ...
    name = name.split("|")[0]                              # UNITE |SH... suffix
    name = name.replace("_", " ").strip()
    return re.sub(r"\s+", " ", name)


def is_species_name(name):
    """True for a binomial ('Gadus morhua', also with a subspecies); False for 'Gadus sp.', 'uncultured bacterium',
    'Bacillaceae 2' etc.
    """
    if not SPECIES_RE.match(name):
        return False
    words = name.split()
    return words[1].rstrip(".") not in NOT_SPECIES_EPITHET


def parse_lineage_heuristic(taxonomy):
    """Ranks from a lineage without rank labels (crest4 / generic). Returns {rank: name}.

    Example: 'root; Cellular organisms; Eukaryota; Amorphea; Metazoa; Chordata; Actinopteri; Siluriformes;
    Plotosidae; Plotosus; Plotosus canius' -> domain Eukaryota, kingdom Metazoa, phylum Chordata, class Actinopteri,
    order Siluriformes, family Plotosidae, genus Plotosus, species Plotosus canius ('Amorphea', a clade, gets no rank).
    """
    # 1. clean the levels: drop non-taxa (root, clades, 'Genus sp.') and repeats such as 'Bacteria (superkingdom)'
    tokens, seen = [], set()
    for t in taxonomy.split(";"):
        name = clean_name(t)
        base = re.sub(r"\s*\(.*\)$", "", name).strip()
        if not name or NOT_A_TAXON.match(name) or base.lower() in seen:
            continue
        words = base.split()
        if len(words) >= 2 and words[1].rstrip(".").lower() in NOT_SPECIES_EPITHET:   # 'Gadus sp.', 'uncultured ..'
            continue
        seen.add(base.lower())
        tokens.append(base)
    ranks = {}
    used = set()                     # indexes of the levels that already have a rank
    # 2. domain and kingdom: recognised by name
    for i, t in enumerate(tokens):
        if t.lower() in DOMAINS and "domain" not in ranks:
            ranks["domain"], _ = DOMAINS[t.lower()], used.add(i)
        elif t.lower() in KINGDOMS and "kingdom" not in ranks:
            ranks["kingdom"], _ = KINGDOMS[t.lower()], used.add(i)
    # 3. species: the last level if it is a binomial; its genus is the first word
    if tokens and is_species_name(tokens[-1]):
        ranks["species"] = tokens[-1]
        ranks["genus"] = tokens[-1].split()[0]
        used.add(len(tokens) - 1)
        if len(tokens) > 1 and tokens[-2] == ranks["genus"]:
            used.add(len(tokens) - 2)
    # 4. phylum: the first known phylum name, else the first name with a phylum suffix (-ota, -mycota, -phyta)
    phylum_i = next((i for i, t in enumerate(tokens) if i not in used and t in PHYLA), None)
    if phylum_i is None:
        phylum_i = next((i for i, t in enumerate(tokens) if i not in used and PHYLUM_SUFFIX.search(t)
                         and t.lower() not in DOMAINS and " " not in t), None)
    if phylum_i is not None:
        ranks["phylum"] = tokens[phylum_i]
        used.add(phylum_i)
    # 5. family: the last name below the phylum ending in -idae (animals) or -aceae (bacteria, plants, fungi);
    #    a single name after the family (and no species) is the genus
    family_i = None
    for i, t in enumerate(tokens):
        if i not in used and FAMILY_SUFFIX.search(t) and " " not in t and (phylum_i is None or i > phylum_i):
            family_i = i
    if family_i is not None:
        ranks["family"] = tokens[family_i]
        used.add(family_i)
        last = len(tokens) - 1
        if "genus" not in ranks and last > family_i and last not in used and " " not in tokens[last]:
            ranks["genus"] = tokens[last]
            used.add(last)
    # 6. class and order: the levels between phylum and family ('mids'). With two or more, the first is the class
    #    and the last the order (crest4 lineages are ordered top-down). With one, or no family, an -iformes/-ales
    #    name is the order and a name above it the class; otherwise the first one is the class.
    if phylum_i is not None:
        end = family_i if family_i is not None else len(tokens)
        mids = [i for i in range(phylum_i + 1, end) if i not in used and " " not in tokens[i]]
        if family_i is not None and len(mids) >= 2:
            ranks["class"], ranks["order"] = tokens[mids[0]], tokens[mids[-1]]
        elif mids:
            orders = [i for i in mids if ORDER_SUFFIX.search(tokens[i])]
            if orders:
                ranks["order"] = tokens[orders[0]]
                before = [i for i in mids if i < orders[0]]
                if before:
                    ranks["class"] = tokens[before[0]]
            else:
                ranks["class"] = tokens[mids[0]]
    return ranks


def parse_lineage_labels(taxonomy, labels):
    """Ranks of a lineage whose levels have fixed ranks, given with --rank-labels (one label per level, '-' to skip). A
    species level that holds only the epithet ('morhua') is joined to the genus ('Gadus morhua').
    """
    tokens = [clean_name(t) for t in taxonomy.split(";")]
    tokens = [t for t in tokens if t]
    if len(tokens) == 1 and NOT_A_TAXON.match(tokens[0]):
        return {}
    ranks = {}
    for t, label in zip(tokens, labels):
        if label in RANKS and t and not NOT_A_TAXON.match(t):
            ranks[label] = t
    if "species" in ranks and not is_species_name(ranks["species"]):
        sp = ranks["species"]
        if "genus" in ranks and not sp.startswith(ranks["genus"] + " "):
            sp = f"{ranks['genus']} {sp}"
        if is_species_name(sp):
            ranks["species"] = sp
        else:
            del ranks["species"]
    return ranks


RDP_RANKS = {"domain": "domain", "superkingdom": "domain", "kingdom": "kingdom", "phylum": "phylum",
             "class": "class", "order": "order", "family": "family", "genus": "genus", "species": "species"}


def read_rdp_assignments(path, confidence):
    """seed -> (names kept at the run's confidence, {rank: name}, {rank: confidence}) from rdp_assignments.txt."""
    out = {}
    with open(path) as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 5:
                continue
            # as pema_edna.rdp_taxonomy: skip the first (root) triple, stop at the first rank below the confidence
            seed, names, ranks, confs = fields[0], [], {}, {}
            for i in range(5, len(fields) - 2, 3):
                name, rank = fields[i], fields[i + 1]
                try:
                    c = float(fields[i + 2])
                except ValueError:
                    break
                if c < confidence:
                    break
                pema_name = re.sub(r"^[a-z]{1,3}__", "", name).replace("_", " ")
                if pema_name.startswith("undef "):
                    continue
                names.append(pema_name)
                clean = clean_name(name)
                r = RDP_RANKS.get(rank.lower())
                if r == "domain" and clean.lower() in KINGDOMS:   # e.g. 'Fungi' labelled domain in RDP's ITS models
                    r = "kingdom"
                if r:
                    if r == "species" and not is_species_name(clean):
                        continue
                    ranks[r], confs[r] = clean, c
            out[seed] = (names, ranks, confs)
    return out


def read_crest_identity(path):
    """seed -> % identity of the best hit in crest4's search.hits (BLAST: highest bit-score; VSEARCH: highest %id)."""
    best = {}
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            try:
                if len(parts) >= 12:        # VSEARCH search (blast6out): query target %id alnlen mism gaps ...
                    ident = score = float(parts[2])
                elif len(parts) >= 5:       # BLAST: query subject bitscore length nident
                    score, length, nident = float(parts[2]), float(parts[3]), float(parts[4])
                    if length <= 0:
                        continue
                    ident = 100.0 * nident / length
                else:
                    continue
            except ValueError:
                continue
            if parts[0] not in best or score > best[parts[0]][0]:
                best[parts[0]] = (score, ident)
    return {k: v[1] for k, v in best.items()}


def parse_taxonomy(table, found, p):
    """Per ASV: {rank: name}, {rank: confidence}, best-hit identity, NCBI taxid, parse method."""
    n = len(table["ids"])
    seeds = [None] * n
    if found["hash_table"]:
        with open(found["hash_table"]) as f:
            r = csv.reader(f, delimiter="\t")
            h = next(r)
            si = h.index("Seed") if "Seed" in h else None
            if si is not None:
                seed_by_id = {row[0]: row[si] for row in r if row}
                seeds = [seed_by_id.get(i) for i in table["ids"]]
    labels = p["rank_labels"].split(",") if p["rank_labels"] else None
    rdp, method_default = None, "heuristic"
    if labels:
        method_default = "rank_labels"
    elif found["classifier"] == "rdp" and found["rdp_assignments"] and any(seeds):
        conf = float(((found["params"] or {}).get("rdp") or {}).get("confidence", PEMA_RDP_CONFIDENCE) or PEMA_RDP_CONFIDENCE)
        rdp = read_rdp_assignments(found["rdp_assignments"], conf)
        log(f"RDP ranks and bootstrap confidences from {found['rdp_assignments']} (run confidence {conf})")
    ident = {}
    if found["classifier"] == "crest" and found["crest_hits"] and any(seeds):
        ident = read_crest_identity(found["crest_hits"])
        log(f"crest4 best-hit identities from {found['crest_hits']} ({len(ident)} sequences)")
    ncbi = {}
    if found["ncbi_table"]:
        with open(found["ncbi_table"]) as f:
            r = csv.reader(f, delimiter="\t")
            h = next(r)
            if "ncbi_taxid" in h:
                ti = h.index("ncbi_taxid")
                ncbi = {row[0]: row[ti] for row in r if row and len(row) > ti and row[ti].strip()}
        log(f"NCBI taxids from {found['ncbi_table']} ({len(ncbi)} ASVs/OTUs)")
    parsed, mismatches = [], 0
    for i, tax in enumerate(table["taxonomy"]):
        ranks, confs, method = {}, {}, method_default
        if labels:
            ranks = parse_lineage_labels(tax, labels)
        elif rdp is not None and seeds[i] in rdp:
            names, ranks, confs = rdp[seeds[i]]
            joined = "; ".join(names) if names else "Unassigned"
            if joined != tax:
                mismatches += 1
                ranks, confs = parse_lineage_heuristic(tax), {}
            else:
                method = "rdp_ranks"
        else:
            ranks = parse_lineage_heuristic(tax)
        taxid = table["extra"][i].get("ncbi_taxid") or ncbi.get(table["ids"][i]) or ""
        parsed.append(OrderedDict(ranks=ranks, confidence=confs, identity=ident.get(seeds[i]) if seeds[i] else None,
                                  ncbi_taxid=str(taxid).strip(), seed=seeds[i], method=method))
    if mismatches:
        log(f"{mismatches} ASVs/OTUs: RDP lineage did not match the Taxonomy column; their ranks were inferred "
            "from the lineage instead.", "WARN")
    return parsed


def lineage_string(ranks, upto):
    """'; '-joined names of the ranks above `upto`, e.g. the lineage written next to a genus."""
    return "; ".join(ranks[r] for r in RANKS[:RANKS.index(upto)] if r in ranks)


# ---------------------------------------------------------------------------------------------
# STEP 3: composition
# ---------------------------------------------------------------------------------------------
def aggregate(table, parsed, rank):
    """taxon -> per-sample reads, n ASVs, lineage of its higher ranks (unassigned reads under UNASSIGNED)."""
    ns = len(table["samples"])
    agg = OrderedDict()
    for counts, tx in zip(table["counts"], parsed):
        name = tx["ranks"].get(rank, UNASSIGNED)
        if name not in agg:
            agg[name] = {"counts": [0] * ns, "n": 0,
                         "lineage": lineage_string(tx["ranks"], rank) if name != UNASSIGNED else ""}
        a = agg[name]
        a["n"] += 1
        a["counts"] = [x + y for x, y in zip(a["counts"], counts)]
    return agg


def composition(table, parsed, out):
    """Step 3: reads and relative abundance of every taxon in every sample, at each rank (domain ... species).

    Relative abundance = % of all reads of the sample; reads without a name at a rank are counted as 'Unassigned' at
    that rank. Writes composition/<rank>_counts.tsv, <rank>_relative_abundance.tsv and assigned_share_by_rank.tsv.
    Returns (aggregates per rank, % of reads assigned per rank and sample, reads per sample, True if every rank adds
    up to the sample totals).
    """
    samples = table["samples"]
    totals = [sum(c[j] for c in table["counts"]) for j in range(len(samples))]
    result, assigned_share, checks_ok = OrderedDict(), OrderedDict(), True
    for rank in RANKS:
        agg = aggregate(table, parsed, rank)
        order = sorted(agg, key=lambda k: (k == UNASSIGNED, -sum(agg[k]["counts"]), k))
        rows_c, rows_r = [], []
        for k in order:
            a = agg[k]
            rel = [100.0 * a["counts"][j] / totals[j] if totals[j] else 0.0 for j in range(len(samples))]
            rows_c.append([k, a["lineage"], a["n"], sum(a["counts"])] + a["counts"])
            rows_r.append([k, a["lineage"], a["n"], round(100.0 * sum(a["counts"]) / max(sum(totals), 1), DECIMALS)]
                          + [round(x, DECIMALS) for x in rel])
            a["relative"] = rel
        write_tsv(out / COMPOSITION_DIR / f"{rank}_counts.tsv", ["taxon", "lineage", "n_asvs", "total_reads"]
                  + samples, rows_c)
        write_tsv(out / COMPOSITION_DIR / f"{rank}_relative_abundance.tsv",
                  ["taxon", "lineage", "n_asvs", "total_percent"] + samples, rows_r)
        for j in range(len(samples)):
            if sum(agg[k]["counts"][j] for k in agg) != totals[j]:
                checks_ok = False
        un = agg.get(UNASSIGNED, {"counts": [0] * len(samples)})["counts"]
        assigned_share[rank] = OrderedDict(
            (s, round(100.0 * (totals[j] - un[j]) / totals[j], 2) if totals[j] else None)
            for j, s in enumerate(samples))
        result[rank] = agg
    write_tsv(out / COMPOSITION_DIR / ASSIGNED_SHARE_FILE, ["rank"] + samples,
              [[r] + list(assigned_share[r].values()) for r in RANKS])
    return result, assigned_share, totals, checks_ok


# ---------------------------------------------------------------------------------------------
# STEP 4: diversity
# ---------------------------------------------------------------------------------------------
def alpha_metrics(counts):
    """Alpha diversity of one sample from its read counts per unit (ASV/OTU, or taxon).

      richness S         number of units with reads
      Shannon H          -sum(p ln p), p = share of the reads of each unit
      Simpson            1 - sum(p^2): probability that two random reads come from different units
      inverse Simpson    1 / sum(p^2): effective number of equally common units
      Pielou evenness    H / ln S (1 = all units equally common)
      Chao1              S + F1(F1 - 1) / (2(F2 + 1)), F1 / F2 = units with exactly 1 / 2 reads
      Good's coverage    1 - F1 / N: share of the reads from units seen more than once
    An empty sample gives NaN.
    """
    c = [int(x) for x in counts if x > 0]
    n, s = sum(c), len(c)
    if n == 0:
        nan = float("nan")
        return OrderedDict(reads=0, richness=0, chao1=nan, shannon=nan, simpson=nan, inverse_simpson=nan,
                           pielou_evenness=nan, singletons=0, doubletons=0, goods_coverage=nan)
    props = [x / n for x in c]
    shannon = -sum(q * math.log(q) for q in props)
    d = sum(q * q for q in props)
    f1, f2 = sum(1 for x in c if x == 1), sum(1 for x in c if x == 2)
    return OrderedDict(
        reads=n, richness=s,
        chao1=s + f1 * (f1 - 1) / (2.0 * (f2 + 1)),
        shannon=shannon,
        simpson=1.0 - d,
        inverse_simpson=1.0 / d,
        pielou_evenness=shannon / math.log(s) if s > 1 else float("nan"),
        singletons=f1, doubletons=f2,
        goods_coverage=1.0 - f1 / n)


def bray_curtis(a, b):
    """Bray-Curtis dissimilarity of two samples, computed on proportions: 0 = same composition, 1 = no unit in common.
    Proportions make it independent of how many reads each sample has.
    """
    sa, sb = sum(a), sum(b)
    if sa == 0 or sb == 0:
        return float("nan")
    pa, pb = [x / sa for x in a], [x / sb for x in b]
    return 0.5 * sum(abs(x - y) for x, y in zip(pa, pb))


def jaccard(a, b):
    """Jaccard dissimilarity on presence/absence: 1 - (units in both samples) / (units in either sample)."""
    A = {i for i, x in enumerate(a) if x > 0}
    B = {i for i, x in enumerate(b) if x > 0}
    union = A | B
    return 1.0 - len(A & B) / len(union) if union else float("nan")


def pcoa(dist):
    """Classical (metric) PCoA: coordinates of the positive axes and the % of variance they explain."""
    import numpy as np
    d = np.asarray(dist, dtype=float)
    n = d.shape[0]
    # Gower (1966): double-centre -d^2/2; the eigenvectors of the result, scaled by sqrt(eigenvalue), are sample
    # coordinates whose Euclidean distances reproduce `dist` as closely as possible
    a = -0.5 * d ** 2
    j = np.eye(n) - np.ones((n, n)) / n           # centring matrix
    b = j @ a @ j
    vals, vecs = np.linalg.eigh(b)
    idx = np.argsort(vals)[::-1]                  # largest eigenvalue (most variance) first
    vals, vecs = vals[idx], vecs[:, idx]
    # non-Euclidean distances such as Bray-Curtis can give negative eigenvalues: those axes are left out and
    # their size is reported (`negative`) so the reader can judge how well the plot represents the distances
    tol = PCOA_EIGENVALUE_TOL * max(1.0, abs(vals).max())
    pos = vals > tol
    coords = vecs[:, pos] * np.sqrt(vals[pos])
    # sign convention: largest absolute loading positive (stable output between runs)
    for k in range(coords.shape[1]):
        if coords[np.argmax(abs(coords[:, k])), k] < 0:
            coords[:, k] *= -1
    explained = 100.0 * vals[pos] / vals[pos].sum() if pos.any() else np.array([])
    negative = float(-vals[vals < -tol].sum())
    return coords.tolist(), explained.tolist(), negative


def rarefy_counts(matrix, samples, depth, seed):
    """matrix: units x samples; subsample every sample to `depth` reads without replacement."""
    import numpy as np
    rng = np.random.default_rng(seed)
    m = np.asarray(matrix, dtype=np.int64)
    keep, out_cols = [], []
    for j, s in enumerate(samples):
        col = m[:, j]
        if col.sum() < depth:
            continue
        keep.append(j)
        # draw `depth` reads without replacement from the sample's reads (as picking reads out of a bag), so no
        # unit can get more reads than it had; the seed makes the subsample reproducible
        out_cols.append(rng.multivariate_hypergeometric(col, depth))
    if not keep:
        return [], []
    r = np.stack(out_cols, axis=1)
    return [samples[j] for j in keep], r.tolist()


def expected_richness(counts, depths):
    """Hurlbert's (1971) expected number of units in a random subsample of n reads (rarefaction curve)."""
    c = [x for x in counts if x > 0]
    n_tot = sum(c)
    lg = math.lgamma

    def lnchoose(n, k):
        """Natural log of the binomial coefficient C(n, k), via log-gamma (no overflow for large read numbers)."""
        return lg(n + 1) - lg(k + 1) - lg(n - k + 1)

    out = []
    for n in depths:
        if n > n_tot:
            break
        # E[S_n] = sum over units of P(unit present in n reads) = 1 - C(N - N_i, n) / C(N, n)  (computed in logs)
        base = lnchoose(n_tot, n)
        e = sum(1.0 - (math.exp(lnchoose(n_tot - x, n) - base) if n_tot - x >= n else 0.0) for x in c)
        out.append((n, e))
    return out


def diversity(table, parsed, comp, p, out, metadata):
    """Step 4: alpha and beta diversity, PCoA and rarefaction curves.

    The unit is ASVs/OTUs (diversity_level asv) or the taxa of a rank (reads not assigned at that rank left out).
    Samples without reads are left out. With --rarefy every sample is first subsampled to the same number of reads;
    samples with fewer reads are dropped. Writes diversity/alpha_diversity.tsv, beta_braycurtis.tsv,
    beta_jaccard.tsv, pcoa_*.tsv, rarefaction_curves.tsv (and rarefied_table.tsv). Returns a dict: info, samples
    (those used), alpha, beta (matrix + PCoA per metric), curves.
    """
    samples = table["samples"]
    level = p["diversity_level"]
    if level == "asv":
        units = list(table["ids"])
        matrix = [list(c) for c in table["counts"]]
    else:
        agg = comp[level]
        units = [k for k in agg if k != UNASSIGNED]
        matrix = [agg[k]["counts"] for k in units]
        if UNASSIGNED in agg:
            log(f"diversity at {level} level: {sum(agg[UNASSIGNED]['counts'])} reads not assigned at {level} "
                "are left out", "WARN")
    depths = [sum(r[j] for r in matrix) for j in range(len(samples))]
    empty = [s for s, d in zip(samples, depths) if d == 0]
    if empty:
        log(f"samples without reads (left out of the diversity analysis): {', '.join(empty)}", "WARN")
    used = [s for s, d in zip(samples, depths) if d > 0]
    cols = {s: [r[j] for r in matrix] for j, s in enumerate(samples)}
    info = OrderedDict(level=level, units=len(units), rarefied=False, rarefaction_depth=None,
                       samples_dropped_by_rarefaction=[], seed=None)
    if p["rarefy"] is not None and used:
        depth = min(depths[samples.index(s)] for s in used) if p["rarefy"] == "min" else p["rarefy"]
        kept, rmat = rarefy_counts([[cols[s][i] for s in used] for i in range(len(units))], used, depth, p["seed"])
        dropped = [s for s in used if s not in kept]
        if not kept:
            raise BioError(f"rarefy: no sample has {depth} reads (largest: {max(depths)}).")
        if dropped:
            log(f"rarefaction to {depth} reads drops {len(dropped)} sample(s) with fewer reads: "
                f"{', '.join(dropped)}", "WARN")
        cols = {s: [rmat[i][k] for i in range(len(units))] for k, s in enumerate(kept)}
        used = kept
        info.update(rarefied=True, rarefaction_depth=depth, samples_dropped_by_rarefaction=dropped, seed=p["seed"])
        log(f"rarefied {len(kept)} samples to {depth} reads (seed {p['seed']})")
        write_tsv(out / DIVERSITY_DIR / RAREFIED_TABLE_FILE, ["unit"] + kept,
                  [[u] + [cols[s][i] for s in kept] for i, u in enumerate(units) if any(cols[s][i] for s in kept)])

    # alpha
    alpha = OrderedDict((s, alpha_metrics(cols[s])) for s in used)
    gcol = metadata["group_column"] if metadata else None
    header = ["sample"] + list(next(iter(alpha.values())).keys()) if alpha else ["sample"]
    if gcol:
        header.append(gcol)
    rows = []
    for s, m in alpha.items():
        row = [s] + list(m.values())
        if gcol:
            row.append(metadata["by_sample"].get(s, {}).get(gcol, ""))
        rows.append(row)
    write_tsv(out / DIVERSITY_DIR / ALPHA_FILE, header, rows)

    # beta + PCoA
    beta = OrderedDict()
    for name, fn in (("braycurtis", bray_curtis), ("jaccard", jaccard)):
        mat = [[0.0 if a == b else fn(cols[a], cols[b]) for b in used] for a in used]
        write_tsv(out / DIVERSITY_DIR / f"beta_{name}.tsv", ["sample"] + used,
                  [[a] + [round(x, DECIMALS) for x in mat[i]] for i, a in enumerate(used)])
        entry = OrderedDict(matrix=mat, pcoa=None)
        if len(used) >= 2:
            coords, expl, neg = pcoa(mat)
            k = len(expl)
            write_tsv(out / DIVERSITY_DIR / f"pcoa_{name}.tsv", ["sample"] + [f"PC{i + 1}" for i in range(k)],
                      [[s] + [round(x, DECIMALS) for x in coords[i]] for i, s in enumerate(used)])
            entry["pcoa"] = OrderedDict(coordinates=coords, explained_percent=[round(x, 2) for x in expl],
                                        negative_eigenvalue_sum=round(neg, DECIMALS))
        beta[name] = entry

    # rarefaction curves (on the unrarefied counts)
    curve_rows, curves = [], OrderedDict()
    for j, s in enumerate(samples):
        col = [r[j] for r in matrix]
        n = sum(col)
        if n == 0:
            continue
        steps = sorted({max(1, int(round(n * k / float(RAREFACTION_CURVE_POINTS))))
                        for k in range(1, RAREFACTION_CURVE_POINTS + 1)} | {n})
        curves[s] = expected_richness(col, steps)
        curve_rows += [[s, d, round(e, CURVE_DECIMALS)] for d, e in curves[s]]
    write_tsv(out / DIVERSITY_DIR / RAREFACTION_CURVES_FILE, ["sample", "reads", "expected_richness"], curve_rows)
    return OrderedDict(info=info, samples=used, alpha=alpha, beta=beta, curves=curves)


# ---------------------------------------------------------------------------------------------
# STEP 5: reference lists (offline)
# ---------------------------------------------------------------------------------------------
def name_key(name):
    """Key used to match names with the reference lists: lower-case 'genus epithet' (the first two words), so that
    author names, subspecies and RDP/UNITE formatting do not prevent a match.
    """
    words = clean_name(name or "").lower().split()
    return " ".join(words[:2]) if len(words) >= 2 else (words[0] if words else "")


def load_species_list(path):
    """Read a species list with AphiaIDs (MPA Europe species-details.csv, or any CSV with AphiaID/taxonid and
    species/scientificName columns) into {name_key: {aphia_id, name, licence}}.
    """
    header, rows = read_delimited(path)
    hl = {h.lower(): h for h in header}
    id_col = hl.get("aphiaid") or hl.get("taxonid")
    name_col = hl.get("species") or hl.get("scientificname") or hl.get("scientific_name")
    if not id_col or not name_col:
        raise BioError(f"species_list '{path}': needs an AphiaID and a species column (found {', '.join(header)}).")
    out = {}
    for r in rows:
        k = name_key(r[name_col])
        if k and r[id_col].strip():
            out.setdefault(k, OrderedDict(aphia_id=r[id_col].strip(), name=r[name_col].strip(),
                                          licence=r.get(hl.get("possiblelicense", ""), "")))
    log(f"species list: {len(out)} species with AphiaIDs from {path}")
    return out


def load_protected_list(path):
    """Read eu_protected_marine_species.csv into {name_key: record}.

    The accepted name, the name as printed in the legal text and the GBIF name all point to the same record, so a
    detection under a synonym still matches. The annex/list columns are summarised in one 'lists' text, e.g. 'HD
    Annex II;V; Barcelona Annex III'.
    """
    header, rows = read_delimited(path)
    hl = {h.lower(): h for h in header}
    if "aphiaid" not in hl or "scientific_name" not in hl:
        raise BioError(f"protected_list '{path}': needs aphiaid and scientific_name columns "
                       "(eu_protected_marine_species.csv of BAT-eu_protected_marine_lists).")
    out = {}

    def g(r, col):
        """Stripped value of a column of the protected list ('' when the column does not exist)."""
        return (r.get(hl.get(col, ""), "") or "").strip()

    for r in rows:
        lists = []
        if g(r, "hd_annex"):
            lists.append(f"HD Annex {g(r, 'hd_annex')}")
        if g(r, "bd_annex_i").lower() == "true":
            lists.append("BD Annex I")
        if g(r, "ospar").lower() == "true":
            lists.append("OSPAR")
        if g(r, "barcelona_annex"):
            lists.append(f"Barcelona Annex {g(r, 'barcelona_annex')}")
        if g(r, "helcom_category"):
            lists.append(f"HELCOM {g(r, 'helcom_category')}")
        if g(r, "other_lists"):
            lists.append(g(r, "other_lists"))
        rec = OrderedDict(aphia_id=g(r, "aphiaid"), scientific_name=g(r, "scientific_name"),
                          name_as_listed=g(r, "name_as_listed"), group=g(r, "group"),
                          lists="; ".join(lists), mpaeu_taxonid=g(r, "mpaeu_taxonid"),
                          has_mpaeu_sdm=g(r, "has_mpaeu_sdm").lower() == "true")
        for col in ("scientific_name", "name_as_listed", "gbif_scientific_name"):
            k = name_key(g(r, col))
            if k and " " in k:
                out.setdefault(k, rec)
    log(f"protected list: {len(rows)} species ({len(out)} names incl. listed names/synonyms) from {path}")
    return out


# ---------------------------------------------------------------------------------------------
# STEP 6: metadata
# ---------------------------------------------------------------------------------------------
META_ALIASES = OrderedDict([
    ("sample", ["sample", "sample_id", "sampleid", "sample_name", "materialsampleid", "eventid", "id"]),
    ("latitude", ["latitude", "lat", "decimallatitude", "decimal_latitude"]),
    ("longitude", ["longitude", "lon", "long", "lng", "decimallongitude", "decimal_longitude"]),
    ("date", ["date", "eventdate", "event_date", "collection_date", "sampling_date"]),
    ("depth", ["depth", "depth_m", "depth_in_meters"]),
    ("min_depth", ["minimumdepthinmeters", "min_depth", "minimum_depth"]),
    ("max_depth", ["maximumdepthinmeters", "max_depth", "maximum_depth"]),
    ("site", ["site", "station", "locality", "location", "site_name"]),
    ("ecosystem", ["ecosystem", "habitat", "biome", "env_broad_scale"]),
    ("coordinate_uncertainty", ["coordinateuncertaintyinmeters", "coordinate_uncertainty", "uncertainty_m"]),
])
DATE_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?([T ]\d{2}:\d{2}(:\d{2})?.*)?(/\d{4}(-\d{2}(-\d{2})?)?.*)?$")


def to_float(value, what, sample):
    """Parse a number from the metadata (empty or NA -> None; a decimal comma such as '54,75' is accepted); anything
    else is a BioError naming the sample.
    """
    if value in ("", None) or str(value).strip().upper() in ("NA", "NAN", "NULL"):
        return None
    try:
        return float(str(value).replace(",", ".") if str(value).count(",") == 1 and "." not in str(value)
                     else value)
    except ValueError:
        raise BioError(f"metadata: sample '{sample}': {what} '{value}' is not a number.")


def load_metadata(path, samples, p):
    """Read and check the sample metadata (CSV, TSV or ;-separated).

    Columns are recognised by name (META_ALIASES, case-insensitive). Errors (exit 1): no sample column, a sample
    listed twice, latitude without longitude, coordinates out of range, a value that is not a number. A date that is
    not ISO 8601 only gives a WARN. Each sample's record gets parsed fields (_lat, _lon, _date, _min_depth,
    _max_depth, _site, _ecosystem, _uncertainty) used for the occurrence records; samples found on only one side
    (table or metadata) are reported. Returns the records, the recognised columns and the column used to group the
    plots.
    """
    header, rows = read_delimited(path)
    lower = {h.lower().replace(" ", "_"): h for h in header}
    cols = OrderedDict()
    for key, aliases in META_ALIASES.items():
        cols[key] = next((lower[a] for a in aliases if a in lower), None)
    if not cols["sample"]:
        raise BioError(f"metadata '{path}': no sample ID column (one of {', '.join(META_ALIASES['sample'])}).")
    if bool(cols["latitude"]) != bool(cols["longitude"]):
        raise BioError(f"metadata '{path}': latitude and longitude must both be given.")
    by_sample = OrderedDict()
    for r in rows:
        s = r[cols["sample"]]
        if not s:
            continue
        if s in by_sample:
            raise BioError(f"metadata: sample '{s}' appears twice.")
        rec = OrderedDict((h, r[h]) for h in header)
        lat = to_float(r.get(cols["latitude"] or "", ""), "latitude", s)
        lon = to_float(r.get(cols["longitude"] or "", ""), "longitude", s)
        if (lat is None) != (lon is None):
            raise BioError(f"metadata: sample '{s}': latitude and longitude must both be given.")
        if lat is not None and not (LATITUDE_RANGE[0] <= lat <= LATITUDE_RANGE[1]
                                    and LONGITUDE_RANGE[0] <= lon <= LONGITUDE_RANGE[1]):
            raise BioError(f"metadata: sample '{s}': coordinates ({lat}, {lon}) out of range "
                           "(latitude -90..90, longitude -180..180, decimal degrees WGS84).")
        date = r.get(cols["date"] or "", "")
        if date and not DATE_RE.match(date):
            log(f"metadata: sample '{s}': date '{date}' is not ISO 8601 (YYYY-MM-DD); copied as is.", "WARN")
        depth = to_float(r.get(cols["depth"] or "", ""), "depth", s)
        dmin = to_float(r.get(cols["min_depth"] or "", ""), "minimum depth", s)
        dmax = to_float(r.get(cols["max_depth"] or "", ""), "maximum depth", s)
        if depth is not None:
            dmin = depth if dmin is None else dmin
            dmax = depth if dmax is None else dmax
        unc = to_float(r.get(cols["coordinate_uncertainty"] or "", ""), "coordinate uncertainty", s)
        rec.update(_lat=lat, _lon=lon, _date=date, _min_depth=dmin, _max_depth=dmax,
                   _site=r.get(cols["site"] or "", ""), _ecosystem=r.get(cols["ecosystem"] or "", ""),
                   _uncertainty=unc)
        by_sample[s] = rec
    missing = [s for s in samples if s not in by_sample]
    extra = [s for s in by_sample if s not in samples]
    if missing:
        log(f"metadata: {len(missing)} sample(s) of the table not in the metadata (occurrences without "
            f"coordinates): {', '.join(missing)}", "WARN")
    if extra:
        log(f"metadata: {len(extra)} sample(s) not in the table (ignored): {', '.join(extra)}", "WARN")
    if len(missing) == len(samples):
        raise BioError(f"metadata '{path}': none of the table's samples ({', '.join(samples[:ERROR_MAX_SAMPLES])}...) "
                       f"is in its '{cols['sample']}' column.")
    group = p["group_column"]
    if group:
        if group not in header:
            raise OptionError(f"group_column '{group}' is not a metadata column ({', '.join(header)}).")
    else:
        group = cols["ecosystem"] or cols["site"]
    log(f"metadata: {len(by_sample)} samples from {path}; columns: " +
        ", ".join(f"{k}={v}" for k, v in cols.items() if v) + (f"; plots grouped by {group}" if group else ""))
    return OrderedDict(path=str(path), columns=cols, by_sample=by_sample, group_column=group,
                       missing=missing, extra=extra)


# ---------------------------------------------------------------------------------------------
# STEP 7: species detections and occurrences
# ---------------------------------------------------------------------------------------------
def slug(text):
    """Text usable inside an identifier: every run of other characters becomes '_' (used to build occurrenceID)."""
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")


def detections(table, parsed, totals, p, refs, out):
    """Step 5: which taxa (species, or genera) were detected in which sample.

      1. keep the ASVs/OTUs with a name at the detection rank
      2. drop those below min_confidence (RDP bootstrap) or min_identity (crest4 best hit)
      3. sum the remaining ASVs per taxon and sample
      4. a taxon is detected in a sample when its reads >= min_reads and
         >= min_relative_abundance % of all reads of the sample
      5. match the names to the protected list and species list (AphiaID, protection lists, MPA Europe taxonid)
    Writes detection/<rank>_reads.tsv, <rank>_presence_absence.tsv, <rank>_detections.tsv and
    protected_species_detected.tsv. Returns the taxa, their order, the detected names and what was left out.
    """
    rank = p["detection_rank"]
    samples = table["samples"]
    ns = len(samples)
    excluded = OrderedDict(no_name_at_rank=0, below_min_confidence=0, below_min_identity=0)
    excluded_reads = OrderedDict((k, 0) for k in excluded)
    conf_unknown = 0
    taxa = OrderedDict()
    for i, (counts, tx) in enumerate(zip(table["counts"], parsed)):
        name = tx["ranks"].get(rank)
        reads = sum(counts)
        if not name:
            excluded["no_name_at_rank"] += 1
            excluded_reads["no_name_at_rank"] += reads
            continue
        conf = tx["confidence"].get(rank)
        if p["min_confidence"] > 0:
            if conf is None:
                conf_unknown += 1
            elif conf < p["min_confidence"]:
                excluded["below_min_confidence"] += 1
                excluded_reads["below_min_confidence"] += reads
                continue
        if p["min_identity"] > 0 and tx["identity"] is not None and tx["identity"] < p["min_identity"]:
            excluded["below_min_identity"] += 1
            excluded_reads["below_min_identity"] += reads
            continue
        t = taxa.setdefault(name, OrderedDict(counts=[0] * ns, asvs=[], ranks=tx["ranks"], confs=[], idents=[],
                                              taxids=set(), best_asv=[None] * ns, best_reads=[0] * ns))
        t["counts"] = [a + b for a, b in zip(t["counts"], counts)]
        t["asvs"].append(i)
        if conf is not None:
            t["confs"].append(conf)
        if tx["identity"] is not None:
            t["idents"].append(tx["identity"])
        if tx["ncbi_taxid"]:
            t["taxids"].add(tx["ncbi_taxid"])
        for j in range(ns):
            if counts[j] > t["best_reads"][j]:
                t["best_reads"][j], t["best_asv"][j] = counts[j], i
    if p["min_confidence"] > 0 and conf_unknown:
        log(f"min_confidence: no bootstrap confidence for {conf_unknown} ASVs/OTUs (not RDP); not filtered by it",
            "WARN")
    # the detection rule: enough reads in absolute terms AND as a share of the sample (totals = all reads of the
    # sample, unrarefied); raising either threshold trades false positives (tag jumps, errors) for missed rare taxa
    for t in taxa.values():
        t["detected"] = [c >= p["min_reads"] and totals[j] > 0 and
                         100.0 * c / totals[j] >= p["min_relative_abundance"] for j, c in enumerate(t["counts"])]
        t["n_detected"] = sum(t["detected"])
    order = sorted(taxa, key=lambda k: (-t_sum(taxa[k]), k))

    species_list, protected = refs.get("species_list"), refs.get("protected")
    for name in order:
        t, k = taxa[name], name_key(name)
        prot = protected.get(k) if protected is not None and rank == "species" else None
        sp = species_list.get(k) if species_list is not None and rank == "species" else None
        t["protected"] = prot
        t["aphia_id"] = (prot or {}).get("aphia_id") or (sp or {}).get("aphia_id") or ""
        t["accepted_name"] = (prot or {}).get("scientific_name") or (sp or {}).get("name") or ""
        mp = (prot or {}).get("mpaeu_taxonid") or ""
        t["mpaeu_taxonid"] = mp if (prot and prot["has_mpaeu_sdm"]) else ((sp or {}).get("aphia_id") or "")
        t["has_mpaeu_sdm"] = bool(t["mpaeu_taxonid"]) if (species_list is not None or protected is not None) else None

    rk = RANKS[:RANKS.index(rank)]
    write_tsv(out / DETECTION_DIR / f"{rank}_reads.tsv", [rank] + rk + ["n_asvs", "total_reads"] + samples,
              [[n] + [taxa[n]["ranks"].get(r, "") for r in rk] + [len(taxa[n]["asvs"]), t_sum(taxa[n])]
               + taxa[n]["counts"] for n in order])
    write_tsv(out / DETECTION_DIR / f"{rank}_presence_absence.tsv", [rank, "n_samples_detected"] + samples,
              [[n, taxa[n]["n_detected"]] + [int(x) for x in taxa[n]["detected"]] for n in order])
    det_header = ["scientificName", "taxonRank"] + rk + [
        "n_asvs", "total_reads", "n_samples_detected", "samples_detected", "max_relative_abundance_percent",
        "mean_confidence", "mean_best_hit_identity", "ncbi_taxid", "aphia_id", "accepted_name", "protected",
        "protection_lists", "mpaeu_taxonid", "has_mpaeu_sdm"]
    det_rows, detected_names = [], []
    for n in order:
        t = taxa[n]
        if not t["n_detected"]:
            continue
        detected_names.append(n)
        rel = [100.0 * c / totals[j] if totals[j] else 0.0 for j, c in enumerate(t["counts"])]
        det_rows.append([n, rank] + [t["ranks"].get(r, "") for r in rk] + [
            len(t["asvs"]), t_sum(t), t["n_detected"],
            ",".join(s for s, d in zip(samples, t["detected"]) if d),
            round(max(rel[j] for j in range(ns) if t["detected"][j]), DETECTION_PERCENT_DECIMALS),
            round(sum(t["confs"]) / len(t["confs"]), CONFIDENCE_DECIMALS) if t["confs"] else "",
            round(sum(t["idents"]) / len(t["idents"]), 2) if t["idents"] else "",
            ";".join(sorted(t["taxids"])), t["aphia_id"], t["accepted_name"],
            "" if protected is None else bool(t["protected"]),
            (t["protected"] or {}).get("lists", ""), t["mpaeu_taxonid"],
            "" if t["has_mpaeu_sdm"] is None else t["has_mpaeu_sdm"]])
    write_tsv(out / DETECTION_DIR / f"{rank}_detections.tsv", det_header, det_rows)
    prot_rows = []
    if protected is not None:
        prot_rows = [[n, taxa[n]["protected"]["scientific_name"], taxa[n]["protected"]["aphia_id"],
                      taxa[n]["protected"]["group"], taxa[n]["protected"]["lists"], taxa[n]["n_detected"],
                      ",".join(s for s, d in zip(samples, taxa[n]["detected"]) if d), t_sum(taxa[n])]
                     for n in detected_names if taxa[n]["protected"]]
        write_tsv(out / DETECTION_DIR / PROTECTED_DETECTED_FILE,
                  ["detected_name", "listed_scientific_name", "aphia_id", "group", "lists", "n_samples_detected",
                   "samples_detected", "total_reads"], prot_rows)
    return OrderedDict(taxa=taxa, order=order, detected=detected_names, excluded_asvs=excluded,
                       excluded_reads=excluded_reads, protected_rows=prot_rows)


def t_sum(t):
    """Total reads of a taxon over all samples."""
    return sum(t["counts"])


DWC_KINGDOM = {"Metazoa": "Animalia", "Viridiplantae": "Plantae"}
DWC_FIELDS = ["occurrenceID", "eventID", "materialSampleID", "basisOfRecord", "occurrenceStatus", "scientificName",
              "scientificNameID", "taxonID", "taxonRank", "kingdom", "phylum", "class", "order", "family", "genus",
              "organismQuantity", "organismQuantityType", "sampleSizeValue", "sampleSizeUnit", "decimalLatitude",
              "decimalLongitude", "geodeticDatum", "coordinateUncertaintyInMeters", "eventDate",
              "minimumDepthInMeters", "maximumDepthInMeters", "locality", "habitat", "samplingProtocol",
              "identificationRemarks", "identificationReferences", "datasetName"]
DNA_FIELDS = ["occurrenceID", "DNA_sequence", "target_gene", "otu_class_appr", "otu_seq_comp_appr", "otu_db",
              "pcr_primer_forward", "pcr_primer_reverse", "asv_ids"]


def occurrences(table, det, totals, found, p, metadata, out):
    """Step 6: Darwin Core occurrence records, one per detected taxon and sample.

    Each detection is joined to its sample's metadata (coordinates, date, depth, site, habitat) and to the method of
    the PEMA run (marker, clustering, classifier, database, primers from parameters_used.json). Writes
    occurrence/occurrences_dwc.csv, dna_derived_data.csv (GBIF/OBIS DNA-derived data extension, with the sample's
    most abundant ASV sequence of the taxon) and sdm_presence_points.csv (records with coordinates only). Returns
    the counts for summary.json.
    """
    samples, rank = table["samples"], p["detection_rank"]
    params = found["params"] or {}
    marker = p["marker_gene"] or params.get("marker_gene") or ""
    clf = found["classifier"]
    clust = params.get("clustering_algo", "")
    if clf == "rdp":
        r = params.get("rdp") or {}
        db, method = str(r.get("database") or ""), f"RDPClassifier 2.13, bootstrap confidence >= {r.get('confidence', '')}"
    elif clf == "crest":
        c = params.get("crest") or {}
        db, method = str(c.get("database") or ""), f"crest4 LCA ({c.get('search_algo', 'blast')})"
    else:
        db, method = "", "taxonomy as given in the input table"
    clust_txt = {"swarm": "Swarm ASVs (PEMA)", "vsearch": "VSEARCH OTUs (PEMA)", "dada2": "DADA2 ASVs (PEMA)"} \
        .get(clust, clust)
    cut = params.get("cutadapt") or {}
    seqs = fasta_dict(found["representatives"]) if found["representatives"] else {}
    parsed_seeds = det["seeds"]
    dataset = p["dataset_name"] or (found["run_dir"].name if found["run_dir"] else Path(p["input"]).stem)
    meta = metadata["by_sample"] if metadata else {}
    rows, dna_rows, sdm_rows = [], [], []
    for name in det["detected"]:
        t = det["taxa"][name]
        for j, s in enumerate(samples):
            if not t["detected"][j]:
                continue
            m = meta.get(s, {})
            occ_id = f"{slug(dataset)}:{slug(s)}:{slug(name)}"
            kingdom = t["ranks"].get("kingdom") or t["ranks"].get("domain") or ""
            sci_id = f"urn:lsid:marinespecies.org:taxname:{t['aphia_id']}" if t["aphia_id"] else ""
            taxid = sorted(t["taxids"])[0] if len(t["taxids"]) == 1 else ""
            conf = f"; mean confidence {sum(t['confs']) / len(t['confs']):.2f}" if t["confs"] else ""
            ident = f"; best-hit identity {sum(t['idents']) / len(t['idents']):.1f}%" if t["idents"] else ""
            rows.append([
                occ_id, s, s, "MaterialSample", "present", name, sci_id,
                f"NCBI:txid{taxid}" if taxid else "", rank, DWC_KINGDOM.get(kingdom, kingdom),
                t["ranks"].get("phylum", ""), t["ranks"].get("class", ""), t["ranks"].get("order", ""),
                t["ranks"].get("family", ""), t["ranks"].get("genus", ""),
                t["counts"][j], "DNA sequence reads", totals[j], "DNA sequence reads",
                m.get("_lat"), m.get("_lon"), "WGS84" if m.get("_lat") is not None else "",
                m.get("_uncertainty"), m.get("_date", ""), m.get("_min_depth"), m.get("_max_depth"),
                m.get("_site", ""), m.get("_ecosystem", ""),
                f"eDNA metabarcoding ({marker}), PEMA / pema_edna.py".replace(" ()", ""),
                f"{method}{conf}{ident}; {len(t['asvs'])} ASV/OTU(s); detection: >= {p['min_reads']} reads and "
                f">= {p['min_relative_abundance']}% of the sample",
                f"{clf} {db}".strip(), dataset])
            best = t["best_asv"][j]
            asv_ids = [table["ids"][i] for i in t["asvs"] if table["counts"][i][j] > 0]
            dna_rows.append([occ_id, seqs.get(parsed_seeds[best], "") if best is not None else "", marker,
                             clust_txt, method, db, cut.get("forward_primer") or "", cut.get("reverse_primer") or "",
                             ";".join(asv_ids)])
            if m.get("_lat") is not None:
                sdm_rows.append([name, t["aphia_id"], t["mpaeu_taxonid"], m["_lon"], m["_lat"], m.get("_date", ""),
                                 s, t["counts"][j]])
    write_tsv(out / OCCURRENCE_DIR / OCCURRENCES_FILE, DWC_FIELDS, rows, delimiter=",")
    write_tsv(out / OCCURRENCE_DIR / DNA_DERIVED_FILE, DNA_FIELDS, dna_rows, delimiter=",")
    write_tsv(out / OCCURRENCE_DIR / SDM_POINTS_FILE,
              ["scientificName", "aphia_id", "mpaeu_taxonid", "decimalLongitude", "decimalLatitude", "eventDate",
               "sampleID", "reads"], sdm_rows, delimiter=",")
    with_coords = sum(1 for r in rows if r[DWC_FIELDS.index("decimalLatitude")] is not None)
    if rows and not with_coords:
        log("occurrences have no coordinates: give --metadata with latitude/longitude for SDM/OBIS/GBIF use", "WARN")
    return OrderedDict(records=len(rows), with_coordinates=with_coords, sdm_points=len(sdm_rows),
                       marker_gene=marker, dataset_name=dataset)


# ---------------------------------------------------------------------------------------------
# STEP 8: plots
# ---------------------------------------------------------------------------------------------
def plt_setup():
    """Import matplotlib with the non-interactive Agg backend (no display needed) and set a quiet plot style; raises
    ImportError when matplotlib is missing.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.size": PLOT_FONT_SIZE, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
        "ytick.color": MUTED, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID_COLOR, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "legend.frameon": False, "savefig.dpi": PLOT_DPI, "figure.facecolor": "white", "axes.facecolor": "white"})
    return plt


def group_colors(samples, metadata):
    """sample -> (colour, marker, group); one hue per group (at most 8), else a single hue."""
    gcol = metadata["group_column"] if metadata else None
    groups = [metadata["by_sample"].get(s, {}).get(gcol, "") or "n/a" for s in samples] if gcol else [""] * len(samples)
    uniq = list(OrderedDict.fromkeys(groups))
    if not gcol or len(uniq) > len(PALETTE):
        return {s: (PALETTE[0], "o", "") for s in samples}, []
    style = {g: (PALETTE[i], MARKERS[i]) for i, g in enumerate(uniq)}
    return {s: style[g] + (g,) for s, g in zip(samples, groups)}, [(g,) + style[g] for g in uniq]


def plot_composition(comp, rank, samples, totals, p, path):
    """Stacked bar chart of the relative abundance at `rank`: the top_taxa taxa (by mean relative abundance) in fixed
    palette order, then 'Other' and 'Not assigned at <rank>' in greys.
    """
    plt = plt_setup()
    agg = comp[rank]
    named = [k for k in agg if k != UNASSIGNED]
    mean_rel = {k: sum(agg[k]["relative"]) / len(samples) for k in named}
    top = sorted(named, key=lambda k: -mean_rel[k])[:p["top_taxa"]]
    other = [k for k in named if k not in top]
    series = [(k, PALETTE[i], [agg[k]["relative"][j] for j in range(len(samples))]) for i, k in enumerate(top)]
    if other:
        series.append((f"Other ({len(other)} taxa)", OTHER_COLOR,
                       [sum(agg[k]["relative"][j] for k in other) for j in range(len(samples))]))
    if UNASSIGNED in agg:
        series.append((f"Not assigned at {rank}", UNASSIGNED_COLOR, agg[UNASSIGNED]["relative"]))
    fig, ax = plt.subplots(figsize=(max(4.5, 1.0 + 0.55 * len(samples)) + 3.2, 4.2))
    bottom = [0.0] * len(samples)
    x = list(range(len(samples)))
    for label, color, vals in series:
        ax.bar(x, vals, bottom=bottom, color=color, width=0.7, edgecolor="white", linewidth=1.0, label=label)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_xticks(x)
    ax.set_xticklabels([f"{s}\n{totals[j]:,} reads" for j, s in enumerate(samples)],
                       rotation=0 if len(samples) <= UPRIGHT_LABELS_MAX_COMPOSITION else LABEL_ROTATION,
                       ha="center" if len(samples) <= UPRIGHT_LABELS_MAX_COMPOSITION else "right")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Relative abundance (% of reads)")
    ax.grid(axis="x", visible=False)
    ax.set_title(f"Community composition by {rank} (top {len(top)})", loc="left", fontsize=TITLE_FONT_SIZE)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], [l if len(l) < LEGEND_LABEL_MAX_CHARS else l[:LEGEND_LABEL_MAX_CHARS - 3] + "..." for l in labels[::-1]],
              loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=SMALL_FONT_SIZE)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def plot_alpha(div, metadata, path):
    """Four panels (richness, Chao1, Shannon, Simpson) with one point per sample, coloured and shaped by the metadata
    group.
    """
    plt = plt_setup()
    samples = div["samples"]
    style, legend = group_colors(samples, metadata)
    if legend:
        samples = sorted(samples, key=lambda s: ([g for g, _, _ in legend].index(style[s][2]), samples.index(s)))
    metrics = [("richness", "Observed richness"), ("chao1", "Chao1"), ("shannon", "Shannon (ln)"),
               ("simpson", "Simpson (1 - D)")]
    fig, axes = plt.subplots(1, 4, figsize=(max(9, 1.2 * len(samples) + 6), 3.4))
    x = list(range(len(samples)))
    for ax, (key, title) in zip(axes, metrics):
        vals = [div["alpha"][s][key] for s in samples]
        ax.vlines(x, 0, vals, color=STEM_COLOR, linewidth=2)
        for xi, s, v in zip(x, samples, vals):
            ax.scatter([xi], [v], s=48, color=style[s][0], marker=style[s][1], edgecolor="white", linewidth=1.5,
                       zorder=3)
        ax.set_title(title, loc="left", fontsize=PANEL_TITLE_FONT_SIZE)
        ax.set_xticks(x)
        ax.set_xticklabels(samples, rotation=0 if len(samples) <= UPRIGHT_LABELS_MAX_ALPHA else LABEL_ROTATION,
                           ha="center" if len(samples) <= UPRIGHT_LABELS_MAX_ALPHA else "right", fontsize=SMALL_FONT_SIZE)
        ax.set_ylim(bottom=0)
        ax.set_xlim(-0.6, len(samples) - 0.4)
        ax.grid(axis="x", visible=False)
    unit ="ASVs/OTUs" if div["info"]["level"] == "asv" else div["info"]["level"]
    rare = f", rarefied to {div['info']['rarefaction_depth']:,} reads" if div["info"]["rarefied"] else ""
    fig.suptitle(f"Alpha diversity ({unit}{rare})", x=0.01, ha="left", fontsize=TITLE_FONT_SIZE)
    if legend:
        handles = [plt.Line2D([], [], marker=m, color=c, linestyle="", markersize=7) for g, c, m in legend]
        fig.legend(handles, [g for g, _, _ in legend], loc="upper right", ncol=min(len(legend), 4), fontsize=SMALL_FONT_SIZE,
                   title=metadata["group_column"], title_fontsize=SMALL_FONT_SIZE)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(path)
    plt.close(fig)


def plot_pcoa(div, name, title, metadata, path):
    """Scatter plot of the first two PCoA axes of one distance (axis labels give the % of variance), samples labelled
    and grouped as in plot_alpha().
    """
    plt = plt_setup()
    pc = div["beta"][name]["pcoa"]
    samples = div["samples"]
    coords = pc["coordinates"]
    expl = pc["explained_percent"]
    style, legend = group_colors(samples, metadata)
    fig, ax = plt.subplots(figsize=FIGSIZE_PCOA)
    xs = [c[0] if len(c) > 0 else 0.0 for c in coords]
    ys = [c[1] if len(c) > 1 else 0.0 for c in coords]
    for s, xv, yv in zip(samples, xs, ys):
        ax.scatter([xv], [yv], s=64, color=style[s][0], marker=style[s][1], edgecolor="white", linewidth=2,
                   zorder=3)
    if len(samples) <= PCOA_LABELS_MAX_SAMPLES:
        for s, xv, yv in zip(samples, xs, ys):
            ax.annotate(s, (xv, yv), textcoords="offset points", xytext=(6, 5), fontsize=ANNOTATION_FONT_SIZE, color=MUTED)
    ax.axhline(0, color=AXIS_ZERO_COLOR, linewidth=0.8, zorder=1)
    ax.axvline(0, color=AXIS_ZERO_COLOR, linewidth=0.8, zorder=1)
    ax.set_xlabel(f"PCoA 1 ({expl[0]:.1f} %)" if expl else "PCoA 1")
    ax.set_ylabel(f"PCoA 2 ({expl[1]:.1f} %)" if len(expl) > 1 else "PCoA 2 (no variance: 2 samples)")
    ax.set_title(f"{title} PCoA ({len(samples)} samples)", loc="left", fontsize=TITLE_FONT_SIZE)
    if legend:
        handles = [plt.Line2D([], [], marker=m, color=c, linestyle="", markersize=7) for g, c, m in legend]
        ax.legend(handles, [g for g, _, _ in legend], title=metadata["group_column"], fontsize=SMALL_FONT_SIZE, title_fontsize=SMALL_FONT_SIZE,
                  loc="best")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def plot_rarefaction(div, path):
    """Expected richness against the number of reads sampled, one line per sample; a dashed line marks the rarefaction
    depth when --rarefy is used.
    """
    plt = plt_setup()
    curves = div["curves"]
    fig, ax = plt.subplots(figsize=FIGSIZE_RAREFACTION)
    many = len(curves) > len(PALETTE)
    for i, (s, pts) in enumerate(curves.items()):
        color = MANY_CURVES_COLOR if many else PALETTE[i]
        ax.plot([0] + [d for d, _ in pts], [0] + [e for _, e in pts], color=color, linewidth=2 if not many else 1.2,
                label=None if many else s)
        if pts:
            ax.annotate(s, pts[-1], textcoords="offset points", xytext=(4, 0), fontsize=ANNOTATION_FONT_SIZE, color=MUTED,
                        va="center")
    if div["info"]["rarefied"]:
        ax.axvline(div["info"]["rarefaction_depth"], color=MUTED, linestyle="--", linewidth=1)
    ax.set_xlabel("Reads sampled")
    unit = "ASVs/OTUs" if div["info"]["level"] == "asv" else f"{div['info']['level']} taxa"
    ax.set_ylabel(f"Expected {unit}")
    ax.set_title("Rarefaction curves (Hurlbert)", loc="left", fontsize=TITLE_FONT_SIZE)
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    if not many:
        ax.legend(fontsize=SMALL_FONT_SIZE, loc="lower right")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def make_plots(comp, div, samples, totals, p, metadata, out):
    """Write all plots to <outdir>/plots/ and return their paths (none, with a WARN, when matplotlib is missing)."""
    try:
        plt_setup()
    except ImportError:
        log("matplotlib not installed: no plots (pip install matplotlib)", "WARN")
        return []
    pdir = out / PLOTS_DIR
    pdir.mkdir(parents=True, exist_ok=True)
    made = []
    for rank in p["plot_ranks"].split(","):
        if rank:
            f = pdir / f"composition_{rank}.png"
            plot_composition(comp, rank, samples, totals, p, f)
            made.append(f)
    if div["alpha"]:
        f = pdir / ALPHA_PLOT_FILE
        plot_alpha(div, metadata, f)
        made.append(f)
    for name, title in (("braycurtis", "Bray-Curtis"), ("jaccard", "Jaccard")):
        if div["beta"][name]["pcoa"] and div["beta"][name]["pcoa"]["coordinates"] \
                and len(div["beta"][name]["pcoa"]["explained_percent"]) > 0:
            f = pdir / f"pcoa_{name}.png"
            plot_pcoa(div, name, title, metadata, f)
            made.append(f)
    if div["curves"]:
        f = pdir / RAREFACTION_PLOT_FILE
        plot_rarefaction(div, f)
        made.append(f)
    return made


# ---------------------------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------------------------
def nan_to_none(x):
    """JSON-friendly value: NaN -> None (null in JSON), floats rounded to DECIMALS decimals."""
    if isinstance(x, float) and math.isnan(x):
        return None
    if isinstance(x, float):
        return round(x, DECIMALS)
    return x


def run(p, started):
    """The whole analysis, in order: input -> ranks -> composition -> diversity -> detections -> occurrences -> plots
    -> consistency checks -> summary.json and summary.csv. Raises BioError/OptionError for bad input; returns the
    summary dict.
    """
    out = Path(p["outdir"])
    step("Input")
    found = locate_inputs(p)
    table = read_abundance_table(found["table"])
    samples = table["samples"]
    log(f"{found['table']}: {len(table['ids'])} {table['id_label']}s x {len(samples)} samples "
        f"({', '.join(samples[:LOG_MAX_SAMPLES])}{'...' if len(samples) > LOG_MAX_SAMPLES else ''}), classifier {found['classifier']}")
    parsed = parse_taxonomy(table, found, p)

    metadata = load_metadata(p["metadata"], samples, p) if p["metadata"] else None
    refs = OrderedDict()
    if p["species_list"]:
        refs["species_list"] = load_species_list(p["species_list"])
    if p["protected_list"]:
        refs["protected"] = load_protected_list(p["protected_list"])

    asv_rows = []
    for i, tx in enumerate(parsed):
        asv_rows.append([table["ids"][i], tx["seed"] or "", sum(table["counts"][i])]
                        + [tx["ranks"].get(r, "") for r in RANKS]
                        + [tx["confidence"].get(r, "") for r in RANKS]
                        + [round(tx["identity"], 2) if tx["identity"] is not None else "", tx["ncbi_taxid"],
                           tx["method"], table["taxonomy"][i]])
    write_tsv(out / ASV_RANKS_FILE, ["id", "seed", "total_reads"] + RANKS
              + [f"{r}_confidence" for r in RANKS] + ["best_hit_identity", "ncbi_taxid", "rank_method",
                                                      "Taxonomy"], asv_rows)

    step("Community composition")
    comp, assigned_share, totals, comp_ok = composition(table, parsed, out)
    for r in ("phylum", "class", "family", "genus", "species"):
        log(f"reads assigned at {r}: " + ", ".join(f"{s} {v}%" for s, v in assigned_share[r].items()))

    step("Diversity")
    div = diversity(table, parsed, comp, p, out, metadata)
    for s, m in div["alpha"].items():
        log(f"{s}: {m['reads']} reads, richness {m['richness']}, Chao1 {m['chao1']:.1f}, "
            f"Shannon {m['shannon']:.3f}, Simpson {m['simpson']:.3f}")
    min_olig = (found["params"] or {}).get("min_oligotons")
    if min_olig and int(min_olig) > 1 and div["info"]["level"] == "asv":
        log(f"the PEMA run removed ASVs with fewer than {min_olig} reads in all samples (min_oligotons): "
            "singletons are rare, so Chao1 is close to the observed richness and underestimates it", "WARN")

    step("Species detection")
    det = detections(table, parsed, totals, p, refs, out)
    det["seeds"] = [tx["seed"] for tx in parsed]
    rank = p["detection_rank"]
    log(f"{len(det['order'])} {rank} names, {len(det['detected'])} detected in >= 1 sample "
        f"(>= {p['min_reads']} reads, >= {p['min_relative_abundance']}% of the sample); "
        f"left out: " + ", ".join(f"{k} {v} ASVs" for k, v in det["excluded_asvs"].items()))
    if det["protected_rows"]:
        log(f"protected species detected: " + ", ".join(f"{r[0]} ({r[4]})" for r in det["protected_rows"]))

    step("Occurrences")
    occ = occurrences(table, det, totals, found, p, metadata, out)
    log(f"{occ['records']} occurrence records ({occ['with_coordinates']} with coordinates) -> "
        f"{out / OCCURRENCE_DIR / OCCURRENCES_FILE}")

    plots = []
    if p["plots"]:
        step("Plots")
        plots = make_plots(comp, div, samples, totals, p, metadata, out)
        log(f"{len(plots)} plots in {out / 'plots'}")

    # consistency checks (as pema_edna.py's run_summary.json)
    checks = OrderedDict()
    checks["rank_totals_match_sample_totals"] = comp_ok
    checks["relative_abundance_sums_to_100"] = all(
        abs(sum(comp[r][k]["relative"][j] for k in comp[r]) - 100.0) < CHECK_PERCENT_TOL
        for r in RANKS for j in range(len(samples)) if totals[j] > 0)
    checks["beta_matrices_symmetric_and_in_range"] = all(
        all(abs(m[i][j] - m[j][i]) < CHECK_DISTANCE_TOL and 0 <= m[i][j] <= 1 + CHECK_DISTANCE_TOL and m[i][i] == 0
            for i in range(len(m)) for j in range(len(m)))
        for m in (div["beta"][b]["matrix"] for b in div["beta"]))
    checks["alpha_richness_not_above_units"] = all(m["richness"] <= div["info"]["units"] for m in div["alpha"].values())
    if div["info"]["rarefied"]:
        checks["rarefied_samples_have_equal_depth"] = all(
            m["reads"] == div["info"]["rarefaction_depth"] for m in div["alpha"].values())
    checks["detection_reads_not_above_sample_totals"] = all(
        sum(det["taxa"][n]["counts"][j] for n in det["order"]) <= totals[j] for j in range(len(samples)))
    checks["occurrences_match_detections"] = occ["records"] == sum(det["taxa"][n]["n_detected"] for n in det["order"])
    if table["ids"] and found["run_summary"] and found["run_summary"].get("reads_in_clusters") is not None:
        checks["total_reads_match_pema_run_summary"] = sum(totals) == found["run_summary"]["reads_in_clusters"]

    top_phyla = OrderedDict()
    for j, s in enumerate(samples):
        agg = comp["phylum"]
        best = sorted((k for k in agg if k != UNASSIGNED), key=lambda k: -agg[k]["relative"][j])[:SUMMARY_TOP_PHYLA]
        top_phyla[s] = OrderedDict((k, round(agg[k]["relative"][j], 2)) for k in best if agg[k]["relative"][j] > 0)
    detected_info = []
    for n in det["detected"]:
        t = det["taxa"][n]
        detected_info.append(OrderedDict([
            ("name", n), ("samples", [s for s, d in zip(samples, t["detected"]) if d]), ("reads", t_sum(t)),
            ("aphia_id", t["aphia_id"] or None), ("mpaeu_taxonid", t["mpaeu_taxonid"] or None),
            ("protected_lists", (t["protected"] or {}).get("lists") or None)]))
    sdm_ids = sorted({t["mpaeu_taxonid"] for t in det["taxa"].values() if t["n_detected"] and t["mpaeu_taxonid"]},
                     key=lambda x: int(x) if str(x).isdigit() else 0)
    summary = OrderedDict([
        ("edna_biodiversity_version", __version__),
        ("finished", _dt.datetime.now().isoformat(timespec="seconds")),
        ("runtime_seconds", round(time.time() - started, 1)),
        ("parameters", p),
        ("inputs", OrderedDict((k, str(v) if isinstance(v, Path) else v) for k, v in found.items()
                               if k not in ("params", "run_summary"))),
        ("pema_run", OrderedDict((k, (found["params"] or {}).get(k)) for k in
                                 ("marker_gene", "clustering_algo", "classifier", "min_oligotons"))
         if found["params"] else None),
        ("units", OrderedDict(id_label=table["id_label"], n=len(table["ids"]), total_reads=sum(totals))),
        ("rank_method_counts", dict(sorted(
            {m: sum(1 for t in parsed if t["method"] == m) for m in {t["method"] for t in parsed}}.items()))),
        ("samples", OrderedDict((s, OrderedDict([
            ("reads", totals[j]),
            ("asvs", sum(1 for c in table["counts"] if c[j] > 0)),
            ("alpha", OrderedDict((k, nan_to_none(v)) for k, v in div["alpha"][s].items()) if s in div["alpha"]
             else None),
            ("top_phyla_percent", top_phyla[s]),
            (f"{rank}_detected", sum(1 for n in det["detected"] if det["taxa"][n]["detected"][j])),
            ("metadata", OrderedDict((k, metadata["by_sample"][s].get(k)) for k in
                                     ("_lat", "_lon", "_date", "_min_depth", "_site", "_ecosystem"))
             if metadata and s in metadata["by_sample"] else None),
        ])) for j, s in enumerate(samples))),
        ("assigned_reads_percent_by_rank", assigned_share),
        ("diversity", OrderedDict([
            ("info", div["info"]),
            ("braycurtis", OrderedDict(samples=div["samples"],
                                       matrix=[[round(x, DECIMALS) for x in r] for r in div["beta"]["braycurtis"]["matrix"]],
                                       pcoa_explained_percent=(div["beta"]["braycurtis"]["pcoa"] or {})
                                       .get("explained_percent"))),
            ("jaccard", OrderedDict(samples=div["samples"],
                                    matrix=[[round(x, DECIMALS) for x in r] for r in div["beta"]["jaccard"]["matrix"]],
                                    pcoa_explained_percent=(div["beta"]["jaccard"]["pcoa"] or {})
                                    .get("explained_percent"))),
        ])),
        ("detection", OrderedDict([
            ("rank", rank), ("names", len(det["order"])), ("detected", len(det["detected"])),
            ("excluded_asvs", det["excluded_asvs"]), ("excluded_reads", det["excluded_reads"]),
            ("detected_taxa", detected_info),
            ("protected_species_detected", [r[0] for r in det["protected_rows"]] if "protected" in refs else None),
            ("mpaeu_sdm_taxonids", sdm_ids if refs else None),
        ])),
        ("occurrences", occ),
        ("plots", [str(f.relative_to(out)) for f in plots]),
        ("warnings", WARNINGS),
        ("checks", checks),
        ("all_checks_passed", all(checks.values())),
    ])
    with open(out / SUMMARY_JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=str)
    # flat per-sample summary
    alpha_keys = ["richness", "chao1", "shannon", "simpson", "inverse_simpson", "pielou_evenness", "goods_coverage"]
    rows = []
    for j, s in enumerate(samples):
        a = div["alpha"].get(s, {})
        m = metadata["by_sample"].get(s, {}) if metadata else {}
        rows.append([s, totals[j], sum(1 for c in table["counts"] if c[j] > 0)] + [a.get(k) for k in alpha_keys]
                    + [sum(1 for n in det["detected"] if det["taxa"][n]["detected"][j]),
                       m.get("_lat"), m.get("_lon"), m.get("_date", ""), m.get("_site", ""), m.get("_ecosystem", "")])
    write_tsv(out / SUMMARY_CSV_FILE, ["sample", "reads", "asvs"] + alpha_keys
              + [f"{rank}_detected", "latitude", "longitude", "date", "site", "ecosystem"], rows, delimiter=",")
    return summary


def main(argv=None, environ=None):
    """Entry point: parse the options, run the analysis and turn the outcome into an exit code.

    0 = ok, 1 = input error, 2 = invalid option, 3 = finished but a consistency check failed. Errors are logged as
    one ERROR line; an unexpected exception also writes its traceback to the log. `environ` lets the tests pass
    their own environment variables.
    """
    global LOG_HANDLE
    started = time.time()
    WARNINGS.clear()
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as e:              # argparse: 2 for a bad option, 0 for --help/--version
        return e.code if isinstance(e.code, int) else EXIT_OPTION
    try:
        p = resolve_params(args, environ)
        if args.print_config:
            print(json.dumps(p, indent=2))
            return EXIT_OK
        out = Path(p["outdir"])
        out.mkdir(parents=True, exist_ok=True)
        LOG_HANDLE = open(out / LOG_FILE, "w", encoding="utf-8")
        log(f"edna_biodiversity {__version__}: input {p['input']}, outdir {out}")
        with open(out / PARAMS_FILE, "w") as f:
            json.dump(p, f, indent=2)
        summary = run(p, started)
        step("Done")
        for name, ok in summary["checks"].items():
            log(f"check {name}: {'OK' if ok else 'FAILED'}", "INFO" if ok else "WARN")
        log(f"results in {out}: summary.json, composition/, diversity/, detection/, occurrence/, plots/")
        return EXIT_OK if summary["all_checks_passed"] else EXIT_CHECKS
    except OptionError as e:
        log(str(e), "ERROR")
        return EXIT_OPTION
    except BioError as e:
        log(str(e), "ERROR")
        return EXIT_ERROR
    except Exception as e:  # unexpected: still a clear ERROR line, traceback in the log
        import traceback
        log(f"{type(e).__name__}: {e}", "ERROR")
        if LOG_HANDLE:
            LOG_HANDLE.write(traceback.format_exc())
        return EXIT_ERROR
    finally:
        if LOG_HANDLE:
            LOG_HANDLE.close()
            LOG_HANDLE = None


if __name__ == "__main__":
    sys.exit(main())
