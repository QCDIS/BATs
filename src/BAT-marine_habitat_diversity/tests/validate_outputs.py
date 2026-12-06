"""Independent validation of analysis outputs (run inside the container).

Usage: python tests/validate_outputs.py RUN_DIR [RUN_DIR ...]

For each run directory it re-derives the key results in a different way from the
tool and prints PASS/FAIL lines:

* whole-area diversity per scheme: recounted from the class COG with
  collections.Counter and plain-Python Shannon / Simpson formulas;
* classes.csv: counts, areas and proportions agree with the rasters;
* moving-window diversity: brute-force loops over 300 random cells of the
  primary class raster;
* slope: recomputed from the output depth band with numpy.gradient
  (central differences, not the tool's Horn kernel), agreement within tolerance;
* bathymetry: output depth compared with the raw source (sources/bathymetry.tif
  if saved, otherwise the local file named in summary.json, otherwise a fresh
  WCS request) by sampling the source at 300 random cell centres;
* k-means codes are ordered by mean depth; summary numbers are finite.

Exit code 0 only if every check passes.
"""
import csv
import json
import math
import sys
import urllib.request
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.warp import transform as warp_transform

FAIL = []


def check(cond, msg):
    print(("  PASS " if cond else "  FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


def finite_numbers(obj, path=""):
    bad = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            bad += finite_numbers(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bad += finite_numbers(v, f"{path}[{i}]")
    elif isinstance(obj, float) and not math.isfinite(obj):
        bad.append(path)
    return bad


def py_diversity(counter):
    n = sum(counter.values())
    H = -sum(c / n * math.log(c / n) for c in counter.values())
    D = 1 - sum((c / n) ** 2 for c in counter.values())
    return len(counter), H, D


def read_band(path, band=1):
    with rasterio.open(path) as src:
        return src.read(band).astype("float64"), src.transform, src.crs


def source_bathy(run, s):
    """Open the raw source bathymetry: (dataset, label, memfile) or (None, None, None).

    For a WCS re-request the MemoryFile is returned too: the caller must keep it referenced until the dataset
    is closed, otherwise the in-memory GeoTIFF can be freed while the dataset still reads from it (wrong
    values or a segfault).
    """
    p = run / "sources" / "bathymetry.tif"
    if p.exists():
        return rasterio.open(p), "sources/bathymetry.tif", None
    src = s["sources"]["bathymetry"]
    if src.get("path") and Path(src["path"]).exists():
        return rasterio.open(src["path"]), src["path"], None
    if src.get("url") and src.get("tiles", 1) == 1:
        data = urllib.request.urlopen(src["url"], timeout=180).read()
        mem = MemoryFile(data)
        return mem.open(), "WCS re-request", mem
    return None, None, None


def validate(run):
    run = Path(run)
    print(f"== {run}")
    s = json.loads((run / "summary.json").read_text())
    for k, f in s["outputs"].items():
        if k != "sources_dir":
            check((run / f).exists(), f"output file {f} exists")
    check(not finite_numbers(s), "summary.json has no NaN/inf numbers")
    cell_km2 = s["grid"]["cell_area_km2"]
    res = s["grid"]["resolution_m"]
    rng = np.random.default_rng(0)

    # ---- whole-area diversity per scheme, recounted from the rasters
    rows = list(csv.DictReader(open(run / "classes.csv", encoding="utf-8")))
    for name, d in s["diversity"].items():
        a, tr, crs = read_band(run / f"class_{name}_cog.tif")
        check(crs.to_string() == s["grid"]["crs"] and abs(tr.a - res) < 1e-6, f"{name}: CRS/resolution match")
        cnt = Counter(int(v) for v in a[a > 0].ravel())
        S, H, D = py_diversity(cnt) if cnt else (0, None, None)
        check(S == d["richness"], f"{name}: richness {S} == {d['richness']}")
        if H is not None:
            check(abs(H - d["shannon"]) < 1e-5, f"{name}: Shannon {H:.6f} == {d['shannon']}")
            check(abs(D - d["simpson"]) < 1e-5, f"{name}: Simpson {D:.6f} == {d['simpson']}")
        r = [x for x in rows if x["scheme"] == name]
        ok = len(r) == len(cnt) and all(cnt[int(x["code"])] == int(x["n_cells"]) for x in r)
        check(ok, f"{name}: classes.csv counts match raster ({len(r)} classes)")
        check(all(abs(float(x["area_km2"]) - int(x["n_cells"]) * cell_km2) < 1e-3 for x in r),
              f"{name}: class areas = n_cells x cell area")
        if r:
            check(abs(sum(float(x["proportion"]) for x in r) - 1) < 1e-4, f"{name}: proportions sum to 1")
            labs = [x["label"] for x in r]
            check(not any(lab.strip().lower() in ("na", "n/a", "seabed", "no data", "unknown", "") for lab in labs)
                  and len({lab.lower() for lab in labs}) == len(labs),
                  f"{name}: no placeholder or case-duplicate labels")

    # ---- moving-window diversity, brute force
    w = s["window_diversity"]
    prim = w["scheme"]
    cls, _, _ = read_band(run / f"class_{prim}_cog.tif")
    with rasterio.open(run / s["outputs"]["window_diversity"]) as src:
        win = {d: src.read(i + 1).astype("float64") for i, d in enumerate(src.descriptions)}
        wnd = src.nodata
    size, mv = w["window_cells"], w["min_valid_fraction"]
    h = size // 2
    vi, vj = np.nonzero(cls > 0)
    pick = rng.choice(len(vi), min(300, len(vi)), replace=False)
    bad = 0
    for k in pick:
        i, j = vi[k], vj[k]
        sub = cls[max(0, i - h):i + h + 1, max(0, j - h):j + h + 1]
        vals = sub[sub > 0]
        if vals.size < mv * size * size:
            bad += int(win["shannon"][i, j] != wnd)
            continue
        S, H, D = py_diversity(Counter(int(v) for v in vals))
        bad += int(win["richness"][i, j] != S or abs(win["shannon"][i, j] - H) > 1e-4
                   or abs(win["simpson"][i, j] - D) > 1e-4)
    check(bad == 0, f"window diversity ({prim}, {size}x{size}): brute force agrees at {len(pick)} random cells "
                    f"({bad} mismatches)")

    # ---- terrain: slope from numpy.gradient on the output depth band
    with rasterio.open(run / "terrain_cog.tif") as src:
        bands = {d: src.read(i + 1).astype("float64") for i, d in enumerate(src.descriptions)}
        tnd, ttr = src.nodata, src.transform
    for b in bands.values():
        b[b == tnd] = np.nan
    depth, slope = bands["depth_m"], bands["slope_deg"]
    gy, gx = np.gradient(-depth, res)
    slope_np = np.degrees(np.arctan(np.hypot(gx, gy)))
    inner = np.isfinite(slope_np) & np.isfinite(slope)
    for di in (-1, 0, 1):          # full 3x3 neighbourhood needed for a fair comparison
        for dj in (-1, 0, 1):
            inner &= np.isfinite(np.roll(np.roll(depth, di, 0), dj, 1))
    inner[[0, -1], :] = False
    inner[:, [0, -1]] = False
    if inner.sum() > 20:
        diff = np.abs(slope_np[inner] - slope[inner])
        corr = np.corrcoef(slope_np[inner], slope[inner])[0, 1]
        check(np.median(diff) < 0.25 and corr > 0.9,
              f"slope vs numpy.gradient: median |diff| {np.median(diff):.3f} deg, r={corr:.3f} (n={inner.sum()})")
    tm = s["terrain"]["depth_m"]["mean"]
    check(abs(np.nanmean(depth) - tm) < 1e-3 * max(1, abs(tm)), f"depth mean in raster == summary ({tm:.3f} m)")
    check(np.nanmin(depth) >= s["parameters"]["min_depth_m"], "no land cells (depth <= min_depth) in output")

    # ---- bathymetry vs raw source at random cell centres
    src, label, mem = source_bathy(run, s)
    if src is not None:
        vi, vj = np.nonzero(np.isfinite(depth))
        pick = rng.choice(len(vi), min(300, len(vi)), replace=False)
        xs, ys = rasterio.transform.xy(ttr, vi[pick], vj[pick])
        lon, lat = warp_transform(s["grid"]["crs"], src.crs, xs, ys)
        a = src.read(1).astype("float64")
        rr, cc = rasterio.transform.rowcol(src.transform, lon, lat)
        rr = np.clip(np.asarray(rr), 0, a.shape[0] - 1)
        cc = np.clip(np.asarray(cc), 0, a.shape[1] - 1)
        diff = np.abs(-a[rr, cc] - depth[vi[pick], vj[pick]])
        tol = 0.1 * s["terrain"]["depth_m"]["sd"] + 2
        check(np.median(diff) < tol, f"depth vs raw source ({label}): median |diff| {np.median(diff):.2f} m "
                                     f"< {tol:.1f} m at {len(pick)} cells")
        src.close()
        if mem is not None:
            mem.close()
    else:
        print("  SKIP depth vs raw source (tiled WCS download and no sources/bathymetry.tif saved)")

    # ---- k-means order and environment
    if "kmeans" in s["diversity"] and "depth" in s["kmeans"]["features"]:
        km, _, _ = read_band(run / "class_kmeans_cog.tif")
        means = [np.nanmean(depth[km == c]) for c in sorted(set(km[km > 0].astype(int).ravel()))]
        check(bool(np.all(np.diff(means) > 0)), f"k-means codes ordered by mean depth {np.round(means, 1).tolist()}")
    if "environment" in s["outputs"]:
        with rasterio.open(run / "environment_cog.tif") as src:
            for i, d in enumerate(src.descriptions):
                e = src.read(i + 1).astype("float64")
                e[e == src.nodata] = np.nan
                check(bool(np.isfinite(e[np.isfinite(depth)]).all()), f"environment {d}: defined on every sea cell")
                check(abs(np.nanmean(e) - s["environment"][d]["mean"]) < 1e-4 * max(1, abs(np.nanmean(e))),
                      f"environment {d}: raster mean == summary")


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    for r in argv:
        try:
            validate(r)
        except Exception as e:  # noqa: BLE001
            check(False, f"{r}: validation crashed: {e!r}")
    print(f"\n{'ALL CHECKS PASSED' if not FAIL else f'{len(FAIL)} CHECK(S) FAILED'}")
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
