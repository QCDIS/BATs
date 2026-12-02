#!/usr/bin/env python3
"""Marine habitat and seafloor diversity analysis (BAT step).

For an area of interest (bbox or GeoJSON polygon) the tool:

* gets **bathymetry** (EMODnet Bathymetry DTM via WCS, or a local GeoTIFF) and
  projects it onto an equal-area grid (default EPSG:3035, 200 m cells),
* derives **seabed morphology**: slope, vector ruggedness (VRM, Sappington et
  al. 2007), fine- and broad-scale bathymetric position index (BPI) and a
  benthic-terrain landform class (after the BTM of Lundblad et al. 2006),
* gets **seabed substrate, biological zone, energy and EUNIS 2019 habitat**
  from the EMODnet Seabed Habitats EUSeaMap 2025 model (WFS, or a local
  GeoJSON file),
* gets **seafloor environmental conditions** (temperature, salinity, current
  speed, ...) from Bio-ORACLE v3 (ERDDAP, depthmax = at the seafloor), or a
  local folder of GeoTIFFs,
* builds habitat class maps (landform, depth zone, substrate, biozone, EUNIS,
  combined zone x substrate x landform, and unsupervised k-means classes on
  the terrain + environment stack),
* computes habitat diversity for every scheme over the whole area (richness,
  Shannon, Gini-Simpson, inverse Simpson, Pielou evenness, effective number)
  and as moving-window rasters for one primary scheme,
* writes COGs, ``classes.csv``, ``summary.json``, ``summary.csv`` and a
  quick-look PNG.

Every CLI flag can also be set via an ``MHD_*`` environment variable
(CLI wins over env, env wins over default). See README.md.

Exit codes: 0 ok, 2 invalid input, 3 data / file not found, 1 other error.

How to read this file
---------------------
The code runs top to bottom in the same order as the analysis. ``run()`` near the end
calls everything else, so it is a good place to start reading:

1. **Parameters** (``PARAMS``, ``parse_args``): one table defines every option, its
   CLI flag, its environment variable, its type and its default.
2. **Area of interest and grid** (``resolve_aoi``, ``make_grid``, ``Grid``): the AOI
   (always lon/lat, EPSG:4326) is projected onto a regular grid in metres. The grid is
   *padded* on every side, so neighbourhood calculations (BPI, moving windows) at the
   AOI edge still see real seabed instead of the edge of the array. Padding cells are
   cropped away before writing outputs (``Grid.inner``).
3. **Data access** (``fetch_bathymetry``, ``fetch_habitats``, ``fetch_env``): download
   or read the three inputs and resample them onto the grid. Large AOIs are split into
   WCS tiles and WFS pages because of server limits (see the comments there).
4. **Terrain** (``slope_deg``, ``vrm``, ``bpi``, ``landform_classes``): seabed shape
   from the elevation grid.
5. **Class schemes** (in ``run``): each scheme is an integer raster (0 = no data)
   plus a ``{code: label}`` legend.
6. **Diversity** (``diversity_from_counts``, ``window_diversity``): class counts become
   richness, Shannon, Simpson and evenness, for the whole AOI and per moving window.
7. **Outputs** (``write_cog``, ``quicklook_png``, end of ``run``).

Conventions used throughout:

* Arrays are ``numpy`` 2-D arrays shaped ``(rows, cols)``. Row 0 is the **north** edge.
* Elevation is negative below sea level (as in EMODnet). ``depth = -elevation``.
* Missing values are ``NaN`` in float arrays and ``0`` in class rasters.
* ``valid`` = sea cells inside the AOI; statistics are computed over these only.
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
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

__version__ = "1.0.0"
LOG = logging.getLogger("habitat_diversity")

# ==========================================================================
# CONFIGURATION
#
# Every fixed value the script uses is defined here, grouped by topic, so it can be read (and, if
# needed, changed) in one place. Values marked "CLI default" are only defaults: they can be
# overridden per run with the command-line flag or MHD_* environment variable listed in PARAMS
# below and in README.md. The other values are internal settings without a flag.
# Service details were verified on 2026-12-01 (see README.md "Data sources").
# ==========================================================================

# ---- 1. Data sources: endpoints, layers, protocol versions ----------------
# EMODnet Bathymetry (digital terrain model, served as a WCS raster service)
WCS_URL = "https://ows.emodnet-bathymetry.eu/wcs"               # CLI default (--wcs-url)
BATHY_COVERAGE = "emodnet__mean"                                # CLI default (--bathy-coverage); latest DTM
WCS_VERSION = "2.0.1"                                           # WCS protocol version
EMODNET_RES_DEG = 1 / 960       # EMODnet DTM cell size in degrees (1/16 arc-minute, ~116 m N-S)
# EMODnet Seabed Habitats, EUSeaMap 2025 (habitat polygons, served as a WFS vector service)
WFS_URL = "https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs"   # CLI default (--wfs-url)
WFS_VERSION = "2.0.0"                                           # WFS protocol version
EUSM_LAYER = "emodnet_view:eusm2025_eunis2019_200"              # layer used for fine grids (< 400 m)
EUSM_LAYER_TEMPLATE = "emodnet_view:eusm2025_eunis2019_{}"      # {} = full | 200 | 400 | 800 (generalisation)
DEFAULT_EUSM_LAYER = "auto"     # CLI default (--eusm-layer): pick the layer from the grid resolution, see below
# --eusm-layer auto: (resolution below X metres -> layer level); coarser grids use EUSM_LEVEL_COARSEST
EUSM_LEVEL_BY_RES = [(400.0, "200"), (800.0, "400")]
EUSM_LEVEL_COARSEST = "800"
# EUSeaMap labels that mean "no information" (lower case); treated as unclassified, not as a habitat
MISSING_LABELS = {"", "na", "n/a", "none", "null", "no data", "unknown", "seabed"}
# Bio-ORACLE v3 (seafloor environmental layers, served by an ERDDAP griddap server)
ERDDAP_URL = "https://erddap.bio-oracle.org/erddap/griddap"     # CLI default (--erddap-url)
ERDDAP_TIME = "(last)"          # time step requested: the last one = the 2010-2019 decade of the baseline
BIOORACLE_RES_DEG = 0.05        # Bio-ORACLE cell size in degrees (fallback when it cannot be read from the data)
BIOORACLE_MAX_LON = 179.975     # outermost Bio-ORACLE cell centres; requests are clamped to these
BIOORACLE_MAX_LAT = 89.975
DATA_LICENCE = "CC-BY 4.0"      # licence of all three default data sources (written to summary.json)
# Names of the data sources as written to summary.json ("sources")
BATHY_SOURCE_LABEL = "EMODnet Bathymetry DTM"
HABITATS_SOURCE_LABEL = "EMODnet Seabed Habitats EUSeaMap 2025"
BIOORACLE_SOURCE_LABEL = "Bio-ORACLE v3"
LOCAL_SOURCE_LABEL = "local file"     # any input read from a local file or folder instead of a service
# ERDDAP griddap request details
ERDDAP_STRIDE = 1               # take every grid cell (no subsampling)
ERDDAP_COORD_DECIMALS = 4       # decimals of the lon/lat bounds in the query
ERDDAP_QUERY_SAFE = "():,"      # characters left unescaped in the query (ERDDAP syntax)
ERDDAP_CSV_HEADER_ROWS = 2      # rows before the data in ERDDAP .csv output (column names + units)
# Bio-ORACLE v3 short name -> (dataset id, variable); "depthmax" = values at the seafloor
BIOORACLE = {
    "thetao": ("thetao_baseline_2000_2019_depthmax", "thetao_mean"),   # temperature, degC
    "so": ("so_baseline_2000_2019_depthmax", "so_mean"),               # salinity, PSU
    "sws": ("sws_baseline_2000_2019_depthmax", "sws_mean"),            # current speed, m/s
    "o2": ("o2_baseline_2000_2018_depthmax", "o2_mean"),               # dissolved O2, mmol/m3
    "ph": ("ph_baseline_2000_2018_depthmax", "ph_mean"),
    "no3": ("no3_baseline_2000_2018_depthmax", "no3_mean"),
    "po4": ("po4_baseline_2000_2018_depthmax", "po4_mean"),
    "si": ("si_baseline_2000_2018_depthmax", "si_mean"),
    "chl": ("chl_baseline_2000_2018_depthmax", "chl_mean"),
    "phyc": ("phyc_baseline_2000_2020_depthmax", "phyc_mean"),
}

# ---- 2. Service limits, HTTP retries and download margins -------------------
DEFAULT_TIMEOUT_S = 180          # CLI default (--timeout): max total seconds for one HTTP attempt
HTTP_RETRIES = 3                 # attempts after timeouts / connection errors (per request)
HTTP_5XX_MIN_ATTEMPTS = 7        # attempts after HTTP 5xx answers (EMODnet 502 bursts last up to ~30 s)
HTTP_BACKOFF_BASE_S = 2          # wait before retry n = HTTP_BACKOFF_BASE_S ** n seconds (2, 4, 8, ...)
HTTP_CHUNK_BYTES = 1 << 16       # download read size (64 KiB); the total-time limit is checked per chunk
HTTP_ERROR_SNIPPET = 500         # characters of an HTTP error body quoted in the error message
RESPONSE_SNIPPET = 300           # characters of an unexpected response quoted in the error message
USER_AGENT = f"bmd-bat-habitat-diversity/{__version__}"   # identifies the tool to the data servers
WCS_TILE_DEG = 2.0               # max tile edge (deg) of one WCS request (server fails above ~3 x 3 deg)
WCS_TILE_OVERLAP_DEG = 0.02      # overlap (deg) between neighbouring WCS tiles
WCS_FETCH_MARGIN_DEG = 0.01      # extra margin (deg) around the bathymetry request
WCS_SOURCE_OVERSAMPLE = 3        # coarse grids: ask the WCS for cells ~1/3 of the grid cell, then average
WCS_FULL_RES_MIN_SCALE = 0.95    # scale factors at or above this use the full-resolution data
WCS_ENVELOPE_TIMEOUT_S = 60      # max seconds for the DescribeCoverage request (coverage envelope)
WCS_ENVELOPE_RETRIES = 2         # attempts for the DescribeCoverage request
TILE_RETRY_PAUSE_S = 60          # pause (s) before the second pass over WCS tiles that failed
WFS_PAGE = 1000                  # server-side maximum features per WFS response (page size for paging)
WFS_RETRIES = 2                  # attempts per WFS request after timeouts (each can take DEFAULT_TIMEOUT_S)
WFS_FETCH_MARGIN_DEG = 0.005     # extra margin (deg) around the habitat request
ERDDAP_FETCH_MARGIN_DEG = 0.1    # extra margin (deg) around the Bio-ORACLE request (~2 cells)

# ---- 3. Analysis defaults (all can be changed per run, see PARAMS) ----------
DEFAULT_CRS = "EPSG:3035"        # CLI default (--crs): ETRS89-LAEA Europe, equal-area, metres
DEFAULT_RESOLUTION_M = 200.0     # CLI default (--resolution): grid cell size in metres
DEFAULT_BATHYMETRY = "emodnet"   # CLI default (--bathymetry): EMODnet WCS, or a GeoTIFF path
DEFAULT_HABITATS = "emodnet"     # CLI default (--habitats): EUSeaMap WFS, a GeoJSON path or 'none'
DEFAULT_HABITATS_REQUIRED = False   # CLI default (--habitats-required): fail if the WFS is unavailable
DEFAULT_ENV_SOURCE = "biooracle"    # CLI default (--env-source): Bio-ORACLE, a folder of GeoTIFFs or 'none'
DEFAULT_ENV_VARS = "thetao,so,sws"  # CLI default (--env-vars): temperature, salinity, current speed
DEFAULT_PRIMARY_SCHEME = "combined"  # CLI default (--primary-scheme): scheme for the moving-window rasters
DEFAULT_WINDOW_CELLS = 9         # CLI default (--window): moving-window size in cells (odd; 9 x 200 m = 1.8 km)
DEFAULT_WINDOW_MIN_VALID = 0.5   # CLI default (--window-min-valid): min fraction of classified cells per window
DEFAULT_DEPTH_BREAKS_M = "30,80,200,1000"   # CLI default (--depth-breaks): depth-zone boundaries in metres
DEFAULT_BPI_FINE_M = "200,1000"  # CLI default (--bpi-fine): fine BPI ring, inner,outer radius in metres
DEFAULT_BPI_BROAD_M = "1000,5000"   # CLI default (--bpi-broad): broad BPI ring, inner,outer radius in metres
DEFAULT_BPI_THRESHOLD_SD = 1.0   # CLI default (--bpi-threshold): BPI (in SD units) for crests / depressions
DEFAULT_SLOPE_THRESHOLD_DEG = 2.0   # CLI default (--slope-threshold): slope (deg) above which a cell is 'Slope'
DEFAULT_VRM_WINDOW_CELLS = 3     # CLI default (--vrm-window): ruggedness (VRM) window in cells (odd)
DEFAULT_N_CLUSTERS = 6           # CLI default (--n-clusters): number of k-means classes
DEFAULT_KMEANS_FEATURES = "depth,slope,vrm,bpi_broad,env"   # CLI default (--kmeans-features)
DEFAULT_SEED = 42                # CLI default (--seed): random seed, makes k-means reproducible
DEFAULT_MIN_DEPTH_M = 0.0        # CLI default (--min-depth): shallower cells count as land
DEFAULT_MAX_CELLS = 4_000_000    # CLI default (--max-cells): refuse larger grids (padding included)
DEFAULT_SAVE_SOURCES = False     # CLI default (--save-sources): keep the raw downloads in OUTPUT_DIR/sources
DEFAULT_PNG = True               # CLI default (--png): write the quick-look PNG
DEFAULT_OUTPUT_DIR = "./output"  # CLI default (--output-dir); the Docker image sets MHD_OUTPUT_DIR=/output
DEFAULT_LOG_LEVEL = "INFO"       # CLI default (--log-level)
LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]   # allowed --log-level values
MIN_WINDOW_CELLS = 3             # smallest allowed --window / --vrm-window (must also be odd)
MIN_CLUSTERS = 2                 # smallest allowed --n-clusters
MIN_GRID_CELLS = 3               # the AOI must be at least this many cells wide and high

# ---- 4. Class schemes and algorithm settings --------------------------------
# The habitat class schemes the tool can build (see README "Class schemes").
ALL_SCHEMES = ["landform", "depth_zone", "substrate", "biozone", "eunis", "combined", "kmeans"]
DEFAULT_SCHEMES = ",".join(ALL_SCHEMES)   # CLI default (--schemes): all of them
# Scheme name -> attribute (column) of the EUSeaMap polygons that holds its label.
EUSM_SCHEMES = {"substrate": "substrate", "biozone": "biozone", "eunis": "eunis2019d"}
# Landform class codes; how a cell gets each code is explained in landform_classes().
LF_BROAD_DEPRESSION, LF_BROAD_CREST, LF_SLOPE, LF_LOCAL_DEPRESSION, LF_LOCAL_CREST, LF_FLAT = 1, 2, 3, 4, 5, 6
LANDFORMS = {LF_BROAD_DEPRESSION: "Broad depression", LF_BROAD_CREST: "Broad crest / high", LF_SLOPE: "Slope",
             LF_LOCAL_DEPRESSION: "Local depression", LF_LOCAL_CREST: "Local crest", LF_FLAT: "Flat"}
# Bathymetry resampling: average the source cells when the grid cell is at least this many times larger
# than a source cell, otherwise interpolate bilinearly.
AVERAGE_RESAMPLING_FACTOR = 1.5
AOI_SEGMENT_DEG = 0.01           # vertex spacing (deg) when a bbox AOI is drawn as a polygon on the grid
BPI_MIN_RING_CELLS = 0.5         # BPI is NaN where the ring holds fewer sea cells than this (i.e. none;
                                 # the 0.5 absorbs FFT round-off)
COMBINED_KEY_BASE = 1000         # combined classes: codes of the parts packed as base-1000 digits
                                 # (each part must have fewer classes than this)
KMEANS_MAX_ITER = 100            # max k-means (Lloyd) iterations
KMEANS_TOL = 1e-8                # k-means stops when no centre moves more than this (standardised units)
KMEANS_FIT_MAX = 200_000         # k-means centres are fitted on at most this many randomly sampled cells
KMEANS_CHUNK = 100_000           # cells assigned to their nearest centre per chunk (limits memory use)
KMEANS_LABEL_FEATURES = 4        # number of centre values shown in a k-means class label
POLYGON_SORT_AREA_DECIMALS = 1   # EUSeaMap polygons are drawn largest first; areas (m2) rounded to this
                                 # many decimals so tiny float differences do not change the order
SHARE_EPS = 1e-12                # guard against division by zero when computing a share of the AOI
# Diversity: Shannon entropy uses the natural logarithm (values in nats), as is usual in ecology.
# Evenness (H'/ln S) does not depend on the base; the effective number of classes is base ** H'.
SHANNON_LOG_BASE = math.e
WINDOW_COUNT_TOL = 1e-9          # tolerance when comparing a window's cell count with the minimum

# ---- 5. Geography -------------------------------------------------------------
WGS84 = "EPSG:4326"              # lon/lat CRS of the AOI, GeoJSON files and the web services
M_PER_DEG_LAT = 111_320          # metres per degree of latitude (and of longitude at the equator)
M2_PER_KM2 = 1e6                 # square metres per square kilometre (cell areas are reported in km2)
LON_MARGIN_MAX_LAT = 80.0        # latitude cap (deg) when converting a padding distance to degrees of
                                 # longitude (avoids huge margins near the poles)
TRANSFORM_DENSIFY_PTS = 21       # points per edge when projecting a box (edges become curves)
MAX_LON, MAX_LAT = 180.0, 90.0   # valid coordinate range

# ---- 6. Outputs -----------------------------------------------------------------
NODATA_CLASS = 0                 # class rasters: uint16, 0 = no data / land / outside AOI
NODATA_F = -9999.0               # float rasters
CLASS_DTYPE = "uint16"           # data type of class rasters
FLOAT_DTYPE = "float32"          # data type of continuous rasters
TERRAIN_COG = "terrain_cog.tif"            # depth, slope, VRM, BPI bands
ENVIRONMENT_COG = "environment_cog.tif"    # one band per environmental variable
CLASS_COG = "class_{}_cog.tif"             # {} = scheme name
DIVERSITY_COG = "diversity_{}_cog.tif"     # {} = primary scheme; moving-window diversity bands
CLASSES_CSV = "classes.csv"
SUMMARY_JSON = "summary.json"
SUMMARY_CSV = "summary.csv"
QUICKLOOK_PNG = "quicklook.png"
SOURCES_DIR = "sources"                    # --save-sources: raw inputs go here
BATHY_SOURCE_FILE = "bathymetry.tif"       # raw (or mosaicked) bathymetry in SOURCES_DIR
HABITATS_SOURCE_FILE = "habitats.geojson"  # raw EUSeaMap polygons in SOURCES_DIR
ENV_LAYER_FILE = "{}.tif"                  # {} = variable; Bio-ORACLE layer in SOURCES_DIR, and the file
                                           # name expected in a local --env folder
COG_BLOCK = 256                  # internal tile size (pixels) of the output GeoTIFFs
COG_COMPRESS = "DEFLATE"         # lossless compression of the output GeoTIFFs
STATS_PERCENTILES = [10, 50, 90]   # percentiles in the summary statistics (reported as p10, median, p90)
JSON_DECIMALS = 6                # decimals of most numbers in summary.json
AREA_DECIMALS = 3                # decimals of areas (km2) in summary.json / classes.csv
FRACTION_DECIMALS = 4            # decimals of fractions in summary.json
LOG_COORD_DECIMALS = 4           # decimals of AOI coordinates in log messages
# Quick-look figure
QL_DPI = 110                     # resolution of quicklook.png
QL_PANEL_SIZE_IN = (5.2, 5.4)    # width, height of one panel in inches
QL_NODATA_COLOUR = "#d9d9d9"     # background (land / no data) colour
QL_DEPTH_CMAP = "viridis_r"      # colour map of the bathymetry panel
QL_DIVERSITY_CMAP = "magma"      # colour map of the moving-window Shannon panel
QL_CLASS_CMAP = "tab20"          # colour map of the class panels (repeats after QL_CLASS_COLOURS classes)
QL_CLASS_COLOURS = 20
QL_LEGEND_MAX_CLASSES = 12       # largest classes listed in a class-panel legend
QL_LEGEND_LABEL_CHARS = 38       # legend labels are cut to this length
QL_LEGEND_FONTSIZE = 6
QL_TITLE_FONTSIZE = 11

# ---- 7. Exit codes ------------------------------------------------------------
# Process exit codes. Workflow engines (Argo, NaaVRE) look at these to decide whether a step failed.
EXIT_OK, EXIT_ERROR, EXIT_INPUT, EXIT_NOTFOUND = 0, 1, 2, 3


# Two exception types carry the "kind" of failure up to main(), which maps them to exit codes.
class InputError(Exception):
    """Invalid user input -> exit code 2."""


class NotFoundError(Exception):
    """File, remote data or sea cells not found -> exit code 3."""


# --------------------------------------------------------------------------
# Parameter parsing
# --------------------------------------------------------------------------
# Small argparse "type" functions. argparse calls them to convert a text value (from the command line or
# an environment variable) and shows their error message if the value is invalid.
def str2bool(v) -> bool:
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "yes", "y", "on"):
        return True
    if s in ("0", "false", "no", "n", "off", ""):
        return False
    raise argparse.ArgumentTypeError(f"not a boolean: {v!r}")


def pos_float(v) -> float:
    f = float(v)
    if not f > 0:
        raise argparse.ArgumentTypeError(f"must be > 0, got {v}")
    return f


def pos_int(v) -> int:
    i = int(v)
    if i <= 0:
        raise argparse.ArgumentTypeError(f"must be a positive integer, got {v}")
    return i


# All options in one table, so the CLI, the environment variables and the README stay in sync.
# Each row: (dest = attribute name on `args`, CLI flag, environment variable, type function,
#            default, help text, allowed values or None)
PARAMS = [
    ("aoi", "--aoi", "MHD_AOI", str, None,
     "Area of interest (required): bbox 'minx,miny,maxx,maxy' in EPSG:4326 degrees or path to a GeoJSON polygon", None),
    ("crs", "--crs", "MHD_CRS", str, DEFAULT_CRS,
     "Analysis grid CRS (projected, metres; equal-area recommended)", None),
    ("resolution", "--resolution", "MHD_RESOLUTION", pos_float, DEFAULT_RESOLUTION_M, "Grid cell size in metres", None),
    ("bathymetry", "--bathymetry", "MHD_BATHYMETRY", str, DEFAULT_BATHYMETRY,
     "'emodnet' (EMODnet Bathymetry WCS) or path to a GeoTIFF of elevation (m, negative below sea level)", None),
    ("habitats", "--habitats", "MHD_HABITATS", str, DEFAULT_HABITATS,
     "'emodnet' (EUSeaMap WFS), path to a GeoJSON with EUSeaMap attributes, or 'none'", None),
    ("habitats_required", "--habitats-required", "MHD_HABITATS_REQUIRED", str2bool, DEFAULT_HABITATS_REQUIRED,
     "Fail (instead of warn and skip EUSeaMap schemes) when the EUSeaMap WFS times out", None),
    ("env_source", "--env-source", "MHD_ENV_SOURCE", str, DEFAULT_ENV_SOURCE,
     "'biooracle' (Bio-ORACLE v3 ERDDAP, seafloor), a folder with <var>.tif files, or 'none'", None),
    ("env_vars", "--env-vars", "MHD_ENV_VARS", str, DEFAULT_ENV_VARS,
     f"Comma list of environmental variables ({', '.join(BIOORACLE)})", None),
    ("schemes", "--schemes", "MHD_SCHEMES", str, DEFAULT_SCHEMES,
     "Comma list of habitat class schemes to compute", None),
    ("primary_scheme", "--primary-scheme", "MHD_PRIMARY_SCHEME", str, DEFAULT_PRIMARY_SCHEME,
     "Scheme used for the moving-window diversity rasters", ALL_SCHEMES),
    ("window", "--window", "MHD_WINDOW", pos_int, DEFAULT_WINDOW_CELLS, "Moving-window size in cells (odd)", None),
    ("window_min_valid", "--window-min-valid", "MHD_WINDOW_MIN_VALID", float, DEFAULT_WINDOW_MIN_VALID,
     "Minimum fraction of valid sea cells in a window", None),
    ("depth_breaks", "--depth-breaks", "MHD_DEPTH_BREAKS", str, DEFAULT_DEPTH_BREAKS_M,
     "Depth-zone breaks in metres (increasing)", None),
    ("bpi_fine", "--bpi-fine", "MHD_BPI_FINE", str, DEFAULT_BPI_FINE_M, "Fine BPI annulus 'inner,outer' radius in metres", None),
    ("bpi_broad", "--bpi-broad", "MHD_BPI_BROAD", str, DEFAULT_BPI_BROAD_M,
     "Broad BPI annulus 'inner,outer' radius in metres", None),
    ("bpi_threshold", "--bpi-threshold", "MHD_BPI_THRESHOLD", pos_float, DEFAULT_BPI_THRESHOLD_SD,
     "Standardised BPI threshold (SD units) for crests / depressions", None),
    ("slope_threshold", "--slope-threshold", "MHD_SLOPE_THRESHOLD", pos_float, DEFAULT_SLOPE_THRESHOLD_DEG,
     "Slope (degrees) above which a broad-neutral cell is 'Slope'", None),
    ("vrm_window", "--vrm-window", "MHD_VRM_WINDOW", pos_int, DEFAULT_VRM_WINDOW_CELLS, "VRM window size in cells (odd)", None),
    ("n_clusters", "--n-clusters", "MHD_N_CLUSTERS", pos_int, DEFAULT_N_CLUSTERS, "Number of k-means classes", None),
    ("kmeans_features", "--kmeans-features", "MHD_KMEANS_FEATURES", str, DEFAULT_KMEANS_FEATURES,
     "Features for k-means: depth, slope, vrm, bpi_fine, bpi_broad, env (= all env vars) or env var names", None),
    ("seed", "--seed", "MHD_SEED", int, DEFAULT_SEED, "Random seed for k-means", None),
    ("min_depth", "--min-depth", "MHD_MIN_DEPTH", float, DEFAULT_MIN_DEPTH_M,
     "Cells shallower than this depth (m) are treated as land", None),
    ("max_cells", "--max-cells", "MHD_MAX_CELLS", pos_int, DEFAULT_MAX_CELLS, "Refuse grids larger than this", None),
    ("save_sources", "--save-sources", "MHD_SAVE_SOURCES", str2bool, DEFAULT_SAVE_SOURCES,
     "Save the downloaded raw inputs in OUTPUT_DIR/sources (reusable as local inputs)", None),
    ("png", "--png", "MHD_PNG", str2bool, DEFAULT_PNG, "Write quick-look PNG", None),
    ("output_dir", "--output-dir", "MHD_OUTPUT_DIR", str, DEFAULT_OUTPUT_DIR, "Output directory", None),
    ("wcs_url", "--wcs-url", "MHD_WCS_URL", str, WCS_URL, "EMODnet Bathymetry WCS endpoint", None),
    ("bathy_coverage", "--bathy-coverage", "MHD_BATHY_COVERAGE", str, BATHY_COVERAGE, "WCS coverage id", None),
    ("wfs_url", "--wfs-url", "MHD_WFS_URL", str, WFS_URL, "EMODnet Seabed Habitats WFS endpoint", None),
    ("eusm_layer", "--eusm-layer", "MHD_EUSM_LAYER", str, DEFAULT_EUSM_LAYER,
     "EUSeaMap WFS layer (type name), or 'auto' = _200 below 400 m, _400 below 800 m, else _800", None),
    ("erddap_url", "--erddap-url", "MHD_ERDDAP_URL", str, ERDDAP_URL, "Bio-ORACLE ERDDAP griddap base URL", None),
    ("timeout", "--timeout", "MHD_TIMEOUT", pos_int, DEFAULT_TIMEOUT_S, "HTTP timeout in seconds", None),
    ("log_level", "--log-level", "MHD_LOG_LEVEL", str, DEFAULT_LOG_LEVEL, "Logging level", LOG_LEVELS),
]


def build_parser(env=None) -> argparse.ArgumentParser:
    """Build the argparse parser from PARAMS.

    Precedence CLI > environment > default is achieved by using the environment value (if set)
    as the argparse *default*; a flag given on the command line then overrides it.
    ``env`` can be passed in for tests; it defaults to ``os.environ``.
    """
    env = os.environ if env is None else env
    p = argparse.ArgumentParser(
        prog="habitat_diversity_analysis",
        description="Map marine habitat / seafloor classes and their diversity for an area of interest.",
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


def parse_list(text, typ=str):
    """'a, b,c' -> ['a', 'b', 'c'] (empty items dropped), converting each item with ``typ``."""
    return [typ(x.strip()) for x in str(text).split(",") if x.strip()]


def parse_args(argv=None, env=None) -> argparse.Namespace:
    """Parse and validate all options; raise InputError (exit 2) on anything invalid.

    Besides the options in PARAMS this adds parsed helper attributes used later:
    ``scheme_list``, ``env_list``, ``depth_break_list``, ``bpi_fine_m`` and ``bpi_broad_m``.
    """
    env = os.environ if env is None else env
    p = build_parser(env)
    argv = list(sys.argv[1:] if argv is None else argv)
    # a bbox such as "-5.3,48.2,-4.9,48.5" starts with '-' -> glue it to its option
    for i in range(len(argv) - 2, -1, -1):
        if argv[i] == "--aoi" and argv[i + 1].startswith("-"):
            argv[i:i + 2] = [f"{argv[i]}={argv[i + 1]}"]
    try:
        args = p.parse_args(argv)
    except SystemExit as e:
        # argparse exits by itself on --help/--version (code 0) or on a bad flag (code 2);
        # turn the latter into InputError so main() logs a clear ERROR line and returns exit code 2.
        if e.code in (0, None):
            raise
        raise InputError("invalid command line (see message above)") from None
    # argparse checks `choices` only for values typed on the command line, not for defaults
    # coming from environment variables, so check them all here.
    for dest, _flag, envname, _t, _d, _h, choices in PARAMS:
        if choices and getattr(args, dest) not in choices:
            raise InputError(f"{dest}={getattr(args, dest)!r} not in {choices} (check {envname})")
    if not args.aoi:
        raise InputError("aoi is required (--aoi or MHD_AOI): bbox 'minx,miny,maxx,maxy' or GeoJSON path")
    args.scheme_list = parse_list(args.schemes)
    bad = [s for s in args.scheme_list if s not in ALL_SCHEMES]
    if bad or not args.scheme_list:
        raise InputError(f"unknown scheme(s) {bad} in --schemes; allowed: {ALL_SCHEMES}")
    # the moving-window rasters are computed for the primary scheme, so it must be computed too
    if args.primary_scheme not in args.scheme_list:
        args.scheme_list.append(args.primary_scheme)
    args.env_list = parse_list(args.env_vars) if args.env_source.lower() != "none" else []
    if args.env_source.lower() == "biooracle":
        bad = [v for v in args.env_list if v not in BIOORACLE]
        if bad:
            raise InputError(f"unknown Bio-ORACLE variable(s) {bad}; allowed: {list(BIOORACLE)}")
    try:
        args.depth_break_list = parse_list(args.depth_breaks, float)
        args.bpi_fine_m = parse_list(args.bpi_fine, float)
        args.bpi_broad_m = parse_list(args.bpi_broad, float)
    except ValueError as exc:
        raise InputError(f"bad numeric list: {exc}") from None
    if not args.depth_break_list or any(b <= 0 for b in args.depth_break_list) or \
            sorted(set(args.depth_break_list)) != args.depth_break_list:
        raise InputError(f"depth breaks must be positive and strictly increasing, got {args.depth_breaks!r}")
    for name, v in (("bpi-fine", args.bpi_fine_m), ("bpi-broad", args.bpi_broad_m)):
        if len(v) != 2 or not 0 <= v[0] < v[1]:
            raise InputError(f"--{name} must be 'inner,outer' with 0 <= inner < outer, got {v}")
    if args.window % 2 == 0 or args.window < MIN_WINDOW_CELLS:
        raise InputError(f"--window must be an odd number >= {MIN_WINDOW_CELLS}, got {args.window}")
    if args.vrm_window % 2 == 0 or args.vrm_window < MIN_WINDOW_CELLS:
        raise InputError(f"--vrm-window must be an odd number >= {MIN_WINDOW_CELLS}, got {args.vrm_window}")
    if not 0 < args.window_min_valid <= 1:
        raise InputError(f"--window-min-valid must be in (0, 1], got {args.window_min_valid}")
    if args.n_clusters < MIN_CLUSTERS:
        raise InputError(f"--n-clusters must be >= {MIN_CLUSTERS}")
    return args


def parse_bbox(text: str):
    """'minx,miny,maxx,maxy' in lon/lat degrees -> tuple of 4 floats (validated)."""
    parts = [x.strip() for x in str(text).split(",")]
    if len(parts) != 4:
        raise InputError(f"bbox must be 'minx,miny,maxx,maxy', got {text!r}")
    try:
        minx, miny, maxx, maxy = (float(x) for x in parts)
    except ValueError:
        raise InputError(f"bbox values must be numbers, got {text!r}") from None
    if not (minx < maxx and miny < maxy):
        raise InputError(f"bbox must satisfy minx<maxx and miny<maxy, got {text!r}")
    if not (-MAX_LON <= minx <= MAX_LON and -MAX_LON <= maxx <= MAX_LON and -MAX_LAT <= miny <= MAX_LAT
            and -MAX_LAT <= maxy <= MAX_LAT):
        raise InputError(f"bbox must be in {WGS84} degrees, got {text!r}")
    return (minx, miny, maxx, maxy)


@dataclass
class AOI:
    kind: str                     # 'bbox' or 'polygon'
    bounds: tuple                 # EPSG:4326
    label: str
    geometry: object = None       # shapely geometry in EPSG:4326 (polygon only)


def resolve_aoi(text: str) -> AOI:
    """Turn the --aoi value into an AOI: a bbox string, or a GeoJSON file with polygon(s).

    A GeoJSON may be a FeatureCollection, a single Feature or a bare geometry; all polygons
    are merged into one (multi)polygon. Raises NotFoundError if the file does not exist.
    """
    s = str(text).strip()
    if "," in s and not os.path.exists(s):
        b = parse_bbox(s)
        return AOI("bbox", b, s)
    path = Path(s)
    if not path.exists():
        raise NotFoundError(f"AOI file not found: {s}")
    from shapely.geometry import shape
    from shapely.ops import unary_union
    try:
        gj = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise InputError(f"AOI file is not valid GeoJSON: {exc}") from None
    feats = gj.get("features") if gj.get("type") == "FeatureCollection" else \
        [gj] if gj.get("type") == "Feature" else [{"geometry": gj}]
    geoms = [shape(f["geometry"]) for f in feats if f.get("geometry")]
    geoms = [g for g in geoms if g.geom_type in ("Polygon", "MultiPolygon") and not g.is_empty]
    if not geoms:
        raise InputError(f"AOI file has no Polygon/MultiPolygon geometry: {s}")
    g = unary_union(geoms)
    b = g.bounds
    if not (-MAX_LON <= b[0] <= MAX_LON and -MAX_LAT <= b[1] <= MAX_LAT and -MAX_LON <= b[2] <= MAX_LON
            and -MAX_LAT <= b[3] <= MAX_LAT):
        raise InputError(f"AOI GeoJSON must be in {WGS84} (lon/lat degrees)")
    return AOI("polygon", tuple(b), path.name, g)


# --------------------------------------------------------------------------
# Grid
# --------------------------------------------------------------------------
@dataclass
class Grid:
    """The analysis grid: a regular raster in a projected CRS (metres), including padding.

    ``transform`` is a rasterio/affine transform: column/row -> x/y of the cell's top-left corner
    (``transform.a`` = cell width, ``transform.e`` = minus the cell height, ``c``/``f`` = origin).
    ``extra["fetch"]`` holds the lon/lat box that data requests are limited to (see make_grid).
    """
    crs: object
    transform: object
    width: int
    height: int
    pad: int                      # padding cells on every side (for BPI edge effects)
    res: float
    extra: dict = field(default_factory=dict)

    @property
    def shape(self):
        return (self.height, self.width)

    def inner(self, a):
        """Crop a padded array to the analysis extent."""
        p = self.pad
        return a[..., p:a.shape[-2] - p, p:a.shape[-1] - p] if p else a

    def inner_transform(self):
        """Transform of the cropped (unpadded) grid: the origin moves by `pad` cells right and down."""
        from rasterio.transform import Affine
        t = self.transform
        return Affine(t.a, t.b, t.c + self.pad * t.a, t.d, t.e, t.f + self.pad * t.e)

    def bounds_wgs84(self, margin_deg=0.0):
        """Lon/lat box (minx, miny, maxx, maxy) to request input data for, plus ``margin_deg``."""
        from rasterio.warp import transform_bounds
        t = self.transform
        b = (t.c, t.f + self.height * t.e, t.c + self.width * t.a, t.f)
        w = transform_bounds(self.crs, WGS84, *b, densify_pts=TRANSFORM_DENSIFY_PTS)
        # For large AOIs the lon/lat bounds of the projected rectangle are far wider than the AOI (EPSG:3035
        # around -41..47 E, 20..89 N spans -92..108 E), so data requests are limited to the AOI plus the
        # padding distance: nothing outside it can influence a cell in the AOI.
        f = self.extra.get("fetch")
        if f:
            w = (max(w[0], f[0]), max(w[1], f[1]), min(w[2], f[2]), min(w[3], f[3]))
        # clamp: the WFS rejects latitudes beyond 90 (HTTP 400), e.g. the MPA Europe extent padded to 90.005
        return (max(-MAX_LON, w[0] - margin_deg), max(-MAX_LAT, w[1] - margin_deg),
                min(MAX_LON, w[2] + margin_deg), min(MAX_LAT, w[3] + margin_deg))


def make_grid(aoi: AOI, crs_text: str, res: float, pad_m: float, max_cells: int) -> Grid:
    """Build the padded analysis grid covering the AOI.

    Steps: project the AOI box to ``crs_text``; snap its edges outwards to whole multiples of
    ``res`` (so grids of different runs line up); add ``pad_m`` metres of padding on every side;
    refuse grids larger than ``max_cells``.
    """
    from rasterio.crs import CRS
    from rasterio.errors import CRSError
    from rasterio.transform import from_origin
    from rasterio.warp import transform_bounds
    try:
        crs = CRS.from_user_input(crs_text)
    except CRSError as exc:
        raise InputError(f"bad --crs {crs_text!r}: {exc}") from None
    if not crs.is_projected:
        raise InputError(f"--crs must be a projected CRS in metres, got {crs_text!r}")
    minx, miny, maxx, maxy = transform_bounds(WGS84, crs, *aoi.bounds, densify_pts=TRANSFORM_DENSIFY_PTS)
    if not all(map(math.isfinite, (minx, miny, maxx, maxy))):
        raise InputError(f"AOI cannot be projected to {crs_text}")
    minx, miny = math.floor(minx / res) * res, math.floor(miny / res) * res
    maxx, maxy = math.ceil(maxx / res) * res, math.ceil(maxy / res) * res
    pad = int(math.ceil(pad_m / res))
    w = int(round((maxx - minx) / res)) + 2 * pad
    h = int(round((maxy - miny) / res)) + 2 * pad
    if w * h > max_cells:
        raise InputError(f"grid would have {w}x{h}={w * h:,} cells (> --max-cells {max_cells:,}); "
                         "use a smaller AOI or a coarser --resolution")
    if w - 2 * pad < MIN_GRID_CELLS or h - 2 * pad < MIN_GRID_CELLS:
        raise InputError(f"AOI is smaller than {MIN_GRID_CELLS}x{MIN_GRID_CELLS} cells at {res:g} m resolution")
    tr = from_origin(minx - pad * res, maxy + pad * res, res, res)
    # AOI bounds widened by the padding distance (+1 cell) in degrees; longitude margin taken at the
    # highest |latitude| of the AOI (capped at 80 deg) so it is never too small.
    a = aoi.bounds
    pd = pad * res + res
    lat_m = pd / M_PER_DEG_LAT
    lon_m = pd / (M_PER_DEG_LAT * math.cos(math.radians(min(LON_MARGIN_MAX_LAT, max(abs(a[1]), abs(a[3]))))))
    fetch = (max(-MAX_LON, a[0] - lon_m), max(-MAX_LAT, a[1] - lat_m),
             min(MAX_LON, a[2] + lon_m), min(MAX_LAT, a[3] + lat_m))
    return Grid(crs, tr, w, h, pad, res, {"fetch": fetch})


# --------------------------------------------------------------------------
# HTTP helpers
# --------------------------------------------------------------------------
def http_get(url: str, timeout: int, retries: int = HTTP_RETRIES) -> bytes:
    """GET with retries. ``timeout`` is a hard limit on the *total* time of one attempt
    (a slowly trickling server would otherwise never hit the per-socket timeout).

    ``retries`` limits attempts after timeouts / connection errors. Quick HTTP 5xx answers (e.g. the
    EMODnet WCS's 502 Bad Gateway bursts of up to ~30 s) get at least 7 attempts, backoff 2..64 s (~2 min).
    """
    last = None
    attempt = 0
    while True:
        attempt += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            deadline = time.monotonic() + timeout
            with urllib.request.urlopen(req, timeout=timeout) as r:
                chunks = []
                while True:
                    if time.monotonic() > deadline:
                        raise TimeoutError(f"no complete response within {timeout} s")
                    b = r.read(HTTP_CHUNK_BYTES)
                    if not b:
                        return b"".join(chunks)
                    chunks.append(b)
        except urllib.error.HTTPError as e:
            body = e.read()[:HTTP_ERROR_SNIPPET].decode("utf-8", "replace")
            if e.code in (400, 404):
                raise NotFoundError(f"HTTP {e.code} for {url}: {body}") from None
            last = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
        limit = max(retries, HTTP_5XX_MIN_ATTEMPTS) if isinstance(last, urllib.error.HTTPError) else retries
        LOG.warning("request failed (attempt %d/%d): %s", attempt, limit, last)
        if attempt >= limit:
            raise RuntimeError(f"request failed after {attempt} attempts: {url}: {last}")
        time.sleep(HTTP_BACKOFF_BASE_S ** attempt)


# --------------------------------------------------------------------------
# Data access
# --------------------------------------------------------------------------
def read_raster(path_or_bytes, band=1):
    """Return (array float64 with NaN for nodata, transform, crs)."""
    import rasterio
    from rasterio.io import MemoryFile
    if isinstance(path_or_bytes, (bytes, bytearray)):
        with MemoryFile(path_or_bytes) as mf, mf.open() as src:
            return _read_src(src, band)
    with rasterio.open(path_or_bytes) as src:
        return _read_src(src, band)


def _read_src(src, band):
    # float64 + NaN for missing values makes all later arithmetic NaN-aware without masks
    a = src.read(band).astype("float64")
    if src.nodata is not None:
        a[a == src.nodata] = np.nan
    a[~np.isfinite(a)] = np.nan
    if src.crs is None:
        raise InputError("raster has no CRS")
    return a, src.transform, src.crs


def eusm_layer_for(layer: str, res_m: float) -> str:
    """Pick the EUSeaMap generalisation level that matches the grid resolution."""
    if layer.lower() != "auto":
        return layer
    for max_res, level in EUSM_LEVEL_BY_RES:
        if res_m < max_res:
            return EUSM_LAYER_TEMPLATE.format(level)
    return EUSM_LAYER_TEMPLATE.format(EUSM_LEVEL_COARSEST)


def wcs_scale_factor(target_res_m: float) -> float:
    """Server-side WCS scale factor so the source is ~1/3 of the target cell (then averaged locally)."""
    # EMODNET_RES_DEG * 111,320 m/deg = native cell size in metres (~116 m N-S). Example: 1 km target ->
    # 3 * 116 / 1000 = 0.35, i.e. the server returns ~330 m cells; three of them are averaged per target cell.
    # Fine grids (< ~370 m) get the full-resolution data (factor 1).
    s = WCS_SOURCE_OVERSAMPLE * EMODNET_RES_DEG * M_PER_DEG_LAT / target_res_m
    return 1.0 if s >= WCS_FULL_RES_MIN_SCALE else round(s, 4)


def wcs_envelope(args):
    """(lon_min, lat_min, lon_max, lat_max) of the WCS coverage from DescribeCoverage, or None.

    The server sends the DescribeCoverage XML gzip-compressed even without Accept-Encoding (2026-12-01).
    """
    import gzip
    import re
    q = [("service", "WCS"), ("version", WCS_VERSION), ("request", "DescribeCoverage"),
         ("coverageId", args.bathy_coverage)]
    try:
        data = http_get(args.wcs_url + "?" + urllib.parse.urlencode(q), min(args.timeout, WCS_ENVELOPE_TIMEOUT_S),
                        retries=WCS_ENVELOPE_RETRIES)
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        text = data.decode("utf-8", "replace")
        lo = re.search(r"lowerCorner>\s*([-\d.]+)\s+([-\d.]+)", text)
        hi = re.search(r"upperCorner>\s*([-\d.]+)\s+([-\d.]+)", text)
        if not (lo and hi):
            return None
        # axis order of EPSG:4326 in WCS 2.0: lat lon
        return (float(lo.group(2)), float(lo.group(1)), float(hi.group(2)), float(hi.group(1)))
    except (NotFoundError, RuntimeError, TimeoutError, ValueError, OSError) as exc:
        LOG.warning("could not read the WCS coverage envelope (%s); requesting every tile", exc)
        return None


def fetch_bathymetry(args, grid: Grid, sources: dict, src_dir):
    """Get elevation (m, negative below sea level) for the grid area.

    Returns ``(array, transform, crs)`` in the *source* grid (usually lon/lat); run() resamples it
    onto the analysis grid. With ``--bathymetry emodnet`` the data come from the EMODnet WCS:
    one request for small AOIs, or many tiles that are mosaicked for large ones. Otherwise the
    value is a local GeoTIFF path. Records what was used in ``sources["bathymetry"]`` and, with
    --save-sources, writes the raw (or mosaicked) data to ``src_dir/bathymetry.tif``.
    """
    if args.bathymetry.lower() == "emodnet":
        minx, miny, maxx, maxy = grid.bounds_wgs84(margin_deg=WCS_FETCH_MARGIN_DEG)
        # Large request: first shrink it to the area the DTM actually covers, so no tiles are
        # requested over e.g. Central Asia (the server answers those with HTTP 404).
        if (maxx - minx) > WCS_TILE_DEG or (maxy - miny) > WCS_TILE_DEG:
            env = wcs_envelope(args)
            if env:
                LOG.info("WCS coverage envelope lon %.2f..%.2f, lat %.2f..%.2f", env[0], env[2], env[1], env[3])
                minx, miny = max(minx, env[0]), max(miny, env[1])
                maxx, maxy = min(maxx, env[2]), min(maxy, env[3])
                if minx >= maxx or miny >= maxy:
                    raise NotFoundError("AOI is outside the EMODnet bathymetry coverage")
        scale = wcs_scale_factor(args.resolution)
        # The WCS answers HTTP 500 for requests larger than about 3x3 degrees (verified 2026-12-01, also with
        # SCALEFACTOR), so large AOIs are fetched in tiles of <= WCS_TILE_DEG and mosaicked.
        nx = max(1, math.ceil((maxx - minx) / WCS_TILE_DEG))
        ny = max(1, math.ceil((maxy - miny) / WCS_TILE_DEG))
        ov = WCS_TILE_OVERLAP_DEG if nx * ny > 1 else 0.0        # small overlap between tiles
        dx, dy = (maxx - minx) / nx, (maxy - miny) / ny
        # Build the list of tile URLs: an nx x ny grid of equal tiles covering the request box.
        # Note the WCS 2.0 subset syntax: Lat(min,max) and Long(min,max) in degrees.
        todo = []
        for j in range(ny):
            for i in range(nx):
                x0, x1 = minx + i * dx - ov, minx + (i + 1) * dx + ov
                y0, y1 = miny + j * dy - ov, miny + (j + 1) * dy + ov
                q = [("service", "WCS"), ("version", WCS_VERSION), ("request", "GetCoverage"),
                     ("coverageId", args.bathy_coverage), ("subset", f"Lat({y0:.6f},{y1:.6f})"),
                     ("subset", f"Long({x0:.6f},{x1:.6f})"), ("format", "image/tiff")]
                if scale < 1:
                    q.append(("SCALEFACTOR", f"{scale:g}"))
                todo.append(args.wcs_url + "?" + urllib.parse.urlencode(q))
        urls, tiles, skipped, deferred = [], [], 0, []
        # pass 1 over all tiles; tiles that still fail after http_get's retries (server error bursts) are
        # retried once more in pass 2 after a pause, so a temporary outage does not end a long run
        for pass_no, batch in ((1, todo), (2, None)):
            if pass_no == 2:
                if not deferred:
                    break
                LOG.warning("retrying %d failed tile(s) after a %d s pause", len(deferred), TILE_RETRY_PAUSE_S)
                time.sleep(TILE_RETRY_PAUSE_S)
                batch, deferred = deferred, []
            for k, url in enumerate(batch, start=1):
                LOG.info("fetching EMODnet bathymetry tile %d/%d (pass %d): %s", k, len(batch), pass_no, url)
                try:
                    data = http_get(url, args.timeout)
                except NotFoundError as exc:
                    # tiles outside the coverage: HTTP 404 "Empty intersection after subsetting"
                    if len(todo) > 1 and "Empty intersection" in str(exc):
                        skipped += 1
                        continue
                    raise
                except (RuntimeError, TimeoutError):
                    if pass_no == 2 or len(todo) == 1:
                        raise
                    deferred.append(url)
                    continue
                # A GeoTIFF starts with "II*\0" (little-endian) or "MM\0*" (big-endian); anything else is
                # an error page or an XML exception report.
                if not data.startswith((b"II*\x00", b"MM\x00*")):
                    raise NotFoundError(f"WCS did not return a GeoTIFF (outside EMODnet coverage?): "
                                        f"{data[:RESPONSE_SNIPPET]!r}")
                urls.append(url)
                tiles.append(data)
        if not tiles:
            raise NotFoundError("no EMODnet bathymetry tile intersects the AOI")
        if skipped:
            LOG.info("skipped %d tile(s) outside the coverage", skipped)
        sources["bathymetry"] = {"source": BATHY_SOURCE_LABEL, "coverage": args.bathy_coverage, "url": urls[0],
                                 "tiles": len(urls), "tiles_skipped_outside_coverage": skipped,
                                 "scale_factor": scale, "licence": DATA_LICENCE}
        if len(urls) > 1:
            sources["bathymetry"]["urls"] = urls
        if len(tiles) == 1:
            if src_dir:
                (src_dir / BATHY_SOURCE_FILE).write_bytes(tiles[0])
            return read_raster(tiles[0])
        # Several tiles: open each downloaded GeoTIFF from memory and merge them into one array.
        # Where tiles overlap, rasterio.merge keeps the value of the first tile.
        import rasterio
        from rasterio.io import MemoryFile
        from rasterio.merge import merge
        mfs = [MemoryFile(t) for t in tiles]
        dss = [mf.open() for mf in mfs]
        try:
            mosaic, tr = merge(dss, nodata=np.nan, dtype=FLOAT_DTYPE)
            crs = dss[0].crs
        finally:
            for d in dss:
                d.close()
            for mf in mfs:
                mf.close()
        a = mosaic[0].astype("float64")
        LOG.info("bathymetry mosaic of %d tiles: %dx%d cells", len(tiles), a.shape[1], a.shape[0])
        if src_dir:
            write_geotiff(src_dir / BATHY_SOURCE_FILE, a, tr, crs, desc="elevation_m")
        return a, tr, crs
    p = Path(args.bathymetry)
    if not p.exists():
        raise NotFoundError(f"bathymetry file not found: {p}")
    sources["bathymetry"] = {"source": LOCAL_SOURCE_LABEL, "path": str(p)}
    return read_raster(str(p))


def warp_to_grid(arr, src_transform, src_crs, grid: Grid, method="bilinear"):
    """Reproject/resample a source array onto the analysis grid.

    ``method`` is a rasterio resampling name: 'bilinear' (smooth interpolation, for continuous data
    on a similar or finer grid) or 'average' (mean of all source cells inside a target cell, used when
    the target cells are much larger than the source cells). Cells without data become NaN.
    """
    from rasterio.warp import reproject, Resampling
    dst = np.full(grid.shape, np.nan, dtype="float64")
    reproject(source=arr.astype("float64"), destination=dst, src_transform=src_transform, src_crs=src_crs,
              src_nodata=np.nan, dst_transform=grid.transform, dst_crs=grid.crs, dst_nodata=np.nan,
              resampling=getattr(Resampling, method))
    return dst


def src_res_m(transform, crs, lat):
    """Approximate source cell size in metres."""
    if crs.is_geographic:
        return abs(transform.a) * M_PER_DEG_LAT * math.cos(math.radians(lat))
    return abs(transform.a)


def fetch_habitats(args, grid: Grid, sources: dict, src_dir, warnings: list):
    """Get the EUSeaMap habitat polygons for the grid area.

    Returns a list of ``(shapely geometry in the grid CRS, properties dict)`` ready for rasterising,
    or None when there are no polygons (``--habitats none``, empty area, or WFS unavailable).
    Each polygon's properties hold the EUSeaMap attributes, e.g. ``substrate``, ``biozone`` and
    ``eunis2019d``; see EUSM_SCHEMES for which attribute feeds which class scheme.
    """
    h = args.habitats
    if h.lower() == "none":
        return None
    if h.lower() == "emodnet":
        minx, miny, maxx, maxy = grid.bounds_wgs84(margin_deg=WFS_FETCH_MARGIN_DEG)
        layer = eusm_layer_for(args.eusm_layer, args.resolution)
        base = [("service", "WFS"), ("version", WFS_VERSION), ("request", "GetFeature"),
                ("typeNames", layer), ("outputFormat", "application/json"), ("srsName", WGS84),
                ("bbox", f"{minx:.6f},{miny:.6f},{maxx:.6f},{maxy:.6f},{WGS84}")]
        url = args.wfs_url + "?" + urllib.parse.urlencode(base)
        # The server returns at most 1000 features per request (verified 2026-12-01). The first request has no
        # paging parameters (paging was much slower under load); only if numberMatched exceeds what came back
        # are further pages requested with count/startIndex. Features are de-duplicated by id.
        # The unpaged order differs from the paged order, so once paging is needed it restarts at startIndex 0.
        # byid: feature id -> feature (de-duplication); matched: total number of features the server
        # reports for the bbox; pages: requests made; start: next startIndex; paged: paging mode on/off
        byid, matched, pages, start, paged = {}, None, 0, 0, False
        try:
            while True:
                q = base + [("count", str(WFS_PAGE)), ("startIndex", str(start))] if paged else base
                u = args.wfs_url + "?" + urllib.parse.urlencode(q)
                LOG.info("fetching EUSeaMap features (request %d, startIndex %d): %s", pages + 1, start, u)
                data = http_get(u, args.timeout, retries=WFS_RETRIES)
                try:
                    gj = json.loads(data)
                except ValueError:
                    raise NotFoundError(f"WFS did not return GeoJSON: {data[:RESPONSE_SNIPPET]!r}") from None
                got = gj.get("features", [])
                pages += 1
                if not paged:
                    matched = gj.get("numberMatched")
                    if isinstance(matched, int) and matched > len(got):
                        paged = True           # discard and page through from the start
                        continue
                for k, f in enumerate(got):
                    byid.setdefault(f.get("id") or f"p{pages}_{k}", f)
                start += len(got)
                if not paged or not got or start >= matched:
                    break
        except (RuntimeError, TimeoutError) as exc:
            # The WFS is the slowest and least reliable of the three services. By default the run goes on
            # without it (terrain and depth schemes still work) and says so in summary.json "warnings".
            if args.habitats_required:
                raise
            warnings.append(f"EUSeaMap WFS unavailable ({exc}); substrate/biozone/eunis schemes skipped and "
                            "'combined' uses depth zones (set --habitats-required true to fail instead)")
            LOG.warning(warnings[-1])
            return None
        feats = list(byid.values())
        if isinstance(matched, int) and matched > len(feats):
            warnings.append(f"EUSeaMap WFS returned {len(feats)} of {matched} features after {pages} page(s); "
                            "habitat maps may have gaps")
            LOG.warning(warnings[-1])
        LOG.info("EUSeaMap (%s): %d features in %d page(s)", layer, len(feats), pages)
        fc = {"type": "FeatureCollection", "features": feats}
        if src_dir:
            (src_dir / HABITATS_SOURCE_FILE).write_text(json.dumps(fc), encoding="utf-8")
        sources["habitats"] = {"source": HABITATS_SOURCE_LABEL, "layer": layer,
                               "url": url, "features": len(feats), "number_matched": matched, "pages": pages,
                               "licence": DATA_LICENCE}
    else:
        p = Path(h)
        if not p.exists():
            raise NotFoundError(f"habitats file not found: {p}")
        try:
            fc = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise InputError(f"habitats file is not valid GeoJSON: {exc}") from None
        feats = fc.get("features", [])
        sources["habitats"] = {"source": LOCAL_SOURCE_LABEL, "path": str(p)}
    if not feats:
        warnings.append("no EUSeaMap habitat polygons in the AOI; substrate/biozone/eunis schemes skipped")
        LOG.warning(warnings[-1])
        return None
    # Convert GeoJSON (lon/lat) to shapely geometries in the grid CRS. always_xy=True keeps the
    # (lon, lat) axis order of GeoJSON; buffer(0) repairs self-intersecting polygons.
    from pyproj import Transformer
    from shapely.geometry import shape
    from shapely.ops import transform as stransform
    tf = Transformer.from_crs(WGS84, grid.crs, always_xy=True).transform
    out = []
    for f in feats:
        if not f.get("geometry"):
            continue
        g = shape(f["geometry"])
        if not g.is_valid:
            g = g.buffer(0)
        if g.is_empty:
            continue
        out.append((stransform(tf, g), f.get("properties") or {}, str(f.get("id", ""))))
    # The generalised EUSeaMap polygons overlap slightly and rasterize() lets later shapes win, so the
    # result would depend on the (unstable) WFS feature order: draw large polygons first, then by id.
    out.sort(key=lambda t: (-round(t[0].area, POLYGON_SORT_AREA_DECIMALS), t[2]))
    return [(g, p) for g, p, _ in out]


def rasterize_attr(feats, attr, grid: Grid):
    """Rasterize a string attribute -> (codes uint16 array, {code: label}).

    Placeholder values ('Na' in the EUNIS columns, 'Seabed' = substrate not known; both cover the
    same deep-sea polygons in EUSeaMap 2025) are burnt as 0 = unclassified, so they neither count as a
    habitat class nor let an overlapping polygon show through. Labels that differ only in case
    ('SAND' / 'Sand') are merged, keeping the variant that is not all upper case.
    """
    from rasterio.features import rasterize

    def norm(p):
        # the polygon's label, or "" if missing/placeholder
        s = str(p.get(attr) or "").strip()
        return "" if s.lower() in MISSING_LABELS else s

    # 1) collect the spellings of every label (case-insensitive key) and pick one spelling per label
    variants: dict = {}
    for _, p in feats:
        s = norm(p)
        if s:
            variants.setdefault(s.lower(), set()).add(s)
    canon = {k: sorted(v, key=lambda x: (x.isupper(), x))[0] for k, v in variants.items()}
    # 2) number the labels alphabetically from 1 (0 stays "no data")
    labels = sorted(set(canon.values()))
    lut = {lab: i + 1 for i, lab in enumerate(labels)}
    # 3) burn every polygon into the grid with its code. A cell gets the value of the last polygon that
    #    covers its centre; the polygons arrive sorted (large first) from fetch_habitats().
    shapes = []
    for g, p in feats:
        s = norm(p)
        shapes.append((g, lut[canon[s.lower()]] if s else 0))
    if not labels:
        return np.zeros(grid.shape, CLASS_DTYPE), {}
    arr = rasterize(shapes, out_shape=grid.shape, transform=grid.transform, fill=NODATA_CLASS, dtype=CLASS_DTYPE)
    return arr, {v: k for k, v in lut.items()}


def fill_nearest(a):
    """Fill NaNs with the nearest valid value (for coastal gaps in coarse env grids).

    Bio-ORACLE's 0.05 deg (~5 km) cells often have no value right at the coast, where the finer
    bathymetry still has sea cells. distance_transform_edt returns, for every NaN cell, the index of
    the closest valid cell, which is then copied in.
    """
    from scipy.ndimage import distance_transform_edt
    bad = ~np.isfinite(a)
    if not bad.any() or bad.all():
        return a
    idx = distance_transform_edt(bad, return_distances=False, return_indices=True)
    return a[tuple(idx)]


def fetch_env(args, grid: Grid, sources: dict, src_dir, warnings: list):
    """Get the seafloor environmental layers, resampled onto the grid: returns {var name: array}.

    With ``--env-source biooracle`` each variable is requested from the Bio-ORACLE ERDDAP server as
    CSV (one row per grid point: time, lat, lon, value) and rebuilt into a 2-D lon/lat array.
    Otherwise ``--env-source`` is a folder containing one GeoTIFF per variable (``<var>.tif``).
    """
    from rasterio.transform import from_origin
    out = {}
    src = args.env_source
    if src.lower() == "none" or not args.env_list:
        return out
    if src.lower() == "biooracle":
        minx, miny, maxx, maxy = grid.bounds_wgs84(margin_deg=ERDDAP_FETCH_MARGIN_DEG)
        sources["environment"] = {}
        # stay inside the dataset's coordinate range (0.05 deg cell centres -89.975..89.975, -179.975..179.975)
        minx, maxx = max(minx, -BIOORACLE_MAX_LON), min(maxx, BIOORACLE_MAX_LON)
        miny, maxy = max(miny, -BIOORACLE_MAX_LAT), min(maxy, BIOORACLE_MAX_LAT)
        for v in args.env_list:
            ds, var = BIOORACLE[v]
            # ERDDAP griddap query: variable[time][latitude][longitude], each as (start):stride:(stop).
            # "(last)" = the latest time step = the 2010-2019 decade of the baseline.
            nd, st = ERDDAP_COORD_DECIMALS, ERDDAP_STRIDE
            sel = (f"{var}[{ERDDAP_TIME}][({miny:.{nd}f}):{st}:({maxy:.{nd}f})]"
                   f"[({minx:.{nd}f}):{st}:({maxx:.{nd}f})]")
            url = f"{args.erddap_url}/{ds}.csv?{urllib.parse.quote(sel, safe=ERDDAP_QUERY_SAFE)}"
            LOG.info("fetching Bio-ORACLE %s: %s", v, url)
            text = http_get(url, args.timeout).decode("utf-8")
            rows = list(csv.reader(io.StringIO(text)))[ERDDAP_CSV_HEADER_ROWS:]
            if not rows:
                raise NotFoundError(f"Bio-ORACLE returned no data for {v}")
            lat = np.array([float(r[1]) for r in rows])
            lon = np.array([float(r[2]) for r in rows])
            val = np.array([float(r[3]) if r[3] not in ("", "NaN") else np.nan for r in rows])
            # Rebuild the 2-D array from the point list: the unique latitudes/longitudes are the row/column
            # centres. Latitudes are flipped so that row 0 is the northernmost row (raster convention).
            ulat, ulon = np.unique(lat), np.unique(lon)
            dy = float(np.median(np.diff(ulat))) if len(ulat) > 1 else BIOORACLE_RES_DEG
            dx = float(np.median(np.diff(ulon))) if len(ulon) > 1 else BIOORACLE_RES_DEG
            a = np.full((len(ulat), len(ulon)), np.nan)
            a[len(ulat) - 1 - np.searchsorted(ulat, lat), np.searchsorted(ulon, lon)] = val
            # transform origin = top-left corner = half a cell west/north of the first cell centre
            tr = from_origin(ulon[0] - dx / 2, ulat[-1] + dy / 2, dx, dy)
            if np.isnan(a).all():
                warnings.append(f"Bio-ORACLE {v}: all values missing in AOI; variable dropped")
                LOG.warning(warnings[-1])
                continue
            if src_dir:
                write_geotiff(src_dir / ENV_LAYER_FILE.format(v), a, tr, WGS84, desc=v)
            sources["environment"][v] = {"source": BIOORACLE_SOURCE_LABEL, "dataset": ds, "variable": var,
                                         "url": url, "licence": DATA_LICENCE}
            out[v] = warp_to_grid(fill_nearest(a), tr, _crs(WGS84), grid, "bilinear")
        return out
    d = Path(src)
    if not d.is_dir():
        raise NotFoundError(f"environment folder not found: {d}")
    sources["environment"] = {}
    for v in args.env_list:
        p = d / ENV_LAYER_FILE.format(v)
        if not p.exists():
            raise NotFoundError(f"environment layer not found: {p}")
        a, tr, crs = read_raster(str(p))
        out[v] = warp_to_grid(fill_nearest(a), tr, crs, grid, "bilinear")
        sources["environment"][v] = {"source": LOCAL_SOURCE_LABEL, "path": str(p)}
    return out


def _crs(text):
    from rasterio.crs import CRS
    return CRS.from_user_input(text)


# --------------------------------------------------------------------------
# Terrain
#
# All functions take ``z`` = elevation in metres on the analysis grid (NaN = land / no data) and
# ``res`` = cell size in metres, and return an array of the same shape. They work on whole arrays
# at once (no Python loops over cells), which keeps a 3-million-cell grid fast.
# --------------------------------------------------------------------------
def _neighbours(z):
    """Return the 3x3 neighbourhood (a..i) of every cell, as 9 arrays named like this::

        a b c        (north is up: a, b, c are the row above)
        d e f        e = the cell itself
        g h i

    A missing (NaN / off-grid) neighbour is extrapolated linearly from the opposite
    neighbour (2*centre - opposite), which is exact on a planar surface; if both are
    missing it takes the centre value. This avoids flattening slopes along coasts.
    """
    # pad by one NaN cell so that shifting the array by one row/column stays in bounds;
    # raw[k] is then "the value of neighbour k" for every cell at once
    zp = np.pad(z, 1, constant_values=np.nan)
    h, w = z.shape
    offs = dict(zip("abcdefghi", [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 0), (0, 1),
                                  (1, -1), (1, 0), (1, 1)]))
    raw = {k: zp[1 + dr:1 + dr + h, 1 + dc:1 + dc + w] for k, (dr, dc) in offs.items()}
    opposite = dict(zip("abcdefghi", "ihgfedcba"))
    nb = {}
    for k in "bdfh":                       # edge neighbours
        ext = 2 * z - raw[opposite[k]]
        nb[k] = np.where(np.isnan(raw[k]), np.where(np.isnan(ext), z, ext), raw[k])
    nb["e"] = z
    for k, (p, q) in {"a": ("b", "d"), "c": ("b", "f"), "g": ("d", "h"), "i": ("f", "h")}.items():
        ext = 2 * z - raw[opposite[k]]
        plane = nb[p] + nb[q] - z          # corner on the plane through the edge neighbours
        nb[k] = np.where(np.isnan(raw[k]), np.where(np.isnan(ext), plane, ext), raw[k])
    return nb


def gradient_horn(z, res):
    """Horn (1981) gradient. Rows run north -> south. Returns (dz/dx east, dz/dy north).

    Horn's method is the standard GIS slope formula: a weighted difference across the 3x3 window
    (weights 1-2-1, the centre row/column counted twice), which is less noisy than a plain
    difference between two neighbours. The result is a dimensionless rise per metre.
    """
    n = _neighbours(z)
    dzdx = ((n["c"] + 2 * n["f"] + n["i"]) - (n["a"] + 2 * n["d"] + n["g"])) / (8 * res)
    dzdy = ((n["a"] + 2 * n["b"] + n["c"]) - (n["g"] + 2 * n["h"] + n["i"])) / (8 * res)
    return dzdx, dzdy


def slope_deg(z, res):
    """Slope in degrees: angle of the steepest gradient (0 = flat, 90 = vertical)."""
    gx, gy = gradient_horn(z, res)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def box_sum(a, size):
    """Sum over a size x size window (zero outside the array).

    uniform_filter computes the window *mean* very fast; multiplying by the window area turns it
    into a sum. Used for counting: box_sum(mask, 9) = number of True cells in each 9x9 window.
    """
    from scipy.ndimage import uniform_filter
    return uniform_filter(a.astype("float64"), size=size, mode="constant", cval=0.0) * (size * size)


def vrm(z, res, size):
    """Vector ruggedness measure (Sappington et al. 2007), 0 = flat, 1 = maximally rugged.

    Idea: give every cell an arrow of length 1 pointing straight out of the seabed surface (the
    surface normal). Add up the arrows of all cells in a ``size`` x ``size`` window. On a smooth surface,
    flat or evenly sloping, all arrows point the same way and the sum has length = number of cells.
    On rugged seabed they point in different directions and partly cancel out.
    VRM = 1 - |sum| / number of cells. Unlike slope, a steep but smooth slope has VRM ~ 0.
    """
    gx, gy = gradient_horn(z, res)
    # unit surface normal = (-dz/dx, -dz/dy, 1) / its length
    norm = np.sqrt(gx ** 2 + gy ** 2 + 1)
    valid = np.isfinite(z)
    comps = [np.where(valid, c / norm, 0.0) for c in (-gx, -gy, np.ones_like(gx))]
    sums = [box_sum(c, size) for c in comps]          # summed x, y, z components per window
    cnt = box_sum(valid, size)                        # number of sea cells per window
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.sqrt(sums[0] ** 2 + sums[1] ** 2 + sums[2] ** 2) / cnt
    out = 1 - r
    out[~valid] = np.nan
    return np.clip(out, 0, 1)


def annulus(r_in, r_out):
    """Ring-shaped kernel (radii in cells): 1 for cells with r_in <= distance <= r_out, else 0.

    For example annulus(1, 5) is an 11x11 array; the centre cell is always excluded.
    """
    r = int(math.ceil(r_out))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    d = np.hypot(yy, xx)
    k = ((d >= r_in) & (d <= r_out)).astype("float64")
    if r_in > 0:
        k[r, r] = 0.0
    return k


def bpi(z, res, r_in_m, r_out_m):
    """Bathymetric position index: elevation minus mean elevation in an annulus (m).

    Positive BPI = the cell is higher than its surroundings (crest, bank, ridge); negative = lower
    (trough, channel, depression); ~0 = flat or a constant slope. The annulus radii set the scale:
    a fine BPI (e.g. 200-1000 m) finds small mounds, a broad BPI (e.g. 1-5 km) finds banks and basins.
    """
    from scipy.signal import fftconvolve
    r_in, r_out = r_in_m / res, max(r_out_m / res, 1.0)   # metres -> cells
    k = annulus(r_in, r_out)
    valid = np.isfinite(z)
    zf = np.where(valid, z, 0.0)
    # NaN-aware mean over the ring: (sum of elevations of sea cells in the ring) / (number of sea cells
    # in the ring). Both sums are convolutions with the ring kernel; FFT convolution is fast even for
    # large rings (a 25-cell radius is a 51x51 kernel).
    s = fftconvolve(zf, k, mode="same")
    c = fftconvolve(valid.astype("float64"), k, mode="same")
    with np.errstate(invalid="ignore", divide="ignore"):
        m = s / c
    m[c < BPI_MIN_RING_CELLS] = np.nan                                     # no sea cell in the ring (FFT round-off < 0.5)
    out = z - m
    out[~valid] = np.nan
    return out


def standardise(a, mask):
    """z-score: (a - mean) / SD, with mean and SD taken over the ``mask`` cells (the AOI's sea cells).

    BPI in metres depends on the area (a 10 m mound matters on a flat shelf, not in a canyon). In SD
    units the landform thresholds mean the same everywhere: '1 SD above the surroundings'.
    """
    v = a[mask & np.isfinite(a)]
    if v.size < 2 or np.std(v) == 0:
        return np.zeros_like(a)
    return (a - v.mean()) / v.std()


def landform_classes(bpi_f_z, bpi_b_z, slope, t, slope_t):
    """Simplified benthic terrain classification (after Lundblad et al. 2006 / Weiss 2001).

    Inputs: standardised fine and broad BPI (SD units), slope (deg), BPI threshold ``t`` and slope
    threshold ``slope_t``. Rules in order of priority (highest first):

    1. broad BPI <= -t  -> 1 Broad depression   (e.g. a basin or trough)
    2. broad BPI >= +t  -> 2 Broad crest / high (e.g. a bank or ridge)
    3. fine BPI  <= -t  -> 4 Local depression   (small hollow or channel)
    4. fine BPI  >= +t  -> 5 Local crest        (small mound or reef top)
    5. slope >= slope_t -> 3 Slope
    6. otherwise        -> 6 Flat

    The code applies the rules from lowest to highest priority, so each later assignment
    overwrites the earlier ones.
    """
    out = np.full(slope.shape, LF_FLAT, dtype=CLASS_DTYPE)
    out[slope >= slope_t] = LF_SLOPE
    out[bpi_f_z >= t] = LF_LOCAL_CREST
    out[bpi_f_z <= -t] = LF_LOCAL_DEPRESSION
    out[bpi_b_z >= t] = LF_BROAD_CREST
    out[bpi_b_z <= -t] = LF_BROAD_DEPRESSION
    return out


def depth_zones(depth, breaks):
    """Classify depth (m, positive down) into bands: breaks [30, 80] -> 1 '0-30 m', 2 '30-80 m', 3 '>80 m'.

    np.digitize returns the index of the band each depth falls into; a depth equal to a break
    goes into the deeper band.
    """
    edges = [0.0] + list(breaks)
    codes = np.digitize(depth, breaks, right=False).astype(CLASS_DTYPE) + 1
    labels = {}
    for i in range(len(edges)):
        lo = edges[i]
        labels[i + 1] = f"{lo:g}-{edges[i + 1]:g} m" if i + 1 < len(edges) else f">{lo:g} m"
    return codes, labels


# --------------------------------------------------------------------------
# k-means (numpy, deterministic)
#
# k-means groups cells with similar conditions: every cell is a point whose coordinates are its
# (standardised) depth, slope, ruggedness, BPI and environmental values, and the algorithm finds
# k cluster centres so that each cell is close to its centre. Implemented here in plain numpy (instead
# of scikit-learn) to keep the Docker image small; a fixed seed makes runs reproducible.
# --------------------------------------------------------------------------
def _sqdist(X, C):
    """Squared Euclidean distance between every row of X (points) and every row of C (centres).

    Uses |x - c|^2 = |x|^2 - 2 x.c + |c|^2, which numpy evaluates as one matrix product.
    Result shape: (number of points, number of centres).
    """
    return (X ** 2).sum(1)[:, None] - 2 * X @ C.T + (C ** 2).sum(1)[None, :]


def kmeans(X, k, seed=DEFAULT_SEED, iters=KMEANS_MAX_ITER, fit_max=KMEANS_FIT_MAX):
    """Cluster the rows of X into k groups. Returns (label per row 0..k-1, centres array k x features).

    For speed the centres are fitted on at most ``fit_max`` randomly sampled rows; then every row
    is assigned to its nearest centre (in chunks of 100,000 to limit memory).
    """
    rng = np.random.default_rng(seed)
    n = X.shape[0]
    if n < k:
        raise InputError(f"k-means: only {n} valid cells for {k} clusters")
    fit = X[rng.choice(n, fit_max, replace=False)] if n > fit_max else X
    # k-means++ initialisation: the first centre is a random point; each next centre is drawn with
    # probability proportional to the squared distance to the nearest existing centre, so the
    # starting centres are spread out (gives better and more stable clusters than random starts)
    C = [fit[rng.integers(len(fit))]]
    d2 = _sqdist(fit, np.array(C))[:, 0]
    for _ in range(1, k):
        p = np.maximum(d2, 0)
        p = p / p.sum() if p.sum() > 0 else np.full(len(fit), 1 / len(fit))
        C.append(fit[rng.choice(len(fit), p=p)])
        d2 = np.minimum(d2, _sqdist(fit, np.array(C[-1:]))[:, 0])
    C = np.array(C)
    # Lloyd iterations: assign every point to its nearest centre, move each centre to the mean of
    # its points; stop when the centres no longer move (or after `iters` rounds)
    for _ in range(iters):
        lab = np.argmin(_sqdist(fit, C), axis=1)
        newC = np.array([fit[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
        if np.allclose(newC, C, atol=KMEANS_TOL):
            break
        C = newC
    lab = np.concatenate([np.argmin(_sqdist(X[i:i + KMEANS_CHUNK], C), axis=1)
                          for i in range(0, n, KMEANS_CHUNK)])
    return lab, C


# --------------------------------------------------------------------------
# Diversity
#
# Habitat diversity uses the same indices as species diversity, with "habitat class" in place of
# "species" and "number of cells" in place of "number of individuals". With p_i = share of class i:
#   richness S        = number of classes present
#   Shannon H'        = -sum(p_i * ln p_i)   (0 = one class; higher = more classes and more even)
#   Gini-Simpson D    = 1 - sum(p_i^2)       (probability that two random cells differ in class)
#   inverse Simpson   = 1 / sum(p_i^2)
#   Pielou evenness J = H' / ln S            (1 = all classes equally common)
#   effective number  = exp(H')              (number of equally common classes giving the same H')
# --------------------------------------------------------------------------
def _log(x):
    """Logarithm in SHANNON_LOG_BASE (natural log by default), for numpy arrays and plain numbers."""
    ln = np.log(x) if isinstance(x, np.ndarray) else math.log(x)
    return ln if SHANNON_LOG_BASE == math.e else ln / math.log(SHANNON_LOG_BASE)


def _effective_number(h):
    """Effective number of classes for Shannon entropy ``h``: SHANNON_LOG_BASE ** h (exp(h) for base e)."""
    return math.exp(h) if SHANNON_LOG_BASE == math.e else SHANNON_LOG_BASE ** h


def diversity_from_counts(counts):
    """Diversity indices from a list of class counts (e.g. [120, 30, 50] cells). Zero counts are ignored."""
    counts = np.asarray([c for c in counts if c > 0], dtype="float64")
    n = counts.sum()
    s = int(len(counts))
    if n == 0:
        return {"richness": 0, "shannon": None, "simpson": None, "inverse_simpson": None,
                "evenness": None, "effective_number": None}
    p = counts / n
    H = float(-(p * _log(p)).sum())
    sp = float((p ** 2).sum())
    return {"richness": s, "shannon": H, "simpson": 1 - sp, "inverse_simpson": 1 / sp,
            "evenness": H / _log(s) if s > 1 else None, "effective_number": _effective_number(H)}


def window_diversity(classes, valid, size, min_valid):
    """Moving-window richness, Shannon, Gini-Simpson and Pielou evenness rasters.

    For every cell, the indices are computed from the classes in the ``size`` x ``size`` window
    centred on it. Instead of looping over cells, it loops over *classes*: for each class one box
    filter counts how many cells of that class lie in every window, and the Shannon/Simpson sums
    are built up class by class. Cells whose window has fewer than ``min_valid`` (fraction) classified
    cells, and cells that are not classified themselves, get NaN.
    """
    n = box_sum(valid, size)                  # classified cells per window
    codes = np.unique(classes[valid])
    H = np.zeros(classes.shape)               # Shannon, summed over classes
    sp = np.zeros(classes.shape)              # sum of p^2 (Simpson)
    S = np.zeros(classes.shape)               # richness
    with np.errstate(invalid="ignore", divide="ignore"):
        for c in codes:
            # np.rint: box_sum works in floating point, so round the counts back to integers
            cnt = np.rint(box_sum(valid & (classes == c), size))
            p = np.where(n > 0, cnt / n, 0)
            H -= np.where(p > 0, p * _log(p), 0)
            sp += p ** 2
            S += cnt > 0
        E = np.where(S > 1, H / _log(np.maximum(S, 2)), np.nan)
    ok = valid & (n >= min_valid * size * size - WINDOW_COUNT_TOL)
    # clip tiny negative rounding residues (-1e-16) so they do not show as -0.0
    res = {"richness": S, "shannon": np.maximum(H, 0.0), "simpson": np.clip(1 - sp, 0.0, 1.0), "evenness": E}
    for k in res:
        res[k] = np.where(ok, res[k], np.nan)
    return res


# --------------------------------------------------------------------------
# Output helpers
# --------------------------------------------------------------------------
def write_geotiff(path, arr, transform, crs, desc=None, nodata=NODATA_F, dtype=FLOAT_DTYPE):
    """Write one band as a plain compressed GeoTIFF (used for the raw inputs in sources/); NaN -> nodata."""
    import rasterio
    a = np.where(np.isfinite(arr), arr, nodata).astype(dtype)
    with rasterio.open(path, "w", driver="GTiff", width=a.shape[1], height=a.shape[0], count=1, dtype=dtype,
                       crs=crs, transform=transform, nodata=nodata, compress="deflate") as dst:
        dst.write(a, 1)
        if desc:
            dst.set_band_description(1, desc)


def write_cog(path, bands: dict, transform, crs, nodata, dtype, resampling="nearest"):
    """Write a (multi-band) COG; bands = {description: array}.

    A Cloud-Optimised GeoTIFF is a normal GeoTIFF with internal tiles and overviews, so web maps and
    GIS can read parts of it quickly. GDAL's COG driver can only *copy* an existing file, so the
    bands are written to a temporary tiled GTiff first and then copied as COG. Each band gets its
    dict key as band description (visible in QGIS). ``resampling`` is used for the overviews:
    'nearest' for class codes, 'average' for continuous values.
    """
    import rasterio
    from rasterio.shutil import copy as rio_copy
    arrs = list(bands.values())
    h, w = arrs[0].shape
    prof = {"driver": "GTiff", "dtype": dtype, "count": len(arrs), "nodata": nodata, "width": w, "height": h,
            "crs": crs, "transform": transform, "tiled": True, "blockxsize": COG_BLOCK, "blockysize": COG_BLOCK,
            "compress": COG_COMPRESS.lower()}
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "tmp.tif")
        with rasterio.open(tmp, "w", **prof) as dst:
            for i, (d, a) in enumerate(bands.items(), start=1):
                if np.issubdtype(np.dtype(dtype), np.floating):
                    a = np.where(np.isfinite(a), a, nodata)
                dst.write(a.astype(dtype), i)
                dst.set_band_description(i, d)
        rio_copy(tmp, str(path), driver="COG", compress=COG_COMPRESS, overview_resampling=resampling)
    LOG.info("wrote %s", path)


def stats(a, mask):
    """Summary statistics of ``a`` over the ``mask`` cells (NaN ignored), as written to summary.json."""
    v = a[mask & np.isfinite(a)]
    if v.size == 0:
        return {"n": 0, "mean": None, "sd": None, "min": None, "p10": None, "median": None, "p90": None,
                "max": None}
    q = np.percentile(v, STATS_PERCENTILES)
    return {"n": int(v.size), "mean": float(v.mean()), "sd": float(v.std()), "min": float(v.min()),
            "p10": float(q[0]), "median": float(q[1]), "p90": float(q[2]), "max": float(v.max())}


def quicklook_png(path, inner_t, depth, schemes, primary, win, title):
    """Quick-look figure with up to 4 panels: bathymetry, landform classes, primary classes and
    moving-window Shannon. Class legends show the 12 largest classes; grey = no data / land."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.patches import Patch

    h, w = depth.shape
    ext = (inner_t.c, inner_t.c + w * inner_t.a, inner_t.f + h * inner_t.e, inner_t.f)
    panels = [("depth", None)]
    if "landform" in schemes:
        panels.append(("landform", schemes["landform"]))
    if primary in schemes and primary != "landform":
        panels.append((primary, schemes[primary]))
    panels.append(("window_shannon", None))
    fig, axes = plt.subplots(1, len(panels), figsize=(QL_PANEL_SIZE_IN[0] * len(panels), QL_PANEL_SIZE_IN[1]),
                             squeeze=False)
    cmap20 = plt.get_cmap(QL_CLASS_CMAP)
    for ax, (name, sch) in zip(axes[0], panels):
        ax.set_facecolor(QL_NODATA_COLOUR)
        if name == "depth":
            im = ax.imshow(depth, extent=ext, cmap=QL_DEPTH_CMAP, interpolation="nearest")
            fig.colorbar(im, ax=ax, shrink=0.7, label="depth (m)")
            ax.set_title("Bathymetry")
        elif name == "window_shannon":
            im = ax.imshow(win["shannon"], extent=ext, cmap=QL_DIVERSITY_CMAP, interpolation="nearest")
            fig.colorbar(im, ax=ax, shrink=0.7, label="Shannon H'")
            ax.set_title(f"Moving-window Shannon ({primary})")
        else:
            arr, labels = sch["array"], sch["labels"]
            codes = sorted(labels)
            ncol = max(codes) if codes else 1
            cols = [cmap20(i % QL_CLASS_COLOURS) for i in range(ncol)]
            cm = ListedColormap(cols)
            norm = BoundaryNorm(np.arange(ncol + 1) + 0.5, ncol)
            ax.imshow(np.ma.masked_equal(arr, 0), extent=ext, cmap=cm, norm=norm, interpolation="nearest")
            counts = {c: int((arr == c).sum()) for c in codes}
            top = sorted(codes, key=lambda c: -counts[c])[:QL_LEGEND_MAX_CLASSES]
            ax.legend(handles=[Patch(color=cols[c - 1], label=str(labels[c])[:QL_LEGEND_LABEL_CHARS])
                               for c in top],
                      loc="upper center", bbox_to_anchor=(0.5, -0.06), fontsize=QL_LEGEND_FONTSIZE, ncol=2,
                      frameon=False)
            ax.set_title(f"{name} classes ({len(codes)})")
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(title, fontsize=QL_TITLE_FONTSIZE)
    fig.tight_layout()
    fig.savefig(path, dpi=QL_DPI)
    plt.close(fig)
    LOG.info("wrote %s", path)


def _r(x, nd=JSON_DECIMALS):
    """Round for JSON output (keeps None as None)."""
    return None if x is None else round(float(x), nd)


# --------------------------------------------------------------------------
# Main workflow
# --------------------------------------------------------------------------
def run(args) -> dict:
    """Run the whole analysis for parsed ``args`` and write all outputs. Returns the summary dict.

    The steps are marked with ``# ---- <step> ----`` comments below. Arrays up to the "outputs"
    step cover the *padded* grid; ``grid.inner(...)`` crops them to the AOI extent.
    """
    t0 = time.time()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    src_dir = None
    if args.save_sources:
        src_dir = out_dir / SOURCES_DIR
        src_dir.mkdir(exist_ok=True)
    warnings: list = []
    sources: dict = {}

    # ---- AOI and grid -----------------------------------------------------
    # Padding = the farthest any calculation looks from a cell: the outer BPI radius plus one
    # moving window. With it, AOI cells at the edge see real seabed instead of the array edge.
    aoi = resolve_aoi(args.aoi)
    pad_m = max(args.bpi_broad_m[1], args.bpi_fine_m[1]) + args.window * args.resolution
    grid = make_grid(aoi, args.crs, args.resolution, pad_m, args.max_cells)
    LOG.info("AOI %s %s -> grid %s %dx%d (%d pad) at %g m", aoi.label,
             tuple(round(x, LOG_COORD_DECIMALS) for x in aoi.bounds),
             grid.crs.to_string(), grid.width, grid.height, grid.pad, grid.res)

    # ---- bathymetry -------------------------------------------------------
    elev_src, tr_src, crs_src = fetch_bathymetry(args, grid, sources, src_dir)
    if np.isnan(elev_src).all():
        raise NotFoundError("bathymetry has no valid values in the AOI")
    # Choose the resampling: if the grid cells are much larger than the source cells, average all
    # source cells inside each grid cell; otherwise interpolate bilinearly.
    lat_c = (aoi.bounds[1] + aoi.bounds[3]) / 2
    sres = src_res_m(tr_src, crs_src, lat_c)
    method = "average" if args.resolution >= AVERAGE_RESAMPLING_FACTOR * sres else "bilinear"
    LOG.info("bathymetry source %dx%d (~%.0f m cells) -> resampling '%s'", elev_src.shape[1], elev_src.shape[0],
             sres, method)
    elev = warp_to_grid(elev_src, tr_src, crs_src, grid, method)
    # sea = has data and is below sea level (deeper than --min-depth). EMODnet also has land
    # elevations (> 0), so land is removed here. From now on land is NaN in `elev`.
    sea = np.isfinite(elev) & (elev < -args.min_depth)
    elev = np.where(sea, elev, np.nan)

    # AOI mask on the padded grid: True for cells whose centre lies inside the AOI. A bbox is drawn
    # as a polygon with extra vertices (segmentize), because its straight lon/lat edges become
    # curves in the projected grid.
    from rasterio.features import geometry_mask
    if aoi.kind == "polygon":
        from pyproj import Transformer
        from shapely.ops import transform as stransform
        g = stransform(Transformer.from_crs(WGS84, grid.crs, always_xy=True).transform, aoi.geometry)
        in_aoi = ~geometry_mask([g], out_shape=grid.shape, transform=grid.transform, all_touched=False)
    else:
        from pyproj import Transformer
        from shapely.geometry import box
        from shapely.ops import transform as stransform
        g = stransform(Transformer.from_crs(WGS84, grid.crs, always_xy=True).transform,
                       box(*aoi.bounds).segmentize(AOI_SEGMENT_DEG))
        in_aoi = ~geometry_mask([g], out_shape=grid.shape, transform=grid.transform, all_touched=False)
    core = np.zeros(grid.shape, bool)            # the grid without its padding ring
    p = grid.pad
    core[p:grid.height - p, p:grid.width - p] = True
    in_aoi &= core
    # `valid` (sea AND inside the AOI) is the set of cells all statistics and classes refer to.
    # Terrain is still computed on all sea cells of the padded grid, so edge cells get full neighbourhoods.
    valid = sea & in_aoi
    if valid.sum() == 0:
        raise NotFoundError("no sea cells in the AOI (all land or outside the bathymetry coverage)")
    LOG.info("valid sea cells in AOI: %d (%.1f km2)", valid.sum(), valid.sum() * grid.res ** 2 / M2_PER_KM2)

    # ---- terrain ----------------------------------------------------------
    depth = -elev
    slope = slope_deg(elev, grid.res)
    rug = vrm(elev, grid.res, args.vrm_window)
    bpi_f = bpi(elev, grid.res, *args.bpi_fine_m)
    bpi_b = bpi(elev, grid.res, *args.bpi_broad_m)
    bpi_fz = standardise(bpi_f, valid)           # z-scores relative to this AOI (used by landforms, k-means)
    bpi_bz = standardise(bpi_b, valid)
    for name, a in (("slope", slope), ("vrm", rug), ("bpi_fine", bpi_f), ("bpi_broad", bpi_b)):
        a[~sea] = np.nan

    # ---- habitats / environment ------------------------------------------
    # EUSeaMap is only downloaded if a scheme needs it (it is the slowest download)
    need_eusm = any(s in args.scheme_list for s in ("substrate", "biozone", "eunis", "combined"))
    feats = fetch_habitats(args, grid, sources, src_dir, warnings) if need_eusm else None
    env = fetch_env(args, grid, sources, src_dir, warnings)

    # ---- class schemes ----------------------------------------------------
    # schemes[name] = {"array": uint16 class raster (0 outside `valid`), "labels": {code: label} of the
    # classes that actually occur, "note": how the scheme was made}
    schemes: dict = {}

    def add(name, arr, labels, note):
        arr = np.where(valid, arr, NODATA_CLASS).astype(CLASS_DTYPE)
        present = {c: l for c, l in labels.items() if np.any(arr == c)}
        schemes[name] = {"array": arr, "labels": present, "note": note}

    lf = landform_classes(bpi_fz, bpi_bz, slope, args.bpi_threshold, args.slope_threshold)
    dz, dz_labels = depth_zones(depth, args.depth_break_list)
    if "landform" in args.scheme_list or "combined" in args.scheme_list:
        add("landform", lf, LANDFORMS, "benthic terrain landform from standardised fine/broad BPI and slope")
    if "depth_zone" in args.scheme_list or "combined" in args.scheme_list:
        add("depth_zone", dz, dz_labels, f"depth bands with breaks {args.depth_break_list} m")
    # EUSeaMap schemes: rasterise one polygon attribute per scheme. substrate and biozone are also
    # needed (as parts) when only 'combined' was requested.
    eusm = {}
    if feats:
        for s, attr in EUSM_SCHEMES.items():
            if s in args.scheme_list or (s in ("substrate", "biozone") and "combined" in args.scheme_list):
                arr, labels = rasterize_attr(feats, attr, grid)
                arr = np.where(valid, arr, 0)
                if not labels or not np.any(arr):
                    warnings.append(f"EUSeaMap attribute '{attr}' empty in AOI; scheme '{s}' skipped")
                    LOG.warning(warnings[-1])
                    continue
                eusm[s] = (arr, labels)
                add(s, arr, labels, f"EUSeaMap attribute '{attr}'")
                unc = valid & (arr == 0)
                if unc.any():
                    warnings.append(f"{s}: {unc.sum()} valid sea cells without an EUSeaMap value (no polygon or "
                                    f"placeholder such as 'Na'/'Seabed') "
                                    f"({100 * unc.mean() / max(valid.mean(), SHARE_EPS):.1f}% of AOI); "
                                    f"left unclassified")
    else:
        for s in ("substrate", "biozone", "eunis"):
            if s in args.scheme_list:
                warnings.append(f"scheme '{s}' needs EUSeaMap habitats (--habitats) and was skipped")
                LOG.warning(warnings[-1])

    # Combined scheme = every combination of zone x substrate x landform that occurs in the AOI,
    # e.g. "Deep circalittoral | Sand | Flat". The zone is the EUSeaMap biozone if available, else the
    # depth zone; substrate is left out if EUSeaMap is not available.
    if "combined" in args.scheme_list:
        parts = []
        zone = eusm.get("biozone") or (schemes["depth_zone"]["array"], dz_labels)
        parts.append(("biozone" if "biozone" in eusm else "depth_zone", zone))
        if "substrate" in eusm:
            parts.append(("substrate", eusm["substrate"]))
        parts.append(("landform", (lf, LANDFORMS)))
        ok = valid.copy()                        # only cells classified in every part
        for _, (a, _l) in parts:
            ok &= a > 0
        # Pack the part codes into one integer per cell ("base 1000": zone*10^6 + substrate*10^3 +
        # landform; each part has fewer than 1000 classes), then number the distinct keys 1, 2, 3, ...
        keys = np.zeros(grid.shape, dtype="int64")
        for _, (a, labs) in parts:
            keys = keys * COMBINED_KEY_BASE + a.astype("int64")
        uk = np.unique(keys[ok])
        lut = {int(k): i + 1 for i, k in enumerate(uk)}
        comb = np.zeros(grid.shape, CLASS_DTYPE)
        if uk.size:
            comb[ok] = np.searchsorted(uk, keys[ok]) + 1
        labels = {}
        for k, c in lut.items():
            vals, kk = [], k
            for _, (a, labs) in reversed(parts):
                vals.append(labs.get(kk % COMBINED_KEY_BASE, "?"))
                kk //= COMBINED_KEY_BASE
            labels[c] = " | ".join(reversed(vals))
        add("combined", comb, labels, " x ".join(n for n, _ in parts))

    # k-means scheme: unsupervised classes from terrain + environment (see the k-means section above)
    kmeans_info = None
    if "kmeans" in args.scheme_list:
        # feature name -> raster; "env" in --kmeans-features expands to all environmental layers
        avail = {"depth": depth, "slope": slope, "vrm": rug, "bpi_fine": bpi_fz, "bpi_broad": bpi_bz, **env}
        names = []
        for f in parse_list(args.kmeans_features):
            if f == "env":
                names.extend(env)
            elif f in avail:
                names.append(f)
            else:
                warnings.append(f"k-means feature '{f}' not available; ignored")
                LOG.warning(warnings[-1])
        names = list(dict.fromkeys(names))       # drop duplicates, keep order
        if not names:
            raise InputError("no usable k-means features")
        # one row per valid cell, one column per feature; rows with any NaN are left out
        X = np.column_stack([avail[n][valid] for n in names])
        okrow = np.isfinite(X).all(1)
        # z-score every feature so that metres of depth and degrees of slope weigh equally
        mu, sd = X[okrow].mean(0), X[okrow].std(0)
        sd[sd == 0] = 1
        Xs = (X[okrow] - mu) / sd
        lab, C = kmeans(Xs, args.n_clusters, args.seed)
        # k-means numbers its clusters arbitrarily; renumber them by mean depth (or the first feature),
        # so K1 is always the shallowest and the codes are comparable between runs
        order_f = names.index("depth") if "depth" in names else 0
        centres = C * sd + mu
        order = np.argsort(centres[:, order_f])
        rank = np.empty_like(order)
        rank[order] = np.arange(len(order))
        # write the labels back into a raster: idx = flat positions of the cells that were clustered
        km = np.zeros(grid.shape, CLASS_DTYPE)
        idx = np.flatnonzero(valid)[okrow]
        km.flat[idx] = rank[lab] + 1
        labels = {}
        for j in range(args.n_clusters):
            c = centres[order[j]]
            labels[j + 1] = f"K{j + 1}: " + ", ".join(f"{n}={c[i]:.3g}"
                                                      for i, n in enumerate(names[:KMEANS_LABEL_FEATURES]))
        add("kmeans", km, labels, f"k-means (k={args.n_clusters}, seed {args.seed}) on standardised {names}")
        kmeans_info = {"features": names, "k": args.n_clusters, "seed": args.seed,
                       "centres": [{"code": j + 1, **{n: _r(centres[order[j]][i], 5) for i, n in enumerate(names)}}
                                   for j in range(args.n_clusters)]}

    # keep only requested schemes (helpers computed for 'combined' are dropped if not requested)
    schemes = {k: v for k, v in schemes.items() if k in args.scheme_list}
    if args.primary_scheme not in schemes:
        raise NotFoundError(f"primary scheme '{args.primary_scheme}' could not be computed (missing input data)")

    # ---- diversity --------------------------------------------------------
    # Whole-AOI diversity per scheme: count the cells of each class, turn the counts into indices,
    # and keep a class table (also written to classes.csv). On an equal-area grid every cell has the
    # same area, so cell counts are proportional to areas.
    cell_km2 = grid.res ** 2 / M2_PER_KM2
    vin = grid.inner(valid)
    diversity, class_rows = {}, []
    for name, sch in schemes.items():
        arr = grid.inner(sch["array"])
        codes, counts = np.unique(arr[arr > 0], return_counts=True)
        d = diversity_from_counts(counts)
        n_cls = int(counts.sum())
        d = {k: _r(v) if isinstance(v, float) else v for k, v in d.items()}
        d["classified_cells"] = n_cls
        d["classified_area_km2"] = _r(n_cls * cell_km2, AREA_DECIMALS)
        d["classified_fraction"] = _r(n_cls / max(int(vin.sum()), 1), FRACTION_DECIMALS)
        d["note"] = sch["note"]
        d["classes"] = []
        for c, n in zip(codes.tolist(), counts.tolist()):
            row = {"code": int(c), "label": sch["labels"].get(int(c), "?"), "n_cells": int(n),
                   "area_km2": _r(n * cell_km2, AREA_DECIMALS), "proportion": _r(n / n_cls)}
            d["classes"].append(row)
            class_rows.append({"scheme": name, **row})
        diversity[name] = d
        LOG.info("%-10s richness %3d  Shannon %s  Simpson %s", name, d["richness"], d["shannon"], d["simpson"])

    # Moving-window diversity for the primary scheme, computed on the padded grid and then cropped
    prim = schemes[args.primary_scheme]
    win = window_diversity(prim["array"], prim["array"] > 0, args.window, args.window_min_valid)
    win = {k: grid.inner(v) for k, v in win.items()}
    vmask = np.isfinite(win["shannon"])
    window_summary = {
        "scheme": args.primary_scheme, "window_cells": args.window, "window_m": args.window * grid.res,
        "min_valid_fraction": args.window_min_valid,
        **{k: {m: _r(x) if isinstance(x, float) else x for m, x in stats(v, vmask).items()}
           for k, v in win.items()},
    }

    # ---- outputs ----------------------------------------------------------
    # All rasters are cropped to the AOI extent (grid.inner) and use the matching transform `it`.
    # Cells outside `valid` (land, outside the AOI) are written as nodata.
    it = grid.inner_transform()
    outputs = {}                                 # output kind -> file name, recorded in summary.json
    terr = {"depth_m": depth, "slope_deg": slope, "vrm": rug, "bpi_fine_m": bpi_f, "bpi_broad_m": bpi_b,
            "bpi_fine_z": bpi_fz, "bpi_broad_z": bpi_bz}
    terr_in = {k: np.where(vin, grid.inner(v), np.nan) for k, v in terr.items()}
    write_cog(out_dir / TERRAIN_COG, terr_in, it, grid.crs, NODATA_F, FLOAT_DTYPE, "average")
    outputs["terrain"] = TERRAIN_COG
    if env:
        write_cog(out_dir / ENVIRONMENT_COG, {k: np.where(vin, grid.inner(v), np.nan) for k, v in env.items()},
                  it, grid.crs, NODATA_F, FLOAT_DTYPE, "average")
        outputs["environment"] = ENVIRONMENT_COG
    for name, sch in schemes.items():
        f = out_dir / CLASS_COG.format(name)
        write_cog(f, {name: grid.inner(sch["array"])}, it, grid.crs, NODATA_CLASS, CLASS_DTYPE)
        outputs[f"class_{name}"] = f.name
    write_cog(out_dir / DIVERSITY_COG.format(args.primary_scheme), win, it, grid.crs, NODATA_F, FLOAT_DTYPE,
              "average")
    outputs["window_diversity"] = DIVERSITY_COG.format(args.primary_scheme)
    with open(out_dir / CLASSES_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["scheme", "code", "label", "n_cells", "area_km2", "proportion"])
        w.writeheader()
        w.writerows(class_rows)
    outputs["classes"] = CLASSES_CSV

    # summary.json: everything needed to interpret and reproduce the run (see README "Outputs")
    ib = (it.c, it.f + vin.shape[0] * it.e, it.c + vin.shape[1] * it.a, it.f)   # (minx, miny, maxx, maxy)
    result = {
        "tool": {"name": "habitat_diversity_analysis", "version": __version__,
                 "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "parameters": {
            "aoi": aoi.label, "aoi_kind": aoi.kind, "aoi_bounds_wgs84": list(aoi.bounds), "crs": args.crs,
            "resolution_m": grid.res, "bathymetry": args.bathymetry, "habitats": args.habitats,
            "habitats_required": args.habitats_required, "env_source": args.env_source, "env_vars": args.env_list, "schemes": list(schemes),
            "primary_scheme": args.primary_scheme, "window": args.window,
            "window_min_valid": args.window_min_valid, "depth_breaks_m": args.depth_break_list,
            "bpi_fine_m": args.bpi_fine_m, "bpi_broad_m": args.bpi_broad_m, "bpi_threshold": args.bpi_threshold,
            "slope_threshold_deg": args.slope_threshold, "vrm_window": args.vrm_window,
            "n_clusters": args.n_clusters, "kmeans_features": args.kmeans_features, "seed": args.seed,
            "min_depth_m": args.min_depth,
        },
        "sources": sources,
        "grid": {"crs": grid.crs.to_string(), "resolution_m": grid.res, "width": int(vin.shape[1]),
                 "height": int(vin.shape[0]), "bounds": list(ib), "cell_area_km2": cell_km2,
                 "bathymetry_resampling": method, "bathymetry_source_res_m": _r(sres, 1)},
        "area": {"aoi_cells": int(grid.inner(in_aoi).sum()), "sea_cells": int(vin.sum()),
                 "sea_area_km2": _r(vin.sum() * cell_km2, AREA_DECIMALS),
                 "land_or_nodata_fraction": _r(1 - vin.sum() / max(int(grid.inner(in_aoi).sum()), 1), 4)},
        "terrain": {k: {m: _r(x) if isinstance(x, float) else x for m, x in stats(grid.inner(v), vin).items()}
                    for k, v in terr.items() if not k.endswith("_z")},
        "environment": {k: {m: _r(x) if isinstance(x, float) else x for m, x in stats(grid.inner(v), vin).items()}
                        for k, v in env.items()},
        "diversity": diversity,
        "window_diversity": window_summary,
        "kmeans": kmeans_info,
        "warnings": warnings,
        "outputs": outputs,
    }

    if args.png:
        title = (f"Habitat diversity - {aoi.label} - {grid.res:g} m - primary '{args.primary_scheme}': "
                 f"S={diversity[args.primary_scheme]['richness']}, H'={diversity[args.primary_scheme]['shannon']}")
        quicklook_png(out_dir / QUICKLOOK_PNG, it, np.where(vin, grid.inner(depth), np.nan),
                      {k: {"array": grid.inner(v["array"]), "labels": v["labels"]} for k, v in schemes.items()},
                      args.primary_scheme, win, title)
        outputs["quicklook"] = QUICKLOOK_PNG
    if src_dir:
        outputs["sources_dir"] = SOURCES_DIR + "/"
    outputs["summary_json"] = SUMMARY_JSON
    outputs["summary_csv"] = SUMMARY_CSV
    result["runtime_s"] = round(time.time() - t0, 2)
    with open(out_dir / SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    # flat CSV: one row per scheme
    t = result["terrain"]
    with open(out_dir / SUMMARY_CSV, "w", newline="", encoding="utf-8") as fh:
        cols = ["aoi", "resolution_m", "sea_area_km2", "depth_mean", "depth_sd", "slope_mean", "vrm_mean",
                "scheme", "richness", "shannon", "simpson", "inverse_simpson", "evenness", "effective_number",
                "classified_area_km2", "classified_fraction"]
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for name, d in diversity.items():
            w.writerow({"aoi": aoi.label, "resolution_m": grid.res, "sea_area_km2": result["area"]["sea_area_km2"],
                        "depth_mean": t["depth_m"]["mean"], "depth_sd": t["depth_m"]["sd"],
                        "slope_mean": t["slope_deg"]["mean"], "vrm_mean": t["vrm"]["mean"], "scheme": name,
                        **{k: d[k] for k in cols[8:]}})
    LOG.info("done in %.1fs: %d schemes, sea area %.1f km2, %d warning(s)", result["runtime_s"], len(schemes),
             result["area"]["sea_area_km2"], len(warnings))
    return result


def main(argv=None) -> int:
    """Entry point: parse options, run, and translate exceptions into exit codes (see EXIT_*).

    Logs go to stderr, so stdout stays free; every failure ends with one clear ERROR line.
    """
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
