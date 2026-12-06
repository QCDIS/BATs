"""Helper for run_diversity.sh (aoi_runs/runner): per-AOI resolution tiers and result tables for a batch of AOI runs.

Runs inside the image (needs rasterio/shapely and /app/habitat_diversity_analysis.py):

  python run_diversity.py tiers    OUT_DIR   -> OUT_DIR/scan/aoi_tiers.csv  (+ aoi_tiers.tsv for the shell script)
  python run_diversity.py collect  OUT_DIR   -> OUT_DIR/tables/aoi_parameters.csv, aoi_results.csv, failures.csv
  python run_diversity.py manifest OUT_DIR   -> OUT_DIR/run_manifest.json

AOI catalogues (mounted read-only by run_diversity.sh):
  /aoi/library  = src/BAT-SDM_MPAEU/data/aoi   (aois.csv, 468 GeoJSON polygons)
  /aoi/policy   = src/BAT-Policy/aoi           (aois.csv, 8 GeoJSON polygons)
"""
import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, "/app")

# ---------------------------------------------------------------- settings
LIBRARY_DIR = Path("/aoi/library")
POLICY_DIR = Path("/aoi/policy")
SCAN, RUNS, TABLES = "scan", "tool_runs", "tables"   # OUT_DIR layout, same as aoi_runs/sdm
POLICY_PREFIX = "policy_"          # run ids of the Policy AOIs (4 site ids also exist in the library)
CRS = "EPSG:3035"                  # tool default
WINDOW = 9                         # tool default, kept in every tier
MAX_CELLS = 4_000_000              # tool default (--max-cells), padding included
# tier: (max area_km2, resolution m, bpi_fine, bpi_broad, timeout s or None = tool default)
TIERS = [
    ("small", 3_000, 200, (200, 1000), (1000, 5000), None),
    ("medium", 50_000, 500, (500, 2500), (2500, 12500), None),
    ("large", 1_000_000, 1000, (1000, 5000), (5000, 25000), None),
    ("continental", math.inf, 5000, (5000, 25000), (25000, 125000), 300),
]
GROUP_SITES = ("natura2000", "pilot", "compare", "context")   # run first (types/roles)
SERVICE_WARNINGS = ("EUSeaMap WFS unavailable", "EUSeaMap WFS returned")


def grid_for(aoi, tier):
    """Grid size exactly as habitat_diversity_analysis.main() builds it (make_grid + its pad_m)."""
    import habitat_diversity_analysis as h
    _, _, res, fine, broad, _ = tier
    pad_m = max(broad[1], fine[1]) + WINDOW * res
    try:
        g = h.make_grid(aoi, CRS, res, pad_m, 10**12)
    except Exception as exc:  # noqa: BLE001 - reported in the table
        return None, str(exc)
    return g, ""


def geom_area_km2(path):
    from rasterio.warp import transform_geom
    from shapely.geometry import mapping, shape
    import habitat_diversity_analysis as h
    aoi = h.resolve_aoi(str(path))
    g = shape(transform_geom("EPSG:4326", CRS, mapping(aoi.geometry)))
    return g.area / 1e6


def tiers(out):
    import habitat_diversity_analysis as h
    rows = []
    for r in csv.DictReader(open(LIBRARY_DIR / "aois.csv", encoding="utf-8")):
        rows.append(dict(run_id=r["aoi_id"], aoi_id=r["aoi_id"], catalogue="sdm_aoi_library", type=r["type"],
                         scale=r["scale"], name=r["name"], file=f"/aoi/library/{r['file']}",
                         area_km2=float(r["area_km2"]), area_source="aois.csv area_km2"))
    for r in csv.DictReader(open(POLICY_DIR / "aois.csv", encoding="utf-8")):
        f = POLICY_DIR / r["file"]
        rows.append(dict(run_id=POLICY_PREFIX + r["aoi_id"], aoi_id=r["aoi_id"], catalogue="bat_policy_aoi",
                         type=r["kind"], scale=r["role"], name=r["name"], file=f"/aoi/policy/{r['file']}",
                         area_km2=round(geom_area_km2(f), 1), area_source="polygon area in EPSG:3035"))
    for row in rows:
        aoi = h.resolve_aoi(row["file"])
        i = next(k for k, t in enumerate(TIERS) if row["area_km2"] <= t[1])
        row["tier_by_area"] = TIERS[i][0]
        note = ""
        while True:
            g, err = grid_for(aoi, TIERS[i])
            if g is not None and g.width * g.height <= MAX_CELLS:
                break
            if i == len(TIERS) - 1:
                note = f"no tier fits: {err or 'grid > max cells'}"
                break
            i += 1
            note = f"bumped from {row['tier_by_area']}: grid > {MAX_CELLS:,} cells"
        name, _, res, fine, broad, timeout = TIERS[i]
        row.update(tier=name, tier_note=note, resolution=res, bpi_fine=f"{fine[0]},{fine[1]}",
                   bpi_broad=f"{broad[0]},{broad[1]}", timeout=timeout or "",
                   grid_width=g.width if g else "", grid_height=g.height if g else "",
                   grid_cells=g.width * g.height if g else "", grid_pad=g.pad if g else "",
                   aoi_bounds=",".join(f"{v:.4f}" for v in aoi.bounds),
                   group="sites" if (row["type"] in GROUP_SITES or row["catalogue"] == "bat_policy_aoi")
                   else "regional")
    # order: sites + Policy AOIs first, then regional AOIs from small to large
    rows.sort(key=lambda r: (r["group"] != "sites", r["area_km2"] if r["group"] == "regional" else 0))
    cols = ["run_id", "aoi_id", "catalogue", "type", "scale", "name", "group", "area_km2", "area_source",
            "tier_by_area", "tier", "tier_note", "resolution", "bpi_fine", "bpi_broad", "timeout",
            "grid_width", "grid_height", "grid_cells", "grid_pad", "aoi_bounds", "file"]
    (out / SCAN).mkdir(parents=True, exist_ok=True)
    with open(out / SCAN / "aoi_tiers.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    with open(out / SCAN / "aoi_tiers.tsv", "w", newline="\n", encoding="utf-8") as fh:
        for r in rows:
            fh.write("\t".join(str(r[c]) for c in ("run_id", "group", "file", "resolution", "bpi_fine",
                                                   "bpi_broad", "timeout")) + "\n")
    from collections import Counter
    print("AOIs:", len(rows), dict(Counter((r["group"], r["tier"]) for r in rows)))
    print("bumped:", [(r["run_id"], r["tier_by_area"], r["tier"]) for r in rows if r["tier_note"]])


def _attempts(out):
    att = {}
    p = out / RUNS / "attempts.tsv"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines()[1:]:
            f = line.split("\t")
            att.setdefault(f[0], []).append(dict(attempt=f[1], exit_code=f[2], status=f[3], start=f[4],
                                                 end=f[5], seconds=f[6], error=f[7] if len(f) > 7 else ""))
    return att


def collect(out):
    tiers_ = list(csv.DictReader(open(out / SCAN / "aoi_tiers.csv", encoding="utf-8")))
    att = _attempts(out)
    par_rows, res_rows, fail_rows = [], [], []
    for t in tiers_:
        rid = t["run_id"]
        a = att.get(rid, [])
        last = a[-1] if a else dict(attempt="0", exit_code="", status="not_run", seconds="", error="")
        base = dict(run_id=rid, aoi_id=t["aoi_id"], catalogue=t["catalogue"], type=t["type"], scale=t["scale"],
                    name=t["name"], area_km2=t["area_km2"], tier=t["tier"])
        sj = out / RUNS / rid / "summary.json"
        s = json.loads(sj.read_text(encoding="utf-8")) if sj.exists() and last["status"] == "done" else None
        if last["status"] != "done":
            fail_rows.append(dict(base, attempts=len(a), exit_code=last["exit_code"], status=last["status"],
                                  error=last["error"],
                                  history="; ".join(f"#{x['attempt']} exit {x['exit_code']} {x['status']}"
                                                    for x in a)))
        # CLI values that summary.json does not echo (--timeout, --max-cells) come from the tier table
        cli = f"--aoi {t['file']} --resolution {t['resolution']} --bpi-fine {t['bpi_fine']} --bpi-broad {t['bpi_broad']}"
        cli += f" --timeout {t['timeout']}" if t["timeout"] else ""
        p = dict(base, status=last["status"], exit_code=last["exit_code"], attempts=len(a),
                 runtime_s=s["runtime_s"] if s else "", cli_args=cli,
                 timeout_s=t["timeout"] or 180, max_cells=MAX_CELLS, aoi_file=t["file"])
        if s:
            for k, v in s["parameters"].items():
                p[k] = ",".join(map(str, v)) if isinstance(v, list) else v
            for k, v in s["grid"].items():
                p["grid_" + k] = ",".join(map(str, v)) if isinstance(v, list) else v
            p["tool"] = json.dumps(s.get("tool"))
            src = s.get("sources", {})
            b = src.get("bathymetry") if isinstance(src.get("bathymetry"), dict) else {}
            hb = src.get("habitats") if isinstance(src.get("habitats"), dict) else {}
            p.update(bathy_coverage=b.get("coverage", ""), bathy_wcs_tiles=b.get("tiles", ""),
                     bathy_scale_factor=b.get("scale_factor", ""), eusm_layer=hb.get("layer", ""),
                     eusm_features=hb.get("features", ""), eusm_number_matched=hb.get("number_matched", ""),
                     eusm_pages=hb.get("pages", ""), warnings_count=len(s.get("warnings", [])),
                     warnings=" | ".join(s.get("warnings", [])))
        par_rows.append(p)
        if not s:
            continue
        ter, area = s["terrain"], s["area"]
        for scheme, d in s["diversity"].items():
            cl = sorted(d.get("classes", []), key=lambda c: -c["proportion"])
            top = cl[0] if cl else {}
            eun = sorted(s["diversity"].get("eunis", {}).get("classes", []), key=lambda c: -c["proportion"])
            res_rows.append(dict(
                base, resolution_m=s["parameters"]["resolution_m"], scheme=scheme,
                sea_area_km2=area.get("sea_area_km2"), sea_cells=area.get("sea_cells"),
                land_or_nodata_fraction=area.get("land_or_nodata_fraction"),
                depth_mean=ter["depth_m"].get("mean"), depth_sd=ter["depth_m"].get("sd"),
                depth_min=ter["depth_m"].get("min"), depth_median=ter["depth_m"].get("median"),
                depth_max=ter["depth_m"].get("max"),
                slope_mean=ter["slope_deg"].get("mean"), slope_p90=ter["slope_deg"].get("p90"),
                slope_max=ter["slope_deg"].get("max"),
                vrm_mean=ter["vrm"].get("mean"), vrm_p90=ter["vrm"].get("p90"),
                richness=d.get("richness"), shannon=d.get("shannon"), simpson=d.get("simpson"),
                inverse_simpson=d.get("inverse_simpson"), evenness=d.get("evenness"),
                effective_number=d.get("effective_number"), classified_fraction=d.get("classified_fraction"),
                classified_area_km2=d.get("classified_area_km2"),
                top_class=top.get("label", ""), top_class_share=top.get("proportion", ""),
                top_eunis_class=eun[0]["label"] if eun else "", top_eunis_share=eun[0]["proportion"] if eun else "",
                warnings_count=len(s.get("warnings", [])), runtime_s=s["runtime_s"],
                exit_code=last["exit_code"]))
    for name, rows in (("aoi_parameters.csv", par_rows), ("aoi_results.csv", res_rows),
                       ("failures.csv", fail_rows)):
        cols = []
        for r in rows:
            cols += [k for k in r if k not in cols]
        if not cols:
            cols = ["run_id", "aoi_id", "catalogue", "type", "scale", "name", "area_km2", "tier", "attempts",
                    "exit_code", "status", "error", "history"]
        (out / TABLES).mkdir(parents=True, exist_ok=True)
        with open(out / TABLES / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, cols)
            w.writeheader()
            w.writerows(rows)
    print(f"parameters: {len(par_rows)} rows, results: {len(res_rows)} rows, failures: {len(fail_rows)}")


COMMAND_TEMPLATE = (
    "docker run --rm --name bmd-bat-marine-habitat-diversity-<run_id> "
    "-v <repo>/src/BAT-SDM_MPAEU/data/aoi:/aoi/library:ro -v <repo>/src/BAT-Policy/aoi:/aoi/policy:ro "
    "-v <OUT_DIR>/tool_runs/<run_id>:/output bmd-bat-marine-habitat-diversity:1.0.0 "
    "--aoi /aoi/<library|policy>/<file> --resolution <R> --bpi-fine <F> --bpi-broad <B> [--timeout <T>]")


def manifest(out):
    def txt(name):
        p = out / name
        return p.read_text(encoding="utf-8").strip() if p.exists() else ""
    att = _attempts(out)
    all_att = [x for a in att.values() for x in a]
    tiers_ = list(csv.DictReader(open(out / SCAN / "aoi_tiers.csv", encoding="utf-8")))
    status = {t["run_id"]: (att.get(t["run_id"]) or [{"status": "not_run"}])[-1]["status"] for t in tiers_}
    img = json.loads(txt("image_inspect.json") or "{}")
    inv = txt(f"{RUNS}/batch_invocations.log").splitlines()
    host = next((w.split("=", 1)[1] for line in inv for w in line.split() if w.startswith("host=")), "")
    from collections import Counter
    m = {
        "description": "Habitat diversity BAT run for every AOI of the repo (SDM AOI library + BAT-Policy AOIs)",
        "start_utc": min((x["start"] for x in all_att), default=""),
        "end_utc": max((x["end"] for x in all_att), default=""),
        "total_container_seconds": sum(int(x["seconds"] or 0) for x in all_att),
        "git_commit": txt("git_commit.txt"),
        "git_uncommitted_changes": txt("git_status_short.txt").splitlines(),
        "git_note": "git status --short of the BAT folder and both AOI folders when the batch started "
                    "(entries are uncommitted edits present in the working tree at that time)",
        "image": {"tag": "bmd-bat-marine-habitat-diversity:1.0.0", "id": img.get("Id"),
                  "repo_digests": img.get("RepoDigests"), "created": img.get("Created")},
        "docker_server": txt("docker_version.txt"),
        "host": host,
        "invocations": inv,
        "command_template": COMMAND_TEMPLATE,
        "batch_script": "bash aoi_runs/runner/run_diversity.sh [OUT_DIR] "
                        "[sites|regional|all] [--retry]  (OUT_DIR default aoi_runs/diversity; "
                        "MHD_BATCH_JOBS=2)",
        "output_dir": "aoi_runs/diversity (repo root; local-only, aoi_runs/ is in .git/info/exclude)",
        "layout": "scan/ (aoi_tiers.csv), tool_runs/ (<run_id>/, attempts.tsv, _attempt_logs/, batch logs), tables/ (CSV tables, validation)",
        "tier_rules": {
            "basis": "area_km2 (library: aois.csv; Policy: polygon area in EPSG:3035), then checked with the "
                     "tool's make_grid (pad = max BPI outer radius + window x resolution) against --max-cells; "
                     "a tier whose grid is too large is bumped to the next coarser one",
            "max_cells": MAX_CELLS, "window": WINDOW, "crs": CRS,
            "tiers": [{"tier": t[0], "max_area_km2": None if math.isinf(t[1]) else t[1], "resolution_m": t[2],
                       "bpi_fine_m": list(t[3]), "bpi_broad_m": list(t[4]), "timeout_s": t[5] or 180}
                      for t in TIERS],
            "other_parameters": "tool defaults: EUSeaMap --eusm-layer auto, Bio-ORACLE thetao,so,sws, all 7 "
                                "schemes, primary combined, no --save-sources",
            "service_warning_rule": "exit 0 with an 'EUSeaMap WFS unavailable' or 'EUSeaMap WFS returned N of M "
                                    "features' warning counts as a service failure and is retried",
        },
        "counts": {"aois": len(tiers_), "done": sum(v == "done" for v in status.values()),
                   "failed": sum(v != "done" for v in status.values()),
                   "by_status": dict(Counter(status.values())),
                   "by_tier": dict(Counter(t["tier"] for t in tiers_)),
                   "attempts": len(all_att), "retried": sum(len(a) > 1 for a in att.values())},
    }
    (out / "run_manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(m["counts"]))


if __name__ == "__main__":
    {"tiers": tiers, "collect": collect, "manifest": manifest}[sys.argv[1]](Path(sys.argv[2]))
