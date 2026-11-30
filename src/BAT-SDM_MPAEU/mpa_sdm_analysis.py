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
MODELS = {
    "ensemble": ("ensemble", "ensemble"),
    "maxent": ("maxent", "maxent"),
    "rf": ("rf_classification_ds", "rf"),
    "xgboost": ("xgboost", "xgboost"),
}
SCENARIOS = ["current", "ssp126", "ssp245", "ssp370", "ssp460", "ssp585"]
DECADES = ["dec50", "dec100"]
MASKS = [
    "none", "native_ecoregions", "fit_ecoregions", "fit_region",
    "fit_region_max_depth", "convex_hull", "minbounding_circle", "buffer100m",
]
NAMED_THRESHOLDS = ["p10", "mtp", "max_spec_sens", "none"]
# MPA Europe study-area extent (+-5 deg) used by the modelling pipeline
# (mpaeu_sdm/codes/prepare_envdata.R: ext(-41, 47, 20, 89)).
EUROPE_BBOX = (-41.0, 20.0, 47.0, 89.0)
WGS84_A_KM = 6378.137              # semi-major axis
WGS84_F = 1 / 298.257223563         # flattening
SPECIES_CSV_DEFAULT = str(Path(__file__).resolve().parent / "data" / "species-details.csv")

EXIT_OK, EXIT_ERROR, EXIT_INPUT, EXIT_NOTFOUND = 0, 1, 2, 3


class InputError(Exception):
    """Invalid user input -> exit code 2."""


class NotFoundError(Exception):
    """Species / remote file not found -> exit code 3."""


# --------------------------------------------------------------------------
# Parameter parsing
# --------------------------------------------------------------------------
def str2bool(v) -> bool:
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "yes", "y", "on"):
        return True
    if s in ("0", "false", "no", "n", "off", ""):
        return False
    raise argparse.ArgumentTypeError(f"not a boolean: {v!r}")


# (dest, flag, env, type, default, help, choices)
PARAMS = [
    ("taxonid", "--taxonid", "MPA_TAXONID", int, None, "WoRMS AphiaID of the species (required)", None),
    ("model", "--model", "MPA_MODEL", str, "ensemble", "SDM algorithm", list(MODELS)),
    ("scenario", "--scenario", "MPA_SCENARIO", str, "current", "Climate scenario", SCENARIOS),
    ("decade", "--decade", "MPA_DECADE", str, "dec50", "Future period (ignored for current)", DECADES),
    ("aoi", "--aoi", "MPA_AOI", str, "europe",
     "Area of interest: 'europe' (study area), 'global', bbox 'minx,miny,maxx,maxy' (EPSG:4326) "
     "or path to a GeoJSON/GPKG polygon file", None),
    ("mask", "--mask", "MPA_MASK", str, "fit_region_max_depth", "Published mask band to apply", MASKS),
    ("threshold", "--threshold", "MPA_THRESHOLD", str, "p10",
     "Threshold: p10 | mtp | max_spec_sens | none | numeric on the 0-100 suitability scale", None),
    ("binary", "--binary", "MPA_BINARY", str2bool, True, "Write binary suitable/unsuitable COG", None),
    ("compare_current", "--compare-current", "MPA_COMPARE_CURRENT", str2bool, True,
     "For future scenarios, compare against current (gain/loss/stable)", None),
    ("png", "--png", "MPA_PNG", str2bool, True, "Write quick-look PNG", None),
    ("output_dir", "--output-dir", "MPA_OUTPUT_DIR", str, "./output", "Output directory", None),
    ("species_csv", "--species-csv", "MPA_SPECIES_CSV", str, SPECIES_CSV_DEFAULT,
     "species-details.csv used to validate the AphiaID ('' to skip)", None),
    ("base_url", "--base-url", "MPA_BASE_URL", str, DEFAULT_BASE_URL,
     "Base URL (or local directory) of the species tree", None),
    ("model_acro", "--model-acro", "MPA_MODEL_ACRO", str, MODEL_ACRO, "Model realisation acronym", None),
    ("log_level", "--log-level", "MPA_LOG_LEVEL", str, "INFO", "Logging level",
     ["DEBUG", "INFO", "WARNING", "ERROR"]),
]


def build_parser(env=None) -> argparse.ArgumentParser:
    env = os.environ if env is None else env
    p = argparse.ArgumentParser(
        prog="mpa_sdm_analysis",
        description="Analyse published MPA Europe species distribution models (OBIS, s3://obis-maps/sdm).",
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
    env = os.environ if env is None else env
    p = build_parser(env)
    argv = list(sys.argv[1:] if argv is None else argv)
    # a bbox such as "-4,51,9,61" starts with '-' and would be taken for a flag:
    # glue it to its option ("--aoi=-4,51,9,61")
    for i in range(len(argv) - 2, -1, -1):
        if argv[i] in ("--aoi", "--threshold") and argv[i + 1].startswith("-"):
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
    """Return ('named', name) or ('value', float 0-100)."""
    s = str(value).strip().lower()
    if s in NAMED_THRESHOLDS:
        return ("named", s)
    try:
        v = float(s)
    except ValueError:
        raise InputError(f"threshold must be one of {NAMED_THRESHOLDS} or a number 0-100, got {value!r}")
    if not 0 <= v <= 100:
        raise InputError(f"numeric threshold must be within 0-100 (suitability scale), got {v}")
    return ("value", v)


def parse_bbox(text: str):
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


@dataclass
class AOI:
    kind: str            # 'bbox' or 'polygon'
    bounds: tuple        # (minx, miny, maxx, maxy) in EPSG:4326
    geometry: object = None  # GeoJSON-like mapping (polygon AOI only)
    label: str = ""


def resolve_aoi(text: str) -> AOI:
    s = str(text).strip()
    if s.lower() in ("europe", "default", ""):
        return AOI("bbox", EUROPE_BBOX, label="europe")
    if s.lower() == "global":
        return AOI("bbox", (-180.0, -90.0, 180.0, 90.0), label="global")
    if os.path.exists(s):
        return _aoi_from_file(s)
    if s.count(",") == 3:
        return AOI("bbox", parse_bbox(s), label=s)
    if s.lower().endswith((".geojson", ".json", ".gpkg", ".shp")):
        raise InputError(f"AOI file not found: {s}")
    raise InputError(f"AOI must be 'europe', 'global', a bbox 'minx,miny,maxx,maxy' or a file path, got {s!r}")


def _aoi_from_file(path: str) -> AOI:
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
        LOG.warning("AOI file has no CRS; assuming EPSG:4326")
        gdf = gdf.set_crs(4326)
    gdf = gdf.to_crs(4326)
    geom = gdf.geometry.union_all() if hasattr(gdf.geometry, "union_all") else gdf.geometry.unary_union
    if geom.is_empty or geom.geom_type not in ("Polygon", "MultiPolygon"):
        raise InputError(f"AOI file {path} must contain polygon geometries (got {geom.geom_type})")
    return AOI("polygon", tuple(geom.bounds), geometry=mapping(geom), label=os.path.basename(path))


# --------------------------------------------------------------------------
# URL building
# --------------------------------------------------------------------------
def species_root(base_url: str, taxonid: int, acro: str = MODEL_ACRO) -> str:
    return f"{base_url.rstrip('/')}/taxonid={taxonid}/model={acro}"


def scenario_token(scenario: str, decade: str) -> str:
    if scenario == "current":
        return "current"
    if decade not in DECADES:
        raise InputError(f"decade must be one of {DECADES} for future scenarios, got {decade!r}")
    return f"{scenario}_{decade}"


def build_urls(base_url, taxonid, model, scenario, decade, acro=MODEL_ACRO) -> dict:
    if model not in MODELS:
        raise InputError(f"model must be one of {list(MODELS)}, got {model!r}")
    if scenario not in SCENARIOS:
        raise InputError(f"scenario must be one of {SCENARIOS}, got {scenario!r}")
    root = species_root(base_url, taxonid, acro)
    pre = f"taxonid={taxonid}_model={acro}"
    method = MODELS[model][0]
    pred = f"{root}/predictions/{pre}_method={method}_scen={{scen}}_cog.tif"
    return {
        "prediction": pred.format(scen=scenario_token(scenario, decade)),
        "current": pred.format(scen="current"),
        "mask": f"{root}/predictions/{pre}_what=mask_cog.tif",
        "thresholds": f"{root}/metrics/{pre}_what=thresholds.parquet",
        "log": f"{root}/{pre}_what=log.json",
    }


def is_remote(path: str) -> bool:
    return path.startswith(("http://", "https://"))


def gdal_path(url: str) -> str:
    return f"/vsicurl/{url}" if is_remote(url) else url


def resource_exists(url: str, retries: int = 3) -> bool:
    """HEAD request for remote URLs, os.path.exists for local paths. 404 -> False."""
    if not is_remote(url):
        return os.path.exists(url)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, timeout=30) as r:
                return 200 <= r.status < 300
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):  # S3 returns 403 for missing keys when listing is denied
                return False
            if attempt == retries - 1:
                raise
        except urllib.error.URLError:
            if attempt == retries - 1:
                raise
        time.sleep(2 * (attempt + 1))
    return False


def read_bytes(url: str) -> bytes:
    if not is_remote(url):
        return Path(url).read_bytes()
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


# --------------------------------------------------------------------------
# Species list
# --------------------------------------------------------------------------
def lookup_species(csv_path: str, taxonid: int) -> dict | None:
    """Return the species row as dict, None if CSV unavailable. Raises NotFoundError if absent."""
    if not csv_path or str(csv_path).lower() == "none":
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
    defaults = {
        "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
        "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",
        "AWS_NO_SIGN_REQUEST": "YES",
        "GDAL_HTTP_MAX_RETRY": "4",
        "GDAL_HTTP_RETRY_DELAY": "2",
        "VSI_CACHE": "TRUE",
    }
    for k, v in defaults.items():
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
    """
    b = WGS84_A_KM * (1 - WGS84_F)
    dlon = math.radians(abs(transform.a))
    top = transform.f + np.arange(height) * transform.e
    bottom = top + transform.e
    q_top = _authalic_q(np.radians(np.clip(top, -90, 90)))
    q_bot = _authalic_q(np.radians(np.clip(bottom, -90, 90)))
    area = b * b * dlon / 2 * np.abs(q_top - q_bot)
    return area.reshape(-1, 1)


def read_window(path, bounds, band=1, band_name=None):
    """Read a window of one band covering `bounds`. Returns (masked array, transform, profile)."""
    import rasterio
    from rasterio.windows import from_bounds

    with rasterio.open(path) as src:
        if src.crs is None or src.crs.to_epsg() != 4326:
            raise InputError(f"unexpected CRS {src.crs} for {path} (expected EPSG:4326)")
        if band_name is not None:
            if band_name not in src.descriptions:
                raise NotFoundError(f"band {band_name!r} not found in {path}; available: {src.descriptions}")
            band = src.descriptions.index(band_name) + 1
        b = src.bounds
        minx, miny = max(bounds[0], b.left), max(bounds[1], b.bottom)
        maxx, maxy = min(bounds[2], b.right), min(bounds[3], b.top)
        if minx >= maxx or miny >= maxy:
            raise InputError(f"AOI {bounds} does not overlap raster bounds {tuple(b)}")
        fw = from_bounds(minx, miny, maxx, maxy, transform=src.transform)
        # snap outward to whole cells; the published grid origin is off by ~1e-6 deg,
        # so tolerate 1/1000 of a cell to avoid reading an extra row/column
        eps = 1e-3
        c0 = max(0, math.floor(fw.col_off + eps))
        r0 = max(0, math.floor(fw.row_off + eps))
        c1 = min(src.width, math.ceil(fw.col_off + fw.width - eps))
        r1 = min(src.height, math.ceil(fw.row_off + fw.height - eps))
        win = rasterio.windows.Window(c0, r0, c1 - c0, r1 - r0)
        if win.width < 1 or win.height < 1:
            raise InputError(f"AOI {bounds} is smaller than one raster cell")
        data = src.read(band, window=win, masked=True)
        transform = src.window_transform(win)
        profile = src.profile.copy()
        profile.update(width=int(win.width), height=int(win.height), transform=transform, count=1)
        LOG.debug("read %s band %s window %s", path, band, win)
        return data, transform, profile


def aoi_mask(aoi: AOI, transform, shape) -> np.ndarray:
    """True where the cell is inside the AOI."""
    if aoi.kind != "polygon":
        return np.ones(shape, dtype=bool)
    from rasterio.features import geometry_mask
    return geometry_mask([aoi.geometry], out_shape=shape, transform=transform, invert=True)


def detect_scale(arr: np.ma.MaskedArray, dtype: str) -> float:
    """Upper end of the suitability scale: 100 for 0-100 integers, 1 for 0-1 floats."""
    if np.issubdtype(np.dtype(dtype), np.integer):
        return 100.0
    vmax = float(arr.max()) if arr.count() else 0.0
    return 1.0 if vmax <= 1.0 else 100.0


# --------------------------------------------------------------------------
# Statistics
# --------------------------------------------------------------------------
def suitability_stats(values: np.ma.MaskedArray, area_row: np.ndarray, threshold) -> dict:
    """Stats over unmasked cells. `threshold` on the same scale as values (None -> no area)."""
    valid = ~np.ma.getmaskarray(values)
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
    """
    valid = ~np.ma.getmaskarray(current) & ~np.ma.getmaskarray(future)
    cur = np.asarray(current.data, dtype="float64") >= threshold
    fut = np.asarray(future.data, dtype="float64") >= threshold
    area = np.broadcast_to(area_row, current.shape)
    gain = valid & fut & ~cur
    loss = valid & cur & ~fut
    stable = valid & cur & fut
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
    code = np.full(current.shape, 255, dtype="uint8")
    code[valid] = 0
    code[loss] = 1
    code[stable] = 2
    code[gain] = 3
    return stats, code


# --------------------------------------------------------------------------
# Output helpers
# --------------------------------------------------------------------------
def write_cog(path, array, profile, nodata, dtype="uint8", description=None):
    import rasterio
    from rasterio.shutil import copy as rio_copy

    prof = {
        "driver": "GTiff", "dtype": dtype, "count": 1, "nodata": nodata,
        "width": array.shape[1], "height": array.shape[0],
        "crs": profile["crs"], "transform": profile["transform"],
        "tiled": True, "blockxsize": 256, "blockysize": 256, "compress": "deflate",
    }
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "tmp.tif")
        with rasterio.open(tmp, "w", **prof) as dst:
            dst.write(array.astype(dtype), 1)
            if description:
                dst.set_band_description(1, description)
        rio_copy(tmp, path, driver="COG", compress="DEFLATE", overview_resampling="nearest")
    LOG.info("wrote %s", path)


def quicklook_png(path, suit, transform, title, scale, second=None, second_kind=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.patches import Patch

    h, w = suit.shape
    extent = (transform.c, transform.c + w * transform.a, transform.f + h * transform.e, transform.f)
    ncol = 2 if second is not None else 1
    fig, axes = plt.subplots(1, ncol, figsize=(7 * ncol, 6), squeeze=False)
    ax = axes[0, 0]
    ax.set_facecolor("#d9d9d9")
    im = ax.imshow(suit, extent=extent, cmap="viridis", vmin=0, vmax=scale, interpolation="nearest")
    fig.colorbar(im, ax=ax, shrink=0.7, label=f"habitat suitability (0-{scale:g})")
    ax.set_title("Habitat suitability")
    ax.set_xlabel("lon"); ax.set_ylabel("lat")
    if second is not None:
        ax2 = axes[0, 1]
        ax2.set_facecolor("#d9d9d9")
        if second_kind == "change":
            cols = ["#f0f0f0", "#d7301f", "#2c7fb8", "#31a354"]
            labels = ["unsuitable", "loss", "stable", "gain"]
        else:
            cols = ["#f0f0f0", "#2c7fb8"]
            labels = ["unsuitable", "suitable"]
        cmap = ListedColormap(cols)
        norm = BoundaryNorm(np.arange(len(cols) + 1) - 0.5, len(cols))
        ax2.imshow(np.ma.masked_equal(second, 255), extent=extent, cmap=cmap, norm=norm, interpolation="nearest")
        ax2.legend(handles=[Patch(color=c, label=l) for c, l in zip(cols, labels)], loc="lower left", fontsize=8)
        ax2.set_title("Change vs current" if second_kind == "change" else "Binary (>= threshold)")
        ax2.set_xlabel("lon")
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    LOG.info("wrote %s", path)


def flatten(d, prefix=""):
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
    kind, val = parse_threshold(args.threshold)
    if kind == "value":
        return val * scale / 100.0, f"user:{val:g}"
    if val == "none":
        return None, "none"
    if not resource_exists(urls["thresholds"]):
        raise NotFoundError(f"thresholds file not found: {urls['thresholds']}")
    import pandas as pd
    th = pd.read_parquet(io.BytesIO(read_bytes(urls["thresholds"])))
    name = MODELS[args.model][1]
    row = th[th["model"] == name]
    if row.empty:
        raise NotFoundError(f"no threshold row for model {name!r} in thresholds.parquet (models: {list(th['model'])})")
    if val not in th.columns:
        raise InputError(f"threshold {val!r} not in thresholds.parquet columns {list(th.columns)}")
    raw = float(row[val].iloc[0])  # stored on 0-1 scale
    # Same convention as the MPA Europe map platform: round(th * 100) on the 0-100 scale
    thr = round(raw * 100) if scale == 100 else raw
    return float(thr), f"{val}:{raw:g}"


def run(args) -> dict:
    configure_gdal_env()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    future = args.scenario != "current"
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
        root_ok = resource_exists(urls["log"])
        if not root_ok:
            raise NotFoundError(f"no published model for AphiaID {args.taxonid}: {urls['log']} not found")
        raise NotFoundError(f"prediction not found (model/scenario not published for this species?): {urls['prediction']}")
    if args.mask != "none" and not resource_exists(urls["mask"]):
        raise NotFoundError(f"mask file not found: {urls['mask']}")
    if future and args.compare_current and not resource_exists(urls["current"]):
        raise NotFoundError(f"current prediction not found: {urls['current']}")

    LOG.info("reading prediction window: %s", urls["prediction"])
    pred, transform, profile = read_window(gdal_path(urls["prediction"]), aoi.bounds)
    scale = detect_scale(pred, profile["dtype"])
    LOG.info("window %dx%d cells, dtype %s, nodata %s, scale 0-%g",
             pred.shape[1], pred.shape[0], profile["dtype"], profile.get("nodata"), scale)

    keep = aoi_mask(aoi, transform, pred.shape)
    mask_cells = None
    if args.mask != "none":
        LOG.info("reading mask band %s", args.mask)
        m, mt, _ = read_window(gdal_path(urls["mask"]), aoi.bounds, band_name=args.mask)
        if m.shape != pred.shape or not mt.almost_equals(transform):
            raise RuntimeError("mask grid does not match prediction grid")
        mask_cells = np.ma.filled(m, 0) == 1
        keep &= mask_cells

    def apply(a):
        return np.ma.array(a.data, mask=np.ma.getmaskarray(a) | ~keep)

    pred = apply(pred)
    area_row = cell_area_km2(transform, pred.shape[0])
    thr, thr_label = load_threshold(args, urls, scale)
    LOG.info("threshold %s -> %s (on 0-%g scale)", thr_label, thr, scale)

    stats = suitability_stats(pred, area_row, thr)
    if stats["n_cells"] == 0:
        LOG.warning("no valid cells in AOI after masking")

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
            "crs": "EPSG:4326", "resolution_deg": [abs(transform.a), abs(transform.e)],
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

    nodata = 255 if profile["dtype"] == "uint8" else -9999
    suit_out = np.ma.filled(pred.astype(profile["dtype"]), nodata)
    f = out_dir / "suitability_cog.tif"
    write_cog(f, suit_out, profile, nodata, dtype=profile["dtype"], description="habitat_suitability")
    result["outputs"]["suitability"] = f.name

    binary = None
    if args.binary and thr is not None:
        binary = np.where(np.ma.getmaskarray(pred), 255, (pred.data >= thr).astype("uint8")).astype("uint8")
        f = out_dir / "binary_cog.tif"
        write_cog(f, binary, profile, 255, description=f"suitable_ge_{thr:g}")
        result["outputs"]["binary"] = f.name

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
        f = out_dir / "change_cog.tif"
        write_cog(f, change, profile, 255, description="0=unsuitable,1=loss,2=stable,3=gain")
        result["outputs"]["change"] = f.name
        LOG.info("change: gain %.0f km2, loss %.0f km2, stable %.0f km2, %s%% change",
                 cstats["gain_area_km2"], cstats["loss_area_km2"], cstats["stable_area_km2"],
                 "n/a" if cstats["pct_change"] is None else f"{cstats['pct_change']:.2f}")

    if args.png:
        name = result["species"]["scientific_name"] or f"AphiaID {args.taxonid}"
        scen = args.scenario + (f" {decade}" if decade else "")
        title = f"{name} - {args.model} - {scen} - mask {args.mask} - threshold {thr_label}"
        second, kind = (change, "change") if change is not None else (binary, "binary")
        f = out_dir / "quicklook.png"
        quicklook_png(f, np.ma.masked_equal(suit_out, nodata), transform, title, scale, second, kind)
        result["outputs"]["quicklook"] = f.name

    result["outputs"]["summary_json"] = "summary.json"
    result["outputs"]["summary_csv"] = "summary.csv"
    result["runtime_s"] = round(time.time() - t0, 2)
    with open(out_dir / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    flat = flatten({k: v for k, v in result.items() if k != "outputs"})
    with open(out_dir / "summary.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat))
        w.writeheader()
        w.writerow(flat)
    LOG.info("stats: mean %.3f median %.3f sd %.3f, suitable area %s km2 (%s cells), runtime %.1fs",
             stats["mean"] or float("nan"), stats["median"] or float("nan"), stats["sd"] or float("nan"),
             None if stats["suitable_area_km2"] is None else round(stats["suitable_area_km2"], 1),
             stats["suitable_cells"], result["runtime_s"])
    return result


def main(argv=None) -> int:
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
