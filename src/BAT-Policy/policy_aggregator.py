#!/usr/bin/env python3
"""BAT-Policy: turn the outputs of the marine BATs into indicators, maps and reporting tables for policy makers.

This is the "policy aggregator" of PLAN.md (Phase 1, step 3). It does not change or re-run any BAT:
it reads what the BATs already wrote and joins it on WoRMS AphiaID (species) and EUNIS codes (habitats).

Inputs (all optional except the AOI library and the protected lists):

* ``aoi/aois.csv`` + GeoJSON files (from ``fetch_aois.py``): the areas to report on, each with a reference region.
* BAT-LIST-Species_Habitats: ``eu_protected_marine_species.csv``, ``eu_protected_marine_habitats.csv``.
* BAT-SDM_MPAEU: ``mpaeu_sdm_species.csv`` (fit points, models) and batch runs laid out as
  ``<sdm_runs>/<aoi_id>/<taxonid>/<scenario>[_<decade>]/summary.json`` (+ ``binary_cog.tif``, ``change_cog.tif``),
  as written by ``run_sdm_batch.py``.
* BAT-marine_habitat_diversity: ``<habitat_runs>/<aoi_id>/summary.json`` (+ ``class_eunis_cog.tif``).
* BAT-eDNA_PEMA ``edna_biodiversity.py`` output folders (``--edna``), each tagged with an AOI.
* BAT-temporal_trends output folders (``--trends``), each tagged with an AOI.

Outputs in ``--output-dir`` (one folder per AOI plus network-level files): see README.md.

How it works (main() -> report_aoi() for each area):

1. ``Context`` loads the AOI table, the protected lists and the SDM species list once, and builds lookups so any
   taxon can be found by S3 taxonid, by AphiaID or by name (eDNA and trends outputs use names and AphiaIDs).
2. Species: ``load_sdm_runs`` reads every ``summary.json`` of the area (and of its reference region);
   ``species_table`` turns them into one row per taxon (area now, share of the region, % change per scenario,
   future-prospects reading, confidence label); ``stack_sdm_rasters`` sums the binary maps into richness maps and
   the change maps into climate-refugia maps.
3. Habitats: ``habitat_tables`` matches the EUSeaMap EUNIS classes of the habitat diversity run to the protected
   habitat list (``habitat_match``) and to MSFD broad habitat types (``msfd_bht``); ``heterogeneity`` compares the
   site with its context box.
4. eDNA (``edna_detections``) and trends (``load_trends``) are joined to the protected list and, for eDNA, checked
   against the SDM maps at each sample point.
5. Everything is written as tables, GeoTIFFs and PNG maps, and summarised in ``brief.html`` (``brief``). Finally
   ``network_outputs`` and ``dashboard`` compare the areas.

Sections of this file (search for the "# ----" lines): small helpers, confidence labels, EUNIS / MSFD, raster
helpers, loading, species (SDM), SDM rasters, habitats, eDNA, temporal trends, maps, per-AOI report, HTML brief,
network level, CLI.

Every parameter is a CLI flag or a ``POL_*`` environment variable (CLI > env > default), so the tool runs as an
Argo/NaaVRE step. Exit codes: 0 ok, 1 other error, 2 invalid input, 3 required input not found.
"""
from __future__ import annotations

import argparse
import base64
import csv
import html
import io
import json
import logging
import math
import os
import sys
from datetime import datetime, timezone

import numpy as np

VERSION = "1.0.0"
LOG = logging.getLogger("policy_aggregator")

# Climate scenarios and periods published by MPA Europe; the SDM runs are stored in folders named <ssp>_<decade>.
SSPS = ["ssp126", "ssp245", "ssp370", "ssp460", "ssp585"]
SSP_LABEL = {"ssp126": "SSP1-2.6", "ssp245": "SSP2-4.5", "ssp370": "SSP3-7.0", "ssp460": "SSP4-6.0",
             "ssp585": "SSP5-8.5"}
DECADES = {"dec50": "2030-2050", "dec100": "2080-2100"}
# Column of eu_protected_marine_species.csv for each instrument, and how to read it:
# (short label used in the outputs, column, "bool" = True/False column or "text" = annex/category text, long name).
INSTRUMENTS = [
    ("HD", "hd_annex", "text", "Habitats Directive Annex II/IV/V"),
    ("BD", "bd_annex_i", "bool", "Birds Directive Annex I"),
    ("OSPAR", "ospar", "bool", "OSPAR List"),
    ("Barcelona", "barcelona_annex", "text", "Barcelona SPA/BD Protocol Annex II/III"),
    ("HELCOM", "helcom_category", "text", "HELCOM Red List CR/EN/VU"),
    ("EU2019/1241", "other_lists", "text", "Reg. (EU) 2019/1241 Annex I"),
]
# Loss of suitable habitat (in %) counted in the indicators "taxa losing > 30 % / > 50 %".
LOSS_THRESHOLDS = (30.0, 50.0)

# MSFD broad habitat types (Commission Decision (EU) 2017/848, Annex, Table 2) from the EUNIS 2019 zone letter and
# substrate digit (M<zone><substrate>...). Rock (1) and biogenic (2) are one BHT; deep zones only split rock/sediment.
EUNIS_ZONE = {"A": "Littoral", "B": "Infralittoral", "C": "Circalittoral", "D": "Offshore circalittoral",
              "E": "Upper bathyal", "F": "Lower bathyal", "G": "Abyssal"}
EUNIS_SUBSTRATE = {"1": "rock and biogenic reef", "2": "rock and biogenic reef", "3": "coarse sediment",
                   "4": "mixed sediment", "5": "sand", "6": "mud"}
EUNIS_DEEP_ZONES = "EFG"        # bathyal and abyssal: broad habitat types only split rock from sediment
EUNIS_ROCK_SUBSTRATES = "12"    # rock (1) and biogenic (2) substrate digits
GEOGRAPHIC_CRS = "EPSG:4326"    # lon/lat of AOI polygons and SDM grids

# Plain-language caveats (plan section 6.4). brief() shows the ones that apply to the data used for an area.
CAVEATS = {
    "sdm": "Suitable habitat is where the environment fits the species according to a model (MPA Europe). It does "
           "not show where the species lives today or how many there are.",
    "scenario": "Future values are for five climate scenarios (SSP1-2.6 to SSP5-8.5). They are not predictions. Use "
                "the range across scenarios; the scenarios do not always rank from mild to severe for a species.",
    "eusm": "Habitat maps come from a European broad-scale model (EMODnet EUSeaMap 2025, 1:200k). Local survey maps "
            "take precedence.",
    "heterogeneity": "Habitat diversity describes the variety of seafloor types, not the number of species. Compare "
                     "areas only when they were computed with the same settings.",
    "edna": "eDNA shows that DNA of a taxon was in a water sample. It does not give abundance, and not finding a "
            "taxon does not prove it is absent.",
    "trends": "Trends come from opportunistic occurrence records (OBIS/GBIF). Changes in sampling effort can look "
              "like changes in biodiversity.",
    "legal": "Protected status is taken from the official lists as transcribed in BAT-LIST-Species_Habitats. "
             "Populations and subspecies are credited to the species: read the list notes before any legal use.",
    "role": "All numbers are supporting information for assessments and plans. They are not an official assessment.",
}
# Data credits and licences printed at the bottom of every brief and of the dashboard.
LICENCE_LINES = [
    "Species distribution models: MPA Europe (OBIS, IOC-UNESCO), Principe et al. 2026, "
    "doi:10.5281/zenodo.23018410, CC BY-NC 4.0 (some species CC BY 4.0).",
    "Bathymetry and seabed habitats: EMODnet Bathymetry DTM and EMODnet Seabed Habitats EUSeaMap 2025, CC BY 4.0.",
    "Seafloor environment: Bio-ORACLE v3, Assis et al. 2024, CC BY 4.0.",
    "Natura 2000 boundaries: EEA Natura 2000 data via EMODnet Human Activities.",
    "Protected lists: Habitats and Birds Directives (EUR-Lex), OSPAR, Barcelona Convention, HELCOM; taxonomy WoRMS.",
]

# ----------------------------------------------------------------------------------------- rules and thresholds
# All the numbers that turn model output into a label. They are this tool's reading of the data (README "Rules"),
# so change them here, not in the functions below.

# SDM confidence (sdm_confidence, plan section 6.5)
CONF_MIN_RECORDS_HIGH = 100      # fitting records needed for "high"
CONF_MIN_RECORDS_LOW = 30        # fewer fitting records than this -> "low"
CONFIDENCE_LEVELS = ("high", "medium", "low")
# eDNA confidence from the mean best-hit identity (%) of a detection
EDNA_IDENTITY_HIGH = 99.0
EDNA_IDENTITY_MEDIUM = 97.0
EDNA_MIN_CLASSIFIERS_AGREE = 2   # fallback rule (no identity): classifiers that must agree for a species-level hit
# Future prospects (future_prospects): % change of suitable habitat under the worst / best scenario
PROSPECTS_POOR_PCT = -50.0       # worst <= this -> "poor"
PROSPECTS_INADEQUATE_PCT = -30.0  # worst <= this -> "inadequate"
PROSPECTS_STABLE_PCT = 5.0       # changes within +- this count as stable
CHANGE_SIGN_DECIMALS = 1         # % changes are rounded to this before taking the sign (< 0.05 % = no change)

# SDM algorithms BAT-SDM_MPAEU can read; a taxon with none of these has only an ESM model.
ENSEMBLE_MODEL = "ensemble"
READABLE_SDM_MODELS = (ENSEMBLE_MODEL, "maxent", "rf", "xgboost")
TRUE_STRINGS = {"1", "true", "yes", "on"}     # accepted spellings of a CSV boolean
# Instruments whose label keeps the annex / category text ("HD II;IV", "HELCOM CR"); the others are plain flags.
INSTRUMENTS_WITH_CATEGORY = ("HD", "Barcelona", "HELCOM")
# AOI roles reported when --aois is empty
REPORTED_ROLES = ("pilot", "compare")

# Habitat diversity: class schemes and metrics copied from the habitat BAT summary, and the schemes whose
# site / context ratio is reported.
HETEROGENEITY_SCHEMES = ("combined", "eunis", "substrate", "landform", "biozone", "depth_zone", "kmeans")
HETEROGENEITY_METRICS = ("richness", "shannon", "simpson", "effective_number", "evenness", "classified_fraction")
CONTEXT_RATIO_SCHEMES = ("combined", "eunis")
# Temporal trends: whole-assemblage metrics shown in the brief
TREND_METRICS = ("n_species", "richness_rarefied", "shannon", "n_records")

# ----------------------------------------------------------------------------------------- BAT input files
SUMMARY_JSON = "summary.json"                 # every BAT run folder
AOI_INDEX_CSV = "aois.csv"                    # fetch_aois.py
SDM_BINARY_MAP = "binary_cog.tif"             # BAT-SDM_MPAEU, per run
SDM_CHANGE_MAP = "change_cog.tif"             # BAT-SDM_MPAEU, per future run
HABITAT_EUNIS_MAP = "class_eunis_cog.tif"     # BAT-marine_habitat_diversity
HABITAT_SHANNON_BAND = 2                      # band of diversity_<scheme>_cog.tif with moving-window Shannon H'
EDNA_PROTECTED_TSV = os.path.join("detection", "protected_species_detected.tsv")
EDNA_SPECIES_TSV = os.path.join("detection", "species_detections.tsv")
EDNA_POINTS_CSV = os.path.join("occurrence", "sdm_presence_points.csv")
TRENDS_SPECIES_CSV = "species_trends.csv"
TRENDS_CSV = "trends.csv"
HABITAT_DIVERSITY_MAP = "diversity_{scheme}_cog.tif"   # BAT-marine_habitat_diversity, per class scheme
DEFAULT_PRIMARY_SCHEME = "combined"           # used when the habitat summary does not name its primary scheme
# Default input locations, relative to this script: the sibling BATs in the repository, else the copies in data/
LISTS_BAT_DIR = os.path.join("..", "BAT-LIST-Species_Habitats")
SDM_BAT_DATA_DIR = os.path.join("..", "BAT-SDM_MPAEU", "data")
BUNDLED_DATA_DIR = "data"
PROTECTED_SPECIES_CSV = "eu_protected_marine_species.csv"
PROTECTED_HABITATS_CSV = "eu_protected_marine_habitats.csv"
SDM_SPECIES_CSV = "mpaeu_sdm_species.csv"
DEFAULT_AOI_DIR = "aoi"                                        # POL_AOI_DIR
DEFAULT_SDM_RUNS = os.path.join("pilot_runs", "sdm")           # POL_SDM_RUNS
DEFAULT_HABITAT_RUNS = os.path.join("pilot_runs", "habitat")   # POL_HABITAT_RUNS
DEFAULT_OUTPUT_DIR = "output"                                  # POL_OUTPUT_DIR
DEFAULT_LOG_LEVEL = "INFO"                                     # POL_LOG_LEVEL

# ----------------------------------------------------------------------------------------- output files
# Per area, in <output-dir>/<aoi_id>/ (see README.md for their columns)
OUT_INDICATORS_JSON = "indicators.json"
OUT_INDICATORS_CSV = "indicators.csv"
OUT_SPECIES_CSV = "species_indicators.csv"
OUT_ART17_CSV = "art17_support.csv"
OUT_MSFD_CSV = "msfd_support.csv"
OUT_HABITAT_TYPES_CSV = "habitat_types.csv"
OUT_PROTECTED_HABITATS_CSV = "protected_habitat_types.csv"
OUT_BROAD_HABITATS_CSV = "msfd_broad_habitat_types.csv"
OUT_EDNA_DETECTIONS_CSV = "edna_protected_detections.csv"
OUT_EDNA_SAMPLES_CSV = "edna_samples.csv"
OUT_TRENDS_CSV = "trends_protected_taxa.csv"
OUT_GAPS_CSV = "assessability_gaps.csv"
OUT_BRIEF_HTML = "brief.html"
OUT_RICHNESS_TIF = "richness_{tag}_cog.tif"            # tag = current or <ssp>_<decade>
OUT_REFUGIA_TIF = "refugia_{tag}_cog.tif"
OUT_MAP_RICHNESS = "map_richness_current.png"
OUT_MAP_RICHNESS_CHANGE = "map_richness_change_{tag}.png"
OUT_MAP_REFUGIA = "map_refugia_{tag}.png"
OUT_MAP_HABITATS = "map_protected_habitats.png"
OUT_MAP_HETEROGENEITY = "map_heterogeneity.png"
OUT_MAP_EDNA = "map_edna_samples.png"
# Network level, in <output-dir>/
OUT_NETWORK_CSV = "network_comparison.csv"
OUT_DASHBOARD_HTML = "index.html"
OUT_MANIFEST_JSON = "run_manifest.json"

# Raster codes. binary_cog.tif: 1 suitable, 0 not suitable, 255 no data (outside the species' mask);
# change_cog.tif: 0 unsuitable in both, 1 loss, 2 stable, 3 gain, 255 no data.
SDM_SUITABLE = 1
SDM_NODATA = 255
CHANGE_STABLE = 2
OUTPUT_NODATA = -1                            # nodata of the richness / refugia GeoTIFFs written here
COG_TILE = 256                                # tile size of the GeoTIFFs; smaller grids are written untiled

# WGS84 ellipsoid (for cell areas)
WGS84_A = 6378137.0                           # semi-major axis, m
WGS84_F = 1 / 298.257223563                   # flattening

# ----------------------------------------------------------------------------------------- maps and brief
MAP_FIGSIZE = (5.2, 4.4)                      # inches
MAP_DPI = 110
MAP_FONT_TITLE, MAP_FONT_LABEL, MAP_FONT_TICK, MAP_FONT_NOTE = 9, 8, 7, 6
MAP_OUTLINE_COLOUR = "#d62728"                # area boundary (red)
MAP_OUTLINE_COLOUR_DIFF = "#222"              # area boundary on the red/blue change map (black)
MAP_OUTLINE_WIDTH = 1.1
MAP_NOTE_COLOUR = "#555"
MAP_PAD_FRACTION = 0.03                       # margin around the data, fraction of the extent
MAP_DIFF_PAD_DEG = 0.02                       # margin of the change map, degrees
EDNA_MAP_PAD_DEG = 0.3                        # margin of the eDNA sample map, degrees
MIN_COS_LAT = 0.2                             # caps the lon/lat aspect correction near the poles
CMAP_RICHNESS = "viridis"
CMAP_CHANGE = "RdBu"
CMAP_REFUGIA = "YlGn"
CMAP_HETEROGENEITY = "magma"
HABITAT_OTHER_COLOUR = "#c7c7c7"              # EUNIS classes without a listed habitat type
HABITAT_PROTECTED_COLOUR = "#2b8cbe"          # EUNIS classes with a candidate listed habitat type
DEFAULT_KEY_SCENARIOS = "ssp245_dec50,ssp585_dec100"   # scenarios drawn as maps in the brief
N_MAP_SCENARIOS_FALLBACK = 2                  # maps drawn when none of the key scenarios was run
BRIEF_TOP_AT_RISK = 10                        # rows of "taxa most exposed to climate change"
BRIEF_MAX_HABITATS = 25                       # rows of "listed habitat types"
BRIEF_MAX_TREND_TAXA = 15                     # rows of protected winners / losers


class InputError(Exception):
    """Invalid parameter or input content (exit 2)."""


class NotFound(Exception):
    """Required input missing (exit 3)."""


# --------------------------------------------------------------------------------------------- small helpers
def env(name: str, default):
    """Default of a CLI option from its POL_* environment variable (so the CLI flag still wins)."""
    return os.environ.get(name, default)


def truthy(v) -> bool:
    """CSV booleans are written as True/False; accept the usual spellings."""
    return str(v).strip().lower() in TRUE_STRINGS


def fnum(v):
    """float or None for '', None, NaN."""
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


def read_csv(path: str) -> list[dict]:
    """A CSV as a list of dicts (all values are strings). utf-8-sig also accepts files saved with a BOM by Excel."""
    if not os.path.exists(path):
        raise NotFound(f"file not found: {path}")
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: str, rows: list[dict], fields: list[str] | None = None) -> None:
    """Write dicts as CSV with a fixed column order; keys not in `fields` are ignored, values pass through fmt()."""
    fields = fields or (list(rows[0].keys()) if rows else [])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: fmt(r.get(k)) for k in fields})


def fmt(v):
    """Format one CSV value: floats rounded to 3 decimals (very small ones in 4 significant digits), lists joined
    with ';', None as an empty cell."""
    if isinstance(v, float):
        if math.isnan(v):
            return ""
        return f"{v:.4g}" if abs(v) < 1e-3 and v != 0 else round(v, 3)
    if isinstance(v, (list, tuple)):
        return ";".join(str(x) for x in v)
    return "" if v is None else v


def load_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def jsonable(o):
    """Make a structure JSON-safe: numpy numbers -> Python numbers, NaN/inf -> null, floats rounded to 6 digits."""
    if isinstance(o, dict):
        return {k: jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return None if math.isnan(f) or math.isinf(f) else round(f, 6)
    return o


def instruments_of(row: dict) -> list[str]:
    """Instruments a protected-list row is listed under, e.g. ['HD II;IV', 'OSPAR', 'HELCOM CR'].

    For HD, Barcelona and HELCOM the annex or Red List category is kept in the label; BD, OSPAR and EU 2019/1241 are
    plain flags."""
    out = []
    for key, col, kind, _ in INSTRUMENTS:
        v = row.get(col, "")
        if (kind == "bool" and truthy(v)) or (kind == "text" and str(v).strip()):
            out.append(f"{key} {v}".strip() if kind == "text" and key in INSTRUMENTS_WITH_CATEGORY else key)
    return out


# --------------------------------------------------------------------------------------------- confidence labels
def sdm_confidence(model: str, fit_points, signs: list[int], cur_area: float) -> tuple[str, str]:
    """High / medium / low label for a species' SDM result in one AOI (plan section 6.5).

    high:   ensemble model, >= CONF_MIN_RECORDS_HIGH (100) fitting records, and all SSPs agree on the sign of change
            in both periods;
    low:    < CONF_MIN_RECORDS_LOW (30) fitting records, or the species has no suitable habitat in the AOI today
            (change is undefined);
    medium: everything else (single algorithm, 30-99 records, or SSPs disagree on the sign).
    """
    fp = fnum(fit_points)       # number of occurrence records MPA Europe used to fit the model
    reasons = []
    if fp is not None and fp < CONF_MIN_RECORDS_LOW:
        return "low", f"only {int(fp)} fitting records"
    if not cur_area:
        return "low", "no suitable habitat in the area today"
    # signs: +1 / -1 / 0 per scenario run. The scenarios "agree" when no run gains while another loses.
    agree = len({s for s in signs if s != 0}) <= 1
    if model != ENSEMBLE_MODEL:
        reasons.append(f"single algorithm ({model})")
    if fp is None or fp < CONF_MIN_RECORDS_HIGH:
        reasons.append(f"fewer than {CONF_MIN_RECORDS_HIGH} fitting records" if fp is not None
                       else "fitting records unknown")
    if not agree:
        reasons.append("scenarios disagree on the direction of change")
    if not reasons:
        return "high", f"ensemble, >= {CONF_MIN_RECORDS_HIGH} records, scenarios agree"
    return "medium", "; ".join(reasons)


def edna_confidence(rank: str, n_classifiers_agree: int | None = None) -> str:
    """Fallback eDNA confidence from the assigned rank, used only when no best-hit identity is available
    (edna_detections() normally labels by identity: >= EDNA_IDENTITY_HIGH (99 %) high, >= EDNA_IDENTITY_MEDIUM
    (97 %) medium, else low)."""
    r = (rank or "").lower()
    if r == "species" and (n_classifiers_agree is None or n_classifiers_agree >= EDNA_MIN_CLASSIFIERS_AGREE):
        return "high" if n_classifiers_agree else "medium"
    if r in ("species", "genus"):
        return "medium"
    return "low"


# --------------------------------------------------------------------------------------------- EUNIS / MSFD
def eunis_code(label: str) -> str:
    """'MB32: Atlantic infralittoral coarse sediment' -> 'MB32'."""
    return (label or "").split(":", 1)[0].strip()


def msfd_bht(code: str) -> str:
    """EUNIS 2019 marine code -> MSFD broad habitat type name (empty when it cannot be derived)."""
    # EUNIS 2019 marine codes: "M" + zone letter (A littoral ... G abyssal, H pelagic) + substrate digit + more digits
    # for finer levels. Pelagic and codes without a substrate digit have no broad habitat type.
    if len(code) < 3 or code[0] != "M" or code[1] not in EUNIS_ZONE or not code[2].isdigit():
        return ""
    zone, sub = EUNIS_ZONE[code[1]], code[2]
    if code[1] in EUNIS_DEEP_ZONES:    # bathyal and abyssal broad habitat types only distinguish rock from sediment
        return f"{zone} {'rock and biogenic reef' if sub in EUNIS_ROCK_SUBSTRATES else 'sediment'}"
    if sub not in EUNIS_SUBSTRATE:
        return ""
    return f"{zone} {EUNIS_SUBSTRATE[sub]}"


# HD Annex I types defined by coastal landform (estuary, mudflat, lagoon, inlet/bay) or by caves: the EUNIS
# crosswalk lists the seabed types they can contain, but a EUNIS class alone cannot show that the type is present.
HD_NOT_INFERABLE = {"1130": "estuary (coastal landform)", "1140": "intertidal flats (coastal landform)",
                    "1150": "coastal lagoon (coastal landform)", "1160": "inlet or bay (coastal landform)",
                    "8330": "sea caves (not resolved by broad-scale maps)"}


def habitat_match(code: str, h: dict) -> str:
    """How a protected habitat type relates to a EUNIS class present in the area.

    'candidate'          the class is a seabed type of the listed habitat (HD 1110/1120/1170/1180; a Barcelona
                         reference-list entry at EUNIS level 3, e.g. MB2.5 <-> MB25): the habitat type may be present
                         and should be confirmed on site;
    'possible sub-type'  a Barcelona entry below level 3 (MB2.54...): only its parent class is mapped;
    'not inferable'      HD types defined by coastal landform or caves (HD_NOT_INFERABLE);
    ''                   no relation.
    The list gives top-level EUNIS codes (descendants implied), so a class matches when its code starts with a
    listed code (MD451 matches a listed MD45)."""
    codes = [x.strip() for x in (h.get("eunis_codes") or "").split(";") if x.strip()]
    if not any(code.startswith(c) for c in codes):
        return ""
    if h.get("framework") == "HD Annex I" and h.get("code_original") in HD_NOT_INFERABLE:
        return "not inferable"
    if h.get("framework") == "Barcelona":
        # The Barcelona list maps each entry to its EUNIS level-3 parent (MB2.54 -> MB25). Only the level-3 entry itself
        # (MB2.5 -> "MB25") is what the map shows; the entries below it are habitats the map cannot resolve.
        own = (h.get("code_original") or "").replace(".", "")
        return "candidate" if own in codes else "possible sub-type"
    return "candidate"


def protected_habitats_for(code: str, habitats: list[dict], kinds=("candidate",)) -> list[dict]:
    """Protected habitat types related to this EUNIS class with one of the given match kinds."""
    return [h for h in habitats if habitat_match(code, h) in kinds]


# --------------------------------------------------------------------------------------------- raster helpers
def _rio():
    """Import rasterio only when a raster is needed (the pure functions and their tests do not need GDAL)."""
    import rasterio  # noqa: WPS433 (lazy: tests of the pure functions need no GDAL)
    return rasterio


def read_band(path: str):
    """First band of a GeoTIFF with its profile, transform, CRS and bounds."""
    rio = _rio()
    with rio.open(path) as ds:
        return ds.read(1), ds.profile.copy(), ds.transform, ds.crs, ds.bounds


def write_cog(path: str, arr: np.ndarray, profile: dict, nodata, dtype: str) -> None:
    """Write a single-band, deflate-compressed GeoTIFF on the grid of `profile` (a BAT output it was derived from).

    Grids of 256 cells or more get 256x256 tiles (cloud-optimised layout); smaller grids, like most SDM windows of
    a single site, are written untiled because a tile larger than the image is not allowed."""
    rio = _rio()
    p = dict(profile)
    p.update(driver="GTiff", dtype=dtype, count=1, nodata=nodata, compress="deflate", tiled=True,
             blockxsize=COG_TILE, blockysize=COG_TILE)
    for k in ("photometric",):
        p.pop(k, None)
    if arr.shape[0] < COG_TILE or arr.shape[1] < COG_TILE:
        p.update(tiled=False)
        p.pop("blockxsize", None)
        p.pop("blockysize", None)
    with rio.open(path, "w", **p) as ds:
        ds.write(arr.astype(dtype), 1)


def aoi_rings(geojson_path: str) -> list[np.ndarray]:
    """Exterior rings (lon, lat) of a GeoJSON Polygon/MultiPolygon/FeatureCollection, for map outlines."""
    try:
        g = load_json(geojson_path)
    except (OSError, ValueError):
        return []
    geoms = []
    if g.get("type") == "FeatureCollection":
        geoms = [f.get("geometry") or {} for f in g.get("features", [])]
    elif g.get("type") == "Feature":
        geoms = [g.get("geometry") or {}]
    else:
        geoms = [g]
    rings = []
    for gm in geoms:
        if gm.get("type") == "Polygon":
            rings.append(np.asarray(gm["coordinates"][0], float))
        elif gm.get("type") == "MultiPolygon":
            rings += [np.asarray(p[0], float) for p in gm["coordinates"]]
    return rings


# --------------------------------------------------------------------------------------------- loading
class Context:
    """Everything the aggregator reads, loaded once."""

    def __init__(self, a):
        self.a = a
        self.aois = {r["aoi_id"]: r for r in read_csv(os.path.join(a.aoi_dir, AOI_INDEX_CSV))}
        self.species = read_csv(a.species_csv)
        self.habitats = read_csv(a.habitats_csv)
        self.sdm_species = {}
        if a.sdm_species_csv and os.path.exists(a.sdm_species_csv):
            self.sdm_species = {r["taxonid"]: r for r in read_csv(a.sdm_species_csv)}
        # protected rows keyed by the taxonid used on S3 (mpaeu_taxonid) and by AphiaID
        self.by_tid = {}
        self.by_aphia = {}
        for r in self.species:
            self.by_aphia[r["aphiaid"]] = r
            self.by_tid[(r.get("mpaeu_taxonid") or r["aphiaid"]).strip()] = r
        # by_name: lower-case binomial -> row. Detections and trend tables name taxa, sometimes with an older name
        # (as printed in the legal text) or OBIS's spelling, so those names are added too (first match wins).
        self.by_name = {r["scientific_name"].strip().lower(): r for r in self.species}
        for r in self.species:  # names as listed and GBIF/OBIS names also identify a protected taxon
            for n in (r.get("name_as_listed") or "").split("|"):
                n = " ".join(n.strip().split()[:2]).lower()
                if n and n not in self.by_name:
                    self.by_name[n] = r
            for col in ("obis_scientific_name",):
                n = (r.get(col) or "").strip().lower()
                if n and n not in self.by_name:
                    self.by_name[n] = r

    def aoi_file(self, aid: str) -> str:
        return os.path.join(self.a.aoi_dir, self.aois[aid].get("file") or f"{aid}.geojson")


def load_sdm_runs(root: str, aid: str) -> dict:
    """{taxonid: {tag: summary_json_dict (+ '_dir')}} for one AOI.

    Reads the layout written by run_sdm_batch.py: <root>/<aoi_id>/<taxonid>/<tag>/summary.json, where tag is
    "current" or "<ssp>_<decade>". '_dir' remembers the run folder so the rasters next to the summary can be read."""
    out = {}
    base = os.path.join(root, aid)
    if not os.path.isdir(base):
        return out
    for tid in sorted(os.listdir(base)):
        tdir = os.path.join(base, tid)
        if not os.path.isdir(tdir):
            continue
        for tag in os.listdir(tdir):
            p = os.path.join(tdir, tag, SUMMARY_JSON)
            if os.path.exists(p):
                try:
                    d = load_json(p)
                except ValueError:
                    LOG.warning("unreadable %s", p)
                    continue
                d["_dir"] = os.path.dirname(p)
                out.setdefault(tid, {})[tag] = d
    return out


# --------------------------------------------------------------------------------------------- species (SDM)
def species_table(ctx: Context, aid: str, runs: dict, ref_runs: dict) -> list[dict]:
    """One row per taxon with a current SDM run in the area (written as species_indicators.csv).

    `ref_runs` are the runs of the area's reference region; they give the denominator of "share of regional
    suitable habitat inside the area"."""
    rows = []
    for tid, tags in sorted(runs.items(), key=lambda kv: kv[0]):
        cur = tags.get("current")
        if not cur:
            continue
        prot = ctx.by_tid.get(tid, {})          # protected-list row (instruments, names)
        meta = ctx.sdm_species.get(tid, {})     # MPA Europe species list row (fitting records, methods)
        st = cur.get("statistics", {})
        # n_cells = 0: the species' published mask (modelled range) excludes the whole area -> no value, not 0 km2
        in_extent = (st.get("n_cells") or 0) > 0
        area = (fnum(st.get("suitable_area_km2")) or 0.0) if in_extent else 0.0
        ref = (ref_runs.get(tid) or {}).get("current")
        ref_area = fnum((ref or {}).get("statistics", {}).get("suitable_area_km2")) if ref else None
        row = {
            "aphiaid": prot.get("aphiaid", tid), "mpaeu_taxonid": tid,
            "scientific_name": prot.get("scientific_name") or cur.get("species", {}).get("scientific_name", ""),
            "common_name_en": prot.get("common_name_en", ""), "group": prot.get("group", ""),
            "instruments": instruments_of(prot),
            "hd_annex": prot.get("hd_annex", ""), "bd_annex_i": prot.get("bd_annex_i", ""),
            "ospar": prot.get("ospar", ""), "barcelona_annex": prot.get("barcelona_annex", ""),
            "helcom_category": prot.get("helcom_category", ""),
            "model": cur.get("parameters", {}).get("model", ""),
            "threshold": cur.get("threshold", {}).get("value"),
            "fit_n_points": meta.get("fit_n_points", ""),
            "licence": cur.get("species", {}).get("licence", prot.get("mpaeu_license", "")),
            "valid_area_km2": fnum(st.get("valid_area_km2")),
            "mean_suitability": fnum(st.get("mean")),
            "in_model_extent": in_extent,
            "suitable_area_km2": area if in_extent else None,
            "suitable_fraction": fnum(st.get("suitable_fraction")),
            "present_now": area > 0,
            "ref_suitable_area_km2": ref_area,
            "share_of_region_pct": (100.0 * area / ref_area) if ref_area else None,
        }
        # Future scenarios: % change of suitable area against current, as computed by the SDM BAT on the cells valid
        # in both layers. min/max over the five SSPs give the range a manager should read.
        signs = []
        for dec in DECADES:
            vals = []
            for ssp in SSPS:
                d = tags.get(f"{ssp}_{dec}")
                if not d:
                    continue
                ch = d.get("change") or {}
                pct = fnum(ch.get("pct_change"))
                row[f"pct_change_{ssp}_{dec}"] = pct
                row[f"future_area_km2_{ssp}_{dec}"] = fnum(ch.get("future_suitable_area_km2"))
                row[f"stable_area_km2_{ssp}_{dec}"] = fnum(ch.get("stable_area_km2"))
                if pct is not None:
                    vals.append(pct)
                    # changes below 0.05 % (rounded to CHANGE_SIGN_DECIMALS) count as no change
                    signs.append(int(np.sign(round(pct, CHANGE_SIGN_DECIMALS))))
            if vals:
                row[f"pct_change_min_{dec}"] = min(vals)
                row[f"pct_change_max_{dec}"] = max(vals)
                row[f"n_scenarios_{dec}"] = len(vals)
        conf, why = sdm_confidence(row["model"], row["fit_n_points"], signs, area)
        row["confidence"], row["confidence_reason"] = conf, why
        row["future_prospects"] = future_prospects(row)
        rows.append(row)
    return rows


def future_prospects(row: dict) -> str:
    """Plain-language reading of the projected change (supporting the Art. 17 'future prospects' parameter)."""
    # The thresholds (PROSPECTS_POOR_PCT -50 %, PROSPECTS_INADEQUATE_PCT -30 %, PROSPECTS_STABLE_PCT +-5 %) are this
    # tool's reading of the model output; see README "Rules".
    if not row.get("present_now"):
        gain = [row.get(f"future_area_km2_{s}_dec50") or 0 for s in SSPS]
        return "not suitable now; suitable under some scenarios by 2050" if any(g > 0 for g in gain) \
            else "not suitable now"
    lo, hi = row.get("pct_change_min_dec50"), row.get("pct_change_max_dec50")
    lo2, hi2 = row.get("pct_change_min_dec100"), row.get("pct_change_max_dec100")
    if lo is None and lo2 is None:
        return "current only (no scenario runs)"
    worst = min(x for x in (lo, lo2) if x is not None)
    best = max(x for x in (hi, hi2) if x is not None)
    stable = PROSPECTS_STABLE_PCT
    if worst <= PROSPECTS_POOR_PCT:
        return "poor: loses more than half of suitable habitat under at least one scenario"
    if worst <= PROSPECTS_INADEQUATE_PCT:
        return (f"inadequate: loses {-PROSPECTS_INADEQUATE_PCT:.0f}-{-PROSPECTS_POOR_PCT:.0f} % of suitable habitat "
                f"under at least one scenario")
    if worst < -stable and best > stable:
        return "uncertain: scenarios disagree (loss and gain)"
    if best >= -stable and worst >= -stable:
        return "good: stable or increasing under all scenarios"
    return f"slight decline (< {-PROSPECTS_INADEQUATE_PCT:.0f} %) under some scenarios"


# --------------------------------------------------------------------------------------------- SDM rasters
def stack_sdm_rasters(runs: dict, outdir: str, scen_tags: list[str]) -> dict:
    """Protected-species richness (sum of binary maps) now and per scenario, and refugia (count of species whose
    habitat stays suitable) per scenario. Returns {name: (array, profile, transform, crs)} and writes COGs."""
    # All runs of one area share the same SDM grid (same AOI window), so their rasters can be added cell by cell.
    # Raster codes: see SDM_SUITABLE, SDM_NODATA and CHANGE_STABLE at the top of the file.
    out = {}
    tags = ["current"] + scen_tags
    for tag in tags:
        acc = None
        prof = None
        n = 0
        for tid, t in runs.items():
            d = t.get(tag)
            if not d:
                continue
            p = os.path.join(d["_dir"], SDM_BINARY_MAP)
            if not os.path.exists(p):
                continue
            arr, profile, tr, crs, _ = read_band(p)
            if acc is None:
                acc = np.zeros(arr.shape, np.int32)
                valid = np.zeros(arr.shape, bool)
                prof, trans, crs0 = profile, tr, crs
            if arr.shape != acc.shape:
                LOG.warning("grid mismatch for %s %s; skipped", tid, tag)
                continue
            acc += (arr == SDM_SUITABLE)      # one more taxon with suitable habitat in this cell
            valid |= arr != SDM_NODATA        # a cell has data when at least one taxon's model covers it
            n += 1
        if acc is None:
            continue
        acc = np.where(valid, acc, OUTPUT_NODATA)     # no taxon modelled here
        name = "richness_" + tag
        write_cog(os.path.join(outdir, OUT_RICHNESS_TIF.format(tag=tag)), acc, prof, OUTPUT_NODATA, "int16")
        out[name] = (acc, prof, trans, crs0, n)
        if tag != "current":
            ref = None
            for tid, t in runs.items():
                d = t.get(tag)
                if not d:
                    continue
                p = os.path.join(d["_dir"], SDM_CHANGE_MAP)
                if not os.path.exists(p):
                    continue
                arr, _, _, _, _ = read_band(p)
                if ref is None:
                    ref = np.zeros(arr.shape, np.int32)
                if arr.shape == ref.shape:
                    ref += (arr == CHANGE_STABLE)   # habitat suitable now and still suitable under this scenario
            if ref is not None:
                ref = np.where(valid, ref, OUTPUT_NODATA)
                write_cog(os.path.join(outdir, OUT_REFUGIA_TIF.format(tag=tag)), ref, prof, OUTPUT_NODATA, "int16")
                out["refugia_" + tag] = (ref, prof, trans, crs0, n)
    return out


# --------------------------------------------------------------------------------------------- habitats
def habitat_tables(ctx: Context, hsum: dict) -> tuple[list[dict], list[dict], list[dict]]:
    """EUNIS class table with protected habitat types, MSFD broad habitat types, and protected-type areas."""
    # The habitat diversity BAT lists the EUSeaMap EUNIS classes of the area with their areas in
    # summary.json -> diversity -> eunis -> classes (label "MB32: Atlantic infralittoral coarse sediment").
    eun = (hsum.get("diversity") or {}).get("eunis") or {}
    classes = []
    prot_area = {}
    bht_area = {}
    for c in eun.get("classes", []):
        code = eunis_code(c["label"])
        # every protected habitat type related to this class, with the kind of match
        rel = [(h, habitat_match(code, h)) for h in ctx.habitats]
        rel = [(h, m) for h, m in rel if m]
        hs = [h for h, m in rel if m == "candidate"]
        bht = msfd_bht(code)
        classes.append({
            "eunis_code": code, "label": c["label"], "area_km2": c["area_km2"], "proportion": c["proportion"],
            "msfd_broad_habitat_type": bht,
            "protected_habitat_ids": [h["habitat_id"] for h in hs],
            "protected_frameworks": sorted({h["framework"] for h in hs}),
            "hd_annex_i": [h["code_original"] for h in hs if h["framework"] == "HD Annex I"],
            "possible_subtypes": sum(1 for _, m in rel if m == "possible sub-type"),
            "not_inferable_hd": [h["code_original"] for h, m in rel if m == "not inferable"],
        })
        # A protected type can relate to several classes: its area is the sum of their areas.
        for h, m in rel:
            e = prot_area.setdefault(h["habitat_id"], {"habitat_id": h["habitat_id"], "name": h["name"],
                                                       "framework": h["framework"], "code_original": h["code_original"],
                                                       "priority": h.get("priority", ""), "match": m,
                                                       "area_km2": 0.0, "eunis_classes": []})
            e["area_km2"] += c["area_km2"]
            e["eunis_classes"].append(code)
        if bht:
            bht_area[bht] = bht_area.get(bht, 0.0) + c["area_km2"]
    sea = (hsum.get("area") or {}).get("sea_area_km2") or 0
    prot = sorted(prot_area.values(), key=lambda r: (-r["area_km2"], r["habitat_id"]))
    for r in prot:
        r["pct_of_aoi"] = 100.0 * r["area_km2"] / sea if sea else None
    bht = [{"msfd_broad_habitat_type": k, "area_km2": v, "pct_of_aoi": 100.0 * v / sea if sea else None}
           for k, v in sorted(bht_area.items(), key=lambda kv: -kv[1])]
    return classes, prot, bht


def heterogeneity(hsum: dict) -> dict:
    """Whole-area diversity of each class scheme (richness, Shannon H', Gini-Simpson, effective number = exp H',
    Pielou evenness) from the habitat diversity summary."""
    dv = hsum.get("diversity") or {}
    out = {}
    for scheme in HETEROGENEITY_SCHEMES:
        s = dv.get(scheme)
        if s:
            out[scheme] = {k: s.get(k) for k in HETEROGENEITY_METRICS}
    return out


def habitat_params_key(hsum: dict) -> tuple:
    """The parameters that change diversity values. Two runs are comparable only when these are equal."""
    p = hsum.get("parameters") or {}
    return (p.get("crs"), p.get("resolution_m"), p.get("window"), tuple(p.get("bpi_fine_m") or []),
            tuple(p.get("bpi_broad_m") or []), tuple(p.get("depth_breaks_m") or []))


# --------------------------------------------------------------------------------------------- eDNA (use case C)
def read_table(path: str) -> list[dict]:
    """CSV or TSV (by extension) as a list of dicts."""
    if not os.path.exists(path):
        raise NotFound(f"file not found: {path}")
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh, delimiter="\t" if path.endswith((".tsv", ".txt")) else ","))


def point_in_rings(x: float, y: float, rings: list) -> bool:
    """Even-odd ray casting over the exterior rings (holes ignored: fine for site membership of sample points)."""
    for r in rings:
        inside = False
        xs, ys = r[:, 0], r[:, 1]
        j = len(r) - 1
        for i in range(len(r)):
            if (ys[i] > y) != (ys[j] > y):
                xc = (xs[j] - xs[i]) * (y - ys[i]) / (ys[j] - ys[i]) + xs[i]
                if x < xc:
                    inside = not inside
            j = i
        if inside:
            return True
    return False


def sdm_value_at(sdm_root: str, aoi_ids: list, tid: str, lon: float, lat: float):
    """Binary SDM value (1 suitable / 0 not) at a point, from the current run of the first AOI whose grid covers it.
    None when no run covers the point or the cell is outside the published mask."""
    for aid in aoi_ids:
        if not aid:
            continue
        p = os.path.join(sdm_root, aid, tid, "current", SDM_BINARY_MAP)
        if not os.path.exists(p):
            continue
        with _rio().open(p) as ds:
            b = ds.bounds
            if not (b.left <= lon <= b.right and b.bottom <= lat <= b.top):
                continue
            r, c = ds.index(lon, lat)      # row/column of the cell containing the point
            r, c = min(max(r, 0), ds.height - 1), min(max(c, 0), ds.width - 1)
            v = int(ds.read(1, window=((r, r + 1), (c, c + 1)))[0, 0])
            return None if v == SDM_NODATA else v
    return None


def load_edna(ctx: Context, specs: list, sdm_root: str) -> dict:
    """{aoi_id: {'detections': [...], 'samples': [...], 'folders': [...]}} from edna_biodiversity.py outputs."""
    out = {}
    for aid, folder in specs:
        e = edna_detections(ctx, folder, aid, sdm_root)
        cur = out.setdefault(aid, {"detections": [], "samples": [], "folders": []})
        cur["detections"] += e["detections"]
        cur["samples"] += e["samples"]
        cur["folders"].append(folder)
    return out


def edna_detections(ctx: Context, folder: str, aid: str, sdm_root: str) -> dict:
    """Protected taxa detected in one edna_biodiversity.py result folder, checked against the area and the SDMs.

    Reads detection/protected_species_detected.tsv (the eDNA BAT already matched detections to the EU protected
    list), detection/species_detections.tsv (best-hit identity) and occurrence/sdm_presence_points.csv (one row per
    detection x sample, with coordinates). For each protected taxon: how many of its samples lie inside the area
    polygon, and how many sample points fall in modelled suitable habitat (SDM current binary map of the area,
    else of its reference region)."""
    det_p = os.path.join(folder, EDNA_PROTECTED_TSV)
    if not os.path.exists(det_p):
        raise NotFound(f"no {EDNA_PROTECTED_TSV} in eDNA folder {folder} "
                       f"(run edna_biodiversity.py with --protected-list)")
    prot_rows = read_table(det_p)
    sp_p = os.path.join(folder, EDNA_SPECIES_TSV)
    quality = {}
    if os.path.exists(sp_p):
        for r in read_table(sp_p):
            quality[str(r.get("aphia_id") or "").split(".")[0]] = r
    pts_p = os.path.join(folder, EDNA_POINTS_CSV)
    points = read_table(pts_p) if os.path.exists(pts_p) else []
    summ_p = os.path.join(folder, SUMMARY_JSON)
    summ = load_json(summ_p) if os.path.exists(summ_p) else {}
    rings = aoi_rings(ctx.aoi_file(aid))
    ref = ctx.aois[aid].get("reference_aoi") or ""
    samples = []
    for sid, s in (summ.get("samples") or {}).items():
        md = s.get("metadata") or {}

        def first(*keys):
            # edna_biodiversity.py stores normalised metadata as _lat/_lon/_date/_site; accept raw names too
            return next((md[k] for k in keys if md.get(k) not in (None, "")), None)
        lat = fnum(first("_lat", "latitude", "decimalLatitude"))
        lon = fnum(first("_lon", "longitude", "decimalLongitude"))
        samples.append({"sample": sid, "latitude": lat, "longitude": lon,
                        "date": first("_date", "date", "eventDate") or "", "site": first("_site", "site") or "",
                        "reads": s.get("reads"),
                        "inside_area": lat is not None and lon is not None and point_in_rings(lon, lat, rings)})
    inside_samples = {s["sample"] for s in samples if s["inside_area"]}
    out = []
    for r in prot_rows:
        aph = str(r.get("aphia_id") or "").split(".")[0]
        prot = ctx.by_aphia.get(aph) or ctx.by_name.get((r.get("listed_scientific_name") or "").strip().lower())
        if prot is None:
            LOG.warning("eDNA protected detection %s is not in the protected list used here; skipped",
                        r.get("detected_name"))
            continue
        tid = (prot.get("mpaeu_taxonid") or prot["aphiaid"]).strip()
        smp = [x for x in (r.get("samples_detected") or "").split(",") if x]
        checked = suitable = 0
        for p in points:
            if str(p.get("aphia_id") or "").split(".")[0] != aph:
                continue
            lon, lat = fnum(p.get("decimalLongitude")), fnum(p.get("decimalLatitude"))
            if lon is None or lat is None:
                continue
            v = sdm_value_at(sdm_root, [aid, ref], tid, lon, lat)
            if v is None:
                continue
            checked += 1
            suitable += v
        q = quality.get(aph, {})
        ident = fnum(q.get("mean_best_hit_identity"))
        if ident is not None:
            conf = "high" if ident >= EDNA_IDENTITY_HIGH else "medium" if ident >= EDNA_IDENTITY_MEDIUM else "low"
        else:
            conf = edna_confidence(q.get("taxonRank", "species"))
        if checked == 0:
            model = "no SDM covers the samples"
        elif suitable == checked:
            model = f"yes ({suitable}/{checked} sample points)"
        elif suitable == 0:
            model = f"NO - review (0/{checked} sample points)"
        else:
            model = f"partly ({suitable}/{checked} sample points)"
        out.append({"aphiaid": prot["aphiaid"], "scientific_name": prot["scientific_name"],
                    "group": prot.get("group", ""), "instruments": instruments_of(prot),
                    "detected_as": r.get("detected_name", ""), "rank": q.get("taxonRank", "species"),
                    "samples": len(smp), "samples_inside_area": len([x for x in smp if x in inside_samples]),
                    "reads": int(fnum(r.get("total_reads")) or 0), "mean_identity_pct": ident,
                    "confidence": conf, "modelled_suitable_at_samples": model, "source": folder})
        for s in samples:
            if s["sample"] in smp:
                s["protected_taxa"] = s.get("protected_taxa", 0) + 1
    return {"detections": sorted(out, key=lambda e: e["scientific_name"]), "samples": samples}


# --------------------------------------------------------------------------------------------- temporal trends
def load_trends(ctx: Context, specs: list) -> dict:
    """{aoi_id: {'summary': summary.json, 'protected': [species_trends rows of protected taxa], 'trends': [...]}}."""
    out = {}
    for aid, folder in specs:
        sp = os.path.join(folder, SUMMARY_JSON)
        if not os.path.exists(sp):
            raise NotFound(f"no {SUMMARY_JSON} in trends folder {folder}")
        summ = load_json(sp)
        prot = []
        st = os.path.join(folder, TRENDS_SPECIES_CSV)
        if os.path.exists(st):
            for r in read_csv(st):
                aph = str(r.get("aphiaid") or "").split(".")[0]
                p = ctx.by_aphia.get(aph) if aph else None
                if p is None:
                    p = ctx.by_name.get(" ".join((r.get("species") or "").split()[:2]).lower())
                if p is None and not (r.get("protection") or "").strip():
                    continue
                prot.append({"group": r.get("group"),
                             "scientific_name": p["scientific_name"] if p else r.get("species"),
                             "aphiaid": p["aphiaid"] if p else aph,
                             "instruments": instruments_of(p) if p else r.get("protection"),
                             "n_records": r.get("n_records"), "n_bins_present": r.get("n_bins_present"),
                             "rate_first_bin": fnum(r.get("rate_first_bin")),
                             "rate_last_bin": fnum(r.get("rate_last_bin")),
                             "sen_slope_per_decade": fnum(r.get("sen_slope_per_decade")), "mk_p": fnum(r.get("mk_p")),
                             "status": r.get("status")})
        tp = os.path.join(folder, TRENDS_CSV)
        out[aid] = {"summary": summ, "protected": prot, "trends": read_csv(tp) if os.path.exists(tp) else [],
                    "folder": folder}
    return out


def trend_headline(summ: dict) -> list:
    """(metric, plain text) pairs from summary.json 'trends_all_groups', species status counts and totals."""
    out = []
    for metric in TREND_METRICS:
        d = (summ.get("trends_all_groups") or {}).get(metric)
        if not d:
            continue
        txt = str(d.get("trend", ""))
        if d.get("sen_slope_per_year") is not None and d.get("trend") != "insufficient data":
            txt += f", Sen slope {d['sen_slope_per_year']:+.3g} per year"
        if d.get("mk_p") is not None:
            txt += f", Mann-Kendall p = {d['mk_p']:.2g}"
        if d.get("n_bins") is not None:
            txt += f", {d['n_bins']} time bins"
        out.append((metric, txt))
    ss = summ.get("species_status_all") or {}
    if ss:
        out.append(("protected species status", ", ".join(f"{k}: {v}" for k, v in ss.items())))
    tot = summ.get("totals") or {}
    if tot:
        out.append(("records used", f"{tot.get('records', '–')} records of {tot.get('species', '–')} species"))
    return out


# --------------------------------------------------------------------------------------------- maps
def _plt():
    """matplotlib with the non-interactive Agg backend (no display in a container)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


# map_png draws a raster with the area outline. Values < 0 (continuous) or 0 (categorical) are transparent.
# `categorical` = [(label, colour), ...] for class codes 1..n with a legend instead of a colour bar.
# crs_is_geographic=False is used for the habitat rasters (EPSG:3035): the outline is then drawn from
# extra_rings_proj, the area polygon projected to that CRS. The PNG bytes are returned (embedded in the brief) and,
# with `path`, also written to disk.
def map_png(arr, transform, title, rings, cmap=CMAP_RICHNESS, vmin=None, vmax=None, label="", categorical=None,
            path=None, crs_is_geographic=True, extra_rings_proj=None):
    plt = _plt()
    from matplotlib.colors import ListedColormap
    h, w = arr.shape
    x0, y0 = transform.c, transform.f
    x1, y1 = x0 + transform.a * w, y0 + transform.e * h
    fig, ax = plt.subplots(figsize=MAP_FIGSIZE, dpi=MAP_DPI)
    data = np.ma.masked_less(arr.astype(float), 0) if categorical is None else np.ma.masked_equal(arr, 0)
    if categorical is not None:
        cm = ListedColormap([c for _, c in categorical])
        im = ax.imshow(data, extent=(x0, x1, y1, y0), cmap=cm, vmin=0.5, vmax=len(categorical) + 0.5,
                       interpolation="nearest")
        from matplotlib.patches import Patch
        ax.legend(handles=[Patch(color=c, label=l) for l, c in categorical], loc="lower left",
                  fontsize=MAP_FONT_NOTE, framealpha=0.85)
    else:
        im = ax.imshow(data, extent=(x0, x1, y1, y0), cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
        cb = fig.colorbar(im, ax=ax, shrink=0.8)
        cb.set_label(label, fontsize=MAP_FONT_LABEL)
    outline = rings if crs_is_geographic else (extra_rings_proj or [])
    for r in outline:
        ax.plot(r[:, 0], r[:, 1], color=MAP_OUTLINE_COLOUR, lw=MAP_OUTLINE_WIDTH)
    # show the whole area outline, also where the grid stops short of it (SDM cells keep only centres inside)
    xs = [x0, x1] + [float(v) for r in outline for v in r[:, 0]]
    ys = [y0, y1] + [float(v) for r in outline for v in r[:, 1]]
    px, py = MAP_PAD_FRACTION * (max(xs) - min(xs)), MAP_PAD_FRACTION * (max(ys) - min(ys))
    ax.set_xlim(min(xs) - px, max(xs) + px)
    ax.set_ylim(min(ys) - py, max(ys) + py)
    ax.set_title(title, fontsize=MAP_FONT_TITLE)
    ax.tick_params(labelsize=MAP_FONT_TICK)
    if crs_is_geographic:
        ax.set_xlabel("longitude", fontsize=MAP_FONT_TICK)
        ax.set_ylabel("latitude", fontsize=MAP_FONT_TICK)
        ax.set_aspect(1 / max(math.cos(math.radians((y0 + y1) / 2)), MIN_COS_LAT))
    else:
        ax.ticklabel_format(style="plain", useOffset=False)
        ax.set_xticks(ax.get_xticks()[1:-1:2])
        ax.set_xlabel("ETRS89-LAEA x (m)", fontsize=MAP_FONT_TICK)
        ax.set_ylabel("ETRS89-LAEA y (m)", fontsize=MAP_FONT_TICK)
        ax.set_aspect("equal")
    fig.text(0.01, 0.005, "Red line: area boundary. Modelled data, see caveats.", fontsize=MAP_FONT_NOTE,
             color=MAP_NOTE_COLOUR)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    if path:
        with open(path, "wb") as fh:
            fh.write(buf.getvalue())
    plt.close(fig)
    return buf.getvalue()


def project_rings(rings, crs):
    """Reproject outline rings from lon/lat to `crs` (for maps of the habitat rasters in EPSG:3035)."""
    try:
        from rasterio.warp import transform as rtransform
    except ImportError:
        return []
    out = []
    for r in rings:
        xs, ys = rtransform(GEOGRAPHIC_CRS, crs, list(r[:, 0]), list(r[:, 1]))
        out.append(np.column_stack([xs, ys]))
    return out


def habitat_map(ctx, hdir, classes, rings, path):
    """EUNIS class map with protected habitat types highlighted (and the rest grey).

    `classes` is the habitat_types table of habitat_tables() with the raster code of each class added in
    report_aoi(); every class with a candidate protected habitat type is drawn blue."""
    p = os.path.join(hdir, HABITAT_EUNIS_MAP)
    if not os.path.exists(p):
        return None
    arr, prof, tr, crs, _ = read_band(p)
    eun = classes
    # class code in the raster = row order + 1 in summary.json 'classes' (codes are stored there)
    out = np.zeros(arr.shape, np.uint8)
    lut = {}
    for c in eun:
        lut[c["code"]] = 2 if c["protected_habitat_ids"] else 1
    for code, v in lut.items():
        out[arr == code] = v
    return map_png(out, tr, "EUNIS habitats: protected types highlighted", rings,
                   categorical=[("other habitat", HABITAT_OTHER_COLOUR),
                                ("listed protected habitat type", HABITAT_PROTECTED_COLOUR)],
                   path=path, crs_is_geographic=False, extra_rings_proj=project_rings(rings, crs))


def png_tag(png: bytes | None, alt: str) -> str:
    """<img> with the PNG embedded as base64, so brief.html is a single self-contained file."""
    if not png:
        return ""
    return f'<img alt="{html.escape(alt)}" src="data:image/png;base64,{base64.b64encode(png).decode()}">'


# --------------------------------------------------------------------------------------------- per-AOI report
def report_aoi(ctx: Context, aid: str, edna: dict, trends: dict, key_scen: list[str]) -> dict:
    """Write every output of one area into <output>/<aoi_id>/ and return its indicators (also saved as JSON/CSV).

    `ind` collects the indicators as the sections below run; `pngs` collects the maps for the brief; `warnings`
    records missing inputs. Each section is skipped quietly when its BAT output is absent."""
    a = ctx.a
    meta = ctx.aois[aid]
    outdir = os.path.join(a.output_dir, aid)
    os.makedirs(outdir, exist_ok=True)
    rings = aoi_rings(ctx.aoi_file(aid))
    ref_id = meta.get("reference_aoi") or ""
    ctx_id = meta.get("context_aoi") or ""
    ind = {"aoi_id": aid, "name": meta.get("name", ""), "kind": meta.get("kind", ""), "role": meta.get("role", ""),
           "reference_aoi": ref_id, "context_aoi": ctx_id,
           "area_ha_official": fnum(meta.get("area_ha_official"))}
    warnings = []
    pngs = {}

    # ---- species / SDM
    runs = load_sdm_runs(a.sdm_runs, aid) if a.sdm_runs else {}
    ref_runs = load_sdm_runs(a.sdm_runs, ref_id) if a.sdm_runs and ref_id else {}
    sp = species_table(ctx, aid, runs, ref_runs)
    scen = []     # scenarios drawn as maps; stays empty when the area has no SDM runs
    if sp:
        fields = (["aphiaid", "mpaeu_taxonid", "scientific_name", "common_name_en", "group", "instruments",
                   "hd_annex", "bd_annex_i", "ospar", "barcelona_annex", "helcom_category", "model", "fit_n_points",
                   "threshold", "licence", "in_model_extent", "valid_area_km2", "mean_suitability",
                   "suitable_area_km2",
                   "suitable_fraction", "present_now", "ref_suitable_area_km2", "share_of_region_pct"]
                  + [f"pct_change_{s}_{d}" for d in DECADES for s in SSPS]
                  + [f"pct_change_{m}_{d}" for d in DECADES for m in ("min", "max")]
                  + ["future_prospects", "confidence", "confidence_reason"])
        write_csv(os.path.join(outdir, OUT_SPECIES_CSV), sp, fields)
        # Indicators are computed over the taxa with suitable habitat in the area today ("present").
        present = [r for r in sp if r["present_now"]]
        ind["sdm_taxa_assessed"] = len(sp)
        ind["sdm_taxa_outside_model_extent"] = sum(1 for r in sp if not r["in_model_extent"])
        ind["protected_taxa_with_suitable_habitat_now"] = len(present)
        for key, col, kind, _ in INSTRUMENTS:
            ind[f"present_now_{key}"] = sum(
                1 for r in present if any(i.split()[0] == key for i in r["instruments"]))
        for dec in DECADES:
            n_runs = sum(1 for r in present if r.get(f"pct_change_min_{dec}") is not None)
            if not n_runs:
                continue
            # "any SSP" = the worst scenario loses at least thr %; "all SSPs" = even the best scenario does.
            for thr in LOSS_THRESHOLDS:
                ind[f"taxa_losing_gt{int(thr)}pct_{dec}_any_ssp"] = sum(
                    1 for r in present if (r.get(f"pct_change_min_{dec}") or 0) <= -thr)
                ind[f"taxa_losing_gt{int(thr)}pct_{dec}_all_ssp"] = sum(
                    1 for r in present if r.get(f"pct_change_max_{dec}") is not None
                    and r[f"pct_change_max_{dec}"] <= -thr)
            for ssp in SSPS:
                vals = [r[f"pct_change_{ssp}_{dec}"] for r in present if r.get(f"pct_change_{ssp}_{dec}") is not None]
                if vals:
                    ind[f"median_pct_change_{ssp}_{dec}"] = float(np.median(vals))
        shares = [r["share_of_region_pct"] for r in present if r["share_of_region_pct"] is not None]
        if shares:
            ind["median_share_of_region_pct"] = float(np.median(shares))
        ind["confidence_counts"] = {c: sum(1 for r in present if r["confidence"] == c)
                                    for c in CONFIDENCE_LEVELS}
        # rasters: richness and refugia GeoTIFFs for every scenario that was run; PNG maps only for the key
        # scenarios (--key-scenarios, or the first N_MAP_SCENARIOS_FALLBACK available when none of them was run,
        # e.g. the compare set)
        tags_avail = sorted({t for v in runs.values() for t in v if t != "current"})
        scen = [t for t in key_scen if t in tags_avail] or tags_avail[:N_MAP_SCENARIOS_FALLBACK]
        stacks = stack_sdm_rasters(runs, outdir, tags_avail)
        if "richness_current" in stacks:
            arr, prof, tr, crs, n = stacks["richness_current"]
            vmax = max(int(arr.max()), 1)
            pngs["richness_current"] = map_png(arr, tr, f"Protected taxa with suitable habitat now (of {n})", rings,
                                               cmap=CMAP_RICHNESS, vmin=0, vmax=vmax, label="number of taxa",
                                               path=os.path.join(outdir, OUT_MAP_RICHNESS))
            for t in scen:
                if f"richness_{t}" in stacks:
                    fut = stacks[f"richness_{t}"][0]
                    # change in the number of protected taxa per cell (future - now); NaN where there is no data
                    diff = np.where((arr >= 0) & (fut >= 0), fut - arr, np.nan)
                    lim = max(1.0, float(np.nanmax(np.abs(diff))) if np.isfinite(diff).any() else 1.0)
                    ssp, dec = t.split("_")
                    pngs[f"richness_change_{t}"] = _diff_png(
                        diff, tr, f"Change in protected taxa, {SSP_LABEL[ssp]} {DECADES[dec]}", rings, lim,
                        os.path.join(outdir, OUT_MAP_RICHNESS_CHANGE.format(tag=t)))
                    valid = (arr >= 0) & (fut >= 0)
                    cell_km2 = _cell_area_km2(tr, arr.shape)   # exact WGS84 area of each 0.05 deg cell
                    ind[f"area_km2_richness_declines_{t}"] = float(cell_km2[valid & (fut < arr)].sum())
                    ind[f"area_km2_richness_increases_{t}"] = float(cell_km2[valid & (fut > arr)].sum())
                if f"refugia_{t}" in stacks:
                    rf = stacks[f"refugia_{t}"][0]
                    pngs[f"refugia_{t}"] = map_png(rf, tr, f"Climate refugia: taxa whose habitat stays suitable, "
                                                           f"{SSP_LABEL[t.split('_')[0]]} {DECADES[t.split('_')[1]]}",
                                                   rings, cmap=CMAP_REFUGIA, vmin=0, vmax=max(int(rf.max()), 1),
                                                   label="number of taxa",
                                                   path=os.path.join(outdir, OUT_MAP_REFUGIA.format(tag=t)))
    else:
        warnings.append("no SDM runs for this area")

    # Art. 17 support table (HD species) and the BD / convention equivalent: one row per taxon that has suitable
    # habitat in the area or in its reference region. Every row says it is modelled supporting information.
    art17 = []
    for r in sp:
        if not r["present_now"] and not r.get("ref_suitable_area_km2"):
            continue
        art17.append({
            "instrument": "; ".join(r["instruments"]), "scientific_name": r["scientific_name"],
            "aphiaid": r["aphiaid"], "group": r["group"],
            "habitat_for_species_km2_in_area": r["suitable_area_km2"],
            "share_of_regional_habitat_pct": r["share_of_region_pct"],
            "projected_change_2050_pct_range": _range(r, "dec50"),
            "projected_change_2100_pct_range": _range(r, "dec100"),
            "future_prospects_indicator": r["future_prospects"],
            "confidence": r["confidence"],
            "status_of_information": "modelled supporting information (MPA Europe SDM); not an assessment",
        })
    write_csv(os.path.join(outdir, OUT_ART17_CSV), art17,
              ["instrument", "scientific_name", "aphiaid", "group", "habitat_for_species_km2_in_area",
               "share_of_regional_habitat_pct", "projected_change_2050_pct_range", "projected_change_2100_pct_range",
               "future_prospects_indicator", "confidence", "status_of_information"])

    # ---- habitats
    hdir = os.path.join(a.habitat_runs, aid) if a.habitat_runs else ""
    hsum = load_json(os.path.join(hdir, SUMMARY_JSON)) if hdir and os.path.exists(
        os.path.join(hdir, SUMMARY_JSON)) else None
    classes, prot_hab, bht = [], [], []
    if hsum:
        classes, prot_hab, bht = habitat_tables(ctx, hsum)
        # keep the raster code of each class (needed to colour the class map)
        eun_raw = ((hsum.get("diversity") or {}).get("eunis") or {}).get("classes", [])
        for c, raw in zip(classes, eun_raw):
            c["code"] = raw["code"]
        write_csv(os.path.join(outdir, OUT_HABITAT_TYPES_CSV), classes,
                  ["eunis_code", "label", "area_km2", "proportion", "msfd_broad_habitat_type",
                   "protected_habitat_ids", "protected_frameworks", "hd_annex_i", "possible_subtypes",
                   "not_inferable_hd"])
        write_csv(os.path.join(outdir, OUT_PROTECTED_HABITATS_CSV), prot_hab,
                  ["habitat_id", "framework", "code_original", "name", "priority", "match", "area_km2", "pct_of_aoi",
                   "eunis_classes"])
        write_csv(os.path.join(outdir, OUT_BROAD_HABITATS_CSV), bht,
                  ["msfd_broad_habitat_type", "area_km2", "pct_of_aoi"])
        het = heterogeneity(hsum)
        # Only candidates are counted as "listed habitat types present"; possible sub-types and types not inferable
        # from EUNIS are reported separately so they are visible but not over-counted.
        cand = [h for h in prot_hab if h["match"] == "candidate"]
        ind["sea_area_km2"] = (hsum.get("area") or {}).get("sea_area_km2")
        ind["heterogeneity"] = het
        ind["eunis_classes"] = len(classes)
        ind["protected_habitat_types_present"] = len(cand)
        ind["protected_habitat_types_by_framework"] = {
            fw: sum(1 for h in cand if h["framework"] == fw) for fw in sorted({h["framework"] for h in cand})}
        ind["hd_annex_i_types_present"] = sorted({h["code_original"] for h in cand if h["framework"] == "HD Annex I"})
        ind["barcelona_possible_subtypes"] = sum(1 for h in prot_hab if h["match"] == "possible sub-type")
        ind["hd_annex_i_not_inferable_from_eunis"] = sorted({h["code_original"] for h in prot_hab
                                                             if h["match"] == "not inferable"})
        prot_hab = cand
        ind["habitat_warnings"] = hsum.get("warnings", [])
        csum_path = os.path.join(a.habitat_runs, ctx_id, SUMMARY_JSON) if ctx_id else ""
        if csum_path and os.path.exists(csum_path):
            csum = load_json(csum_path)
            # The site / context comparison is only meaningful with identical parameters (diversity is scale-dependent).
            if habitat_params_key(csum) != habitat_params_key(hsum):
                warnings.append("context habitat run used different parameters: heterogeneity ratio not computed")
            else:
                ch = heterogeneity(csum)
                ind["context_heterogeneity"] = ch
                ratios = {}
                for scheme in CONTEXT_RATIO_SCHEMES:
                    if scheme in het and scheme in ch and ch[scheme]["effective_number"]:
                        ratios[scheme] = het[scheme]["effective_number"] / ch[scheme]["effective_number"]
                ind["heterogeneity_ratio_to_context"] = ratios
                # representativity: share of the context's EUNIS classes that occur in the site
                # (how much of the surrounding habitat variety the site contains)
                ctx_codes = {eunis_code(c["label"]) for c in (csum["diversity"].get("eunis") or {}).get("classes", [])}
                site_codes = {c["eunis_code"] for c in classes}
                if ctx_codes:
                    ind["eunis_representativity_pct"] = 100.0 * len(site_codes & ctx_codes) / len(ctx_codes)
                    ind["eunis_classes_in_context_not_in_site"] = sorted(ctx_codes - site_codes)
        scheme = (hsum.get("parameters") or {}).get("primary_scheme", DEFAULT_PRIMARY_SCHEME)
        hdiv = os.path.join(hdir, HABITAT_DIVERSITY_MAP.format(scheme=scheme))
        pngs["habitats"] = habitat_map(ctx, hdir, classes, rings, os.path.join(outdir, OUT_MAP_HABITATS))
        if os.path.exists(hdiv):
            rio = _rio()
            with rio.open(hdiv) as ds:
                sh = ds.read(HABITAT_SHANNON_BAND)
                trh, crs = ds.transform, ds.crs
                nd = ds.nodata
            sh = np.where(sh == nd, OUTPUT_NODATA, sh) if nd is not None else sh
            pngs["heterogeneity"] = map_png(sh, trh, "Habitat heterogeneity hotspots (moving-window Shannon)", rings,
                                            cmap=CMAP_HETEROGENEITY, vmin=0, label="Shannon H'",
                                            path=os.path.join(outdir, OUT_MAP_HETEROGENEITY),
                                            crs_is_geographic=False, extra_rings_proj=project_rings(rings, crs))
    else:
        warnings.append("no habitat diversity run for this area")

    # MSFD support table (D1/D6 broad habitat types + heterogeneity): extent of each broad habitat type and the
    # effective number of classes per scheme, with the source named in each row
    msfd = [{"msfd_criterion": "D6C5/D1C6 context: broad habitat type extent", "item": b["msfd_broad_habitat_type"],
             "value": b["area_km2"], "unit": "km2", "share_pct": b["pct_of_aoi"],
             "source": "EUSeaMap 2025 via BAT-marine_habitat_diversity (modelled)"} for b in bht]
    if hsum:
        for scheme, v in ind.get("heterogeneity", {}).items():
            msfd.append({"msfd_criterion": "habitat heterogeneity (supporting)", "item": f"{scheme} classes",
                         "value": v["effective_number"], "unit": "effective number of classes (exp H')",
                         "share_pct": None, "source": "BAT-marine_habitat_diversity"})
    write_csv(os.path.join(outdir, OUT_MSFD_CSV), msfd,
              ["msfd_criterion", "item", "value", "unit", "share_pct", "source"])

    # ---- eDNA
    ed = edna.get(aid) or {}
    det = ed.get("detections", [])
    if ed:
        write_csv(os.path.join(outdir, OUT_EDNA_DETECTIONS_CSV), det,
                  ["aphiaid", "scientific_name", "group", "instruments", "detected_as", "rank", "samples",
                   "samples_inside_area", "reads", "mean_identity_pct", "confidence", "modelled_suitable_at_samples",
                   "source"])
        write_csv(os.path.join(outdir, OUT_EDNA_SAMPLES_CSV), ed["samples"],
                  ["sample", "latitude", "longitude", "date", "site", "reads", "inside_area"])
        ind["edna_samples"] = len(ed["samples"])
        ind["edna_samples_inside_area"] = sum(1 for s in ed["samples"] if s["inside_area"])
        ind["edna_protected_taxa_detected"] = len(det)
        ind["edna_protected_taxa_detected_inside_area"] = sum(1 for d in det if d["samples_inside_area"])
        ind["edna_detections_outside_modelled_habitat"] = sum(
            1 for d in det if d["modelled_suitable_at_samples"].startswith(("NO", "partly")))
        if ed["samples"]:
            pngs["edna"] = edna_map(ed, det, rings, os.path.join(outdir, OUT_MAP_EDNA))

    # ---- temporal trends
    tr = trends.get(aid)
    if tr:
        ind["trends_headline"] = trend_headline(tr["summary"])
        ind["trends_protected_taxa"] = len(tr["protected"])
        if tr["protected"]:
            write_csv(os.path.join(outdir, OUT_TRENDS_CSV), tr["protected"])

    # ---- assessability gaps: protected taxa this route cannot assess here (need other evidence)
    gaps = assessability_gaps(ctx, runs)
    write_csv(os.path.join(outdir, OUT_GAPS_CSV), gaps,
              ["aphiaid", "scientific_name", "group", "instruments", "reason"])
    ind["protected_taxa_not_assessable_by_sdm"] = len(gaps)
    ind["warnings"] = warnings

    with open(os.path.join(outdir, OUT_INDICATORS_JSON), "w", encoding="utf-8") as fh:
        json.dump(jsonable(ind), fh, indent=2, ensure_ascii=False)
    flat = flatten(ind)
    write_csv(os.path.join(outdir, OUT_INDICATORS_CSV), [{"indicator": k, "value": v} for k, v in flat.items()],
              ["indicator", "value"])
    brief(ctx, aid, ind, sp, prot_hab, bht, det, tr, pngs, scen, outdir)
    return ind


def _diff_png(diff, tr, title, rings, lim, path):
    """Map of the change in protected-taxa richness: diverging colours centred on 0 (red = taxa lost, blue = gained),
    symmetric limits +-lim so equal gains and losses look equally strong."""
    plt = _plt()
    h, w = diff.shape
    x0, y0 = tr.c, tr.f
    x1, y1 = x0 + tr.a * w, y0 + tr.e * h
    fig, ax = plt.subplots(figsize=MAP_FIGSIZE, dpi=MAP_DPI)
    im = ax.imshow(np.ma.masked_invalid(diff), extent=(x0, x1, y1, y0), cmap=CMAP_CHANGE, vmin=-lim, vmax=lim,
                   interpolation="nearest")
    cb = fig.colorbar(im, ax=ax, shrink=0.8)
    cb.set_label("taxa gained (+) / lost (-)", fontsize=MAP_FONT_LABEL)
    for r in rings:
        ax.plot(r[:, 0], r[:, 1], color=MAP_OUTLINE_COLOUR_DIFF, lw=MAP_OUTLINE_WIDTH)
    xs = [x0, x1] + [float(v) for r in rings for v in r[:, 0]]
    ys = [y0, y1] + [float(v) for r in rings for v in r[:, 1]]
    ax.set_xlim(min(xs) - MAP_DIFF_PAD_DEG, max(xs) + MAP_DIFF_PAD_DEG)
    ax.set_ylim(min(ys) - MAP_DIFF_PAD_DEG, max(ys) + MAP_DIFF_PAD_DEG)
    ax.set_title(title, fontsize=MAP_FONT_TITLE)
    ax.tick_params(labelsize=MAP_FONT_TICK)
    ax.set_aspect(1 / max(math.cos(math.radians((y0 + y1) / 2)), MIN_COS_LAT))
    fig.text(0.01, 0.005, "Black line: area boundary. Modelled data, see caveats.", fontsize=MAP_FONT_NOTE,
             color=MAP_NOTE_COLOUR)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    with open(path, "wb") as fh:
        fh.write(buf.getvalue())
    plt.close(fig)
    return buf.getvalue()


def edna_map(ed, det, rings, path):
    """eDNA sample points (coloured by number of protected taxa detected) with the area outline."""
    plt = _plt()
    pts = [s for s in ed["samples"] if s["latitude"] is not None and s["longitude"] is not None]
    fig, ax = plt.subplots(figsize=MAP_FIGSIZE, dpi=MAP_DPI)
    for r in rings:
        ax.plot(r[:, 0], r[:, 1], color=MAP_OUTLINE_COLOUR, lw=MAP_OUTLINE_WIDTH, label="area boundary")
    xs = [s["longitude"] for s in pts]
    ys = [s["latitude"] for s in pts]
    cs = [s.get("protected_taxa", 0) for s in pts]
    sc = ax.scatter(xs, ys, c=cs, cmap=CMAP_RICHNESS, s=60, edgecolor="k", zorder=3, vmin=0)
    for s in pts:
        ax.annotate(s["sample"], (s["longitude"], s["latitude"]), fontsize=MAP_FONT_NOTE, xytext=(3, 3),
                    textcoords="offset points")
    cb = fig.colorbar(sc, ax=ax, shrink=0.8)
    cb.set_label("protected taxa detected", fontsize=MAP_FONT_LABEL)
    allx = xs + [float(v) for r in rings for v in r[:, 0]]
    ally = ys + [float(v) for r in rings for v in r[:, 1]]
    if allx:
        pad = EDNA_MAP_PAD_DEG
        ax.set_xlim(min(allx) - pad, max(allx) + pad)
        ax.set_ylim(min(ally) - pad, max(ally) + pad)
        ax.set_aspect(1 / max(math.cos(math.radians(sum(ally) / len(ally))), MIN_COS_LAT))
    ax.set_title("eDNA samples and protected detections", fontsize=MAP_FONT_TITLE)
    ax.tick_params(labelsize=MAP_FONT_TICK)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    with open(path, "wb") as fh:
        fh.write(buf.getvalue())
    plt.close(fig)
    return buf.getvalue()


# Area of a latitude band on the WGS84 ellipsoid uses the authalic latitude function q(phi) (Snyder 1987, eq. 3-12);
# the band area is |q(phi1) - q(phi2)| * a^2 / 2 per radian of longitude. Same method as the SDM BAT, so km2 here
# match its summary.json areas.
def _cell_area_km2(tr, shape):
    """Area of each cell of a regular EPSG:4326 grid on the WGS84 ellipsoid (zone formula), km2."""
    a, f = WGS84_A, WGS84_F
    e = math.sqrt(f * (2 - f))
    h, w = shape
    lat_edges = np.radians(tr.f + tr.e * np.arange(h + 1))

    def q(phi):
        s = np.sin(phi)
        return (1 - e * e) * (s / (1 - e * e * s * s) - np.log((1 - e * s) / (1 + e * s)) / (2 * e))

    zone = np.abs(q(lat_edges[:-1]) - q(lat_edges[1:])) * a * a / 2 * math.radians(abs(tr.a))
    return np.repeat((zone / 1e6)[:, None], w, axis=1)


def _range(r, dec):
    """'-35 to +4': the range of % change over the SSPs for one period (Art. 17 table)."""
    lo, hi = r.get(f"pct_change_min_{dec}"), r.get(f"pct_change_max_{dec}")
    if lo is None:
        return ""
    return f"{lo:+.0f} to {hi:+.0f}"


def assessability_gaps(ctx: Context, runs: dict) -> list[dict]:
    """Protected taxa without an SDM result for this area, and why (no SDM, ESM-only, or no run)."""
    out = []
    for r in ctx.species:
        tid = (r.get("mpaeu_taxonid") or r["aphiaid"]).strip()
        reason = ""
        if not truthy(r.get("has_mpaeu_sdm")):
            reason = "no MPA Europe SDM"
        else:
            meta = ctx.sdm_species.get(tid)
            if meta is not None and not any(m in (meta.get("methods") or "") for m in READABLE_SDM_MODELS):
                reason = "only an ESM model (not readable by BAT-SDM_MPAEU)"
            elif runs and tid not in runs:
                reason = "SDM exists but no run for this area (batch incomplete or failed)"
        if reason:
            out.append({"aphiaid": r["aphiaid"], "scientific_name": r["scientific_name"], "group": r.get("group"),
                        "instruments": instruments_of(r), "reason": reason})
    return out


def flatten(d, prefix=""):
    """Nested indicators -> flat {"heterogeneity.combined.shannon": value} for indicators.csv."""
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        elif isinstance(v, list):
            out[key] = "; ".join(" ".join(map(str, x)) if isinstance(x, (list, tuple)) else str(x) for x in v)
        else:
            out[key] = v
    return out


# --------------------------------------------------------------------------------------------- HTML brief
# Style of the brief and the dashboard: colour tokens with a dark-mode variant, a narrow reading column,
# tiles for key numbers, scrollable tables, an amber caveat box.
CSS = """
:root{--bg:#f6f8f8;--fg:#13222a;--muted:#5b6d74;--line:#d6e0e2;--card:#fff;--acc:#0f6f78;--warn:#9a5b00;
--warnbg:#fbf0dc;--hi:#2f7a3b;--lo:#a3302a}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0d1619;--fg:#dce8ea;--muted:#93a8ae;
--line:#26393f;--card:#132126;--acc:#5cc3cc;--warn:#e8b260;--warnbg:#33270f;--hi:#86d093;--lo:#ec8a83}}
:root[data-theme="dark"]{--bg:#0d1619;--fg:#dce8ea;--muted:#93a8ae;--line:#26393f;--card:#132126;--acc:#5cc3cc;
--warn:#e8b260;--warnbg:#33270f;--hi:#86d093;--lo:#ec8a83}
body{background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,"Segoe UI",sans-serif;margin:0}
.wrap{max-width:1040px;margin:0 auto;padding:24px 16px 48px;display:grid;gap:22px}
h1{font-size:1.6rem;margin:0}h2{font-size:1.15rem;margin:0 0 8px}p{margin:0;max-width:78ch}
.muted{color:var(--muted)}.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}
.tile b{display:block;font-size:1.5rem;font-variant-numeric:tabular-nums}.tile span{color:var(--muted);font-size:.82rem}
.maps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:10px}
.maps img{width:100%;height:auto;background:#fff;border:1px solid var(--line);border-radius:6px}
.tbl{overflow-x:auto;border:1px solid var(--line);border-radius:6px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:.84rem}th,td{padding:5px 8px;border-bottom:1px solid var(--line);
text-align:left;vertical-align:top}th{background:var(--bg);font-weight:600}td.n{text-align:right;
font-variant-numeric:tabular-nums;white-space:nowrap}.caveat{background:var(--warnbg);border-left:3px solid var(--warn);
padding:10px 14px;border-radius:0 6px 6px 0}.caveat ul{margin:6px 0 0;padding-left:18px}
.c-high{color:var(--hi);font-weight:600}.c-low{color:var(--lo);font-weight:600}a{color:var(--acc)}
footer{font-size:.78rem;color:var(--muted);border-top:1px solid var(--line);padding-top:10px}
"""


def _n(v, nd=0):
    """Number for display: thousands separators, `nd` decimals for floats, an en dash for missing values."""
    if v is None or v == "":
        return "–"
    if isinstance(v, (int, np.integer)):
        return f"{v:,}"
    if isinstance(v, float):
        return f"{v:,.{nd}f}"
    return html.escape(str(v))


def _table(rows, cols, num=()):
    """HTML table of `rows` with columns [(key, header), ...]; keys in `num` are right-aligned numbers and the
    'confidence' column is coloured."""
    h = "".join(f"<th>{html.escape(c[1])}</th>" for c in cols)
    body = []
    for r in rows:
        tds = []
        for k, _ in cols:
            v = r.get(k)
            if isinstance(v, (list, tuple)):
                v = "; ".join(map(str, v))
            cls = ' class="n"' if k in num else ""
            if k == "confidence":
                cls = f' class="c-{v}"'
            tds.append(f"<td{cls}>{_n(v, 1) if isinstance(v, float) else html.escape(str(v if v is not None else ''))}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def brief(ctx, aid, ind, sp, prot_hab, bht, det, tr, pngs, scen, outdir):
    """Write brief.html: the one-page area brief for a non-specialist reader.

    Order: header, caveats ("Read this first"), key-number tiles, maps, the 10 most exposed taxa, candidate
    habitat types, MSFD broad habitat types, eDNA, trends, footer with files and licences. Sections without data
    are left out."""
    meta = ctx.aois[aid]
    present = [r for r in sp if r["present_now"]]
    at_risk = sorted([r for r in present if r.get("pct_change_min_dec50") is not None],
                     key=lambda r: min(x for x in (r.get("pct_change_min_dec50"), r.get("pct_change_min_dec100"))
                                       if x is not None))[:BRIEF_TOP_AT_RISK]
    tiles = [
        (ind.get("protected_taxa_with_suitable_habitat_now"),
         f"protected taxa with suitable habitat now (of {ind.get('sdm_taxa_assessed', 0) - ind.get('sdm_taxa_outside_model_extent', 0)}"
         f" whose modelled range reaches the area; {ind.get('sdm_taxa_assessed', 0)} modelled in total)"),
    ]
    k50 = "taxa_losing_gt50pct_dec50_any_ssp"
    if k50 in ind:
        tiles.append((ind[k50], "lose > 50 % of suitable habitat by 2050 under at least one scenario"))
    k100 = "taxa_losing_gt50pct_dec100_any_ssp"
    if k100 in ind:
        tiles.append((ind[k100], "lose > 50 % by 2100 under at least one scenario"))
    if "protected_habitat_types_present" in ind:
        tiles.append((ind["protected_habitat_types_present"], "listed habitat types: candidates from EUNIS classes"))
    het = (ind.get("heterogeneity") or {}).get("combined")
    if het:
        tiles.append((round(het["effective_number"], 1), "effective number of habitat classes (combined)"))
    ratio = (ind.get("heterogeneity_ratio_to_context") or {}).get("combined")
    if ratio:
        tiles.append((f"{ratio:.2f}×", "heterogeneity relative to the surrounding context box"))
    if det:
        tiles.append((len(det), "protected taxa detected by eDNA"))
    tiles.append((ind.get("protected_taxa_not_assessable_by_sdm"), "listed taxa that cannot be assessed with SDMs"))
    tiles_html = "".join(f'<div class="tile"><b>{_n(v)}</b><span>{html.escape(t)}</span></div>' for v, t in tiles)

    maps_html = "".join(png_tag(pngs.get(k), k) for k in
                        ["richness_current"] + [f"richness_change_{t}" for t in scen] + [f"refugia_{t}" for t in scen]
                        + ["habitats", "heterogeneity", "edna"])
    risk_cols = [("scientific_name", "Taxon"), ("instruments", "Listed under"), ("suitable_area_km2", "Suitable now, km²"),
                 ("share_of_region_pct", "% of regional habitat"), ("pct_change_min_dec50", "2050 worst %"),
                 ("pct_change_max_dec50", "2050 best %"), ("pct_change_min_dec100", "2100 worst %"),
                 ("future_prospects", "Future prospects"), ("confidence", "Confidence")]
    hab_cols = [("habitat_id", "Id"), ("framework", "Framework"), ("name", "Habitat type"), ("area_km2", "km²"),
                ("pct_of_aoi", "% of area")]
    bht_cols = [("msfd_broad_habitat_type", "MSFD broad habitat type"), ("area_km2", "km²"), ("pct_of_aoi", "% of area")]
    sections = []
    if at_risk:
        sections.append(f"<section><h2>Protected taxa most exposed to climate change</h2>"
                        f"<p class='muted'>The {BRIEF_TOP_AT_RISK} taxa with the largest projected loss of suitable "
                        f"habitat in the area "
                        f"(worst scenario). Full table: species_indicators.csv; reporting format: art17_support.csv."
                        f"</p>{_table(at_risk, risk_cols, num={'suitable_area_km2', 'share_of_region_pct', 'pct_change_min_dec50', 'pct_change_max_dec50', 'pct_change_min_dec100'})}</section>")
    if prot_hab:
        ni = ind.get("hd_annex_i_not_inferable_from_eunis") or []
        sub = ind.get("barcelona_possible_subtypes") or 0
        extra = (f" Not inferable from EUNIS (defined by coastal landform or caves; check national maps): Annex I "
                 f"{', '.join(ni)}." if ni else "") + \
                (f" {sub} Barcelona reference-list sub-types fall under the mapped classes but cannot be resolved at "
                 f"this scale (protected_habitat_types.csv, match = possible sub-type)." if sub else "")
        sections.append(f"<section><h2>Listed habitat types: candidates</h2><p class='muted'>EUSeaMap EUNIS classes "
                        f"matched to the EUNIS codes of the protected lists. A candidate means the seabed type of the "
                        f"listed habitat is mapped here, not that the listed habitat is confirmed.{html.escape(extra)}"
                        f"</p>{_table(prot_hab[:BRIEF_MAX_HABITATS], hab_cols, num={'area_km2', 'pct_of_aoi'})}"
                        f"</section>")
    if bht:
        sections.append(f"<section><h2>MSFD broad habitat types</h2>{_table(bht, bht_cols, num={'area_km2', 'pct_of_aoi'})}"
                        f"</section>")
    if det:
        sections.append("<section><h2>eDNA: protected taxa detected</h2>" + _table(
            det, [("scientific_name", "Taxon"), ("instruments", "Listed under"), ("samples", "Samples"),
                  ("samples_inside_area", "Samples inside area"), ("reads", "Reads"),
                  ("mean_identity_pct", "Identity %"), ("confidence", "Confidence"),
                  ("modelled_suitable_at_samples", "In modelled suitable habitat?")],
            num={"samples", "samples_inside_area", "reads", "mean_identity_pct"})
            + f"<p class='muted'>{ind.get('edna_samples_inside_area', 0)} of {ind.get('edna_samples', 0)} samples lie "
              f"inside the area. A 'NO' or 'partly' means the taxon was detected where the model says the habitat is "
              f"not suitable: review the identification, the model, or a possible range shift.</p></section>")
    if tr:
        rows = [{"metric": m, "value": v} for m, v in ind.get("trends_headline", [])]
        sections.append("<section><h2>Observed trends (occurrence records)</h2>"
                        + (_table(rows, [("metric", "Metric"), ("value", "Trend")]) if rows else
                           "<p class='muted'>See the temporal-trends outputs.</p>")
                        + _table([r for r in tr["protected"]
                                  if r.get("status") in ("winner", "loser")][:BRIEF_MAX_TREND_TAXA],
                                 [("scientific_name", "Taxon"), ("instruments", "Listed under"),
                                  ("status", "Status"), ("sen_slope_per_decade", "Reporting-rate slope per decade"),
                                  ("mk_p", "p"), ("n_records", "Records")],
                                 num={"sen_slope_per_decade", "mk_p", "n_records"})
                        + f"<p class='muted'>{ind.get('trends_protected_taxa', 0)} protected taxa have records in the "
                          f"area; winners and losers are those with a significant trend in reporting rate (Mann-Kendall,"
                          f" Sen's slope). All rows: trends_protected_taxa.csv.</p></section>")
    cav_keys = ["role", "sdm", "scenario", "eusm", "heterogeneity", "legal"] + (["edna"] if det else []) + \
               (["trends"] if tr else [])
    caveats = "".join(f"<li>{html.escape(CAVEATS[k])}</li>" for k in cav_keys)
    conf = ind.get("confidence_counts") or {}
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Area brief {html.escape(aid)}</title>
<style>{CSS}</style></head><body><div class="wrap">
<header><p class="muted">BMD marine BATs · area brief · generated {datetime.now(timezone.utc):%Y-%m-%d}</p>
<h1>{html.escape(meta.get('name', aid))}</h1>
<p class="muted">{html.escape(aid)} · {html.escape(meta.get('kind', ''))}{' · ' + _n(fnum(meta.get('area_ha_official')) / 100, 0) + ' km² (official)' if fnum(meta.get('area_ha_official')) else ''}
· reference region {html.escape(meta.get('reference_aoi') or '–')} · {html.escape(meta.get('note', ''))}</p></header>
<div class="caveat"><b>Read this first.</b><ul>{caveats}</ul></div>
<section><h2>Key numbers</h2><div class="tiles">{tiles_html}</div>
<p class="muted">Confidence of the species results present today: high {conf.get('high', 0)}, medium
{conf.get('medium', 0)}, low {conf.get('low', 0)} (rules in README.md).</p></section>
<section><h2>Maps</h2><div class="maps">{maps_html}</div></section>
{''.join(sections)}
<footer><p>Data files in this folder: indicators.csv/json, species_indicators.csv, art17_support.csv,
msfd_support.csv, habitat_types.csv, protected_habitat_types.csv, msfd_broad_habitat_types.csv,
assessability_gaps.csv and GeoTIFF layers (richness_*, refugia_*) for GIS.</p>
<p>{'<br>'.join(html.escape(x) for x in LICENCE_LINES)}</p>
<p>Generated by BAT-Policy policy_aggregator.py {VERSION}. Supporting information only.</p></footer>
</div></body></html>"""
    with open(os.path.join(outdir, OUT_BRIEF_HTML), "w", encoding="utf-8") as fh:
        fh.write(page)


# --------------------------------------------------------------------------------------------- network level
def network_outputs(ctx: Context, inds: dict) -> list[dict]:
    """Use case B: compare candidate/existing sites; complementarity in protected taxa and habitat types.

    'Unique' = present in this area and in none of the other areas of the run, i.e. what this area adds to the set.
    The sets are read back from the CSVs just written, so the table matches the per-area files exactly."""
    rows = []
    sets = {}
    for aid, ind in inds.items():
        p = os.path.join(ctx.a.output_dir, aid, OUT_SPECIES_CSV)
        taxa = {r["aphiaid"] for r in read_csv(p) if truthy(r["present_now"])} if os.path.exists(p) else set()
        hp = os.path.join(ctx.a.output_dir, aid, OUT_PROTECTED_HABITATS_CSV)
        habs = {r["habitat_id"] for r in read_csv(hp) if r.get("match") == "candidate"} if os.path.exists(hp) else set()
        sets[aid] = (taxa, habs)
    for aid, ind in inds.items():
        taxa, habs = sets[aid]
        others_t = set().union(*[v[0] for k, v in sets.items() if k != aid]) if len(sets) > 1 else set()
        others_h = set().union(*[v[1] for k, v in sets.items() if k != aid]) if len(sets) > 1 else set()
        het = (ind.get("heterogeneity") or {}).get("combined") or {}
        rows.append({
            "aoi_id": aid, "name": ind.get("name"), "role": ind.get("role"),
            "sea_area_km2": ind.get("sea_area_km2"),
            "protected_taxa_suitable_now": len(taxa),
            "taxa_unique_to_this_area": len(taxa - others_t),
            "taxa_losing_gt50pct_2050_any_ssp": ind.get("taxa_losing_gt50pct_dec50_any_ssp"),
            "median_pct_change_ssp245_2050": ind.get("median_pct_change_ssp245_dec50"),
            "median_pct_change_ssp585_2050": ind.get("median_pct_change_ssp585_dec50"),
            "protected_habitat_types": len(habs), "habitat_types_unique_to_this_area": len(habs - others_h),
            "heterogeneity_effective_number_combined": het.get("effective_number"),
            "heterogeneity_shannon_combined": het.get("shannon"),
        })
    return rows


def dashboard(ctx: Context, inds: dict, net: list[dict]) -> None:
    """index.html: links to every area brief and the comparison table. Static, so it can be hosted anywhere."""
    cols = [("aoi_id", "Area"), ("name", "Name"), ("role", "Role"), ("sea_area_km2", "Sea km²"),
            ("protected_taxa_suitable_now", "Protected taxa now"), ("taxa_unique_to_this_area", "Unique taxa"),
            ("taxa_losing_gt50pct_2050_any_ssp", ">50 % loss by 2050"),
            ("median_pct_change_ssp245_2050", "Median % change SSP2-4.5 2050"),
            ("protected_habitat_types", "Listed habitat types"),
            ("heterogeneity_effective_number_combined", "Heterogeneity (eff. no.)")]
    rows = []
    for r in net:
        r = dict(r)
        r["aoi_id"] = r["aoi_id"]
        rows.append(r)
    links = "".join(f'<li><a href="{html.escape(a)}/brief.html">{html.escape(i.get("name") or a)}</a> '
                    f'<span class="muted">({html.escape(a)}, {html.escape(i.get("role") or "")})</span></li>'
                    for a, i in inds.items())
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>BAT policy dashboard</title>
<style>{CSS}</style></head><body><div class="wrap">
<header><p class="muted">BMD marine BATs · generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC</p>
<h1>Protected features and climate exposure by area</h1>
<p class="muted">Precomputed from the BAT outputs. Each area has a one-page brief with maps, tables and caveats.</p></header>
<div class="caveat"><b>Supporting information only.</b><ul><li>{html.escape(CAVEATS['sdm'])}</li>
<li>{html.escape(CAVEATS['scenario'])}</li><li>{html.escape(CAVEATS['heterogeneity'])}</li></ul></div>
<section><h2>Area briefs</h2><ul>{links}</ul></section>
<section><h2>Comparison (use case B)</h2>{_table(rows, cols, num={c[0] for c in cols[3:]})}
<p class="muted">Unique = present in this area and in none of the other areas listed. network_comparison.csv has the
same table.</p></section>
<footer><p>{'<br>'.join(html.escape(x) for x in LICENCE_LINES)}</p></footer></div></body></html>"""
    with open(os.path.join(ctx.a.output_dir, OUT_DASHBOARD_HTML), "w", encoding="utf-8") as fh:
        fh.write(page)


# --------------------------------------------------------------------------------------------- CLI
# --------------------------------------------------------------------------------------- BAT-Viewer site brief
# BAT-Viewer (src/BAT-Viewer, PLAN.md D9) feeds the policy briefs: for each "--viewer SITE=FOLDER" the site_viewer.py
# outputs are turned into brief.json (structured, read by the BAT-Viewer UI, which renders it as HTML and PDF) and
# brief.md. This mode does not need the SDM / habitat runs of the pilot; it is the prototype of the integration.
OUT_VIEWER_DIR = "viewer"                     # <output-dir>/viewer/<SITE>/brief.json, brief.md
VIEWER_BRIEF_MAX_ROWS = 12                    # rows per table in the brief
VIEWER_CREDITS = [                            # data credits of a BAT-Viewer brief (not the SDM pilot's LICENCE_LINES)
    "Occurrence records: OBIS (IOC-UNESCO) and GBIF.org; licences per dataset (CC0, CC BY, CC BY-NC), see the "
    "dashboard's Data quality tab.",
    "Taxonomy and non-indigenous status: WoRMS / WRiMS (World Register of (Introduced) Marine Species), CC BY 4.0.",
    "Seabed habitats: EMODnet Seabed Habitats EUSeaMap 2025, CC BY 4.0; EUNIS 2022 <-> Annex I crosswalk: EEA "
    "(R package eunis.habitats, CC0).",
    "Natura 2000 boundaries: EEA Natura 2000 data via EMODnet Human Activities.",
    "Lists: Habitats and Birds Directives (EUR-Lex), OSPAR, Barcelona Convention, HELCOM; Union list of invasive "
    "alien species (Regulation (EU) 1143/2014) via the INBO/TrIAS GBIF checklist.",
]
VIEWER_REQUIRED = ("summary.json", "species_conservation.csv", "annex1_types.csv", "ias_species.csv",
                   "nis_species.csv", "habitat_area.csv")   # module tables (msfd, wfd, nrl, gbf) are optional
# Policy frameworks of the brief, in milestone order (PLAN.md section 2)
VIEWER_FRAMEWORKS = [
    ("ias", "MS24", "Invasive alien species (Regulation (EU) 1143/2014)"),
    ("msfd_wfd", "MS25", "Marine Strategy Framework Directive and Water Framework Directive"),
    ("hd_bd", "MS26", "Habitats Directive and Birds Directive"),
    ("nrl_gbf", "MS27", "Nature Restoration Regulation, EU Biodiversity Strategy 2030 and Kunming-Montreal GBF"),
]


def _rows(path: str, n: int | None = None) -> list[dict]:
    rows = read_csv(path) if os.path.exists(path) else []
    return rows[:n] if n else rows


def viewer_brief(site: str, folder: str, outdir: str) -> dict:
    """Write <outdir>/viewer/<site>/brief.json and brief.md from one BAT-Viewer run folder; return the brief."""
    miss = [f for f in VIEWER_REQUIRED if not os.path.exists(os.path.join(folder, f))]
    if miss:
        raise NotFound(f"{folder} is not a BAT-Viewer output folder (missing {', '.join(miss)})")
    s = load_json(os.path.join(folder, "summary.json"))
    if s.get("site", {}).get("code") != site:
        raise InputError(f"--viewer {site}={folder}: the folder holds site {s.get('site', {}).get('code')}")
    k, p, st = s.get("kpis", {}), s.get("parameters", {}), s.get("site", {})
    y0, y1 = p.get("start_year"), p.get("end_year")
    f = lambda name: os.path.join(folder, name)  # noqa: E731
    cons = _rows(f("species_conservation.csv"))
    a1 = _rows(f("annex1_types.csv"))
    ias = _rows(f("ias_species.csv"))
    nis = [r for r in _rows(f("nis_species.csv")) if r.get("nis_status") == "alien in region"]
    hab = _rows(f("habitat_area.csv"))
    quality = {}
    for r in _rows(f("cleaning_log.csv")):
        quality.setdefault(r["source"], []).append(r)
    recent = [r for r in cons if truthy(r.get("recent"))]
    hd = [r for r in cons if (r.get("hd_annex") or "").strip()]
    bd = [r for r in cons if truthy(r.get("bd_annex_i"))]
    new_nis = [r for r in nis if truthy(r.get("new_in_period"))]
    a1_single = [r for r in a1 if (fnum(r.get("area_single_km2")) or 0) > 0]
    mapped = fnum(k.get("mapped_share_pct")) or 0.0
    dash = load_json(f("dashboard.json")) if os.path.exists(f("dashboard.json")) else {}
    qual = {q["indicator"]: q["value"] for q in dash.get("sampling", {}).get("quality", [])}
    linked = next((v for kk, v in qual.items() if kk.startswith("Records linked")), None)
    unc = next((v for kk, v in qual.items() if kk.startswith("Records with uncertainty <")), None)

    def sp(r):
        return r.get("species", "")
    headline = [
        f"{k.get('species', 0)} marine species in {k.get('records', 0):,} cleaned OBIS/GBIF records, {y0}–{y1}.",
        f"{len(cons)} species on an EU or regional list ({len(hd)} Habitats Directive, {len(bd)} Birds Directive "
        f"Annex I); {len(recent)} recorded in the last {6} years.",
        f"{len(ias)} Union-list invasive alien species and {len(nis)} marine non-indigenous species recorded"
        + (f"; {len(new_nis)} of them have their first record of the period in the last 6 years (first record "
           f"after {y0}, not the arrival year)." if nis else "."),
        f"EUSeaMap maps {k.get('eunis_classes', 0)} EUNIS habitat types over {mapped:.0f} % of the site; "
        f"{len(a1)} Annex I types are possible by the EEA crosswalk ({len(a1_single)} as single candidates).",
    ]
    sections = []
    for fid, ms, title in VIEWER_FRAMEWORKS:
        sec = {"id": fid, "milestone": ms, "title": title, "status": "done", "findings": [], "tables": [],
               "confidence": ""}
        if fid == "ias":
            sec["findings"] = [
                (f"Union-list species recorded: {', '.join(sp(r) + ' (first ' + r['first_year'] + ')' for r in ias)}."
                 if ias else "No species of the Union list was recorded in the site in the period."),
                f"Marine non-indigenous species (alien in the site's region according to WoRMS/WRiMS): {len(nis)}; "
                f"first record of the period in the last 6 years (after {y0}): "
                f"{', '.join(sp(r) for r in new_nis) if new_nis else 'none'}."]
            sec["tables"] = [{"title": "Non-indigenous species", "columns": ["species", "class", "records",
                                                                             "first_year", "last_year", "union_list"],
                              "rows": nis[:VIEWER_BRIEF_MAX_ROWS]}]
            sec["confidence"] = ("A 'first record' is the first record in the downloaded period, not the year of "
                                 "arrival; detection depends on sampling effort.")
        elif fid == "hd_bd":
            sdf = _rows(f("sdf_species.csv"))
            a17 = [r for r in _rows(f("art17_habitats.csv")) if truthy(r.get("site_country"))]
            mapped = [r for r in a1 if (fnum(r.get("area_mapped_km2")) or 0) > 0]
            sec["findings"] = [
                f"{len(hd)} Habitats Directive species and {len(bd)} Birds Directive Annex I species recorded; "
                f"{len(recent)} of all listed species have records in the last 6 years.",
                ("Annex I types mapped by EMODnet Annex I maps (main source where a map exists): " + "; ".join(
                    f"{r['code']} {r['habitat']} {float(r['area_mapped_km2']):.1f} km²" for r in mapped) + ".")
                if mapped else "No EMODnet Annex I habitat map covers this site.",
                ("Annex I candidates from the EUNIS crosswalk only: " + "; ".join(
                    f"{r['code']} (max {float(r['area_max_km2']):.1f} km²)" for r in a1
                    if r not in mapped and (fnum(r.get("area_max_km2")) or 0) > 0) + ".")
                if [r for r in a1 if r not in mapped and (fnum(r.get("area_max_km2")) or 0) > 0] else
                "No further Annex I candidates from the crosswalk.",
                (f"Standard Data Form: {sum(r['status'] == 'reported and recorded' for r in sdf)} reported species "
                 f"recorded, {sum(r['status'] == 'reported, not recorded' for r in sdf)} reported but not recorded, "
                 f"{sum(r['status'] == 'recorded, not reported' for r in sdf)} listed species recorded but not "
                 "reported.") if sdf else "Standard Data Form species not in the bundled extract.",
                ("Art. 17 status of these habitat types in the site's country: " + "; ".join(
                    sorted({f"{r['code']} {r['region']} {r['status_ms']}" for r in a17 if r.get("status_ms")})) + ".")
                if a17 else "No Art. 17 habitat status for the site's country in the EMODnet layers."]
            sec["tables"] = [{"title": "Listed species", "columns": ["species", "listing", "records", "last_year"],
                              "rows": cons[:VIEWER_BRIEF_MAX_ROWS]},
                             {"title": "Standard Data Form species not recorded", "columns": ["species", "group",
                                                                                              "population_type"],
                              "rows": [r for r in sdf if r["status"] == "reported, not recorded"][:VIEWER_BRIEF_MAX_ROWS]}]
            sec["confidence"] = ("Crosswalk candidates are not confirmed occurrences; mapped Annex I areas come from "
                                 "survey-based maps of varying confidence. 'Not recorded' is not 'absent'.")
        elif fid == "msfd_wfd":
            grp = _rows(f("msfd_species_groups.csv"))
            cyc = _rows(f("nis_per_cycle.csv"))
            bht = _rows(f("msfd_broad_habitats.csv"))
            prs = _rows(f("pressures.csv"))
            wfd = _rows(f("wfd_water_bodies.csv"))
            if not (grp or wfd):
                sec["status"] = "not run"
            sec["findings"] = [
                "D1 species groups: " + ", ".join(f"{r['msfd_group']} {r['species']} ({r['listed_species']} listed)"
                                                 for r in grp if int(r["species"]) > 0) + "." if grp else
                "D1 species groups not computed.",
                ("D2 non-indigenous species first recorded per assessment cycle: " + "; ".join(
                    f"{r['cycle']}: {r['nis_first_recorded']}" for r in cyc) + ".") if cyc else "D2 not computed.",
                ("D6 broad habitat types: " + "; ".join(f"{r['bht']} {float(r['share_pct']):.0f} %"
                                                        for r in bht[:5]) + ".") if bht else "D6 not computed.",
                ("Human activities overlapping the site: " + "; ".join(
                    f"{r['pressure']} ({r['features']})" for r in prs) + ".") if prs else
                "No EMODnet human-activity feature overlaps the site.",
                ("WFD water bodies: " + "; ".join(f"{r['water_body']} ecological {r['ecological_status']}, chemical "
                                                  f"{r['chemical_status']}" for r in wfd) + ".") if wfd else
                "No WFD water body data for this site (offshore, or the EEA WISE source is not yet available)."]
            sec["tables"] = [{"title": "Non-indigenous species per assessment cycle",
                              "columns": ["cycle", "nis_first_recorded", "records_all_species"], "rows": cyc}]
            sec["confidence"] = ("D2 counts the first record of each species in the downloaded period and depends on "
                                 "sampling effort; it is not the MSFD D2C1 assessment. Pressures are context only.")
        elif fid == "nrl_gbf":
            grp = _rows(f("nrl_habitat_groups.csv"))
            spn = [r for r in _rows(f("nrl_species.csv")) if truthy(r.get("recorded"))]
            gbf = _rows(f("gbf_indicators.csv"))
            if not (grp or gbf):
                sec["status"] = "not run"
            sec["findings"] = [
                ("Nature Restoration Regulation Annex II habitat groups: " + "; ".join(
                    f"{r['group']} {max(fnum(r['area_eunis_km2']) or 0, fnum(r['area_mapped_km2']) or 0):.1f} km²"
                    for r in grp if max(fnum(r['area_eunis_km2']) or 0, fnum(r['area_mapped_km2']) or 0) > 0) + ".")
                if grp else "NRR habitat groups not computed.",
                ("Annex III species recorded: " + ", ".join(r["species"] for r in spn) + ".") if spn else
                "No Annex III species recorded.",
                ("GBF / 30 % context: " + "; ".join(f"{r['indicator']} {float(r['value']):.2f} {r['unit']}"
                                                    for r in gbf if r["target"].startswith("T3")) + ".") if gbf else
                "GBF indicators not computed."]
            sec["tables"] = [{"title": "GBF site indicators", "columns": ["target", "indicator", "value", "unit"],
                              "rows": gbf}]
            sec["confidence"] = ("EUNIS-based group areas are mapped extent, not condition; 'possible' areas include "
                                 "coarser EUNIS classes. National figures use Natura 2000 only (no other designations).")
        sections.append(sec)
    gaps = [f"Records with coordinate uncertainty below {p.get('max_uncertainty_m')} m: "
            f"{unc:.0f} %; records linked to a habitat polygon: {linked:.0f} %." if unc is not None and linked
            is not None else "Uncertainty statistics not available.",
            f"Characteristic species: {k.get('characteristic_recorded', 0)} of {k.get('characteristic_expected', 0)} "
            "expected species recorded; of the species characteristic of finer sub-types of the mapped habitats, "
            f"{k.get('characteristic_subtype_recorded', 0)} of {k.get('characteristic_subtype_species', 0)} recorded."]
    gaps += s.get("warnings", [])
    brief = {"site": {"code": site, "name": st.get("name"), "area_km2": st.get("area_km2"),
                      "msfd_region": st.get("msfd_region"), "msfd_subregion": st.get("msfd_subregion")},
             "period": [y0, y1], "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "source_run": {"folder": os.path.abspath(folder), "tool": s.get("tool")},
             "headline": headline, "sections": sections, "data_gaps": gaps,
             "habitats": [{"code": r["code"], "habitat": r["habitat"], "area_km2": fnum(r["area_km2"]),
                           "share_pct": fnum(r["share_pct"])} for r in hab[:VIEWER_BRIEF_MAX_ROWS]],
             "caveat": "Occurrence data are presence-only and unevenly sampled; habitat maps are modelled. The brief "
                       "reports evidence of presence and mapped extent, not conservation status.",
             "credits": VIEWER_CREDITS, "aggregator_version": VERSION}
    odir = os.path.join(outdir, OUT_VIEWER_DIR, site)
    os.makedirs(odir, exist_ok=True)
    with open(os.path.join(odir, "brief.json"), "w", encoding="utf-8") as fh:
        json.dump(jsonable(brief), fh, indent=2, ensure_ascii=False)
    md = [f"# Site brief: {brief['site']['name']} ({site})", "",
          f"Period {y0}–{y1} · generated {brief['generated']} · BAT-Viewer prototype", "", "## Key messages", ""]
    md += [f"- {h}" for h in headline] + [""]
    for sec in sections:
        md += [f"## {sec['title']} ({sec['milestone']})", ""] + [f"- {x}" for x in sec["findings"]] + [""]
        for t in sec["tables"]:
            if t["rows"]:
                md += [f"**{t['title']}**", "", "| " + " | ".join(t["columns"]) + " |",
                       "|" + "---|" * len(t["columns"])]
                md += ["| " + " | ".join(str(r.get(c, "")) for c in t["columns"]) + " |" for r in t["rows"]] + [""]
        if sec["confidence"]:
            md += [f"*Confidence:* {sec['confidence']}", ""]
    md += ["## Data gaps and caveats", ""] + [f"- {g}" for g in gaps] + ["", brief["caveat"], ""]
    md += ["## Data credits", ""] + [f"- {c}" for c in VIEWER_CREDITS] + [""]
    with open(os.path.join(odir, "brief.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md))
    LOG.info("viewer brief %s -> %s", site, odir)
    return brief


def parse_specs(spec: str, name: str) -> list[tuple[str, str]]:
    """"NL2008001=/runs/a,ESZZ16001=/runs/b" -> [("NL2008001", "/runs/a"), ("ESZZ16001", "/runs/b")]."""
    out = []
    for item in [s.strip() for s in (spec or "").split(",") if s.strip()]:
        if "=" not in item:
            raise InputError(f"{name} item '{item}' must be AOI_ID=FOLDER")
        aid, folder = item.split("=", 1)
        out.append((aid.strip(), folder.strip()))
    return out


def build_parser():
    """CLI options; each default comes from a POL_* environment variable, else a path next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    # the lists next to this BAT in the repository, else the copies bundled in data/
    lists = os.path.join(here, LISTS_BAT_DIR)
    if not os.path.isdir(lists):
        lists = os.path.join(here, BUNDLED_DATA_DIR)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aoi-dir", default=env("POL_AOI_DIR", os.path.join(here, DEFAULT_AOI_DIR)))
    ap.add_argument("--aois", default=env("POL_AOIS", ""),
                    help="comma list of aoi_id to report on; default: every pilot/compare area in aois.csv")
    ap.add_argument("--species-csv", default=env("POL_SPECIES_CSV", os.path.join(lists, PROTECTED_SPECIES_CSV)))
    ap.add_argument("--habitats-csv", default=env("POL_HABITATS_CSV",
                                                  os.path.join(lists, PROTECTED_HABITATS_CSV)))
    sdm_list = os.path.join(here, SDM_BAT_DATA_DIR, SDM_SPECIES_CSV)
    if not os.path.exists(sdm_list):
        sdm_list = os.path.join(here, BUNDLED_DATA_DIR, SDM_SPECIES_CSV)
    ap.add_argument("--sdm-species-csv", default=env("POL_SDM_SPECIES_CSV", sdm_list))
    ap.add_argument("--sdm-runs", default=env("POL_SDM_RUNS", os.path.join(here, DEFAULT_SDM_RUNS)))
    ap.add_argument("--habitat-runs", default=env("POL_HABITAT_RUNS", os.path.join(here, DEFAULT_HABITAT_RUNS)))
    ap.add_argument("--edna", default=env("POL_EDNA", ""), help="AOI_ID=FOLDER,... edna_biodiversity.py outputs")
    ap.add_argument("--trends", default=env("POL_TRENDS", ""), help="AOI_ID=FOLDER,... temporal_trends outputs")
    ap.add_argument("--viewer", default=env("POL_VIEWER", ""),
                    help="SITE=FOLDER,... BAT-Viewer site_viewer.py outputs: write only the BAT-Viewer site briefs "
                         "(viewer/<SITE>/brief.json, brief.md) and skip the SDM-based pilot report")
    ap.add_argument("--key-scenarios", default=env("POL_KEY_SCENARIOS", DEFAULT_KEY_SCENARIOS),
                    help="scenarios shown as maps in the brief")
    ap.add_argument("--output-dir", default=env("POL_OUTPUT_DIR", os.path.join(here, DEFAULT_OUTPUT_DIR)))
    ap.add_argument("--log-level", default=env("POL_LOG_LEVEL", DEFAULT_LOG_LEVEL))
    return ap


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    logging.basicConfig(level=getattr(logging, str(a.log_level).upper(), logging.INFO),
                        format="%(asctime)s %(levelname)s %(message)s", stream=sys.stderr)
    t0 = datetime.now(timezone.utc)
    # Errors map to exit codes: InputError -> 2, NotFound -> 3, anything else -> 1 (with a traceback in the log).
    try:
        # ---- BAT-Viewer site briefs only (no SDM / habitat pilot inputs needed)
        if a.viewer:
            specs = parse_specs(a.viewer, "--viewer")
            for site, folder in specs:
                if not os.path.isdir(folder):
                    raise NotFound(f"folder not found: {folder}")
            os.makedirs(a.output_dir, exist_ok=True)
            for site, folder in specs:
                viewer_brief(site, folder, a.output_dir)
            manifest = {"tool": {"name": "policy_aggregator", "version": VERSION,
                                 "run_utc": t0.isoformat(timespec="seconds")}, "mode": "viewer",
                        "parameters": {"viewer": a.viewer, "output_dir": a.output_dir},
                        "sites": [s for s, _ in specs],
                        "runtime_s": round((datetime.now(timezone.utc) - t0).total_seconds(), 2)}
            with open(os.path.join(a.output_dir, OUT_MANIFEST_JSON), "w", encoding="utf-8") as fh:
                json.dump(manifest, fh, indent=2)
            return 0
        # ---- validate the parameters before reading anything large
        key_scen =[s.strip() for s in a.key_scenarios.split(",") if s.strip()]
        for s in key_scen:
            ssp, _, dec = s.partition("_")
            if ssp not in SSPS or dec not in DECADES:
                raise InputError(f"bad scenario '{s}' in --key-scenarios (e.g. ssp245_dec50)")
        ctx = Context(a)
        aois = [x.strip() for x in a.aois.split(",") if x.strip()] or \
            [k for k, v in ctx.aois.items() if v.get("role") in REPORTED_ROLES]
        bad = [x for x in aois if x not in ctx.aois]
        if bad:
            raise InputError(f"unknown AOI(s) {bad}; known: {sorted(ctx.aois)}")
        edna_specs = parse_specs(a.edna, "--edna")
        trend_specs = parse_specs(a.trends, "--trends")
        for aid, folder in edna_specs + trend_specs:
            if aid not in ctx.aois:
                raise InputError(f"unknown AOI '{aid}' in --edna/--trends")
            if not os.path.isdir(folder):
                raise NotFound(f"folder not found: {folder}")
        # ---- read the optional eDNA / trends inputs once, then report every area and the network
        os.makedirs(a.output_dir, exist_ok=True)
        edna = load_edna(ctx, edna_specs, a.sdm_runs)
        trends = load_trends(ctx, trend_specs)
        inds = {}
        for aid in aois:
            LOG.info("reporting %s", aid)
            inds[aid] = report_aoi(ctx, aid, edna, trends, key_scen)
        net = network_outputs(ctx, inds)
        write_csv(os.path.join(a.output_dir, OUT_NETWORK_CSV), net)
        dashboard(ctx, inds, net)
        # run_manifest.json records version, parameters and runtime, so a brief can be traced to how it was made
        manifest = {"tool": {"name": "policy_aggregator", "version": VERSION, "run_utc": t0.isoformat(timespec="seconds")},
                    "parameters": {k: v for k, v in vars(a).items()}, "aois": aois,
                    "runtime_s": round((datetime.now(timezone.utc) - t0).total_seconds(), 2)}
        with open(os.path.join(a.output_dir, OUT_MANIFEST_JSON), "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)
        LOG.info("done: %d areas in %.1f s -> %s", len(aois), manifest["runtime_s"], a.output_dir)
        return 0
    except InputError as e:
        LOG.error("invalid input: %s", e)
        return 2
    except NotFound as e:
        LOG.error("not found: %s", e)
        return 3
    except Exception as e:  # noqa: BLE001
        LOG.exception("error: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
