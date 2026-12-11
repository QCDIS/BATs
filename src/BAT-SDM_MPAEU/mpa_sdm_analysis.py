#!/usr/bin/env python3
"""MPA Europe marine SDM analysis (BAT step).

Consumes the published MPA Europe (OBIS, WP3) species distribution model
outputs from the public bucket ``s3://obis-maps/sdm/`` (anonymous HTTPS) and,
for one species / model / scenario / decade:

* reads only the window of the cloud-optimised GeoTIFF that covers the area
  of interest (bbox or GeoJSON/GPKG polygon; default: MPA Europe study area),
* optionally applies one of the published masks and a published threshold,
* computes mean / median / SD of habitat suitability and the area above the
  threshold (km2, using true cell areas on the WGS84 grid),
* for future scenarios compares with the current layer (gain / loss / stable
  area and % change),
* writes clipped COGs, summary.json, summary.csv and a quick-look PNG.

Data flow of one run (see ``run()``)::

    CLI flags / MPA_* env vars --> parse_args()        validated parameters
    --taxonid                  --> lookup_species()    name/taxonomy/licence from species-details.csv
    taxonid/model/scenario     --> build_urls()        S3 URLs of prediction, current, mask, thresholds
    --aoi                      --> resolve_aoi()       bbox or polygon in EPSG:4326
    prediction COG             --> read_window()       only the cells covering the AOI
    mask COG (one band)        --> keep cells where mask == 1 (and inside the polygon AOI)
    thresholds.parquet         --> load_threshold()    threshold on the same 0-100 scale as the raster
    cell areas (WGS84)         --> suitability_stats() mean/median/SD, suitable area (km2)
    current COG (future only)  --> change_stats()      gain / loss / stable area, % change
    everything                 --> output dir          *_cog.tif, quicklook.png, summary.json/.csv

Inputs: the public MPA Europe bucket (or a local copy with the same layout,
``--base-url``), the bundled species list and, optionally, a polygon file.
Outputs (in ``--output-dir``): suitability_cog.tif, binary_cog.tif,
change_cog.tif (future scenarios only), quicklook.png, summary.json and
summary.csv.

Every CLI flag can also be set via an ``MPA_*`` environment variable
(CLI wins over env, env wins over default). See README.md.

Exit codes: 0 ok, 2 invalid input, 3 remote file / species not found,
1 any other error.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import logging
import math
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

__version__ = "1.0.0"
LOG = logging.getLogger("mpa_sdm")

# --------------------------------------------------------------------------
# Constants (verified against the bucket on 2026-11-30, see VALIDATION.md)
# --------------------------------------------------------------------------
DEFAULT_BASE_URL = "https://obis-maps.s3.amazonaws.com/sdm/species"
MODEL_ACRO = "mpaeu"
# CLI model name -> (method token in file names, model name in thresholds.parquet)
# The names differ only for random forest: the files say "rf_classification_ds"
# (down-sampled classification RF), the thresholds table says "rf".
# "esm" = ensemble of small models (score-weighted mean of bivariate Maxent models),
# the only model of the rare taxa with 10-29 fit points (single band, threshold row "esm").
MODELS = {
    "ensemble": ("ensemble", "ensemble"),
    "maxent": ("maxent", "maxent"),
    "rf": ("rf_classification_ds", "rf"),
    "xgboost": ("xgboost", "xgboost"),
    "esm": ("esm", "esm"),
}
# "current" = 2000-2020 baseline; sspXXX = CMIP6 scenarios (Bio-ORACLE v3.0 layers).
CURRENT = "current"                    # scenario token of the present-day baseline
SCENARIOS = [CURRENT, "ssp126", "ssp245", "ssp370", "ssp460", "ssp585"]
# dec50 = mean of 2030-2050, dec100 = mean of 2080-2100 (only used for SSP scenarios).
DECADES = ["dec50", "dec100"]
# Band names (band descriptions) of the published *_what=mask_cog.tif file;
# "none" means no mask is applied.
MASKS = [
    "none", "native_ecoregions", "fit_ecoregions", "fit_region",
    "fit_region_max_depth", "convex_hull", "minbounding_circle", "buffer100m",
]
# Column names in thresholds.parquet: p10 = 10th percentile training presence,
# mtp = minimum training presence, max_spec_sens = maximum sensitivity +
# specificity. "none" = no threshold (no suitable area, binary or change map).
NAMED_THRESHOLDS = ["p10", "mtp", "max_spec_sens", "none"]
# MPA Europe study-area extent (+-5 deg) used by the modelling pipeline
# (mpaeu_sdm/codes/prepare_envdata.R: ext(-41, 47, 20, 89)).
EUROPE_BBOX = (-41.0, 20.0, 47.0, 89.0)
# WGS84 ellipsoid, used to compute true cell areas in km2 (see cell_area_km2)
WGS84_A_KM = 6378.137              # semi-major axis
WGS84_F = 1 / 298.257223563         # flattening
SPECIES_CSV_DEFAULT = str(Path(__file__).resolve().parent / "data" / "species-details.csv")

EXIT_OK, EXIT_ERROR, EXIT_INPUT, EXIT_NOTFOUND = 0, 1, 2, 3

# --------------------------------------------------------------------------
# Parameter defaults (used when neither a CLI flag nor an MPA_* env var is set;
# see PARAMS below and the README "Input parameters" table)
# --------------------------------------------------------------------------
DEFAULT_MODEL = "ensemble"
DEFAULT_SCENARIO = CURRENT
DEFAULT_DECADE = "dec50"
DEFAULT_AOI = "europe"
DEFAULT_MASK = "fit_region_max_depth"  # same default as the MPA Europe map platform
DEFAULT_THRESHOLD = "p10"
DEFAULT_BINARY = True
DEFAULT_COMPARE_CURRENT = True
DEFAULT_PNG = True
DEFAULT_OUTPUT_DIR = "./output"        # the Docker image sets MPA_OUTPUT_DIR=/output
DEFAULT_LOG_LEVEL = "INFO"
LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]
# spellings accepted for boolean flags / env vars (str2bool); '' counts as false
TRUE_STRINGS = ("1", "true", "yes", "y", "on")
FALSE_STRINGS = ("0", "false", "no", "n", "off", "")
# --species-csv value that skips the AphiaID check
SKIP_SPECIES_CSV = "none"

# --------------------------------------------------------------------------
# Area of interest
# --------------------------------------------------------------------------
RASTER_EPSG = 4326                     # CRS of the published grids and of every AOI
LON_RANGE = (-180.0, 180.0)            # valid longitudes (degrees)
LAT_RANGE = (-90.0, 90.0)              # valid latitudes (degrees)
GLOBAL_BBOX = (LON_RANGE[0], LAT_RANGE[0], LON_RANGE[1], LAT_RANGE[1])
AOI_POLYGON_TYPES = ("Polygon", "MultiPolygon")
# --aoi values that mean the default MPA Europe study area
EUROPE_AOI_ALIASES = ("europe", "default", "")
# polygon file types accepted by --aoi
AOI_FILE_EXTENSIONS = (".geojson", ".json", ".gpkg", ".shp")
# options whose value may start with '-' (a bbox "-4,51,9,61" or a negative
# number) and must therefore be glued to the flag ("--aoi=-4,51,9,61")
NEGATIVE_VALUE_OPTIONS = ("--aoi", "--threshold")

# --------------------------------------------------------------------------
# Raster values and scales
# --------------------------------------------------------------------------
# The published predictions are uint8 on a 0-100 scale; thresholds.parquet
# stores thresholds on a 0-1 scale.
SUITABILITY_MAX = 100.0
NODATA_UINT8 = 255         # nodata of the published files and of our uint8 outputs
NODATA_FLOAT = -9999       # nodata for float outputs (only with float input)
MASK_INSIDE = 1            # value of a mask band for cells inside the mask
# codes of change_cog.tif
CHANGE_UNSUITABLE, CHANGE_LOSS, CHANGE_STABLE, CHANGE_GAIN = 0, 1, 2, 3
CHANGE_NODATA = NODATA_UINT8
# The published grid origin is off by ~1e-6 deg; tolerate 1/1000 of a cell
# when snapping the read window to whole cells.
WINDOW_SNAP_EPS_CELLS = 1e-3

# --------------------------------------------------------------------------
# Network / GDAL
# --------------------------------------------------------------------------
HTTP_HEAD_RETRIES = 3       # attempts of the existence check
HTTP_HEAD_TIMEOUT_S = 30
HTTP_GET_TIMEOUT_S = 60     # download of small files (thresholds.parquet)
RETRY_BACKOFF_S = 2         # wait 2, 4, ... s between attempts
# HTTP answers meaning "file does not exist": S3 returns 403 instead of 404
# for a missing key when listing the bucket is not allowed
HTTP_NOT_FOUND_CODES = (403, 404)
# GDAL options for fast anonymous reads of COGs over HTTPS; only set when the
# user has not set them already (see configure_gdal_env)
GDAL_ENV_DEFAULTS = {
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",   # no directory listing on open
    "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",    # only fetch .tif via curl
    "AWS_NO_SIGN_REQUEST": "YES",                  # public bucket, unsigned requests
    "GDAL_HTTP_MAX_RETRY": "4",
    "GDAL_HTTP_RETRY_DELAY": "2",
    "VSI_CACHE": "TRUE",                           # in-memory block cache
}

# --------------------------------------------------------------------------
# Output files and layout
# --------------------------------------------------------------------------
SUITABILITY_COG = "suitability_cog.tif"
BINARY_COG = "binary_cog.tif"
CHANGE_COG = "change_cog.tif"
QUICKLOOK_PNG = "quicklook.png"
SUMMARY_JSON = "summary.json"
SUMMARY_CSV = "summary.csv"
COG_BLOCK_SIZE = 256        # internal tile size (pixels) of the output COGs
COG_COMPRESSION = "deflate"
# quick-look PNG
QUICKLOOK_DPI = 110
QUICKLOOK_PANEL_SIZE = (7, 6)          # inches (width, height) per panel
QUICKLOOK_CMAP = "viridis"             # suitability colour map
QUICKLOOK_NODATA_COLOUR = "#d9d9d9"    # background = no data
# (colour, label) per class code of the second panel
CHANGE_CLASSES = [("#f0f0f0", "unsuitable"), ("#d7301f", "loss"), ("#2c7fb8", "stable"), ("#31a354", "gain")]
BINARY_CLASSES = [("#f0f0f0", "unsuitable"), ("#2c7fb8", "suitable")]
LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"


# The two exception types below are caught in main() and turned into exit
# codes; any other exception gives exit code 1.
class InputError(Exception):
    """Invalid user input -> exit code 2."""


class NotFoundError(Exception):
    """Species / remote file not found -> exit code 3."""


# --------------------------------------------------------------------------
# Parameter parsing
# --------------------------------------------------------------------------
def str2bool(v) -> bool:
    """Parse a boolean from a CLI/env string (true/false, 1/0, yes/no, on/off; '' = False).

    Raises argparse.ArgumentTypeError for anything else.
    """
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in TRUE_STRINGS:
        return True
    if s in FALSE_STRINGS:
        return False
    raise argparse.ArgumentTypeError(f"not a boolean: {v!r}")


# Single table of all parameters; build_parser() turns each row into a CLI flag
# whose default can be overridden by the matching MPA_* environment variable.
# (dest, flag, env, type, default, help, choices)
PARAMS = [
    ("taxonid", "--taxonid", "MPA_TAXONID", int, None, "WoRMS AphiaID of the species (required)", None),
    ("model", "--model", "MPA_MODEL", str, DEFAULT_MODEL, "SDM algorithm", list(MODELS)),
    ("scenario", "--scenario", "MPA_SCENARIO", str, DEFAULT_SCENARIO, "Climate scenario", SCENARIOS),
    ("decade", "--decade", "MPA_DECADE", str, DEFAULT_DECADE, "Future period (ignored for current)", DECADES),
    ("aoi", "--aoi", "MPA_AOI", str, DEFAULT_AOI,
     "Area of interest: 'europe' (study area), 'global', bbox 'minx,miny,maxx,maxy' (EPSG:4326) "
     "or path to a GeoJSON/GPKG polygon file", None),
    ("mask", "--mask", "MPA_MASK", str, DEFAULT_MASK, "Published mask band to apply", MASKS),
    ("threshold", "--threshold", "MPA_THRESHOLD", str, DEFAULT_THRESHOLD,
     "Threshold: p10 | mtp | max_spec_sens | none | numeric on the 0-100 suitability scale", None),
    ("binary", "--binary", "MPA_BINARY", str2bool, DEFAULT_BINARY, "Write binary suitable/unsuitable COG", None),
    ("compare_current", "--compare-current", "MPA_COMPARE_CURRENT", str2bool, DEFAULT_COMPARE_CURRENT,
     "For future scenarios, compare against current (gain/loss/stable)", None),
    ("png", "--png", "MPA_PNG", str2bool, DEFAULT_PNG, "Write quick-look PNG", None),
    ("output_dir", "--output-dir", "MPA_OUTPUT_DIR", str, DEFAULT_OUTPUT_DIR, "Output directory", None),
    ("species_csv", "--species-csv", "MPA_SPECIES_CSV", str, SPECIES_CSV_DEFAULT,
     "species-details.csv used to validate the AphiaID ('' to skip)", None),
    ("base_url", "--base-url", "MPA_BASE_URL", str, DEFAULT_BASE_URL,
     "Base URL (or local directory) of the species tree", None),
    ("model_acro", "--model-acro", "MPA_MODEL_ACRO", str, MODEL_ACRO, "Model realisation acronym", None),
    ("log_level", "--log-level", "MPA_LOG_LEVEL", str, DEFAULT_LOG_LEVEL, "Logging level",
     LOG_LEVELS),
]


def build_parser(env=None) -> argparse.ArgumentParser:
    """Build the argparse parser from PARAMS.

    Precedence is CLI flag > MPA_* environment variable > built-in default:
    a set (non-empty) environment variable replaces the argparse *default*,
    so a flag given on the command line still wins. ``env`` defaults to
    os.environ (tests pass a dict). Raises InputError if an env value cannot
    be converted to the parameter's type.
    """
    env = os.environ if env is None else env
    p = argparse.ArgumentParser(
        prog="mpa_sdm_analysis",
        description="Analyse published MPA Europe species distribution models (OBIS, s3://obis-maps/sdm).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    for dest, flag, envname, typ, default, hlp, choices in PARAMS:
        # an empty env var counts as "not set" and keeps the built-in default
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
    """Parse and validate CLI arguments (default: sys.argv) merged with MPA_* env vars.

    Returns the argparse Namespace. Raises InputError for a missing or
    non-positive taxonid, a value outside the allowed choices or an invalid
    threshold; argparse itself exits with code 2 on unknown/malformed flags.
    """
    env = os.environ if env is None else env
    p = build_parser(env)
    argv = list(sys.argv[1:] if argv is None else argv)
    # a bbox such as "-4,51,9,61" starts with '-' and would be taken for a flag:
    # glue it to its option ("--aoi=-4,51,9,61")
    for i in range(len(argv) - 2, -1, -1):
        if argv[i] in NEGATIVE_VALUE_OPTIONS and argv[i + 1].startswith("-"):
            argv[i:i + 2] = [f"{argv[i]}={argv[i + 1]}"]
    args = p.parse_args(argv)
    # choices are not checked for env-provided defaults -> check here
    for dest, _flag, envname, _t, _d, _h, choices in PARAMS:
        if choices and getattr(args, dest) not in choices:
            raise InputError(f"{dest}={getattr(args, dest)!r} not in {choices} (check {envname})")
    if args.taxonid is None:
        raise InputError("taxonid is required (--taxonid or MPA_TAXONID)")
    if args.taxonid <= 0:
        raise InputError(f"taxonid must be a positive AphiaID, got {args.taxonid}")
    parse_threshold(args.threshold)  # validate early
    return args


def parse_threshold(value):
    """Return ('named', name) or ('value', float 0-100).

    Named thresholds (p10, mtp, max_spec_sens, none) are looked up later in
    the species' thresholds.parquet (see load_threshold); a number is taken as
    a value on the 0-100 suitability scale. Raises InputError otherwise.
    """
    s = str(value).strip().lower()
    if s in NAMED_THRESHOLDS:
        return ("named", s)
    try:
        v = float(s)
    except ValueError:
        raise InputError(f"threshold must be one of {NAMED_THRESHOLDS} or a number 0-100, got {value!r}")
    if not 0 <= v <= SUITABILITY_MAX:
        raise InputError(f"numeric threshold must be within 0-100 (suitability scale), got {v}")
    return ("value", v)


def parse_bbox(text: str):
    """Parse 'minx,miny,maxx,maxy' (EPSG:4326 degrees) into a float tuple.

    Raises InputError for a wrong number of values, non-numbers, inverted
    corners or coordinates outside the lon/lat range.
    """
    parts = [x.strip() for x in str(text).split(",")]
    if len(parts) != 4:
        raise InputError(f"bbox must be 'minx,miny,maxx,maxy', got {text!r}")
    try:
        minx, miny, maxx, maxy = (float(x) for x in parts)
    except ValueError:
        raise InputError(f"bbox values must be numbers, got {text!r}")
    if not (minx < maxx and miny < maxy):
        raise InputError(f"bbox must satisfy minx<maxx and miny<maxy, got {text!r}")
    lon0, lon1 = LON_RANGE
    lat0, lat1 = LAT_RANGE
    if not (lon0 <= minx <= lon1 and lon0 <= maxx <= lon1 and lat0 <= miny <= lat1 and lat0 <= maxy <= lat1):
        raise InputError(f"bbox must be in EPSG:4326 degrees, got {text!r}")
    return (minx, miny, maxx, maxy)


# --------------------------------------------------------------------------
# Area of interest (AOI)
# --------------------------------------------------------------------------
@dataclass
class AOI:
    """Area of interest. ``bounds`` selects the raster window; for a polygon
    AOI, ``geometry`` further restricts the analysis to cells inside it."""
    kind: str            # 'bbox' or 'polygon'
    bounds: tuple        # (minx, miny, maxx, maxy) in EPSG:4326
    geometry: object = None  # GeoJSON-like mapping (polygon AOI only)
    label: str = ""


def resolve_aoi(text: str) -> AOI:
    """Turn the --aoi value into an AOI.

    Checked in this order: 'europe' (also '' / 'default'), 'global', an
    existing file path (read as polygon), a 'minx,miny,maxx,maxy' bbox.
    Raises InputError if none of these match (e.g. a missing file).
    """
    s = str(text).strip()
    if s.lower() in EUROPE_AOI_ALIASES:
        return AOI("bbox", EUROPE_BBOX, label="europe")
    if s.lower() == "global":
        return AOI("bbox", GLOBAL_BBOX, label="global")
    if os.path.exists(s):
        return _aoi_from_file(s)
    if s.count(",") == 3:
        return AOI("bbox", parse_bbox(s), label=s)
    if s.lower().endswith(AOI_FILE_EXTENSIONS):
        raise InputError(f"AOI file not found: {s}")
    raise InputError(f"AOI must be 'europe', 'global', a bbox 'minx,miny,maxx,maxy' or a file path, got {s!r}")


def _aoi_from_file(path: str) -> AOI:
    """Read a polygon AOI (GeoJSON/GPKG/Shapefile) and dissolve it to one geometry.

    The layer is reprojected to EPSG:4326 (the raster CRS); a file without CRS
    is assumed to be EPSG:4326 already. Raises InputError if the file cannot
    be read, is empty, or does not contain polygons.
    """
    try:
        import geopandas as gpd
        from shapely.geometry import mapping
    except ImportError as exc:  # pragma: no cover
        raise InputError("geopandas/shapely are required for file AOIs") from exc
    try:
        gdf = gpd.read_file(path)
    except Exception as exc:
        raise InputError(f"cannot read AOI file {path}: {exc}") from exc
    if gdf.empty:
        raise InputError(f"AOI file {path} has no features")
    if gdf.crs is None:
        LOG.warning("AOI file has no CRS; assuming EPSG:%s", RASTER_EPSG)
        gdf = gdf.set_crs(RASTER_EPSG)
    gdf = gdf.to_crs(RASTER_EPSG)
    # merge all features into one (Multi)Polygon; union_all() is the newer
    # geopandas name, unary_union the older one
    geom = gdf.geometry.union_all() if hasattr(gdf.geometry, "union_all") else gdf.geometry.unary_union
    if geom.is_empty or geom.geom_type not in AOI_POLYGON_TYPES:
        raise InputError(f"AOI file {path} must contain polygon geometries (got {geom.geom_type})")
    return AOI("polygon", tuple(geom.bounds), geometry=mapping(geom), label=os.path.basename(path))


# --------------------------------------------------------------------------
# URL building
# --------------------------------------------------------------------------
# Bucket layout (one folder per species and model realisation):
#   {base}/taxonid={ID}/model=mpaeu/
#       predictions/taxonid={ID}_model=mpaeu_method={METHOD}_scen={SCEN}_cog.tif
#       predictions/taxonid={ID}_model=mpaeu_what=mask_cog.tif
#       metrics/taxonid={ID}_model=mpaeu_what=thresholds.parquet
#       taxonid={ID}_model=mpaeu_what=log.json
def species_root(base_url: str, taxonid: int, acro: str = MODEL_ACRO) -> str:
    """Folder of one species' model outputs: {base}/taxonid={ID}/model={acro}."""
    return f"{base_url.rstrip('/')}/taxonid={taxonid}/model={acro}"


def scenario_token(scenario: str, decade: str) -> str:
    """Value of the ``scen=`` token in the file name.

    'current' has no period (decade is ignored); future scenarios combine
    scenario and period, e.g. 'ssp245_dec50'. Raises InputError for an
    unknown decade.
    """
    if scenario == CURRENT:
        return CURRENT
    if decade not in DECADES:
        raise InputError(f"decade must be one of {DECADES} for future scenarios, got {decade!r}")
    return f"{scenario}_{decade}"


def build_urls(base_url, taxonid, model, scenario, decade, acro=MODEL_ACRO) -> dict:
    """Return the URLs (or local paths) of all files a run may need.

    Keys: 'prediction' (requested scenario), 'current' (baseline of the same
    algorithm, for the change analysis), 'mask', 'thresholds' and 'log' (used
    only to tell "species not modelled" from "scenario/model missing").
    Raises InputError for an unknown model or scenario.
    """
    if model not in MODELS:
        raise InputError(f"model must be one of {list(MODELS)}, got {model!r}")
    if scenario not in SCENARIOS:
        raise InputError(f"scenario must be one of {SCENARIOS}, got {scenario!r}")
    root = species_root(base_url, taxonid, acro)
    pre = f"taxonid={taxonid}_model={acro}"
    # file-name method token, e.g. "rf" -> "rf_classification_ds"
    method = MODELS[model][0]
    # template with a {scen} placeholder (doubled braces survive the f-string),
    # filled below for the requested scenario and for "current"
    pred = f"{root}/predictions/{pre}_method={method}_scen={{scen}}_cog.tif"
    return {
        "prediction": pred.format(scen=scenario_token(scenario, decade)),
        "current": pred.format(scen=CURRENT),
        "mask": f"{root}/predictions/{pre}_what=mask_cog.tif",
        "thresholds": f"{root}/metrics/{pre}_what=thresholds.parquet",
        "log": f"{root}/{pre}_what=log.json",
    }


def is_remote(path: str) -> bool:
    """True for http(s) URLs, False for local paths (a local mirror of the bucket)."""
    return path.startswith(("http://", "https://"))


def gdal_path(url: str) -> str:
    """Path for rasterio/GDAL: remote files are read via /vsicurl/, which fetches
    only the byte ranges (tiles) needed instead of the whole global file."""
    return f"/vsicurl/{url}" if is_remote(url) else url


def resource_exists(url: str, retries: int = HTTP_HEAD_RETRIES) -> bool:
    """HEAD request for remote URLs, os.path.exists for local paths. 404 -> False."""
    if not is_remote(url):
        return os.path.exists(url)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, timeout=HTTP_HEAD_TIMEOUT_S) as r:
                return 200 <= r.status < 300
        except urllib.error.HTTPError as e:
            if e.code in HTTP_NOT_FOUND_CODES:
                return False
            if attempt == retries - 1:
                raise
        except urllib.error.URLError:
            if attempt == retries - 1:
                raise
        # other HTTP errors / network problems: back off (2 s, 4 s, ...) and retry
        time.sleep(RETRY_BACKOFF_S * (attempt + 1))
    return False


def read_bytes(url: str) -> bytes:
    """Download a whole (small) file, e.g. thresholds.parquet, or read it locally."""
    if not is_remote(url):
        return Path(url).read_bytes()
    with urllib.request.urlopen(url, timeout=HTTP_GET_TIMEOUT_S) as r:
        return r.read()


# --------------------------------------------------------------------------
# Species list
# --------------------------------------------------------------------------
def lookup_species(csv_path: str, taxonid: int) -> dict | None:
    """Return the species row as dict, None if CSV unavailable. Raises NotFoundError if absent.

    The check runs before any download, so an AphiaID without a published
    model fails fast with exit code 3. '' or 'none' skips the check.
    """
    if not csv_path or str(csv_path).lower() == SKIP_SPECIES_CSV:
        return None
    if not os.path.exists(csv_path):
        LOG.warning("species CSV %s not found; skipping AphiaID check", csv_path)
        return None
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("AphiaID", "").strip() == str(taxonid):
                return row
    raise NotFoundError(
        f"AphiaID {taxonid} is not in the MPA Europe species list ({os.path.basename(csv_path)}); "
        "no published model exists for it")


# --------------------------------------------------------------------------
# Raster helpers
# --------------------------------------------------------------------------
def configure_gdal_env():
    """Set GDAL options for fast anonymous reads of COGs over HTTPS.

    Only fills in variables that are not already set, so users can override
    them: no directory listing on open, only .tif via curl, unsigned (public)
    S3 access, HTTP retries and an in-memory block cache.
    """
    for k, v in GDAL_ENV_DEFAULTS.items():
        os.environ.setdefault(k, v)


def _authalic_q(lat_rad):
    """Integral term of the ellipsoidal zone area (Snyder 1987, eq. 3-12)."""
    e2 = WGS84_F * (2 - WGS84_F)
    e = math.sqrt(e2)
    s = np.sin(lat_rad)
    return s / (1 - e2 * s * s) - (1 / (2 * e)) * np.log((1 - e * s) / (1 + e * s))


def cell_area_km2(transform, height: int) -> np.ndarray:
    """Exact area (km2) on the WGS84 ellipsoid of each row of a north-up lon/lat grid.

    Returns shape (height, 1). Area of a cell between latitudes p1, p2 and dlon
    radians is  b^2 * dlon / 2 * |q(p2) - q(p1)|  (b = semi-minor axis).

    All cells of one row have the same area, so one value per row is enough;
    the (height, 1) column broadcasts over the columns of the window. A
    0.05 deg cell is ~31 km2 at the equator and shrinks towards the poles,
    which is why areas are not simply cell count x constant.
    """
    b = WGS84_A_KM * (1 - WGS84_F)
    # transform.a = cell width (deg), transform.e = cell height (deg, negative
    # for north-up), transform.f = latitude of the window's top edge
    dlon = math.radians(abs(transform.a))
    top = transform.f + np.arange(height) * transform.e
    bottom = top + transform.e
    q_top = _authalic_q(np.radians(np.clip(top, *LAT_RANGE)))
    q_bot = _authalic_q(np.radians(np.clip(bottom, *LAT_RANGE)))
    area = b * b * dlon / 2 * np.abs(q_top - q_bot)
    return area.reshape(-1, 1)


def read_window(path, bounds, band=1, band_name=None):
    """Read a window of one band covering `bounds`. Returns (masked array, transform, profile).

    Only the cells overlapping the AOI bounds are read (no reprojection: the
    published grids are EPSG:4326 and the AOI is already in EPSG:4326). The
    window is snapped outward to whole cells, so the returned grid is aligned
    with the source grid and the same for every layer of a species. Cells
    equal to the file's nodata value are masked. ``band_name`` selects a band
    by its description (used for the mask file); it overrides ``band``.
    The returned transform/profile describe the window, not the whole file.
    Raises InputError for a wrong CRS, no overlap or a sub-cell AOI, and
    NotFoundError for an unknown band name.
    """
    import rasterio
    from rasterio.windows import from_bounds

    with rasterio.open(path) as src:
        if src.crs is None or src.crs.to_epsg() != RASTER_EPSG:
            raise InputError(f"unexpected CRS {src.crs} for {path} (expected EPSG:{RASTER_EPSG})")
        if band_name is not None:
            if band_name not in src.descriptions:
                raise NotFoundError(f"band {band_name!r} not found in {path}; available: {src.descriptions}")
            # rasterio band numbers are 1-based
            band = src.descriptions.index(band_name) + 1
        # clip the AOI bounds to the raster extent
        b = src.bounds
        minx, miny = max(bounds[0], b.left), max(bounds[1], b.bottom)
        maxx, maxy = min(bounds[2], b.right), min(bounds[3], b.top)
        if minx >= maxx or miny >= maxy:
            raise InputError(f"AOI {bounds} does not overlap raster bounds {tuple(b)}")
        # fractional window (row/column offsets in cells) of those bounds
        fw = from_bounds(minx, miny, maxx, maxy, transform=src.transform)
        # snap outward to whole cells, with a small tolerance so the ~1e-6 deg
        # offset of the published grid does not add an extra row/column
        eps = WINDOW_SNAP_EPS_CELLS
        c0 = max(0, math.floor(fw.col_off + eps))
        r0 = max(0, math.floor(fw.row_off + eps))
        c1 = min(src.width, math.ceil(fw.col_off + fw.width - eps))
        r1 = min(src.height, math.ceil(fw.row_off + fw.height - eps))
        win = rasterio.windows.Window(c0, r0, c1 - c0, r1 - r0)
        if win.width < 1 or win.height < 1:
            raise InputError(f"AOI {bounds} is smaller than one raster cell")
        # masked=True: nodata cells (255 in the published uint8 files) are masked
        data = src.read(band, window=win, masked=True)
        # georeferencing of the window: top-left corner at the window origin
        transform = src.window_transform(win)
        profile = src.profile.copy()
        profile.update(width=int(win.width), height=int(win.height), transform=transform, count=1)
        LOG.debug("read %s band %s window %s", path, band, win)
        return data, transform, profile


def aoi_mask(aoi: AOI, transform, shape) -> np.ndarray:
    """True where the cell is inside the AOI.

    For a bbox AOI every cell of the window is inside. For a polygon, a cell
    counts as inside when its centre falls inside the polygon (rasterio's
    default, all_touched=False).
    """
    if aoi.kind != "polygon":
        return np.ones(shape, dtype=bool)
    from rasterio.features import geometry_mask
    return geometry_mask([aoi.geometry], out_shape=shape, transform=transform, invert=True)


def detect_scale(arr: np.ma.MaskedArray, dtype: str) -> float:
    """Upper end of the suitability scale: 100 for 0-100 integers, 1 for 0-1 floats.

    The published files are uint8 0-100; float input is checked by its
    maximum value so that thresholds are converted to the matching scale.
    """
    if np.issubdtype(np.dtype(dtype), np.integer):
        return SUITABILITY_MAX
    vmax = float(arr.max()) if arr.count() else 0.0
    return 1.0 if vmax <= 1.0 else SUITABILITY_MAX


# --------------------------------------------------------------------------
# Statistics
# --------------------------------------------------------------------------
def suitability_stats(values: np.ma.MaskedArray, area_row: np.ndarray, threshold) -> dict:
    """Stats over unmasked cells. `threshold` on the same scale as values (None -> no area).

    Unmasked = has data, inside the AOI and inside the mask. ``area_row`` is
    the per-row cell area from cell_area_km2(). A cell is "suitable" when its
    value is >= threshold. SD is the population SD (ddof=0). Returns a dict
    (the ``statistics`` block of summary.json); values are None when there
    are no valid cells or no threshold.
    """
    valid = ~np.ma.getmaskarray(values)
    # 1-D arrays of the valid cells' values and their areas (km2)
    v = np.asarray(values.data, dtype="float64")[valid]
    area = np.broadcast_to(area_row, values.shape)[valid]
    out = {"n_cells": int(v.size), "valid_area_km2": float(area.sum())}
    if v.size == 0:
        out.update(mean=None, median=None, sd=None, min=None, max=None,
                   area_weighted_mean=None, suitable_cells=None, suitable_area_km2=None,
                   suitable_fraction=None)
        return out
    out.update(
        mean=float(v.mean()), median=float(np.median(v)), sd=float(v.std(ddof=0)),
        min=float(v.min()), max=float(v.max()),
        area_weighted_mean=float(np.average(v, weights=area)),
    )
    if threshold is not None:
        suit = v >= threshold
        out["suitable_cells"] = int(suit.sum())
        out["suitable_area_km2"] = float(area[suit].sum())
        out["suitable_fraction"] = float(out["suitable_area_km2"] / out["valid_area_km2"]) if out["valid_area_km2"] else None
    else:
        out.update(suitable_cells=None, suitable_area_km2=None, suitable_fraction=None)
    return out


def change_stats(current: np.ma.MaskedArray, future: np.ma.MaskedArray, area_row, threshold):
    """Binary change on cells valid in both layers.

    Returns (stats dict, change array uint8: 0 unsuitable both, 1 loss, 2 stable, 3 gain, 255 nodata).

    Both layers are made binary with the same threshold (suitable = value >=
    threshold). Per cell: gain = suitable only in the future, loss = suitable
    only now, stable = suitable in both. Only cells valid in both layers are
    used, so gain + stable = future area and loss + stable = current area.
    pct_change = (future - current) / current * 100 (None if current is 0).
    """
    valid = ~np.ma.getmaskarray(current) & ~np.ma.getmaskarray(future)
    cur = np.asarray(current.data, dtype="float64") >= threshold
    fut = np.asarray(future.data, dtype="float64") >= threshold
    area = np.broadcast_to(area_row, current.shape)
    gain = valid & fut & ~cur
    loss = valid & cur & ~fut
    stable = valid & cur & fut
    # a(m): total area (km2) of the cells where m is True
    a = lambda m: float(area[m].sum())
    cur_area, fut_area = a(valid & cur), a(valid & fut)
    stats = {
        "common_valid_cells": int(valid.sum()),
        "common_valid_area_km2": a(valid),
        "current_suitable_area_km2": cur_area,
        "future_suitable_area_km2": fut_area,
        "gain_area_km2": a(gain), "loss_area_km2": a(loss), "stable_area_km2": a(stable),
        "gain_cells": int(gain.sum()), "loss_cells": int(loss.sum()), "stable_cells": int(stable.sum()),
        "net_change_km2": fut_area - cur_area,
        "pct_change": (fut_area - cur_area) / cur_area * 100.0 if cur_area > 0 else None,
        "mean_suitability_change": float(
            np.asarray(future.data, "float64")[valid].mean() - np.asarray(current.data, "float64")[valid].mean()
        ) if valid.any() else None,
    }
    # change map: start as nodata (255), then label valid cells; gain/loss/stable
    # are disjoint, so the order of the assignments does not matter
    code = np.full(current.shape, CHANGE_NODATA, dtype="uint8")
    code[valid] = CHANGE_UNSUITABLE
    code[loss] = CHANGE_LOSS
    code[stable] = CHANGE_STABLE
    code[gain] = CHANGE_GAIN
    return stats, code


# --------------------------------------------------------------------------
# Output helpers
# --------------------------------------------------------------------------
def write_cog(path, array, profile, nodata, dtype="uint8", description=None):
    """Write a single-band 2-D array as a Cloud-Optimised GeoTIFF (DEFLATE).

    CRS and transform come from ``profile`` (the window read by read_window).
    The data are first written to a tiled GeoTIFF in a temp dir, then copied
    with the COG driver, which adds overviews (nearest resampling, so class
    codes stay intact). ``description`` becomes the band description.
    """
    import rasterio
    from rasterio.shutil import copy as rio_copy

    prof = {
        "driver": "GTiff", "dtype": dtype, "count": 1, "nodata": nodata,
        "width": array.shape[1], "height": array.shape[0],
        "crs": profile["crs"], "transform": profile["transform"],
        "tiled": True, "blockxsize": COG_BLOCK_SIZE, "blockysize": COG_BLOCK_SIZE, "compress": COG_COMPRESSION,
    }
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "tmp.tif")
        with rasterio.open(tmp, "w", **prof) as dst:
            dst.write(array.astype(dtype), 1)
            if description:
                dst.set_band_description(1, description)
        rio_copy(tmp, path, driver="COG", compress=COG_COMPRESSION.upper(), overview_resampling="nearest")
    LOG.info("wrote %s", path)


def quicklook_png(path, suit, transform, title, scale, second=None, second_kind=None):
    """Write a quick-look PNG: suitability map, plus an optional second panel.

    ``second`` is the change map (second_kind='change': 0-3 codes) or the
    binary map (0/1); 255 is shown as no data (grey background).
    """
    import matplotlib
    # non-interactive backend: works in a container without a display
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.patches import Patch

    h, w = suit.shape
    # map extent (left, right, bottom, top) in degrees, for axis labels in lon/lat
    extent = (transform.c, transform.c + w * transform.a, transform.f + h * transform.e, transform.f)
    ncol = 2 if second is not None else 1
    pw, ph = QUICKLOOK_PANEL_SIZE
    fig, axes = plt.subplots(1, ncol, figsize=(pw * ncol, ph), squeeze=False)
    ax = axes[0, 0]
    ax.set_facecolor(QUICKLOOK_NODATA_COLOUR)
    im = ax.imshow(suit, extent=extent, cmap=QUICKLOOK_CMAP, vmin=0, vmax=scale, interpolation="nearest")
    fig.colorbar(im, ax=ax, shrink=0.7, label=f"habitat suitability (0-{scale:g})")
    ax.set_title("Habitat suitability")
    ax.set_xlabel("lon"); ax.set_ylabel("lat")
    if second is not None:
        ax2 = axes[0, 1]
        ax2.set_facecolor(QUICKLOOK_NODATA_COLOUR)
        classes = CHANGE_CLASSES if second_kind == "change" else BINARY_CLASSES
        cols = [c for c, _ in classes]
        labels = [label for _, label in classes]
        cmap = ListedColormap(cols)
        # one colour per integer class code 0, 1, 2, ...
        norm = BoundaryNorm(np.arange(len(cols) + 1) - 0.5, len(cols))
        ax2.imshow(np.ma.masked_equal(second, NODATA_UINT8), extent=extent, cmap=cmap, norm=norm, interpolation="nearest")
        ax2.legend(handles=[Patch(color=c, label=l) for c, l in zip(cols, labels)], loc="lower left", fontsize=8)
        ax2.set_title("Change vs current" if second_kind == "change" else "Binary (>= threshold)")
        ax2.set_xlabel("lon")
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=QUICKLOOK_DPI)
    plt.close(fig)
    LOG.info("wrote %s", path)


def flatten(d, prefix=""):
    """Flatten a nested dict to one level for summary.csv.

    Nested keys are joined with '.', e.g. {'change': {'gain_area_km2': 1}}
    -> {'change.gain_area_km2': 1}; lists are joined with ';'.
    """
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        elif isinstance(v, (list, tuple)):
            out[key] = ";".join(str(x) for x in v)
        else:
            out[key] = v
    return out


# --------------------------------------------------------------------------
# Main workflow
# --------------------------------------------------------------------------
def load_threshold(args, urls, scale):
    """Resolve --threshold to a value on the raster's scale.

    Returns (value, label): value is None for 'none'; label records where the
    value came from ('user:40', 'p10:0.71', 'none') and goes to summary.json.
    - numeric: given on the 0-100 scale, rescaled to the raster scale;
    - p10 / mtp / max_spec_sens: read from the species' thresholds.parquet,
      row of the selected algorithm (stored 0-1, converted to 0-100).
    Raises NotFoundError if the parquet file or the algorithm's row is
    missing, InputError if the threshold column is missing.
    """
    kind, val = parse_threshold(args.threshold)
    if kind == "value":
        return val * scale / SUITABILITY_MAX, f"user:{val:g}"
    if val == "none":
        return None, "none"
    # named threshold: one row per algorithm, one column per threshold type
    if not resource_exists(urls["thresholds"]):
        raise NotFoundError(f"thresholds file not found: {urls['thresholds']}")
    import pandas as pd
    th = pd.read_parquet(io.BytesIO(read_bytes(urls["thresholds"])))
    # model name as used in the parquet, e.g. "rf" (not the file token)
    name = MODELS[args.model][1]
    row = th[th["model"] == name]
    if row.empty:
        raise NotFoundError(f"no threshold row for model {name!r} in thresholds.parquet (models: {list(th['model'])})")
    if val not in th.columns:
        raise InputError(f"threshold {val!r} not in thresholds.parquet columns {list(th.columns)}")
    raw = float(row[val].iloc[0])  # stored on 0-1 scale
    # Same convention as the MPA Europe map platform: round(th * 100) on the 0-100 scale
    thr = round(raw * SUITABILITY_MAX) if scale == SUITABILITY_MAX else raw
    return float(thr), f"{val}:{raw:g}"


def run(args) -> dict:
    """Run the whole analysis for parsed ``args`` and write all outputs.

    Steps: build URLs and AOI -> check the species and that the files exist
    -> read prediction window -> apply AOI polygon and mask -> threshold ->
    statistics -> write suitability/binary COGs -> (future scenarios) read
    current, compute change, write change COG -> quick-look PNG ->
    summary.json / summary.csv. Returns the summary dict.
    Raises InputError / NotFoundError (exit codes 2 / 3) or other errors.
    """
    configure_gdal_env()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    future = args.scenario != CURRENT
    decade = args.decade if future else None
    urls = build_urls(args.base_url, args.taxonid, args.model, args.scenario, args.decade, args.model_acro)
    aoi = resolve_aoi(args.aoi)
    LOG.info("taxonid=%s model=%s scenario=%s%s aoi=%s %s mask=%s threshold=%s",
             args.taxonid, args.model, args.scenario, f" {decade}" if decade else "",
             aoi.label, tuple(round(x, 4) for x in aoi.bounds), args.mask, args.threshold)

    species = lookup_species(args.species_csv, args.taxonid)
    if species:
        LOG.info("species: %s (%s), licence %s", species.get("species"), species.get("family"),
                 species.get("possibleLicense"))

    # existence checks -> clear error messages instead of GDAL tracebacks
    LOG.info("checking source files")
    if not resource_exists(urls["prediction"]):
        # log.json exists for every modelled species: if it is missing too, the
        # species has no model at all; otherwise only this model/scenario is missing
        root_ok = resource_exists(urls["log"])
        if not root_ok:
            raise NotFoundError(f"no published model for AphiaID {args.taxonid}: {urls['log']} not found")
        raise NotFoundError(f"prediction not found (model/scenario not published for this species?): {urls['prediction']}")
    if args.mask != "none" and not resource_exists(urls["mask"]):
        raise NotFoundError(f"mask file not found: {urls['mask']}")
    if future and args.compare_current and not resource_exists(urls["current"]):
        raise NotFoundError(f"current prediction not found: {urls['current']}")

    LOG.info("reading prediction window: %s", urls["prediction"])
    # read only the AOI window (band 1 = suitability; the ensemble's SD band is not used)
    pred, transform, profile = read_window(gdal_path(urls["prediction"]), aoi.bounds)
    scale = detect_scale(pred, profile["dtype"])
    LOG.info("window %dx%d cells, dtype %s, nodata %s, scale 0-%g",
             pred.shape[1], pred.shape[0], profile["dtype"], profile.get("nodata"), scale)

    # `keep` = cells to analyse: inside the AOI (polygon) AND inside the mask
    keep = aoi_mask(aoi, transform, pred.shape)
    mask_cells = None
    if args.mask != "none":
        LOG.info("reading mask band %s", args.mask)
        # the mask file has one band per mask type, selected by band name
        m, mt, _ = read_window(gdal_path(urls["mask"]), aoi.bounds, band_name=args.mask)
        if m.shape != pred.shape or not mt.almost_equals(transform):
            raise RuntimeError("mask grid does not match prediction grid")
        # mask band semantics: 1 = inside the mask (keep), anything else or
        # nodata = outside (dropped)
        mask_cells = np.ma.filled(m, 0) == MASK_INSIDE
        keep &= mask_cells

    def apply(a):
        """Mask cells that are nodata in `a` or outside `keep` (AOI and mask)."""
        return np.ma.array(a.data, mask=np.ma.getmaskarray(a) | ~keep)

    pred = apply(pred)
    # one area value (km2) per grid row, reused for all statistics
    area_row = cell_area_km2(transform, pred.shape[0])
    thr, thr_label = load_threshold(args, urls, scale)
    LOG.info("threshold %s -> %s (on 0-%g scale)", thr_label, thr, scale)

    stats = suitability_stats(pred, area_row, thr)
    if stats["n_cells"] == 0:
        LOG.warning("no valid cells in AOI after masking")

    # summary.json content; outputs and change blocks are filled in below
    result = {
        "tool": {"name": "mpa_sdm_analysis", "version": __version__,
                 "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "parameters": {
            "taxonid": args.taxonid, "model": args.model, "method_token": MODELS[args.model][0],
            "scenario": args.scenario, "decade": decade, "aoi": aoi.label,
            "aoi_kind": aoi.kind, "aoi_bounds": list(aoi.bounds), "mask": args.mask,
            "threshold": args.threshold, "binary": args.binary, "compare_current": args.compare_current,
            "model_acro": args.model_acro,
        },
        "species": {
            "scientific_name": species.get("species") if species else None,
            "family": species.get("family") if species else None,
            "class": species.get("class") if species else None,
            "licence": species.get("possibleLicense") if species else None,
        },
        "sources": {k: v for k, v in urls.items() if k in ("prediction", "mask", "thresholds")
                    or (k == "current" and future and args.compare_current)},
        "grid": {
            "crs": f"EPSG:{RASTER_EPSG}", "resolution_deg": [abs(transform.a), abs(transform.e)],
            "width": pred.shape[1], "height": pred.shape[0],
            "bounds": [transform.c, transform.f + pred.shape[0] * transform.e,
                       transform.c + pred.shape[1] * transform.a, transform.f],
            "value_scale": f"0-{scale:g}", "source_dtype": profile["dtype"],
            "source_nodata": profile.get("nodata"),
        },
        "threshold": {"label": thr_label, "value": thr},
        "statistics": stats,
        "outputs": {},
    }
    if args.mask == "none":
        result["sources"].pop("mask", None)

    # suitability COG: same dtype as the source; all dropped cells become nodata
    nodata = NODATA_UINT8 if profile["dtype"] == "uint8" else NODATA_FLOAT
    suit_out = np.ma.filled(pred.astype(profile["dtype"]), nodata)
    f = out_dir / SUITABILITY_COG
    write_cog(f, suit_out, profile, nodata, dtype=profile["dtype"], description="habitat_suitability")
    result["outputs"]["suitability"] = f.name

    binary = None
    if args.binary and thr is not None:
        # 1 = suitable (>= threshold), 0 = not suitable, 255 = no data / dropped
        binary = np.where(np.ma.getmaskarray(pred), NODATA_UINT8, (pred.data >= thr).astype("uint8")).astype("uint8")
        f = out_dir / BINARY_COG
        write_cog(f, binary, profile, NODATA_UINT8, description=f"suitable_ge_{thr:g}")
        result["outputs"]["binary"] = f.name

    # future scenario: compare with the current layer of the same algorithm,
    # same window, same AOI/mask and same threshold
    change = None
    if future and args.compare_current:
        if thr is None:
            raise InputError("compare-current needs a threshold (not 'none')")
        LOG.info("reading current layer for comparison: %s", urls["current"])
        cur, ct, _ = read_window(gdal_path(urls["current"]), aoi.bounds)
        if cur.shape != pred.shape or not ct.almost_equals(transform):
            raise RuntimeError("current grid does not match future grid")
        cur = apply(cur)
        result["statistics_current"] = suitability_stats(cur, area_row, thr)
        cstats, change = change_stats(cur, pred, area_row, thr)
        result["change"] = cstats
        f = out_dir / CHANGE_COG
        write_cog(f, change, profile, CHANGE_NODATA,
                  description=f"{CHANGE_UNSUITABLE}=unsuitable,{CHANGE_LOSS}=loss,"
                              f"{CHANGE_STABLE}=stable,{CHANGE_GAIN}=gain")
        result["outputs"]["change"] = f.name
        LOG.info("change: gain %.0f km2, loss %.0f km2, stable %.0f km2, %s%% change",
                 cstats["gain_area_km2"], cstats["loss_area_km2"], cstats["stable_area_km2"],
                 "n/a" if cstats["pct_change"] is None else f"{cstats['pct_change']:.2f}")

    if args.png:
        name = result["species"]["scientific_name"] or f"AphiaID {args.taxonid}"
        scen = args.scenario + (f" {decade}" if decade else "")
        title = f"{name} - {args.model} - {scen} - mask {args.mask} - threshold {thr_label}"
        # second panel: change map for future scenarios, else the binary map (if any)
        second, kind = (change, "change") if change is not None else (binary, "binary")
        f = out_dir / QUICKLOOK_PNG
        quicklook_png(f, np.ma.masked_equal(suit_out, nodata), transform, title, scale, second, kind)
        result["outputs"]["quicklook"] = f.name

    result["outputs"]["summary_json"] = SUMMARY_JSON
    result["outputs"]["summary_csv"] = SUMMARY_CSV
    result["runtime_s"] = round(time.time() - t0, 2)
    with open(out_dir / SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    # summary.csv: the same content as one flat row (without the file list)
    flat = flatten({k: v for k, v in result.items() if k != "outputs"})
    with open(out_dir / SUMMARY_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat))
        w.writeheader()
        w.writerow(flat)
    LOG.info("stats: mean %.3f median %.3f sd %.3f, suitable area %s km2 (%s cells), runtime %.1fs",
             stats["mean"] or float("nan"), stats["median"] or float("nan"), stats["sd"] or float("nan"),
             None if stats["suitable_area_km2"] is None else round(stats["suitable_area_km2"], 1),
             stats["suitable_cells"], result["runtime_s"])
    return result


def main(argv=None) -> int:
    """CLI entry point: parse arguments, run, and map errors to exit codes.

    0 = success, 2 = invalid input (InputError), 3 = species / remote file not
    found (NotFoundError), 1 = any other error (full traceback in the log).
    """
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, stream=sys.stderr)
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
