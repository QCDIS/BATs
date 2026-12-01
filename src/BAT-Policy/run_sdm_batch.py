#!/usr/bin/env python3
"""Batch-run BAT-SDM_MPAEU over the EU protected species list for a set of AOIs.

Why: a policy question is about *all* protected species in an area, not one. This script turns the protected list
(BAT-eu_protected_marine_lists) into thousands of single-species SDM runs, one per (taxon, AOI, scenario), whose
outputs policy_aggregator.py then combines.

How: it runs *inside* the SDM image (bmd-bat-sdm-mpaeu:1.0.0), which already has the tool and its dependencies; this
script itself needs only the Python standard library. It does not change the SDM BAT: it calls
`python /app/mpa_sdm_analysis.py` once per run with a thread pool. It resumes where a previous batch stopped (a run
with summary.json and binary_cog.tif is skipped) and writes two manifests: `runs.csv` (one row per run, exit code,
runtime) and `not_modelled.csv` (selected taxa that have no model the SDM BAT can read).

    docker run --rm --name bmd-bat-policy-sdm-batch --entrypoint python \
      -v <BAT-Policy>:/policy -v <BAT-eu_protected_marine_lists>:/lists:ro \
      -v <BAT-SDM_MPAEU>/data:/sdmdata:ro -v <out>:/output \
      bmd-bat-sdm-mpaeu:1.0.0 /policy/run_sdm_batch.py \
      --plan NL2008001:full,REF_NORTHSEA:current --workers 12

--plan lists AOI_ID:SET pairs. SET is a scenario set (see SCENARIO_SETS): `current`, `compare` (current + SSP2-4.5
and SSP5-8.5 for 2030-2050) or `full` (current + 5 SSPs x 2 periods = 11 layers). Typically a site gets `full` and its
reference region `current` (only needed for "% of regional habitat").

Output layout: <out>/<aoi_id>/<taxonid>/<scenario>[_<decade>]/{summary.json, *.tif}
Every option has a POL_* environment variable (CLI flag wins), so the script runs as an Argo step.
Exit codes: 0 all runs ok (or skipped as not modelled), 1 some runs failed, 2 invalid input, 3 input file missing.
"""
from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

SSPS = ["ssp126", "ssp245", "ssp370", "ssp460", "ssp585"]
# Scenario sets: lists of (scenario, decade) passed to mpa_sdm_analysis.py. decade None = the current baseline
# (2000-2020); dec50 = 2030-2050; dec100 = 2080-2100.
SCENARIO_SETS = {
    "current": [("current", None)],
    "compare": [("current", None), ("ssp245", "dec50"), ("ssp585", "dec50")],
    "full": [("current", None)] + [(s, d) for s in SSPS for d in ("dec50", "dec100")],
}
# --instruments keyword -> column of eu_protected_marine_species.csv that marks a taxon as listed there.
# bd_annex_i and ospar are booleans; the others hold the annex / category text (empty = not listed).
INSTRUMENT_COLUMNS = {"hd": "hd_annex", "bd": "bd_annex_i", "ospar": "ospar", "barcelona": "barcelona_annex",
                      "helcom": "helcom_category", "eu1241": "other_lists"}


class InputError(Exception):
    """Invalid parameter or input content (exit code 2)."""


def env(name, default):
    return os.environ.get(name, default)


def truthy(v: str) -> bool:
    """CSV booleans are written as True/False; accept the usual spellings."""
    return str(v).strip().lower() in {"1", "true", "yes", "on"}


def read_csv(path):
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def pick_model(methods: str, has_ensemble: str) -> str | None:
    """Which SDM algorithm to read for a taxon.

    `methods` comes from mpaeu_sdm_species.csv (e.g. "ensemble;maxent;rf;xgboost"). The ensemble is preferred when
    MPA Europe published one (it is what their map platform shows); otherwise the first single algorithm. Rare taxa
    modelled only with ESM (ensemble of small models) return None: the SDM BAT cannot read those files."""
    ms = [m for m in (methods or "").split(";") if m]
    if truthy(has_ensemble) or "ensemble" in ms:
        return "ensemble"
    for m in ("maxent", "rf", "xgboost"):
        if m in ms:
            return m
    return None


def select_species(rows, instruments: list[str]):
    """Protected taxa that have an MPA Europe SDM, optionally only those listed under one of `instruments`."""
    out = []
    for r in rows:
        if not truthy(r.get("has_mpaeu_sdm", "")):
            continue
        if instruments:
            ok = False
            for ins in instruments:
                v = r.get(INSTRUMENT_COLUMNS[ins], "")
                ok |= truthy(v) if ins in ("bd", "ospar") else bool(v.strip())
            if not ok:
                continue
        out.append(r)
    return out


def parse_plan(spec: str):
    """"NL2008001:full,REF_NORTHSEA:current" -> [("NL2008001", "full"), ("REF_NORTHSEA", "current")]."""
    plan = []
    for item in [s for s in spec.split(",") if s.strip()]:
        if ":" not in item:
            raise InputError(f"plan item '{item}' must be AOI_ID:SET (SET in {sorted(SCENARIO_SETS)})")
        aid, sset = item.split(":", 1)
        if sset not in SCENARIO_SETS:
            raise InputError(f"unknown scenario set '{sset}' (allowed {sorted(SCENARIO_SETS)})")
        plan.append((aid.strip(), sset))
    if not plan:
        raise InputError("empty --plan")
    return plan


def main(argv=None) -> int:
    # ---- parameters (defaults are the mount points used in the docker run example above)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", default=env("POL_PLAN", ""), help="AOI_ID:SET,... (SET = current|compare|full)")
    ap.add_argument("--aoi-dir", default=env("POL_AOI_DIR", "/policy/aoi"))
    ap.add_argument("--species-csv", default=env("POL_SPECIES_CSV", "/lists/eu_protected_marine_species.csv"))
    ap.add_argument("--sdm-species-csv", default=env("POL_SDM_SPECIES_CSV", "/sdmdata/mpaeu_sdm_species.csv"))
    ap.add_argument("--instruments", default=env("POL_INSTRUMENTS", ""),
                    help=f"comma list of {sorted(INSTRUMENT_COLUMNS)}; empty = all protected taxa with an SDM")
    ap.add_argument("--taxa", default=env("POL_TAXA", ""), help="comma list of mpaeu_taxonid (overrides selection)")
    ap.add_argument("--limit", type=int, default=int(env("POL_LIMIT", "0")))
    ap.add_argument("--workers", type=int, default=int(env("POL_WORKERS", "8")))
    ap.add_argument("--threshold", default=env("POL_THRESHOLD", "p10"))
    ap.add_argument("--sdm-script", default=env("POL_SDM_SCRIPT", "/app/mpa_sdm_analysis.py"))
    ap.add_argument("--output-dir", default=env("POL_OUTPUT_DIR", "/output"))
    ap.add_argument("--timeout", type=int, default=int(env("POL_RUN_TIMEOUT", "600")))
    a = ap.parse_args(argv)

    # ---- validate everything before starting thousands of runs
    try:
        plan = parse_plan(a.plan)
        instruments = [s.strip() for s in a.instruments.split(",") if s.strip()]
        bad = [i for i in instruments if i not in INSTRUMENT_COLUMNS]
        if bad:
            raise InputError(f"unknown instrument(s) {bad}; allowed {sorted(INSTRUMENT_COLUMNS)}")
        if a.workers < 1:
            raise InputError("--workers must be >= 1")
        aois = {r["aoi_id"]: r for r in read_csv(os.path.join(a.aoi_dir, "aois.csv"))}
        for aid, _ in plan:
            if aid not in aois:
                raise InputError(f"AOI '{aid}' not in {a.aoi_dir}/aois.csv")
        prot = read_csv(a.species_csv)                                  # EU protected list
        sdm = {r["taxonid"]: r for r in read_csv(a.sdm_species_csv)}    # what MPA Europe published per taxon
    except InputError as e:
        print(f"ERROR invalid input: {e}", file=sys.stderr)
        return 2
    except FileNotFoundError as e:
        print(f"ERROR not found: {e}", file=sys.stderr)
        return 3

    # ---- which taxa: all protected taxa with an SDM, filtered by instrument; --taxa overrides; --limit for tests
    sel = select_species(prot, instruments)
    if a.taxa:
        want = {t.strip() for t in a.taxa.split(",")}
        sel = [r for r in prot if (r.get("mpaeu_taxonid") or r["aphiaid"]) in want]
    if a.limit:
        sel = sel[: a.limit]

    # ---- build the job list: one job = one call of mpa_sdm_analysis.py
    jobs, skipped = [], []
    for r in sel:
        # mpaeu_taxonid is the id the model is published under on S3; it differs from the accepted AphiaID for a
        # few taxa (see the protected lists README), so it must be used for the SDM BAT.
        tid = (r.get("mpaeu_taxonid") or r["aphiaid"]).strip()
        meta = sdm.get(tid)
        model = pick_model(meta["methods"], meta["has_ensemble"]) if meta else None
        if model is None:
            skipped.append((tid, r["scientific_name"], "esm_only" if meta else "not_in_sdm_list"))
            continue
        for aid, sset in plan:
            row = aois[aid]
            # rectangles are passed to the SDM BAT as a bbox string, sites as their GeoJSON polygon file
            aoi_arg = row["bbox"] if row["kind"].endswith("bbox") else os.path.join(a.aoi_dir, row["file"])
            for scen, dec in SCENARIO_SETS[sset]:
                tag = scen if dec is None else f"{scen}_{dec}"
                out = os.path.join(a.output_dir, aid, tid, tag)
                jobs.append(dict(taxonid=tid, name=r["scientific_name"], model=model, aoi_id=aid, aoi=aoi_arg,
                                 scenario=scen, decade=dec or "", out=out))

    os.makedirs(a.output_dir, exist_ok=True)
    print(f"{len(sel)} taxa selected, {len(skipped)} without a readable model, {len(jobs)} runs planned, "
          f"{a.workers} workers", file=sys.stderr, flush=True)

    lock = threading.Lock()                    # protects the counters and results list shared by the threads
    done = {"n": 0, "fail": 0, "skip": 0}
    t0 = time.time()

    def run(j):
        """Run one SDM analysis in a subprocess; returns (job, status, exit code, seconds, last stderr line)."""
        # resume: a run is done when its summary and binary map exist (the rasters are not kept in Git, so a
        # checkout with only summary.json files re-creates them)
        if os.path.exists(os.path.join(j["out"], "summary.json")) and (
                a.threshold == "none" or os.path.exists(os.path.join(j["out"], "binary_cog.tif"))):
            return j, "exists", 0, 0.0, ""
        os.makedirs(j["out"], exist_ok=True)
        # --aoi=VALUE is glued to its flag so a bbox starting with "-" is not read as an option; no quick-look PNG
        # (thousands of runs); WARNING log level keeps stderr short (its last line is kept as the message).
        cmd = [sys.executable, a.sdm_script, "--taxonid", j["taxonid"], "--model", j["model"],
               "--scenario", j["scenario"], f"--aoi={j['aoi']}", f"--threshold={a.threshold}",
               "--png", "false", "--output-dir", j["out"], "--log-level", "WARNING"]
        if j["decade"]:
            cmd += ["--decade", j["decade"]]
        t = time.time()
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout)
            code, err = p.returncode, p.stderr.strip().splitlines()[-1:] if p.stderr.strip() else []
        except subprocess.TimeoutExpired:
            code, err = 124, ["timeout"]
        return j, "run", code, time.time() - t, (err[0] if err else "")

    # ---- run in parallel. The work is mostly waiting for S3 (windowed COG reads), so threads are enough: each
    # thread only waits on its own subprocess.
    results = []
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(run, j) for j in jobs]
        for f in as_completed(futs):
            j, status, code, dt, err = f.result()
            with lock:
                done["n"] += 1
                if status == "exists":
                    done["skip"] += 1
                elif code != 0:
                    done["fail"] += 1
                results.append({**{k: j[k] for k in ("aoi_id", "taxonid", "name", "model", "scenario", "decade")},
                                "status": status, "exit_code": code, "runtime_s": round(dt, 2), "message": err,
                                "output": os.path.relpath(j["out"], a.output_dir)})
                if done["n"] % 200 == 0 or done["n"] == len(jobs):     # progress line every 200 runs
                    el = time.time() - t0
                    print(f"{done['n']}/{len(jobs)} done ({done['skip']} existing, {done['fail']} failed), "
                          f"{el:.0f} s", file=sys.stderr, flush=True)

    # ---- manifests: every run with its exit code, and the selected taxa that could not be run
    results.sort(key=lambda r: (r["aoi_id"], r["taxonid"], r["scenario"], r["decade"]))
    fields = ["aoi_id", "taxonid", "name", "model", "scenario", "decade", "status", "exit_code", "runtime_s",
              "message", "output"]
    with open(os.path.join(a.output_dir, "runs.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(results)
    with open(os.path.join(a.output_dir, "not_modelled.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["taxonid", "scientific_name", "reason"])
        w.writerows(skipped)
    print(f"finished: {len(jobs)} runs, {done['fail']} failed, {time.time() - t0:.0f} s", file=sys.stderr)
    return 1 if done["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
