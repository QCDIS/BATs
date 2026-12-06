#!/usr/bin/env python3
"""Check scan_aois.py results against official mpa_sdm_analysis.py runs.

Walks <tool_dir>/<aoi_id>/<taxonid>/<scenario>[_<decade>]/summary.json (the layout of the pilot and of
run_tool_batch.py) and compares statistics, statistics_current, change and threshold with the matching row of
<scan_dir>/species/<taxonid>.parquet. Prints a report; exit 0 if all match (rel. tol 1e-9), 1 otherwise.
A tool run whose AOI has no valid cells must have no scan row.

    python verify_scan.py <scan_dir> <tool_dir> [report.csv]
"""
import csv
import json
import math
import os
import sys

import pandas as pd

TOL = 1e-9


def same(a, b):
    if a is None or (isinstance(a, float) and math.isnan(a)):
        return b is None or (isinstance(b, float) and math.isnan(b))
    if b is None or (isinstance(b, float) and math.isnan(b)):
        return False
    return math.isclose(float(a), float(b), rel_tol=TOL, abs_tol=1e-9)


def main(scan_dir, tool_dir, report=None):
    cache, out, n_ok, n_bad = {}, [], 0, 0
    for root, _, files in os.walk(tool_dir):
        if "summary.json" not in files:
            continue
        s = json.load(open(os.path.join(root, "summary.json"), encoding="utf-8"))
        rel = os.path.relpath(root, tool_dir).replace("\\", "/").split("/")
        aoi, tid = rel[-3], int(rel[-2])
        p = s["parameters"]
        if tid not in cache:
            f = os.path.join(scan_dir, "species", f"{tid}.parquet")
            cache[tid] = pd.read_parquet(f) if os.path.exists(f) else None
        df = cache[tid]
        bad = []
        if df is None:
            bad.append("no scan parquet")
        else:
            m = df[(df.aoi_id == aoi) & (df.scenario == p["scenario"]) & (df.model == p["model"])]
            if p["decade"]:
                m = m[m.decade == p["decade"]]
            if m.empty:
                if s["statistics"]["n_cells"] != 0:
                    bad.append("scan row missing")
            else:
                r = m.iloc[0].to_dict()
                checks = [(f"stat_{k}", v) for k, v in s["statistics"].items()]
                checks += [(f"chg_{k}", v) for k, v in (s.get("change") or {}).items()]
                if s.get("statistics_current"):
                    checks.append(("cur_suitable_area_km2", s["statistics_current"]["suitable_area_km2"]))
                checks.append(("threshold_value", s["threshold"]["value"]))
                for col, v in checks:
                    if not same(v, r.get(col)):
                        bad.append(f"{col}: tool={v} scan={r.get(col)}")
                if r["threshold_label"] != s["threshold"]["label"] or r["mask"] != p["mask"]:
                    bad.append("threshold label / mask differ")
        ok = not bad
        n_ok += ok
        n_bad += not ok
        out.append(dict(aoi_id=aoi, taxonid=tid, scenario=p["scenario"], decade=p["decade"], match=ok,
                        detail="; ".join(bad)[:500]))
    if report:
        with open(report, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(out[0]) if out else ["match"])
            w.writeheader()
            w.writerows(out)
    print(f"compared {n_ok + n_bad} tool runs: {n_ok} match, {n_bad} differ")
    for r in [r for r in out if not r["match"]][:10]:
        print("  DIFF", r)
    return 0 if n_bad == 0 and out else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
