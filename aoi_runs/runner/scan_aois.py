#!/usr/bin/env python3
"""Scan every MPA Europe SDM over every bundled AOI: one read per species and layer, statistics for all AOIs.

Why: the literal "every AOI x every species x every scenario" job is 468 x 10,755 x 11 = 55 M runs of
mpa_sdm_analysis.py (weeks of runtime, far more disk than is free). Each run re-reads the same COG window. This
runner reads each species' layer ONCE over the union of all AOI windows and computes the statistics for all 468
AOIs in memory.

Identical results: it imports the BAT's own functions (read_window, aoi_mask, cell_area_km2, load_threshold,
suitability_stats, change_stats). For each AOI it reproduces the tool's window and cell selection exactly (same
outward-snapped window, centre-inside rasterisation, per-row WGS84 cell areas of that window, row-major cell
order). So mean / median / areas / change match the official tool's summary.json. verify_scan.py checks this
against real tool runs.

Runs inside the SDM image (bmd-bat-sdm-mpaeu:1.0.0):

    docker run --rm --name bmd-sdm-aoi-scan --entrypoint python -v <BATs>/aoi_runs:/runs \
        bmd-bat-sdm-mpaeu:1.0.0 /runs/runner/scan_aois.py --workers 12

Output (in --out, default /runs/sdm/scan):
  aoi_index.npz              AOI cell indices + cell areas in the scan window (built once)
  species/<taxonid>.parquet  one row per AOI x scenario with n_cells > 0 (resume: existing files are skipped)
  failures.csv               one row per failed species/scenario: status not_found (tool exit 3) / error (exit 1) / timeout
  scan_progress.log          progress lines
Exit codes: 0 done (failures are recorded, not fatal), 2 invalid input.
"""
from __future__ import annotations

import argparse
import csv
import os
import signal
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, "/app")
import mpa_sdm_analysis as M  # noqa: E402  (the BAT itself, unchanged)

# --------------------------------------------------------------------------
# Settings (CLI flag > environment variable > default)
# --------------------------------------------------------------------------
DEFAULT_OUT = "/runs/sdm/scan"                               # SCAN_OUT
DEFAULT_AOI_CSV = "/app/data/aoi/aois.csv"                   # SCAN_AOI_CSV
DEFAULT_AOI_DIR = "/app/data/aoi"                            # SCAN_AOI_DIR
DEFAULT_SPECIES_CSV = "/app/data/mpaeu_sdm_species.csv"      # SCAN_SPECIES_CSV
DEFAULT_WORKERS = 12                                         # SCAN_WORKERS
DEFAULT_TIMEOUT_S = 900                                      # SCAN_TIMEOUT: per species (all layers)
DEFAULT_MASK = M.DEFAULT_MASK                                # fit_region_max_depth (tool default)
DEFAULT_THRESHOLD = M.DEFAULT_THRESHOLD                      # p10 (tool default)
SINGLE_MODELS = ("maxent", "rf", "xgboost")                  # used, in this order, when no ensemble exists
SCENARIO_LIST = [("current", None)] + [(s, d) for s in M.SCENARIOS[1:] for d in M.DECADES]
PROGRESS_EVERY = 50
TASKS_PER_WORKER_PER_POOL = 30                               # species per worker before its pool is replaced
os.environ.setdefault("GDAL_CACHEMAX", "128")                # MB of GDAL block cache per worker
FAIL_FIELDS = ["taxonid", "model", "scenario", "decade", "status", "exit_code", "message", "utc"]

_IDX = None  # per-process AOI index (loaded by the pool initializer)


class Timeout(Exception):
    pass


def pick_model(methods: str):
    """Ensemble when published (what the map platform shows), else the first single algorithm; ESM-only -> None."""
    ms = [m for m in (methods or "").split(";") if m]
    if "ensemble" in ms:
        return "ensemble"
    for m in SINGLE_MODELS:
        if m in ms:
            return m
    return None


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# --------------------------------------------------------------------------
# AOI index: the tool's window + cell selection for every AOI, mapped into one scan window
# --------------------------------------------------------------------------
def tool_window(src, bounds):
    """Same outward snapping as mpa_sdm_analysis.read_window (kept in sync with that function)."""
    import math
    from rasterio.windows import Window, from_bounds
    b = src.bounds
    minx, miny = max(bounds[0], b.left), max(bounds[1], b.bottom)
    maxx, maxy = min(bounds[2], b.right), min(bounds[3], b.top)
    fw = from_bounds(minx, miny, maxx, maxy, transform=src.transform)
    eps = M.WINDOW_SNAP_EPS_CELLS
    c0 = max(0, math.floor(fw.col_off + eps))
    r0 = max(0, math.floor(fw.row_off + eps))
    c1 = min(src.width, math.ceil(fw.col_off + fw.width - eps))
    r1 = min(src.height, math.ceil(fw.row_off + fw.height - eps))
    return Window(c0, r0, c1 - c0, r1 - r0)


def build_index(ref_tif, aoi_rows, aoi_dir, path):
    """For each AOI: flat indices into the scan window (row-major as in the tool) and per-cell areas."""
    import rasterio
    with rasterio.open(ref_tif) as src:
        wins = {}
        for r in aoi_rows:
            aoi = M.resolve_aoi(os.path.join(aoi_dir, r["file"]))
            wins[r["aoi_id"]] = (aoi, tool_window(src, aoi.bounds))
        R0 = min(int(w.row_off) for _, w in wins.values())
        C0 = min(int(w.col_off) for _, w in wins.values())
        R1 = max(int(w.row_off + w.height) for _, w in wins.values())
        C1 = max(int(w.col_off + w.width) for _, w in wins.values())
        scan_win = rasterio.windows.Window(C0, R0, C1 - C0, R1 - R0)
        scan_tr = src.window_transform(scan_win)
        ids, idx, area, offs = [], [], [], [0]
        for aid, (aoi, w) in wins.items():
            tr = src.window_transform(w)
            h, wd = int(w.height), int(w.width)
            keep = M.aoi_mask(aoi, tr, (h, wd))
            rr, cc = np.nonzero(keep)                      # row-major, as values[valid] in the tool
            area_row = M.cell_area_km2(tr, h)[:, 0]
            idx.append(((rr + int(w.row_off) - R0) * scan_win.width + (cc + int(w.col_off) - C0)).astype(np.int64))
            area.append(area_row[rr])
            ids.append(aid)
            offs.append(offs[-1] + rr.size)
    bounds = rasterio.windows.bounds(scan_win, src.transform)
    np.savez(path, ids=np.array(ids), idx=np.concatenate(idx), area=np.concatenate(area), offs=np.array(offs),
             scan_bounds=np.array(bounds), scan_shape=np.array([scan_win.height, scan_win.width]),
             scan_transform=np.array(tuple(scan_tr)[:6]))
    return path


def _init(index_path):
    global _IDX
    M.configure_gdal_env()
    z = np.load(index_path)
    _IDX = {k: z[k] for k in z.files}
    _IDX["ids"] = [str(x) for x in _IDX["ids"]]


def _alarm(signum, frame):
    raise Timeout("species timeout")


def classify(exc):
    """Map an exception to the tool's exit codes: 3 = not found (404/403), 2 = invalid input, 1 = other."""
    msg = str(exc)
    if isinstance(exc, M.NotFoundError) or any(s in msg for s in ("404", "403", "does not exist", "No such file")):
        return "not_found", 3
    if isinstance(exc, M.InputError):
        return "invalid_input", 2
    if isinstance(exc, Timeout):
        return "timeout", 124
    return "error", 1


def read_flat(url, bounds, shape, band_name=None):
    a, _, prof = M.read_window(M.gdal_path(url), tuple(bounds), band_name=band_name)
    if a.shape != tuple(shape):
        raise RuntimeError(f"window shape {a.shape} != scan shape {tuple(shape)}")
    return np.asarray(a.data).ravel(), np.ma.getmaskarray(a).ravel(), prof


def scan_species(sp, base_url, mask_name, threshold, timeout):
    """All AOIs x all scenarios for one species. Returns (rows, failures, seconds)."""
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(int(timeout))
    t0 = time.time()
    tid, model = int(sp["taxonid"]), sp["model"]
    utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows, fails = [], []
    bounds, shape = _IDX["scan_bounds"], _IDX["scan_shape"]
    ids, idx, area, offs = _IDX["ids"], _IDX["idx"], _IDX["area"], _IDX["offs"]
    try:
        urls_c = M.build_urls(base_url, tid, model, "current", "dec50")
        thr, thr_label = M.load_threshold(SimpleNamespace(threshold=threshold, model=model), urls_c, M.SUITABILITY_MAX)
        if mask_name != "none":
            mv, mm, _ = read_flat(urls_c["mask"], bounds, shape, band_name=mask_name)
            keep = (np.where(mm, 0, mv) == M.MASK_INSIDE)
        else:
            keep = np.ones(int(shape[0]) * int(shape[1]), bool)
        cur = None
        cur_stats = {}
        for scen, dec in SCENARIO_LIST:
            urls = M.build_urls(base_url, tid, model, scen, dec or "dec50")
            try:
                v, nd, prof = read_flat(urls["prediction"], bounds, shape)
            except Exception as e:  # noqa: BLE001 - recorded, other scenarios continue
                st, code = classify(e)
                fails.append(dict(taxonid=tid, model=model, scenario=scen, decade=dec, status=st, exit_code=code,
                                  message=str(e)[:300], utc=utc))
                continue
            if prof["dtype"] != "uint8":
                raise RuntimeError(f"unexpected dtype {prof['dtype']}")
            valid = ~nd & keep
            if scen == "current":
                cur = (v, valid)
            for k, aid in enumerate(ids):
                sl = slice(offs[k], offs[k + 1])
                ii = idx[sl]
                ar = area[sl]
                vals = np.ma.array(v[ii], mask=~valid[ii])
                s = M.suitability_stats(vals, ar, thr)
                if scen == "current":
                    cur_stats[aid] = s
                row = dict(aoi_id=aid, taxonid=tid, model=model, method_token=M.MODELS[model][0], scenario=scen,
                           decade=dec, mask=mask_name, threshold=threshold, threshold_label=thr_label,
                           threshold_value=thr, **{f"stat_{a}": b for a, b in s.items()})
                if scen != "current":
                    if cur is None:
                        if s["n_cells"] == 0:
                            continue
                        rows.append(row)
                        continue
                    cvals = np.ma.array(cur[0][ii], mask=~cur[1][ii])
                    if s["n_cells"] == 0 and not cvals.count():
                        continue
                    cs, _ = M.change_stats(cvals, vals, ar, thr)
                    row.update({f"chg_{a}": b for a, b in cs.items()})
                    row["cur_suitable_area_km2"] = cur_stats[aid]["suitable_area_km2"]
                elif s["n_cells"] == 0:
                    continue
                rows.append(row)
    except Exception as e:  # noqa: BLE001
        st, code = classify(e)
        fails.append(dict(taxonid=tid, model=model, scenario="*", decade=None, status=st, exit_code=code,
                          message=str(e)[:300], utc=utc))
        rows = None  # species incomplete -> no parquet, retried on the next start
    finally:
        signal.alarm(0)
    return tid, rows, fails, time.time() - t0


def main(argv=None):
    e = os.environ.get
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--out", default=e("SCAN_OUT", DEFAULT_OUT))
    p.add_argument("--aoi-csv", default=e("SCAN_AOI_CSV", DEFAULT_AOI_CSV))
    p.add_argument("--aoi-dir", default=e("SCAN_AOI_DIR", DEFAULT_AOI_DIR))
    p.add_argument("--species-csv", default=e("SCAN_SPECIES_CSV", DEFAULT_SPECIES_CSV))
    p.add_argument("--workers", type=int, default=int(e("SCAN_WORKERS", DEFAULT_WORKERS)))
    p.add_argument("--timeout", type=int, default=int(e("SCAN_TIMEOUT", DEFAULT_TIMEOUT_S)))
    p.add_argument("--mask", default=e("SCAN_MASK", DEFAULT_MASK), choices=M.MASKS)
    p.add_argument("--threshold", default=e("SCAN_THRESHOLD", DEFAULT_THRESHOLD))
    p.add_argument("--taxa", default=e("SCAN_TAXA", ""), help="comma list of AphiaIDs (default: all readable)")
    p.add_argument("--limit", type=int, default=int(e("SCAN_LIMIT", "0")))
    p.add_argument("--base-url", default=e("MPA_BASE_URL", M.DEFAULT_BASE_URL))
    a = p.parse_args(argv)
    M.configure_gdal_env()
    os.makedirs(os.path.join(a.out, "species"), exist_ok=True)
    log = open(os.path.join(a.out, "scan_progress.log"), "a", encoding="utf-8")

    def say(msg):
        line = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {msg}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    species = read_csv(a.species_csv)
    for s in species:
        s["model"] = pick_model(s["methods"])
    readable = [s for s in species if s["model"]]
    if a.taxa:
        want = {t.strip() for t in a.taxa.split(",") if t.strip()}
        readable = [s for s in readable if s["taxonid"] in want]
    # EU-protected species first (the per-run tool stage B needs them), then by AphiaID
    readable.sort(key=lambda s: (s["eu_protected"] != "True", int(s["taxonid"])))
    if a.limit:
        readable = readable[: a.limit]

    index_path = os.path.join(a.out, "aoi_index.npz")
    if not os.path.exists(index_path):
        aois = read_csv(a.aoi_csv)
        ref = readable[0]
        ref_url = M.build_urls(a.base_url, int(ref["taxonid"]), ref["model"], "current", "dec50")["prediction"]
        say(f"building AOI index for {len(aois)} AOIs (reference grid {ref_url})")
        build_index(M.gdal_path(ref_url), aois, a.aoi_dir, index_path)
    z = np.load(index_path)
    say(f"AOI index: {len(z['ids'])} AOIs, {z['idx'].size} cells, scan window {tuple(z['scan_shape'])} "
        f"bounds {tuple(np.round(z['scan_bounds'], 4))}")

    done = {f[:-8] for f in os.listdir(os.path.join(a.out, "species")) if f.endswith(".parquet")}
    todo = [s for s in readable if s["taxonid"] not in done]
    say(f"species: {len(readable)} selected, {len(readable) - len(todo)} already done, {len(todo)} to run; "
        f"workers={a.workers} mask={a.mask} threshold={a.threshold}")
    fail_path = os.path.join(a.out, "failures.csv")
    new_fail = not os.path.exists(fail_path)
    ff = open(fail_path, "a", newline="", encoding="utf-8")
    fw = csv.DictWriter(ff, fieldnames=FAIL_FIELDS)
    if new_fail:
        fw.writeheader()

    import pandas as pd
    t0, n, nrows, nfail_sp = time.time(), 0, 0, 0
    chunk = a.workers * TASKS_PER_WORKER_PER_POOL
    for c0 in range(0, len(todo), chunk):
      # a fresh pool per chunk bounds the memory growth of GDAL/curl caches in long-lived workers
      # (max_tasks_per_child deadlocked on Python 3.12)
      with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(index_path,)) as ex:
        futs = {ex.submit(scan_species, s, a.base_url, a.mask, a.threshold, a.timeout): s for s in todo[c0:c0 + chunk]}
        for f in as_completed(futs):
            s = futs[f]
            try:
                tid, rows, fails, sec = f.result()
            except Exception as exc:  # noqa: BLE001 - worker crash
                tid, rows, sec = int(s["taxonid"]), None, 0.0
                fails = [dict(taxonid=tid, model=s["model"], scenario="*", decade=None, status="error",
                              exit_code=1, message=f"worker crashed: {exc}"[:300],
                              utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))]
            for r in fails:
                fw.writerow(r)
            ff.flush()
            if rows is not None:
                df = pd.DataFrame(rows)
                if not df.empty:
                    df.insert(2, "scientific_name", s["scientificName"])
                    df.insert(3, "eu_protected", s["eu_protected"] == "True")
                tmp = os.path.join(a.out, "species", f"{tid}.parquet.tmp")
                df.to_parquet(tmp, index=False)
                os.replace(tmp, os.path.join(a.out, "species", f"{tid}.parquet"))
                nrows += len(df)
            else:
                nfail_sp += 1
            n += 1
            if n % PROGRESS_EVERY == 0 or n == len(todo):
                el = time.time() - t0
                eta = el / n * (len(todo) - n)
                say(f"{n}/{len(todo)} species ({nfail_sp} incomplete), {nrows} rows, {el/60:.1f} min, "
                    f"ETA {eta/3600:.2f} h (last {tid}: {sec:.1f}s)")
    say("scan finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
