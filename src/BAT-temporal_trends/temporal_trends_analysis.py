#!/usr/bin/env python3
"""Temporal trends in marine biodiversity (BAT step).

Reads marine occurrence / sampling-event data from OBIS, GBIF or a local
Darwin Core file (CSV/TSV or DwC-A zip), filters it by area, period and taxon,
bins it in time and, per taxonomic group (e.g. class) and for all groups
together:

* computes per-bin diversity and effort metrics: records, sampling events,
  datasets, observed and rarefied species richness (Hurlbert), Chao1,
  Shannon, Gini-Simpson, Pielou evenness, total abundance and the share of
  records per group (community structure),
* tests each metric for a monotonic trend (Mann-Kendall with tie correction,
  Sen's slope per year, OLS slope for comparison),
* quantifies compositional turnover between consecutive bins and between the
  first and last bin (Jaccard, Sorensen and its Baselga turnover/nestedness
  partition, Bray-Curtis on effort-normalised reporting rates),
* lists species gained / lost between the first and last bin, and classifies
  species as winners / losers from Mann-Kendall + Sen's slope on their
  reporting rate (records of the species / all records of its group in the
  bin, i.e. an effort-standardised occurrence frequency),
* optionally flags or keeps only EU-protected species (list from
  src/BAT-LIST-Species_Habitats, bundled in data/).

Writes tidy CSVs, summary.json, summary.csv and quick-look PNGs.

Every CLI flag can also be set via a ``TT_*`` environment variable
(CLI wins over env, env wins over default). See README.md.

Exit codes: 0 ok, 2 invalid input, 3 input file / taxon / data not found,
1 any other error.

How the script is organised (read top to bottom, or start at ``run()``)
-----------------------------------------------------------------------
1. Parameters      PARAMS table -> argparse + TT_* env vars (parse_args)
2. Area / time     AOI class (bbox, WKT, GeoJSON); make_bins / assign_bin
3. Data in         one of three sources, all mapped to the same record table
                   (REC_COLS) by normalise_records():
                     - local Darwin Core file  -> load_csv_source / read_dwca
                     - OBIS records             -> fetch_obis_records
                     - GBIF records             -> fetch_gbif_records
                   or, for very large OBIS queries, per-bin species counts
                   straight from OBIS /checklist (fetch_obis_checklist)
4. Clean           filter_records(): year, period, coordinates, AOI, taxon,
                   duplicates (every drop is counted for summary.json)
5. Aggregate       aggregate_records() / checklist_to_counts() ->
                   one row per (group, time bin, species) with record counts
6. Analyse         analyse(): per-bin metrics -> trend tests -> species
                   reporting rates, winners/losers -> turnover -> gained/lost
7. Outputs         run(): CSVs, summary.json/csv, PNGs (plot_*)

Key terms
---------
* record          one occurrence of one species (one row in the data)
* bin             a block of ``bin_years`` years, e.g. 1990-1994
* group           taxa sharing a rank value (e.g. class Teleostei); the extra
                  group ``ALL`` always holds the whole community
* sufficient bin  a bin with >= ``min_records_bin`` species-level records in a
                  group; only these enter trend tests, turnover and gains/losses
* reporting rate  records of a species / all records of its group in a bin;
                  a share, so it is not inflated when sampling effort rises
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import logging
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

__version__ = "1.0.0"
LOG = logging.getLogger("temporal_trends")

# ==========================================================================
# SETTINGS - every fixed value the script uses, in one place
# ==========================================================================
# Part A holds the DEFAULTS of the user parameters. Each one can be changed
# per run with its CLI flag or TT_* environment variable (see PARAMS below),
# so editing them here only changes what happens when nothing is given.
# Part B holds technical settings (API limits, page sizes, plot layout) that
# are not exposed as parameters; change them here if you really need to.

# ---- A1. Data source and area -------------------------------------------
DEFAULT_SOURCE = "obis"             # where the data comes from: obis | gbif | csv
DEFAULT_AOI = "europe"              # area of interest (see resolve_aoi for the accepted forms)
EUROPE_BBOX = (-41.0, 20.0, 47.0, 89.0)     # minx, miny, maxx, maxy; same extent as BAT-SDM_MPAEU
GLOBAL_BBOX = (-180.0, -90.0, 180.0, 90.0)  # the whole world, used for --aoi global
OBIS_API = "https://api.obis.org/v3"        # APIs checked on 2026-12-01, see README.md
GBIF_API = "https://api.gbif.org/v1"

# ---- A2. Study period and time bins ---------------------------------------
DEFAULT_START_YEAR = 1990           # first year analysed (inclusive)
DEFAULT_END_YEAR = 2019             # last year analysed (inclusive)
DEFAULT_BIN_YEARS = 5               # width of one time bin, e.g. 1990-1994
YEAR_MIN, YEAR_MAX = 1600, 2100     # plausible range for start/end year (input check)

# ---- A3. Taxonomic groups ------------------------------------------------
RANKS = ["kingdom", "phylum", "class", "order", "family", "genus"]  # ranks usable as --group-rank
DEFAULT_GROUP_RANK = "class"        # species are grouped by this rank (e.g. class Teleostei)
ALL = "ALL"                         # pseudo-group that pools all groups (the whole community)
UNASSIGNED_GROUP = "unassigned"     # group of records that lack a value at the grouping rank

# ---- A4. Diversity and effort standardisation ---------------------------
DEFAULT_WEIGHT = "records"          # Shannon/Simpson/Bray-Curtis weights: records | abundance
DEFAULT_EFFORT = "rarefy"           # richness standardisation: rarefy | none
DEFAULT_RAREFY_N = 0                # records to rarefy to; 0 = smallest sufficient bin of the group

# ---- A5. Data sufficiency and statistics ---------------------------------
DEFAULT_MIN_RECORDS_BIN = 50        # a group's bin needs this many records to be "sufficient"
DEFAULT_MIN_BINS_SPECIES = 3        # a species must occur in this many bins to get a winner/loser test
DEFAULT_MIN_BINS_TREND = 4          # a trend test needs this many sufficient bins
MIN_BINS_SPECIES_FLOOR = 2          # lowest value allowed for --min-bins-species
MIN_BINS_TREND_FLOOR = 3            # lowest value allowed for --min-bins-trend
DEFAULT_ALPHA = 0.05                # significance level of the Mann-Kendall tests
YEARS_PER_DECADE = 10               # converts per-year slopes into per-decade change
# per-bin metrics that get a trend test (columns of bin_metrics.csv)
METRICS = ["n_records", "n_species", "richness_rarefied", "chao1", "shannon", "simpson",
           "pielou", "abundance_total", "share_records"]
# how a species' reporting-rate trend translates into its status
SPECIES_STATUS = {"increasing": "winner", "decreasing": "loser", "no trend": "stable"}

# ---- A6. Cleaning and protected species ---------------------------------
DEFAULT_DEDUPE = True               # drop duplicate records (same species, date, place, dataset)
DEFAULT_PROTECTED_ONLY = False      # keep only EU-protected species
PROTECTED_CSV_DEFAULT = str(Path(__file__).resolve().parent / "data" / "eu_protected_marine_species.csv")

# ---- A7. Download limits -------------------------------------------------
DEFAULT_OBIS_MODE = "auto"          # obis: records | checklist | auto (records if small enough)
DEFAULT_MAX_RECORDS = 100_000       # largest query downloaded record by record

# ---- A8. Outputs ---------------------------------------------------------
DEFAULT_OUTPUT_DIR = "./output"
DEFAULT_WRITE_RECORDS = True        # write the filtered records to records.csv
DEFAULT_PNG = True                  # write the quick-look PNGs
DEFAULT_LOG_LEVEL = "INFO"
SUMMARY_TOP_SPECIES = 10            # winners / losers listed in summary.json
CSV_FLOAT_FORMAT = "%.10g"          # CSV outputs keep 10 significant digits
JSON_DECIMALS = 6                   # summary.json floats are rounded to 6 decimals

# ---- A9. Output file names (all written into --output-dir) ----------------
RECORDS_CSV = "records.csv"                 # filtered records (records modes, --write-records)
BIN_METRICS_CSV = "bin_metrics.csv"         # diversity / effort metrics per group and time bin
TRENDS_CSV = "trends.csv"                   # trend test per group and metric
SPECIES_TRENDS_CSV = "species_trends.csv"   # winner / loser / stable status per species
SPECIES_BY_BIN_CSV = "species_by_bin.csv"   # records and reporting rate per species and bin
TURNOVER_CSV = "turnover.csv"               # compositional change between bins
SPECIES_CHANGES_CSV = "species_changes.csv" # species gained / lost / persistent, first vs last bin
SUMMARY_JSON = "summary.json"               # headline results, machine readable
SUMMARY_CSV = "summary.csv"                 # the same as one flat CSV row
TIMESERIES_PNG = "timeseries.png"           # quick-look plot of the metrics over time
SPECIES_TRENDS_PNG = "species_trends.png"   # quick-look plot of winners and losers

# ---- B1. HTTP and API paging (technical) --------------------------------
USER_AGENT = f"bmd-bat-temporal-trends/{__version__} (+https://github.com/)"
HTTP_RETRIES = 4                    # attempts per request (back-off 1, 2, 4, 8 s)
HTTP_TIMEOUT_S = 120                # socket timeout per request
HTTP_DEADLINE_FACTOR = 3            # hard total limit per attempt = factor x timeout
HTTP_CHUNK_BYTES = 1 << 16          # read responses in 64 KiB chunks
OBIS_PAGE_SIZE = 5000               # records / checklist taxa per OBIS request
GBIF_PAGE_SIZE = 300                # records per GBIF search request (API maximum)
GBIF_OFFSET_LIMIT = 100_000         # GBIF search API: offset + limit <= 100,000
AOI_WKT_MAX_LEN = 4000              # longer AOI polygons are simplified before being sent to the APIs
AOI_SIMPLIFY_START_TOL = 0.005      # first simplification tolerance (degrees), doubled until short enough
AOI_SIMPLIFY_MAX_TOL = 1.0          # beyond this the polygon's bounding box is sent instead

# ---- B2. Record handling (technical) ------------------------------------
EVENT_PARENT_LEVELS = 3             # child events inherit date/position from up to 3 parent levels
EVENT_COORD_DECIMALS = 4            # coordinates rounded this far when building a missing eventID
TREND_SIG_DIGITS = 9                # values rounded to 9 significant digits before trend tests
NEVER_ENOUGH_BINS = 10 ** 9         # min_n that no series reaches: forces 'insufficient data'
API_ERROR_MAX_CHARS = 300           # characters of an API error body shown in the error message
# occurrenceStatus values that mark an absence record (dropped)
ABSENT_STATUS_VALUES = ["absent", "0", "false"]
# OBIS 'absence' flag values that mark an absence record (dropped)
ABSENCE_FLAG_VALUES = ["true", "1"]
# taxonRank values accepted as species level ('nan'/'none'/'' = rank not given)
SPECIES_LEVEL_RANKS = ["species", "subspecies", "variety", "form", "forma", "nan", "none", ""]
# records equal in all these columns count as duplicates (--dedupe)
DEDUPE_COLUMNS = ["species", "event_date", "lat", "lon", "dataset", "abundance"]

# ---- B3. Plots (technical) -----------------------------------------------
PLOT_TOP_GROUPS = 6                 # timeseries.png shows the largest groups plus ALL
PLOT_TOP_SPECIES = 12               # species_trends.png shows up to this many winners and losers
PLOT_DPI = 110
# panels of timeseries.png: (column of bin_metrics.csv, panel title)
TIMESERIES_PANELS = [("n_records", "Species-level records"), ("n_species", "Observed species"),
                     ("richness_rarefied", "Rarefied richness"), ("shannon", "Shannon H'")]
TIMESERIES_FIGSIZE = (11, 7.5)      # inches
# species_trends.png height grows with the number of bars: base + per_bar x bars
SPECIES_FIG_WIDTH, SPECIES_FIG_BASE_H, SPECIES_FIG_PER_BAR_H = 9, 1.6, 0.32
# colours: a fixed categorical order (colour follows the group, not its rank)
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]  # dataviz palette
INK, MUTED, GRID = "#2b2b29", "#6b6a64", "#e4e3de"   # text, secondary text, axes and grid lines

# process exit codes (same convention as the other BATs; Argo/NaaVRE read them)
EXIT_OK, EXIT_ERROR, EXIT_INPUT, EXIT_NOTFOUND = 0, 1, 2, 3


class InputError(Exception):
    """Invalid user input -> exit code 2."""


class NotFoundError(Exception):
    """Input file / taxon / data not found -> exit code 3."""


# --------------------------------------------------------------------------
# Parameter parsing
# --------------------------------------------------------------------------
def str2bool(v) -> bool:
    """Parse true/false/1/0/yes/no/on/off (CLI and env values are strings)."""
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "yes", "y", "on"):
        return True
    if s in ("0", "false", "no", "n", "off", ""):
        return False
    raise argparse.ArgumentTypeError(f"not a boolean: {v!r}")


# Single source of truth for all parameters. Each row becomes a CLI flag, an
# environment variable and a key in summary.json -> "parameters".
# Columns: (dest, flag, env, type, default, help, choices)
PARAMS = [
    ("source", "--source", "TT_SOURCE", str, DEFAULT_SOURCE, "Data source", ["obis", "gbif", "csv"]),
    ("input", "--input", "TT_INPUT", str, "",
     "source=csv: Darwin Core occurrence CSV/TSV or DwC-A zip (occurrence or event core)", None),
    ("event_file", "--event-file", "TT_EVENT_FILE", str, "",
     "source=csv: optional DwC event table joined on eventID (date/coordinates)", None),
    ("aoi", "--aoi", "TT_AOI", str, DEFAULT_AOI,
     "Area of interest: 'europe', 'global', bbox 'minx,miny,maxx,maxy' (EPSG:4326), WKT polygon "
     "or path to a GeoJSON file", None),
    ("taxon", "--taxon", "TT_TAXON", str, "",
     "Comma-separated taxa: WoRMS AphiaIDs (obis/csv), GBIF taxon keys (gbif) or scientific names; "
     "'' = all taxa", None),
    ("start_year", "--start-year", "TT_START_YEAR", int, DEFAULT_START_YEAR, "First year (inclusive)", None),
    ("end_year", "--end-year", "TT_END_YEAR", int, DEFAULT_END_YEAR, "Last year (inclusive)", None),
    ("bin_years", "--bin-years", "TT_BIN_YEARS", int, DEFAULT_BIN_YEARS, "Width of the time bins in years", None),
    ("group_rank", "--group-rank", "TT_GROUP_RANK", str, DEFAULT_GROUP_RANK,
     "Taxonomic rank defining the groups ('none' = one group)", ["none"] + RANKS),
    ("groups", "--groups", "TT_GROUPS", str, "", "Comma-separated group names to keep ('' = all)", None),
    ("weight", "--weight", "TT_WEIGHT", str, DEFAULT_WEIGHT,
     "Weights for Shannon/Simpson/Bray-Curtis: record counts or summed individualCount/organismQuantity",
     ["records", "abundance"]),
    ("effort", "--effort", "TT_EFFORT", str, DEFAULT_EFFORT,
     "Effort standardisation of richness: Hurlbert rarefaction to a common number of records, or none",
     ["rarefy", "none"]),
    ("rarefy_n", "--rarefy-n", "TT_RAREFY_N", int, DEFAULT_RAREFY_N,
     "Records to rarefy to (0 = smallest record count among the group's sufficient bins)", None),
    ("min_records_bin", "--min-records-bin", "TT_MIN_RECORDS_BIN", int, DEFAULT_MIN_RECORDS_BIN,
     "Bins of a group with fewer species-level records are flagged and left out of tests", None),
    ("min_bins_species", "--min-bins-species", "TT_MIN_BINS_SPECIES", int, DEFAULT_MIN_BINS_SPECIES,
     "Minimum bins a species must occur in to get a winner/loser test", None),
    ("min_bins_trend", "--min-bins-trend", "TT_MIN_BINS_TREND", int, DEFAULT_MIN_BINS_TREND,
     "Minimum sufficient bins for a trend test", None),
    ("alpha", "--alpha", "TT_ALPHA", float, DEFAULT_ALPHA, "Significance level of the trend tests", None),
    ("dedupe", "--dedupe", "TT_DEDUPE", str2bool, DEFAULT_DEDUPE,
     "Drop duplicate records (same species, date, coordinates, dataset)", None),
    ("protected_only", "--protected-only", "TT_PROTECTED_ONLY", str2bool, DEFAULT_PROTECTED_ONLY,
     "Keep only EU-protected marine species", None),
    ("protected_csv", "--protected-csv", "TT_PROTECTED_CSV", str, PROTECTED_CSV_DEFAULT,
     "EU protected marine species list ('none' = no protection flags)", None),
    ("obis_mode", "--obis-mode", "TT_OBIS_MODE", str, DEFAULT_OBIS_MODE,
     "OBIS access: 'records' (download records), 'checklist' (per-bin species counts, any area "
     "size) or 'auto' (records if the query has <= max-records)", ["auto", "records", "checklist"]),
    ("max_records", "--max-records", "TT_MAX_RECORDS", int, DEFAULT_MAX_RECORDS,
     "Maximum records to download (obis records mode, gbif); larger queries fail with exit 2", None),
    ("obis_url", "--obis-url", "TT_OBIS_URL", str, OBIS_API, "OBIS API base URL", None),
    ("gbif_url", "--gbif-url", "TT_GBIF_URL", str, GBIF_API, "GBIF API base URL", None),
    ("write_records", "--write-records", "TT_WRITE_RECORDS", str2bool, DEFAULT_WRITE_RECORDS,
     "Write the filtered records to records.csv (records modes only)", None),
    ("png", "--png", "TT_PNG", str2bool, DEFAULT_PNG, "Write quick-look PNGs", None),
    ("output_dir", "--output-dir", "TT_OUTPUT_DIR", str, DEFAULT_OUTPUT_DIR, "Output directory", None),
    ("log_level", "--log-level", "TT_LOG_LEVEL", str, DEFAULT_LOG_LEVEL, "Logging level",
     ["DEBUG", "INFO", "WARNING", "ERROR"]),
]


def build_parser(env=None) -> argparse.ArgumentParser:
    """Build argparse from PARAMS. A set TT_* env var replaces the default, so the
    order of precedence is: CLI flag > environment variable > built-in default."""
    env = os.environ if env is None else env
    p = argparse.ArgumentParser(
        prog="temporal_trends_analysis",
        description="Temporal trends in marine biodiversity from OBIS, GBIF or Darwin Core data.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    for dest, flag, envname, typ, default, hlp, choices in PARAMS:
        if envname in env and env[envname] != "":
            try:
                default = typ(env[envname])
            except (ValueError, argparse.ArgumentTypeError) as exc:
                raise InputError(f"bad value for {envname}={env[envname]!r}: {exc}") from exc
        kw = dict(dest=dest, type=typ, default=default, help=f"{hlp} [env {envname}]")
        if choices:
            kw["choices"] = choices
        if typ is str2bool:
            kw["metavar"] = "BOOL"
        p.add_argument(flag, **kw)
    p.add_argument("--version", action="version", version=__version__)
    return p


def parse_args(argv=None, env=None) -> argparse.Namespace:
    """Parse and validate all parameters; raises InputError (exit 2) on bad values.

    Adds derived attributes used later: ``aoi_obj`` (AOI), ``taxa`` (list) and
    ``group_list`` (list)."""
    env = os.environ if env is None else env
    p = build_parser(env)
    argv = list(sys.argv[1:] if argv is None else argv)
    # a bbox such as "-4,51,9,61" starts with '-': glue it to its option
    for i in range(len(argv) - 2, -1, -1):
        if argv[i] == "--aoi" and argv[i + 1].startswith("-"):
            argv[i:i + 2] = [f"{argv[i]}={argv[i + 1]}"]
    args = p.parse_args(argv)
    # argparse only checks `choices` for CLI values, not for env-provided defaults: check here
    for dest, _flag, envname, _t, _d, _h, choices in PARAMS:
        if choices and getattr(args, dest) not in choices:
            raise InputError(f"{dest}={getattr(args, dest)!r} not in {choices} (check {envname})")
    if args.source == "csv" and not args.input:
        raise InputError("source=csv needs --input (or TT_INPUT)")
    if args.start_year > args.end_year:
        raise InputError(f"start-year {args.start_year} is after end-year {args.end_year}")
    if not YEAR_MIN <= args.start_year <= YEAR_MAX or not YEAR_MIN <= args.end_year <= YEAR_MAX:
        raise InputError(f"years must be within {YEAR_MIN}-{YEAR_MAX}")
    if args.bin_years < 1:
        raise InputError(f"bin-years must be >= 1, got {args.bin_years}")
    # a trend needs at least two time bins
    n_bins = math.ceil((args.end_year - args.start_year + 1) / args.bin_years)
    if n_bins < 2:
        raise InputError(f"the period gives only {n_bins} bin; use a longer period or narrower bins")
    if not 0 < args.alpha < 1:
        raise InputError(f"alpha must be within (0, 1), got {args.alpha}")
    for name in ("rarefy_n", "min_records_bin", "max_records"):
        if getattr(args, name) < 0:
            raise InputError(f"{name} must be >= 0")
    if args.min_bins_species < MIN_BINS_SPECIES_FLOOR or args.min_bins_trend < MIN_BINS_TREND_FLOOR:
        raise InputError(f"min-bins-species must be >= {MIN_BINS_SPECIES_FLOOR} "
                         f"and min-bins-trend >= {MIN_BINS_TREND_FLOOR}")
    args.aoi_obj = resolve_aoi(args.aoi)
    args.taxa = [t.strip() for t in args.taxon.split(",") if t.strip()]
    args.group_list = [g.strip() for g in args.groups.split(",") if g.strip()]
    if args.protected_csv.strip().lower() in ("", "none"):
        args.protected_csv = ""
        if args.protected_only:
            raise InputError("protected-only needs a protected-csv")
    return args


# --------------------------------------------------------------------------
# Area of interest
# --------------------------------------------------------------------------
class AOI:
    """Area of interest in EPSG:4326 degrees.

    kind   'bbox' or 'polygon'
    bounds (minx, miny, maxx, maxy)
    geom   shapely polygon (polygon AOIs only)
    label  short text used in logs, plot titles and summary.json
    """

    def __init__(self, kind, bounds, geom=None, label=""):
        self.kind, self.bounds, self.geom, self.label = kind, tuple(bounds), geom, label

    def wkt(self, max_len=AOI_WKT_MAX_LEN) -> str:
        """WKT sent to the OBIS/GBIF APIs. Long polygons are simplified (and buffered
        outward so no record is lost) to keep the URL short; records are then
        filtered exactly against the original polygon in filter_records()."""
        if self.geom is None:
            x0, y0, x1, y1 = self.bounds
            return f"POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))"
        g = self.geom
        tol = 0.0
        while len(g.wkt) > max_len and tol < AOI_SIMPLIFY_MAX_TOL:
            tol = tol * 2 or AOI_SIMPLIFY_START_TOL
            g = self.geom.simplify(tol).buffer(tol)  # buffered so no record is lost; filtered exactly later
        if len(g.wkt) > max_len:
            g = self.geom.envelope
        from shapely.geometry.polygon import orient
        if g.geom_type == "Polygon":
            g = orient(g, 1.0)  # counter-clockwise (GBIF)
        return g.wkt

    def contains(self, lon, lat) -> np.ndarray:
        """Boolean mask: which points lie inside (or on the edge of) the AOI."""
        lon = np.asarray(lon, dtype=float)
        lat = np.asarray(lat, dtype=float)
        if self.geom is None:
            x0, y0, x1, y1 = self.bounds
            return (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
        import shapely
        return shapely.contains_xy(self.geom, lon, lat) | shapely.intersects_xy(self.geom.boundary, lon, lat)


def parse_bbox(text: str):
    """'minx,miny,maxx,maxy' -> tuple of floats, with range checks."""
    parts = [x.strip() for x in str(text).split(",")]
    if len(parts) != 4:
        raise InputError(f"bbox must be 'minx,miny,maxx,maxy', got {text!r}")
    try:
        minx, miny, maxx, maxy = (float(x) for x in parts)
    except ValueError:
        raise InputError(f"bbox values must be numbers, got {text!r}")
    if not (minx < maxx and miny < maxy):
        raise InputError(f"bbox must satisfy minx<maxx and miny<maxy, got {text!r}")
    if not (-180 <= minx <= 180 and -180 <= maxx <= 180 and -90 <= miny <= 90 and -90 <= maxy <= 90):
        raise InputError(f"bbox must be in EPSG:4326 degrees, got {text!r}")
    return (minx, miny, maxx, maxy)


def resolve_aoi(text: str) -> AOI:
    """Turn the --aoi value into an AOI: 'europe', 'global', WKT, GeoJSON path or bbox."""
    s = str(text).strip()
    if s.lower() in ("europe", "default", ""):
        return AOI("bbox", EUROPE_BBOX, label="europe")
    if s.lower() == "global":
        return AOI("bbox", GLOBAL_BBOX, label="global")
    if s.upper().startswith(("POLYGON", "MULTIPOLYGON")):
        return _aoi_from_geom(_load_wkt(s), "wkt")
    if os.path.exists(s):
        return _aoi_from_geojson(s)
    if s.count(",") == 3:
        return AOI("bbox", parse_bbox(s), label=s)
    if s.lower().endswith((".geojson", ".json")):
        raise NotFoundError(f"AOI file not found: {s}")
    raise InputError(f"AOI must be 'europe', 'global', a bbox, a WKT polygon or a GeoJSON file, got {s!r}")


def _load_wkt(s):
    import shapely.wkt
    try:
        return shapely.wkt.loads(s)
    except Exception as exc:
        raise InputError(f"invalid WKT AOI: {exc}") from exc


def _aoi_from_geojson(path) -> AOI:
    """Read a GeoJSON geometry/Feature/FeatureCollection and merge all polygons."""
    from shapely.geometry import shape
    from shapely.ops import unary_union
    try:
        with open(path, encoding="utf-8") as fh:
            gj = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        raise InputError(f"cannot read AOI file {path}: {exc}") from exc
    if gj.get("type") == "FeatureCollection":
        geoms = [shape(f["geometry"]) for f in gj.get("features", []) if f.get("geometry")]
    elif gj.get("type") == "Feature":
        geoms = [shape(gj["geometry"])]
    else:
        geoms = [shape(gj)]
    if not geoms:
        raise InputError(f"AOI file {path} has no features")
    return _aoi_from_geom(unary_union(geoms), os.path.basename(path))


def _aoi_from_geom(geom, label) -> AOI:
    """Validate a shapely geometry (polygon, degrees) and repair it if invalid."""
    if geom.is_empty or geom.geom_type not in ("Polygon", "MultiPolygon"):
        raise InputError(f"AOI must be a polygon (got {geom.geom_type})")
    if not geom.is_valid:
        geom = geom.buffer(0)
    minx, miny, maxx, maxy = geom.bounds
    if minx < -180 or maxx > 180 or miny < -90 or maxy > 90:
        raise InputError("AOI polygon must be in EPSG:4326 degrees")
    return AOI("polygon", geom.bounds, geom=geom, label=label)


# --------------------------------------------------------------------------
# Time bins
# --------------------------------------------------------------------------
def make_bins(start, end, width) -> pd.DataFrame:
    """Table of time bins, e.g. 1990-1994, 1995-1999, ... The last bin may be shorter
    than `width` (bin_complete = False). bin_mid is the x value used in trend tests."""
    rows = []
    for s in range(start, end + 1, width):
        e = min(s + width - 1, end)
        rows.append(dict(bin=f"{s}-{e}", bin_start=s, bin_end=e, bin_mid=(s + e) / 2,
                         bin_complete=(e - s + 1) == width))
    return pd.DataFrame(rows)


def assign_bin(years, start, width) -> np.ndarray:
    """Index of the bin each year falls in (0 = first bin)."""
    return ((np.asarray(years, dtype=int) - start) // width).astype(int)


# --------------------------------------------------------------------------
# HTTP
# --------------------------------------------------------------------------
def http_json(url, params=None, retries=HTTP_RETRIES, timeout=HTTP_TIMEOUT_S):
    """GET a JSON API with retries (exponential back-off: 1, 2, 4, 8 s).

    400 -> InputError (the API rejected the query), 404 -> NotFoundError; other
    failures are retried, then raise RuntimeError (exit 1). Besides the socket
    `timeout`, each attempt has a hard total deadline of 3 x timeout, because a
    server that keeps sending a few bytes never triggers the socket timeout
    (seen with GBIF at deep offsets)."""
    if params:
        url = url + "?" + urllib.parse.urlencode(params, doseq=True)
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            # total limit: a server trickling bytes never hits `timeout`
            deadline = time.monotonic() + HTTP_DEADLINE_FACTOR * timeout
            buf = bytearray()
            with urllib.request.urlopen(req, timeout=timeout) as r:
                while chunk := r.read(HTTP_CHUNK_BYTES):
                    buf += chunk
                    if time.monotonic() > deadline:
                        raise TimeoutError(f"response not complete after {HTTP_DEADLINE_FACTOR * timeout} s")
            return json.loads(buf.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 404):
                body = exc.read().decode("utf-8", "replace")[:API_ERROR_MAX_CHARS]
                if exc.code == 404:
                    raise NotFoundError(f"{url} -> 404") from exc
                raise InputError(f"API rejected the query ({exc.code}): {body}") from exc
            last = exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as exc:
            last = exc
        wait = 2 ** attempt
        LOG.warning("request failed (%s), retry in %ss: %s", last, wait, url[:200])
        time.sleep(wait)
    raise RuntimeError(f"request failed after {retries} attempts: {last}")


# --------------------------------------------------------------------------
# Record normalisation (all sources end up in this schema)
# --------------------------------------------------------------------------
# The common record schema. Whatever the source, normalise_records() produces
# exactly these columns, so everything downstream is source-independent.
#   species     binomial 'Genus species' (subspecies merged into the species)
#   aphiaid     WoRMS id (OBIS / scientificNameID), gbif_key: GBIF backbone key
#   event_id    sampling event (eventID, or dataset|date|lat|lon when missing)
#   abundance   individualCount, else organismQuantity (NaN when absent)
REC_COLS = ["species", "aphiaid", "gbif_key", "year", "event_date", "lat", "lon", "event_id", "dataset",
            "abundance"] + RANKS


def _col(df, *names):
    """First column of `df` matching one of `names` (case-insensitive), or None."""
    lower = {c.lower(): c for c in df.columns}
    for n in names:
        if n.lower() in lower:
            return df[lower[n.lower()]]
    return None


def binomial(name):
    """Reduce a scientific name to 'Genus species'; None if not identified to species.

    'Gadus morhua Linnaeus, 1758' -> 'Gadus morhua'; 'Gadus cf. morhua' -> 'Gadus morhua';
    'Gadus' / 'Gadus sp.' -> None."""
    if not isinstance(name, str):
        return None
    parts = re.sub(r"\s+", " ", name.strip()).split(" ")
    parts = [p for p in parts if p not in ("cf.", "aff.", "cf", "aff")]
    if len(parts) < 2 or not parts[0][:1].isupper() or not parts[1][:1].islower() or parts[1] in ("sp.", "spp.", "sp"):
        return None
    return f"{parts[0]} {parts[1]}"


def year_from_date(s):
    """Year from an ISO eventDate ('2003-05-05', '2003-05/2003-06' -> 2003)."""
    if not isinstance(s, str):
        return np.nan
    m = re.match(r"\s*(\d{4})", s)
    return float(m.group(1)) if m else np.nan


def aphia_from(df):
    """WoRMS AphiaID from an aphiaID column or from a WoRMS scientificNameID LSID."""
    a = _col(df, "aphiaID", "aphiaid", "speciesid")
    if a is not None:
        return pd.to_numeric(a, errors="coerce")
    sid = _col(df, "scientificNameID")
    if sid is not None:
        return pd.to_numeric(sid.astype(str).str.extract(r"marinespecies\.org:taxname:(\d+)")[0], errors="coerce")
    return pd.Series(np.nan, index=df.index)


def normalise_records(df: pd.DataFrame, source: str) -> tuple[pd.DataFrame, dict]:
    """Map a Darwin Core-like table to REC_COLS; returns (records, drop counts)."""
    drops = {"input_rows": int(len(df))}
    if df.empty:
        return pd.DataFrame(columns=REC_COLS), drops
    out = pd.DataFrame(index=df.index)
    # 1) drop absence records (occurrenceStatus = absent, or OBIS absence = true)
    status = _col(df, "occurrenceStatus")
    keep = pd.Series(True, index=df.index)
    if status is not None:
        keep &= ~status.astype(str).str.lower().isin(ABSENT_STATUS_VALUES)
    absence = _col(df, "absence")
    if absence is not None:
        keep &= ~absence.astype(str).str.lower().isin(ABSENCE_FLAG_VALUES)
    drops["absence_records"] = int((~keep).sum())

    # 2) species name: prefer a 'species' column; otherwise take scientificName,
    #    but only when taxonRank says species level (or below, or is missing)
    sp = _col(df, "species")
    sci = _col(df, "scientificName")
    rank = _col(df, "taxonRank")
    name = sp if sp is not None else pd.Series(None, index=df.index, dtype=object)
    if sci is not None:
        cand = sci.map(binomial)
        if rank is not None:
            r = rank.astype(str).str.lower()
            cand = cand.where(r.isin(SPECIES_LEVEL_RANKS))
        name = name.where(name.notna() & (name.astype(str).str.strip() != ""), cand)
    out["species"] = name.map(lambda v: binomial(v) if isinstance(v, str) else None)
    # 3) taxon identifiers: WoRMS AphiaID (OBIS's speciesid is the accepted species id)
    #    and the GBIF backbone key; used to match the protected-species list
    out["aphiaid"] = aphia_from(df)
    if source == "obis":
        sid = _col(df, "speciesid")
        if sid is not None:
            out["aphiaid"] = pd.to_numeric(sid, errors="coerce").fillna(out["aphiaid"])
    gk = _col(df, "speciesKey", "acceptedTaxonKey", "taxonKey") if source != "obis" else None
    out["gbif_key"] = pd.to_numeric(gk, errors="coerce") if gk is not None else np.nan
    # 4) year: 'year' column, else parsed from eventDate
    yr = _col(df, "year", "date_year")
    ev_date = _col(df, "eventDate")
    years = pd.to_numeric(yr, errors="coerce") if yr is not None else pd.Series(np.nan, index=df.index)
    if ev_date is not None:
        years = years.fillna(ev_date.map(year_from_date))
    out["year"] = years
    out["event_date"] = ev_date.astype(str).str.slice(0, 10) if ev_date is not None else ""
    out["lat"] = pd.to_numeric(_col(df, "decimalLatitude"), errors="coerce") if _col(df, "decimalLatitude") is not None else np.nan
    out["lon"] = pd.to_numeric(_col(df, "decimalLongitude"), errors="coerce") if _col(df, "decimalLongitude") is not None else np.nan
    # 5) dataset and sampling event (used for effort columns n_datasets / n_events)
    ds = _col(df, "dataset_id", "datasetKey", "datasetID", "datasetName", "collectionCode")
    out["dataset"] = ds.astype(str) if ds is not None else "input"
    eid = _col(df, "eventID")
    derived = (out["dataset"].astype(str) + "|" + out["event_date"].astype(str) + "|"
               + out["lat"].round(EVENT_COORD_DECIMALS).astype(str) + "|"
               + out["lon"].round(EVENT_COORD_DECIMALS).astype(str))
    if eid is not None:
        e = eid.astype(str)
        out["event_id"] = (out["dataset"].astype(str) + "|" + e).where(eid.notna() & (e.str.strip() != ""), derived)
    else:
        out["event_id"] = derived
    # 6) abundance: individualCount, else a numeric organismQuantity; negatives ignored
    ab = _col(df, "individualCount")
    oq = _col(df, "organismQuantity")
    abundance = pd.to_numeric(ab, errors="coerce") if ab is not None else pd.Series(np.nan, index=df.index)
    if oq is not None:
        abundance = abundance.fillna(pd.to_numeric(oq, errors="coerce"))
    out["abundance"] = abundance.where(abundance >= 0)
    # 7) higher taxonomy, used to form the groups (--group-rank)
    for r in RANKS:
        c = _col(df, r)
        out[r] = c.astype(str).where(c.notna()) if c is not None else None
    # apply the absence filter, then drop records not identified to species
    out = out[keep]
    n = len(out)
    out = out[out["species"].notna()]
    drops["not_species_level"] = int(n - len(out))
    return out[REC_COLS].reset_index(drop=True), drops


def filter_records(rec, args, drops) -> pd.DataFrame:
    """Keep records inside the period and AOI (and taxa, for local files), then
    de-duplicate. Each step records how many rows it removed in `drops`."""
    n = len(rec)
    rec = rec[rec["year"].notna()]
    drops["no_year"] = int(n - len(rec))
    n = len(rec)
    rec = rec[(rec["year"] >= args.start_year) & (rec["year"] <= args.end_year)]
    drops["outside_period"] = int(n - len(rec))
    n = len(rec)
    rec = rec[rec["lat"].notna() & rec["lon"].notna()]
    drops["no_coordinates"] = int(n - len(rec))
    n = len(rec)
    rec = rec[args.aoi_obj.contains(rec["lon"].values, rec["lat"].values)]
    drops["outside_aoi"] = int(n - len(rec))
    # OBIS/GBIF were already queried by taxon; local files are filtered here by
    # AphiaID or by name (species or any higher rank, e.g. "Echinodermata")
    if args.source == "csv" and args.taxa:
        n = len(rec)
        ids = {float(t) for t in args.taxa if t.isdigit()}
        names = {t.lower() for t in args.taxa if not t.isdigit()}
        m = rec["aphiaid"].isin(ids) | rec["species"].str.lower().isin(names)
        for r in RANKS:
            m |= rec[r].astype(str).str.lower().isin(names)
        rec = rec[m]
        drops["other_taxa"] = int(n - len(rec))
    # the same observation is often published twice (e.g. via two networks)
    if args.dedupe:
        n = len(rec)
        rec = rec.drop_duplicates(subset=DEDUPE_COLUMNS)
        drops["duplicates"] = int(n - len(rec))
    rec = rec.copy()
    rec["year"] = rec["year"].astype(int)
    return rec.reset_index(drop=True)


# --------------------------------------------------------------------------
# Local Darwin Core input
# --------------------------------------------------------------------------
def read_table(path_or_buf, sep=None, **kw) -> pd.DataFrame:
    """Read a CSV/TSV as strings; tab for .tsv/.txt/.tab, otherwise sniff the separator."""
    if sep is None:
        name = str(getattr(path_or_buf, "name", path_or_buf)).lower()
        sep = "\t" if name.endswith((".tsv", ".txt", ".tab")) else None
    return pd.read_csv(path_or_buf, sep=sep, engine="python" if sep is None else "c", dtype=str,
                       keep_default_na=True, na_values=["", "NA", "NaN"], encoding="utf-8-sig", **kw)


def join_events(occ: pd.DataFrame, ev: pd.DataFrame) -> pd.DataFrame:
    """Fill date / coordinates of occurrences from their (parent) events.

    In sampling-event datasets the date and position are stored once per event,
    not on every occurrence. This joins them onto the occurrences via eventID.
    Child events (e.g. a sample within a station visit) that lack a field take
    it from their parentEventID, up to three levels up."""
    ev = ev.copy()
    if "eventID" not in ev.columns:
        if "id" in ev.columns:
            ev["eventID"] = ev["id"]
        else:
            raise InputError("event table has no eventID column")
    if "eventID" not in occ.columns:
        if "coreid" in occ.columns:
            occ = occ.assign(eventID=occ["coreid"])
        else:
            raise InputError("occurrence table has no eventID column to join events on")
    fields = [c for c in ("eventDate", "year", "decimalLatitude", "decimalLongitude", "datasetID", "datasetName")
              if c in ev.columns]
    ev = ev.drop_duplicates("eventID").set_index("eventID")
    if "parentEventID" in ev.columns:  # inherit missing fields from parents (up to EVENT_PARENT_LEVELS)
        for _ in range(EVENT_PARENT_LEVELS):
            par = ev["parentEventID"]
            for f in fields:
                miss = ev[f].isna() & par.notna()
                if miss.any():
                    ev.loc[miss, f] = par[miss].map(ev[f])
    ev = ev[fields]
    occ = occ.drop(columns=[c for c in fields if c in occ.columns and occ[c].isna().all()])
    merged = occ.join(ev, on="eventID", rsuffix="_event")
    for f in fields:
        if f + "_event" in merged.columns:
            merged[f] = merged[f].fillna(merged.pop(f + "_event"))
    return merged


def read_dwca(path) -> pd.DataFrame:
    """Read a Darwin Core Archive (zip) using its meta.xml.

    meta.xml lists the core file and the extension files, their separators and
    which column holds which Darwin Core term. Occurrence core -> returned as is.
    Event core + Occurrence extension -> occurrences joined to their events."""
    ns = {"d": "http://rs.tdwg.org/dwc/text/"}
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile as exc:
        raise InputError(f"not a zip file: {path}") from exc
    with z:
        try:
            meta = ET.fromstring(z.read("meta.xml"))
        except KeyError as exc:
            raise InputError("DwC-A zip has no meta.xml") from exc

        def load(node, idtag):
            """Read one core/extension file and name its columns after the DwC terms."""
            loc = node.find("d:files/d:location", ns).text.strip()
            sep = node.get("fieldsTerminatedBy", ",").encode().decode("unicode_escape")
            loc_head = z.open(loc).readline().decode("utf-8", "replace")
            if sep == " " and "\t" in loc_head:  # a raw tab in an XML attribute is normalised to a space
                sep = "\t"
            skip = int(node.get("ignoreHeaderLines", "0"))
            cols = {}
            idn = node.find(f"d:{idtag}", ns)
            if idn is not None:
                cols[int(idn.get("index"))] = "id" if idtag == "id" else "coreid"
            for f in node.findall("d:field", ns):
                if f.get("index") is not None:
                    cols[int(f.get("index"))] = f.get("term").rstrip("/").split("/")[-1]
            with z.open(loc) as fh:
                df = pd.read_csv(fh, sep=sep, header=None, skiprows=skip, dtype=str, quoting=csv.QUOTE_NONE
                                 if sep == "\t" else csv.QUOTE_MINIMAL, encoding="utf-8")
            df = df[[c for c in sorted(cols) if c < df.shape[1]]]
            df.columns = [cols[c] for c in df.columns]
            df = df.loc[:, ~df.columns.duplicated()]
            return node.get("rowType", "").split("/")[-1], df

        core_type, core = load(meta.find("d:core", ns), "id")
        exts = [load(e, "coreid") for e in meta.findall("d:extension", ns)]
    if core_type == "Occurrence":
        return core
    if core_type == "Event":
        occ = [d for t, d in exts if t == "Occurrence"]
        if not occ:
            raise InputError("event-core DwC-A has no Occurrence extension")
        return join_events(occ[0], core)
    raise InputError(f"unsupported DwC-A core type {core_type!r} (need Occurrence or Event)")


def load_csv_source(args) -> pd.DataFrame:
    """--source csv: read the CSV/TSV or DwC-A, plus the optional --event-file."""
    path = args.input
    if not os.path.exists(path):
        raise NotFoundError(f"input file not found: {path}")
    if path.lower().endswith(".zip"):
        df = read_dwca(path)
    else:
        try:
            df = read_table(path)
        except (pd.errors.ParserError, UnicodeDecodeError) as exc:
            raise InputError(f"cannot parse {path}: {exc}") from exc
    if args.event_file:
        if not os.path.exists(args.event_file):
            raise NotFoundError(f"event file not found: {args.event_file}")
        df = join_events(df, read_table(args.event_file))
    LOG.info("read %d rows from %s", len(df), path)
    return df


# --------------------------------------------------------------------------
# OBIS
# --------------------------------------------------------------------------
# Only these fields are requested from OBIS (keeps the download small).
OBIS_FIELDS = ["id", "scientificName", "species", "speciesid", "aphiaID", "taxonRank", "eventDate", "date_year",
               "decimalLatitude", "decimalLongitude", "eventID", "dataset_id", "individualCount",
               "organismQuantity", "occurrenceStatus", "absence"] + RANKS


def obis_queries(args):
    """One base query per taxon (or a single query for all taxa)."""
    base = {"geometry": args.aoi_obj.wkt(), "absence": "false"}
    if args.aoi_obj.label == "global":
        base.pop("geometry")
    if not args.taxa:
        return [("all taxa", base)]
    out = []
    for t in args.taxa:
        q = dict(base)
        q["taxonid" if t.isdigit() else "scientificname"] = t
        out.append((t, q))
    return out


def obis_dates(start, end):
    """OBIS date filter covering whole years start..end."""
    return {"startdate": f"{start}-01-01", "enddate": f"{end}-12-31"}


def obis_total(url, q, start, end) -> int:
    """Number of OBIS records matching a query (size=1, so almost nothing is downloaded)."""
    return int(http_json(f"{url}/occurrence", {**q, **obis_dates(start, end), "size": 1}).get("total", 0))


def check_taxa_obis(args):
    """Fail early (exit 3) when a --taxon id or name is unknown to OBIS."""
    for t in args.taxa:
        if t.isdigit():
            r = http_json(f"{args.obis_url}/taxon/{t}")
        else:
            r = http_json(f"{args.obis_url}/taxon/{urllib.parse.quote(t)}")
        if not r.get("results"):
            raise NotFoundError(f"taxon {t!r} not found in OBIS")


def fetch_obis_records(args, queries) -> pd.DataFrame:
    """Download all matching OBIS records, OBIS_PAGE_SIZE (5,000) per page.

    Paging uses OBIS's `after` cursor (the id of the last record received),
    which stays fast at any depth, unlike offset paging."""
    frames = []
    for label, q in queries:
        after, got = None, 0
        while True:
            params = {**q, **obis_dates(args.start_year, args.end_year), "size": OBIS_PAGE_SIZE,
                      "fields": ",".join(OBIS_FIELDS)}
            if after:
                params["after"] = after
            r = http_json(f"{args.obis_url}/occurrence", params)
            res = r.get("results", [])
            if not res:
                break
            frames.append(pd.DataFrame(res))
            got += len(res)
            after = res[-1]["id"]
            LOG.info("OBIS %s: %d / %s records", label, got, r.get("total"))
            if len(res) < OBIS_PAGE_SIZE:
                break
    if not frames:
        return pd.DataFrame(columns=OBIS_FIELDS)
    df = pd.concat(frames, ignore_index=True)
    return df.drop_duplicates("id")


def fetch_obis_checklist(args, queries, bins) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-bin species record counts from /checklist (no record download).

    For every time bin, OBIS is asked for the list of taxa with their number of
    records in the area. Only species-rank taxa are kept. This scales to
    European queries with millions of records, at the cost of no event/dataset
    counts, no abundances and no de-duplication.

    Returns (counts with species-level taxa, effort per bin)."""
    rows, eff = [], []
    for b in bins.itertuples():
        total = 0
        for label, q in queries:
            dq = {**q, **obis_dates(b.bin_start, b.bin_end)}
            total += obis_total(args.obis_url, q, b.bin_start, b.bin_end)
            skip = 0
            while True:
                r = http_json(f"{args.obis_url}/checklist", {**dq, "size": OBIS_PAGE_SIZE, "skip": skip})
                res = r.get("results", [])
                for t in res:
                    if str(t.get("taxonRank", "")).lower() != "species" or not t.get("records"):
                        continue
                    rows.append({"bin": b.bin, "species": t.get("species") or t.get("scientificName"),
                                 "aphiaid": t.get("speciesid") or t.get("taxonID"), "n_records": int(t["records"]),
                                 **{rk: t.get(rk) for rk in RANKS}})
                skip += len(res)
                if not res or skip >= r.get("total", 0):
                    break
            LOG.info("OBIS checklist %s %s: %d taxa", b.bin, label, skip)
        eff.append({"bin": b.bin, "n_records_all_ranks": total})
    counts = pd.DataFrame(rows, columns=["bin", "species", "aphiaid", "n_records"] + RANKS)
    counts = counts.groupby(["bin", "species"], as_index=False).agg(
        {"aphiaid": "first", "n_records": "sum", **{rk: "first" for rk in RANKS}})
    return counts, pd.DataFrame(eff)


# --------------------------------------------------------------------------
# GBIF
# --------------------------------------------------------------------------
def gbif_base(args) -> dict:
    """Base GBIF search query: presence records with coordinates and no geospatial
    issues, in the period and AOI; taxon names are resolved to backbone keys."""
    q = {"hasCoordinate": "true", "occurrenceStatus": "PRESENT", "hasGeospatialIssue": "false",
         "year": f"{args.start_year},{args.end_year}"}
    if args.aoi_obj.label != "global":
        q["geometry"] = args.aoi_obj.wkt()
    keys = [t for t in args.taxa if t.isdigit()]
    names = [t for t in args.taxa if not t.isdigit()]
    for n in names:  # resolve names to backbone keys
        m = http_json(f"{args.gbif_url}/species/match", {"name": n, "strict": "true"})
        if not m.get("usageKey"):
            raise NotFoundError(f"taxon {n!r} not found in the GBIF backbone")
        keys.append(str(m["usageKey"]))
    if keys:
        q["taxonKey"] = keys
    return q


def fetch_gbif_records(args) -> pd.DataFrame:
    """Download GBIF records via the search API (max 100,000 per query).

    Returns (records, query, total). Queries above the limit fail with exit 2
    instead of being silently truncated, which would bias the trends."""
    q = gbif_base(args)
    first = http_json(f"{args.gbif_url}/occurrence/search", {**q, "limit": 0})
    total = int(first.get("count", 0))
    cap = min(args.max_records, GBIF_OFFSET_LIMIT)
    LOG.info("GBIF query matches %d records", total)
    if total > cap:
        raise InputError(f"GBIF query matches {total} records > limit {cap} (max-records, GBIF search API cap "
                         f"{GBIF_OFFSET_LIMIT}); narrow aoi/taxon/years, or use a GBIF download as --source csv")
    # Page one year at a time: GBIF answers very slowly at deep offsets (checked 2026-12-01: pages past
    # offset ~10,000 of a geometry query took > 90 s), so small per-year offsets keep every request fast.
    rows = []
    for year in range(args.start_year, args.end_year + 1):
        qy = {**q, "year": str(year)}
        offset, n_year = 0, None
        while n_year is None or offset < n_year:
            r = http_json(f"{args.gbif_url}/occurrence/search", {**qy, "limit": GBIF_PAGE_SIZE, "offset": offset})
            n_year = int(r.get("count", 0)) if n_year is None else n_year
            res = r.get("results", [])
            if not res:
                break
            rows.extend(res)
            offset += len(res)
            if r.get("endOfRecords"):
                break
        LOG.info("GBIF %d: %d records (%d / %d)", year, offset, len(rows), total)
    df = pd.DataFrame(rows)
    if "key" in df.columns:
        df = df.drop_duplicates("key")
    return df, q, total


# --------------------------------------------------------------------------
# Protected species
# --------------------------------------------------------------------------
def load_protected(path) -> dict | None:
    """Load the EU protected marine species list into three lookup tables
    (by AphiaID, by GBIF key, by binomial name), each mapping to a short label
    such as 'HD II;IV; OSPAR'. Returns None when no list is used."""
    if not path:
        return None
    if not os.path.exists(path):
        raise NotFoundError(f"protected species list not found: {path}")
    p = pd.read_csv(path, dtype=str)
    need = {"aphiaid", "scientific_name"}
    if not need <= set(p.columns):
        raise InputError(f"protected list {path} lacks columns {need - set(p.columns)}")

    def label(r):
        """Short text naming the instruments that list the species."""
        parts = []
        if isinstance(r.get("hd_annex"), str) and r["hd_annex"].strip():
            parts.append(f"HD {r['hd_annex']}")
        if str(r.get("bd_annex_i")).lower() == "true":
            parts.append("BD I")
        if str(r.get("ospar")).lower() == "true":
            parts.append("OSPAR")
        if isinstance(r.get("barcelona_annex"), str) and r["barcelona_annex"].strip():
            parts.append(f"Barcelona {r['barcelona_annex']}")
        if isinstance(r.get("helcom_category"), str) and r["helcom_category"].strip():
            parts.append(f"HELCOM {r['helcom_category']}")
        return "; ".join(parts)

    by_aphia, by_gbif, by_name = {}, {}, {}
    for r in p.to_dict("records"):
        lab = label(r) or "listed"
        for col in ("aphiaid", "mpaeu_taxonid"):
            v = pd.to_numeric(r.get(col), errors="coerce")
            if pd.notna(v):
                by_aphia[int(v)] = lab
        v = pd.to_numeric(r.get("gbif_taxon_key"), errors="coerce")
        if pd.notna(v):
            by_gbif[int(v)] = lab
        for col in ("scientific_name", "gbif_scientific_name"):
            b = binomial(r.get(col))
            if b:
                by_name[b.lower()] = lab
    return {"aphia": by_aphia, "gbif": by_gbif, "name": by_name, "n": len(p), "path": path}


def protection_of(species, aphiaid, gbif_key, prot) -> str:
    """Protection label of one species ('' = not listed). Match order: AphiaID,
    GBIF key, then name, so that synonyms with a known id still match."""
    if prot is None:
        return ""
    if pd.notna(aphiaid) and int(aphiaid) in prot["aphia"]:
        return prot["aphia"][int(aphiaid)]
    if pd.notna(gbif_key) and int(gbif_key) in prot["gbif"]:
        return prot["gbif"][int(gbif_key)]
    return prot["name"].get(str(species).lower(), "")


# --------------------------------------------------------------------------
# Diversity and trend statistics
# --------------------------------------------------------------------------
def rarefied_richness(counts, n) -> float:
    """Hurlbert (1971) expected species richness in a random subsample of n records.

    Answers "how many species would we have seen with only n records?", so bins
    with very different sampling effort can be compared. For each species i
    with N_i of the N records, the chance it is missed by a subsample of n is
    C(N - N_i, n) / C(N, n); expected richness = sum over species of (1 - that).
    Log-gamma is used so large N does not overflow."""
    from scipy.special import gammaln
    c = np.asarray(counts, dtype=float)
    c = c[c > 0]
    N = c.sum()
    if n <= 0 or n > N:
        return float("nan")
    if n == N:
        return float(len(c))
    # 1 - C(N-Ni, n) / C(N, n); zero when N-Ni < n
    rem = N - c
    ok = rem >= n
    lp = np.full(c.shape, -np.inf)
    lp[ok] = (gammaln(rem[ok] + 1) + gammaln(N - n + 1) - gammaln(rem[ok] - n + 1) - gammaln(N + 1))
    return float(np.sum(1 - np.exp(lp)))


def chao1(counts) -> float:
    """Chao1 estimate of total richness, including species not yet observed.

    Uses singletons f1 (species with 1 record) and doubletons f2 (2 records):
    S_obs + f1 (f1 - 1) / (2 (f2 + 1)). Many singletons -> many species missed."""
    c = np.asarray(counts, dtype=float)
    c = c[c > 0]
    f1, f2 = float(np.sum(c == 1)), float(np.sum(c == 2))
    return float(len(c) + f1 * (f1 - 1) / (2 * (f2 + 1)))  # bias-corrected (Chao 1987/2005)


def diversity(weights) -> dict:
    """Shannon H' = -sum p ln p, Gini-Simpson 1 - sum p^2 and Pielou J = H' / ln S,
    with p = each species' share of the weights (records or abundance)."""
    w = np.asarray(weights, dtype=float)
    w = w[w > 0]
    s = len(w)
    if s == 0:
        return {"shannon": float("nan"), "simpson": float("nan"), "pielou": float("nan")}
    p = w / w.sum()
    h = float(-np.sum(p * np.log(p)))
    return {"shannon": h, "simpson": float(1 - np.sum(p ** 2)), "pielou": h / math.log(s) if s > 1 else float("nan")}


def mann_kendall(y) -> dict:
    """Mann-Kendall trend test (normal approximation, tie-corrected variance, continuity correction).

    Non-parametric test for a monotonic trend: S counts, over all pairs of bins,
    how often the later value is higher (+1) or lower (-1). S > 0 suggests an
    increase. tau = S / number of pairs (-1..1). p is two-sided. It needs no
    normal distribution and is robust to outliers, which suits noisy
    biodiversity series; with n = 4 bins the smallest possible p is about 0.09."""
    from scipy.stats import norm
    y = np.asarray(y, dtype=float)
    n = len(y)
    s = 0.0
    for i in range(n - 1):
        s += np.sign(y[i + 1:] - y[i]).sum()
    _, t = np.unique(y, return_counts=True)
    var = (n * (n - 1) * (2 * n + 5) - np.sum(t * (t - 1) * (2 * t + 5))) / 18.0
    if var <= 0:
        z, p = 0.0, 1.0
    else:
        z = (s - np.sign(s)) / math.sqrt(var)
        p = float(2 * norm.sf(abs(z)))
    return {"mk_s": float(s), "mk_var": float(var), "mk_z": float(z), "mk_p": p,
            "mk_tau": float(s / (n * (n - 1) / 2))}


def sens_slope(x, y) -> tuple[float, float]:
    """Theil-Sen slope: the median of the slopes between all pairs of points (here
    per year, because x = bin mid-years); robust to outliers. Returns
    (slope, intercept), intercept = median(y - slope * x)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    sl = [(y[j] - y[i]) / (x[j] - x[i]) for i, j in combinations(range(len(x)), 2) if x[j] != x[i]]
    if not sl:
        return float("nan"), float("nan")
    b = float(np.median(sl))
    return b, float(np.median(y - b * x))


TREND_COLUMNS = ["group", "metric", "n_bins", "first_value", "last_value", "mk_s", "mk_var", "mk_z", "mk_p",
                 "mk_tau", "sen_slope_per_year", "sen_intercept", "ols_slope_per_year", "ols_p",
                 "pct_change_per_decade", "trend"]   # columns of trends.csv


def trend_test(x, y, alpha, min_n) -> dict:
    """Run Mann-Kendall, Sen's slope and OLS on one series (x = bin mid-years).

    trend = 'increasing' / 'decreasing' if the Mann-Kendall p < alpha, else
    'no trend'; 'insufficient data' if fewer than `min_n` values.
    pct_change_per_decade = 10 x Sen slope relative to the fitted first value."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ok = np.isfinite(y)
    x, y = x[ok], y[ok]
    # round away floating-point noise (e.g. rarefied richness 4.9999999999 vs 5.0) so that it does not
    # create Mann-Kendall signs or ties that are not in the data
    y = np.array([float(f"{v:.{TREND_SIG_DIGITS}g}") for v in y])
    out = {"n_bins": int(len(y)), "first_value": float(y[0]) if len(y) else float("nan"),
           "last_value": float(y[-1]) if len(y) else float("nan")}
    if len(y) < min_n:
        out.update(mk_s=np.nan, mk_var=np.nan, mk_z=np.nan, mk_p=np.nan, mk_tau=np.nan,
                   sen_slope_per_year=np.nan, sen_intercept=np.nan, ols_slope_per_year=np.nan, ols_p=np.nan,
                   pct_change_per_decade=np.nan, trend="insufficient data")
        return out
    from scipy.stats import linregress
    mk = mann_kendall(y)
    b, a = sens_slope(x, y)
    if np.ptp(y) == 0:
        ols_b, ols_p = 0.0, 1.0
    else:
        lr = linregress(x, y)
        ols_b, ols_p = float(lr.slope), float(lr.pvalue)
    fitted_first = a + b * x[0]
    pct = 100 * b * YEARS_PER_DECADE / abs(fitted_first) if fitted_first not in (0,) and np.isfinite(fitted_first) else np.nan
    trend = "no trend"
    if mk["mk_p"] < alpha:
        trend = "increasing" if mk["mk_s"] > 0 else "decreasing"
    out.update(mk, sen_slope_per_year=b, sen_intercept=a, ols_slope_per_year=ols_b, ols_p=ols_p,
               pct_change_per_decade=float(pct) if np.isfinite(pct) else np.nan, trend=trend)
    return out


def beta_pair(a_set, b_set, a_vec, b_vec) -> dict:
    """Compositional change between two bins (0 = identical, 1 = nothing shared).

    a_set/b_set: species present; a_vec/b_vec: relative weights of the same
    species list (each sums to 1). With a = shared, b = only first, c = only second:
      jaccard  (b + c) / (a + b + c)
      sorensen (b + c) / (2a + b + c), split (Baselga 2010) into
        beta_sim  turnover: species replaced by other species
        beta_sne  nestedness: species simply added or lost
      bray_curtis  sum |p1 - p2| / sum (p1 + p2): change in relative frequencies
    """
    a = len(a_set & b_set)
    b = len(a_set - b_set)
    c = len(b_set - a_set)
    tot = a + b + c
    sor = (b + c) / (2 * a + b + c) if tot else float("nan")
    sim = min(b, c) / (a + min(b, c)) if (a + min(b, c)) else float("nan")
    den = float(np.sum(a_vec + b_vec))
    return {"n_shared": a, "n_only_first": b, "n_only_second": c,
            "jaccard": (b + c) / tot if tot else float("nan"), "sorensen": sor, "beta_sim_turnover": sim,
            "beta_sne_nestedness": sor - sim if tot else float("nan"),
            "bray_curtis": float(np.sum(np.abs(a_vec - b_vec)) / den) if den else float("nan")}


# --------------------------------------------------------------------------
# Core analysis on aggregated counts
# --------------------------------------------------------------------------
def aggregate_records(rec, args, bins) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Records -> (counts, effort).

    counts: one row per (group, bin, species) with n_records and summed abundance.
    effort: one row per (group, bin) with distinct events and datasets, plus the
    share of records that carry an abundance (also for the ALL group)."""
    rec = rec.copy()
    rec["bin"] = bins["bin"].values[assign_bin(rec["year"], args.start_year, args.bin_years)]
    rec["group"] = rec[args.group_rank].fillna(UNASSIGNED_GROUP) if args.group_rank != "none" else ALL
    counts = rec.groupby(["group", "bin", "species"], as_index=False).agg(
        n_records=("species", "size"), abundance=("abundance", lambda s: s.sum(min_count=1)),
        aphiaid=("aphiaid", "first"), gbif_key=("gbif_key", "first"))
    eff_g = rec.groupby(["group", "bin"]).agg(n_events=("event_id", "nunique"), n_datasets=("dataset", "nunique"),
                                              abundance_coverage=("abundance", lambda s: s.notna().mean()))
    if args.group_rank != "none":
        eff_all = rec.groupby("bin").agg(n_events=("event_id", "nunique"), n_datasets=("dataset", "nunique"),
                                         abundance_coverage=("abundance", lambda s: s.notna().mean()))
        eff_all["group"] = ALL
        eff_g = pd.concat([eff_g.reset_index(), eff_all.reset_index()], ignore_index=True)
    else:
        eff_g = eff_g.reset_index()
    return counts, eff_g


def checklist_to_counts(cl, args) -> tuple[pd.DataFrame, pd.DataFrame]:
    """OBIS checklist rows -> the same (counts, effort) shape as aggregate_records;
    effort is empty because the checklist has no event or dataset information."""
    cl = cl.copy()
    cl["group"] = cl[args.group_rank].fillna(UNASSIGNED_GROUP) if args.group_rank != "none" else ALL
    counts = cl[["group", "bin", "species", "n_records", "aphiaid"]].copy()
    counts["abundance"] = np.nan
    counts["gbif_key"] = np.nan
    return counts, pd.DataFrame(columns=["group", "bin", "n_events", "n_datasets", "abundance_coverage"])


def add_all_group(counts) -> pd.DataFrame:
    """Append the ALL group: every species summed over all taxonomic groups."""
    if (counts["group"] == ALL).all():
        return counts
    allc = counts.groupby(["bin", "species"], as_index=False).agg(
        n_records=("n_records", "sum"), abundance=("abundance", lambda s: s.sum(min_count=1)),
        aphiaid=("aphiaid", "first"), gbif_key=("gbif_key", "first"), protection=("protection", "first"))
    allc["group"] = ALL
    return pd.concat([counts, allc], ignore_index=True)


def analyse(counts, effort, bins, args, prot) -> dict:
    """Run every analysis on the aggregated counts.

    counts: group, bin, species, n_records, abundance, aphiaid, gbif_key (no ALL group yet).
    Steps: (1) filter groups / protected species and add ALL; (2) per-bin metrics;
    (3) trend test per group and metric; (4) per species: reporting rates and
    winner/loser status; (5) turnover between bins; (6) species gained/lost.
    Returns a dict of DataFrames that run() writes to CSV."""
    if args.group_list:
        counts = counts[counts["group"].isin(args.group_list)]
        if counts.empty:
            raise NotFoundError(f"none of the groups {args.group_list} occur in the data")
    counts = counts.copy()
    counts["protection"] = [protection_of(s, a, g, prot) for s, a, g in
                            zip(counts["species"], counts["aphiaid"], counts["gbif_key"])]
    if args.protected_only:
        counts = counts[counts["protection"] != ""]
        if counts.empty:
            raise NotFoundError("no EU-protected species in the filtered data")
    counts = add_all_group(counts)
    # diversity weights: record counts (default) or abundances
    use_ab = args.weight == "abundance"
    if use_ab and counts["abundance"].notna().sum() == 0:
        raise InputError("weight=abundance but the data has no individualCount/organismQuantity values")
    bin_order = list(bins["bin"])
    groups = sorted(g for g in counts["group"].unique() if g != ALL) + [ALL]
    groups = list(dict.fromkeys(groups))
    # all records per bin, the denominator of each group's share_records
    total_by_bin = counts[counts["group"] == ALL].groupby("bin")["n_records"].sum()

    # ---- per-bin metrics
    metric_rows = []
    for g in groups:
        cg = counts[counts["group"] == g]
        nrec = cg.groupby("bin")["n_records"].sum()
        # bins with too few records give unreliable metrics: flagged, not tested
        suff_bins = [b for b in bin_order if nrec.get(b, 0) >= max(args.min_records_bin, 1)]
        # common rarefaction size for this group: the smallest sufficient bin, so
        # every sufficient bin can be rarefied to it (or a fixed --rarefy-n)
        if args.effort == "rarefy":
            n_rare = args.rarefy_n or (int(min(nrec[b] for b in suff_bins)) if suff_bins else 0)
        else:
            n_rare = 0
        for b in bins.itertuples():
            cb = cg[cg["bin"] == b.bin]
            # r = records per species in this bin, w = diversity weights
            r = cb["n_records"].to_numpy(float)
            w = cb["abundance"].fillna(0).to_numpy(float) if use_ab else r
            row = dict(group=g, bin=b.bin, bin_start=b.bin_start, bin_end=b.bin_end, bin_mid=b.bin_mid,
                       bin_complete=b.bin_complete, n_records=int(r.sum()), n_species=int((r > 0).sum()),
                       rarefy_n=n_rare if n_rare else np.nan,
                       richness_rarefied=rarefied_richness(r, n_rare) if n_rare else np.nan,
                       chao1=chao1(r) if len(r) else np.nan, **diversity(w),
                       abundance_total=float(cb["abundance"].sum(min_count=1)) if cb["abundance"].notna().any() else np.nan,
                       share_records=float(r.sum() / total_by_bin.get(b.bin, np.nan)) if total_by_bin.get(b.bin, 0) else np.nan,
                       sufficient=b.bin in suff_bins)
            metric_rows.append(row)
    bm = pd.DataFrame(metric_rows)
    # add the effort columns (n_events, n_datasets, abundance_coverage)
    if len(effort):
        bm = bm.merge(effort, on=["group", "bin"], how="left")
    else:
        bm["n_events"] = np.nan
        bm["n_datasets"] = np.nan
        bm["abundance_coverage"] = np.nan
    if args.effort == "none":
        bm["richness_rarefied"] = np.nan

    # ---- trends of metrics: one Mann-Kendall/Sen test per group x metric, sufficient bins only
    trend_rows = []
    for g in groups:
        sub = bm[(bm["group"] == g) & bm["sufficient"]].sort_values("bin_start")
        for m in METRICS:
            if sub[m].notna().sum() == 0 or (m == "share_records" and g == ALL):  # share of ALL is always 1
                continue
            t = trend_test(sub["bin_mid"], sub[m], args.alpha, args.min_bins_trend)
            trend_rows.append(dict(group=g, metric=m, **t))
    # named columns even when no group has a sufficient bin (tiny AOIs), so later steps see an empty table
    trends = pd.DataFrame(trend_rows, columns=TREND_COLUMNS)

    # ---- species reporting rates, winners / losers, turnover, gains / losses
    sp_rows, turn_rows, chg_rows, rate_rows = [], [], [], []
    for g in groups:
        cg = counts[counts["group"] == g]
        suff = bm[(bm["group"] == g) & bm["sufficient"]].sort_values("bin_start")
        sb = list(suff["bin"])
        if not sb:
            continue
        nrec = suff.set_index("bin")["n_records"]
        # species x bin matrix of record counts (sufficient bins only)
        mat = cg.pivot_table(index="species", columns="bin", values="n_records", aggfunc="sum", fill_value=0)
        mat = mat.reindex(columns=sb, fill_value=0)
        mat = mat[mat.sum(axis=1) > 0]
        # reporting rate: share of the group's records in that bin (effort-standardised)
        rate = mat.div(nrec[sb].values, axis=1)
        # relative weights per bin (columns sum to 1), used for Bray-Curtis
        wmat = mat
        if use_ab:
            wmat = cg.pivot_table(index="species", columns="bin", values="abundance", aggfunc="sum",
                                  fill_value=0).reindex(index=mat.index, columns=sb, fill_value=0)
        wrel = wmat.div(wmat.sum(axis=0).replace(0, np.nan), axis=1).fillna(0)
        info = cg.groupby("species").agg(aphiaid=("aphiaid", "first"), gbif_key=("gbif_key", "first"),
                                         protection=("protection", "first"))
        mids = suff.set_index("bin")["bin_mid"][sb].to_numpy()
        # winners / losers: trend of each species' reporting rate; species seen in
        # fewer than --min-bins-species bins are reported as 'insufficient data'
        for sp, rr in rate.iterrows():
            pres = int((mat.loc[sp] > 0).sum())
            t = trend_test(mids, rr.to_numpy(), args.alpha, args.min_bins_trend) if pres >= args.min_bins_species \
                else trend_test(mids, rr.to_numpy(), args.alpha, NEVER_ENOUGH_BINS)
            status = SPECIES_STATUS.get(t["trend"], "insufficient data")
            sp_rows.append(dict(group=g, species=sp, aphiaid=info.at[sp, "aphiaid"], gbif_key=info.at[sp, "gbif_key"],
                                protection=info.at[sp, "protection"], n_records=int(mat.loc[sp].sum()),
                                n_bins_present=pres, first_bin_present=next(b for b in sb if mat.at[sp, b] > 0),
                                last_bin_present=[b for b in sb if mat.at[sp, b] > 0][-1],
                                rate_first_bin=float(rr.iloc[0]), rate_last_bin=float(rr.iloc[-1]),
                                mean_rate=float(rr.mean()), mk_tau=t["mk_tau"], mk_p=t["mk_p"],
                                sen_slope_per_decade=t["sen_slope_per_year"] * YEARS_PER_DECADE if np.isfinite(t["sen_slope_per_year"]) else np.nan,
                                status=status))
            for b in sb:
                rate_rows.append(dict(group=g, species=sp, bin=b, n_records=int(mat.at[sp, b]),
                                      abundance=float(wmat.at[sp, b]) if use_ab else np.nan,
                                      reporting_rate=float(rr[b])))
        # turnover between each pair of consecutive bins, plus first vs last bin
        pairs = [(sb[i], sb[i + 1], "consecutive") for i in range(len(sb) - 1)]
        if len(sb) > 2:
            pairs.append((sb[0], sb[-1], "first_last"))
        for b1, b2, kind in pairs:
            s1 = set(mat.index[mat[b1] > 0])
            s2 = set(mat.index[mat[b2] > 0])
            turn_rows.append(dict(group=g, bin_first=b1, bin_second=b2, comparison=kind,
                                  **beta_pair(s1, s2, wrel[b1].to_numpy(), wrel[b2].to_numpy())))
        # species gained / lost / persistent between the first and last sufficient bin
        if len(sb) >= 2:
            b1, b2 = sb[0], sb[-1]
            for sp in mat.index:
                a, b = int(mat.at[sp, b1]), int(mat.at[sp, b2])
                if a == 0 and b == 0:
                    continue
                chg_rows.append(dict(group=g, species=sp, bin_first=b1, bin_last=b2, records_first=a, records_last=b,
                                     rate_first=float(rate.at[sp, b1]), rate_last=float(rate.at[sp, b2]),
                                     change="gained" if a == 0 else "lost" if b == 0 else "persistent",
                                     protection=info.at[sp, "protection"]))
    sp_trends = pd.DataFrame(sp_rows, columns=["group", "species", "aphiaid", "gbif_key", "protection", "n_records",
                                               "n_bins_present", "first_bin_present", "last_bin_present",
                                               "rate_first_bin", "rate_last_bin", "mean_rate", "mk_tau", "mk_p",
                                               "sen_slope_per_decade", "status"])
    return {"counts": counts, "bin_metrics": bm, "trends": trends, "species_trends": sp_trends,
            "species_bins": pd.DataFrame(rate_rows), "turnover": pd.DataFrame(turn_rows),
            "species_changes": pd.DataFrame(chg_rows), "groups": groups}


# --------------------------------------------------------------------------
# Plots
# --------------------------------------------------------------------------
# Colours, sizes and panels: see SETTINGS, part B3, at the top of the file.


def _style(ax):
    """Light, recessive axes and grid so the data lines stand out."""
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def plot_timeseries(res, path, title):
    """timeseries.png: records, observed species, rarefied richness and Shannon per
    bin for the PLOT_TOP_GROUPS largest groups plus ALL (dashed). Insufficient bins are left out."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    bm = res["bin_metrics"]
    top = (bm[bm["group"] != ALL].groupby("group")["n_records"].sum().sort_values(ascending=False).index[:PLOT_TOP_GROUPS].tolist())
    shown = top + [ALL] if ALL not in top else top
    metrics = TIMESERIES_PANELS
    fig, axes = plt.subplots(2, 2, figsize=TIMESERIES_FIGSIZE, constrained_layout=True)
    for ax, (m, lab) in zip(axes.flat, metrics):
        _style(ax)
        for i, g in enumerate(shown):
            sub = bm[bm["group"] == g].sort_values("bin_start")
            col = INK if g == ALL else SERIES[i % len(SERIES)]
            y = sub[m].where(sub["sufficient"])
            if y.notna().sum() == 0:
                continue
            ax.plot(sub["bin_mid"], y, color=col, lw=2, marker="o", ms=4, label=g,
                    ls="--" if g == ALL else "-")
        ax.set_title(lab, color=INK, fontsize=10, loc="left")
    h, l = axes.flat[0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=min(len(l), 7), frameon=False, fontsize=8)
    fig.suptitle(title, color=INK, fontsize=11)
    fig.savefig(path, dpi=PLOT_DPI)
    plt.close(fig)


def plot_species(res, path, title, n=PLOT_TOP_SPECIES):
    """species_trends.png: Sen slope of the reporting rate of the strongest
    significant winners (blue) and losers (orange) in the ALL group."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    st = res["species_trends"]
    st = st[(st["group"] == ALL) & st["status"].isin(["winner", "loser"])].copy()
    n_bars = int(min(len(st), 2 * n)) if len(st) else 1
    fig, ax = plt.subplots(figsize=(SPECIES_FIG_WIDTH, SPECIES_FIG_BASE_H + SPECIES_FIG_PER_BAR_H * n_bars), constrained_layout=True)
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    if st.empty:
        ax.text(0.5, 0.5, "no species with a significant trend", ha="center", va="center", color=MUTED,
                transform=ax.transAxes)
        ax.set_yticks([])
    else:
        w = st.nlargest(n, "sen_slope_per_decade")
        lo = st.nsmallest(n, "sen_slope_per_decade")
        sel = pd.concat([w[w["status"] == "winner"], lo[lo["status"] == "loser"]]).drop_duplicates("species")
        sel = sel.sort_values("sen_slope_per_decade")
        cols = [SERIES[0] if v > 0 else SERIES[1] for v in sel["sen_slope_per_decade"]]
        ax.barh(sel["species"], sel["sen_slope_per_decade"] * 100, color=cols, height=0.6)
        ax.axvline(0, color=MUTED, lw=0.8)
        ax.tick_params(axis="y", labelsize=8, colors=INK)
        for lab in ax.get_yticklabels():
            lab.set_fontstyle("italic")
        ax.set_xlabel("Sen's slope of reporting rate (percentage points per decade)", color=MUTED, fontsize=9)
    ax.set_title(title, color=INK, fontsize=10, loc="left")
    fig.savefig(path, dpi=PLOT_DPI)
    plt.close(fig)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def flatten(d, prefix=""):
    """Nested dict -> flat dict with dotted keys (for the one-row summary.csv)."""
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        elif isinstance(v, list):
            out[key] = ";".join(str(x) for x in v)
        else:
            out[key] = v
    return out


def _clean(o):
    """Make results JSON-safe: numpy types -> Python, NaN/inf -> null, round floats."""
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else round(float(o), JSON_DECIMALS)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def run(args) -> dict:
    """The whole pipeline for parsed `args`; writes all outputs and returns summary.json's content."""
    t0 = time.time()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bins = make_bins(args.start_year, args.end_year, args.bin_years)
    prot = load_protected(args.protected_csv)
    drops, mode, sources = {}, "records", {}
    LOG.info("source %s, aoi %s, taxa %s, %d-%d in %d bins of %d y, groups by %s", args.source, args.aoi_obj.label,
             args.taxa or "all", args.start_year, args.end_year, len(bins), args.bin_years, args.group_rank)

    # ---- 1. get the data. Records modes fill `rec` (one row per record);
    #         OBIS checklist mode fills `cl` (species counts per bin) instead.
    rec = None
    if args.source == "csv":
        raw = load_csv_source(args)
        rec, drops = normalise_records(raw, "csv")
        rec = filter_records(rec, args, drops)
        sources = {"input": os.path.basename(args.input), "event_file": os.path.basename(args.event_file) or None}
    elif args.source == "gbif":
        raw, q, total = fetch_gbif_records(args)
        rec, drops = normalise_records(raw, "gbif")
        rec = filter_records(rec, args, drops)
        sources = {"api": f"{args.gbif_url}/occurrence/search", "query": q, "query_total_records": total}
    else:
        check_taxa_obis(args)
        queries = obis_queries(args)
        total = sum(obis_total(args.obis_url, q, args.start_year, args.end_year) for _, q in queries)
        LOG.info("OBIS query matches %d records", total)
        # auto: download records when the query is small enough, otherwise use the
        # per-bin checklist (records mode gives more detail, checklist scales)
        mode = args.obis_mode
        if mode == "auto":
            mode = "records" if total <= args.max_records else "checklist"
        if mode == "records" and total > args.max_records:
            raise InputError(f"OBIS query matches {total} records > max-records {args.max_records}; "
                             "use --obis-mode checklist or narrow the query")
        sources = {"api": args.obis_url, "query_total_records": total,
                   "queries": [{"taxon": lab, **q} for lab, q in queries]}
        if mode == "records":
            raw = fetch_obis_records(args, queries)
            rec, drops = normalise_records(raw, "obis")
            rec = filter_records(rec, args, drops)
        else:
            if args.weight == "abundance":
                raise InputError("weight=abundance is not available in obis checklist mode")
            cl, eff_tot = fetch_obis_checklist(args, queries, bins)
            drops = {"note": "checklist mode: OBIS aggregates per taxon; no record-level filtering or dedupe"}
            sources["records_all_ranks_per_bin"] = dict(zip(eff_tot["bin"], eff_tot["n_records_all_ranks"]))

    # ---- 2. aggregate to (group, bin, species) counts
    if rec is not None:
        LOG.info("%d records after filtering (%s)", len(rec), drops)
        if rec.empty:
            raise NotFoundError("no records left after filtering (area, period, taxon, species-level)")
        if args.group_rank != "none" and rec[args.group_rank].isna().all():
            raise InputError(f"the data has no '{args.group_rank}' column; use --group-rank none or another rank")
        counts, effort = aggregate_records(rec, args, bins)
    else:
        if cl.empty:
            raise NotFoundError("OBIS checklist returned no species-level taxa for this query")
        counts, effort = checklist_to_counts(cl, args)

    # ---- 3. analysis
    res = analyse(counts, effort, bins, args, prot)
    bm, trends, st = res["bin_metrics"], res["trends"], res["species_trends"]

    # ---- 4. write the tidy CSV outputs (10 significant digits)
    files = {}

    def save(df, name):
        df.to_csv(out_dir / name, index=False, float_format=CSV_FLOAT_FORMAT)
        files[name.split(".")[0]] = name

    if rec is not None and args.write_records:
        r2 = rec.copy()
        r2["bin"] = bins["bin"].values[assign_bin(r2["year"], args.start_year, args.bin_years)]
        if prot is not None:
            r2["protection"] = [protection_of(s, a, g, prot) for s, a, g in zip(r2["species"], r2["aphiaid"], r2["gbif_key"])]
            if args.protected_only:
                r2 = r2[r2["protection"] != ""]
        if args.group_list:
            r2 = r2[r2[args.group_rank].isin(args.group_list)] if args.group_rank != "none" else r2
        save(r2, RECORDS_CSV)
    save(bm, BIN_METRICS_CSV)
    save(trends, TRENDS_CSV)
    save(st, SPECIES_TRENDS_CSV)
    save(res["species_bins"], SPECIES_BY_BIN_CSV)
    save(res["turnover"], TURNOVER_CSV)
    save(res["species_changes"], SPECIES_CHANGES_CSV)

    # ---- 5. headline results for summary.json (mostly from the ALL group)
    all_bm = bm[bm["group"] == ALL]
    sig = trends[trends["trend"].isin(["increasing", "decreasing"])]
    st_all = st[st["group"] == ALL]
    chg_all = res["species_changes"]
    chg_all = chg_all[chg_all["group"] == ALL] if len(chg_all) else chg_all
    fl = res["turnover"]
    fl = fl[(fl["group"] == ALL) & (fl["comparison"] == ("first_last" if (fl["comparison"] == "first_last").any() else "consecutive"))] if len(fl) else fl
    t_all = trends[trends["group"] == ALL].set_index("metric") if len(trends) else pd.DataFrame()

    def tr(m):
        """Compact trend result of metric `m` for the ALL group (None if not tested)."""
        if m not in t_all.index:
            return None
        r = t_all.loc[m]
        return {"trend": r["trend"], "mk_p": r["mk_p"], "mk_tau": r["mk_tau"],
                "sen_slope_per_year": r["sen_slope_per_year"], "n_bins": r["n_bins"]}

    result = {
        "tool": {"name": "temporal_trends_analysis", "version": __version__,
                 "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "parameters": {k: getattr(args, k) for k, *_ in PARAMS if k not in ("log_level",)}
        | {"aoi_kind": args.aoi_obj.kind, "aoi_bounds": list(args.aoi_obj.bounds), "obis_mode_used":
           mode if args.source == "obis" else None,
           "protected_csv": os.path.basename(args.protected_csv) if args.protected_csv else None},
        "sources": sources,
        "licence_note": ("Records keep the licences of their source datasets (CC0 / CC-BY / CC-BY-NC); "
                         "see the dataset column / dataset pages and cite the datasets used."),
        "filtering": drops,
        "bins": list(bins["bin"]),
        "totals": {
            "records": int(all_bm["n_records"].sum()),
            "species": int(res["counts"].loc[res["counts"]["group"] == ALL, "species"].nunique()),
            "groups": [g for g in res["groups"] if g != ALL],
            "sufficient_bins_all": int(all_bm["sufficient"].sum()),
            "datasets": int(rec["dataset"].nunique()) if rec is not None else None,
            "events": int(rec["event_id"].nunique()) if rec is not None else None,
            "protected_species": int(st_all["protection"].astype(str).ne("").sum()) if prot is not None else None,
        },
        "trends_all_groups": {m: tr(m) for m in METRICS if tr(m)},
        "significant_group_trends": [
            {"group": r.group, "metric": r.metric, "trend": r.trend, "mk_p": r.mk_p,
             "sen_slope_per_year": r.sen_slope_per_year} for r in sig.itertuples()],
        "species_status_all": st_all["status"].value_counts().to_dict(),
        # stable sort = nlargest/nsmallest (keep first), but also works on an empty table (object dtype)
        "winners": st_all[st_all["status"] == "winner"].sort_values("sen_slope_per_decade", ascending=False, kind="stable")
                   .head(SUMMARY_TOP_SPECIES)["species"].tolist(),
        "losers": st_all[st_all["status"] == "loser"].sort_values("sen_slope_per_decade", kind="stable")
                  .head(SUMMARY_TOP_SPECIES)["species"].tolist(),
        "gained_lost_all": chg_all["change"].value_counts().to_dict() if len(chg_all) else {},
        "turnover_all": fl.drop(columns=["group"]).iloc[0].to_dict() if len(fl) else None,
        "outputs": files,
    }
    # ---- 6. quick-look plots and the summary files
    if args.png:
        lab = f"{args.taxon or 'all taxa'} | {args.aoi_obj.label} | {args.start_year}-{args.end_year}"
        try:
            plot_timeseries(res, out_dir / TIMESERIES_PNG, f"Diversity per {args.bin_years}-year bin: {lab}")
            plot_species(res, out_dir / SPECIES_TRENDS_PNG, f"Winners and losers (all groups): {lab}")
            files["timeseries_png"] = TIMESERIES_PNG
            files["species_trends_png"] = SPECIES_TRENDS_PNG
        except Exception as exc:  # plots must not fail the analysis
            LOG.warning("plotting failed: %s", exc)
    files["summary_json"] = SUMMARY_JSON
    files["summary_csv"] = SUMMARY_CSV
    result["runtime_s"] = round(time.time() - t0, 2)
    result = _clean(result)
    with open(out_dir / SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, default=str)
    flat = flatten({k: v for k, v in result.items() if k not in ("outputs", "sources", "significant_group_trends")})
    with open(out_dir / SUMMARY_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat))
        w.writeheader()
        w.writerow(flat)
    rich = result["trends_all_groups"].get("richness_rarefied") or result["trends_all_groups"].get("n_species") or {}
    LOG.info("done: %d records, %d species, %d groups; all-groups richness trend: %s (p=%s); "
             "species status %s; runtime %.1fs", result["totals"]["records"], result["totals"]["species"],
             len(result["totals"]["groups"]), rich.get("trend"), rich.get("mk_p"), result["species_status_all"],
             result["runtime_s"])
    return result


def main(argv=None) -> int:
    """Entry point: parse, run, and map exceptions to exit codes (logged to stderr)."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stderr)
    try:
        args = parse_args(argv)
        logging.getLogger().setLevel(args.log_level)
        run(args)
        return EXIT_OK
    except InputError as e:
        LOG.error("invalid input: %s", e)
        return EXIT_INPUT
    except NotFoundError as e:
        LOG.error("not found: %s", e)
        return EXIT_NOTFOUND
    except Exception as e:  # noqa: BLE001
        LOG.exception("failed: %s", e)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
