#!/usr/bin/env python3
"""Stage B: official per-run SDM outputs (summary.json) for EU-protected species present in selected AOIs.

Runs inside the SDM image. For each AOI of the selected types (default: natura2000, msfd_region, msfd_subregion)
and each EU-protected species, it runs the unchanged mpa_sdm_ssp_analysis.py when the species has suitable area
under current conditions in that AOI. Presence comes from the stage-A scan tables (scan/species/<taxonid>.parquet).
That gives current + 5 SSPs x 2 periods = 11 runs, each with its own summary.json / summary.csv. The tool always
writes COGs; they are deleted after each run unless --keep-cogs is given (disk).

The model per species comes from the scan row: the ensemble when published, else maxent / rf / xgboost.
Resumable: an (AOI, species) pair whose ssp_summary.json exists is skipped.
Per-pair timeout. Exit codes 2/3 (invalid / not published) are recorded in runs.csv, not fatal.

Layout: <out>/<aoi_id>/<taxonid>/{ssp_summary.json, ssp_summary.csv, <scenario>[_<decade>]/summary.json, ...}

    docker run -d --name bmd-sdm-aoi-tool --entrypoint python -v <BATs>/aoi_runs:/runs \
        bmd-bat-sdm-mpaeu:1.0.0 /runs/runner/run_tool_batch.py --workers 8
"""
import argparse
import csv
import glob
import os
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

import pandas as pd

TOOL = "/app/mpa_sdm_ssp_analysis.py"
AOI_CSV = "/app/data/aoi/aois.csv"
AOI_DIR = "/app/data/aoi"
SPECIES_CSV = "/app/data/mpaeu_sdm_species.csv"
FIELDS = ["aoi_id", "taxonid", "model", "exit_code", "status", "n_ok", "n_not_found", "n_error", "seconds",
          "message", "utc"]


def main():
    e = os.environ.get
    p = argparse.ArgumentParser()
    p.add_argument("--scan", default=e("TB_SCAN", "/runs/sdm/scan"))
    p.add_argument("--out", default=e("TB_OUT", "/runs/sdm/tool_runs"))
    p.add_argument("--types", default=e("TB_TYPES", "natura2000,msfd_region,msfd_subregion"))
    p.add_argument("--workers", type=int, default=int(e("TB_WORKERS", "8")))
    p.add_argument("--timeout", type=int, default=int(e("TB_TIMEOUT", "1800")))
    p.add_argument("--mask", default=e("TB_MASK", "fit_region_max_depth"))
    p.add_argument("--threshold", default=e("TB_THRESHOLD", "p10"))
    p.add_argument("--keep-cogs", action="store_true")
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--plan-only", action="store_true", help="print the number of pairs and exit")
    a = p.parse_args()

    aois = {r["aoi_id"]: r for r in csv.DictReader(open(AOI_CSV, encoding="utf-8"))
            if r["type"] in set(a.types.split(","))}
    prot = [r["taxonid"] for r in csv.DictReader(open(SPECIES_CSV, encoding="utf-8")) if r["eu_protected"] == "True"]
    jobs, missing = [], []
    for tid in prot:
        f = os.path.join(a.scan, "species", f"{tid}.parquet")
        if not os.path.exists(f):
            missing.append(tid)
            continue
        df = pd.read_parquet(f)
        if df.empty:
            continue
        cur = df[(df.scenario == "current") & df.aoi_id.isin(aois) & (df.stat_suitable_area_km2 > 0)]
        jobs += [(aid, int(tid), m) for aid, m in zip(cur.aoi_id, cur.model)]
    jobs.sort()
    print(f"{len(aois)} AOIs, {len(prot)} protected taxa ({len(missing)} without scan result: "
          f"ESM-only or not scanned yet), {len(jobs)} (AOI, species) pairs = {len(jobs) * 11} runs", flush=True)
    if a.plan_only:
        return
    os.makedirs(a.out, exist_ok=True)
    def needs_run(j):
        """No ssp_summary.json yet, or a run in it failed with an error (transient network faults are retried)."""
        d = os.path.join(a.out, j[0], str(j[1]))
        if not os.path.exists(os.path.join(d, "ssp_summary.json")):
            return True
        with open(os.path.join(d, "ssp_summary.csv"), encoding="utf-8") as fh:
            return any(r.get("status") == "error" for r in csv.DictReader(fh))

    todo = [j for j in jobs if needs_run(j)]
    print(f"{len(jobs) - len(todo)} done, {len(todo)} to run, workers={a.workers}", flush=True)
    if a.limit:
        todo = todo[: a.limit]
    runs_csv = os.path.join(a.out, "runs.csv")
    new = not os.path.exists(runs_csv)
    fh = open(runs_csv, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    if new:
        w.writeheader()
    lock = threading.Lock()

    def go(j):
        aid, tid, model = j
        out = os.path.join(a.out, aid, str(tid))
        cmd = ["python", TOOL, "--taxonid", str(tid), "--model", model, "--aoi", os.path.join(AOI_DIR, aois[aid]["file"]),
               "--mask", a.mask, "--threshold", a.threshold, "--png", "false", "--output-dir", out,
               "--log-level", "WARNING"]
        if not a.keep_cogs:
            cmd += ["--binary", "false"]
        t0 = time.time()
        try:
            pr = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout)
            code, msg = pr.returncode, (pr.stderr.strip().splitlines() or [""])[-1]
        except subprocess.TimeoutExpired:
            code, msg = 124, f"timeout after {a.timeout}s"
        if not a.keep_cogs:
            for f in glob.glob(os.path.join(out, "*", "*.tif")):
                os.remove(f)
        n = {"ok": 0, "not_found": 0, "error": 0}
        sc = os.path.join(out, "ssp_summary.csv")
        if os.path.exists(sc):
            for r in csv.DictReader(open(sc, encoding="utf-8")):
                n[r.get("status", "error") if r.get("status") in n else "error"] += 1
        st = {0: "ok", 2: "invalid_input", 3: "not_found", 124: "timeout"}.get(code, "error")
        rec = dict(aoi_id=aid, taxonid=tid, model=model, exit_code=code, status=st, n_ok=n["ok"],
                   n_not_found=n["not_found"], n_error=n["error"], seconds=round(time.time() - t0, 1),
                   message="" if code == 0 else msg[:300], utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        with lock:
            w.writerow(rec)
            fh.flush()
        return rec

    t0, k = time.time(), 0
    with ThreadPoolExecutor(a.workers) as ex:
        for f in as_completed([ex.submit(go, j) for j in todo]):
            rec = f.result()
            k += 1
            if k % 100 == 0 or k == len(todo) or rec["exit_code"] != 0:
                el = time.time() - t0
                print(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {k}/{len(todo)} "
                      f"{el/60:.1f} min ETA {el/k*(len(todo)-k)/3600:.1f} h | {rec['aoi_id']} {rec['taxonid']} "
                      f"{rec['status']} {rec['message'][:100]}", flush=True)
    print("tool batch finished", flush=True)


if __name__ == "__main__":
    main()
