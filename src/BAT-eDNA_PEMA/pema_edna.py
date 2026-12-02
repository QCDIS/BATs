#!/usr/bin/env python3
"""
pema_edna.py - PEMA's eDNA metabarcoding analysis in a single Python file.

A standalone re-implementation of the orchestration of the PEMA Nextflow pipeline
(https://github.com/hariszaf/pema, pema.nf v3.0.0): the same steps, the same external tools
and the same output files, driven by one Python process instead of Nextflow.

    raw read pairs
      -> [cutadapt]             primer removal (marker_gene ITS, or cutadapt.enabled: true)
      -> fastp                  quality control + merging of the pairs (filtering only, for DADA2)
      -> VSEARCH dereplication  per sample, SHA1 hashing, amplicon contingency table
      -> Swarm ASVs | VSEARCH OTUs | DADA2 ASVs  (+ oligoton removal)
      -> crest4 | RDPClassifier taxonomy assignment
      -> [NCBI Taxonomy]        optional mapping of the taxa to NCBI Taxonomy ids
      -> tax_assigned_table.tsv (ASV/OTU x sample abundances + Taxonomy)

Parameters come from a YAML/JSON file with the same layout as PEMA's pema.yaml (--config),
overridden by command-line options (e.g. --raw-reads, --clustering-algo) and by any number of
--set section.key=value. Run with --help, or --print-config to see the resolved parameters.

Usage:
    python pema_edna.py --config pema.yaml
    python pema_edna.py --raw-reads reads/ --marker-gene 16S --classifier rdp --set rdp.database=16srrna

How to read this file (top to bottom = the order of a run; main() at the end ties it together):
    DEFAULT PARAMETERS        DEFAULTS: every parameter with PEMA's default (None = not passed to the tool)
    LOGGING AND SUBPROCESSES  log(), step(), run(): every external tool goes through run(), its stderr to the log
    PARAMETERS                config file + CLI + --set -> resolve_params(): checks and PEMA's rules between them
    INPUT READ PAIRS          find_read_pairs(): <sample>_R1/_R2.fastq[.gz] -> [(sample, R1, R2)]
    STEP 1   cutadapt         primer removal (ITS, or cutadapt.enabled)
    STEP 2   fastp            quality control + merging of each read pair
    STEP 3   VSEARCH + SHA1   dereplication; every distinct sequence is named by its SHA1 hash from here on
    STEP 4   a/b/c            ASVs (Swarm) | OTUs (VSEARCH) | ASVs (DADA2): the ASV/OTU x sample read table
    STEP 5   a/b              taxonomy of each ASV/OTU: crest4 | RDPClassifier -> tax_assigned_table.tsv
    STEP 6   NCBI             optional: NCBI Taxonomy ids for the assigned taxa
    SUMMARY                   run_summary.json with consistency checks between the output files

Data passed between the steps:
    samples   [(sample, read1_path, read2_path), ...]   (after fastp: [(sample, merged_path), ...])
    amp       dict from dereplicate_and_hash(): per_sample {sample: {hash: reads}}, totals, sequences, order
    clusters  dict from run_swarm / run_vsearch_otus / run_dada2: paths of the ASV/OTU tables and representative
              sequences, id_col ('ASV' or 'OTU'), expected_total (reads the clustering tool reported)
    p         the resolved parameters (pema.yaml layout); written to <outdir>/parameters_used.json

The result most users want: <outdir>/<crest|rdp>_assignment/tax_assigned_table.tsv (ASV/OTU, reads per sample,
Taxonomy). edna_biodiversity.py (same folder) turns it into diversity, species detections and occurrence records.
"""

import argparse
import copy
import csv
import datetime as _dt
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

__version__ = "1.0.0"
PEMA_VERSION = "3.0.0"

# ---------------------------------------------------------------------------------------------
# DEFAULT PARAMETERS (layout and defaults of pema.yaml / pema.nf)
# A value of None means "not passed to the tool": the tool's own default applies.
# ---------------------------------------------------------------------------------------------
DEFAULTS = {
    "raw_reads": None,
    "marker_gene": None,
    "threads": 3,
    "outdir": "results",
    "clustering_algo": "swarm",
    "classifier": "crest",
    "min_oligotons": 5,
    "keep_work": False,
    "cutadapt": {
        "enabled": None,            # None: only for marker_gene ITS (as PEMA); true/false to force
        "forward_primer": None,
        "reverse_primer": None,
        # any other cutadapt long option, e.g. minimum-length: 50, discard-untrimmed: true
    },
    "fastp": {
        # any fastp long option (without the leading --); None/false = not passed
        "detect_adapter_for_pe": None,
        "adapter_sequence": None,
        "adapter_sequence_r2": None,
        "correction": None,
        "overlap_len_require": None,
        "overlap_diff_limit": None,
        "overrepresentation_analysis": None,
        "overrepresentation_sampling": None,
        "overlap_diff_percent_limit": None,
        "low_complexity_filter": None,
        "complexity_threshold": None,
        "disable_length_filtering": None,
        "length_limit": None,
        "length_required": None,
        "n_base_limit": None,
        "cut_front": None,
        "cut_front_mean_quality": None,
        "cut_front_window_size": None,
        "cut_tail": None,
        "cut_tail_window_size": None,
        "cut_tail_mean_quality": None,
        "cut_right": None,
        "cut_right_window_size": None,
        "cut_right_mean_quality": None,
        "trim_poly_g": None,
        "poly_g_min_len": None,
        "disable_trim_poly_g": None,
    },
    "swarm": {
        "differences": 1,
        "fastidious": True,
        "boundary": 2,
        "ceiling": None,
        "bloom-bits": 16,
        "match-reward": None,
        "mismatch-penalty": None,
        "gap-opening-penalty": None,
        "gap-extension-penalty": None,
    },
    "vsearch": {
        "threshold": 0.97,
        "min_oligotons": None,      # None: the global min_oligotons
    },
    "dada2": {
        "trunc_len_forward": None,
        "trunc_len_reverse": None,
        "pool": False,
        "min_overlap": 12,
        "max_mismatch": 0,
        "chimera_method": "consensus",
        "nbases": 1e8,
    },
    "crest": {
        "database": "silvamod138pr2",
        "mount_crest_dbs": None,
        "download_url": "https://zenodo.org/records/23298141/files",
        "search_algo": "blast",
        "min_score": None,          # None: CREST_DEFAULT_MIN_SCORE (155 for blast, 0.75 for vsearch)
        "min_smlrty": True,
        "score_drop": 2.0,
        "threads": None,            # None: the global threads
        "train": {"taxonomy": None, "sequences": None},
    },
    "rdp": {
        "database": None,
        "databases_dir": None,
        "download_url": "https://zenodo.org/records/23298141/files",
        "confidence": 0.8,
        "memory": "8 GB",
        "train": {"taxonomy": None, "sequences": None, "rename_duplicates": False, "memory": "16 GB"},
    },
    "ncbi_taxonomy": {
        "get_ncbi_taxonomy": False,
        "ncbi_api_key": None,
        "max_parallel": None,
        "sleep": 0.4,
    },
}

MARKERS = ["16S", "18S", "12S", "COI", "ITS"]
CLUSTERING = ["swarm", "vsearch", "dada2"]
CLASSIFIERS = ["crest", "rdp"]
CREST_BUILTIN_DBS = ["ssuome", "silvamod138pr2", "mitofish", "midori253darn"]
PEMA_CREST_DBS = {"unite2025": "unite2025"}                      # downloaded from download_url
PEMA_RDP_DBS = {"12S_v200": "12S_v200", "12S_v2.0.0": "12S_v200", "midori_1": "midori_1", "midori_2": "midori_2"}
RDP_BUILTIN_GENES = ["16srrna", "fungallsu", "fungalits_warcup", "fungalits_unite"]  # shipped with RDPClassifier 2.13
NCBI_DATASETS_API = "https://api.ncbi.nlm.nih.gov/datasets/v2"

# ---------------------------------------------------------------------------------------------
# FIXED SETTINGS: limits, retries and file-format facts used by the steps below. These are not user
# parameters (those are in DEFAULTS); they are gathered here so that every number in the code has a name.
# ---------------------------------------------------------------------------------------------
# crest4 --min_score when crest.min_score is not set, per crest.search_algo (PEMA's defaults)
CREST_DEFAULT_MIN_SCORE = {"blast": 155.0, "vsearch": 0.75}
# Building a CREST database (as make_new_crest_db.py): minimum similarity of a hit per tree depth,
# CREST_SMLRTY_DEEPEST at the deepest level, CREST_SMLRTY_STEP less for each level up, 0 for the top levels
CREST_SMLRTY_DEEPEST = 0.99
CREST_SMLRTY_STEP = 0.02
CREST_SMLRTY_FREE_LEVELS = 3            # depths 0, 1, 2 (root, domain, ...) get 0
NEWICK_RECURSION_LIMIT = 10000          # the Newick writer recurses once per taxonomy level

# NCBI Taxonomy (Datasets API) rate limits: requests at once, and seconds between requests of one worker
NCBI_MAX_PARALLEL_WITH_KEY, NCBI_MAX_PARALLEL_NO_KEY = 4, 2
NCBI_MIN_SLEEP_WITH_KEY, NCBI_MIN_SLEEP_NO_KEY = 0.1, 0.4
NCBI_TIMEOUT_S = 60                     # per request
NCBI_RETRIES = 3                        # extra attempts after a rate-limit / server / network error
NCBI_RETRY_BACKOFF_S = 2                # pause before retry n = n * NCBI_RETRY_BACKOFF_S seconds
NCBI_RETRY_HTTP_CODES = (429, 500, 502, 503, 504)
NCBI_ERROR_TEXT_CHARS = 500             # characters of an unexpected NCBI response kept in the error report

# Reference database downloads (crest.download_url, rdp.download_url)
DOWNLOAD_ATTEMPTS = 10
DOWNLOAD_RETRY_WAIT_S = 10
DOWNLOAD_TIMEOUT_S = 120
DOWNLOAD_CHUNK_BYTES = 1 << 20          # 1 MiB
USER_AGENT = "bmd-bat-edna-pema"        # sent with every HTTP request

# Tools
JAVA_HEAP_FRACTION = 0.9                # RDPClassifier's Java heap (-Xmx): this share of rdp.memory / rdp.train.memory
JAVA_MIN_HEAP_MB = 512                  # ... but at least this
FASTP_MAX_THREADS = 16                  # fastp uses at most 16 worker threads
FASTQ_LINES_PER_READ = 4

# Error messages
TOOL_STDERR_TAIL_LINES = 25             # last lines of a failed tool's stderr shown in the error
MAX_LISTED_PROBLEMS = 20                # items listed in an error message (problems, missing sequences, ...)

# Exit codes of main()
EXIT_OK, EXIT_ERROR, EXIT_CHECKS = 0, 1, 3      # 2 = bad command-line option (argparse)

# ---------------------------------------------------------------------------------------------
# OUTPUT FILE NAMES in <outdir> (PEMA's layout; edna_biodiversity.py reads the same names)
# ---------------------------------------------------------------------------------------------
LOG_FILE = "pema_edna.log"
PARAMS_FILE = "parameters_used.json"                  # the resolved parameters
RUN_SUMMARY_FILE = "run_summary.json"                 # counts per step + consistency checks
ALL_SAMPLES_HASH_FASTA = "hash_all_samples.fa"        # every distinct sequence, named by its SHA1 hash
AMPLICON_TABLE_FILE = "amplicon_contingency_table.tsv"
# the ASV (Swarm, DADA2) or OTU (VSEARCH) table: with the seed hash, without it, and the representative sequences
ASV_HASH_TABLE_FILE, ASV_TABLE_FILE, ASV_REPRESENTATIVES_FILE = (
    "asvs_contingency_hash.tsv", "asvs_contingency_table.tsv", "asvs_representatives.fa")
OTU_HASH_TABLE_FILE, OTU_TABLE_FILE, OTU_REPRESENTATIVES_FILE = (
    "otus_contingency_hash.tsv", "otus_contingency_table.tsv", "otus_representatives.fa")
# taxonomy assignment: one folder per classifier, each with TAX_TABLE_FILE (the main result)
ASSIGNMENT_DIRS = {"crest": "crest_assignment", "rdp": "rdp_assignment"}
TAX_TABLE_FILE = "tax_assigned_table.tsv"             # ASV/OTU, reads per sample, Taxonomy
CREST_ASSIGNMENTS_FILE = "assignments.txt"            # crest4's own output
RDP_ASSIGNMENTS_FILE = "rdp_assignments.txt"          # RDPClassifier's own output (ranks + bootstrap confidences)
RDP_PROPERTIES_FILE = "rRNAClassifier.properties"     # marks a folder as a trained RDPClassifier database
# NCBI Taxonomy mapping (ncbi_taxonomy.get_ncbi_taxonomy)
NCBI_DIR = "ncbi_taxonomy"
NCBI_TAX_TABLE_FILE = "tax_assigned_with_ncbi.tsv"
NCBI_TAXONOMIES_FILE, NCBI_NOT_FOUND_FILE, NCBI_AMBIGUOUS_FILE = (
    "taxonomies.json", "not_found.tsv", "ambiguous_candidates.tsv")


class PemaError(Exception):
    """A problem with the parameters or the input: reported without a traceback."""


# ---------------------------------------------------------------------------------------------
# LOGGING AND SUBPROCESSES
# ---------------------------------------------------------------------------------------------
LOG_HANDLE = None


def log(msg, level="INFO"):
    """Write a timestamped line '[date time] LEVEL message' to stderr and, once the run has started, to
    <outdir>/pema_edna.log.
    """
    line = f"[{_dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {level:5s} {msg}"
    print(line, file=sys.stderr, flush=True)
    if LOG_HANDLE:
        LOG_HANDLE.write(line + "\n")
        LOG_HANDLE.flush()


def step(title):
    """Log a section banner (===== title =====) so that each pipeline step is easy to find in the log."""
    log("=" * 12 + f" {title} " + "=" * 12)


def run(cmd, cwd=None, stdin_path=None, stdout_path=None, env=None, quiet=False):
    """Run an external tool; its stderr goes to the log, failures stop the run."""
    cmd = [str(c) for c in cmd]
    log("$ " + " ".join("<inline script>" if "\n" in c else _shell_quote(c) for c in cmd))
    stdin = open(stdin_path, "rb") if stdin_path else None
    stdout = open(stdout_path, "wb") if stdout_path else subprocess.PIPE
    try:
        proc = subprocess.run(cmd, cwd=cwd, stdin=stdin, stdout=stdout, stderr=subprocess.PIPE, env=env)
    except FileNotFoundError:
        raise PemaError(f"'{cmd[0]}' is not installed or not in PATH.")
    finally:
        if stdin:
            stdin.close()
        if stdout_path:
            stdout.close()
    err = proc.stderr.decode(errors="replace")
    if LOG_HANDLE and err:
        LOG_HANDLE.write(err if err.endswith("\n") else err + "\n")
    if proc.returncode != 0:
        tail = "\n".join(err.strip().splitlines()[-TOOL_STDERR_TAIL_LINES:])
        raise PemaError(f"{cmd[0]} failed (exit code {proc.returncode}):\n{tail}")
    if not quiet and err.strip() and not LOG_HANDLE:
        sys.stderr.write(err)
    return proc.stdout.decode(errors="replace") if not stdout_path else ""


def _shell_quote(s):
    """Quote one command argument for display in the log only (the tools are run without a shell)."""
    return s if re.fullmatch(r"[\w@%+=:,./-]+", s) else "'" + s.replace("'", "'\\''") + "'"


# ---------------------------------------------------------------------------------------------
# PARAMETERS
# ---------------------------------------------------------------------------------------------
def deep_merge(base, override):
    """Merge `override` into a copy of `base`; a key present in `override` (even None) wins."""
    out = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def load_config_file(path):
    """Read a YAML or JSON parameters file (pema.yaml layout) into a dict; an empty file gives {}."""
    p = Path(path)
    if not p.is_file():
        raise PemaError(f"Config file '{path}' not found.")
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".json":
        data = json.loads(text)
    else:
        if yaml is None:
            raise PemaError("PyYAML is needed to read a YAML config (pip install pyyaml), or use a .json config.")
        data = yaml.safe_load(text)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise PemaError(f"Config file '{path}' must contain a mapping of parameters.")
    return data


def parse_value(text):
    """Turn the text after '=' in --set section.key=value into a Python value with YAML rules (true -> True, 0.97 ->
    0.97, null -> None, 'abc' -> 'abc'); falls back to JSON, then to the plain text.
    """
    if yaml is not None:
        try:
            return yaml.safe_load(text)
        except Exception:
            return text
    try:
        return json.loads(text)
    except Exception:
        return text


def apply_set(cfg, assignment):
    """Apply one --set section.key=value to the config dict, creating nested sections when needed.

    Example: --set fastp.length_required=100 sets cfg['fastp']['length_required'] = 100.
    """
    if "=" not in assignment:
        raise PemaError(f"--set expects section.key=value, not '{assignment}'.")
    key, value = assignment.split("=", 1)
    parts = [k for k in key.strip().split(".") if k]
    node = cfg
    for k in parts[:-1]:
        if not isinstance(node.get(k), dict):
            node[k] = {}
        node = node[k]
    node[parts[-1]] = parse_value(value)


def value_or(value, fallback):
    """Return `value`, or `fallback` when it is None (None means 'not set' everywhere in this file)."""
    return value if value is not None else fallback


def as_bool(value):
    """Interpret a config value as a boolean: True for true/yes/1/on (any case), False for anything else and for None.
    """
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    return str(value).strip().lower() in ("true", "yes", "1", "on")


def is_primer(seq):
    """True if `seq` contains only nucleotide or IUPAC ambiguity codes (A, C, G, T, U, R, Y, S, W, K, M, B, D, H, V, N,
    I).
    """
    return bool(re.fullmatch(r"(?i)[ACGTURYSWKMBDHVNI]+", str(seq).strip()))


def resolve_params(cfg):
    """Validate the parameters and resolve the defaults and interdependencies, as pema.nf does."""
    p = copy.deepcopy(cfg)
    warnings = []

    if not p.get("raw_reads"):
        raise PemaError("Please provide the folder with the raw reads (raw_reads / --raw-reads).")
    if not p.get("marker_gene"):
        raise PemaError("Please set marker_gene: 16S, 18S, 12S, COI or ITS.")
    p["marker_gene"] = str(p["marker_gene"])
    if p["marker_gene"] not in MARKERS:
        raise PemaError(f"marker_gene '{p['marker_gene']}' is not supported. Please select {', '.join(MARKERS)}.")
    if p["clustering_algo"] not in CLUSTERING:
        raise PemaError(f"clustering_algo '{p['clustering_algo']}' is not supported. Please select {', '.join(CLUSTERING)}.")
    if p["classifier"] not in CLASSIFIERS:
        raise PemaError(f"classifier '{p['classifier']}' is not supported. Please select 'crest' or 'rdp'.")
    p["threads"] = int(value_or(p.get("threads"), DEFAULTS["threads"]))
    p["min_oligotons"] = int(value_or(p.get("min_oligotons"), DEFAULTS["min_oligotons"]))

    # cutadapt: on for ITS (PEMA), or when explicitly enabled
    ca = p["cutadapt"] = dict(p.get("cutadapt") or {})
    enabled = ca.get("enabled")
    ca["enabled"] = (p["marker_gene"] == "ITS") if enabled is None else as_bool(enabled)
    if ca["enabled"]:
        for key in ("forward_primer", "reverse_primer"):
            if not ca.get(key):
                raise PemaError(f"Primer removal is on (marker_gene ITS or cutadapt.enabled): please set cutadapt.{key}.")
            if not is_primer(ca[key]):
                raise PemaError(f"cutadapt.{key} '{ca[key]}' is not a primer sequence (nucleotide / IUPAC codes only).")

    # fastp
    fp = p["fastp"] = dict(p.get("fastp") or {})
    if p["clustering_algo"] in ("swarm", "dada2"):
        fp["n_base_limit"] = 0
        warnings.append(f"clustering_algo={p['clustering_algo']}: forcing fastp --n_base_limit 0 "
                        f"({'Swarm' if p['clustering_algo'] == 'swarm' else 'DADA2'} does not accept Ns)")

    # swarm
    if p["clustering_algo"] == "swarm":
        sw = p["swarm"] = dict(p.get("swarm") or {})
        d = int(value_or(sw.get("differences"), DEFAULTS["swarm"]["differences"]))
        sw["differences"] = d
        if d != 1 and sw.get("fastidious") is True:
            sw["fastidious"] = False
            warnings.append("swarm.fastidious set to false: it can only be used with differences = 1.")
        if sw.get("fastidious") is not True:
            for k in ("boundary", "ceiling", "bloom-bits"):
                sw[k] = None
        if d == 1:
            for k in ("match-reward", "mismatch-penalty", "gap-opening-penalty", "gap-extension-penalty"):
                sw[k] = None

    # vsearch
    if p["clustering_algo"] == "vsearch":
        vs = p["vsearch"] = dict(p.get("vsearch") or {})
        vs["threshold"] = float(value_or(vs.get("threshold"), DEFAULTS["vsearch"]["threshold"]))
        vs["min_oligotons"] = int(value_or(vs.get("min_oligotons"), p["min_oligotons"]))
        if not 0 < vs["threshold"] <= 1:
            raise PemaError(f"vsearch.threshold must be between 0 and 1 (e.g. 0.97), not {vs['threshold']}.")

    # dada2: fastp truncates the reads (DADA2's truncLen) and drops the shorter ones
    if p["clustering_algo"] == "dada2":
        if not shutil.which("Rscript"):
            raise PemaError("clustering_algo dada2 needs R and DADA2: use the image built with "
                            "--build-arg WITH_DADA2=true (bmd-bat-edna-pema:1.0.0-dada2).")
        dd = p["dada2"] = dict(p.get("dada2") or {})
        dd["pool"] = str(value_or(dd.get("pool"), DEFAULTS["dada2"]["pool"])).lower()
        dd["min_overlap"] = int(value_or(dd.get("min_overlap"), DEFAULTS["dada2"]["min_overlap"]))
        dd["max_mismatch"] = int(value_or(dd.get("max_mismatch"), DEFAULTS["dada2"]["max_mismatch"]))
        dd["chimera_method"] = value_or(dd.get("chimera_method"), DEFAULTS["dada2"]["chimera_method"])
        dd["nbases"] = float(value_or(dd.get("nbases"), DEFAULTS["dada2"]["nbases"]))
        if dd["pool"] not in ("false", "true", "pseudo"):
            raise PemaError(f"dada2.pool must be false, true or pseudo, not {dd['pool']}.")
        if dd["chimera_method"] not in ("consensus", "pooled", "per-sample"):
            raise PemaError(f"dada2.chimera_method must be consensus, pooled or per-sample, not {dd['chimera_method']}.")
        if dd.get("trunc_len_forward"):
            fp["max_len1"] = dd["trunc_len_forward"]
        if dd.get("trunc_len_reverse"):
            fp["max_len2"] = dd["trunc_len_reverse"]
        lengths = [x for x in (dd.get("trunc_len_forward"), dd.get("trunc_len_reverse")) if x]
        if lengths and fp.get("length_required") is None:
            fp["length_required"] = min(lengths)

    if p["classifier"] == "crest":
        p["crest"] = resolve_crest(p, warnings)
    else:
        p["rdp"] = resolve_rdp(p, warnings)

    nc = p["ncbi_taxonomy"] = dict(p.get("ncbi_taxonomy") or {})
    nc["get_ncbi_taxonomy"] = as_bool(nc.get("get_ncbi_taxonomy"))
    nc["ncbi_api_key"] = nc.get("ncbi_api_key") or os.environ.get("NCBI_API_KEY")
    cap = NCBI_MAX_PARALLEL_WITH_KEY if nc["ncbi_api_key"] else NCBI_MAX_PARALLEL_NO_KEY
    requested = nc.get("max_parallel")
    nc["max_parallel"] = min(int(value_or(requested, cap)), cap)
    if nc["get_ncbi_taxonomy"] and requested is not None and int(requested) > cap:
        warnings.append(f"ncbi_taxonomy.max_parallel lowered from {requested} to {cap} (NCBI rate limit).")
    nc["sleep"] = max(float(value_or(nc.get("sleep"), DEFAULTS["ncbi_taxonomy"]["sleep"])),
                      NCBI_MIN_SLEEP_WITH_KEY if nc["ncbi_api_key"] else NCBI_MIN_SLEEP_NO_KEY)
    return p, warnings


def resolve_crest(p, warnings):
    """Check the crest4 settings and decide where the reference database comes from.

    Fills in the defaults (min_score 155 for BLAST or 0.75 for VSEARCH, score_drop 2.0, threads) and sets the fields
    that run_crest() acts on:
      needs_training  build a custom database from crest.train.taxonomy/sequences into mount_crest_dbs/<name>/
      needs_download  fetch a PEMA database (unite2025) from crest.download_url into mount_crest_dbs/
      search_db       what crest4 searches: a built-in name, a database folder path, or mount_crest_dbs/<name>
    Raises PemaError when the combination of settings cannot work.
    """
    c = dict(p.get("crest") or {})
    c["train"] = dict(c.get("train") or {})
    c["search_algo"] = c.get("search_algo") or DEFAULTS["crest"]["search_algo"]
    if c["search_algo"] not in ("blast", "vsearch"):
        raise PemaError(f"crest.search_algo must be blast or vsearch, not {c['search_algo']}.")
    c["min_score"] = float(value_or(c.get("min_score"), CREST_DEFAULT_MIN_SCORE[c["search_algo"]]))
    c["min_smlrty"] = as_bool(value_or(c.get("min_smlrty"), DEFAULTS["crest"]["min_smlrty"]))
    c["score_drop"] = float(value_or(c.get("score_drop"), DEFAULTS["crest"]["score_drop"]))
    c["threads"] = int(value_or(c.get("threads"), p["threads"]))
    db = c.get("database")
    if not db:
        raise PemaError("Please set crest.database: ssuome, silvamod138pr2, mitofish, midori253darn, "
                        "a PEMA database (unite2025), or the name of a custom database in crest.mount_crest_dbs.")
    db = str(db)
    mount = c.get("mount_crest_dbs")
    c["needs_training"] = c["needs_download"] = False

    def built(name):
        """True if the database `name` is already built in mount_crest_dbs (its .names file exists)."""
        return bool(mount) and (Path(mount) / name / f"{name}.names").is_file()

    if c["train"].get("taxonomy") or c["train"].get("sequences"):
        if db in CREST_BUILTIN_DBS or "/" in db or not mount:
            raise PemaError("To build a CREST database, set crest.mount_crest_dbs (where it is saved) "
                            "and crest.database to the name of the new database.")
        if built(db):
            warnings.append(f"CREST database '{mount}/{db}' is already built; using it. Remove it to build it again.")
        else:
            for key in ("taxonomy", "sequences"):
                f = c["train"].get(key)
                if not f or not Path(f).is_file():
                    raise PemaError(f"crest.train.{key}: file '{f}' not found.")
            c["needs_training"] = True

    if not c["needs_training"] and db in PEMA_CREST_DBS and not built(db):
        if not mount:
            raise PemaError(f"To download the CREST database '{db}', set crest.mount_crest_dbs (where it is saved).")
        c["needs_download"] = True

    if db in CREST_BUILTIN_DBS:
        c["search_db"] = db              # crest4 downloads it into CREST4_DIR (mount_crest_dbs if set)
    elif "/" in db:
        if not (Path(db) / f"{Path(db).name}.names").is_file():
            raise PemaError(f"CREST database folder '{db}' has no {Path(db).name}.names file.")
        c["search_db"] = db
    else:
        if not mount:
            raise PemaError("Since you are using a custom CREST database, set crest.mount_crest_dbs: the folder "
                            "that contains one sub-folder per database (<db>/<db>.fasta, .map, .names, .tre).")
        if not (c["needs_training"] or c["needs_download"] or built(db)):
            raise PemaError(f"CREST database '{mount}/{db}' not found (no {db}.names in it). PEMA can download: "
                            f"{', '.join(PEMA_CREST_DBS)}; or build one (crest.train).")
        c["search_db"] = str(Path(mount) / db)
    c["database"] = db
    return c


def resolve_rdp(p, warnings):
    """Check the RDPClassifier settings and decide where the trained model comes from.

    Checked in this order: train a custom model (rdp.train.*, saved in databases_dir) -> a model shipped with
    RDPClassifier (builtin_gene, e.g. 16srrna) -> download a PEMA model (needs_download) -> an existing trained
    folder (with rRNAClassifier.properties). Also fills in confidence (0.8), memory and database_path. Raises
    PemaError when none applies.
    """
    r = dict(p.get("rdp") or {})
    r["train"] = dict(r.get("train") or {})
    db = r.get("database")
    if not db:
        raise PemaError("Please set rdp.database: a folder name in rdp.databases_dir, the full path to an RDP-trained "
                        f"database folder, a PEMA database ({', '.join(PEMA_RDP_DBS)}), or a model shipped with "
                        f"RDPClassifier ({', '.join(RDP_BUILTIN_GENES)}).")
    db = str(db)
    r["confidence"] = float(value_or(r.get("confidence"), DEFAULTS["rdp"]["confidence"]))
    r["memory"] = value_or(r.get("memory"), DEFAULTS["rdp"]["memory"])
    r["builtin_gene"] = None
    r["needs_training"] = r["needs_download"] = False
    ddir = r.get("databases_dir")
    db_path = Path(ddir) / db if (ddir and "/" not in db) else Path(db)
    trained = (db_path / RDP_PROPERTIES_FILE).is_file()

    if r["train"].get("taxonomy") or r["train"].get("sequences"):
        if not ddir or "/" in db:
            raise PemaError("To train an RDP database, set rdp.databases_dir (where it is saved) and "
                            "rdp.database to the name of the new database.")
        if trained:
            warnings.append(f"RDP database '{db_path}' is already trained; using it. Remove it to train it again.")
        else:
            for key in ("taxonomy", "sequences"):
                f = r["train"].get(key)
                if not f or not Path(f).is_file():
                    raise PemaError(f"rdp.train.{key}: file '{f}' not found.")
            r["train"]["rename_duplicates"] = as_bool(r["train"].get("rename_duplicates"))
            r["train"]["memory"] = value_or(r["train"].get("memory"), DEFAULTS["rdp"]["train"]["memory"])
            r["needs_training"] = True
    elif not trained and db in RDP_BUILTIN_GENES:
        r["builtin_gene"] = db
    elif not trained and db in PEMA_RDP_DBS:
        if not ddir:
            raise PemaError(f"To download the RDP database '{db}', set rdp.databases_dir (where it is saved).")
        r["needs_download"] = True
    elif not db_path.is_dir():
        raise PemaError(f"RDP database folder '{db_path}' not found. Check rdp.database and rdp.databases_dir. "
                        f"PEMA can download: {', '.join(PEMA_RDP_DBS)}; RDPClassifier ships: "
                        f"{', '.join(RDP_BUILTIN_GENES)}; or train one (rdp.train).")
    elif not trained:
        raise PemaError(f"No rRNAClassifier.properties in the RDP database folder '{db_path}'.")
    r["database"] = db
    r["database_path"] = str(db_path)
    return r


def params_to_cli_args(params):
    """PEMA's paramsToCliArgs: None skipped, booleans as flags, lists repeated, scalars as --key value."""
    args = []
    for k, v in (params or {}).items():
        if v is None:
            continue
        if isinstance(v, bool):
            if v:
                args.append(f"--{k}")
        elif isinstance(v, (list, tuple)):
            for item in v:
                args += [f"--{k}", str(item)]
        else:
            if isinstance(v, float) and v.is_integer():
                v = int(v)
            args += [f"--{k}", str(v)]
    return args


def memory_mb(text):
    """Convert a memory text such as '8 GB', '512M' or '16GiB' to megabytes (used for Java's -Xmx heap size)."""
    m = re.fullmatch(r"\s*([\d.]+)\s*([KMGT]?)i?B?\s*", str(text), flags=re.I)
    if not m:
        raise PemaError(f"Cannot read the memory value '{text}' (e.g. '8 GB').")
    value, unit = float(m.group(1)), m.group(2).upper()
    factor = {"": 1 / (1024 * 1024), "K": 1 / 1024, "M": 1, "G": 1024, "T": 1024 * 1024}[unit]
    return value * factor


# ---------------------------------------------------------------------------------------------
# INPUT READ PAIRS (port of utils.nf findReadPairs)
# ---------------------------------------------------------------------------------------------
FASTQ_EXT = re.compile(r"(?i)\.(fastq|fq)(\.gz)?$")
# Read marker in a file name without its extension: group 1 = text before it (the sample name, separator removed
# later), group 3 = 1 or 2 (which read), group 4 = text after it. The greedy (.*) takes the LAST 1/2 marker, so
# 'S1_S1_L001_R1_001' -> sample 'S1_S1_L001', read 1, suffix '_001'.
MATE_MARKER = re.compile(r"(?i)^(.*)(?:^|([._-]))R?([12])(?=[._-]|$)(.*)$")


def find_read_pairs(directory):
    """Find the paired-end fastq files in `directory`; returns [(sample, read1, read2), ...] sorted by sample.

    The read marker (_1/_2, _R1/_R2, .R1, -1, ...) is found with MATE_MARKER and the text before it is the sample
    name (S1_S1_L001_R1_001.fastq.gz -> S1_S1_L001). All problems (a file without a mate, two pairs with the same
    sample name, names with spaces) are collected and reported together in one PemaError.
    """
    folder = Path(directory)
    if not folder.is_dir():
        raise PemaError(f"raw_reads: '{directory}' is not a directory.")
    fastqs = sorted([f for f in folder.iterdir() if f.is_file() and FASTQ_EXT.search(f.name)], key=lambda f: f.name)
    if not fastqs:
        raise PemaError(f"raw_reads: no fastq files (.fastq, .fq, .fastq.gz, .fq.gz) found in '{directory}'.")
    problems, pairs = [], OrderedDict()
    for f in fastqs:
        stem = FASTQ_EXT.sub("", f.name)
        m = MATE_MARKER.match(stem)
        if not m:
            problems.append(f"{f.name}: cannot tell whether it is read 1 or read 2 (no _1/_2 or _R1/_R2 in the name)")
            continue
        prefix, mate, suffix = m.group(1), int(m.group(3)), m.group(4)
        sample = re.sub(r"[._-]+$", "", prefix)
        if not sample:
            problems.append(f"{f.name}: no sample name before the read marker")
            continue
        if re.search(r"\s", sample):
            problems.append(f"{f.name}: the sample name '{sample}' contains whitespace")
            continue
        pair = pairs.setdefault(prefix + "\0" + suffix, {"sample": sample, "reads": {}})
        if mate in pair["reads"]:
            problems.append(f"{f.name} and {pair['reads'][mate].name}: both look like read {mate} of sample '{sample}'")
            continue
        pair["reads"][mate] = f
    for pair in pairs.values():
        for mate in (1, 2):
            if mate not in pair["reads"]:
                other = pair["reads"][3 - mate]
                problems.append(f"{other.name}: no read {mate} file found for sample '{pair['sample']}'")
    complete = [pr for pr in pairs.values() if 1 in pr["reads"] and 2 in pr["reads"]]
    by_sample = defaultdict(list)
    for pr in complete:
        by_sample[pr["sample"]].append(pr)
    for sample, group in by_sample.items():
        if len(group) > 1:
            problems.append(f"{', '.join(g['reads'][1].name for g in group)}: different read pairs give the same "
                            f"sample name '{sample}'")
    if problems:
        raise PemaError(f"Problems with the input fastq files in '{directory}':\n  - " + "\n  - ".join(problems))
    complete.sort(key=lambda pr: pr["sample"])
    log(f"Found {len(complete)} paired-end samples in '{directory}': {', '.join(pr['sample'] for pr in complete)}")
    return [(pr["sample"], pr["reads"][1], pr["reads"][2]) for pr in complete]


# ---------------------------------------------------------------------------------------------
# SMALL HELPERS
# ---------------------------------------------------------------------------------------------
def fasta_iter(path):
    """Yield (header without '>', sequence) for each record of a FASTA file (plain or .gz); wrapped sequence lines are
    joined.
    """
    opener = gzip.open if str(path).endswith(".gz") else open
    header, chunks = None, []
    with opener(path, "rt") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(chunks)
                header, chunks = line[1:], []
            elif line:
                chunks.append(line.strip())
    if header is not None:
        yield header, "".join(chunks)


def count_fastq_reads(path):
    """Number of reads in a FASTQ file (plain or .gz): number of lines / FASTQ_LINES_PER_READ."""
    opener = gzip.open if str(path).endswith(".gz") else open
    n = 0
    with opener(path, "rb") as f:
        for n, _ in enumerate(f, start=1):
            pass
    return n // FASTQ_LINES_PER_READ


def reverse_complement(seq):
    """Reverse complement of a primer, IUPAC codes included (R<->Y, K<->M, B<->V, D<->H; S, W, N and inosine I
    unchanged).
    """
    comp = {"A": "T", "T": "A", "U": "A", "G": "C", "C": "G", "R": "Y", "Y": "R", "S": "S", "W": "W",
            "K": "M", "M": "K", "B": "V", "V": "B", "D": "H", "H": "D", "N": "N", "I": "I"}
    try:
        return "".join(comp[b] for b in reversed(seq.upper()))
    except KeyError as e:
        raise PemaError(f"Primer '{seq}': '{e.args[0]}' is not a nucleotide (IUPAC) code.")


def write_tsv(path, header, rows):
    """Write a tab-separated file: the header row, then the rows (every value converted with str)."""
    with open(path, "w", newline="") as out:
        out.write("\t".join(map(str, header)) + "\n")
        for row in rows:
            out.write("\t".join(map(str, row)) + "\n")


def read_tsv(path):
    """Read a tab-separated file; returns (header, rows), empty lines skipped."""
    with open(path, newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader)
        return header, [row for row in reader if row]


def download(url, dest):
    """Download `url` to the file `dest`; tries DOWNLOAD_ATTEMPTS times, DOWNLOAD_RETRY_WAIT_S seconds apart, before
    giving up with a PemaError.
    """
    log(f"Downloading {url}")
    for attempt in range(1, DOWNLOAD_ATTEMPTS + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=DOWNLOAD_TIMEOUT_S) as resp, open(dest, "wb") as out:
                shutil.copyfileobj(resp, out, length=DOWNLOAD_CHUNK_BYTES)
            return
        except (urllib.error.URLError, OSError) as e:
            if attempt == DOWNLOAD_ATTEMPTS:
                raise PemaError(f"Download of {url} failed: {e}")
            log(f"Download attempt {attempt} failed ({e}); retrying in {DOWNLOAD_RETRY_WAIT_S} s", "WARN")
            time.sleep(DOWNLOAD_RETRY_WAIT_S)


def safe_extract(tar_path, dest):
    """Extract a tar archive into `dest`, refusing any member whose path would end up outside `dest` (path traversal).
    """
    with tarfile.open(tar_path) as tar:
        root = Path(dest).resolve()
        for member in tar.getmembers():
            target = (root / member.name).resolve()
            if root not in target.parents and target != root:
                raise PemaError(f"Unsafe path in archive {tar_path}: {member.name}")
        tar.extractall(dest)


# ---------------------------------------------------------------------------------------------
# STEP 1: PRIMER REMOVAL (cutadapt.nf)
# ---------------------------------------------------------------------------------------------
def run_cutadapt(samples, p, out, work):
    """Step 1: remove the PCR primers from each read pair with cutadapt.

    Read 1 starts with the forward primer (-g) and, when the amplicon is shorter than the read, ends with the
    reverse complement of the reverse primer (-a); read 2 the other way round (-G, -A). -n 2 lets cutadapt remove a
    primer at both ends of a read. Any other cutadapt.* key is passed as a long option. Trimmed reads go to the work
    folder, the JSON reports to <outdir>/cutadapt/. Returns [(sample, trimmed_R1, trimmed_R2)].
    """
    step("Primer removal (cutadapt)")
    ca = p["cutadapt"]
    fwd, rev = ca["forward_primer"].strip().upper(), ca["reverse_primer"].strip().upper()
    extra = params_to_cli_args({k: v for k, v in ca.items() if k not in ("forward_primer", "reverse_primer", "enabled")})
    rep_dir = out / "cutadapt"
    rep_dir.mkdir(parents=True, exist_ok=True)
    trimmed = []
    for sample, r1, r2 in samples:
        o1, o2 = work / f"{sample}_1.trimmed.fastq.gz", work / f"{sample}_2.trimmed.fastq.gz"
        run(["cutadapt", "-g", fwd, "-a", reverse_complement(rev), "-G", rev, "-A", reverse_complement(fwd),
             "-n", 2, "--cores", p["threads"], *extra, "--json", rep_dir / f"{sample}.cutadapt.json",
             "-o", o1, "-p", o2, r1, r2])
        trimmed.append((sample, o1, o2))
    return trimmed


# ---------------------------------------------------------------------------------------------
# STEP 2: QUALITY CONTROL AND MERGING (fastp.nf)
# ---------------------------------------------------------------------------------------------
def run_fastp(samples, p, out, work, merge):
    """Step 2: quality control of each read pair with fastp, and merging of the two reads into one amplicon sequence.

    merge=True (Swarm, VSEARCH): returns [(sample, merged.fastq.gz)]; reads that could not be merged are deleted.
    merge=False (DADA2 merges after denoising): returns [(sample, filtered_R1, filtered_R2)].
    Every fastp.* parameter is passed as a fastp option; HTML/JSON reports go to <outdir>/fastp/qc/.
    """
    step("Quality control" + (" and merging" if merge else " (no merging, for DADA2)") + " (fastp)")
    qc, merged_dir, filt_dir = out / "fastp" / "qc", out / "fastp" / "merged", out / "fastp" / "filtered"
    qc.mkdir(parents=True, exist_ok=True)
    (merged_dir if merge else filt_dir).mkdir(parents=True, exist_ok=True)
    fastp_args = params_to_cli_args(p["fastp"])
    results = []
    for sample, r1, r2 in samples:
        if merge:
            outputs = ["--out1", work / f"{sample}_proc_R1.fastq.gz", "--out2", work / f"{sample}_proc_R2.fastq.gz",
                       "--merge", "--merged_out", merged_dir / f"{sample}.fastq.gz"]
        else:
            outputs = ["--out1", filt_dir / f"{sample}_1.fastq.gz", "--out2", filt_dir / f"{sample}_2.fastq.gz"]
        run(["fastp", "--in1", r1, "--in2", r2, *outputs, "--thread", min(p["threads"], FASTP_MAX_THREADS),
             "--html", qc / f"{sample}.html", "--json", qc / f"{sample}.json", *fastp_args])
        if merge:
            for f in (work / f"{sample}_proc_R1.fastq.gz", work / f"{sample}_proc_R2.fastq.gz"):
                f.unlink(missing_ok=True)
            results.append((sample, merged_dir / f"{sample}.fastq.gz"))
        else:
            results.append((sample, filt_dir / f"{sample}_1.fastq.gz", filt_dir / f"{sample}_2.fastq.gz"))
    return results


# ---------------------------------------------------------------------------------------------
# STEP 3: DEREPLICATION, HASHING, CONTINGENCY TABLE (vsearch.nf, hash.nf, contingency.nf)
# ---------------------------------------------------------------------------------------------
def dereplicate_and_hash(merged, out):
    """Step 3: dereplicate each sample, name every distinct sequence by its SHA1 hash, build the contingency table.

    The SHA1 of a sequence is its name in every later file (the 'Seed' of an ASV/OTU), so the same sequence has the
    same name in all samples and all runs. Writes per sample derep_samples/, linearized/ and hashing/ files, then
    hash_all_samples.fa (every amplicon as '>hash_totalabundance', by decreasing abundance: the input of Swarm and
    VSEARCH) and amplicon_contingency_table.tsv (amplicon x sample reads).

    Returns a dict: samples, per_sample {sample: {hash: reads}}, totals {hash: reads}, sequences {hash: sequence},
    order (hashes by decreasing abundance).
    """
    step("Dereplication per sample (VSEARCH), hashing, amplicon contingency table")
    derep_dir, lin_dir, hash_dir = out / "derep_samples", out / "linearized", out / "hashing"
    for d in (derep_dir, lin_dir, hash_dir):
        d.mkdir(parents=True, exist_ok=True)

    per_sample = OrderedDict()          # sample -> {hash: abundance}
    sequences = {}                      # hash -> sequence
    for sample, fq in merged:
        derep = derep_dir / f"{sample}.fasta"
        run(["vsearch", "--fastx_uniques", fq, "--fastaout", derep, "--sizeout"])
        counts = OrderedDict()
        # for each distinct sequence: its abundance (from VSEARCH's ';size=N') and its SHA1 hash, which becomes
        # its name in all later files (.hash: '>hash_abundance' + sequence; .tsv: hash, original name, sequence)
        with open(lin_dir / f"{sample}.fa", "w") as lin, open(hash_dir / f"{sample}.hash", "w") as hsh, \
                open(hash_dir / f"{sample}.tsv", "w") as hmap:
            for header, seq in fasta_iter(derep):
                lin.write(f">{header}\n{seq}\n")
                name, sep, size = header.partition(";size=")
                abundance = int(size.split(";")[0]) if sep else 1
                digest = hashlib.sha1(seq.encode()).hexdigest()
                hsh.write(f">{digest}_{abundance}\n{seq}\n")
                hmap.write(f"{digest}\t{name}\t{seq}\n")
                counts[digest] = counts.get(digest, 0) + abundance
                sequences[digest] = seq
        per_sample[sample] = counts
        log(f"{sample}: {sum(counts.values())} merged reads, {len(counts)} unique sequences")

    totals = defaultdict(int)
    for counts in per_sample.values():
        for h, n in counts.items():
            totals[h] += n
    # sort -t "_" -k2,2nr -k1.2,1d : decreasing total abundance, then hash
    order = sorted(totals, key=lambda h: (-totals[h], h))
    with open(out / ALL_SAMPLES_HASH_FASTA, "w") as f:
        for h in order:
            f.write(f">{h}_{totals[h]}\n{sequences[h]}\n")
    samples = list(per_sample)
    rows = [[h, *[per_sample[s].get(h, 0) for s in samples], totals[h]] for h in order]
    write_tsv(out / AMPLICON_TABLE_FILE, ["amplicon", *samples, "total"], rows)
    log(f"{len(order)} unique amplicons in {len(samples)} samples, {sum(totals.values())} reads")
    return {"samples": samples, "per_sample": per_sample, "totals": totals, "sequences": sequences, "order": order}


# ---------------------------------------------------------------------------------------------
# STEP 4a: SWARM ASVs (swarm.nf, oligos.nf, contingency.nf)
# ---------------------------------------------------------------------------------------------
SWARM_STATS_COLS = ["unique_amplicons", "total_abundance", "initial_seed", "initial_seed_abundance",
                    "singletons", "max_iterations", "number_of_steps"]


def run_swarm(amp, p, out):
    """Step 4a: cluster the amplicons into ASVs with Swarm, remove the oligotons, write the ASV tables.

    Swarm reads hash_all_samples.fa (abundance in the header) and writes one line per cluster listing its amplicons,
    seed (most abundant) first. With min_oligotons > 0, clusters with a total abundance below it are removed
    (filtered copies in oligos/). The reads of an ASV in a sample = sum of the reads of its amplicons in that
    sample.

    Writes asvs_contingency_hash.tsv (ASV, Seed, samples), asvs_contingency_table.tsv (without Seed) and
    asvs_representatives.fa (seed sequences named by their hash). Returns these paths and the read total reported by
    Swarm (for the consistency check in summarize()).
    """
    step("ASV inference (Swarm)")
    sdir = out / "swarm"
    sdir.mkdir(parents=True, exist_ok=True)
    stats, swarms, seeds = sdir / "asvs.stats", sdir / "asvs.swarms", sdir / "asvs_representatives_hash.fa"
    run(["swarm", "--threads", p["threads"], "--statistics-file", stats, "--seeds", seeds,
         *params_to_cli_args(p["swarm"])], stdin_path=out / ALL_SAMPLES_HASH_FASTA, stdout_path=swarms)

    # oligotons = ASVs with very few reads in all samples together, mostly sequencing errors: keep only the seeds
    # of clusters with >= min_oligotons reads (column 2 of the stats file), then filter the other files to them
    if p["min_oligotons"] > 0:
        step(f"Oligoton removal (ASVs with a total abundance < {p['min_oligotons']})")
        odir = out / "oligos"
        odir.mkdir(parents=True, exist_ok=True)
        kept_seeds = set()
        with open(stats) as f, open(odir / "filtered_asvs.stats", "w") as o:
            for line in f:
                cols = line.rstrip("\n").split("\t")
                if len(cols) >= 3 and int(cols[1]) >= p["min_oligotons"]:
                    kept_seeds.add(cols[2].split("_")[0])
                    o.write(line)
        with open(swarms) as f, open(odir / "filtered_asvs.swarms", "w") as o:
            for line in f:
                if line.strip() and line.split()[0].split("_")[0] in kept_seeds:
                    o.write(line)
        with open(odir / "filtered_asvs_representatives_hash.fa", "w") as o:
            for header, seq in fasta_iter(seeds):
                if header.split("_")[0].split(";")[0] in kept_seeds:
                    o.write(f">{header}\n{seq}\n")
        stats, swarms, seeds = (odir / "filtered_asvs.stats", odir / "filtered_asvs.swarms",
                                odir / "filtered_asvs_representatives_hash.fa")

    # ASV contingency tables: each ASV = sum of its amplicons' abundance per sample (asv_contingency_table.sh)
    samples = amp["samples"]
    asv_rows, seed_order = [], []
    with open(swarms) as f:
        for n, line in enumerate((l for l in f if l.strip()), start=1):
            ids = [x.split("_")[0].split(";")[0] for x in line.split()]
            seed = ids[0]
            counts = [sum(amp["per_sample"][s].get(h, 0) for h in ids) for s in samples]
            asv_rows.append([f"ASV_{n}", seed, *counts])
            seed_order.append(seed)
    write_tsv(out / ASV_HASH_TABLE_FILE, ["ASV", "Seed", *samples], asv_rows)
    write_tsv(out / ASV_TABLE_FILE, ["ASV", *samples], [[r[0], *r[2:]] for r in asv_rows])
    seqs = {header.split("_")[0].split(";")[0]: seq for header, seq in fasta_iter(seeds)}
    with open(out / ASV_REPRESENTATIVES_FILE, "w") as o:
        for seed in seed_order:
            o.write(f">{seed}\n{seqs.get(seed) or amp['sequences'][seed]}\n")
    stats_total = 0
    with open(stats) as f:
        for line in f:
            cols = line.split("\t")
            if len(cols) >= 2:
                stats_total += int(cols[1])
    log(f"{len(asv_rows)} ASVs, {sum(sum(r[2:]) for r in asv_rows)} reads")
    return {"hash_table": out / ASV_HASH_TABLE_FILE, "table": out / ASV_TABLE_FILE,
            "representatives": out / ASV_REPRESENTATIVES_FILE, "id_col": "ASV",
            "expected_total": stats_total}


# ---------------------------------------------------------------------------------------------
# STEP 4b: VSEARCH OTUs (vsearch.nf workflow VSEARCH_OTUS, map_vsearch.py, otu_contingency_table.py)
# ---------------------------------------------------------------------------------------------
def _clean_id(s):
    """Bare sequence id from a FASTA header or UC field: first word, without ';size=...' and without '*'."""
    return s.split()[0].split(";")[0].replace("*", "")


def map_back(original, uc, accepted_fasta, dest):
    """Keep the sequences of `original` that are, or are clustered (in `uc`) with, a sequence of `accepted`."""
    accepted = {_clean_id(h) for h, _ in fasta_iter(accepted_fasta)}
    with open(uc) as f:
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) < 10:
                continue
            a = _clean_id(cols[8]) if cols[8] != "*" else None
            b = _clean_id(cols[9]) if cols[9] != "*" else None
            if b and b in accepted and a:
                accepted.add(a)
    with open(dest, "w") as o:
        for header, seq in fasta_iter(original):
            if _clean_id(header) in accepted:
                o.write(f">{header}\n{seq}\n")


def run_vsearch_otus(amp, p, out):
    """Step 4b: cluster the amplicons into OTUs with VSEARCH, as PEMA's VSEARCH_OTUS workflow.

      1. dereplicate all samples together; drop amplicons seen fewer than vsearch.min_oligotons times
      2. precluster at the identity threshold
      3. remove chimeras de novo (UCHIME)
      4. map the non-chimeric preclusters back to their member amplicons (map_back, twice)
      5. cluster again at the threshold: the centroids are the OTUs, otus.uc says which amplicon is in which OTU
    The reads of an OTU in a sample = sum of the reads of its amplicons. Writes otus_contingency_hash.tsv,
    otus_contingency_table.tsv and otus_representatives.fa, OTUs numbered by decreasing abundance.
    """
    step("OTU clustering (VSEARCH)")
    vs, t = p["vsearch"], p["vsearch"]["threshold"]
    vdir = out / "vsearch"
    vdir.mkdir(parents=True, exist_ok=True)
    allf = vdir / "all_samples.fasta"
    with open(out / ALL_SAMPLES_HASH_FASTA) as f, open(allf, "w") as o:
        for line in f:
            o.write(line.replace("_", ";size=", 1) if line.startswith(">") else line)
    run(["vsearch", "--derep_fulllength", allf, "--minuniquesize", max(vs["min_oligotons"], 1), "--sizein",
         "--sizeout", "--fasta_width", 0, "--uc", vdir / "derep.uc", "--output", vdir / "derep.fasta"])
    run(["vsearch", "--threads", p["threads"], "--cluster_size", vdir / "derep.fasta", "--id", t, "--strand", "both",
         "--sizein", "--sizeout", "--fasta_width", 0, "--uc", vdir / "preclustered.uc",
         "--centroids", vdir / "preclustered.fasta"])
    run(["vsearch", "--uchime_denovo", vdir / "preclustered.fasta", "--sizein", "--sizeout", "--fasta_width", 0,
         "--nonchimeras", vdir / "nonchimeras_preclustered.fasta"])
    map_back(vdir / "derep.fasta", vdir / "preclustered.uc", vdir / "nonchimeras_preclustered.fasta",
             vdir / "nonchimeras_derep.fasta")
    map_back(allf, vdir / "derep.uc", vdir / "nonchimeras_derep.fasta", vdir / "nonchimeras.fasta")
    run(["vsearch", "--threads", p["threads"], "--cluster_size", vdir / "nonchimeras.fasta", "--id", t,
         "--strand", "both", "--sizein", "--sizeout", "--fasta_width", 0, "--uc", vdir / "otus.uc",
         "--centroids", vdir / "otus.fasta"])

    # otus.uc: an 'S' line = a centroid (it is its own OTU), an 'H' line = an amplicon (column 9) assigned to the
    # centroid in column 10 -> centroid_of maps every clustered amplicon hash to its OTU's centroid hash
    centroid_of = {}
    with open(vdir / "otus.uc") as f:
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) < 10:
                continue
            if cols[0] == "S":
                centroid_of[cols[8].split(";")[0]] = cols[8].split(";")[0]
            elif cols[0] == "H":
                centroid_of[cols[8].split(";")[0]] = cols[9].split(";")[0]
    # VSEARCH soft-masks (lowercase) low-complexity regions of the centroids: upper-case them, so that each
    # representative is exactly the amplicon its Seed (SHA1) names (PEMA keeps the lowercase bases)
    centroids = {h.split(";")[0]: s.upper() for h, s in fasta_iter(vdir / "otus.fasta")}
    samples = amp["samples"]
    otu_counts = OrderedDict()
    for h in amp["order"]:                          # amplicons not in the clustering (oligotons, chimeras) are left out
        c = centroid_of.get(h)
        if c is None:
            continue
        acc = otu_counts.setdefault(c, [0] * len(samples))
        for i, s in enumerate(samples):
            acc[i] += amp["per_sample"][s].get(h, 0)
    missing = set(otu_counts) - set(centroids)
    if missing:
        raise PemaError(f"{len(missing)} OTU centroids are missing from {vdir / 'otus.fasta'}")
    seeds = sorted(otu_counts, key=lambda c: -sum(otu_counts[c]))      # stable: decreasing total abundance
    rows = [[f"OTU_{i}", c, *otu_counts[c]] for i, c in enumerate(seeds, start=1)]
    write_tsv(out / OTU_HASH_TABLE_FILE, ["OTU", "Seed", *samples], rows)
    write_tsv(out / OTU_TABLE_FILE, ["OTU", *samples], [[r[0], *r[2:]] for r in rows])
    with open(out / OTU_REPRESENTATIVES_FILE, "w") as o:
        for c in seeds:
            o.write(f">{c}\n{centroids[c]}\n")
    expected = sum(int(h.split(";size=")[1].split(";")[0]) for h, _ in fasta_iter(vdir / "nonchimeras.fasta"))
    log(f"{len(rows)} OTUs, {sum(sum(r[2:]) for r in rows)} reads")
    return {"hash_table": out / OTU_HASH_TABLE_FILE, "table": out / OTU_TABLE_FILE,
            "representatives": out / OTU_REPRESENTATIVES_FILE, "id_col": "OTU", "expected_total": expected}


# ---------------------------------------------------------------------------------------------
# STEP 4c: DADA2 ASVs (dada2.nf + dada2_denoise.R, embedded)
# ---------------------------------------------------------------------------------------------
DADA2_R = r'''
args <- commandArgs(trailingOnly = TRUE)
threads        <- as.integer(args[1])
pool           <- switch(tolower(args[2]), "true" = TRUE, "false" = FALSE, "pseudo" = "pseudo",
                         stop("pool must be false, true or pseudo, not ", args[2]))
min_overlap    <- as.integer(args[3])
max_mismatch   <- as.integer(args[4])
chimera_method <- args[5]
nbases         <- as.numeric(args[6])
min_total      <- max(as.integer(args[7]), 1)
suppressMessages(library(dada2))
cat("dada2", as.character(packageVersion("dada2")), "\n")
fnFs    <- sort(list.files(".", pattern = "_1\\.fastq\\.gz$"))
fnRs    <- sub("_1\\.fastq\\.gz$", "_2.fastq.gz", fnFs)
samples <- sub("_1\\.fastq\\.gz$", "", fnFs)
if (length(fnFs) == 0) stop("No filtered read pairs (<sample>_1.fastq.gz, <sample>_2.fastq.gz) found.")
count_reads <- function(f) {
    con <- gzfile(f, "r"); on.exit(close(con)); n <- 0
    while (length(lines <- readLines(con, n = 400000)) > 0) n <- n + length(lines)
    n / 4
}
reads_in <- vapply(fnFs, count_reads, numeric(1))
empty <- reads_in == 0
if (any(empty)) warning("No reads left after the quality control, left out: ", paste(samples[empty], collapse = ", "))
fnFs <- fnFs[!empty]; fnRs <- fnRs[!empty]; samples_kept <- samples[!empty]
if (length(fnFs) == 0) stop("No sample has reads left after the quality control.")
errF <- learnErrors(fnFs, nbases = nbases, multithread = threads)
errR <- learnErrors(fnRs, nbases = nbases, multithread = threads)
pdf("dada2_errors.pdf")
print(plotErrors(errF, nominalQ = TRUE) + ggplot2::ggtitle("Forward reads"))
print(plotErrors(errR, nominalQ = TRUE) + ggplot2::ggtitle("Reverse reads"))
invisible(dev.off())
dadaFs <- dada(fnFs, err = errF, pool = pool, multithread = threads)
dadaRs <- dada(fnRs, err = errR, pool = pool, multithread = threads)
mergers <- mergePairs(dadaFs, fnFs, dadaRs, fnRs, minOverlap = min_overlap, maxMismatch = max_mismatch)
if (length(fnFs) == 1) { dadaFs <- list(dadaFs); dadaRs <- list(dadaRs); mergers <- list(mergers) }
names(mergers) <- samples_kept
seqtab <- makeSequenceTable(mergers)
nochim <- removeBimeraDenovo(seqtab, method = chimera_method, multithread = threads, verbose = TRUE)
get_n <- function(x) sum(getUniques(x))
track <- data.frame(sample = samples, input = reads_in, denoised_forward = 0, denoised_reverse = 0,
                    merged = 0, non_chimeric = 0, row.names = samples)
track[samples_kept, "denoised_forward"] <- vapply(dadaFs, get_n, numeric(1))
track[samples_kept, "denoised_reverse"] <- vapply(dadaRs, get_n, numeric(1))
track[samples_kept, "merged"]           <- vapply(mergers, get_n, numeric(1))
track[samples_kept, "non_chimeric"]     <- rowSums(nochim)[samples_kept]
write.table(track, "dada2_read_tracking.tsv", sep = "\t", quote = FALSE, row.names = FALSE)
tab <- matrix(0, nrow = ncol(nochim), ncol = length(samples), dimnames = list(colnames(nochim), samples))
tab[, samples_kept] <- t(nochim[samples_kept, , drop = FALSE])
tab <- tab[rowSums(tab) >= min_total, , drop = FALSE]
tab <- tab[order(-rowSums(tab)), , drop = FALSE]
out <- data.frame(sequence = rownames(tab), tab, check.names = FALSE)
write.table(out, "dada2_seqtab.tsv", sep = "\t", quote = FALSE, row.names = FALSE)
'''


def run_dada2(filtered, p, out, work):
    """Step 4c: denoise the filtered read pairs into ASVs with DADA2 (the R script DADA2_R above).

    The R script learns the error rates, denoises each read direction, merges the pairs, removes chimeras and writes
    the sequence table, a read-tracking table and error plots (moved to <outdir>/dada2/). Each ASV is then named by
    the SHA1 of its sequence, as for Swarm, and the same three ASV files are written. Needs Rscript, i.e. the
    :1.0.0-dada2 image.
    """
    step("ASV inference (DADA2)")
    if not shutil.which("Rscript"):
        raise PemaError("clustering_algo dada2 needs R and DADA2: build the image with --build-arg WITH_DADA2=true.")
    dd = p["dada2"]
    rdir = work / "dada2_reads"
    rdir.mkdir(parents=True, exist_ok=True)
    for sample, f1, f2 in filtered:
        shutil.copy(f1, rdir / f"{sample}_1.fastq.gz")
        shutil.copy(f2, rdir / f"{sample}_2.fastq.gz")
    script = work / "dada2_denoise.R"
    script.write_text(DADA2_R)
    nbases = f"{dd['nbases']:.0f}"
    run(["Rscript", script, p["threads"], dd["pool"], dd["min_overlap"], dd["max_mismatch"], dd["chimera_method"],
         nbases, p["min_oligotons"]], cwd=rdir)
    ddir = out / "dada2"
    ddir.mkdir(parents=True, exist_ok=True)
    for name in ("dada2_seqtab.tsv", "dada2_read_tracking.tsv", "dada2_errors.pdf"):
        if (rdir / name).exists():
            shutil.move(str(rdir / name), ddir / name)
    header, rows = read_tsv(ddir / "dada2_seqtab.tsv")
    samples = header[1:]
    hash_rows, reps = [], []
    for n, row in enumerate(rows, start=1):
        seq, counts = row[0], [int(float(x)) for x in row[1:]]
        h = hashlib.sha1(seq.encode()).hexdigest()
        hash_rows.append([f"ASV_{n}", h, *counts])
        reps.append((h, seq))
    write_tsv(out / ASV_HASH_TABLE_FILE, ["ASV", "Seed", *samples], hash_rows)
    write_tsv(out / ASV_TABLE_FILE, ["ASV", *samples], [[r[0], *r[2:]] for r in hash_rows])
    with open(out / ASV_REPRESENTATIVES_FILE, "w") as o:
        for h, s in reps:
            o.write(f">{h}\n{s}\n")
    log(f"{len(hash_rows)} ASVs")
    return {"hash_table": out / ASV_HASH_TABLE_FILE, "table": out / ASV_TABLE_FILE,
            "representatives": out / ASV_REPRESENTATIVES_FILE, "id_col": "ASV",
            "expected_total": sum(sum(r[2:]) for r in hash_rows), "samples": samples}


# ---------------------------------------------------------------------------------------------
# STEP 5a: crest4 (crest.nf, crest_training_files.py, make_new_crest_db.py, crest_tax_table.py)
# ---------------------------------------------------------------------------------------------
def prepare_crest_training(taxonomy, sequences, name, dest_dir):
    """crest_training_files.py: <dest>/<name>/<name>.tsv (acc, lineage with '/', name) and <name>.fasta."""
    lineages, problems = {}, []
    with open(taxonomy, encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            if not line.strip():
                continue
            cols = [c.strip().strip(" ") for c in line.rstrip("\n").split("\t")]
            if len(cols) < 2 or not cols[0] or not cols[1]:
                problems.append(f"line {n}: expected <accession> TAB <lineage> [TAB <name>]")
                continue
            acc, lineage = cols[0], cols[1]
            if ";" in lineage:
                taxa = [t.strip().replace("/", "-") for t in lineage.split(";")]
            else:
                taxa = [t.strip() for t in lineage.split("/")]
            taxa = [t for t in taxa if t]
            if not taxa:
                problems.append(f"line {n} ({acc}): empty lineage")
            elif acc in lineages:
                problems.append(f"line {n}: the accession {acc} appears more than once")
            else:
                lineages[acc] = taxa
    if problems:
        raise PemaError(f"Problems in the taxonomy file {taxonomy}:\n  - " + "\n  - ".join(problems[:MAX_LISTED_PROBLEMS]))
    seqs = OrderedDict()
    for header, seq in fasta_iter(sequences):
        seqs[header.split()[0]] = seq.replace("-", "").replace(".", "")
    missing = [a for a in seqs if a not in lineages]
    if missing:
        raise PemaError(f"{len(missing)} sequences of {sequences} are not in the taxonomy file: {missing[:MAX_LISTED_PROBLEMS]}")
    empty = [a for a, s in seqs.items() if not s]
    if empty:
        raise PemaError(f"{len(empty)} sequences of {sequences} are empty: {empty[:MAX_LISTED_PROBLEMS]}")
    db_dir = Path(dest_dir) / name
    db_dir.mkdir(parents=True, exist_ok=True)
    with open(db_dir / f"{name}.tsv", "w") as o:
        for acc in seqs:
            o.write(f"{acc}\t{'/'.join(lineages[acc])}\t{lineages[acc][-1]}\n")
    with open(db_dir / f"{name}.fasta", "w") as o:
        for acc, seq in seqs.items():
            o.write(f">{acc}\n{seq}\n")
    log(f"{len(seqs)} sequences for the crest4 database {name}")
    return db_dir


def make_new_crest_db(tsv_path):
    """make_new_crest_db.py (L. Sinclair) without ete3: writes <prefix>.tre, .map and .names next to the tsv."""
    class Node:
        __slots__ = ("num", "taxa", "children", "accs", "parent")

        def __init__(self, num, taxa, parent=None):
            self.num, self.taxa, self.children, self.accs, self.parent = num, taxa, [], None, parent

    current = 1
    root = Node(current, "root")
    with open(tsv_path, newline="") as f:
        for row in csv.reader(f, delimiter="\t"):
            if not row:
                continue
            acc, path = row[0], row[1]
            if not acc:
                raise PemaError(f"This row does not contain an accession: {row}")
            fixed = []
            for i, seg in enumerate(path.split("/")):
                if seg.isdigit() and i > 0:
                    fixed[-1] = fixed[-1] + "/" + seg
                else:
                    fixed.append(seg)
            parent = root
            for name in fixed:
                node = next((c for c in parent.children if c.taxa == name), None)
                if node is None:
                    current += 1
                    node = Node(current, name, parent)
                    parent.children.append(node)
                parent = node
            if node.accs is None:
                node.accs = []
            node.accs.append(acc)

    levels, queue = [], [(root, 0)]          # level order traversal with depths
    while queue:
        node, depth = queue.pop(0)
        levels.append((node, depth))
        queue.extend((c, depth + 1) for c in node.children)
    leaves = [(n, d) for n, d in levels if not n.children]
    for leaf, _ in leaves:
        if not leaf.accs:
            path, a = [], leaf.parent
            while a is not None:
                path.append(a.taxa)
                a = a.parent
            raise PemaError(f"Leaf node {leaf.num} ({leaf.taxa}) is missing an accession ('{'/'.join(reversed(path))}').")
    # minimum similarity per tree depth (crest4's min_smlrty filter): CREST_SMLRTY_DEEPEST at the deepest level,
    # CREST_SMLRTY_STEP less for each level up, 0 for the top CREST_SMLRTY_FREE_LEVELS levels (as make_new_crest_db.py)
    max_depth = max(d for _, d in leaves)
    smlrty = {d: round(CREST_SMLRTY_DEEPEST - CREST_SMLRTY_STEP * (max_depth - d), 2)
              for d in range(CREST_SMLRTY_FREE_LEVELS, max_depth + 1)}
    smlrty.update({d: 0.0 for d in range(CREST_SMLRTY_FREE_LEVELS)})
    prefix = os.path.splitext(str(tsv_path))[0]
    with open(prefix + ".names", "w") as o:
        for node, depth in levels:
            o.write(f"{node.num},{node.taxa},{smlrty.get(depth, 0.0)}\n")
    with open(prefix + ".map", "w") as o:
        for node, _ in levels:
            for acc in node.accs or []:
                o.write(f"{node.num},{acc}\n")

    def newick(node):                        # ete3 format 8 with the root named
        """Newick text of the subtree under `node`; leaves and internal nodes are named by their node number."""
        if not node.children:
            return str(node.num)
        return "(" + ",".join(newick(c) for c in node.children) + ")" + str(node.num)

    sys.setrecursionlimit(max(NEWICK_RECURSION_LIMIT, sys.getrecursionlimit()))
    with open(prefix + ".tre", "w") as o:
        o.write(newick(root) + ";\n")
    log(f"crest4 database files written: {prefix}.tre/.map/.names ({len(levels)} nodes)")


CREST_RUNNER = r'''
import json, sys
cfg = json.loads(sys.argv[1])
if cfg.get("index_only"):
    from crest4.databases import CrestDatabase
    db = CrestDatabase(custom_path=cfg["search_db"])
    getattr(db, "vsearch_db" if cfg["search_algo"] == "vsearch" else "blast_db")
    sys.exit(0)
from crest4 import Classify
Classify(fasta=cfg["fasta"], search_algo=cfg["search_algo"], num_threads=cfg["threads"],
         search_db=cfg["search_db"], output_dir=cfg["output_dir"], min_score=cfg["min_score"],
         score_drop=cfg["score_drop"], min_smlrty=cfg["min_smlrty"])()
'''


def crest_env(c):
    """Environment for crest4: CREST4_DIR points to crest.mount_crest_dbs (created if needed), the folder where crest4
    keeps and downloads its databases.
    """
    env = dict(os.environ)
    if c.get("mount_crest_dbs"):
        Path(c["mount_crest_dbs"]).mkdir(parents=True, exist_ok=True)
        env["CREST4_DIR"] = str(Path(c["mount_crest_dbs"]).resolve())
    return env


def download_crest_db(c):
    """Download a PEMA crest4 database (e.g. unite2025) from crest.download_url into mount_crest_dbs/<name>/.

    The files are renamed to <name>.fasta/.map/.names/.tre/.tsv as crest4 expects, and the root of the tree gets the
    node id 0 when the .names file starts with node 0.
    """
    db, mount = c["database"], Path(c["mount_crest_dbs"])
    url = str(c.get("download_url") or DEFAULTS["crest"]["download_url"]).rstrip("/") + f"/{PEMA_CREST_DBS[db]}.tar.gz"
    with tempfile.TemporaryDirectory(dir=mount) as tmp:
        archive = Path(tmp) / "db.tar.gz"
        download(url, archive)
        safe_extract(archive, Path(tmp) / "extracted")
        names = sorted((Path(tmp) / "extracted").rglob("*.names"))
        if not names:
            raise PemaError(f"{url} has no .names file: not a crest4 database.")
        target = mount / db
        shutil.move(str(names[0].parent), target)
    for ext in ("fasta", "map", "names", "tre", "tsv"):
        found = sorted(target.glob(f"*.{ext}"))
        if found and found[0].name != f"{db}.{ext}":
            found[0].rename(target / f"{db}.{ext}")
    for ext in ("fasta", "map", "names", "tre"):
        if not (target / f"{db}.{ext}").is_file():
            raise PemaError(f"The crest4 database {db} has no .{ext} file.")
    names_first = (target / f"{db}.names").read_text().split("\n", 1)[0]
    tre = (target / f"{db}.tre").read_text()
    if names_first.startswith("0,") and re.search(r"\)\s*;\s*$", tre):
        (target / f"{db}.tre").write_text(re.sub(r"\)\s*;\s*$", ")0;\n", tre))


def run_crest(clusters, p, out):
    """Step 5a: assign a taxonomy to each ASV/OTU representative sequence with crest4.

    If needed, first builds the database (prepare_crest_training + make_new_crest_db + the search index) or
    downloads it. crest4 runs in a child Python process (CREST_RUNNER) so that its own output stays separate. Its
    assignments.txt (seed -> lineage) becomes the Taxonomy column of crest_assignment/tax_assigned_table.tsv; an ASV
    without a hit gets an empty Taxonomy.
    """
    c = p["crest"]
    env = crest_env(c)
    if c["needs_training"]:
        step(f"Build the crest4 database {c['database']}")
        db_dir = prepare_crest_training(c["train"]["taxonomy"], c["train"]["sequences"], c["database"],
                                        c["mount_crest_dbs"])
        make_new_crest_db(db_dir / f"{c['database']}.tsv")
        run([sys.executable, "-c", CREST_RUNNER, json.dumps({"index_only": True, "search_db": str(db_dir),
                                                             "search_algo": c["search_algo"]})], env=env)
    if c["needs_download"]:
        step(f"Download the crest4 database {c['database']}")
        download_crest_db(c)

    step(f"Taxonomy assignment (crest4, {c['database']}, {c['search_algo']})")
    cdir = out / ASSIGNMENT_DIRS["crest"]
    if cdir.exists():
        shutil.rmtree(cdir)
    cfg = {"fasta": str(clusters["representatives"]), "search_algo": c["search_algo"], "threads": c["threads"],
           "search_db": c["search_db"], "output_dir": str(cdir), "min_score": c["min_score"],
           "score_drop": c["score_drop"], "min_smlrty": c["min_smlrty"]}
    run([sys.executable, "-c", CREST_RUNNER, json.dumps(cfg)], env=env)
    taxonomy = {}
    with open(cdir / CREST_ASSIGNMENTS_FILE) as f:
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) >= 2 and cols[0]:
                taxonomy[cols[0]] = cols[1]
    return build_tax_table(clusters, taxonomy, cdir / TAX_TABLE_FILE, missing="")


def build_tax_table(clusters, taxonomy_by_seed, dest, missing):
    """ASV/OTU table + Taxonomy column, linked by the Seed hash (crest_tax_table.py / rdp_tax_table.py)."""
    header, rows = read_tsv(clusters["hash_table"])
    seed_i = header.index("Seed")
    out_rows = []
    for row in rows:
        tax = taxonomy_by_seed.get(row[seed_i], missing)
        out_rows.append([x for i, x in enumerate(row) if i != seed_i] + [tax])
    write_tsv(dest, [h for i, h in enumerate(header) if i != seed_i] + ["Taxonomy"], out_rows)
    return dest


# ---------------------------------------------------------------------------------------------
# STEP 5b: RDPClassifier (rdpclassifier.nf, rdp_training_files.py, rdp_tax_table.py)
# ---------------------------------------------------------------------------------------------
def prepare_rdp_training(taxonomy, sequences, rename, out_tax, out_seqs):
    """Convert a user taxonomy table + FASTA into RDPClassifier training files (PEMA's rdp_training_files.py).

    Input: a tsv with a header (id, then one column per rank) and a FASTA with the same ids. Output: `out_tax` in
    RDP's format, one line per taxon 'taxid*name*parent_taxid*depth*rank' starting with the Root, and `out_seqs`
    with 'Root;...;lowest' lineages in the headers. RDP does not allow the same name under two different parents:
    that is an error, or, with rename=True, those names get _1, _2, ... suffixes.
    """
    def clean(s):
        """Strip spaces, including non-breaking spaces, around a cell of the taxonomy table."""
        return s.strip().strip(" ").strip()

    with open(taxonomy, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        ranks = [clean(r) for r in header[1:]]
        if not ranks:
            raise PemaError(f"{taxonomy}: the header line must have an id column and one column per rank.")
        lineages, problems = OrderedDict(), []
        for n, line in enumerate(f, start=2):
            if not line.strip():
                continue
            cols = [clean(c) for c in line.rstrip("\n").split("\t")]
            sid, names = cols[0], [("" if c == "-" else c) for c in cols[1:]]
            if len(names) != len(ranks):
                problems.append(f"line {n} ({sid}): {len(names)} ranks instead of {len(ranks)}")
            elif not names[-1]:
                problems.append(f"line {n} ({sid}): no {ranks[-1]}; the lowest rank must be filled in")
            elif sid in lineages:
                problems.append(f"line {n}: the id {sid} appears more than once")
            else:
                lineages[sid] = names
    if problems:
        raise PemaError(f"Problems in the taxonomy file {taxonomy}:\n  - " + "\n  - ".join(problems[:MAX_LISTED_PROBLEMS]))

    parents = defaultdict(set)
    for names in lineages.values():
        for i, name in enumerate(names):
            if name:
                parents[(i, name)].add(tuple(x for x in names[:i] if x))
    duplicates = {k: sorted(v) for k, v in parents.items() if len(v) > 1}
    if duplicates:
        if not rename:
            listing = [f"{ranks[i]} '{name}' under: " + " | ".join(";".join(x) for x in pl)
                       for (i, name), pl in sorted(duplicates.items())]
            raise PemaError("The same taxon name appears under different parent lineages, which the RDP Classifier "
                            "does not allow. Fix the taxonomy file, or set rdp.train.rename_duplicates: true:\n  - "
                            + "\n  - ".join(listing[:MAX_LISTED_PROBLEMS]))
        new_name = {(i, name, parent): f"{name}_{k}" for (i, name), pl in duplicates.items()
                    for k, parent in enumerate(pl, start=1)}
        lineages = OrderedDict((sid, [new_name.get((i, nm, tuple(x for x in names[:i] if x)), nm) if nm else nm
                                      for i, nm in enumerate(names)]) for sid, names in lineages.items())
        log(f"Renamed {len(duplicates)} taxon names found under different parent lineages.", "WARN")

    taxon_id = {(): 0}
    with open(out_tax, "w") as o:
        o.write("0*Root*-1*0*rootrank\n")
        for names in lineages.values():
            lineage = ()
            for i, name in enumerate(names):
                if not name:
                    continue
                parent, lineage = lineage, lineage + (name,)
                if lineage in taxon_id:
                    continue
                taxon_id[lineage] = len(taxon_id)
                o.write(f"{taxon_id[lineage]}*{name}*{taxon_id[parent]}*{len(lineage)}*{ranks[i]}\n")
    missing, written = [], 0
    with open(out_seqs, "w") as o:
        for header, seq in fasta_iter(sequences):
            sid = header.split()[0]
            if sid not in lineages:
                missing.append(sid)
                continue
            o.write(f">{sid}\t{';'.join(['Root'] + [n for n in lineages[sid] if n])}\n{seq}\n")
            written += 1
    if missing:
        raise PemaError(f"{len(missing)} sequences of {sequences} are not in the taxonomy file: {missing[:MAX_LISTED_PROBLEMS]}")
    if not written:
        raise PemaError(f"No sequences found in {sequences}.")
    log(f"{written} sequences, {len(lineages)} taxonomies, ranks: {', '.join(ranks)}")


RDP_PROPERTIES = """# Sample ResourceBundle properties file
bergeyTree=bergeyTrainingTree.xml

probabilityList=genus_wordConditionalProbList.txt

probabilityIndex=wordConditionalProbIndexArr.txt

wordPrior=logWordPrior.txt

classifierVersion=RDP Naive Bayesian rRNA Classifier Version 2.13
"""


def rdp_taxonomy(fields, confidence):
    """Lineage from the (name, rank, confidence) triples of an RDP output line; the root triple is skipped."""
    # fields = [root name, 'rootrank', conf, name, rank, conf, ...]: start at index 3 to skip the root triple;
    # stop at the first rank below the confidence (deeper ranks are even less certain); skip 'undef_' placeholders
    names = []
    for i in range(3, len(fields) - 2, 3):
        name = re.sub(r"^[a-z]{1,3}__", "", fields[i]).replace("_", " ")
        if float(fields[i + 2]) < confidence:
            break
        if not name.startswith("undef "):
            names.append(name)
    return "; ".join(names) if names else "Unassigned"


def run_rdp(clusters, p, out, work):
    """Step 5b: assign a taxonomy to each ASV/OTU representative sequence with RDPClassifier.

    If needed, first trains the model (prepare_rdp_training + 'rdp_classifier train') or downloads it; a model
    shipped with RDPClassifier (16srrna, ...) is selected with -g. The Java heap is 90 % of rdp.memory.
    rdp_assignments.txt lists, per sequence, every rank with its bootstrap confidence; rdp_taxonomy() keeps the
    ranks down to the first one below rdp.confidence. Result: rdp_assignment/tax_assigned_table.tsv ('Unassigned'
    when not even the first rank passes).
    """
    r = p["rdp"]
    db_path = Path(r["database_path"])
    if r["needs_training"]:
        step(f"Train the RDPClassifier database {r['database']}")
        tax, seqs = work / "ready4train_taxonomy.txt", work / "ready4train_seqs.fasta"
        prepare_rdp_training(r["train"]["taxonomy"], r["train"]["sequences"], r["train"]["rename_duplicates"],
                             tax, seqs)
        heap = max(int(memory_mb(r["train"]["memory"]) * JAVA_HEAP_FRACTION), JAVA_MIN_HEAP_MB)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        run(["rdp_classifier", f"-Xmx{heap}m", "train", "-o", db_path, "-s", seqs, "-t", tax])
        (db_path / RDP_PROPERTIES_FILE).write_text(RDP_PROPERTIES)
    if r["needs_download"]:
        step(f"Download the RDPClassifier database {r['database']}")
        ddir = Path(r["databases_dir"])
        ddir.mkdir(parents=True, exist_ok=True)
        url = str(r.get("download_url") or DEFAULTS["rdp"]["download_url"]).rstrip("/") + \
            f"/{PEMA_RDP_DBS[r['database']]}.tar.gz"
        with tempfile.TemporaryDirectory(dir=ddir) as tmp:
            archive = Path(tmp) / "db.tar.gz"
            download(url, archive)
            safe_extract(archive, Path(tmp) / "extracted")
            props = sorted((Path(tmp) / "extracted").rglob(RDP_PROPERTIES_FILE))
            if not props:
                raise PemaError(f"{url} has no rRNAClassifier.properties: not an RDPClassifier database.")
            shutil.move(str(props[0].parent), db_path)

    label = f"built-in model '{r['builtin_gene']}'" if r["builtin_gene"] else str(db_path)
    step(f"Taxonomy assignment (RDPClassifier, {label})")
    rdir = out / ASSIGNMENT_DIRS["rdp"]
    rdir.mkdir(parents=True, exist_ok=True)
    heap = max(int(memory_mb(r["memory"]) * JAVA_HEAP_FRACTION), JAVA_MIN_HEAP_MB)
    db_args = ["-g", r["builtin_gene"]] if r["builtin_gene"] else ["-t", db_path / RDP_PROPERTIES_FILE]
    run(["rdp_classifier", f"-Xmx{heap}m", "classify", *db_args, "-o", rdir / RDP_ASSIGNMENTS_FILE,
         clusters["representatives"]])
    taxonomy = {}
    with open(rdir / RDP_ASSIGNMENTS_FILE) as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) >= 5:
                taxonomy[fields[0]] = rdp_taxonomy(fields[2:], r["confidence"])
    return build_tax_table(clusters, taxonomy, rdir / TAX_TABLE_FILE, missing="Unassigned")


# ---------------------------------------------------------------------------------------------
# STEP 6: NCBI TAXONOMY (ncbi.nf, ncbi_taxonomy_table.py) via the NCBI Datasets v2 REST API
# ---------------------------------------------------------------------------------------------
NCBI_RANKS = ["domain", "kingdom", "phylum", "class", "order", "family", "genus", "species"]


def ncbi_get(path, api_key):
    """GET one NCBI Datasets v2 endpoint and return its JSON.

    Retries rate-limit and server errors (NCBI_RETRY_HTTP_CODES) and network errors NCBI_RETRIES times with a growing
    pause; never raises: a failure is returned as {'error': ...}.
    """
    url = f"{NCBI_DATASETS_API}/{path}"
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if api_key:
        headers["api-key"] = api_key
    for attempt in range(NCBI_RETRIES + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=NCBI_TIMEOUT_S) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in NCBI_RETRY_HTTP_CODES and attempt < NCBI_RETRIES:
                time.sleep(NCBI_RETRY_BACKOFF_S * (attempt + 1))
                continue
            try:
                return json.loads(e.read().decode())
            except Exception:
                return {"error": f"HTTP {e.code}"}
        except (urllib.error.URLError, OSError) as e:
            if attempt < NCBI_RETRIES:
                time.sleep(NCBI_RETRY_BACKOFF_S * (attempt + 1))
                continue
            return {"error": str(e)}
    return {"error": "no response"}


def ncbi_lookup(taxon, nc):
    """Returns (report or None, error text, candidate reports)."""
    clean = taxon.replace("(", "").replace(")", "").replace("/", "_").replace(":", "_")
    data = ncbi_get("taxonomy/taxon/" + urllib.parse.quote(clean, safe="") + "/dataset_report", nc["ncbi_api_key"])
    time.sleep(nc["sleep"])
    reports = [r for r in data.get("reports", []) if r.get("taxonomy")]
    text = json.dumps(data)
    if len(reports) == 1:
        return reports[0], "", []
    taxids = sorted(set(re.findall(r"taxid:? *(\d+)", text)))
    candidates = list(reports)
    if not candidates and taxids:
        more = ncbi_get("taxonomy/taxon/" + ",".join(taxids) + "/dataset_report", nc["ncbi_api_key"])
        time.sleep(nc["sleep"])
        candidates = [r for r in more.get("reports", []) if r.get("taxonomy")]
    if candidates:
        return None, f"{taxon}: matches more than one taxid", candidates
    return None, f"{taxon}: {text[:NCBI_ERROR_TEXT_CHARS]}", []


def _classification(report):
    """From an NCBI taxonomy report: ('name;name;...', 'id;id;...', tax_id) over the ranks in NCBI_RANKS."""
    cl = (report or {}).get("taxonomy", {}).get("classification", {})
    names = [cl[r]["name"] for r in NCBI_RANKS if cl.get(r) and cl[r].get("name")]
    ids = [str(cl[r]["id"]) for r in NCBI_RANKS if cl.get(r) and cl[r].get("id") is not None]
    return ";".join(names), ";".join(ids), (report or {}).get("taxonomy", {}).get("tax_id")


def _similarity(t1, t2, min_prefix=5):
    """Score how well two lineages agree: shared names, + 2 for each name with a 5-letter prefix in common. Used to
    pick one of several NCBI matches.
    """
    a = [x.strip().lower() for x in t1.split(";") if x.strip()]
    b = [x.strip().lower() for x in t2.split(";") if x.strip()]
    score = len(set(a) & set(b))
    for x in a:
        for y in b:
            n = 0
            while n < min(len(x), len(y)) and x[n] == y[n]:
                n += 1
            if n >= min_prefix:
                score += 2
                break
    return score


def run_ncbi(tax_table, p, out):
    """Step 6 (optional, needs internet): map the lowest taxon of each assignment to NCBI Taxonomy.

    Each distinct lowest taxon is looked up once (in parallel, within NCBI's rate limits). A unique match gives its
    NCBI lineage and taxid; when a name matches several taxa, the candidate whose lineage is most similar to ours
    wins (_similarity). Writes ncbi_taxonomy/taxonomies.json, not_found.tsv, ambiguous_candidates.tsv and
    tax_assigned_with_ncbi.tsv (the table + last_taxon, ncbi_taxonomy, ncbi_taxonomy_ids, ncbi_taxid).
    """
    step("NCBI Taxonomy mapping (NCBI Datasets API)")
    nc = p["ncbi_taxonomy"]
    ndir = out / NCBI_DIR
    ndir.mkdir(parents=True, exist_ok=True)
    header, rows = read_tsv(tax_table)
    ti = header.index("Taxonomy")

    def last(t):
        """Lowest taxon of a '; '-separated lineage ('' when empty)."""
        parts = [x.strip() for x in t.split(";")] if t else []
        return parts[-1] if parts else ""

    taxa = sorted({last(r[ti]) for r in rows if len(r) > ti} - {"", "No hits", "Unassigned"})
    log(f"{len(taxa)} unique taxa to look up ({nc['max_parallel']} at a time)")
    with ThreadPoolExecutor(max_workers=nc["max_parallel"]) as pool:
        results = dict(zip(taxa, pool.map(lambda t: ncbi_lookup(t, nc), taxa)))
    merged = {t: rep for t, (rep, _, _) in results.items() if rep}
    with open(ndir / NCBI_TAXONOMIES_FILE, "w") as o:
        json.dump(merged, o, indent=2)
    with open(ndir / NCBI_NOT_FOUND_FILE, "w") as o:
        for t, (rep, err, cands) in results.items():
            if not rep and not cands:
                o.write(err.replace("\n", " ") + "\n")
    with open(ndir / NCBI_AMBIGUOUS_FILE, "w") as o:
        for t, (_, _, cands) in results.items():
            for c in cands:
                o.write(f"{t}\t{json.dumps(c)}\n")

    ignore = {"root", "main genome"}
    out_rows = []
    for r in rows:
        tax = r[ti] if len(r) > ti else ""
        lt = last(tax)
        rep, _, cands = results.get(lt, (None, "", []))
        names, ids, taxid = _classification(rep) if rep else ("", "", None)
        if cands:
            existing = ";".join(x.strip() for x in tax.split(";") if x.strip() and x.strip().lower() not in ignore)
            best = max(cands, key=lambda c: _similarity(existing, _classification(c)[0]))
            names, ids, taxid = _classification(best)
        out_rows.append(r + [lt, names, ids, "" if taxid is None else taxid])
    write_tsv(ndir / NCBI_TAX_TABLE_FILE, header + ["last_taxon", "ncbi_taxonomy", "ncbi_taxonomy_ids",
                                                             "ncbi_taxid"], out_rows)
    log(f"{len(merged)} taxa found, {sum(1 for v in results.values() if v[2])} ambiguous, "
        f"{sum(1 for v in results.values() if not v[0] and not v[2])} not found")
    return ndir / NCBI_TAX_TABLE_FILE


# ---------------------------------------------------------------------------------------------
# SUMMARY AND CONSISTENCY CHECKS
# ---------------------------------------------------------------------------------------------
def summarize(p, samples, merged_counts, amp, clusters, tax_table, out, started):
    """Write run_summary.json: reads per sample at each step, ASV/OTU counts, reads with a taxonomy, and consistency
    checks between the output files (main() exits with code 3 if one fails).
    """
    header, rows = read_tsv(clusters["table"])
    samples_cols = header[1:]
    col_sums = {s: sum(int(r[i + 1]) for r in rows) for i, s in enumerate(samples_cols)}
    total = sum(col_sums.values())
    th, trows = read_tsv(tax_table)
    ti = th.index("Taxonomy")
    assigned = [r for r in trows if r[ti] not in ("", "No hits", "Unassigned")]
    reads_assigned = sum(sum(int(x) for x in r[1:ti]) for r in assigned)
    reps = sum(1 for _ in fasta_iter(clusters["representatives"]))
    # each check compares two files written by different steps; a False means reads or ASVs were lost or
    # duplicated between them (main() then exits with 3)
    checks = OrderedDict()
    checks["clusters_not_empty"] = len(rows) > 0
    checks["representatives_match_clusters"] = reps == len(rows)
    checks["taxonomy_rows_match_clusters"] = len(trows) == len(rows)
    checks["taxonomy_counts_match_clusters"] = [r[:ti] for r in trows] == [r for r in rows]
    checks["cluster_total_matches_clustering_output"] = total == clusters["expected_total"]
    if amp is not None:
        checks["amplicon_table_matches_merged_reads"] = all(
            sum(amp["per_sample"][s].values()) == merged_counts[s] for s in amp["samples"])
        checks["cluster_counts_not_above_merged_reads"] = all(col_sums[s] <= merged_counts[s] for s in samples_cols)
    summary = OrderedDict([
        ("pema_edna_version", __version__),
        ("pema_pipeline_version", PEMA_VERSION),
        ("finished", _dt.datetime.now().isoformat(timespec="seconds")),
        ("runtime_seconds", round(time.time() - started, 1)),
        ("marker_gene", p["marker_gene"]), ("clustering_algo", p["clustering_algo"]),
        ("classifier", p["classifier"]),
        ("samples", OrderedDict((s, OrderedDict([
            ("merged_or_filtered_reads", merged_counts.get(s)),
            ("unique_amplicons", len(amp["per_sample"][s]) if amp else None),
            ("reads_in_clusters", col_sums.get(s, 0))])) for s in samples)),
        ("unique_amplicons", len(amp["order"]) if amp else None),
        ("clusters", len(rows)),
        ("reads_in_clusters", total),
        ("clusters_with_taxonomy", len(assigned)),
        ("reads_with_taxonomy", reads_assigned),
        ("tax_assigned_table", str(tax_table.relative_to(out))),
        ("checks", checks),
        ("all_checks_passed", all(checks.values())),
    ])
    with open(out / RUN_SUMMARY_FILE, "w") as o:
        json.dump(summary, o, indent=2)
    return summary


# ---------------------------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------------------------
def build_parser():
    """Command-line options. Each one maps to a key of the config file (shown in its help); --set reaches any other
    key.
    """
    ap = argparse.ArgumentParser(
        prog="pema_edna.py",
        description="PEMA eDNA metabarcoding analysis (fastp, VSEARCH, Swarm/VSEARCH/DADA2, crest4/RDPClassifier) "
                    "in a single Python file. Parameters: a pema.yaml-like --config, overridden by the options below "
                    "and by --set section.key=value.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument("-c", "--config", "--params-file", dest="config", help="YAML or JSON parameters file (pema.yaml layout)")
    ap.add_argument("--raw-reads", help="folder with the paired-end fastq files (raw_reads)")
    ap.add_argument("--marker-gene", choices=MARKERS, help="marker gene (marker_gene)")
    ap.add_argument("--outdir", help="output folder (outdir)")
    ap.add_argument("--threads", type=int, help="threads (threads)")
    ap.add_argument("--clustering-algo", choices=CLUSTERING, help="clustering_algo")
    ap.add_argument("--classifier", choices=CLASSIFIERS, help="classifier")
    ap.add_argument("--min-oligotons", type=int, help="min_oligotons")
    ap.add_argument("--crest-database", help="crest.database")
    ap.add_argument("--crest-dbs-dir", help="crest.mount_crest_dbs")
    ap.add_argument("--rdp-database", help="rdp.database")
    ap.add_argument("--rdp-databases-dir", help="rdp.databases_dir")
    ap.add_argument("--forward-primer", help="cutadapt.forward_primer")
    ap.add_argument("--reverse-primer", help="cutadapt.reverse_primer")
    ap.add_argument("--remove-primers", choices=["auto", "true", "false"], help="cutadapt.enabled (auto: only for ITS)")
    ap.add_argument("--ncbi", action="store_true", help="ncbi_taxonomy.get_ncbi_taxonomy: true")
    ap.add_argument("--keep-work", action="store_true", help="keep the temporary work folder (keep_work)")
    ap.add_argument("--set", action="append", default=[], metavar="SECTION.KEY=VALUE",
                    help="override any parameter, e.g. --set fastp.length_required=100 --set swarm.differences=2")
    ap.add_argument("--print-config", action="store_true", help="print the resolved parameters as JSON and exit")
    ap.add_argument("--version", action="version", version=f"pema_edna {__version__} (PEMA {PEMA_VERSION})")
    return ap


def build_config(args):
    """Merge the parameters in order of precedence: DEFAULTS < --config file < CLI options < --set."""
    cfg = copy.deepcopy(DEFAULTS)
    if args.config:
        cfg = deep_merge(cfg, load_config_file(args.config))
    cli = {
        "raw_reads": args.raw_reads, "marker_gene": args.marker_gene, "outdir": args.outdir,
        "threads": args.threads, "clustering_algo": args.clustering_algo, "classifier": args.classifier,
        "min_oligotons": args.min_oligotons,
    }
    for k, v in cli.items():
        if v is not None:
            cfg[k] = v
    nested = {("crest", "database"): args.crest_database, ("crest", "mount_crest_dbs"): args.crest_dbs_dir,
              ("rdp", "database"): args.rdp_database, ("rdp", "databases_dir"): args.rdp_databases_dir,
              ("cutadapt", "forward_primer"): args.forward_primer, ("cutadapt", "reverse_primer"): args.reverse_primer}
    for (sec, key), v in nested.items():
        if v is not None:
            cfg.setdefault(sec, {})[key] = v
    if args.remove_primers:
        cfg["cutadapt"]["enabled"] = None if args.remove_primers == "auto" else args.remove_primers == "true"
    if args.ncbi:
        cfg["ncbi_taxonomy"]["get_ncbi_taxonomy"] = True
    if args.keep_work:
        cfg["keep_work"] = True
    for s in args.set:
        apply_set(cfg, s)
    return cfg


def main(argv=None):
    """Run the whole pipeline and return the exit code: 0 ok, 1 error (PemaError, see the log), 3 finished but a
    consistency check failed.

    Order: resolve the parameters -> find the read pairs -> [cutadapt] -> fastp -> dereplication/hashing -> Swarm |
    VSEARCH | DADA2 -> crest4 | RDPClassifier -> [NCBI Taxonomy] -> run_summary.json. The temporary work_* folder is
    deleted at the end unless keep_work is set.
    """
    global LOG_HANDLE
    args = build_parser().parse_args(argv)
    started = time.time()
    try:
        params, warnings = resolve_params(build_config(args))
        if args.print_config:
            print(json.dumps(params, indent=2, default=str))
            return EXIT_OK
        out = Path(params["outdir"])
        out.mkdir(parents=True, exist_ok=True)
        LOG_HANDLE = open(out / LOG_FILE, "w")
        log(f"pema_edna {__version__} (PEMA {PEMA_VERSION} workflow): {params['marker_gene']}, "
            f"{params['clustering_algo']}, {params['classifier']}, outdir {out}")
        for w in warnings:
            log(w, "WARN")
        with open(out / PARAMS_FILE, "w") as o:
            json.dump(params, o, indent=2, default=str)
        work = Path(tempfile.mkdtemp(prefix="work_", dir=out))

        samples = find_read_pairs(params["raw_reads"])
        reads = samples
        if params["cutadapt"]["enabled"]:
            reads = run_cutadapt(samples, params, out, work)

        dada2 = params["clustering_algo"] == "dada2"
        qc = run_fastp(reads, params, out, work, merge=not dada2)
        if dada2:
            merged_counts = {s: count_fastq_reads(f1) for s, f1, _ in qc}
            amp = None
            clusters = run_dada2(qc, params, out, work)
        else:
            merged_counts = {s: count_fastq_reads(fq) for s, fq in qc}
            for s, n in merged_counts.items():
                log(f"{s}: {n} merged reads after fastp")
            if sum(merged_counts.values()) == 0:
                raise PemaError("No reads left after fastp: check the fastp parameters and the input reads.")
            amp = dereplicate_and_hash(qc, out)
            clusters = run_swarm(amp, params, out) if params["clustering_algo"] == "swarm" \
                else run_vsearch_otus(amp, params, out)

        if params["classifier"] == "crest":
            tax_table = run_crest(clusters, params, out)
        else:
            tax_table = run_rdp(clusters, params, out, work)

        if params["ncbi_taxonomy"]["get_ncbi_taxonomy"]:
            run_ncbi(tax_table, params, out)

        summary = summarize(params, [s for s, _, _ in samples], merged_counts, amp, clusters, tax_table, out, started)
        if not params.get("keep_work"):
            shutil.rmtree(work, ignore_errors=True)
        step("Done")
        log(f"{summary['clusters']} {clusters['id_col']}s, {summary['reads_in_clusters']} reads; "
            f"{summary['clusters_with_taxonomy']} with a taxonomy -> {out / summary['tax_assigned_table']}")
        for name, ok in summary["checks"].items():
            log(f"check {name}: {'OK' if ok else 'FAILED'}", "INFO" if ok else "WARN")
        return EXIT_OK if summary["all_checks_passed"] else EXIT_CHECKS
    except PemaError as e:
        log(str(e), "ERROR")
        return EXIT_ERROR
    finally:
        if LOG_HANDLE:
            LOG_HANDLE.close()
            LOG_HANDLE = None


if __name__ == "__main__":
    sys.exit(main())
