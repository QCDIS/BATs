"""Helper for run_trends.sh (aoi_runs/runner): AOI list, parameter/result tables and manifest for a batch of
temporal-trends BAT runs.

Runs inside the image bmd-bat-temporal-trends:1.0.0 (needs pandas/shapely):

  python run_trends.py aois     OUT_DIR   -> OUT_DIR/scan/aoi_list.csv  (+ aoi_list.tsv for the shell script)
  python run_trends.py collect  OUT_DIR   -> OUT_DIR/tables/aoi_parameters.csv, aoi_results.csv,
                                             species_status.csv, failures.csv
  python run_trends.py manifest OUT_DIR   -> OUT_DIR/run_manifest.json

AOI catalogues (mounted read-only by run_trends.sh):
  /aoi/library  = src/BAT-SDM_MPAEU/data/aoi   (aois.csv, 468 GeoJSON polygons)
  /aoi/policy   = src/BAT-Policy/aoi           (aois.csv, 8 GeoJSON polygons)
"""
import csv
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------- settings
LIBRARY_DIR = Path("/aoi/library")
POLICY_DIR = Path("/aoi/policy")
SCAN, RUNS, TABLES = "scan", "tool_runs", "tables"   # OUT_DIR layout, same as aoi_runs/diversity
POLICY_PREFIX = "policy_"          # run ids of the Policy AOIs (4 site ids also exist in the library)
IMAGE = "bmd-bat-temporal-trends:1.0.0"
# CLI parameters passed to every run (everything else is the tool default); keep in step with run_trends.sh
# and with the "trends" block of run_params.json
CLI = ["--source", "obis", "--start-year", "1990", "--end-year", "2024", "--bin-years", "5",
       "--group-rank", "class", "--obis-mode", "auto", "--max-records", "100000"]
GROUP_SITES = ("natura2000",)      # library types run first, with the Policy AOIs
HEADLINE_METRICS = ("richness_rarefied", "n_species", "shannon", "simpson", "n_records")
DONE, NO_DATA = "done", "no_data"


def _policy_area_km2(path):
    """Approximate polygon area (km2): planar degrees scaled by cos(latitude of the centroid)."""
    from shapely.geometry import shape
    gj = json.loads(Path(path).read_text(encoding="utf-8"))
    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
    total = 0.0
    for f in feats:
        g = shape(f.get("geometry", f))
        total += g.area * 111.32 ** 2 * math.cos(math.radians(g.centroid.y))
    return round(total, 1)


def aois(out):
    rows = []
    for r in csv.DictReader(open(LIBRARY_DIR / "aois.csv", encoding="utf-8")):
        rows.append(dict(run_id=r["aoi_id"], aoi_id=r["aoi_id"], catalogue="sdm_aoi_library", type=r["type"],
                         scale=r["scale"], name=r["name"], file=f"/aoi/library/{r['file']}",
                         area_km2=float(r["area_km2"]), area_source="aois.csv area_km2"))
    for r in csv.DictReader(open(POLICY_DIR / "aois.csv", encoding="utf-8")):
        rows.append(dict(run_id=POLICY_PREFIX + r["aoi_id"], aoi_id=r["aoi_id"], catalogue="bat_policy_aoi",
                         type=r["kind"], scale=r["role"], name=r["name"], file=f"/aoi/policy/{r['file']}",
                         area_km2=_policy_area_km2(POLICY_DIR / r["file"]),
                         area_source="approx. polygon area (deg2 x cos(lat))"))
    for row in rows:
        if not Path(row["file"]).exists():
            raise SystemExit(f"missing AOI file {row['file']}")
        row["group"] = "sites" if (row["type"] in GROUP_SITES or row["catalogue"] == "bat_policy_aoi") else "regional"
    # order: sites + Policy AOIs first, then regional AOIs from small to large (the large ones use checklist mode)
    rows.sort(key=lambda r: (r["group"] != "sites", r["area_km2"] if r["group"] == "regional" else 0))
    cols = ["run_id", "aoi_id", "catalogue", "type", "scale", "name", "group", "area_km2", "area_source", "file"]
    (out / SCAN).mkdir(parents=True, exist_ok=True)
    with open(out / SCAN / "aoi_list.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    with open(out / SCAN / "aoi_list.tsv", "w", newline="\n", encoding="utf-8") as fh:
        for r in rows:
            fh.write(f"{r['run_id']}\t{r['group']}\t{r['file']}\n")
    print("AOIs:", len(rows), dict(Counter((r["group"], r["type"]) for r in rows)))


def _attempts(out):
    att = {}
    p = out / RUNS / "attempts.tsv"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines()[1:]:
            f = line.split("\t")
            att.setdefault(f[0], []).append(dict(attempt=f[1], exit_code=f[2], status=f[3], start=f[4],
                                                 end=f[5], seconds=f[6], error=f[7] if len(f) > 7 else ""))
    return att


def _invocation_images(out):
    """[(start_utc, image id)] of every batch invocation, from tool_runs/batch_invocations.log."""
    inv, start = [], None
    p = out / RUNS / "batch_invocations.log"
    for line in (p.read_text(encoding="utf-8").splitlines() if p.exists() else []):
        if line.startswith("start_utc="):
            start = line.split()[0].split("=", 1)[1]
        elif line.startswith("image=") and start:
            inv.append((start, line.split("=", 1)[1].split()[0]))
    return sorted(inv)


def _image_at(inv, start_utc):
    """Image id of the invocation that ran an attempt started at start_utc (ISO strings sort by time)."""
    return next((img for s, img in reversed(inv) if s <= start_utc), "")


def _v(x):
    return ",".join(map(str, x)) if isinstance(x, list) else ("" if x is None else x)


def collect(out):
    import pandas as pd
    aoi_rows = list(csv.DictReader(open(out / SCAN / "aoi_list.csv", encoding="utf-8")))
    att = _attempts(out)
    inv = _invocation_images(out)
    par_rows, res_rows, fail_rows, sp_frames = [], [], [], []
    for t in aoi_rows:
        rid = t["run_id"]
        a = att.get(rid, [])
        last = a[-1] if a else dict(attempt="0", exit_code="", status="not_run", seconds="", error="")
        base = dict(run_id=rid, aoi_id=t["aoi_id"], catalogue=t["catalogue"], type=t["type"], scale=t["scale"],
                    name=t["name"], area_km2=t["area_km2"])
        d = out / RUNS / rid
        sj = d / "summary.json"
        s = json.loads(sj.read_text(encoding="utf-8")) if sj.exists() and last["status"] == DONE else None
        if last["status"] != DONE:
            fail_rows.append(dict(base, attempts=len(a), exit_code=last["exit_code"], status=last["status"],
                                  error=last["error"],
                                  history="; ".join(f"#{x['attempt']} exit {x['exit_code']} {x['status']}"
                                                    for x in a)))
        p = dict(base, status=last["status"], exit_code=last["exit_code"], attempts=len(a),
                 runtime_s=s["runtime_s"] if s else "", container_s=last["seconds"],
                 cli_args=" ".join(["--aoi", t["file"]] + CLI), aoi_file=t["file"], image=IMAGE,
                 image_id=_image_at(inv, last["start"]) if a else "")
        if s:
            for k, v in s["parameters"].items():
                p[k] = _v(v)
            p["tool_version"] = s["tool"]["version"]
            p["tool_run_utc"] = s["tool"]["run_utc"]
            src = s.get("sources", {})
            p["query_total_records"] = src.get("query_total_records", "")
            p["api_queries"] = len(src.get("queries", []))
            p["api_geometry_chars"] = max((len(q.get("geometry", "")) for q in src.get("queries", [])), default="")
        par_rows.append(p)
        if not s:
            if last["status"] == NO_DATA:
                res_rows.append(dict(base, status=NO_DATA, exit_code=last["exit_code"], container_s=last["seconds"]))
            continue
        tot, par = s["totals"], s["parameters"]
        r = dict(base, status=DONE, exit_code=last["exit_code"], obis_mode_used=par.get("obis_mode_used"),
                 query_total_records=s.get("sources", {}).get("query_total_records", ""),
                 records=tot.get("records"), species=tot.get("species"), groups=len(tot.get("groups", [])),
                 datasets=tot.get("datasets"), events=tot.get("events"), bins=len(s.get("bins", [])),
                 sufficient_bins=tot.get("sufficient_bins_all"),
                 first_sufficient_bin="", last_sufficient_bin="")
        tr = pd.read_csv(d / "trends.csv") if (d / "trends.csv").exists() else pd.DataFrame()
        bm = pd.read_csv(d / "bin_metrics.csv") if (d / "bin_metrics.csv").exists() else pd.DataFrame()
        if len(bm):
            ok = bm[(bm["group"] == "ALL") & (bm["sufficient"].astype(str).str.lower() == "true")]
            if len(ok):
                r["first_sufficient_bin"], r["last_sufficient_bin"] = ok["bin"].iloc[0], ok["bin"].iloc[-1]
        tall = tr[tr["group"] == "ALL"].set_index("metric") if len(tr) else pd.DataFrame()
        for m in HEADLINE_METRICS:
            row = tall.loc[m] if m in tall.index else {}
            for c in ("trend", "mk_p", "mk_tau", "sen_slope_per_year", "pct_change_per_decade", "first", "last"):
                col = {"first": "first_value", "last": "last_value"}.get(c, c)
                r[f"{m}_{c}"] = row.get(col, "") if len(row) else ""
        sig = [x for x in s.get("significant_group_trends", []) if x["group"] != "ALL"]
        r["significant_group_trends"] = len(sig)
        to = s.get("turnover_all") or {}
        r.update(turnover_comparison=to.get("comparison", ""), turnover_bin_first=to.get("bin_first", ""),
                 turnover_bin_second=to.get("bin_second", ""), jaccard_first_last=to.get("jaccard", ""),
                 beta_sim_first_last=to.get("beta_sim_turnover", ""),
                 beta_sne_first_last=to.get("beta_sne_nestedness", ""),
                 bray_curtis_first_last=to.get("bray_curtis", ""))
        ss, gl = s.get("species_status_all", {}), s.get("gained_lost_all", {})
        r.update(winners=ss.get("winner", 0), losers=ss.get("loser", 0), stable=ss.get("stable", 0),
                 species_insufficient=ss.get("insufficient data", 0), gained=gl.get("gained", 0),
                 lost=gl.get("lost", 0), persistent=gl.get("persistent", 0),
                 protected_species=tot.get("protected_species"),
                 top_winners="; ".join(s.get("winners", [])[:5]), top_losers="; ".join(s.get("losers", [])[:5]),
                 runtime_s=s["runtime_s"], container_s=last["seconds"])
        if (d / "species_trends.csv").exists():
            st = pd.read_csv(d / "species_trends.csv", dtype={"aphiaid": str, "gbif_key": str}, keep_default_na=False)
            st = st[st["group"] == "ALL"].drop(columns=["group"])
            st.insert(0, "run_id", rid)
            st.insert(1, "aoi_id", t["aoi_id"])
            st.insert(2, "type", t["type"])
            st.insert(3, "obis_mode_used", par.get("obis_mode_used"))
            sp_frames.append(st)
        res_rows.append(r)
    (out / TABLES).mkdir(parents=True, exist_ok=True)
    for name, rows in (("aoi_parameters.csv", par_rows), ("aoi_results.csv", res_rows),
                       ("failures.csv", fail_rows)):
        cols = []
        for r in rows:
            cols += [k for k in r if k not in cols]
        if not cols:
            cols = ["run_id", "aoi_id", "catalogue", "type", "scale", "name", "area_km2", "attempts",
                    "exit_code", "status", "error", "history"]
        with open(out / TABLES / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, cols)
            w.writeheader()
            w.writerows(rows)
    sp_frames = [f for f in sp_frames if len(f)]   # AOIs without species rows add nothing
    sp = pd.concat(sp_frames, ignore_index=True) if sp_frames else pd.DataFrame()
    sp.to_csv(out / TABLES / "species_status.csv", index=False, float_format="%.6g")
    print(f"parameters: {len(par_rows)} rows, results: {len(res_rows)} rows, species_status: {len(sp)} rows, "
          f"failures/no-data: {len(fail_rows)}")


COMMAND_TEMPLATE = (
    "docker run --rm --name bmd-bat-temporal-trends-<run_id> "
    "-v <repo>/src/BAT-SDM_MPAEU/data/aoi:/aoi/library:ro -v <repo>/src/BAT-Policy/aoi:/aoi/policy:ro "
    f"-v <OUT_DIR>/tool_runs/<run_id>:/output {IMAGE} --aoi /aoi/<library|policy>/<file> " + " ".join(CLI))


def _sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(out):
    def txt(name):
        p = out / name
        return p.read_text(encoding="utf-8").strip() if p.exists() else ""
    att = _attempts(out)
    all_att = [x for a in att.values() for x in a]
    aoi_rows = list(csv.DictReader(open(out / SCAN / "aoi_list.csv", encoding="utf-8")))
    status = {t["run_id"]: (att.get(t["run_id"]) or [{"status": "not_run"}])[-1]["status"] for t in aoi_rows}
    img = json.loads(txt("image_inspect.json") or "{}")
    inv = txt(f"{RUNS}/batch_invocations.log").splitlines()
    host = next((w.split("=", 1)[1] for line in inv for w in line.split() if w.startswith("host=")), "")
    modes = Counter()
    tool_version = ""
    for t in aoi_rows:
        sj = out / RUNS / t["run_id"] / "summary.json"
        if status[t["run_id"]] == DONE and sj.exists():
            s = json.loads(sj.read_text(encoding="utf-8"))
            modes[s["parameters"].get("obis_mode_used")] += 1
            tool_version = s["tool"]["version"]
    checks = {}
    for p in (LIBRARY_DIR / "aois.csv", POLICY_DIR / "aois.csv", Path("/app/data/eu_protected_marine_species.csv"),
              Path("/app/temporal_trends_analysis.py")):
        if p.exists():
            checks[str(p)] = _sha256(p)
    for p in sorted((out / TABLES).glob("*.csv")) + [out / RUNS / "attempts.tsv", out / SCAN / "aoi_list.csv"]:
        if p.exists():
            checks[str(p.relative_to(out)).replace("\\", "/")] = _sha256(p)
    m = {
        "description": "Temporal trends BAT run for every AOI of the repo (SDM AOI library + BAT-Policy AOIs), "
                       "OBIS, all taxa, 1990-2024 in 5-year bins, groups by class",
        "tool": {"name": "temporal_trends_analysis", "version": tool_version,
                 "file": "src/BAT-temporal_trends/temporal_trends_analysis.py"},
        "start_utc": min((x["start"] for x in all_att), default=""),
        "end_utc": max((x["end"] for x in all_att), default=""),
        "total_container_seconds": sum(int(x["seconds"] or 0) for x in all_att),
        "git_commit": txt("git_commit.txt"),
        "git_uncommitted_changes": txt("git_status_short.txt").splitlines(),
        "git_note": "git status --short of the BAT folder, both AOI folders and the runner when the batch started",
        "image": {"tag": IMAGE, "id": img.get("Id"), "repo_digests": img.get("RepoDigests"),
                  "created": img.get("Created")},
        "docker_server": txt("docker_version.txt"),
        "host": host,
        "invocations": inv,
        "command_template": COMMAND_TEMPLATE,
        "cli_parameters": CLI,
        "parameters_note": "all other parameters are the tool defaults (see run_params.json 'trends' and every "
                           "run's summary.json 'parameters'; per AOI in tables/aoi_parameters.csv)",
        "batch_script": "bash aoi_runs/runner/run_trends.sh [OUT_DIR] [sites|regional|all|<run_id,...>]  "
                        "(TT_BATCH_JOBS=2, one automatic retry for exit 1 / timeout)",
        "output_dir": "aoi_runs/trends (main checkout; local-only, aoi_runs/ is in .git/info/exclude)",
        "layout": "scan/ (aoi_list.csv), tool_runs/ (<run_id>/, attempts.tsv, _attempt_logs/, batch logs), "
                  "tables/ (aoi_parameters.csv, aoi_results.csv, species_status.csv, failures.csv)",
        "status_rules": {"done": "exit 0 with summary.json",
                         "no_data": "exit 3 (no OBIS records left in the AOI and period); final, not retried",
                         "failed": "exit 1 (network/other) or batch timeout after the retry; exit 2 (invalid input "
                                   "or query too large) is not retried"},
        "images_used": sorted({_image_at(_invocation_images(out), x["start"]) for x in all_att}),
        "counts": {"aois": len(aoi_rows), "by_status": dict(Counter(status.values())),
                   "done": sum(v == DONE for v in status.values()),
                   "no_data": sum(v == NO_DATA for v in status.values()),
                   "failed": sum(v not in (DONE, NO_DATA) for v in status.values()),
                   "obis_mode_used": {str(k): v for k, v in modes.items()},
                   "by_type": dict(Counter(t["type"] for t in aoi_rows)),
                   "attempts": len(all_att), "retried": sum(len(a) > 1 for a in att.values())},
        "sha256": checks,
    }
    (out / "run_manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(m["counts"]))


if __name__ == "__main__":
    {"aois": aois, "collect": collect, "manifest": manifest}[sys.argv[1]](Path(sys.argv[2]))
