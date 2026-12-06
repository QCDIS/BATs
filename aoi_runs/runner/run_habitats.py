#!/usr/bin/env python3
"""Run BAT-marine_habitat_diversity for a set of bundled AOIs (default: the 356 Natura 2000 sites).

Runs inside the habitat image (bmd-bat-marine-habitat-diversity:1.0.0) and calls the unchanged tool once per AOI.
Resumable: an AOI whose summary.json exists is skipped. Each run has a timeout. Failures are logged in runs.csv
with their exit code (3 = no sea cells / service 404, 1 = service error after retries) and do not stop the batch.
The cell size follows the AOI area so that the grid stays below --max-cells. The BPI radii scale with it, as the
tool's README advises for large AOIs.
To save disk, the large float rasters (terrain, environment, moving-window diversity) are deleted after each run.
summary.json, summary.csv, classes.csv, quicklook.png and the class COGs are kept.

    docker run -d --name bmd-hab-aoi --entrypoint python -v <BATs>/aoi_runs:/runs \
      -v <BATs>/src/BAT-SDM_MPAEU/data/aoi:/aoi:ro bmd-bat-marine-habitat-diversity:1.0.0 \
      /runs/runner/run_habitats.py --types natura2000 --workers 3
"""
import argparse
import csv
import os
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

TOOL = "/app/habitat_diversity_analysis.py"
AOI_DIR = "/aoi"
OUT = "/runs/habitats"
# (max AOI area km2, extra CLI arguments): first matching row wins
RESOLUTION_RULES = [
    (5000, []),                                                                   # tool default: 200 m
    (30000, ["--resolution", "500", "--bpi-fine", "500,2500", "--bpi-broad", "2500,12500"]),
    (150000, ["--resolution", "1000", "--bpi-fine", "1000,5000", "--bpi-broad", "5000,25000", "--timeout", "300"]),
    (600000, ["--resolution", "2000", "--bpi-fine", "2000,10000", "--bpi-broad", "10000,50000", "--timeout", "300"]),
    (float("inf"), ["--resolution", "5000", "--bpi-fine", "5000,25000", "--bpi-broad", "25000,125000", "--timeout", "300"]),
]
SERVICE_RETRIES = 2          # extra attempts of a whole run after exit 1 (EMODnet/Bio-ORACLE 502s, broken reads)
SERVICE_RETRY_WAIT_S = 300   # wait before such a retry (services recover)
DELETE_AFTER = ("terrain_cog.tif", "environment_cog.tif")   # plus diversity_*_cog.tif
TIMEOUT_S = 4 * 3600
FIELDS = ["aoi_id", "type", "area_km2", "args", "exit_code", "status", "seconds", "message", "utc"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--types", default=os.environ.get("HAB_TYPES", "natura2000"), help="comma list of aois.csv types, or all")
    p.add_argument("--workers", type=int, default=int(os.environ.get("HAB_WORKERS", "3")))
    p.add_argument("--only", default="", help="comma list of aoi_ids")
    p.add_argument("--out", default=OUT)
    a = p.parse_args()
    rows = list(csv.DictReader(open(os.path.join(AOI_DIR, "aois.csv"), encoding="utf-8")))
    if a.types != "all":
        t = set(a.types.split(","))
        rows = [r for r in rows if r["type"] in t]
    if a.only:
        o = set(a.only.split(","))
        rows = [r for r in rows if r["aoi_id"] in o]
    os.makedirs(a.out, exist_ok=True)
    todo = [r for r in rows if not os.path.exists(os.path.join(a.out, r["aoi_id"], "summary.json"))]
    todo.sort(key=lambda r: float(r["area_km2"]))
    print(f"{len(rows)} AOIs, {len(rows) - len(todo)} done, {len(todo)} to run", flush=True)
    runs_csv = os.path.join(a.out, "runs.csv")
    new = not os.path.exists(runs_csv)
    fh = open(runs_csv, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    if new:
        w.writeheader()
    lock = threading.Lock()

    def go(r):
        area = float(r["area_km2"])
        rule = next(i for i, (lim, _) in enumerate(RESOLUTION_RULES) if area <= lim)
        out = os.path.join(a.out, r["aoi_id"])
        os.makedirs(out, exist_ok=True)
        t0 = time.time()
        retries = 0
        while True:
            extra = RESOLUTION_RULES[rule][1]
            cmd = ["python", TOOL, "--aoi", os.path.join(AOI_DIR, r["file"]), "--output-dir", out,
                   "--log-level", "WARNING", *extra]
            try:
                pr = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT_S)
                code, err = pr.returncode, (pr.stderr.strip().splitlines() or [""])[-1]
                with open(os.path.join(out, "run.log"), "w", encoding="utf-8") as lf:
                    lf.write(pr.stderr)
            except subprocess.TimeoutExpired:
                code, err = 124, f"timeout after {TIMEOUT_S}s"
            # elongated AOIs can exceed --max-cells through their bbox: retry with the next coarser rule
            if code == 2 and "max-cells" in err and rule + 1 < len(RESOLUTION_RULES):
                rule += 1
                continue
            if code in (1, 124) and retries < SERVICE_RETRIES:
                retries += 1
                time.sleep(SERVICE_RETRY_WAIT_S)
                continue
            break
        for f in os.listdir(out):
            if f in DELETE_AFTER or (f.startswith("diversity_") and f.endswith("_cog.tif")) or f.endswith(".aux.xml"):
                os.remove(os.path.join(out, f))
        st = {0: "ok", 2: "invalid_input", 3: "not_found", 124: "timeout"}.get(code, "error")
        rec = dict(aoi_id=r["aoi_id"], type=r["type"], area_km2=area, args=" ".join(extra) + (f" (retries {retries})" if retries else ""), exit_code=code,
                   status=st, seconds=round(time.time() - t0, 1), message=err[:300],
                   utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        with lock:
            w.writerow(rec)
            fh.flush()
        return rec

    n = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for f in as_completed([ex.submit(go, r) for r in todo]):
            rec = f.result()
            n += 1
            print(f"{n}/{len(todo)} {rec['aoi_id']} {rec['status']} {rec['seconds']}s {rec['message'][:120]}", flush=True)
    print("habitats finished", flush=True)


if __name__ == "__main__":
    main()
