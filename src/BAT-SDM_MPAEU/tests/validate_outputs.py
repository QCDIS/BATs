"""Independent validation of analysis outputs (run inside the container).

Usage: python tests/validate_outputs.py RUN_DIR [RUN_DIR ...]

For each run directory it checks files, GeoTIFF CRS/bounds/value range, NaN-free
statistics and the gain/loss/stable area identities, and re-computes the key
statistics independently: it re-reads the *source* COG straight from S3 with its
own window logic, applies the mask, and uses pyproj geodesic polygon areas
(WGS84 ellipsoid) instead of the tool's spherical cell-area formula.
Exit code 0 only if every check passes.
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Geod

GEOD = Geod(ellps="WGS84")
FAIL = []


def check(cond, msg):
    print(("  PASS " if cond else "  FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


def geod_row_areas(transform, height):
    out = []
    x0, dx = transform.c, transform.a
    for r in range(height):
        top = transform.f + r * transform.e
        bot = top + transform.e
        a, _ = GEOD.polygon_area_perimeter([x0, x0 + dx, x0 + dx, x0], [bot, bot, top, top])
        out.append(abs(a) / 1e6)
    return np.array(out).reshape(-1, 1)


def independent(summary):
    """Re-derive mean and suitable area from the source COG on S3."""
    p, src_urls = summary["parameters"], summary["sources"]
    minx, miny, maxx, maxy = p["aoi_bounds"]
    with rasterio.open("/vsicurl/" + src_urls["prediction"]) as src:
        inv = ~src.transform
        c0, r0 = inv * (minx, maxy)
        c1, r1 = inv * (maxx, miny)
        c0, r0 = max(0, math.floor(c0 + 1e-3)), max(0, math.floor(r0 + 1e-3))
        c1, r1 = min(src.width, math.ceil(c1 - 1e-3)), min(src.height, math.ceil(r1 - 1e-3))
        win = rasterio.windows.Window(c0, r0, c1 - c0, r1 - r0)
        v = src.read(1, window=win).astype("float64")
        valid = v != src.nodata
        tr = src.window_transform(win)
    if p["mask"] != "none":
        with rasterio.open("/vsicurl/" + src_urls["mask"]) as ms:
            b = ms.descriptions.index(p["mask"]) + 1
            valid &= ms.read(b, window=win) == 1
    if p.get("aoi_kind") == "polygon" and str(p["aoi"]).lower().endswith((".geojson", ".json")):
        # polygon AOI: parse the GeoJSON directly (not via the tool / geopandas) and keep cells whose centre is
        # inside any of its polygons
        from rasterio.features import geometry_mask
        # summary.json stores only the file name: look for it in VALIDATE_AOI_DIR (default: the bundled library)
        aoi_dir = Path(os.environ.get("VALIDATE_AOI_DIR", "/app/data/aoi"))
        hits = [Path(p["aoi"])] if Path(p["aoi"]).exists() else sorted(aoi_dir.rglob(Path(p["aoi"]).name))
        check(bool(hits), f"polygon AOI file {p['aoi']} found under {aoi_dir}")
        gj = json.loads(hits[0].read_text(encoding="utf-8"))
        geoms = [f["geometry"] for f in gj.get("features", [gj])]
        valid &= geometry_mask(geoms, out_shape=v.shape, transform=tr, invert=True)
    area = np.broadcast_to(geod_row_areas(tr, v.shape[0]), v.shape)
    thr = summary["threshold"]["value"]
    return {"n": int(valid.sum()), "mean": float(v[valid].mean()),
            "median": float(np.median(v[valid])),
            "suit_area": float(area[valid & (v >= thr)].sum()), "v": v, "valid": valid}


def validate(run_dir):
    run_dir = Path(run_dir)
    print(f"== {run_dir}")
    s = json.loads((run_dir / "summary.json").read_text())
    future = s["parameters"]["scenario"] != "current"
    need = ["suitability_cog.tif", "binary_cog.tif", "summary.json", "summary.csv", "quicklook.png"]
    if future:
        need.append("change_cog.tif")
    for f in need:
        check((run_dir / f).exists() and (run_dir / f).stat().st_size > 0, f"exists: {f}")
    minx, miny, maxx, maxy = s["parameters"]["aoi_bounds"]
    for f in [x for x in need if x.endswith(".tif")]:
        with rasterio.open(run_dir / f) as r:
            res = abs(r.transform.a)
            b = r.bounds
            check(r.crs.to_epsg() == 4326, f"{f}: CRS EPSG:4326")
            # grid origin noise; a polygon's bbox is not on the grid and the tool snaps the window outward to
            # whole cells, so its outputs may extend up to one cell beyond the polygon's bounds
            tol = res if s["parameters"].get("aoi_kind") == "polygon" else 1e-3 * res
            inside = (b.left >= minx - tol and b.right <= maxx + tol and
                      b.bottom >= miny - tol and b.top <= maxy + tol)
            check(inside, f"{f}: bounds {tuple(round(x, 5) for x in b)} inside AOI {(minx, miny, maxx, maxy)}")
            check(r.profile.get("tiled", False) and len(r.overviews(1)) > 0 or r.width < 512,
                  f"{f}: tiled COG with overviews {r.overviews(1)}")
            a = r.read(1, masked=True)
            lo, hi = (0, 100) if f == "suitability_cog.tif" else ((0, 1) if f == "binary_cog.tif" else (0, 3))
            check(a.count() > 0 and a.min() >= lo and a.max() <= hi,
                  f"{f}: values in [{lo},{hi}] (min {a.min()}, max {a.max()}, n {a.count()})")
    st = s["statistics"]
    for k in ("mean", "median", "sd", "suitable_area_km2", "valid_area_km2"):
        check(st[k] is not None and not math.isnan(st[k]), f"stat {k} = {st[k]} not NaN")
    check(0 <= st["mean"] <= 100, "mean on 0-100 scale")
    if future:
        c = s["change"]
        for k in ("gain_area_km2", "loss_area_km2", "stable_area_km2", "pct_change"):
            if k == "pct_change" and c["current_suitable_area_km2"] == 0:
                check(c[k] is None, "pct_change is None when the current suitable area is 0")
                continue
            check(c[k] is not None and not math.isnan(c[k]), f"change {k} = {c[k]} not NaN")
        g, l, st_ = c["gain_area_km2"], c["loss_area_km2"], c["stable_area_km2"]
        check(math.isclose(g + st_, c["future_suitable_area_km2"], rel_tol=1e-9),
              f"gain+stable ({g + st_:.3f}) == future area ({c['future_suitable_area_km2']:.3f})")
        check(math.isclose(l + st_, c["current_suitable_area_km2"], rel_tol=1e-9),
              f"loss+stable ({l + st_:.3f}) == current area ({c['current_suitable_area_km2']:.3f})")
        check(math.isclose(c["future_suitable_area_km2"], st["suitable_area_km2"], rel_tol=1e-6),
              f"future area on common cells ({c['future_suitable_area_km2']:.1f}) == scenario suitable area "
              f"({st['suitable_area_km2']:.1f})")
        check(math.isclose(c["current_suitable_area_km2"], s["statistics_current"]["suitable_area_km2"], rel_tol=1e-6),
              "current area on common cells == current-layer suitable area")
    ind = independent(s)
    check(ind["n"] == st["n_cells"], f"independent n_cells {ind['n']} == {st['n_cells']}")
    check(math.isclose(ind["mean"], st["mean"], rel_tol=1e-9), f"independent mean {ind['mean']:.4f} == {st['mean']:.4f}")
    check(ind["median"] == st["median"], f"independent median {ind['median']} == {st['median']}")
    rel = abs(ind["suit_area"] - st["suitable_area_km2"]) / max(st["suitable_area_km2"], 1e-9)
    check(rel < 1e-6, f"independent suitable area (pyproj Geod polygons) {ind['suit_area']:.3f} km2 vs tool "
                      f"(closed-form ellipsoid) {st['suitable_area_km2']:.3f} km2, rel diff {rel:.2e} < 1e-6")
    # the written COG equals the masked source
    with rasterio.open(run_dir / "suitability_cog.tif") as r:
        out = r.read(1)
    same = np.array_equal(out != 255, ind["valid"]) and np.array_equal(out[ind["valid"]], ind["v"][ind["valid"]])
    check(same, "suitability_cog.tif pixel-identical to masked source window")


if __name__ == "__main__":
    for d in sys.argv[1:]:
        validate(d)
    print(f"\n{len(FAIL)} check(s) failed" if FAIL else "\nALL CHECKS PASSED")
    sys.exit(1 if FAIL else 0)
