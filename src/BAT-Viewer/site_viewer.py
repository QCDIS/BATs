#!/usr/bin/env python3
"""BAT-Viewer: species records and mapped habitat types of one marine Natura 2000 site.

Prototype (Phase P of PLAN.md). For one site and a year range, the tool

1. loads the site polygon (bundled catalogue of marine Natura 2000 sites, else the EMODnet Human Activities WFS);
2. downloads OBIS and GBIF occurrence records inside the site, cleans them step by step (each step is logged),
   removes duplicates within and between the two sources, and resolves every species to its accepted WoRMS AphiaID;
3. keeps marine and brackish taxa (WoRMS environment flags) and reports the others separately;
4. downloads the EMODnet Seabed Habitats EUSeaMap 2025 polygons, clips them to the site and computes the area of
   every EUNIS class;
5. translates the EUNIS classes to Habitats Directive Annex I types with the EEA crosswalk, keeping single
   candidates, ambiguous and unresolved matches apart;
6. links records to habitat polygons when their coordinate uncertainty is below a threshold (default 100 m);
7. compares the recorded species with a merged list of characteristic / key species per EUNIS habitat;
8. runs the policy modules of the prototype: ``hd_bd`` (Habitats and Birds Directive species) and ``ias``
   (Union-list invasive alien species and marine non-indigenous species from the WoRMS/WRiMS distributions);
9. writes CSV tables, GeoJSON display layers, ``dashboard.json`` (input of ui/render_ui.R), ``summary.json``,
   ``summary.csv`` and a quick-look ``overview.png``.

Every parameter is a CLI flag and a ``VIEWER_*`` environment variable (CLI > env > default).
Exit codes: 0 ok, 1 other error, 2 invalid input, 3 not found.
"""
from __future__ import annotations

import argparse
import base64
import colorsys
import csv
import hashlib
import io
import json
import logging
import math
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

__version__ = "0.2.0"   # Phases 1-7 (after the approved prototype 0.1.0)
LOG = logging.getLogger("site_viewer")
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

# =====================================================================================================================
# Settings (tunable defaults, endpoints and file names)
# =====================================================================================================================
# ---- data services (checked 2026-12-15, see README.md) --------------------------------------------------------------
OBIS_API = "https://api.obis.org/v3"
GBIF_API = "https://api.gbif.org/v1"
WORMS_API = "https://www.marinespecies.org/rest"
EUSM_WFS = "https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs"
EUSM_LAYER_TEMPLATE = "emodnet_view:eusm2025_eunis2019_{}"   # {} = full | 200 | 400 | 800 (generalisation level)
DEFAULT_EUSM_LEVEL = "200"
N2K_WFS = "https://ows.emodnet-humanactivities.eu/wfs"        # fallback for sites not in the bundled catalogue
N2K_LAYER = "emodnet:natura2000areas"
WGS84 = "EPSG:4326"
EQUAL_AREA = "EPSG:3035"                                       # ETRS89-LAEA, used for all areas and distances

# ---- defaults of the user parameters --------------------------------------------------------------------------------
DEFAULT_START_YEAR = 2000
DEFAULT_SOURCES = "obis,gbif"
DEFAULT_MODULES = "hd_bd,ias,msfd,wfd,nrl,gbf"   # PLAN.md section 2 (MS24-MS27)
ALL_MODULES = ["hd_bd", "ias", "msfd", "wfd", "nrl", "gbf"]
IMPLEMENTED_MODULES = ["hd_bd", "ias", "msfd", "wfd", "nrl", "gbf"]
DEFAULT_MAX_UNCERTAINTY_M = 100.0              # = EUSeaMap 2025 model grid, 0.00104 deg ~ 100 m (PLAN.md Q5)
DEFAULT_MISSING_UNCERTAINTY = "exclude"
DEFAULT_MAX_RECORDS = 200_000
DEFAULT_TIMEOUT_S = 120
DEFAULT_OUTPUT_DIR = "/output"
DEFAULT_LOG_LEVEL = "INFO"

# ---- bundled reference data (built by build_reference_data.py; see data/SOURCE.md) ----------------------------------
SITES_CSV = DATA / "sites" / "natura2000_marine_sites.csv"
SITES_DIR = DATA / "sites" / "natura2000"
PROTECTED_SPECIES_CSV = DATA / "eu_protected_marine_species.csv"
IAS_UNION_CSV = DATA / "ias_union_list.csv"
EUNIS_CODES_CSV = DATA / "eunis_marine_2022_codes.csv"
CROSSWALK_CSV = DATA / "eunis_annex1_crosswalk.csv"
ANNEX1_CSV = DATA / "annex1_habitat_types.csv"
CHARACTERISTIC_CSV = DATA / "characteristic_species.csv"
NRR_GROUPS_CSV = DATA / "nrr_habitat_groups.csv"          # Nature Restoration Regulation Annex II (marine)
NRR_SPECIES_CSV = DATA / "nrr_annex3_species.csv"         # Nature Restoration Regulation Annex III
RL_HABITATS_CSV = DATA / "red_list_habitats_marine.csv"   # European Red List of Habitats <-> EUNIS 2022
RL_SPECIES_CSV = DATA / "red_list_species_europe.csv"     # European Red Lists of species 2006-2017
NIS_JRC_CSV = DATA / "nis_baseline_jrc.csv"               # JRC MSFD-NIS lists per subregion
EASIN_CSV = DATA / "easin_marine.csv"                     # EASIN marine catalogue
NATIONAL_AREAS_CSV = DATA / "national_marine_areas.csv"   # EEZ and marine Natura 2000 network per Member State
SDF_SPECIES_CSV = DATA / "sdf_species.csv"                # Standard Data Forms: species of the bundled sites
SDF_HABITATS_CSV = DATA / "sdf_habitats.csv"              # Standard Data Forms: habitat types (when available)
ART17_SPECIES_CSV = DATA / "art17_species_regions.csv"    # Art. 17 assessments per Member State and region (when available)
ART17_HABITATS_CSV = DATA / "art17_habitats_regions.csv"

# ---- algorithm settings ---------------------------------------------------------------------------------------------
GBIF_SEARCH_CAP = 100_000             # GBIF search API: offset + limit <= 100,000
GBIF_PAGE = 300                       # records per GBIF search request (API maximum)
OBIS_PAGE = 5000                      # records per OBIS request
GBIF_YEAR_WORKERS = 2                 # GBIF years fetched in parallel (4 triggers HTTP 429 rate limiting)
WORMS_BATCH = 50                      # names / ids per WoRMS batch request (API maximum)
WORMS_WORKERS = 6                     # parallel WoRMS distribution requests
WORMS_MATCH_WORKERS = 3               # parallel WoRMS name-matching batches
WKT_MAX_LEN = 4000                    # longer site polygons are simplified before they are sent to OBIS/GBIF
WKT_START_TOL_DEG = 0.002             # first simplification tolerance (doubled until short enough)
WFS_PAGE = 1000                       # EUSeaMap WFS returns at most 1000 features per request
WFS_MARGIN_DEG = 0.01                 # margin around the site bbox for the WFS request
HTTP_RETRIES = 6
RATE_LIMIT_WAIT_S = 15                # first wait after HTTP 429 (doubled per retry, or the Retry-After value)
HTTP_CHUNK = 1 << 16
COORD_DECIMALS_DEDUPE = 4             # coordinates rounded this far when looking for duplicate records
GBIF_DROP_ISSUES = {"ZERO_COORDINATE", "COORDINATE_INVALID", "COORDINATE_OUT_OF_RANGE",
                    "PRESUMED_SWAPPED_COORDINATE", "PRESUMED_NEGATED_LATITUDE", "PRESUMED_NEGATED_LONGITUDE"}
DROP_BASIS = {"fossilspecimen", "livingspecimen", "fossil_specimen", "living_specimen"}
SPECIES_RANKS = {"species", "subspecies", "variety", "form", "forma", ""}
DEPTH_TOLERANCE_M = 5.0               # record depth may exceed the sea depth at the point by this much (+10 %)
RECENT_YEARS = 6                      # one Habitats Directive / MSFD reporting cycle
UNCERTAINTY_BINS = [(0, 100, "< 100 m"), (100, 1000, "100 m – 1 km"), (1000, 10_000, "1–10 km"),
                    (10_000, float("inf"), "≥ 10 km")]
GRID_KM = 1.0                         # EEA reference grid used for the spatial coverage indicator
MAP_POINTS_MAX = 20_000               # above this, map points are aggregated per species and ~100 m cell
MAP_POINT_DECIMALS = 3                # ~100 m at mid latitudes
HABITAT_SIMPLIFY_M = 50.0             # display polygons simplified to half a ~100 m map cell
GEOJSON_DECIMALS = 5
MISSING_LABELS = {"", "na", "n/a", "none", "null", "no data", "unknown", "seabed", " "}
NOT_INFERABLE = {"1130": "estuary (coastal landform)", "1140": "intertidal flats (coastal landform)",
                 "1150": "coastal lagoon (coastal landform)", "1160": "large shallow inlet or bay (coastal landform)",
                 "8330": "sea caves (not resolved by broad-scale maps)"}
ALIEN_MEANS = {"alien"}               # WoRMS establishmentMeans counted as non-indigenous
# Adjectives used in WoRMS locality names (e.g. "Dutch Exclusive Economic Zone"), by Natura 2000 country prefix
COUNTRY_ADJ = {"BE": ["Belgian"], "BG": ["Bulgarian"], "CY": ["Cypriot"], "DE": ["German"], "DK": ["Danish"],
               "EE": ["Estonian"], "ES": ["Spanish"], "FI": ["Finnish"], "FR": ["French"], "GR": ["Greek"],
               "HR": ["Croatian"], "IE": ["Irish"], "IT": ["Italian"], "LT": ["Lithuanian"], "LV": ["Latvian"],
               "MT": ["Maltese"], "NL": ["Dutch"], "PL": ["Polish"], "PT": ["Portuguese"], "RO": ["Romanian"],
               "SE": ["Swedish"], "SI": ["Slovenian"]}
# Extra WoRMS locality names that belong to an MSFD region (besides the IHO sea names of the site)
REGION_LOCALITIES = {
    "Greater North Sea": ["North Sea", "Wadden Sea", "Southern North Sea", "Central North Sea", "Northern North Sea",
                          "Skagerrak", "Kattegat", "English Channel", "Dogger Bank", "Oosterschelde", "Westerschelde"],
    "Baltic Sea": ["Baltic Sea", "Baltic", "Kiel Bay", "Belt Sea", "Gulf of Finland", "Gulf of Bothnia",
                   "Gulf of Riga", "Bornholm", "Arkona", "Pomeranian Bay", "Bay of Mecklenburg", "Øresund",
                   "Western Baltic"],
    "Celtic Seas": ["Celtic Sea", "Irish Sea", "Bristol Channel"],
    "Bay of Biscay and the Iberian Coast": ["Bay of Biscay", "Iberian"],
    "Mediterranean Sea": ["Mediterranean", "Adriatic", "Aegean", "Ionian", "Tyrrhenian", "Ligurian", "Alboran",
                          "Balearic", "Levantine", "Gulf of Lion", "Sicily"],
    "Black Sea": ["Black Sea"],
    "Macaronesia": ["Azores", "Madeira", "Canary"],
}
ROLE_ORDER = ["characteristic", "key", "typical"]
# ---- MSFD (Commission Decision (EU) 2017/848) --------------------------------------------------------------------------
# Species groups of D1 (Annex, Table 1), from the WoRMS class of each species
MSFD_GROUPS = {"Aves": "birds", "Mammalia": "mammals", "Reptilia": "reptiles", "Cephalopoda": "cephalopods",
               **{c: "fish" for c in ("Teleostei", "Actinopteri", "Actinopterygii", "Elasmobranchii", "Holocephali",
                                      "Myxini", "Petromyzonti", "Cladistii", "Coelacanthi")}}
MSFD_GROUP_ORDER = ["birds", "mammals", "reptiles", "fish", "cephalopods", "other"]
MSFD_CYCLE_START, MSFD_CYCLE_YEARS = 2012, 6     # assessment cycles 2012-2017, 2018-2023, 2024-2029 (D2C1)
# Broad habitat types (Annex, Table 2) from the EUNIS 2019 zone letter and substrate digit (same rule as BAT-Policy)
EUNIS_ZONE = {"A": "Littoral", "B": "Infralittoral", "C": "Circalittoral", "D": "Offshore circalittoral",
              "E": "Upper bathyal", "F": "Lower bathyal", "G": "Abyssal"}
EUNIS_SUBSTRATE = {"1": "rock and biogenic reef", "2": "rock and biogenic reef", "3": "coarse sediment",
                   "4": "mixed sediment", "5": "sand", "6": "mud"}
EUNIS_DEEP_ZONES, EUNIS_ROCK_SUBSTRATES = "EFG", "12"
WORMS_MATCH_TYPES = ("exact",)        # WoRMS name matches accepted (no phonetic / near matches)
WORMS_KEEP = ("AphiaID", "valid_AphiaID", "valid_name", "scientificname", "rank", "status", "match_type",
              "isMarine", "isBrackish", "isFreshwater", "isTerrestrial")

# ---- output file names ------------------------------------------------------------------------------------------------
OUT = {
    "inventory": "species_inventory.csv", "conservation": "species_conservation.csv",
    "non_marine": "taxa_not_marine.csv", "habitat_area": "habitat_area.csv", "annex1": "habitat_annex1.csv",
    "habitat_species": "habitat_species.csv", "characteristic": "characteristic_species.csv",
    "characteristic_summary": "characteristic_summary.csv", "coverage": "coverage.csv",
    "cleaning_log": "cleaning_log.csv", "occurrences": "occurrences.csv", "ias": "ias_species.csv",
    "nis": "nis_species.csv", "dashboard": "dashboard.json", "summary_json": "summary.json",
    "summary_csv": "summary.csv", "overview": "overview.png", "layers": "layers",
}
SOURCES_DIR = "sources"                       # --save-sources writes the raw inputs here
SOURCE_FILES = {"site": "site.geojson", "obis": "obis_records.csv", "gbif": "gbif_records.csv",
                "habitats": "euseamap.geojson", "worms": "worms.json", "meta": "sources_meta.json",
                "extras": "extras.json"}

EXIT_OK, EXIT_ERROR, EXIT_INPUT, EXIT_NOTFOUND = 0, 1, 2, 3
USER_AGENT = f"bmd-bat-viewer/{__version__}"


class InputError(Exception):
    """Invalid user input -> exit code 2."""


class NotFoundError(Exception):
    """Unknown site / missing file or data -> exit code 3."""


# =====================================================================================================================
# Parameters
# =====================================================================================================================
def str2bool(v) -> bool:
    """Parse true/false/1/0/yes/no/on/off."""
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "yes", "y", "on"):
        return True
    if s in ("0", "false", "no", "n", "off", ""):
        return False
    raise argparse.ArgumentTypeError(f"not a boolean: {v!r}")


def uncertainty_value(v):
    """--max-uncertainty-m: a positive number of metres, or 'auto' = the EUSeaMap 2025 grid (~100 m)."""
    if str(v).strip().lower() == "auto":
        return DEFAULT_MAX_UNCERTAINTY_M
    x = float(v)
    if x <= 0:
        raise argparse.ArgumentTypeError("must be > 0")
    return x


# (dest, flag, env, type, default, help, choices). One row = one CLI flag + one env var + one summary.json key.
PARAMS = [
    ("site", "--site", "VIEWER_SITE", str, "", "Marine Natura 2000 site code, e.g. NL2008001", None),
    ("start_year", "--start-year", "VIEWER_START_YEAR", int, DEFAULT_START_YEAR, "First year (inclusive)", None),
    ("end_year", "--end-year", "VIEWER_END_YEAR", int, datetime.now().year, "Last year (inclusive)", None),
    ("sources", "--sources", "VIEWER_SOURCES", str, DEFAULT_SOURCES,
     "Occurrence sources: comma list of obis, gbif", None),
    ("modules", "--modules", "VIEWER_MODULES", str, DEFAULT_MODULES,
     f"Policy modules (implemented: {', '.join(IMPLEMENTED_MODULES)}; planned: msfd, wfd, nrl, gbf)", None),
    ("eusm_level", "--eusm-level", "VIEWER_EUSM_LEVEL", str, DEFAULT_EUSM_LEVEL,
     "EUSeaMap WFS generalisation level", ["full", "200", "400", "800"]),
    ("habitat_maps", "--habitat-maps", "VIEWER_HABITAT_MAPS", str, "euseamap,annex1,survey",
     "Habitat sources: euseamap (always), annex1 (EMODnet Annex I maps), survey (EMODnet survey maps)", None),
    ("max_uncertainty_m", "--max-uncertainty-m", "VIEWER_MAX_UNCERTAINTY_M", uncertainty_value,
     DEFAULT_MAX_UNCERTAINTY_M, "Records with a smaller coordinate uncertainty are linked to a habitat", None),
    ("missing_uncertainty", "--missing-uncertainty", "VIEWER_MISSING_UNCERTAINTY", str, DEFAULT_MISSING_UNCERTAINTY,
     "Records without an uncertainty value: exclude from or include in the habitat linking", ["exclude", "include"]),
    ("depth_check", "--depth-check", "VIEWER_DEPTH_CHECK", str2bool, True,
     "Flag records deeper than the sea depth at their position", None),
    ("max_records", "--max-records", "VIEWER_MAX_RECORDS", int, DEFAULT_MAX_RECORDS,
     "Maximum records per source; larger queries stop with exit 2 (never truncated)", None),
    ("site_geometry", "--site-geometry", "VIEWER_SITE_GEOMETRY", str, "",
     "Local GeoJSON of the site instead of the catalogue / WFS", None),
    ("sources_dir", "--sources-dir", "VIEWER_SOURCES_DIR", str, "",
     "Read the inputs saved by an earlier --save-sources run; inputs missing there are fetched (a complete "
     "folder, e.g. data/sample/<SITE>, gives a fully offline run)", None),
    ("save_sources", "--save-sources", "VIEWER_SAVE_SOURCES", str2bool, False,
     "Save the downloaded inputs to <output-dir>/sources", None),
    ("cache_dir", "--cache-dir", "VIEWER_CACHE_DIR", str, "",
     "Folder for the WoRMS response cache ('' = <output-dir>/cache)", None),
    ("timeout", "--timeout", "VIEWER_TIMEOUT", int, DEFAULT_TIMEOUT_S, "Per-request timeout in seconds", None),
    ("output_dir", "--output-dir", "VIEWER_OUTPUT_DIR", str, DEFAULT_OUTPUT_DIR, "Output directory", None),
    ("obis_url", "--obis-url", "VIEWER_OBIS_URL", str, OBIS_API, "OBIS API base URL", None),
    ("gbif_url", "--gbif-url", "VIEWER_GBIF_URL", str, GBIF_API, "GBIF API base URL", None),
    ("worms_url", "--worms-url", "VIEWER_WORMS_URL", str, WORMS_API, "WoRMS REST base URL", None),
    ("wfs_url", "--wfs-url", "VIEWER_WFS_URL", str, EUSM_WFS, "EUSeaMap WFS URL", None),
    ("log_level", "--log-level", "VIEWER_LOG_LEVEL", str, DEFAULT_LOG_LEVEL, "Logging level",
     ["DEBUG", "INFO", "WARNING", "ERROR"]),
]
# Credentials are read from the environment only (.env -> docker --env-file), never from the CLI, and never written.
CREDENTIAL_VARS = ("GBIF_USER", "GBIF_PWD", "GBIF_EMAIL")


def build_parser(env=None) -> argparse.ArgumentParser:
    """argparse from PARAMS; a set VIEWER_* variable replaces the default (CLI > env > default)."""
    env = os.environ if env is None else env
    p = argparse.ArgumentParser(prog="site_viewer", description=__doc__.split("\n")[0],
                                formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    for dest, flag, envname, typ, default, hlp, choices in PARAMS:
        if env.get(envname, "") != "":
            try:
                default = typ(env[envname])
            except (ValueError, argparse.ArgumentTypeError) as exc:
                raise InputError(f"bad value for {envname}={env[envname]!r}: {exc}") from exc
        kw = dict(dest=dest, type=typ, default=default, help=f"{hlp} [env {envname}]")
        if choices:
            kw["choices"] = choices
        p.add_argument(flag, **kw)
    p.add_argument("--list-sites", action="store_true", help="Print the marine site catalogue (CSV) and exit")
    p.add_argument("--version", action="version", version=__version__)
    return p


def parse_args(argv=None, env=None) -> argparse.Namespace:
    """Parse and validate the parameters; raises InputError (exit 2)."""
    env = os.environ if env is None else env
    args = build_parser(env).parse_args(argv)
    for dest, _f, envname, _t, _d, _h, choices in PARAMS:
        if choices and getattr(args, dest) not in choices:
            raise InputError(f"{dest}={getattr(args, dest)!r} not in {choices} (check {envname})")
    if args.list_sites:
        return args
    args.site = args.site.strip().upper()
    if not args.site:
        raise InputError("--site (VIEWER_SITE) is required, e.g. --site NL2008001")
    if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{5,10}", args.site):
        raise InputError(f"site code {args.site!r} does not look like a Natura 2000 code (e.g. NL2008001)")
    if args.start_year > args.end_year:
        raise InputError(f"start-year {args.start_year} is after end-year {args.end_year}")
    if not 1700 <= args.start_year <= 2100 or not 1700 <= args.end_year <= 2100:
        raise InputError("years must be within 1700-2100")
    args.source_list = [s.strip().lower() for s in args.sources.split(",") if s.strip()]
    bad = [s for s in args.source_list if s not in ("obis", "gbif")]
    if bad or not args.source_list:
        raise InputError(f"--sources must be a comma list of obis, gbif (got {args.sources!r})")
    args.module_list = [m.strip().lower() for m in args.modules.split(",") if m.strip()]
    bad = [m for m in args.module_list if m not in ALL_MODULES]
    if bad:
        raise InputError(f"unknown module(s) {bad}; known: {ALL_MODULES}")
    if args.max_records < 1 or args.timeout < 1:
        raise InputError("max-records and timeout must be >= 1")
    args.gbif_credentials = all(env.get(k, "") for k in CREDENTIAL_VARS)
    return args


# =====================================================================================================================
# HTTP
# =====================================================================================================================
def http_get(url, params=None, timeout=DEFAULT_TIMEOUT_S, retries=HTTP_RETRIES, data=None, headers=None,
             method=None) -> bytes:
    """GET (or POST with `data`) with retries and exponential back-off (1, 2, 4, 8 s).

    400 -> InputError, 404 -> NotFoundError (204 'no content' from WoRMS -> b''); other failures are retried, then
    RuntimeError. Each attempt has a hard total deadline of 3 x timeout (a server that trickles bytes never
    triggers the socket timeout)."""
    if params:
        url = url + "?" + urllib.parse.urlencode(params, doseq=True)
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=data, method=method,
                                         headers={"User-Agent": USER_AGENT, **(headers or {})})
            deadline = time.monotonic() + 3 * timeout
            buf = bytearray()
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status == 204:
                    return b""
                while chunk := r.read(HTTP_CHUNK):
                    buf += chunk
                    if time.monotonic() > deadline:
                        raise TimeoutError(f"response not complete after {3 * timeout} s")
            return bytes(buf)
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 404):
                body = exc.read().decode("utf-8", "replace")[:300]
                if exc.code == 404:
                    raise NotFoundError(f"{url[:200]} -> 404") from exc
                raise InputError(f"service rejected the request ({exc.code}): {body}") from exc
            last = exc
            if exc.code == 429:                      # rate limited: wait longer than for other errors
                ra = exc.headers.get("Retry-After", "") if exc.headers else ""
                wait = float(ra) if ra.replace(".", "", 1).isdigit() else RATE_LIMIT_WAIT_S * 2 ** attempt
                LOG.warning("rate limited (HTTP 429), waiting %.0f s: %s", wait, url[:120])
                time.sleep(wait)
                continue
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last = exc
        LOG.warning("request failed (%s), retry %d/%d: %s", last, attempt + 1, retries, url[:160])
        time.sleep(2 ** attempt)
    raise RuntimeError(f"request failed after {retries} attempts: {url[:200]}: {last}")


def http_json(url, params=None, timeout=DEFAULT_TIMEOUT_S, **kw):
    """http_get + JSON decoding ('' -> None)."""
    b = http_get(url, params, timeout=timeout, **kw)
    return json.loads(b.decode("utf-8")) if b else None


# =====================================================================================================================
# Site
# =====================================================================================================================
class Site:
    """The site polygon in WGS84 (``geom``) and EPSG:3035 (``geom_ea``), with catalogue metadata."""

    def __init__(self, code, name, geom, meta=None):
        from shapely import make_valid
        from shapely.ops import unary_union
        if geom.is_empty or geom.geom_type not in ("Polygon", "MultiPolygon", "GeometryCollection"):
            raise InputError(f"site geometry of {code} is not a polygon")
        if not geom.is_valid:
            geom = make_valid(geom)
        if geom.geom_type == "GeometryCollection":
            geom = unary_union([g for g in geom.geoms if g.geom_type in ("Polygon", "MultiPolygon")])
        self.code, self.name, self.geom, self.meta = code, name, geom, dict(meta or {})
        self.geom_ea = to_ea(geom)
        self.area_km2 = self.geom_ea.area / 1e6
        self.country = code[:2]

    def wkt_for_query(self):
        """Polygon WKT short enough for OBIS/GBIF; records are clipped exactly to ``geom`` afterwards.

        Simplification can cut off parts of the site, so the simplified polygon is buffered by the tolerance."""
        from shapely.geometry import mapping, shape
        from shapely import wkt as swkt
        g, tol = self.geom, WKT_START_TOL_DEG
        while True:
            s = g.simplify(tol, preserve_topology=True).buffer(tol, join_style="mitre").simplify(tol / 2)
            s = shape(mapping(s))
            text = swkt.dumps(orient_ccw(s), rounding_precision=5)
            if len(text) <= WKT_MAX_LEN or tol > 0.5:
                if len(text) > WKT_MAX_LEN:
                    text = swkt.dumps(orient_ccw(g.convex_hull), rounding_precision=5)
                return text
            tol *= 2


def orient_ccw(g):
    """Counter-clockwise outer rings (GBIF rejects clockwise WKT polygons)."""
    from shapely.geometry import MultiPolygon, Polygon
    from shapely.geometry.polygon import orient
    if isinstance(g, Polygon):
        return orient(g, 1.0)
    if isinstance(g, MultiPolygon):
        return MultiPolygon([orient(p, 1.0) for p in g.geoms])
    return g


_TF = {}


def transformer(src, dst):
    from pyproj import Transformer
    key = (src, dst)
    if key not in _TF:
        _TF[key] = Transformer.from_crs(src, dst, always_xy=True)
    return _TF[key]


def to_ea(g):
    from shapely.ops import transform
    return transform(transformer(WGS84, EQUAL_AREA).transform, g)


def to_wgs(g):
    from shapely.ops import transform
    return transform(transformer(EQUAL_AREA, WGS84).transform, g)


def read_geojson_geom(path_or_obj):
    """Union of all polygon features of a GeoJSON file / dict."""
    from shapely.geometry import shape
    from shapely.ops import unary_union
    gj = path_or_obj
    if not isinstance(gj, dict):
        try:
            gj = json.loads(Path(path_or_obj).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise InputError(f"cannot read GeoJSON {path_or_obj}: {exc}") from exc
    if gj.get("type") == "FeatureCollection":
        geoms = [shape(f["geometry"]) for f in gj.get("features", []) if f.get("geometry")]
    elif gj.get("type") == "Feature":
        geoms = [shape(gj["geometry"])]
    else:
        geoms = [shape(gj)]
    if not geoms:
        raise InputError("GeoJSON has no features")
    return unary_union(geoms)


def load_catalogue() -> pd.DataFrame:
    """The bundled catalogue of marine Natura 2000 sites (data/sites/)."""
    if not SITES_CSV.exists():
        raise NotFoundError(f"site catalogue missing: {SITES_CSV} (run build_reference_data.py)")
    return pd.read_csv(SITES_CSV, dtype=str)


def load_site(args, sources_meta: dict) -> Site:
    """Site polygon: --site-geometry, else --sources-dir, else the bundled catalogue, else the WFS (exit 3 if none)."""
    cat = load_catalogue() if SITES_CSV.exists() else pd.DataFrame(columns=["site_code"])
    row = cat[cat["site_code"] == args.site]
    meta = row.iloc[0].to_dict() if len(row) else {}
    name = meta.get("site_name", args.site)
    if args.site_geometry:
        if not Path(args.site_geometry).exists():
            raise NotFoundError(f"site geometry not found: {args.site_geometry}")
        sources_meta["site"] = {"source": "local file", "path": args.site_geometry}
        return Site(args.site, name, read_geojson_geom(args.site_geometry), meta)
    if args.sources_dir:
        p = Path(args.sources_dir) / SOURCE_FILES["site"]
        if p.exists():
            sources_meta["site"] = {"source": "saved sources", "path": str(p)}
            return Site(args.site, name, read_geojson_geom(p), meta)
    if len(row):
        p = SITES_DIR / f"{args.site}.geojson"
        sources_meta["site"] = {"source": "bundled marine Natura 2000 catalogue (EEA Natura 2000 via EMODnet WFS)",
                                "path": str(p.relative_to(HERE)), "release": meta.get("version", "")}
        return Site(args.site, name, read_geojson_geom(p), meta)
    LOG.info("site %s not in the bundled catalogue; asking the Natura 2000 WFS", args.site)
    q = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": N2K_LAYER,
         "outputFormat": "application/json", "srsName": WGS84, "CQL_FILTER": f"sitecode='{args.site}'"}
    gj = http_json(N2K_WFS, q, timeout=args.timeout)
    if not gj or not gj.get("features"):
        raise NotFoundError(f"Natura 2000 site {args.site} not found in the marine catalogue or in {N2K_LAYER}")
    props = gj["features"][0].get("properties", {})
    sources_meta["site"] = {"source": f"EMODnet Human Activities WFS {N2K_LAYER}", "url": N2K_WFS,
                            "licence": "EEA standard re-use policy"}
    return Site(args.site, props.get("sitename", args.site), read_geojson_geom(gj), props)


def site_regions(site: Site) -> dict:
    """MSFD region/subregion and IHO seas of the site (from the catalogue, else from the bundled region polygons)."""
    m = {k: ("" if (v is None or (isinstance(v, float) and math.isnan(v))) else v) for k, v in site.meta.items()}
    if m.get("msfd_region"):
        return {"msfd_region": str(m.get("msfd_region", "")), "msfd_subregion": str(m.get("msfd_subregion", "")),
                "iho_seas": [s for s in str(m.get("iho_seas", "")).split(";") if s]}
    return regions_for_geometry(site.geom)


def regions_for_geometry(geom) -> dict:
    """Intersect a geometry with the bundled MSFD and IHO polygons (used by the catalogue builder too)."""
    out = {"msfd_region": "", "msfd_subregion": "", "iho_seas": []}
    rdir = DATA / "regions"
    if not rdir.exists():
        return out
    best = {}
    for f in sorted(rdir.glob("*.geojson")):
        meta = json.loads(f.read_text(encoding="utf-8"))
        props = (meta.get("features") or [{}])[0].get("properties", {})
        kind, name = props.get("type", ""), props.get("name", f.stem)
        g = read_geojson_geom(meta)
        if not g.intersects(geom):
            continue
        share = g.intersection(geom).area / max(geom.area, 1e-12)
        if kind == "iho_sea_area":
            out["iho_seas"].append(name.replace("IHO sea area ", "").replace("IHO ", ""))
        elif kind in ("msfd_region", "msfd_subregion") and share > best.get(kind, (0, ""))[0]:
            best[kind] = (share, name.replace("MSFD ", "").split(",")[0].strip())
    out["msfd_region"] = best.get("msfd_region", (0, ""))[1]
    out["msfd_subregion"] = best.get("msfd_subregion", (0, ""))[1]
    return out


# =====================================================================================================================
# Occurrences
# =====================================================================================================================
# All sources end up in this schema (one row per record).
REC_COLS = ["source", "record_id", "occurrence_id", "dataset", "license", "scientific_name", "species", "aphiaid",
            "gbif_key", "taxon_rank", "year", "event_date", "lat", "lon", "uncertainty_m", "depth_m", "bathymetry_m",
            "basis", "flags", "kingdom", "phylum", "class", "order", "family", "genus"]
TAXON_RANKS = ["kingdom", "phylum", "class", "order", "family", "genus"]
OBIS_FIELDS = ["id", "occurrenceID", "dataset_id", "license", "scientificName", "species", "speciesid", "aphiaID",
               "taxonRank", "eventDate", "date_year", "decimalLatitude", "decimalLongitude",
               "coordinateUncertaintyInMeters", "depth", "minimumDepthInMeters", "maximumDepthInMeters",
               "bathymetry", "basisOfRecord", "flags", "absence", "occurrenceStatus"] + TAXON_RANKS


def binomial(name):
    """'Gadus morhua Linnaeus, 1758' -> 'Gadus morhua'; None if not identified to species."""
    if not isinstance(name, str):
        return None
    parts = [p for p in re.sub(r"\s+", " ", name.strip()).split(" ") if p not in ("cf.", "aff.", "cf", "aff")]
    if len(parts) < 2 or not parts[0][:1].isupper() or not parts[1][:1].islower() or \
            parts[1] in ("sp.", "spp.", "sp", "x"):
        return None
    return f"{parts[0]} {parts[1]}"


def _num(s):
    return pd.to_numeric(s, errors="coerce")


def normalise_obis(df: pd.DataFrame) -> pd.DataFrame:
    """OBIS API records -> REC_COLS."""
    if df.empty:
        return pd.DataFrame(columns=REC_COLS)
    g = lambda c: df[c] if c in df.columns else pd.Series(np.nan, index=df.index)  # noqa: E731
    out = pd.DataFrame(index=df.index)
    out["source"] = "OBIS"
    out["record_id"] = g("id").astype(str)
    out["occurrence_id"] = g("occurrenceID")
    out["dataset"] = g("dataset_id")
    out["license"] = g("license")
    out["scientific_name"] = g("scientificName")
    rank = g("taxonRank").astype(str).str.lower().replace("nan", "")
    sp = g("species")
    out["species"] = sp.where(sp.notna(), g("scientificName").where(rank.isin(SPECIES_RANKS))).map(binomial)
    out["aphiaid"] = _num(g("speciesid")).fillna(_num(g("aphiaID")).where(rank.isin(SPECIES_RANKS)))
    out["gbif_key"] = np.nan
    out["taxon_rank"] = rank
    out["year"] = _num(g("date_year")).fillna(g("eventDate").astype(str).str.extract(r"(\d{4})")[0].astype(float))
    out["event_date"] = g("eventDate").astype(str).str.slice(0, 10).replace("nan", "")
    out["lat"], out["lon"] = _num(g("decimalLatitude")), _num(g("decimalLongitude"))
    out["uncertainty_m"] = _num(g("coordinateUncertaintyInMeters"))
    depth = _num(g("depth"))
    depth = depth.fillna((_num(g("minimumDepthInMeters")) + _num(g("maximumDepthInMeters"))) / 2)
    out["depth_m"] = depth.fillna(_num(g("minimumDepthInMeters")))
    out["bathymetry_m"] = _num(g("bathymetry"))
    out["basis"] = g("basisOfRecord")
    out["flags"] = g("flags").map(lambda v: ";".join(v) if isinstance(v, (list, tuple)) else ("" if pd.isna(v) else str(v)))
    absent = g("absence").astype(str).str.lower().isin(["true", "1"]) | \
        g("occurrenceStatus").astype(str).str.lower().isin(["absent", "0"])
    out.loc[absent, "flags"] = out.loc[absent, "flags"] + ";ABSENT"
    for r in TAXON_RANKS:
        out[r] = g(r)
    return out[REC_COLS].reset_index(drop=True)


def normalise_gbif(df: pd.DataFrame) -> pd.DataFrame:
    """GBIF search API (JSON) or download (SIMPLE_CSV) records -> REC_COLS."""
    if df.empty:
        return pd.DataFrame(columns=REC_COLS)
    g = lambda c: df[c] if c in df.columns else pd.Series(np.nan, index=df.index)  # noqa: E731
    out = pd.DataFrame(index=df.index)
    out["source"] = "GBIF"
    out["record_id"] = g("key").fillna(g("gbifID")).astype(str)
    out["occurrence_id"] = g("occurrenceID")
    out["dataset"] = g("datasetKey")
    out["license"] = g("license")
    out["scientific_name"] = g("scientificName")
    rank = g("taxonRank").astype(str).str.lower().replace("nan", "")
    out["species"] = g("species").map(binomial)
    out["aphiaid"] = np.nan
    out["gbif_key"] = _num(g("speciesKey"))
    out["taxon_rank"] = rank
    out["year"] = _num(g("year")).fillna(g("eventDate").astype(str).str.extract(r"(\d{4})")[0].astype(float))
    out["event_date"] = g("eventDate").astype(str).str.slice(0, 10).replace("nan", "")
    out["lat"], out["lon"] = _num(g("decimalLatitude")), _num(g("decimalLongitude"))
    out["uncertainty_m"] = _num(g("coordinateUncertaintyInMeters"))
    out["depth_m"] = _num(g("depth"))
    out["bathymetry_m"] = np.nan
    out["basis"] = g("basisOfRecord")
    issues = g("issues").map(lambda v: ";".join(v) if isinstance(v, (list, tuple)) else ("" if pd.isna(v) else str(v)))
    absent = g("occurrenceStatus").astype(str).str.upper().eq("ABSENT")
    out["flags"] = issues.where(~absent, issues + ";ABSENT")
    for r in TAXON_RANKS:
        out[r] = g(r)
    return out[REC_COLS].reset_index(drop=True)


def fetch_obis(args, site: Site, meta: dict) -> pd.DataFrame:
    """All OBIS records in the site and period (cursor paging with `after`). Exit 2 above --max-records."""
    q = {"geometry": site.wkt_for_query(), "startdate": f"{args.start_year}-01-01",
         "enddate": f"{args.end_year}-12-31"}
    total = int((http_json(f"{args.obis_url}/occurrence", {**q, "size": 1}, timeout=args.timeout) or {})
                .get("total", 0))
    meta["obis"] = {"source": "OBIS API v3", "url": f"{args.obis_url}/occurrence", "query": {**q},
                    "matched": total, "licence": "per dataset (CC0 / CC BY / CC BY-NC)"}
    LOG.info("OBIS: %d records match", total)
    if total > args.max_records:
        raise InputError(f"OBIS query matches {total} records > --max-records {args.max_records}; "
                         "use a shorter period or raise --max-records")
    frames, after = [], None
    while True:
        params = {**q, "size": OBIS_PAGE, "fields": ",".join(OBIS_FIELDS)}
        if after:
            params["after"] = after
        res = (http_json(f"{args.obis_url}/occurrence", params, timeout=args.timeout) or {}).get("results", [])
        if not res:
            break
        frames.append(pd.DataFrame(res))
        after = res[-1]["id"]
        LOG.info("OBIS: %d / %d", sum(len(f) for f in frames), total)
        if len(res) < OBIS_PAGE:
            break
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=OBIS_FIELDS)
    return df.drop_duplicates("id") if "id" in df.columns else df


def gbif_query(args, site: Site) -> dict:
    return {"geometry": site.wkt_for_query(), "hasCoordinate": "true", "hasGeospatialIssue": "false",
            "occurrenceStatus": "PRESENT", "year": f"{args.start_year},{args.end_year}"}


def fetch_gbif(args, site: Site, meta: dict, env=None) -> pd.DataFrame:
    """GBIF records: search API up to 100,000 records (per-year paging), else the download API (credentials).

    Without credentials a query above the search limit stops with exit 2 instead of being truncated."""
    env = os.environ if env is None else env
    q = gbif_query(args, site)
    total = int((http_json(f"{args.gbif_url}/occurrence/search", {**q, "limit": 0}, timeout=args.timeout) or {})
                .get("count", 0))
    meta["gbif"] = {"source": "GBIF occurrence search API", "url": f"{args.gbif_url}/occurrence/search",
                    "query": dict(q), "matched": total, "licence": "per dataset (CC0 / CC BY / CC BY-NC)",
                    "download_doi": None}
    LOG.info("GBIF: %d records match", total)
    if total > args.max_records:
        raise InputError(f"GBIF query matches {total} records > --max-records {args.max_records}")
    if total > GBIF_SEARCH_CAP:
        if not args.gbif_credentials:
            raise InputError(f"GBIF query matches {total} records, above the {GBIF_SEARCH_CAP:,} records the search "
                             "API can return. Set GBIF_USER, GBIF_PWD and GBIF_EMAIL (see .env.example) to use the "
                             "GBIF download API, or use a shorter period.")
        return fetch_gbif_download(args, q, meta, env)

    def one_year(year):
        rows, offset = [], 0
        while True:
            r = http_json(f"{args.gbif_url}/occurrence/search",
                          {**q, "year": str(year), "limit": GBIF_PAGE, "offset": offset}, timeout=args.timeout) or {}
            res = r.get("results", [])
            rows.extend(res)
            offset += len(res)
            if not res or r.get("endOfRecords"):
                return rows

    rows = []
    with ThreadPoolExecutor(GBIF_YEAR_WORKERS) as ex:
        for year, part in zip(range(args.start_year, args.end_year + 1),
                              ex.map(one_year, range(args.start_year, args.end_year + 1))):
            rows.extend(part)
            if part:
                LOG.info("GBIF %d: %d records (total %d / %d)", year, len(part), len(rows), total)
    df = pd.DataFrame(rows)
    return df.drop_duplicates("key") if "key" in df.columns else df


def gbif_download_predicate(q: dict) -> dict:
    """The GBIF download API predicate equivalent to the search query `q`."""
    y0, y1 = q["year"].split(",")
    return {"type": "and", "predicates": [
        {"type": "within", "geometry": q["geometry"]},
        {"type": "equals", "key": "HAS_COORDINATE", "value": "true"},
        {"type": "equals", "key": "HAS_GEOSPATIAL_ISSUE", "value": "false"},
        {"type": "equals", "key": "OCCURRENCE_STATUS", "value": "PRESENT"},
        {"type": "greaterThanOrEquals", "key": "YEAR", "value": y0},
        {"type": "lessThanOrEquals", "key": "YEAR", "value": y1}]}


def fetch_gbif_download(args, q: dict, meta: dict, env) -> pd.DataFrame:
    """GBIF download API (SIMPLE_CSV): request, wait until ready, read the zip. Needs GBIF_USER/PWD/EMAIL.

    PROTOTYPE: written to the API documentation, not yet run against GBIF (no account available, PLAN.md Q7)."""
    body = {"creator": env["GBIF_USER"], "notificationAddresses": [env["GBIF_EMAIL"]], "sendNotification": False,
            "format": "SIMPLE_CSV", "predicate": gbif_download_predicate(q)}
    auth = base64.b64encode(f"{env['GBIF_USER']}:{env['GBIF_PWD']}".encode()).decode()
    hdr = {"Content-Type": "application/json", "Authorization": f"Basic {auth}"}
    key = http_get(f"{args.gbif_url}/occurrence/download/request", data=json.dumps(body).encode(), headers=hdr,
                   method="POST", timeout=args.timeout).decode().strip()
    LOG.info("GBIF download %s requested; waiting", key)
    for _ in range(360):                       # up to 3 h
        st = http_json(f"{args.gbif_url}/occurrence/download/{key}", timeout=args.timeout) or {}
        if st.get("status") == "SUCCEEDED":
            break
        if st.get("status") in ("FAILED", "KILLED", "CANCELLED"):
            raise RuntimeError(f"GBIF download {key} {st.get('status')}")
        time.sleep(30)
    else:
        raise RuntimeError(f"GBIF download {key} not ready after 3 h")
    meta["gbif"].update({"source": "GBIF occurrence download API", "download_key": key, "download_doi": st.get("doi")})
    z = zipfile.ZipFile(io.BytesIO(http_get(st["downloadLink"], timeout=args.timeout * 10)))
    name = [n for n in z.namelist() if n.endswith(".csv")][0]
    with z.open(name) as fh:
        return pd.read_csv(fh, sep="\t", dtype=str, quoting=csv.QUOTE_NONE, on_bad_lines="skip")


# ---- cleaning ---------------------------------------------------------------------------------------------------------
def clean_records(rec: pd.DataFrame, args, site: Site, log: list) -> pd.DataFrame:
    """Remove unusable records step by step; every step appends {step, source, removed, remaining} to `log`.

    Flags, not removals: ON_LAND (OBIS), DEPTH_CONFLICT (record deeper than the sea at the point)."""
    from shapely import contains_xy, prepare

    def step(name, keep, why):
        nonlocal rec
        for src in sorted(rec["source"].unique()):
            m = rec["source"] == src
            log.append({"step": name, "source": src, "removed": int((m & ~keep).sum()),
                        "remaining": int((m & keep).sum()), "rule": why})
        rec = rec[keep].reset_index(drop=True)

    for src in sorted(rec["source"].unique()):
        log.append({"step": "downloaded", "source": src, "removed": 0,
                    "remaining": int((rec["source"] == src).sum()), "rule": "records returned by the service"})
    if rec.empty:
        return rec
    step("absence records", ~rec["flags"].fillna("").str.contains("ABSENT"), "occurrenceStatus absent / absence")
    step("no coordinates", rec["lat"].notna() & rec["lon"].notna(), "missing decimal latitude/longitude")
    issues = rec["flags"].fillna("").str.upper().str.split(";")
    step("coordinate issues", ~issues.map(lambda s: bool(GBIF_DROP_ISSUES & set(s))),
         "GBIF issues: " + ", ".join(sorted(GBIF_DROP_ISSUES)))
    step("outside period", rec["year"].between(args.start_year, args.end_year),
         f"year outside {args.start_year}-{args.end_year}")
    prepare(site.geom)
    step("outside site", pd.Series(contains_xy(site.geom, rec["lon"].values, rec["lat"].values), index=rec.index),
         "point not inside the site polygon (exact clip)")
    step("fossil / living specimen", ~rec["basis"].astype(str).str.lower().isin(DROP_BASIS),
         "basisOfRecord FossilSpecimen or LivingSpecimen")
    step("not identified to species", rec["species"].notna(), "no species-level name")
    # flags (records are kept)
    fl = rec["flags"].fillna("").str.upper()
    rec["on_land"] = fl.str.contains("ON_LAND")
    if args.depth_check:
        deeper = rec["depth_m"] > rec["bathymetry_m"].abs() * 1.1 + DEPTH_TOLERANCE_M
        rec["depth_conflict"] = deeper.fillna(False) | fl.str.contains("DEPTH_EXCEEDS_BATH")
    else:
        rec["depth_conflict"] = False
    return rec


def deduplicate(rec: pd.DataFrame, log: list) -> pd.DataFrame:
    """Remove duplicates within each source, then GBIF copies of OBIS records (OBIS is kept: it has AphiaIDs).

    Within a source: same species, date, coordinates (4 decimals) and dataset. Between sources: the same
    occurrenceID, or the same species, date and coordinates."""
    if rec.empty:
        return rec
    lat4, lon4 = rec["lat"].round(COORD_DECIMALS_DEDUPE), rec["lon"].round(COORD_DECIMALS_DEDUPE)
    key = rec["species"].astype(str) + "|" + rec["event_date"].astype(str) + "|" + lat4.astype(str) + "|" + lon4.astype(str)
    n0 = rec.groupby("source").size()
    within = rec.assign(_k=key + "|" + rec["dataset"].astype(str)).duplicated(["source", "_k"])
    rec, key = rec[~within].reset_index(drop=True), key[~within].reset_index(drop=True)
    for src, n in n0.items():
        log.append({"step": "duplicates within source", "source": src,
                    "removed": int(n - (rec["source"] == src).sum()), "remaining": int((rec["source"] == src).sum()),
                    "rule": "same species, date, coordinates (4 decimals) and dataset"})
    obis = rec["source"] == "OBIS"
    oid = rec["occurrence_id"].astype(str).str.strip()
    has_oid = rec["occurrence_id"].notna() & (oid != "") & (oid.str.lower() != "nan")
    obis_ids = set(oid[obis & has_oid])
    obis_keys = set(key[obis])
    dup = ~obis & ((has_oid & oid.isin(obis_ids)) | key.isin(obis_keys))
    n_gbif = int((~obis).sum())
    rec = rec[~dup].reset_index(drop=True)
    if n_gbif:
        log.append({"step": "duplicates between sources", "source": "GBIF", "removed": int(dup.sum()),
                    "remaining": int(n_gbif - dup.sum()),
                    "rule": "GBIF record with the occurrenceID, or the species/date/coordinates, of an OBIS record"})
    return rec


# =====================================================================================================================
# WoRMS: AphiaIDs, environment, distributions (cached)
# =====================================================================================================================
class Worms:
    """WoRMS REST client with a JSON cache (names -> records, ids -> records, ids -> distributions)."""
    FAILED = object()

    def __init__(self, url, cache_file: Path | None, timeout, offline=False):
        self.url, self.cache_file, self.timeout, self.offline = url, cache_file, timeout, offline
        self.c = {"matches": {}, "ids": {}, "dist": {}}
        if cache_file and cache_file.exists():
            try:
                self.c.update(json.loads(cache_file.read_text(encoding="utf-8")))
            except ValueError:
                LOG.warning("WoRMS cache %s unreadable; starting empty", cache_file)
        self.calls = 0
        self.failed = set()          # AphiaIDs whose distribution could not be fetched in this run

    def save(self, path: Path | None = None):
        """Write the cache to `path`, or back to the cache file. An offline cache (read from a saved sources folder,
        possibly read-only, e.g. the bundled sample) is never written back."""
        if path is None and self.offline:
            return
        path = path or self.cache_file
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(self.c), encoding="utf-8")

    def _get(self, path, params=None):
        if self.offline:
            return None
        self.calls += 1
        try:
            return http_json(f"{self.url}/{path}", params, timeout=self.timeout)
        except NotFoundError:
            return None

    def match_names(self, names):
        """name -> the first *exact* WoRMS record with an accepted id (accepted names first), or None.

        Phonetic / near matches are not used: they can attach a land species to a marine homonym (e.g. the deer
        Axis axis). All candidates are cached, so the rule can change without new requests."""
        todo = [n for n in dict.fromkeys(names) if n not in self.c["matches"]]
        chunks = [todo[i:i + WORMS_BATCH] for i in range(0, len(todo), WORMS_BATCH)]
        if chunks and not self.offline:
            # one batch of 50 names takes ~20 s at WoRMS (2026-12-15), so a few batches run in parallel
            LOG.info("WoRMS: matching %d names in %d batches", len(todo), len(chunks))

            def one(chunk):
                # AphiaRecordsByNames with like=false: exact names only. The fuzzy AphiaRecordsByMatchNames timed
                # out (> 60 s) on batches of land taxa (2026-12-15); exact matching is all the tool accepts anyway.
                return chunk, self._get("AphiaRecordsByNames", [("scientificnames[]", n) for n in chunk] +
                                        [("like", "false"), ("marine_only", "false")])
            with ThreadPoolExecutor(WORMS_MATCH_WORKERS) as ex:
                for k, (chunk, res) in enumerate(ex.map(one, chunks), 1):
                    for n, matches in zip(chunk, res or [[]] * len(chunk)):
                        recs = sorted((matches or []), key=lambda m: str(m.get("status", "")) != "accepted")
                        self.c["matches"][n] = [{**{kk: m.get(kk) for kk in WORMS_KEEP}, "match_type": "exact"}
                                                for m in recs]
                    LOG.info("WoRMS: name batch %d / %d", k, len(chunks))
        out = {}
        for n in names:
            cands = [m for m in self.c["matches"].get(n) or [] if m.get("match_type") in WORMS_MATCH_TYPES
                     and m.get("valid_AphiaID") and str(m.get("status", "")).lower() not in ("quarantined", "deleted")]
            out[n] = cands[0] if cands else None
        return out

    def records(self, ids):
        """AphiaID -> WoRMS record."""
        ids = [str(int(i)) for i in dict.fromkeys(ids) if pd.notna(i)]
        todo = [i for i in ids if i not in self.c["ids"]]
        if todo and not self.offline:
            LOG.info("WoRMS: %d taxon records", len(todo))
        for k in range(0, len(todo), WORMS_BATCH):
            chunk = todo[k:k + WORMS_BATCH]
            res = self._get("AphiaRecordsByAphiaIDs", [("aphiaids[]", i) for i in chunk])
            if res is None and self.offline:
                break
            got = {str(r.get("AphiaID")): r for r in (res or []) if r}
            for i in chunk:
                self.c["ids"][i] = got.get(i)
        return {i: self.c["ids"].get(i) for i in ids}

    def distributions(self, ids):
        """AphiaID -> list of WoRMS distribution records (WRiMS status in establishmentMeans)."""
        ids = [str(int(i)) for i in dict.fromkeys(ids) if pd.notna(i)]
        todo = [i for i in ids if i not in self.c["dist"]]
        if todo and not self.offline:
            LOG.info("WoRMS: distributions of %d species", len(todo))

            def one(x):
                # a taxon whose distribution WoRMS cannot serve (e.g. HTTP 500 on every retry, seen for AphiaID
                # 127246 on 2026-12-16) must not stop the run: it is reported and not cached, so it is retried later
                try:
                    return self._get(f"AphiaDistributionsByAphiaID/{x}")
                except RuntimeError as exc:
                    LOG.warning("WoRMS distribution of AphiaID %s unavailable: %s", x, str(exc)[:120])
                    return self.FAILED
            with ThreadPoolExecutor(WORMS_WORKERS) as ex:
                for i, res in zip(todo, ex.map(one, todo)):
                    if res is self.FAILED:
                        self.failed.add(i)
                    else:
                        self.c["dist"][i] = res or []
        return {i: self.c["dist"].get(i) for i in ids}


def resolve_taxa(rec: pd.DataFrame, worms: Worms, log: list, always_keep=frozenset()) -> tuple[pd.DataFrame,
                                                                                               pd.DataFrame]:
    """Give every record its accepted WoRMS AphiaID, name, taxonomy and environment flags.

    Returns (marine/brackish records, table of taxa set aside: not in WoRMS, or not marine/brackish). Taxa whose
    accepted AphiaID is in `always_keep` (species on the bundled EU/regional or Union lists) are kept whatever their
    WoRMS environment flags: WoRMS flags e.g. some coastal waterbirds as not marine."""  # noqa: D401
    if rec.empty:
        return rec.assign(accepted_aphiaid=pd.Series(dtype=float)), pd.DataFrame()
    need = rec.loc[rec["aphiaid"].isna(), "species"].dropna().unique().tolist()
    matched = worms.match_names(need)
    by_name = {n: (m or {}).get("valid_AphiaID") for n, m in matched.items()}
    rec["aphiaid"] = rec["aphiaid"].fillna(rec["species"].map(by_name)).astype(float)
    wr = worms.records(rec["aphiaid"].dropna().unique())
    acc = {float(k): (v or {}).get("valid_AphiaID") or (v or {}).get("AphiaID") for k, v in wr.items()}
    rec["accepted_aphiaid"] = rec["aphiaid"].map(acc).astype(float)
    wr_acc = worms.records(rec["accepted_aphiaid"].dropna().unique())

    def field(i, f):
        r = wr_acc.get(str(int(i))) if pd.notna(i) else None
        return (r or {}).get(f)
    ids = rec["accepted_aphiaid"]
    uniq = ids.dropna().unique()
    info = {i: {f: field(i, f) for f in ["scientificname", "rank", "isMarine", "isBrackish", "isFreshwater",
                                          "isTerrestrial", "status"] + TAXON_RANKS} for i in uniq}
    rec["accepted_name"] = ids.map(lambda i: info.get(i, {}).get("scientificname")).fillna(rec["species"])
    for r in TAXON_RANKS:
        rec[r] = ids.map(lambda i, r=r: info.get(i, {}).get(r)).fillna(rec[r])
    marine = ids.map(lambda i: bool(info.get(i, {}).get("isMarine")) or bool(info.get(i, {}).get("isBrackish")))
    in_worms = ids.notna() & ids.map(lambda i: i in info and info[i].get("scientificname") is not None)
    env_unknown = in_worms & ids.map(lambda i: all(info.get(i, {}).get(f) is None for f in
                                                   ("isMarine", "isBrackish", "isFreshwater", "isTerrestrial")))
    listed = ids.map(lambda i: pd.notna(i) and int(i) in always_keep)
    keep = in_worms & (marine | env_unknown | listed)
    aside = rec[~keep].copy()
    aside["reason"] = np.where(~in_worms[~keep], "not found in WoRMS", "not marine or brackish (WoRMS environment flags)")
    for src in sorted(rec["source"].unique()):
        m = rec["source"] == src
        log.append({"step": "not marine / not in WoRMS", "source": src, "removed": int((m & ~keep).sum()),
                    "remaining": int((m & keep).sum()),
                    "rule": "taxon not in WoRMS, or WoRMS flags it neither marine nor brackish (listed separately); "
                            "species on the EU/regional protected list are always kept"})
    non_marine = (aside.groupby(["species", "reason"], dropna=False)
                  .agg(records=("record_id", "size"), aphiaid=("accepted_aphiaid", "first"),
                       class_=("class", "first")).reset_index().rename(columns={"class_": "class"})
                  .sort_values("records", ascending=False)) if len(aside) else pd.DataFrame(
        columns=["species", "reason", "records", "aphiaid", "class"])
    return rec[keep].reset_index(drop=True), non_marine


# =====================================================================================================================
# Reference lists
# =====================================================================================================================
def load_protected() -> pd.DataFrame:
    p = pd.read_csv(PROTECTED_SPECIES_CSV, dtype=str)
    p["aphiaid"] = _num(p["aphiaid"])
    p["gbif_taxon_key"] = _num(p["gbif_taxon_key"])
    return p


def listing_text(row) -> str:
    """Short listing summary, e.g. 'HD II, IV; BD I; OSPAR; HELCOM VU'."""
    parts = []
    if isinstance(row.get("hd_annex"), str) and row["hd_annex"].strip():
        parts.append(f"HD {row['hd_annex'].strip()}")
    if str(row.get("bd_annex_i", "")).strip().lower() in ("true", "yes", "1", "i"):
        parts.append("BD I")
    if str(row.get("ospar", "")).strip().lower() in ("true", "yes", "1"):
        parts.append("OSPAR")
    if isinstance(row.get("barcelona_annex"), str) and row["barcelona_annex"].strip():
        parts.append(f"Barcelona {row['barcelona_annex'].strip()}")
    if isinstance(row.get("helcom_category"), str) and row["helcom_category"].strip():
        parts.append(f"HELCOM {row['helcom_category'].strip()}")
    if isinstance(row.get("other_lists"), str) and row["other_lists"].strip():
        parts.append(row["other_lists"].strip())
    return "; ".join(parts)


def match_list(inv: pd.DataFrame, ref: pd.DataFrame, id_col="aphiaid", key_col="gbif_taxon_key",
               name_col="scientific_name") -> pd.Series:
    """For each inventory row, the index of the matching reference row (AphiaID, then GBIF key, then name)."""
    by_id = {int(v): i for i, v in ref[id_col].items() if pd.notna(v)} if id_col in ref else {}
    by_key = {int(v): i for i, v in ref[key_col].items() if pd.notna(v)} if key_col in ref else {}
    by_name = {str(v).strip().lower(): i for i, v in ref[name_col].items() if pd.notna(v)} if name_col in ref else {}

    def one(r):
        for v, d in ((r.get("aphiaid"), by_id), (r.get("gbif_key"), by_key)):
            if pd.notna(v) and int(v) in d:
                return d[int(v)]
        for n in (r.get("species"), r.get("accepted_name")):
            if isinstance(n, str) and n.lower() in by_name:
                return by_name[n.lower()]
        return None
    return inv.apply(one, axis=1)


# =====================================================================================================================
# Habitats
# =====================================================================================================================
def fetch_euseamap(args, site: Site, meta: dict, warnings: list) -> dict | None:
    """EUSeaMap 2025 polygons around the site (WFS, paged). Returns a GeoJSON FeatureCollection or None.

    The paging logic is that of BAT-marine_habitat_diversity (server limit 1000 features per request)."""
    minx, miny, maxx, maxy = site.geom.bounds
    m = WFS_MARGIN_DEG
    layer = EUSM_LAYER_TEMPLATE.format(args.eusm_level)
    base = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": layer,
            "outputFormat": "application/json", "srsName": WGS84,
            "bbox": f"{minx - m:.6f},{miny - m:.6f},{maxx + m:.6f},{maxy + m:.6f},{WGS84}"}
    byid, matched, start, paged, pages = {}, None, 0, False, 0
    try:
        while True:
            q = {**base, "count": WFS_PAGE, "startIndex": start} if paged else base
            gj = http_json(args.wfs_url, q, timeout=args.timeout * 2)
            got = (gj or {}).get("features", [])
            pages += 1
            if not paged:
                matched = (gj or {}).get("numberMatched")
                if isinstance(matched, int) and matched > len(got):
                    paged = True
                    continue
            for k, f in enumerate(got):
                byid.setdefault(f.get("id") or f"p{pages}_{k}", f)
            start += len(got)
            if not paged or not got or start >= matched:
                break
    except (RuntimeError, InputError, NotFoundError) as exc:
        warnings.append(f"EUSeaMap WFS unavailable ({exc}); no habitat results")
        LOG.warning(warnings[-1])
        return None
    meta["habitats"] = {"source": "EMODnet Seabed Habitats EUSeaMap 2025", "layer": layer, "url": args.wfs_url,
                        "features": len(byid), "number_matched": matched, "pages": pages, "licence": "CC BY 4.0"}
    LOG.info("EUSeaMap: %d features (%s)", len(byid), layer)
    return {"type": "FeatureCollection", "features": list(byid.values())}


def eunis_label(code, codes: dict) -> str:
    return codes.get(code, "")


def habitat_pieces(fc: dict, site: Site) -> list[dict]:
    """Clip EUSeaMap polygons to the site (EPSG:3035) without double counting overlaps.

    The generalised polygons overlap slightly, so they are taken largest first and each one only adds the part not
    yet covered. Returns [{code, name, biozone, substrate, energy, geom (EPSG:3035)}]."""
    from shapely import make_valid
    from shapely.geometry import shape
    from shapely.strtree import STRtree
    feats = []
    for f in fc.get("features", []):
        if not f.get("geometry"):
            continue
        g = shape(f["geometry"])
        if not g.is_valid:
            g = make_valid(g)
        g = to_ea(g)
        if g.is_empty or not g.intersects(site.geom_ea):
            continue
        p = f.get("properties") or {}
        code = str(p.get("eunis2019c") or "").strip()
        label = str(p.get("eunis2019d") or p.get("all2019d") or "")
        if code.lower() in MISSING_LABELS:
            code, label = "unclassified", "Not classified in EUSeaMap"
        feats.append({"id": str(f.get("id", "")), "code": code,
                      "name": label.split(":", 1)[1].strip() if ":" in label else label,
                      "biozone": p.get("biozone"), "substrate": p.get("substrate"), "energy": p.get("energy"),
                      "geom": g})
    feats.sort(key=lambda d: (-round(d["geom"].area, 1), d["id"]))
    out, placed = [], []
    for d in feats:
        piece = d["geom"].intersection(site.geom_ea)
        if placed:
            tree = STRtree(placed)
            for j in tree.query(piece):
                piece = piece.difference(placed[j])
                if piece.is_empty:
                    break
        piece = _polygonal(piece)
        if piece is None or piece.area < 1.0:
            continue
        placed.append(piece)
        out.append({**d, "geom": piece})
    return out


def _polygonal(g):
    """Keep only the polygon parts of a geometry (None if there are none)."""
    from shapely.geometry import MultiPolygon, Polygon
    if g.is_empty:
        return None
    if isinstance(g, (Polygon, MultiPolygon)):
        return g
    polys = [p for p in getattr(g, "geoms", []) if isinstance(p, (Polygon, MultiPolygon))]
    if not polys:
        return None
    from shapely.ops import unary_union
    return unary_union(polys)


def habitat_area_table(pieces, site: Site, codes: dict) -> pd.DataFrame:
    """Area (km²) and share of the site per EUNIS class, plus an 'unmapped' row; shares add up to 100 %."""
    rows = {}
    for d in pieces:
        r = rows.setdefault(d["code"], {"code": d["code"], "habitat": d["name"] or codes.get(d["code"], ""),
                                        "area_km2": 0.0, "biozone": {}, "substrate": {}, "n_polygons": 0})
        a = d["geom"].area / 1e6
        r["area_km2"] += a
        r["n_polygons"] += 1
        for k in ("biozone", "substrate"):
            r[k][d[k]] = r[k].get(d[k], 0) + a
    tab = []
    for r in rows.values():
        tab.append({"code": r["code"], "habitat": r["habitat"] or codes.get(r["code"], ""),
                    "area_km2": r["area_km2"], "share_pct": 100 * r["area_km2"] / site.area_km2,
                    "biozone": max(r["biozone"], key=r["biozone"].get) if r["biozone"] else "",
                    "substrate": max(r["substrate"], key=r["substrate"].get) if r["substrate"] else "",
                    "n_polygons": r["n_polygons"]})
    df = pd.DataFrame(tab, columns=["code", "habitat", "area_km2", "share_pct", "biozone", "substrate", "n_polygons"])
    df = df.sort_values("area_km2", ascending=False).reset_index(drop=True)
    unmapped = max(site.area_km2 - df["area_km2"].sum(), 0.0)
    if unmapped > 1e-6:
        df = pd.concat([df, pd.DataFrame([{"code": "unmapped", "habitat": "Not covered by EUSeaMap",
                                           "area_km2": unmapped, "share_pct": 100 * unmapped / site.area_km2,
                                           "biozone": "", "substrate": "", "n_polygons": 0}])], ignore_index=True)
    return df


def code_colour(code: str, i: int | None = None) -> str:
    """Stable colour per EUNIS code: a qualitative palette for the largest classes, else a hash -> HSL colour
    (same idea as habitatColor() in docs/DOCS-marine_natura2000_extents_summary.html)."""
    palette = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#8c564b",
               "#17becf", "#bcbd22", "#7f7f7f", "#d62728"]
    if code in ("unmapped", "unclassified"):
        return "#d9d9d9"
    if i is not None and i < len(palette):
        return palette[i]
    h = int(hashlib.md5(code.encode()).hexdigest(), 16) % 360
    r, g, b = colorsys.hls_to_rgb(h / 360, 0.48, 0.58)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def eunis_ancestors(code: str) -> list[str]:
    """'MB232' -> ['MB232', 'MB23', 'MB2', 'MB', 'M'] (EUNIS marine codes add one character per level)."""
    return [code[:k] for k in range(len(code), 0, -1)]


def annex1_table(hab: pd.DataFrame, cross: pd.DataFrame, annex: pd.DataFrame) -> pd.DataFrame:
    """EUNIS -> Annex I per mapped class (fallback classes of PLAN.md 6.5: the crosswalk has no relationship types).

    match = 'single candidate' (one Annex I type; relationship not verified), 'ambiguous' (several) or
    'unresolved' (none). When a code is not in the crosswalk, its nearest listed parent code is used (via_code)."""
    xw = {}
    for f, t in cross[["from", "to"]].itertuples(index=False):
        xw.setdefault(str(f), set())
        if isinstance(t, str) and t.strip() and t.strip().upper() != "NA":
            xw[str(f)].add(t.strip())
    names = dict(zip(annex["code"].astype(str), annex["name"]))
    prio = dict(zip(annex["code"].astype(str), annex["priority"].astype(str).str.lower().eq("true")))
    rows = []
    for r in hab.itertuples():
        if r.code in ("unmapped", "unclassified"):
            continue
        via = next((c for c in eunis_ancestors(r.code) if c in xw), None)
        cands = sorted(xw.get(via, set())) if via else []
        match = "unresolved" if not cands else ("single candidate" if len(cands) == 1 else "ambiguous")
        rows.append({"eunis": r.code, "eunis_habitat": r.habitat, "area_km2": r.area_km2, "share_pct": r.share_pct,
                     "via_code": via if via and via != r.code else "", "match": match,
                     "annex1_candidates": ";".join(cands),
                     "not_inferable": ";".join(f"{c}: {NOT_INFERABLE[c]}" for c in cands if c in NOT_INFERABLE)})
    per_class = pd.DataFrame(rows, columns=["eunis", "eunis_habitat", "area_km2", "share_pct", "via_code", "match",
                                            "annex1_candidates", "not_inferable"])
    out = []
    for code in sorted({c for v in per_class["annex1_candidates"] for c in v.split(";") if c}):
        has = per_class[per_class["annex1_candidates"].str.split(";").map(lambda s: code in s)]
        single = has[has["match"] == "single candidate"]
        out.append({"code": code, "habitat": names.get(code, ""), "priority": prio.get(code, False),
                    "area_single_km2": single["area_km2"].sum(), "area_max_km2": has["area_km2"].sum(),
                    "share_max_pct": has["share_pct"].sum(), "eunis": ";".join(has["eunis"]),
                    "match": "single candidate" if len(single) == len(has) else
                    ("ambiguous" if single.empty else "single candidate + ambiguous"),
                    "not_inferable": NOT_INFERABLE.get(code, "")})
    return per_class, pd.DataFrame(out, columns=["code", "habitat", "priority", "area_single_km2", "area_max_km2",
                                                 "share_max_pct", "eunis", "match", "not_inferable"])


def link_records(rec: pd.DataFrame, pieces: list, args) -> pd.Series:
    """EUNIS code of the habitat polygon that contains each record ('' when not linked).

    Only records with coordinate uncertainty below --max-uncertainty-m are linked; records without a value are
    linked only with --missing-uncertainty include."""
    from shapely import points
    from shapely.strtree import STRtree
    out = pd.Series("", index=rec.index, dtype=object)
    if rec.empty or not pieces:
        return out
    unc = rec["uncertainty_m"]
    ok = (unc < args.max_uncertainty_m) | (unc.isna() & (args.missing_uncertainty == "include"))
    if not ok.any():
        return out
    tf = transformer(WGS84, EQUAL_AREA)
    x, y = tf.transform(rec.loc[ok, "lon"].to_numpy(float), rec.loc[ok, "lat"].to_numpy(float))
    pts = points(x, y)
    tree = STRtree([d["geom"] for d in pieces])
    pi, gi = tree.query(pts, predicate="within")
    codes = np.array([d["code"] for d in pieces], dtype=object)
    idx = rec.index[ok]
    linked = pd.Series(codes[gi], index=idx[pi])
    out.loc[linked.index[~linked.index.duplicated()]] = linked[~linked.index.duplicated()]
    return out


# =====================================================================================================================
# Characteristic species (merged list without duplicates, PLAN.md 3.5.1)
# =====================================================================================================================
CHAR_COLS = ["eunis_code", "aphiaid", "scientific_name", "rank", "roles", "sources", "n_sources", "region"]


def merge_characteristic(rows: pd.DataFrame, accepted: dict | None = None) -> pd.DataFrame:
    """Merge characteristic / key species from several sources into one row per (EUNIS code, accepted AphiaID).

    `rows` has columns eunis_code, aphiaid, scientific_name, rank, role, source, region. `accepted` maps an AphiaID
    to (accepted AphiaID, accepted name, rank); synonyms and subspecies are folded into the accepted species.
    A species listed for a parent EUNIS code is not repeated for its child codes (it is kept at the most general
    level only: when a site has MB232, species of MB2, MB23 and MB232 all apply, each once)."""
    if rows.empty:
        return pd.DataFrame(columns=CHAR_COLS)
    r = rows.copy()
    accepted = accepted or {}

    def acc(row):
        a = accepted.get(int(row["aphiaid"])) if pd.notna(row["aphiaid"]) else None
        if a:
            return pd.Series({"aphiaid": a[0], "scientific_name": a[1], "rank": a[2]})
        return pd.Series({"aphiaid": row["aphiaid"], "scientific_name": row["scientific_name"], "rank": row["rank"]})
    r[["aphiaid", "scientific_name", "rank"]] = r.apply(acc, axis=1)
    r["rank"] = r["rank"].astype(str).str.lower()
    r["region"] = r["region"].fillna("all")
    # one row per (code, species, region)
    g = (r.groupby(["eunis_code", "aphiaid", "region"], dropna=False)
         .agg(scientific_name=("scientific_name", "first"), rank=("rank", "first"),
              roles=("role", lambda s: ";".join(sorted(set(s), key=lambda x: ROLE_ORDER.index(x)
                                                       if x in ROLE_ORDER else 99))),
              sources=("source", lambda s: ";".join(sorted(set(s)))))
         .reset_index())
    # drop a species at a code when it is already listed at an ancestor code (same region or 'all')
    keep = []
    listed = {(c, a, reg) for c, a, reg in g[["eunis_code", "aphiaid", "region"]].itertuples(index=False)}
    for c, a, reg in g[["eunis_code", "aphiaid", "region"]].itertuples(index=False):
        anc = eunis_ancestors(c)[1:]
        keep.append(not any((p, a, rr) in listed for p in anc for rr in (reg, "all")))
    g = g[keep].copy()
    g["n_sources"] = g["sources"].str.count(";") + 1
    return g[CHAR_COLS].sort_values(["eunis_code", "scientific_name"]).reset_index(drop=True)


def characteristic_for_site(char: pd.DataFrame, site_codes: list[str], regions: list[str]) -> pd.DataFrame:
    """Rows of the merged list that apply to the site, for regions 'all' or the site's MSFD region / subregion.

    match_level 'class or parent': listed for the mapped class or one of its parents (expected in the class);
    'sub-type': listed for a finer code below the mapped class (e.g. HELCOM HUB biotopes MB5311 under a EUSeaMap
    class MB53), so characteristic of a habitat the class may contain. Both are reported, separately."""
    if char.empty:
        return char.assign(class_code="", match_level="")
    reg_ok = char["region"].isin(["all"] + [r for r in regions if r])
    rows = []
    for code in site_codes:
        anc = set(eunis_ancestors(code))
        up = char[reg_ok & char["eunis_code"].isin(anc)]
        down = char[reg_ok & char["eunis_code"].str.startswith(code) & (char["eunis_code"] != code)]
        down = down[~down["aphiaid"].isin(set(up["aphiaid"]))].drop_duplicates("aphiaid")
        rows.append(up.assign(class_code=code, match_level="class or parent"))
        rows.append(down.assign(class_code=code, match_level="sub-type"))
    return pd.concat(rows, ignore_index=True) if rows else char.iloc[0:0].assign(class_code="", match_level="")


def characteristic_match(cs: pd.DataFrame, inv: pd.DataFrame, rec: pd.DataFrame, hab_link: pd.Series):
    """Recorded yes/no for each characteristic species at site level and habitat level (linked records)."""
    if cs.empty:
        return cs.assign(recorded_site=pd.Series(dtype=bool), records_site=pd.Series(dtype=int),
                         last_year=pd.Series(dtype=float), recorded_in_class=pd.Series(dtype=bool)), \
            pd.DataFrame(columns=["class_code", "n_expected", "n_recorded_site", "n_recorded_in_class",
                                  "n_subtype_species", "n_subtype_recorded", "share_recorded_pct"])
    recorded = set(inv["aphiaid"].dropna().astype(int))
    genera = set(inv["genus"].dropna().astype(str))
    n_by = inv.set_index(inv["aphiaid"].astype("Int64"))["records"].to_dict()
    last_by = inv.set_index(inv["aphiaid"].astype("Int64"))["last_year"].to_dict()
    linked = rec.assign(hab=hab_link)
    linked = linked[linked["hab"] != ""]

    def site_hit(row):
        if str(row["rank"]) == "genus":
            return row["scientific_name"] in genera
        return pd.notna(row["aphiaid"]) and int(row["aphiaid"]) in recorded
    out = cs.copy()
    out["recorded_site"] = out.apply(site_hit, axis=1)
    out["records_site"] = out["aphiaid"].map(lambda a: int(n_by.get(int(a), 0)) if pd.notna(a) else 0)
    out["last_year"] = out["aphiaid"].map(lambda a: last_by.get(int(a)) if pd.notna(a) else np.nan)
    in_class = {(c, int(a)) for c, a in linked[["hab", "accepted_aphiaid"]].dropna().itertuples(index=False)}
    out["recorded_in_class"] = out.apply(
        lambda r: pd.notna(r["aphiaid"]) and (r["class_code"], int(r["aphiaid"])) in in_class, axis=1)
    if "match_level" not in out.columns:
        out["match_level"] = "class or parent"
    lvl = out["match_level"] == "class or parent"
    g = out.assign(exp=lvl, sub=~lvl, rec_exp=lvl & out["recorded_site"], rec_sub=~lvl & out["recorded_site"],
                   rec_cls=lvl & out["recorded_in_class"])
    summ = (g.groupby("class_code")
            .agg(n_expected=("exp", "sum"), n_recorded_site=("rec_exp", "sum"), n_recorded_in_class=("rec_cls", "sum"),
                 n_subtype_species=("sub", "sum"), n_subtype_recorded=("rec_sub", "sum"))
            .reset_index())
    summ["share_recorded_pct"] = 100 * summ["n_recorded_site"] / summ["n_expected"].clip(lower=1)
    return out, summ


# =====================================================================================================================
# Species tables and modules
# =====================================================================================================================
def species_inventory(rec: pd.DataFrame, hab_link: pd.Series) -> pd.DataFrame:
    """One row per accepted AphiaID."""
    if rec.empty:
        return pd.DataFrame(columns=["aphiaid", "species", "kingdom", "phylum", "class", "order", "family", "genus",
                                     "records", "records_obis", "records_gbif", "first_year", "last_year",
                                     "records_linked", "gbif_key"])
    r = rec.assign(linked=(hab_link != "").values, is_obis=rec["source"].eq("OBIS"), is_gbif=rec["source"].eq("GBIF"))
    inv = (r.groupby("accepted_aphiaid")
           .agg(species=("accepted_name", "first"), **{k: (k, "first") for k in TAXON_RANKS},
                records=("record_id", "size"), records_obis=("is_obis", "sum"), records_gbif=("is_gbif", "sum"),
                first_year=("year", "min"), last_year=("year", "max"), records_linked=("linked", "sum"),
                gbif_key=("gbif_key", "first"))
           .reset_index().rename(columns={"accepted_aphiaid": "aphiaid"}))
    inv["aphiaid"] = inv["aphiaid"].astype("Int64")
    for c in ("first_year", "last_year"):
        inv[c] = inv[c].astype(int)
    return inv.sort_values("records", ascending=False).reset_index(drop=True)


def conservation_table(inv: pd.DataFrame, prot: pd.DataFrame, end_year: int) -> pd.DataFrame:
    """Species of the inventory on an EU or regional list, with the last year recorded and a 'recent' flag."""
    cols = ["aphiaid", "species", "class", "listing", "hd_annex", "bd_annex_i", "ospar", "barcelona_annex",
            "helcom_category", "records", "first_year", "last_year", "recent", "common_name"]
    if inv.empty:
        return pd.DataFrame(columns=cols)
    idx = match_list(inv, prot)
    hit = inv[idx.notna()].copy()
    if hit.empty:
        return pd.DataFrame(columns=cols)
    pr = prot.loc[idx[idx.notna()].astype(int).values].reset_index(drop=True)
    hit = hit.reset_index(drop=True)
    for c in ("hd_annex", "bd_annex_i", "ospar", "barcelona_annex", "helcom_category"):
        hit[c] = pr[c].fillna("")
    hit["common_name"] = pr["common_name_en"].fillna("")
    hit["listing"] = pr.apply(listing_text, axis=1)
    hit["recent"] = hit["last_year"] > end_year - RECENT_YEARS
    return hit[cols].sort_values(["listing", "species"]).reset_index(drop=True)


def region_words(regions: dict, country: str) -> set[str]:
    """Locality words that place a WoRMS distribution record in the site's region (lower case).

    The site's IHO seas, the localities of its MSFD subregion (or of its region when it has no subregion) and its
    country's EEZ. Ocean-wide words are not used: "North Atlantic" would match "Brazilian part of the North Atlantic
    Ocean" (seen for Cancer pagurus in the first validation run)."""
    words = set(regions.get("iho_seas", []))
    reg = regions.get("msfd_subregion") or regions.get("msfd_region") or ""
    words |= set(REGION_LOCALITIES.get(reg, []))
    if reg:
        words.add(reg)
    words |= {f"{adj} Exclusive Economic Zone" for adj in COUNTRY_ADJ.get(country, [])}
    return {str(w).lower() for w in words if isinstance(w, str) and w}


def ias_tables(inv, rec, union, worms: Worms, regions: dict, site: Site, args):
    """Union-list IAS and marine NIS (WoRMS/WRiMS alien status in the site's region) with first/last year.

    A species counts as NIS for the site only when WoRMS lists it as Alien in a locality of the site's region (IHO
    sea names, MSFD region names and the site country's EEZ); 'alien elsewhere' is reported separately."""
    ucols = ["aphiaid", "species", "union_list_name", "records", "first_year", "last_year", "new_in_period"]
    ncols = ["aphiaid", "species", "class", "nis_status", "localities", "records", "first_year", "last_year",
             "new_in_period", "union_list"]
    if inv.empty:
        return pd.DataFrame(columns=ucols), pd.DataFrame(columns=ncols), pd.DataFrame(columns=["year", "new_nis"])
    # Union list
    idx = match_list(inv, union, id_col="aphiaid", key_col="gbif_key", name_col="scientific_name")
    u = inv[idx.notna()].copy()
    u["union_list_name"] = union.loc[idx[idx.notna()].astype(int).values, "scientific_name"].values
    first_new = args.end_year - RECENT_YEARS + 1
    u["new_in_period"] = (u["first_year"] >= first_new) & (u["first_year"] > args.start_year)
    u = u[ucols]
    # NIS from WoRMS distributions
    words = region_words(regions, site.country)
    dist = worms.distributions(inv["aphiaid"].dropna().astype(int).tolist())
    rows = []
    for r in inv.itertuples():
        ds = dist.get(str(int(r.aphiaid))) if pd.notna(r.aphiaid) else None
        if not ds:
            continue
        alien = [d for d in ds if str(d.get("establishmentMeans") or "").strip().lower() in ALIEN_MEANS]
        if not alien:
            continue
        here = sorted({d.get("locality") or d.get("higherGeography") or "" for d in alien
                       if any(w in f"{d.get('locality', '')} {d.get('higherGeography', '')}".lower() for w in words)})
        rows.append({"aphiaid": r.aphiaid, "species": r.species, "class": "",
                     "nis_status": "alien in region" if here else "alien elsewhere",
                     "localities": "; ".join(here) if here else "; ".join(sorted({d.get("locality") or "" for d in alien})[:5]),
                     "records": r.records, "first_year": r.first_year, "last_year": r.last_year})
    for r in inv.itertuples():                      # distributions WoRMS could not serve: status unknown
        if pd.notna(r.aphiaid) and str(int(r.aphiaid)) in getattr(worms, "failed", set()):
            rows.append({"aphiaid": r.aphiaid, "species": r.species, "class": "",
                         "nis_status": "status unknown (WoRMS error)", "localities": "",
                         "records": r.records, "first_year": r.first_year, "last_year": r.last_year})
    nis = pd.DataFrame(rows, columns=[c for c in ncols if c not in ("new_in_period", "union_list")])
    if not nis.empty:
        nis["class"] = nis["aphiaid"].map(dict(zip(inv["aphiaid"], inv["class"])))
        nis["new_in_period"] = (nis["first_year"] >= first_new) & (nis["first_year"] > args.start_year)
        nis["union_list"] = nis["aphiaid"].isin(set(u["aphiaid"]))
        nis = nis.sort_values(["nis_status", "records"], ascending=[False, False]).reset_index(drop=True)
    else:
        nis = pd.DataFrame(columns=ncols)
    here = nis[nis["nis_status"] == "alien in region"]
    tl = (here.groupby("first_year").size().reindex(range(args.start_year, args.end_year + 1), fill_value=0)
          .rename("new_nis").reset_index().rename(columns={"first_year": "year", "index": "year"}))
    return u.reset_index(drop=True), nis, tl


def msfd_bht(code: str) -> str:
    """EUNIS 2019 marine code -> MSFD broad habitat type (Decision 2017/848, Table 2); '' when not derivable.

    Copied from BAT-Policy's policy_aggregator.msfd_bht (BATs stay self-contained)."""
    code = str(code)
    if len(code) < 3 or code[0] != "M" or code[1] not in EUNIS_ZONE or not code[2].isdigit():
        return ""
    zone, sub = EUNIS_ZONE[code[1]], code[2]
    if code[1] in EUNIS_DEEP_ZONES:
        return f"{zone} {'rock and biogenic reef' if sub in EUNIS_ROCK_SUBSTRATES else 'sediment'}"
    return f"{zone} {EUNIS_SUBSTRATE[sub]}" if sub in EUNIS_SUBSTRATE else ""


def msfd_cycle(year) -> str:
    """Year -> MSFD assessment cycle label, e.g. 2019 -> '2018-2023'; years before 2012 -> 'before 2012'."""
    y = int(year)
    if y < MSFD_CYCLE_START:
        return f"before {MSFD_CYCLE_START}"
    c0 = MSFD_CYCLE_START + (y - MSFD_CYCLE_START) // MSFD_CYCLE_YEARS * MSFD_CYCLE_YEARS
    return f"{c0}-{c0 + MSFD_CYCLE_YEARS - 1}"


def msfd_module(inv, cons, nis, rec, hab) -> dict:
    """MSFD tables for the site (MS25): D1 species groups, D2 NIS first recorded per assessment cycle (D2C1
    analogue, with the records per cycle as an effort column), D6 extent per broad habitat type."""
    out = {}
    g = inv.assign(msfd_group=inv["class"].map(MSFD_GROUPS).fillna("other"))
    listed = set(cons["aphiaid"].dropna().astype(int)) if len(cons) else set()
    nis_ids = set(nis.loc[nis["nis_status"] == "alien in region", "aphiaid"].dropna().astype(int)) if len(nis) else set()
    g["listed"] = g["aphiaid"].map(lambda a: pd.notna(a) and int(a) in listed)
    g["nis"] = g["aphiaid"].map(lambda a: pd.notna(a) and int(a) in nis_ids)
    grp = (g.groupby("msfd_group").agg(species=("aphiaid", "nunique"), records=("records", "sum"),
                                       listed_species=("listed", "sum"), nis_species=("nis", "sum"))
           .reindex(MSFD_GROUP_ORDER).fillna(0).astype(int).reset_index())
    out["msfd_species_groups"] = grp
    # D2: NIS (alien in region) by the cycle of their first record in the site; records per cycle = effort
    here = nis[nis["nis_status"] == "alien in region"] if len(nis) else nis
    cyc_rec = rec["year"].map(msfd_cycle).value_counts() if len(rec) else pd.Series(dtype=int)
    cyc_nis = here["first_year"].map(msfd_cycle).value_counts() if len(here) else pd.Series(dtype=int)
    cycles = sorted(set(cyc_rec.index) | set(cyc_nis.index), key=lambda c: (not c.startswith("before"), c))
    out["nis_per_cycle"] = pd.DataFrame({"cycle": cycles,
                                         "nis_first_recorded": [int(cyc_nis.get(c, 0)) for c in cycles],
                                         "records_all_species": [int(cyc_rec.get(c, 0)) for c in cycles],
                                         "species": [", ".join(sorted(here.loc[here["first_year"].map(msfd_cycle) == c,
                                                                               "species"])) for c in cycles]})
    # D6: extent per broad habitat type
    h = hab[~hab["code"].isin(["unmapped"])].assign(bht=lambda d: d["code"].map(msfd_bht).replace("", "not derivable"))
    bht = (h.groupby("bht").agg(area_km2=("area_km2", "sum"), share_pct=("share_pct", "sum"),
                                eunis=("code", lambda c: ";".join(c))).reset_index()
           .sort_values("area_km2", ascending=False))
    out["msfd_broad_habitats"] = bht
    kpis = {"msfd_groups_with_species": int((grp["species"] > 0).sum()),
            "msfd_broad_habitat_types": int((bht["bht"] != "not derivable").sum()),
            "msfd_nis_last_cycle": int(out["nis_per_cycle"]["nis_first_recorded"].iloc[-1]) if len(cycles) else 0}
    return {"tables": out, "kpis": kpis}


def coverage_tables(rec: pd.DataFrame, hab_link: pd.Series, site: Site, args, log: list) -> dict:
    """Records and species per year and source, basis of record, uncertainty classes, spatial coverage, datasets."""
    out = {}
    if rec.empty:
        return {"by_year": pd.DataFrame(columns=["year", "source", "records", "species"]),
                "basis": pd.DataFrame(columns=["basis", "records"]),
                "uncertainty": pd.DataFrame(columns=["class", "records"]),
                "datasets": pd.DataFrame(columns=["source", "dataset", "records"]),
                "licences": pd.DataFrame(columns=["license", "records"]), "quality": []}
    by = rec.groupby(["year", "source"]).agg(records=("record_id", "size"), species=("accepted_aphiaid", "nunique"))
    out["by_year"] = by.reset_index()
    out["basis"] = (rec["basis"].fillna("unknown").astype(str).value_counts().rename_axis("basis")
                    .reset_index(name="records"))
    unc = rec["uncertainty_m"]
    classes = [("missing", int(unc.isna().sum()))] + [(lbl, int(((unc >= lo) & (unc < hi)).sum()))
                                                      for lo, hi, lbl in UNCERTAINTY_BINS]
    out["uncertainty"] = pd.DataFrame(classes, columns=["class", "records"])
    out["datasets"] = (rec.groupby(["source", "dataset"]).size().rename("records").reset_index()
                       .sort_values("records", ascending=False))
    out["licences"] = (rec["license"].fillna("not given").astype(str).str.replace(r"^https?://", "", regex=True)
                       .value_counts().rename_axis("license").reset_index(name="records"))
    tf = transformer(WGS84, EQUAL_AREA)
    x, y = tf.transform(rec["lon"].to_numpy(float), rec["lat"].to_numpy(float))
    cells = len(set(zip((np.asarray(x) // (GRID_KM * 1000)).astype(int), (np.asarray(y) // (GRID_KM * 1000)).astype(int))))
    n_cells = max(int(round(site.area_km2 / GRID_KM ** 2)), 1)
    linked = int((hab_link != "").sum())
    n = len(rec)
    out["quality"] = [
        {"indicator": "Records after cleaning", "value": n, "unit": "records"},
        {"indicator": "Species (accepted WoRMS)", "value": int(rec["accepted_aphiaid"].nunique()), "unit": "species"},
        {"indicator": "Records with coordinate uncertainty", "value": 100 * unc.notna().mean(), "unit": "%"},
        {"indicator": f"Records with uncertainty < {args.max_uncertainty_m:g} m", "value":
            100 * (unc < args.max_uncertainty_m).mean(), "unit": "%"},
        {"indicator": "Records linked to a habitat polygon", "value": 100 * linked / n, "unit": "%"},
        {"indicator": f"{GRID_KM:g} km cells of the site with ≥ 1 record (approx.)",
         "value": min(100.0, 100 * cells / n_cells), "unit": "%"},
        {"indicator": "Records flagged on land (OBIS)", "value": int(rec["on_land"].sum()), "unit": "records"},
        {"indicator": "Records deeper than the sea depth", "value": int(rec["depth_conflict"].sum()), "unit": "records"},
        {"indicator": "Years with records", "value": int(rec["year"].nunique()), "unit":
            f"of {args.end_year - args.start_year + 1}"},
        {"indicator": "Datasets", "value": int(rec["dataset"].nunique()), "unit": "datasets"},
    ]
    return out


# =====================================================================================================================
# Output helpers
# =====================================================================================================================
def r6(x):
    """JSON-safe value: numpy -> Python, NaN -> None, floats rounded to 6 decimals."""
    if isinstance(x, dict):
        return {k: r6(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [r6(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (float, np.floating)):
        return None if not math.isfinite(float(x)) else round(float(x), 6)
    if x is pd.NA or x is pd.NaT:
        return None
    return x


def records_json(df: pd.DataFrame) -> list[dict]:
    return r6(json.loads(df.to_json(orient="records", force_ascii=False)))


def feature_collection(items) -> dict:
    return {"type": "FeatureCollection", "features": list(items)}


def geom_json(g):
    """GeoJSON geometry rounded to GEOJSON_DECIMALS. Rounding can fail on a polygon that simplification left invalid
    ("unable to assign free hole to a shell", seen for ES0000518 on 2026-12-16): then the geometry is repaired and
    rounded again, and as a last resort written unrounded (display layers only; areas are computed before this)."""
    from shapely.errors import GEOSException
    from shapely.geometry import mapping
    from shapely import make_valid, set_precision
    try:
        return mapping(set_precision(g, 10 ** -GEOJSON_DECIMALS))
    except GEOSException:
        try:
            return mapping(set_precision(make_valid(g), 10 ** -GEOJSON_DECIMALS))
        except GEOSException:
            return mapping(make_valid(g))


def habitat_layer(pieces, hab: pd.DataFrame) -> dict:
    """Display layer: one simplified multipolygon per EUNIS class (WGS84), with name, colour, area and share."""
    from shapely.ops import unary_union
    info = hab.set_index("code").to_dict("index")
    feats = []
    for code in hab["code"]:
        parts = [d["geom"] for d in pieces if d["code"] == code]
        if not parts:
            continue
        g = unary_union(parts).simplify(HABITAT_SIMPLIFY_M, preserve_topology=True)
        i = info[code]
        feats.append({"type": "Feature", "properties": {
            "code": code, "habitat": i["habitat"], "color": i["color"], "area_km2": round(i["area_km2"], 3),
            "share_pct": round(i["share_pct"], 2), "biozone": i["biozone"], "substrate": i["substrate"]},
            "geometry": geom_json(to_wgs(g))})
    return feature_collection(feats)


def core_has(path: Path) -> bool:
    return Path(path).exists()


def pieces_layer(pieces) -> dict:
    """[(geometry EPSG:3035, properties)] -> simplified WGS84 FeatureCollection, dissolved per code."""
    from shapely.ops import unary_union
    by = {}
    for g, p in pieces:
        by.setdefault((p.get("code"), p.get("confidence")), []).append((g, p))
    feats = []
    for (code, conf), items in by.items():
        g = _polygonal(unary_union([x for x, _ in items]))   # clipping can leave lines/points: keep polygons
        if g is None:
            continue
        g = g.simplify(HABITAT_SIMPLIFY_M, preserve_topology=True)
        if g.is_empty:
            continue
        feats.append({"type": "Feature", "properties": {"code": code, "confidence": conf,
                                                        "maps": ";".join(sorted({p.get("map", "") for _, p in items})),
                                                        "area_km2": round(sum(x.area for x, _ in items) / 1e6, 3)},
                      "geometry": geom_json(to_wgs(g))})
    return feature_collection(feats)


def occurrence_layer(rec, inv, cons, union_ids, nis_ids) -> tuple[dict, bool]:
    """Display layer of records (points) with a category for styling; aggregated per species and ~100 m cell when
    there are more than MAP_POINTS_MAX records (the tables keep every record)."""
    if rec.empty:
        return feature_collection([]), False
    prot_ids = set(cons["aphiaid"].dropna().astype(int))
    cat = rec["accepted_aphiaid"].map(lambda a: "IAS (Union list)" if int(a) in union_ids else
                                      ("Non-indigenous" if int(a) in nis_ids else
                                       ("Protected / listed" if int(a) in prot_ids else "Other")))
    d = rec.assign(category=cat)
    aggregated = len(d) > MAP_POINTS_MAX
    if aggregated:
        d = (d.assign(lat=d["lat"].round(MAP_POINT_DECIMALS), lon=d["lon"].round(MAP_POINT_DECIMALS))
             .groupby(["accepted_aphiaid", "lat", "lon"])
             .agg(species=("accepted_name", "first"), category=("category", "first"), n=("record_id", "size"),
                  y0=("year", "min"), y1=("year", "max"), source=("source", lambda s: "/".join(sorted(set(s)))))
             .reset_index())
    else:
        d = d.assign(species=d["accepted_name"], n=1, y0=d["year"], y1=d["year"])
    feats = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(lo, 5), round(la, 5)]},
              "properties": {"species": sp, "category": c, "n": int(n), "years": f"{int(a)}" if a == b else
                             f"{int(a)}–{int(b)}", "source": s}}
             for sp, c, n, a, b, s, la, lo in d[["species", "category", "n", "y0", "y1", "source", "lat", "lon"]]
             .itertuples(index=False)]
    return feature_collection(feats), aggregated


def overview_png(path, site: Site, pieces, hab, rec):
    """Quick-look map: habitat classes and record positions."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    colours = dict(zip(hab["code"], hab["color"]))
    fig, ax = plt.subplots(figsize=(7.5, 6), dpi=110)
    for d in pieces:
        for poly in getattr(d["geom"], "geoms", [d["geom"]]):
            x, y = poly.exterior.xy
            ax.fill(np.array(x) / 1000, np.array(y) / 1000, color=colours.get(d["code"], "#ccc"), lw=0)
    for poly in getattr(site.geom_ea, "geoms", [site.geom_ea]):
        x, y = poly.exterior.xy
        ax.plot(np.array(x) / 1000, np.array(y) / 1000, color="#222", lw=1)
    if len(rec):
        tf = transformer(WGS84, EQUAL_AREA)
        px, py = tf.transform(rec["lon"].to_numpy(float), rec["lat"].to_numpy(float))
        ax.scatter(np.array(px) / 1000, np.array(py) / 1000, s=2, c="#111", alpha=0.25, lw=0)
    top = hab[~hab["code"].isin(["unmapped"])].head(8)
    ax.legend(handles=[Patch(color=c, label=f"{k} {n[:38]}") for k, n, c in top[["code", "habitat", "color"]]
                       .itertuples(index=False)], fontsize=7, loc="best", framealpha=0.85)
    ax.set_aspect("equal")
    ax.set_xlabel("x (km, EPSG:3035)")
    ax.set_ylabel("y (km, EPSG:3035)")
    ax.set_title(f"{site.name} ({site.code}): EUSeaMap habitats and records")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


ID_COLUMNS = ("aphiaid", "accepted_aphiaid", "gbif_key", "first_year", "last_year", "year")


def write_csv(df: pd.DataFrame, path: Path):
    """CSV with integer ids (AphiaIDs have 7 digits: a %.6g float format would round them) and 10 significant
    digits for the other floats."""
    df = df.copy()
    for c in ID_COLUMNS:
        if c in df.columns and pd.api.types.is_numeric_dtype(df[c]):
            df[c] = df[c].round().astype("Int64")
    df.to_csv(path, index=False, float_format="%.10g")


# =====================================================================================================================
# Main analysis
# =====================================================================================================================
def run(args, env=None) -> dict:
    """Run the analysis and write every output; returns the summary dict."""
    env = os.environ if env is None else env
    t0 = time.monotonic()
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / OUT["layers"]).mkdir(exist_ok=True)
    warnings, meta, clog = [], {}, []
    sdir = Path(args.sources_dir) if args.sources_dir else None
    if sdir and not sdir.exists():
        raise NotFoundError(f"sources dir not found: {sdir}")
    save = out / SOURCES_DIR if args.save_sources else None
    if save:
        save.mkdir(exist_ok=True)

    import policy_modules as pm
    pm.core = sys.modules[__name__]
    pm.EXTRAS, pm.OFFLINE = {}, False
    if sdir and (sdir / SOURCE_FILES["extras"]).exists():
        pm.EXTRAS = json.loads((sdir / SOURCE_FILES["extras"]).read_text(encoding="utf-8"))
        pm.OFFLINE = True
    hab_list = [h.strip() for h in args.habitat_maps.split(",") if h.strip()]

    # ---- 1. site
    site = load_site(args, meta)
    regions = site_regions(site)
    LOG.info("site %s %s: %.1f km², %s / %s", site.code, site.name, site.area_km2, regions["msfd_region"],
             ",".join(regions["iho_seas"]))
    if save:
        (save / SOURCE_FILES["site"]).write_text(json.dumps(feature_collection(
            [{"type": "Feature", "properties": {"site_code": site.code}, "geometry": geom_json(site.geom)}])),
            encoding="utf-8")

    # ---- 2. occurrences
    frames = []
    for src in args.source_list:
        if sdir and (sdir / SOURCE_FILES[src]).exists():
            p = sdir / SOURCE_FILES[src]
            raw = pd.read_csv(p, dtype=str, keep_default_na=True)
            saved_meta = json.loads((sdir / SOURCE_FILES["meta"]).read_text(encoding="utf-8")) \
                if (sdir / SOURCE_FILES["meta"]).exists() else {}
            meta[src] = {**saved_meta.get(src, {}), "read_from": str(p)}
            if save and save.resolve() != sdir.resolve():
                shutil.copyfile(p, save / SOURCE_FILES[src])     # keep the saved folder complete
            frames.append(normalise_obis(raw) if src == "obis" else normalise_gbif(raw))
            continue
        raw = fetch_obis(args, site, meta) if src == "obis" else fetch_gbif(args, site, meta, env)
        if save:
            keep = [c for c in raw.columns if src == "gbif" or c in OBIS_FIELDS]
            if src == "gbif":
                keep = [c for c in ["key", "gbifID", "occurrenceID", "datasetKey", "license", "scientificName",
                                    "species", "speciesKey", "taxonRank", "eventDate", "year", "decimalLatitude",
                                    "decimalLongitude", "coordinateUncertaintyInMeters", "depth", "basisOfRecord",
                                    "issues", "occurrenceStatus"] + TAXON_RANKS if c in raw.columns]
            r2 = raw[keep].copy()
            for c in ("flags", "issues"):
                if c in r2.columns:
                    r2[c] = r2[c].map(lambda v: ";".join(v) if isinstance(v, (list, tuple)) else v)
            r2.to_csv(save / SOURCE_FILES[src], index=False)
        frames.append(normalise_obis(raw) if src == "obis" else normalise_gbif(raw))
    rec = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=REC_COLS)
    rec["year"] = _num(rec["year"])
    rec = clean_records(rec, args, site, clog)
    rec = deduplicate(rec, clog)

    # ---- 3. taxonomy (WoRMS)
    cache = Path(args.cache_dir) if args.cache_dir else out / "cache"
    # --sources-dir: every input that was saved is read from there, the others are fetched (complete folders, such
    # as data/sample/, make the run fully offline)
    saved_worms = bool(sdir) and (sdir / SOURCE_FILES["worms"]).exists()
    worms_file = (sdir / SOURCE_FILES["worms"]) if saved_worms else cache / "worms.json"
    worms = Worms(args.worms_url, worms_file, args.timeout, offline=saved_worms)
    prot = load_protected()
    union = pd.read_csv(IAS_UNION_CSV, dtype=str)
    for c in ("aphiaid", "gbif_key"):
        union[c] = _num(union[c])
    # species on the marine protected list are kept whatever their WoRMS environment flags (some coastal waterbirds
    # are flagged non-marine); Union-list species follow the marine filter (marine scope, PLAN.md D2): land IAS such
    # as Heracleum mantegazzianum stay listed in taxa_not_marine.csv
    keep_ids = frozenset(int(a) for a in prot["aphiaid"].dropna())
    rec, non_marine = resolve_taxa(rec, worms, clog, keep_ids)
    worms.save()                       # keep the answers even if a later step fails
    rec["year"] = rec["year"].astype(int) if len(rec) else rec["year"]
    if rec.empty:
        warnings.append("no marine species records in the site and period")

    # ---- 4. habitats
    codes = dict(pd.read_csv(EUNIS_CODES_CSV, dtype=str)[["code", "name"]].itertuples(index=False))
    if sdir and (sdir / SOURCE_FILES["habitats"]).exists():
        hp = sdir / SOURCE_FILES["habitats"]
        fc = json.loads(hp.read_text(encoding="utf-8"))
        if save and save.resolve() != sdir.resolve():
            shutil.copyfile(hp, save / SOURCE_FILES["habitats"])
        meta["habitats"] = {**json.loads((sdir / SOURCE_FILES["meta"]).read_text(encoding="utf-8"))
                            .get("habitats", {}), "read_from": str(hp)} if (sdir / SOURCE_FILES["meta"]).exists() \
            else {"read_from": str(hp)}
    else:
        fc = fetch_euseamap(args, site, meta, warnings)
        if save and fc:
            (save / SOURCE_FILES["habitats"]).write_text(json.dumps(fc), encoding="utf-8")
    pieces = habitat_pieces(fc, site) if fc else []
    hab = habitat_area_table(pieces, site, codes)
    hab["color"] = [code_colour(c, i) for i, c in enumerate(hab["code"])]
    cross = pd.read_csv(CROSSWALK_CSV, dtype=str, keep_default_na=False)
    annex = pd.read_csv(ANNEX1_CSV, dtype=str)
    a1_class, a1 = annex1_table(hab, cross, annex)
    hab = pm.red_list_habitats(hab)
    a1_maps, a1_layer = (pm.annex1_maps(site, args, warnings, meta) if "annex1" in hab_list
                         else (pd.DataFrame(columns=["code"]), []))
    a1 = pm.merge_annex1(a1, a1_maps, annex)
    survey, survey_kpis, survey_layer = (pm.survey_habitats(site, pieces, args, warnings, meta) if "survey" in hab_list
                                         else (pd.DataFrame(), {}, []))
    hab_link = link_records(rec, pieces, args)

    # ---- 5. species tables, characteristic species
    inv = species_inventory(rec, hab_link)
    inv["red_list_europe"] = pm.red_list_species(inv)
    hs = (rec.assign(hab=hab_link)[hab_link != ""].groupby(["hab", "accepted_aphiaid"])
          .agg(species=("accepted_name", "first"), records=("record_id", "size"), last_year=("year", "max"))
          .reset_index().rename(columns={"hab": "eunis", "accepted_aphiaid": "aphiaid"})) if len(rec) else \
        pd.DataFrame(columns=["eunis", "aphiaid", "species", "records", "last_year"])
    hab["species"] = hab["code"].map(hs.groupby("eunis")["aphiaid"].nunique()).fillna(0).astype(int)
    hab["occurrences"] = hab["code"].map(hs.groupby("eunis")["records"].sum()).fillna(0).astype(int)
    char = pd.read_csv(CHARACTERISTIC_CSV, dtype={"eunis_code": str}) if CHARACTERISTIC_CSV.exists() else \
        pd.DataFrame(columns=CHAR_COLS)
    char["aphiaid"] = _num(char["aphiaid"])
    site_codes = [c for c in hab["code"] if c not in ("unmapped", "unclassified")]
    cs = characteristic_for_site(char, site_codes, [regions["msfd_region"], regions["msfd_subregion"]])
    cs, cs_sum = characteristic_match(cs, inv, rec, hab_link)
    if cs.empty:
        warnings.append("no characteristic / key species are listed for the EUNIS classes of this site in the "
                        "sources available to the prototype (PLAN.md 3.5.1, Phase 1)")

    # ---- 6. modules
    cons = conservation_table(inv, prot, args.end_year) if "hd_bd" in args.module_list else \
        pd.DataFrame(columns=["aphiaid"])
    if "ias" in args.module_list:
        ias, nis, nis_tl = ias_tables(inv, rec, union, worms, regions, site, args)
    else:
        ias, nis, nis_tl = (pd.DataFrame(columns=["aphiaid"]), pd.DataFrame(columns=["aphiaid", "nis_status"]),
                            pd.DataFrame(columns=["year", "new_nis"]))
    if worms.failed:
        warnings.append(f"WoRMS could not serve the distribution of {len(worms.failed)} species (AphiaID "
                        f"{', '.join(sorted(worms.failed))}); their non-indigenous status is unknown in this run")
    if "ias" in args.module_list:
        nis = pm.nis_baselines(nis, regions, site.country)
    # policy modules: each returns {"tables": {file stem: DataFrame}, "kpis": {...}}
    mods = {}
    if "hd_bd" in args.module_list:
        t = {"annex1_maps": a1_maps, "art17_habitats": pm.art17_habitats(set(a1["code"]), site, regions, args,
                                                                         warnings, meta)}
        t.update(pm.sdf_comparison(site, inv, cons, a1))
        sdf = t.get("sdf_species", pd.DataFrame(columns=["status"]))
        mods["hd_bd"] = {"tables": t, "kpis": {
            "sdf_species_reported": int(sdf["status"].str.startswith("reported").sum()) if len(sdf) else 0,
            "sdf_species_recorded": int((sdf["status"] == "reported and recorded").sum()) if len(sdf) else 0,
            "annex1_mapped_types": int((a1["area_mapped_km2"] > 0).sum())}}
        if not core_has(SDF_HABITATS_CSV):
            warnings.append("Standard Data Form habitats table not bundled yet (EEA services unavailable when the "
                            "data were built); habitat comparison pending")
    if "msfd" in args.module_list:
        mods["msfd"] = msfd_module(inv, cons, nis, rec, hab)
        mods["msfd"]["tables"]["pressures"] = pm.pressures(site, args, warnings, meta)
        mods["msfd"]["kpis"]["pressure_layers_present"] = int(len(mods["msfd"]["tables"]["pressures"]))
    if "wfd" in args.module_list:
        mods["wfd"] = pm.wfd_module(site, args, warnings, meta)
        if mods["wfd"].get("note"):
            warnings.append("WFD " + mods["wfd"]["note"])
    if "nrl" in args.module_list:
        mods["nrl"] = pm.nrl_module(site, regions, hab, inv, args, warnings, meta)
    if survey_kpis:
        mods["survey"] = {"tables": {"survey_habitats": survey}, "kpis": survey_kpis}
    for m in args.module_list:
        if m not in IMPLEMENTED_MODULES:
            warnings.append(f"module '{m}' is planned (PLAN.md section 2) and not part of the prototype")
    worms.save(save / SOURCE_FILES["worms"] if save else None)
    worms.save()
    cov = coverage_tables(rec, hab_link, site, args, clog)
    if "gbf" in args.module_list:
        mods["gbf"] = pm.gbf_module(site, inv, mods, nis, cov["quality"], hab)

    # ---- 7. write tables
    write_csv(inv, out / OUT["inventory"])
    write_csv(cons, out / OUT["conservation"])
    write_csv(non_marine, out / OUT["non_marine"])
    write_csv(hab, out / OUT["habitat_area"])
    write_csv(a1_class, out / OUT["annex1"])
    write_csv(a1, out / "annex1_types.csv")
    write_csv(hs, out / OUT["habitat_species"])
    write_csv(cs, out / OUT["characteristic"])
    write_csv(cs_sum, out / OUT["characteristic_summary"])
    write_csv(pd.DataFrame(clog), out / OUT["cleaning_log"])
    write_csv(cov["by_year"], out / OUT["coverage"])
    write_csv(ias, out / OUT["ias"])
    write_csv(nis, out / OUT["nis"])
    for m in mods.values():
        for stem, df in m["tables"].items():
            write_csv(df, out / f"{stem}.csv")
    write_csv(rec[["source", "record_id", "occurrence_id", "dataset", "license", "accepted_aphiaid", "accepted_name",
                   "year", "event_date", "lat", "lon", "uncertainty_m", "depth_m", "basis", "on_land",
                   "depth_conflict"]].assign(eunis=hab_link.values) if len(rec) else
              pd.DataFrame(columns=["source", "record_id"]), out / OUT["occurrences"])

    # ---- 8. layers, quick look, dashboard.json, summary
    union_ids = set(ias["aphiaid"].dropna().astype(int)) if len(ias) else set()
    nis_ids = set(nis.loc[nis["nis_status"] == "alien in region", "aphiaid"].dropna().astype(int)) if len(nis) else set()
    site_fc = feature_collection([{"type": "Feature", "properties": {"site_code": site.code, "site_name": site.name},
                                   "geometry": geom_json(site.geom)}])
    hab_fc = habitat_layer(pieces, hab)
    occ_fc, aggregated = occurrence_layer(rec, inv, cons, union_ids, nis_ids)
    extra_fc = {"annex1_maps": pieces_layer(a1_layer), "habitats_survey": pieces_layer(survey_layer)}
    for name, fcx in (("site", site_fc), ("habitats_euseamap", hab_fc), ("occurrences", occ_fc), *extra_fc.items()):
        (out / OUT["layers"] / f"{name}.geojson").write_text(json.dumps(fcx), encoding="utf-8")
    overview_png(out / OUT["overview"], site, pieces, hab, rec)
    if save:
        (save / SOURCE_FILES["meta"]).write_text(json.dumps(r6(meta), indent=2), encoding="utf-8")
        (save / SOURCE_FILES["extras"]).write_text(json.dumps(pm.EXTRAS), encoding="utf-8")

    n_new_nis = int(nis.loc[(nis["nis_status"] == "alien in region"), "new_in_period"].sum()) if len(nis) else 0
    kpis = {
        "site_area_km2": site.area_km2, "records": int(len(rec)), "species": int(len(inv)),
        "eunis_classes": len(site_codes), "mapped_share_pct": float(hab.loc[hab["code"] != "unmapped", "share_pct"].sum()),
        "annex1_candidates": int(len(a1)), "listed_species": int(len(cons)),
        "listed_species_recent": int(cons["recent"].sum()) if "recent" in cons else 0,
        "ias_union_species": int(len(ias)), "nis_species": int((nis["nis_status"] == "alien in region").sum())
        if len(nis) else 0, "nis_new_in_last_cycle": n_new_nis,
        "characteristic_expected": int(cs.loc[cs["match_level"] == "class or parent", "aphiaid"].nunique())
        if len(cs) else 0,
        "characteristic_recorded": int(cs.loc[(cs["match_level"] == "class or parent") & cs["recorded_site"],
                                              "aphiaid"].nunique()) if len(cs) else 0,
        "characteristic_subtype_species": int(cs.loc[cs["match_level"] == "sub-type", "aphiaid"].nunique())
        if len(cs) else 0,
        "characteristic_subtype_recorded": int(cs.loc[(cs["match_level"] == "sub-type") & cs["recorded_site"],
                                                      "aphiaid"].nunique()) if len(cs) else 0,
    }
    for m in mods.values():
        kpis.update(m["kpis"])
    params = {d: getattr(args, d) for d, *_ in PARAMS}
    summary = {
        "tool": {"name": "BAT-Viewer site_viewer", "version": __version__, "stage": "PLAN.md Phases 1-7 (pre-release)",
                 "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "parameters": params, "gbif_credentials": bool(args.gbif_credentials),
        "site": {"code": site.code, "name": site.name, "area_km2": site.area_km2, "country": site.country,
                 **regions, "bbox": list(site.geom.bounds)},
        "sources": meta, "kpis": kpis, "cleaning_log": clog,
        "modules": {m: ("done" if m in IMPLEMENTED_MODULES and m in args.module_list else
                        "planned" if m not in IMPLEMENTED_MODULES else "off") for m in ALL_MODULES},
        "outputs": {k: v for k, v in OUT.items()}, "map_points_aggregated": aggregated,
        "worms_requests": worms.calls, "warnings": warnings,
        "runtime_s": round(time.monotonic() - t0, 1),
    }
    write_dashboard(out / OUT["dashboard"], summary, mods, extra_fc, site, regions, hab, a1_class, a1, inv, cons, cs, cs_sum,
                    ias, nis, nis_tl, cov, clog, site_fc, hab_fc, occ_fc, aggregated, args, non_marine)
    (out / OUT["summary_json"]).write_text(json.dumps(r6(summary), indent=2, ensure_ascii=False), encoding="utf-8")
    flat = {"site_code": site.code, "site_name": site.name, "start_year": args.start_year,
            "end_year": args.end_year, **{k: r6(v) for k, v in kpis.items()}, "warnings": len(warnings),
            "runtime_s": summary["runtime_s"]}
    pd.DataFrame([flat]).to_csv(out / OUT["summary_csv"], index=False)
    LOG.info("done in %.1f s: %d records, %d species, %d EUNIS classes -> %s", summary["runtime_s"], len(rec),
             len(inv), len(site_codes), out)
    return summary


def write_dashboard(path, summary, mods, extra_fc, site, regions, hab, a1_class, a1, inv, cons, cs, cs_sum, ias, nis, nis_tl, cov,
                    clog, site_fc, hab_fc, occ_fc, aggregated, args, non_marine):
    """dashboard.json: everything the Quarto UI shows (PLAN.md 8.3); read by ui/render_ui.R."""
    k = summary["kpis"]
    ymax = args.end_year
    d = {
        "meta": {"title": f"{site.name} ({site.code})", "site_code": site.code, "site_name": site.name,
                 "country": site.country, "site_area_km2": site.area_km2, "start_year": args.start_year,
                 "end_year": ymax, "msfd_region": regions["msfd_region"], "msfd_subregion": regions["msfd_subregion"],
                 "iho_seas": regions["iho_seas"], "generated": summary["tool"]["run_utc"],
                 "tool_version": __version__, "stage": summary["tool"]["stage"],
                 "max_uncertainty_m": args.max_uncertainty_m, "map_points_aggregated": aggregated},
        "kpis": [
            {"id": "area", "title": "Site area", "value": round(site.area_km2, 1), "unit": "km²",
             "icon": "bounding-box", "color": "#0e7aa8"},
            {"id": "species", "title": "Marine species recorded", "value": k["species"], "unit": "",
             "icon": "bug", "color": "#2fb36b"},
            {"id": "records", "title": "Occurrence records", "value": k["records"], "unit": "",
             "icon": "geo-alt", "color": "#6250d6"},
            {"id": "eunis", "title": "EUNIS habitat types mapped", "value": k["eunis_classes"], "unit": "",
             "icon": "layers", "color": "#eb6834"},
            {"id": "listed", "title": "EU / regionally listed species", "value": k["listed_species"], "unit": "",
             "icon": "shield-check", "color": "#d62728"},
            {"id": "nis", "title": "Non-indigenous species", "value": k["nis_species"], "unit": "",
             "icon": "exclamation-triangle", "color": "#eda100"},
        ],
        "site_boundary": site_fc,
        "layers": {"habitats": hab_fc, "occurrences": occ_fc, **extra_fc},
        "eunis": {"table": records_json(hab)},
        "annex1": {"by_class": records_json(a1_class), "types": records_json(a1)},
        "species": records_json(inv),
        "conservation": records_json(cons),
        "non_marine": records_json(non_marine.head(200)),
        "characteristic": {"species": records_json(cs), "summary": records_json(cs_sum)},
        "ias": {"union": records_json(ias), "nis": records_json(nis), "timeline": records_json(nis_tl)},
        "sampling": {"by_year": records_json(cov["by_year"]), "basis_of_record": records_json(cov["basis"]),
                     "uncertainty": records_json(cov["uncertainty"]), "quality": r6(cov["quality"]),
                     "datasets": records_json(cov["datasets"].head(25)), "licences": records_json(cov["licences"]),
                     "cleaning_log": r6(clog)},
        "modules": summary["modules"],
        "module_tables": {m: {stem: records_json(df) for stem, df in v["tables"].items()} for m, v in mods.items()},
        "warnings": summary["warnings"],
        "sources": r6(summary["sources"]),
        "about": {"paragraphs": [
            f"BAT-Viewer prototype {__version__}: species records ({args.start_year}–{ymax}, OBIS and GBIF) and "
            "EUSeaMap 2025 habitat types of one marine Natura 2000 site.",
            "Occurrence data are presence-only and unevenly sampled; habitat maps are modelled broad-scale maps. "
            "The numbers are evidence of presence and mapped extent, not conservation-status assessments.",
            f"Records are linked to a habitat only when their coordinate uncertainty is below "
            f"{args.max_uncertainty_m:g} m; records without an uncertainty value are "
            f"{'included' if args.missing_uncertainty == 'include' else 'not linked'}.",
            "Annex I types come from the EEA EUNIS 2022 ↔ Annex I crosswalk, which has no relationship types: a "
            "'single candidate' is the only Annex I type listed for a EUNIS class, not a confirmed occurrence."],
            "sources": [
                {"name": "OBIS (Ocean Biodiversity Information System)", "url": "https://obis.org"},
                {"name": "GBIF.org occurrence data", "url": "https://www.gbif.org"},
                {"name": "WoRMS / WRiMS (World Register of (Introduced) Marine Species)",
                 "url": "https://www.marinespecies.org"},
                {"name": "EMODnet Seabed Habitats EUSeaMap 2025", "url": "https://emodnet.ec.europa.eu/en/seabed-habitats"},
                {"name": "EEA Natura 2000 (via EMODnet Human Activities)", "url":
                    "https://www.eea.europa.eu/en/datahub/datahubitem-view/6fc8ad2d-195d-40f4-bdec-576e7d1268e4"},
                {"name": "EUNIS 2022 marine ↔ Annex I crosswalk (EEA, via R package eunis.habitats)",
                 "url": "https://cran.r-project.org/package=eunis.habitats"},
                {"name": "List of Invasive Alien Species of Union concern (INBO / TrIAS checklist on GBIF)",
                 "url": "https://www.gbif.org/dataset/79d65658-526c-4c78-9d24-1870d67f8439"},
                {"name": "EU protected marine species list (BAT-LIST-Species_Habitats)",
                 "url": "../BAT-LIST-Species_Habitats/README.md"}]},
    }
    path.write_text(json.dumps(r6(d), ensure_ascii=False), encoding="utf-8")


def list_sites() -> int:
    cat = load_catalogue()
    cat.to_csv(sys.stdout, index=False)
    return EXIT_OK


def main(argv=None, env=None) -> int:
    env = os.environ if env is None else env
    logging.basicConfig(level=env.get("VIEWER_LOG_LEVEL", DEFAULT_LOG_LEVEL).upper()
                        if env.get("VIEWER_LOG_LEVEL", "").upper() in ("DEBUG", "INFO", "WARNING", "ERROR")
                        else DEFAULT_LOG_LEVEL, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stderr)
    try:
        args = parse_args(argv, env)
        logging.getLogger().setLevel(args.log_level)
        if args.list_sites:
            return list_sites()
        run(args, env)
        return EXIT_OK
    except InputError as e:
        LOG.error("ERROR invalid input: %s", e)
        return EXIT_INPUT
    except NotFoundError as e:
        LOG.error("ERROR not found: %s", e)
        return EXIT_NOTFOUND
    except SystemExit as e:              # argparse errors (bad choices / types) -> exit 2
        return EXIT_INPUT if e.code not in (0, None) else EXIT_OK
    except Exception as e:  # noqa: BLE001
        LOG.exception("ERROR %s", e)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
