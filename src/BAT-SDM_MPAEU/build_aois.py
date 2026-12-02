#!/usr/bin/env python3
"""Build the bundled library of EU marine polygon AOIs in ``data/aoi/``.

Every file it writes can be passed straight to the SDM tool::

    python mpa_sdm_analysis.py --taxonid 151324 --aoi data/aoi/msfd/msfd_ans_greater_north_sea.geojson

The library covers every scale of the EU marine realm (see ``AOIS`` and ``natura2000_rows()``):

* the MPA Europe study area (the irregular polygon behind ``--aoi europe``);
* MSFD marine regions and subregions, the convention areas and subregions of OSPAR, HELCOM, Barcelona and Bucharest;
* ICES ecoregions and IHO sea areas around Europe;
* the EEZ of every coastal EU member state (and the EU total);
* every Natura 2000 site that is at least ``NATURA2000_MIN_MARINE_PCT`` % marine and covers at least
  ``NATURA2000_MIN_GRID_CELLS`` cells of the 0.05 degree SDM grid.

For each AOI the script

1. downloads the source features (OGC WFS / ArcGIS REST as GeoJSON, or a file; cached in ``--cache-dir``);
2. selects the features that make up the AOI (attribute filter);
3. reprojects to EPSG:4326, repairs invalid geometries (``make_valid``) and keeps only polygon parts;
4. dissolves them into one (Multi)Polygon;
5. simplifies with a tolerance suited to the 0.05 degree SDM grid (``SIMPLIFY_TOLERANCE_DEG``), drops slivers smaller
   than ``MIN_PART_CELLS`` grid cells and rounds the coordinates, so the files stay small;
6. writes ``<category>/<aoi_id>.geojson`` (``CATEGORY_SUBDIRS``; one feature, with source, licence and attribution in its properties) and counts the
   SDM grid cells whose centre is inside it (the rule ``mpa_sdm_analysis.py`` uses).

Finally it writes the index ``aois.csv`` (``INDEX_COLUMNS``). Sources, licences and the reasons for the selection are
in ``data/aoi/README.md``. Protected Planet (WDPA) polygons are deliberately not used: their terms forbid
redistribution.

Needs geopandas, shapely, pyproj and rasterio, i.e. the BAT image itself (with network)::

    docker run --rm --entrypoint python -v ${PWD}:/work -w /work bmd-bat-sdm-mpaeu:1.0.0 build_aois.py

Options (CLI flag > environment variable > default): ``--out`` (MPA_AOI_OUT), ``--cache-dir`` (MPA_AOI_CACHE),
``--only`` (MPA_AOI_ONLY: comma list of aoi_ids; the other index rows are kept), ``--natura2000`` / ``--no-natura2000``
(MPA_AOI_NATURA2000), ``--timeout`` (MPA_AOI_TIMEOUT), ``--refresh`` (ignore the cache), ``--list``, ``--log-level``.

Exit codes: 0 ok, 1 download/service or other error, 2 invalid input (unknown aoi_id, bad option), 3 a selection
matched no features or a (non-optional) AOI covers no SDM grid cell.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

LOG = logging.getLogger("build_aois")
HERE = Path(__file__).resolve().parent

# --------------------------------------------------------------------------
# Settings
# --------------------------------------------------------------------------
DEFAULT_OUT_DIR = str(HERE / "data" / "aoi")      # MPA_AOI_OUT
DEFAULT_CACHE_DIR = str(HERE / ".aoi_cache")      # MPA_AOI_CACHE (git- and docker-ignored)
DEFAULT_TIMEOUT_S = 600                           # MPA_AOI_TIMEOUT: seconds per download
DEFAULT_NATURA2000 = True                         # MPA_AOI_NATURA2000: also build the Natura 2000 site AOIs
DEFAULT_LOG_LEVEL = "INFO"
HTTP_RETRIES = 3                                  # attempts per download
RETRY_BACKOFF_S = 5                               # wait 5, 10 s between attempts
USER_AGENT = "BAT-SDM_MPAEU build_aois.py"
WFS_BATCH = 40                                    # selector values per WFS request (keeps URLs short)

TARGET_EPSG = 4326               # CRS of the SDM grids and of every AOI file
GRID_RES_DEG = 0.05              # MPA Europe SDM grid resolution (degrees)
GRID_ORIGIN = (-180.0, 90.0)     # top-left corner of the global SDM grid
# Douglas-Peucker tolerance (degrees) per AOI scale. The SDM tool keeps a cell when its centre is inside the polygon,
# so an error of a fifth of a cell (0.01 deg, about 1 km) only changes cells cut by the boundary or the coast.
# National and site AOIs are smaller and keep more detail.
SIMPLIFY_TOLERANCE_DEG = {"europe": 0.01, "region": 0.01, "subregion": 0.01, "national": 0.005, "site": 0.002}
MIN_PART_CELLS = 0.25            # drop polygon parts and holes smaller than this many grid cells (at the equator)
COORD_DECIMALS = 4               # about 10 m; plenty for a 0.05 deg grid
MIN_GRID_CELLS = 1               # an explicit AOI must contain at least this many SDM cell centres (else exit 3)

# Natura 2000 sites bundled as AOIs: marine enough and big enough for the 0.05 deg grid. The WFS pre-filter keeps
# sites of at least NATURA2000_MIN_AREA_HA; the grid-cell count then decides (smaller sites are skipped, not errors).
NATURA2000_MIN_MARINE_PCT = 50
NATURA2000_MIN_AREA_HA = 10000
NATURA2000_MIN_GRID_CELLS = 10
NATURA2000_SUBDIR = "natura2000"
# One sub-folder of --out per AOI category (keyed by the AOI type); the index file paths include it.
CATEGORY_SUBDIRS = {
    "study_area": "study_area",
    "msfd_region": "msfd", "msfd_subregion": "msfd",
    "convention_area": "regional_seas", "convention_subregion": "regional_seas",
    "ices_ecoregion": "ices_ecoregions",
    "iho_sea_area": "iho_sea_areas",
    "eez": "eez",
    "natura2000": NATURA2000_SUBDIR,
}

INDEX_CSV = "aois.csv"
INDEX_COLUMNS = ["aoi_id", "name", "type", "scale", "file", "area_km2", "grid_cells", "bbox",
                 "source", "source_id", "source_url", "version", "licence", "attribution", "retrieved", "note"]

# Exit codes
EXIT_OK, EXIT_ERROR, EXIT_INPUT, EXIT_NOTFOUND = 0, 1, 2, 3

EMODNET_HA_WFS = "https://ows.emodnet-humanactivities.eu/wfs"
MARINE_REGIONS_WFS = "https://geo.vliz.be/geoserver/MarineRegions/wfs"
EMODNET_CREDIT = "This data was downloaded from the EMODnet Portal (https://emodnet.ec.europa.eu/en/)."


class InputError(Exception):
    """Invalid user input -> exit code 2."""


class NotFoundError(Exception):
    """Selection matched nothing / AOI has no SDM grid cell -> exit code 3."""


# --------------------------------------------------------------------------
# Sources (details, licences and access tests in data/aoi/README.md)
# --------------------------------------------------------------------------
# kind "wfs":    OGC WFS GetFeature as GeoJSON in EPSG:4326; the selector becomes a CQL_FILTER on `field`.
# kind "arcgis": ArcGIS REST layer query as GeoJSON in EPSG:4326 (`where` on `field`).
# kind "file":   a file downloaded once (GeoPackage, or a zip read through /vsizip/ with `inner` = path inside).
SOURCES: dict[str, dict] = {
    "mpaeu_studyarea": {
        "kind": "file", "field": None,
        "url": "https://raw.githubusercontent.com/iobis/mpaeu_studyarea/"
               "723a9f6817ec34098a7d99d62e3932a5880b87d3/data/shapefiles/mpa_europe_starea_v3.gpkg",
        "title": "MPA Europe study area v3 (iobis/mpaeu_studyarea)",
        "landing": "https://github.com/iobis/mpaeu_studyarea",
        "version": "v3, commit 723a9f6 (2025-03-24)",
        "licence": "MIT",
        "attribution": "MPA Europe study area, OBIS / IOC-UNESCO (S. Principe), https://github.com/iobis/mpaeu_studyarea "
                       "(MIT); built from Marine Regions EEZ-IHO data (CC BY 4.0)",
    },
    "msfd": {
        "kind": "wfs", "endpoint": EMODNET_HA_WFS, "typename": "emodnet:reportingunits", "field": "id",
        "title": "MSFD regions and subregions (EEA v2, via EMODnet Human Activities)",
        "landing": "https://www.eea.europa.eu/en/datahub/datahubitem-view/a60e171d-e2a8-4dc5-a765-c2bdabbdbce6",
        "version": "EEA version 2, 2022-10-14",
        "licence": "CC BY 4.0",
        "attribution": "MSFD regions and subregions, European Environment Agency (EEA), CC BY 4.0; "
                       + EMODNET_CREDIT + " This map serves as a working tool only; it does not represent the "
                       "Member States' marine waters or legally binding boundaries.",
    },
    "ices_ecoregions": {
        "kind": "file", "field": "Ecoregion",
        "url": "https://gis.ices.dk/shapefiles/ICES_ecoregions.zip",
        "inner": "ICES_ecoregions_20171207_erase_ESRI.shp",
        "title": "ICES ecoregions",
        "landing": "https://gis.ices.dk/sf/",
        "version": "2017-12-07 (ICES_ecoregions_20171207_erase_ESRI)",
        "licence": "CC BY 4.0 (ICES Data Policy)",
        "attribution": "ICES Spatial Facility, ICES, Copenhagen. ICES ecoregions, CC BY 4.0",
    },
    "iho": {
        "kind": "wfs", "endpoint": MARINE_REGIONS_WFS, "typename": "MarineRegions:iho", "field": "id",
        "title": "IHO Sea Areas v3 (Marine Regions)",
        "landing": "https://doi.org/10.14284/323",
        "version": "v3 (2018)",
        "licence": "CC BY 4.0",
        "attribution": "Flanders Marine Institute (2018). IHO Sea Areas, version 3. www.marineregions.org. "
                       "https://doi.org/10.14284/323",
    },
    "eez": {
        "kind": "wfs", "endpoint": MARINE_REGIONS_WFS, "typename": "MarineRegions:eez", "field": "mrgid",
        "title": "Maritime Boundaries and EEZ (200 NM) v12 (Marine Regions)",
        "landing": "https://doi.org/10.14284/632",
        "version": "v12 (2023-10-25)",
        "licence": "CC BY 4.0",
        "attribution": "Flanders Marine Institute (2023). Maritime Boundaries Geodatabase: Maritime Boundaries and "
                       "Exclusive Economic Zones (200NM), version 12. www.marineregions.org. "
                       "https://doi.org/10.14284/632",
    },
    "ospar_area": {
        "kind": "wfs", "endpoint": "https://odims.ospar.org/geoserver/wfs",
        "typename": "odims:ospar_maritime_area_2020_10_001", "field": None,
        "title": "OSPAR maritime area (OSPAR ODIMS)",
        "landing": "https://odims.ospar.org/en/submissions/ospar_maritime_area_2020_10/",
        "version": "2020-10, 001",
        "licence": "CC0 1.0",
        "attribution": "Data Source: OSPAR Data and Information Management System (ODIMS), OSPAR maritime area "
                       "2020-10 v001. Working tool, not legally binding boundaries",
    },
    "ospar_regions": {
        "kind": "wfs", "endpoint": "https://odims.ospar.org/geoserver/wfs",
        "typename": "odims:ospar_regions_2017_01_003", "field": "Region",
        "title": "OSPAR Regions I-V (OSPAR ODIMS)",
        "landing": "https://odims.ospar.org/en/submissions/ospar_regions_2017_01/",
        "version": "2017-01, 003 (2024-04-25)",
        "licence": "CC0 1.0",
        "attribution": "Data Source: OSPAR Data and Information Management System (ODIMS), OSPAR regions "
                       "2017-01 v003. Working tool, not legally binding boundaries",
    },
    "helcom_area": {
        "kind": "arcgis", "endpoint": "https://maps.helcom.fi/arcgis/rest/services/MADS/Monitoring/MapServer/87",
        "field": None,
        "title": "HELCOM marine area, subdivision level 1 (HELCOM MADS)",
        "landing": "https://metadata.helcom.fi/",
        "version": "HELCOM assessment units 2022, level 1",
        "licence": "Free use with source citation (HELCOM)",
        "attribution": "HELCOM Map and Data Service (MADS), HELCOM subdivision of the Baltic Sea, level 1. "
                       "Source: HELCOM",
    },
    "helcom_basins": {
        "kind": "arcgis", "endpoint": "https://maps.helcom.fi/arcgis/rest/services/MADS/Monitoring/MapServer/107",
        "field": "HELCOM_ID",
        "title": "HELCOM sub-basins, subdivision level 2 (HELCOM MADS)",
        "landing": "https://metadata.helcom.fi/",
        "version": "HELCOM assessment units 2022, level 2",
        "licence": "Free use with source citation (HELCOM)",
        "attribution": "HELCOM Map and Data Service (MADS), HELCOM subdivision of the Baltic Sea, level 2 "
                       "(17 sub-basins). Source: HELCOM",
    },
    "conventions": {
        "kind": "wfs", "endpoint": EMODNET_HA_WFS, "typename": None, "field": None,   # typename per AOI
        "title": "International convention marine areas (EMODnet Human Activities)",
        "landing": "https://emodnet.ec.europa.eu/en/human-activities",
        "version": "EMODnet Human Activities, retrieved on build date",
        "licence": "CC BY 4.0",
        "attribution": EMODNET_CREDIT + " The data originator is CETMAR.",
    },
    "natura2000": {
        "kind": "wfs", "endpoint": EMODNET_HA_WFS, "typename": "emodnet:natura2000areas", "field": "sitecode",
        "title": "Natura 2000 sites (EEA end-2024, via EMODnet Human Activities)",
        "landing": "https://doi.org/10.2909/91357f39-7866-41ce-b447-43905c364ec8",
        "version": "EEA Natura 2000 end 2024",
        "licence": "CC BY 4.0",
        "attribution": "Natura 2000 data, European Commission DG ENV / European Environment Agency, CC BY 4.0; "
                       + EMODNET_CREDIT + " The data originator is Cogea Srl. Only Member States' data are "
                       "authentic",
    },
}

# EU coastal member states: Marine Regions EEZ v12 MRGIDs of their European/Macaronesian 200 NM zones.
# Overseas zones outside the MPA Europe study area are left out.
EU_EEZ = [
    ("BEL", "Belgium", [3293]), ("BGR", "Bulgaria", [5672]), ("HRV", "Croatia", [5673]),
    ("CYP", "Cyprus", [8376]), ("DNK", "Denmark", [5674]), ("DEU", "Germany", [5669]),
    ("EST", "Estonia", [5675]), ("FIN", "Finland", [5676]), ("FRA", "France (metropolitan)", [5677]),
    ("GRC", "Greece", [5679]), ("IRL", "Ireland", [5681]), ("ITA", "Italy", [5682]), ("LVA", "Latvia", [5683]),
    ("LTU", "Lithuania", [5684]), ("MLT", "Malta", [5685]), ("NLD", "Netherlands", [5668]),
    ("POL", "Poland", [5687]), ("PRT", "Portugal (mainland)", [5688]), ("PRT_AZORES", "Portugal (Azores)", [8361]),
    ("PRT_MADEIRA", "Portugal (Madeira)", [8363]), ("ROU", "Romania", [5689]), ("SVN", "Slovenia", [5692]),
    ("ESP", "Spain (mainland and Balearic Islands)", [5693]), ("ESP_CANARIAS", "Spain (Canary Islands)", [8364]),
    ("SWE", "Sweden", [5694]),
]

# IHO sea areas around Europe: (IHO S-23 id, name)
IHO_EUROPE = [
    ("4", "North Sea"), ("3", "Skagerrak"), ("2", "Kattegat"), ("1", "Baltic Sea"), ("1a", "Gulf of Bothnia"),
    ("1b", "Gulf of Finland"), ("1c", "Gulf of Riga"), ("21", "English Channel"), ("20", "Bristol Channel"),
    ("19", "Irish Sea and St. George's Channel"), ("18", "Inner Seas off the West Coast of Scotland"),
    ("21A", "Celtic Sea"), ("22", "Bay of Biscay"), ("6", "Norwegian Sea"), ("7", "Barentsz Sea"),
    ("5", "Greenland Sea"), ("28a", "Strait of Gibraltar"), ("28b", "Alboran Sea"),
    ("28c", "Balearic (Iberian Sea)"), ("28d", "Ligurian Sea"), ("28e", "Tyrrhenian Sea"),
    ("28A", "Mediterranean Sea - Western Basin"), ("28B", "Mediterranean Sea - Eastern Basin"),
    ("28g", "Adriatic Sea"), ("28f", "Ionian Sea"), ("28h", "Aegean Sea"), ("29", "Sea of Marmara"),
    ("30", "Black Sea"), ("31", "Sea of Azov"),
]

ICES_ECOREGIONS = [
    "Greater North Sea", "Celtic Seas", "Bay of Biscay and the Iberian Coast", "Baltic Sea", "Azores",
    "Oceanic Northeast Atlantic", "Western Mediterranean Sea", "Ionian Sea and the Central Mediterranean Sea",
    "Adriatic Sea", "Aegean-Levantine Sea", "Black Sea", "Norwegian Sea", "Barents Sea", "Icelandic Waters",
    "Greenland Sea", "Faroes", "Arctic Ocean",
]

HELCOM_BASINS = [
    ("SEA-001", "Kattegat"), ("SEA-002", "Great Belt"), ("SEA-003", "The Sound"), ("SEA-004", "Kiel Bay"),
    ("SEA-005", "Bay of Mecklenburg"), ("SEA-006", "Arkona Basin"), ("SEA-007", "Bornholm Basin"),
    ("SEA-008", "Gdansk Basin"), ("SEA-009", "Eastern Gotland Basin"), ("SEA-010", "Western Gotland Basin"),
    ("SEA-011", "Gulf of Riga"), ("SEA-012", "Northern Baltic Proper"), ("SEA-013", "Gulf of Finland"),
    ("SEA-014", "Aland Sea"), ("SEA-015", "Bothnian Sea"), ("SEA-016", "The Quark"), ("SEA-017", "Bothnian Bay"),
]


def slug(text: str) -> str:
    """Lower-case ASCII identifier: 'Bay of Biscay and the Iberian Coast' -> 'bay_of_biscay_and_the_iberian_coast'."""
    import unicodedata
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    out = "".join(c if c.isalnum() else "_" for c in t)
    while "__" in out:
        out = out.replace("__", "_")
    return out.strip("_")


# The AOI table. One dict per AOI:
#   aoi_id, name, type, scale, source (key of SOURCES), values (selector values of the source's field; None = all
#   features), note; optional "typename" (overrides the source's WFS layer) and "optional" (skip instead of failing
#   when the AOI covers too few grid cells).
def explicit_aois() -> list[dict]:
    a = []

    def add(aoi_id, name, typ, scale, source, values, note="", **kw):
        a.append(dict(aoi_id=aoi_id, name=name, type=typ, scale=scale, source=source, values=values, note=note,
                      **kw))

    # Europe-wide
    add("mpaeu_study_area", "MPA Europe study area", "study_area", "europe", "mpaeu_studyarea", None,
        "Irregular polygon of the MPA Europe SDM project; the exact area behind the rectangle used by --aoi europe")
    add("eu_eez_europe", "EU member states' EEZ (Europe and Macaronesia)", "eez", "europe", "eez",
        [m for _c, _n, ms in EU_EEZ for m in ms], "Union of the EEZ polygons listed below")
    add("msfd_eu_marine_regions", "MSFD marine regions (all)", "msfd_region", "europe", "msfd",
        ["ANS", "ACS", "ABI", "AMA", "MWE", "MAD", "MIC", "MAL", "BAL", "BLK"],
        "Union of the four MSFD regions; geographic extents, not Member States' reporting areas")
    # MSFD regions and subregions (EEA codes)
    add("msfd_atl_north_east_atlantic", "MSFD North-east Atlantic Ocean", "msfd_region", "region", "msfd",
        ["ANS", "ACS", "ABI", "AMA"], "Union of the four Atlantic subregions")
    add("msfd_med_mediterranean", "MSFD Mediterranean Sea", "msfd_region", "region", "msfd",
        ["MWE", "MAD", "MIC", "MAL"], "Union of the four Mediterranean subregions")
    add("msfd_bal_baltic_sea", "MSFD Baltic Sea", "msfd_region", "region", "msfd", ["BAL"])
    add("msfd_blk_black_sea", "MSFD Black Sea", "msfd_region", "region", "msfd", ["BLK"])
    for code, name in [("ANS", "Greater North Sea, incl. the Kattegat and the English Channel"),
                       ("ACS", "Celtic Seas"), ("ABI", "Bay of Biscay and the Iberian Coast"),
                       ("AMA", "Macaronesia"), ("MWE", "Western Mediterranean Sea"), ("MAD", "Adriatic Sea"),
                       ("MIC", "Ionian Sea and the Central Mediterranean Sea"), ("MAL", "Aegean-Levantine Sea")]:
        short = {"ANS": "greater_north_sea"}.get(code, slug(name))
        add(f"msfd_{code.lower()}_{short}", f"MSFD {name}", "msfd_subregion", "subregion", "msfd", [code])
    # Regional sea conventions
    add("ospar_maritime_area", "OSPAR maritime area", "convention_area", "region", "ospar_area", None)
    for reg, name in [("I", "Arctic Waters"), ("II", "Greater North Sea"), ("III", "Celtic Seas"),
                      ("IV", "Bay of Biscay and Iberian Coast"), ("V", "Wider Atlantic")]:
        add(f"ospar_region_{reg.lower()}_{slug(name)}", f"OSPAR Region {reg} {name}", "convention_subregion",
            "subregion", "ospar_regions", [reg])
    add("helcom_marine_area", "HELCOM marine area (Baltic Sea)", "convention_area", "region", "helcom_area", None)
    for hid, name in HELCOM_BASINS:
        add(f"helcom_{hid.lower().replace('-', '')}_{slug(name)}", f"HELCOM sub-basin {name}", "convention_subregion",
            "subregion", "helcom_basins", [hid])
    add("barcelona_convention_area", "Barcelona Convention area (Mediterranean Sea)", "convention_area", "region",
        "conventions", None, "UNEP-MAP; polygon as published by EMODnet", typename="emodnet:barcelona")
    add("bucharest_convention_area", "Bucharest Convention area (Black Sea)", "convention_area", "region",
        "conventions", None, "Black Sea Commission; includes the Sea of Azov as published", typename="emodnet:bucharest")
    # ICES ecoregions
    for name in ICES_ECOREGIONS:
        add(f"ices_{slug(name)}", f"ICES ecoregion {name}", "ices_ecoregion", "region", "ices_ecoregions", [name])
    # IHO sea areas
    for iho_id, name in IHO_EUROPE:
        add(f"iho_{slug(name)}", f"IHO sea area {name}", "iho_sea_area", "subregion", "iho", [iho_id])
    # EEZ of each EU member state
    for code, name, mrgids in EU_EEZ:
        add(f"eez_{code.lower()}", f"EEZ {name}", "eez", "national", "eez", mrgids,
            "Exclusive economic zone (200 NM) incl. overlapping claims as drawn by Marine Regions")
    return a


# --------------------------------------------------------------------------
# Download helpers
# --------------------------------------------------------------------------
def http_get(url: str, dest: Path, timeout: int) -> Path:
    """Download `url` to `dest` (atomically, with retries). Raises RuntimeError after HTTP_RETRIES attempts."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    last = None
    for attempt in range(1, HTTP_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            tmp = dest.with_suffix(dest.suffix + ".part")
            with urllib.request.urlopen(req, timeout=timeout) as r, open(tmp, "wb") as fh:
                while chunk := r.read(1 << 20):
                    fh.write(chunk)
            tmp.replace(dest)
            return dest
        except Exception as exc:  # noqa: BLE001 - retried, then reported
            last = exc
            LOG.warning("download failed (attempt %d/%d): %s: %s", attempt, HTTP_RETRIES, url[:200], exc)
            if attempt < HTTP_RETRIES:
                time.sleep(RETRY_BACKOFF_S * attempt)
    raise RuntimeError(f"download failed: {url[:200]}: {last}")


def cached(url: str, cache: Path, key: str, suffix: str, timeout: int, refresh: bool) -> Path:
    """Path of the cached download of `url` (downloaded first if missing or with --refresh)."""
    path = cache / key / (hashlib.sha1(url.encode()).hexdigest()[:16] + suffix)
    if refresh or not path.exists():
        LOG.debug("GET %s", url[:300])
        http_get(url, path, timeout)
    return path


def cql_quote(value) -> str:
    """A value as a CQL/SQL literal (numbers bare, strings quoted with single quotes doubled)."""
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def wfs_url(endpoint: str, typename: str, cql: str | None = None, props: str | None = None,
            fmt: str = "application/json") -> str:
    q = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": typename,
         "outputFormat": fmt, "srsName": f"EPSG:{TARGET_EPSG}"}
    if cql:
        q["CQL_FILTER"] = cql
    if props:
        q["propertyName"] = props
    return endpoint + "?" + urllib.parse.urlencode(q)


def read_geojson(path: Path):
    """GeoDataFrame (EPSG:4326) of a GeoJSON file.

    Parsed with from_features rather than read_file: GDAL would take a property named 'id' (the MSFD code in the
    EMODnet layer) as the feature id and drop it from the columns."""
    import geopandas as gpd
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    feats = data.get("features") or []
    if not feats:
        return gpd.GeoDataFrame({"geometry": []}, geometry="geometry", crs=TARGET_EPSG)
    return gpd.GeoDataFrame.from_features(feats, crs=TARGET_EPSG)   # GeoJSON is EPSG:4326 lon/lat


def load_features(src_key: str, values, typename: str | None, cache: Path, timeout: int, refresh: bool):
    """GeoDataFrame of the features of a source whose selector field is in `values` (None = all), and the URL used."""
    import geopandas as gpd
    import pandas as pd

    src = SOURCES[src_key]
    field = src["field"]
    if src["kind"] == "wfs":
        tn = typename or src["typename"]
        if values is None:
            urls = [wfs_url(src["endpoint"], tn)]
        else:
            vals = list(values)
            # "a = x OR a = y" rather than "a IN (x, y)": GeoServer reads "id IN (...)" as a feature-id filter
            urls = [wfs_url(src["endpoint"], tn, " OR ".join(f"{field} = {cql_quote(v)}" for v in vals[i:i + WFS_BATCH]))
                    for i in range(0, len(vals), WFS_BATCH)]
        parts = [read_geojson(cached(u, cache, src_key, ".geojson", timeout, refresh)) for u in urls]
        gdf = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=parts[0].crs)
        return gdf, urls[0]
    if src["kind"] == "arcgis":
        where = "1=1" if values is None else f"{field} IN ({','.join(cql_quote(v) for v in values)})"
        q = {"where": where, "outFields": "*", "outSR": str(TARGET_EPSG), "f": "geojson"}
        url = src["endpoint"] + "/query?" + urllib.parse.urlencode(q)
        return read_geojson(cached(url, cache, src_key, ".geojson", timeout, refresh)), url
    if src["kind"] == "file":
        url = src["url"]
        suffix = Path(urllib.parse.urlparse(url).path).suffix
        path = cached(url, cache, src_key, suffix, timeout, refresh)
        target = f"/vsizip/{path.resolve().as_posix()}/{src['inner']}" if src.get("inner") else str(path)
        gdf = gpd.read_file(target)
        if values is not None:
            if field not in gdf.columns:
                raise RuntimeError(f"source {src_key}: field {field!r} not in {list(gdf.columns)}")
            gdf = gdf[gdf[field].astype(str).isin([str(v) for v in values])]
        return gdf, url
    raise RuntimeError(f"unknown source kind {src['kind']!r}")  # pragma: no cover - configuration error


# --------------------------------------------------------------------------
# Natura 2000 site list (generated rows of the AOI table)
# --------------------------------------------------------------------------
def natura2000_rows(cache: Path, timeout: int, refresh: bool) -> list[dict]:
    """One AOI row per Natura 2000 site that is >= NATURA2000_MIN_MARINE_PCT % marine and >= NATURA2000_MIN_AREA_HA.

    Attributes only (no geometry) are fetched here; the geometries are fetched in batches by build_all().
    Sites are sorted by sitecode so the index is stable."""
    src = SOURCES["natura2000"]
    cql = f"mar_perc >= {NATURA2000_MIN_MARINE_PCT} AND area_ha >= {NATURA2000_MIN_AREA_HA}"
    url = wfs_url(src["endpoint"], src["typename"], cql, "sitecode,sitename,ms,sitetype,area_ha,mar_perc,release_da",
                  fmt="csv")
    path = cached(url, cache, "natura2000", ".csv", timeout, refresh)
    with open(path, newline="", encoding="utf-8") as fh:
        recs = sorted(csv.DictReader(fh), key=lambda r: r["sitecode"])
    kind = {"A": "SPA (Birds Directive)", "B": "SCI/SAC (Habitats Directive)", "C": "SPA and SCI/SAC"}
    rows = []
    for r in recs:
        code = r["sitecode"].strip()
        rows.append(dict(aoi_id=code, name=f"{r['sitename'].strip()} ({r['ms']})", type="natura2000", scale="site",
                         source="natura2000", values=[code], optional=True,
                         min_cells=NATURA2000_MIN_GRID_CELLS,
                         note=f"Natura 2000 {kind.get(r['sitetype'], r['sitetype'])}; {r['mar_perc']} % marine; "
                              f"official area {float(r['area_ha']) / 100:.0f} km2; release {r['release_da']}"))
    LOG.info("Natura 2000: %d candidate sites (>= %s %% marine, >= %s ha)", len(rows), NATURA2000_MIN_MARINE_PCT,
             NATURA2000_MIN_AREA_HA)
    return rows


# --------------------------------------------------------------------------
# Geometry processing
# --------------------------------------------------------------------------
def polygonal(geom):
    """Only the polygon parts of a geometry (make_valid can return collections with lines/points)."""
    from shapely.geometry import MultiPolygon, Polygon

    if geom is None or geom.is_empty:
        return None
    if isinstance(geom, (Polygon, MultiPolygon)):
        return geom
    if hasattr(geom, "geoms"):
        parts = []
        for g in geom.geoms:
            p = polygonal(g)
            if p is not None:
                parts.extend(p.geoms if isinstance(p, MultiPolygon) else [p])
        return MultiPolygon(parts) if parts else None
    return None


def drop_small_parts(geom, min_area_deg2: float):
    """Remove polygon parts and holes smaller than `min_area_deg2` (square degrees)."""
    from shapely.geometry import MultiPolygon, Polygon

    keep = []
    for p in (geom.geoms if isinstance(geom, MultiPolygon) else [geom]):
        if p.area < min_area_deg2:
            continue
        holes = [h for h in p.interiors if Polygon(h).area >= min_area_deg2]
        keep.append(Polygon(p.exterior, holes))
    if not keep:
        return None
    return keep[0] if len(keep) == 1 else MultiPolygon(keep)


def prepare_geometry(gdf, scale: str):
    """Reproject, repair, dissolve, simplify and round the features into one valid (Multi)Polygon in EPSG:4326."""
    import shapely
    from shapely.validation import make_valid

    if gdf.crs is None:
        gdf = gdf.set_crs(TARGET_EPSG)
    gdf = gdf.to_crs(TARGET_EPSG)
    geoms = [polygonal(make_valid(g)) for g in gdf.geometry if g is not None]
    geoms = [g for g in geoms if g is not None and not g.is_empty]
    if not geoms:
        return None
    geom = polygonal(make_valid(shapely.union_all(geoms)))
    geom = polygonal(make_valid(geom.simplify(SIMPLIFY_TOLERANCE_DEG[scale], preserve_topology=True)))
    if geom is None:
        return None
    geom = drop_small_parts(geom, MIN_PART_CELLS * GRID_RES_DEG ** 2)
    if geom is None:
        return None
    # snap to a fixed coordinate grid; set_precision keeps the result valid
    geom = polygonal(make_valid(shapely.set_precision(geom, 10 ** -COORD_DECIMALS)))
    return geom


def geodesic_area_km2(geom) -> float:
    """Area on the WGS84 ellipsoid (km2)."""
    from pyproj import Geod

    area, _ = Geod(ellps="WGS84").geometry_area_perimeter(geom)
    return abs(area) / 1e6


def grid_cells(geom) -> int:
    """Number of 0.05 deg SDM grid cells whose centre is inside `geom` (the rule mpa_sdm_analysis.py uses)."""
    from rasterio.features import geometry_mask
    from rasterio.transform import from_origin
    from shapely.geometry import mapping

    x0, y0 = GRID_ORIGIN
    minx, miny, maxx, maxy = geom.bounds
    c0, c1 = math.floor((minx - x0) / GRID_RES_DEG), math.ceil((maxx - x0) / GRID_RES_DEG)
    r0, r1 = math.floor((y0 - maxy) / GRID_RES_DEG), math.ceil((y0 - miny) / GRID_RES_DEG)
    transform = from_origin(x0 + c0 * GRID_RES_DEG, y0 - r0 * GRID_RES_DEG, GRID_RES_DEG, GRID_RES_DEG)
    inside = geometry_mask([mapping(geom)], out_shape=(r1 - r0, c1 - c0), transform=transform, invert=True)
    return int(inside.sum())


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def build_one(aoi: dict, gdf, url: str, out: Path, today: str) -> dict | None:
    """Write one AOI file from its selected features; return its index row (None = optional AOI skipped)."""
    from shapely.geometry import mapping

    src = SOURCES[aoi["source"]]
    field, values = src["field"], aoi["values"]
    if gdf.empty:
        raise NotFoundError(f"{aoi['aoi_id']}: no features in {aoi['source']} where {field} in {values}")
    if values is not None and field in gdf.columns:
        missing = [v for v in values if str(v) not in set(gdf[field].astype(str))]
        if missing:
            raise NotFoundError(f"{aoi['aoi_id']}: {aoi['source']} has no feature with {field} = {missing}")
    geom = prepare_geometry(gdf, aoi["scale"])
    n_cells = grid_cells(geom) if geom is not None else 0
    min_cells = aoi.get("min_cells", MIN_GRID_CELLS)
    if n_cells < min_cells:
        if aoi.get("optional"):
            LOG.debug("skip %s: %d SDM grid cells (< %d)", aoi["aoi_id"], n_cells, min_cells)
            return None
        raise NotFoundError(f"{aoi['aoi_id']}: {n_cells} SDM grid cells (< {min_cells})")
    area = geodesic_area_km2(geom)
    fname = f"{CATEGORY_SUBDIRS[aoi['type']]}/{aoi['aoi_id']}.geojson"
    source_id = "; ".join(map(str, values)) if values is not None else (aoi.get("typename") or "all features")
    props = {"aoi_id": aoi["aoi_id"], "name": aoi["name"], "type": aoi["type"], "scale": aoi["scale"],
             "source": src["title"], "source_id": source_id, "source_url": src["landing"], "version": src["version"],
             "licence": src["licence"], "attribution": src["attribution"], "retrieved": today,
             "area_km2": round(area, 1), "grid_cells": n_cells,
             "processing": f"selected, make_valid, dissolved, simplified {SIMPLIFY_TOLERANCE_DEG[aoi['scale']]} deg, "
                           f"rounded to {COORD_DECIMALS} decimals, EPSG:{TARGET_EPSG}; build_aois.py"}
    fc = {"type": "FeatureCollection", "name": aoi["aoi_id"],
          "features": [{"type": "Feature", "properties": props, "geometry": mapping(geom)}]}
    (out / fname).parent.mkdir(parents=True, exist_ok=True)
    with open(out / fname, "w", encoding="utf-8") as fh:
        json.dump(fc, fh, ensure_ascii=False, separators=(",", ":"))
    LOG.info("%-48s %11.0f km2 %8d cells %7.1f kB", aoi["aoi_id"], area, n_cells, (out / fname).stat().st_size / 1024)
    return {"aoi_id": aoi["aoi_id"], "name": aoi["name"], "type": aoi["type"], "scale": aoi["scale"], "file": fname,
            "area_km2": f"{area:.1f}", "grid_cells": n_cells,
            "bbox": ",".join(f"{v:.{COORD_DECIMALS}f}" for v in geom.bounds), "source": src["title"],
            "source_id": source_id, "source_url": src["landing"], "version": src["version"],
            "licence": src["licence"], "attribution": src["attribution"], "retrieved": today, "note": aoi["note"]}


def build_all(aois: list[dict], out: Path, cache: Path, timeout: int, refresh: bool, today: str) -> list[dict]:
    """Build the AOIs, downloading each source/layer once for all AOIs that use it."""
    groups: dict[tuple, list[dict]] = {}
    for a in aois:
        groups.setdefault((a["source"], a.get("typename")), []).append(a)
    built: dict[str, dict] = {}
    skipped = []
    for (src_key, typename), members in groups.items():
        field = SOURCES[src_key]["field"]
        if any(m["values"] is None for m in members) or field is None:
            values = None
        else:
            values = sorted({v for m in members for v in m["values"]}, key=str)
        LOG.info("source %s%s: %d AOI(s)", src_key, f" ({typename})" if typename else "", len(members))
        gdf, url = load_features(src_key, values, typename, cache, timeout, refresh)
        for m in members:
            sel = gdf if m["values"] is None else gdf[gdf[field].astype(str).isin([str(v) for v in m["values"]])]
            row = build_one(m, sel, url, out, today)
            if row is None:
                skipped.append(m["aoi_id"])
            else:
                built[m["aoi_id"]] = row
    if skipped:
        LOG.info("skipped %d optional AOIs with too few SDM grid cells", len(skipped))
    return [built[a["aoi_id"]] for a in aois if a["aoi_id"] in built]


def parse_args(argv=None) -> argparse.Namespace:
    env = os.environ

    def env_bool(name, default):
        v = env.get(name, "")
        if v == "":
            return default
        if v.lower() in ("1", "true", "yes", "on"):
            return True
        if v.lower() in ("0", "false", "no", "off"):
            return False
        raise InputError(f"bad boolean {name}={v!r}")

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=env.get("MPA_AOI_OUT") or DEFAULT_OUT_DIR, help="output folder [MPA_AOI_OUT]")
    ap.add_argument("--cache-dir", default=env.get("MPA_AOI_CACHE") or DEFAULT_CACHE_DIR,
                    help="download cache [MPA_AOI_CACHE]")
    ap.add_argument("--only", default=env.get("MPA_AOI_ONLY", ""),
                    help="comma list of aoi_ids to (re)build; the other index rows are kept [MPA_AOI_ONLY]")
    ap.add_argument("--natura2000", action=argparse.BooleanOptionalAction,
                    default=env_bool("MPA_AOI_NATURA2000", DEFAULT_NATURA2000),
                    help="also build the Natura 2000 site AOIs [MPA_AOI_NATURA2000]")
    ap.add_argument("--timeout", type=int, default=int(env.get("MPA_AOI_TIMEOUT") or DEFAULT_TIMEOUT_S),
                    help="seconds per download [MPA_AOI_TIMEOUT]")
    ap.add_argument("--refresh", action="store_true", help="ignore the download cache")
    ap.add_argument("--list", action="store_true", help="print the AOI table and exit")
    ap.add_argument("--log-level", default=env.get("MPA_AOI_LOG_LEVEL") or DEFAULT_LOG_LEVEL)
    return ap.parse_args(argv)


def main(argv=None) -> int:
    try:
        args = parse_args(argv)
    except InputError as exc:
        print(f"ERROR invalid input: {exc}", file=sys.stderr)
        return EXIT_INPUT
    logging.basicConfig(level=args.log_level.upper(), format="%(asctime)s %(levelname)s %(message)s",
                        stream=sys.stderr)
    try:
        out, cache = Path(args.out), Path(args.cache_dir)
        aois = explicit_aois()
        if args.natura2000:
            aois += natura2000_rows(cache, args.timeout, args.refresh)
        ids = [a["aoi_id"] for a in aois]
        if len(set(ids)) != len(ids):  # pragma: no cover - configuration error
            raise RuntimeError("duplicate aoi_id in the AOI table")
        only = [s.strip() for s in args.only.split(",") if s.strip()]
        unknown = [s for s in only if s not in ids]
        if unknown:
            raise InputError(f"unknown aoi_id(s) {unknown}")
        if args.list:
            for a in aois:
                print(f"{a['aoi_id']:48s} {a['type']:20s} {a['source']:16s} {a['name']}")
            return EXIT_OK
        out.mkdir(parents=True, exist_ok=True)
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        old = {}
        if only:
            # partial rebuild: keep the other rows of the existing index
            if (out / INDEX_CSV).exists():
                with open(out / INDEX_CSV, newline="", encoding="utf-8") as fh:
                    old = {r["aoi_id"]: r for r in csv.DictReader(fh)}
            new = {r["aoi_id"]: r for r in build_all([a for a in aois if a["aoi_id"] in only], out, cache,
                                                     args.timeout, args.refresh, today)}
            rows = [new.get(i) or old.get(i) for i in ids if (new.get(i) or old.get(i))]
        else:
            # full rebuild: remove the GeoJSON files of a previous build first, so no stale AOI is left behind
            for p in out.rglob("*.geojson"):
                p.unlink()
            rows = build_all(aois, out, cache, args.timeout, args.refresh, today)
        with open(out / INDEX_CSV, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=INDEX_COLUMNS)
            w.writeheader()
            w.writerows(rows)
        LOG.info("wrote %s (%d AOIs)", out / INDEX_CSV, len(rows))
        return EXIT_OK
    except InputError as exc:
        LOG.error("invalid input: %s", exc)
        return EXIT_INPUT
    except NotFoundError as exc:
        LOG.error("not found: %s", exc)
        return EXIT_NOTFOUND
    except Exception as exc:  # noqa: BLE001
        LOG.error("%s: %s", type(exc).__name__, exc)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
