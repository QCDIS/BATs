#!/usr/bin/env python3
"""Compare a local mpa_sdm_analysis.R result with the published MPA Europe layers.

For each method present locally, each scenario and each area (bbox), the local
and the published 0-100 suitability grids are read over the same 0.05 deg window
(published files are read with /vsicurl/ from s3://obis-maps). The script reports,
on the cells valid (not 255) in both grids:

- Pearson and Spearman correlation, mean of each grid and mean absolute difference;
- the binary maps at each side's own p10 threshold (thresholds.parquet): suitable
  area of each, Jaccard overlap and Cohen's kappa;
- the same statistics after applying each side's own mask band 4
  (fit_region_max_depth), as mpa_sdm_analysis.py does by default.

Areas are approximate (cell area = (0.05 deg * 111.32 km)^2 * cos(lat)).
Runs in the bmd-bat-sdm-mpaeu image (rasterio, numpy, pandas, pyarrow):

  python compare_r_published.py --local-root /runs/api_natl --taxonid 151324 \
      --scenarios current,ssp245_dec50 --area northsea=-4,51,9,61 --out /runs/compare
"""
import argparse
import io
import json
import os
import sys
import urllib.request

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import from_bounds

PUB = "https://obis-maps.s3.amazonaws.com/sdm/species"
METHODS = {"maxent": "maxent", "rf_classification_ds": "rf", "xgboost": "xgboost", "ensemble": "ensemble", "esm": "esm"}
NODATA = 255
MASK_BAND = 4  # fit_region_max_depth


def paths(root, taxonid, acro, method, scen):
    pre = f"taxonid={taxonid}_model={acro}"
    base = f"{root.rstrip('/')}/taxonid={taxonid}/model={acro}"
    return {
        "pred": f"{base}/predictions/{pre}_method={method}_scen={scen}_cog.tif",
        "mask": f"{base}/predictions/{pre}_what=mask_cog.tif",
        "th": f"{base}/metrics/{pre}_what=thresholds.parquet",
    }


def gdal_path(p):
    return f"/vsicurl/{p}" if p.startswith("http") else p


def exists(p):
    if p.startswith("http"):
        try:
            urllib.request.urlopen(urllib.request.Request(p, method="HEAD"), timeout=60)
            return True
        except Exception:
            return False
    return os.path.exists(p)


def read_window(p, bounds, band=1):
    with rasterio.open(gdal_path(p)) as src:
        w = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
        a = src.read(band, window=w, boundless=True, fill_value=NODATA)
        t = src.window_transform(w)
    return a, t


def thresholds(p):
    if p.startswith("http"):
        data = urllib.request.urlopen(p, timeout=60).read()
        return pd.read_parquet(io.BytesIO(data))
    return pd.read_parquet(p)


def kappa(a, b):
    n = a.size
    if n == 0:
        return float("nan")
    po = np.mean(a == b)
    pe = np.mean(a) * np.mean(b) + (1 - np.mean(a)) * (1 - np.mean(b))
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def stats(loc, pub, area, th_l, th_p):
    ok = (loc != NODATA) & (pub != NODATA)
    out = {"cells": int(ok.sum())}
    if ok.sum() < 3:
        return out
    x = loc[ok].astype(float)
    y = pub[ok].astype(float)
    a = area[ok]
    out.update({
        "pearson": round(float(np.corrcoef(x, y)[0, 1]), 3),
        "spearman": round(float(np.corrcoef(pd.Series(x).rank(), pd.Series(y).rank())[0, 1]), 3),
        "mean_local": round(float(x.mean()), 2),
        "mean_published": round(float(y.mean()), 2),
        "mean_abs_diff": round(float(np.abs(x - y).mean()), 2),
    })
    if th_l is not None and th_p is not None:
        bl = x >= th_l
        bp = y >= th_p
        inter = (bl & bp).sum()
        union = (bl | bp).sum()
        out.update({
            "p10_local": th_l, "p10_published": th_p,
            "suitable_km2_local": round(float(a[bl].sum())),
            "suitable_km2_published": round(float(a[bp].sum())),
            "jaccard": round(float(inter / union), 3) if union else float("nan"),
            "kappa": round(kappa(bl, bp), 3),
        })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--local-root", required=True)
    ap.add_argument("--taxonid", type=int, required=True)
    ap.add_argument("--acro", default="mpaeu")
    ap.add_argument("--published-root", default=PUB)
    ap.add_argument("--scenarios", default="current")
    ap.add_argument("--area", action="append", required=True, help="name=xmin,ymin,xmax,ymax (repeatable)")
    ap.add_argument("--out", default=None, help="folder for compare.csv / compare.json")
    a = ap.parse_args()

    rows = []
    for spec in a.area:
        name, bb = spec.split("=", 1)
        bounds = tuple(float(v) for v in bb.split(","))
        for method, th_name in METHODS.items():
            for scen in a.scenarios.split(","):
                lp = paths(a.local_root, a.taxonid, a.acro, method, scen)
                pp = paths(a.published_root, a.taxonid, a.acro, method, scen)
                if not os.path.exists(lp["pred"]):
                    continue
                if not exists(pp["pred"]):
                    rows.append({"area": name, "method": method, "scenario": scen, "note": "not published"})
                    continue
                loc, tl = read_window(lp["pred"], bounds)
                pub, tp = read_window(pp["pred"], bounds)
                if loc.shape != pub.shape or not np.allclose([tl.c, tl.f], [tp.c, tp.f], atol=1e-6):
                    rows.append({"area": name, "method": method, "scenario": scen,
                                 "note": f"grid mismatch {loc.shape} vs {pub.shape}"})
                    continue
                lat = tl.f + tl.e * (np.arange(loc.shape[0]) + 0.5)
                area = np.repeat(((0.05 * 111.32) ** 2 * np.cos(np.radians(lat)))[:, None], loc.shape[1], axis=1)
                thl = thresholds(lp["th"]).set_index("model")
                thp = thresholds(pp["th"]).set_index("model")
                th_l = round(float(thl.loc[th_name, "p10"]) * 100) if th_name in thl.index else None
                th_p = round(float(thp.loc[th_name, "p10"]) * 100) if th_name in thp.index else None
                for masked in (False, True):
                    L, P = loc.copy(), pub.copy()
                    if masked:
                        ml, _ = read_window(lp["mask"], bounds, MASK_BAND)
                        mp, _ = read_window(pp["mask"], bounds, MASK_BAND)
                        L[ml != 1] = NODATA
                        P[mp != 1] = NODATA
                    r = {"area": name, "method": method, "scenario": scen,
                         "mask": "fit_region_max_depth (own)" if masked else "none"}
                    r.update(stats(L, P, area, th_l, th_p))
                    rows.append(r)
    df = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print(df.to_string(index=False))
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        df.to_csv(os.path.join(a.out, "compare.csv"), index=False)
        with open(os.path.join(a.out, "compare.json"), "w") as f:
            json.dump(rows, f, indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
