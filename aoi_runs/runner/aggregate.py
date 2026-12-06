#!/usr/bin/env python3
"""Combine the SDM scan (A), the per-run tool outputs (B) and the habitat runs into tables + run_manifest.json.

Runs inside the SDM image (pandas + pyarrow). Reads /runs; writes SDM tables to /runs/sdm/tables, habitat tables to /runs/tables, and /runs/run_manifest.json.
Image digests are passed in by the caller as environment variables (SDM_IMAGE_ID, HAB_IMAGE_ID), because the
container cannot inspect them itself.

sdm/tables/
  sdm_all/<aoi_id>.parquet        one file per AOI, all columns; read the folder as one table = overall table
  sdm_by_aoi_csv/<aoi_id>.csv.gz  key columns for one AOI
  sdm_aoi_overview.csv            per AOI x scenario: species with valid cells, species with suitable area, ...
  sdm_failures.csv                scan failures (copy of scan/failures.csv)
  tool_runs_protected.csv         one row per official tool run (stage B), from each pair's ssp_summary.csv
  tool_pairs_protected.csv        one row per (AOI, species) pair of stage B with exit code (copy of runs.csv)
tables/
  habitats_summary.csv            habitat diversity per AOI x scheme (summary.csv of each run)
  habitats_classes.csv            class table per AOI x scheme (classes.csv of each run)
  habitats_eunis_protected.csv    EUNIS habitats found per AOI, flagged with the EU protected habitats they belong to
  habitats_runs.csv               habitat run log (copy of habitats/runs.csv)
"""
import csv
import glob
import gzip
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone

import pandas as pd
import pyarrow as pa
import pyarrow.compute  # noqa: F401  (pa.compute)
import pyarrow.parquet as pq

sys.path.insert(0, "/app")
import mpa_sdm_analysis as M  # noqa: E402

RUNS = "/runs"
SDM = os.path.join(RUNS, "sdm")                 # stage A (scan) and B (tool_runs) and their tables
SDM_TABLES = os.path.join(SDM, "tables")
TABLES = os.path.join(RUNS, "tables")           # habitat tables
SPECIES_CSV = "/app/data/mpaeu_sdm_species.csv"
AOI_CSV = "/app/data/aoi/aois.csv"
PROT_HAB_CSV = "/lists/eu_protected_marine_habitats.csv"
KEY_COLS = ["aoi_id", "taxonid", "scientific_name", "eu_protected", "model", "scenario", "decade", "mask",
            "threshold_label", "threshold_value", "stat_n_cells", "stat_mean", "stat_suitable_area_km2",
            "stat_suitable_fraction", "cur_suitable_area_km2", "chg_gain_area_km2", "chg_loss_area_km2",
            "chg_stable_area_km2", "chg_net_change_km2", "chg_pct_change"]
STR = ["aoi_id", "scientific_name", "model", "method_token", "scenario", "decade", "mask", "threshold",
       "threshold_label"]
INT = ["taxonid", "stat_n_cells", "stat_suitable_cells"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def log_span(path):
    """First and last timestamp of a progress log (first token of each line)."""
    if not os.path.exists(path):
        return None
    lines = [l.split()[0] for l in open(path, encoding="utf-8") if l[:2] == "20"]
    return {"start_utc": lines[0], "end_utc": lines[-1]} if lines else None


def schema_from(sample_cols):
    fields = []
    for c in sample_cols:
        t = pa.string() if c in STR else pa.int64() if c in INT else pa.bool_() if c == "eu_protected" else pa.float64()
        fields.append(pa.field(c, t))
    return pa.schema(fields)


AOI_BATCH = 20   # AOIs collected per pass over the species files (bounds memory to about 1-2 GB per pass)
READ_THREADS = 8


def scan_tables(manifest):
    """Per-AOI tables from scan/species/*.parquet, one batch of AOIs per pass (memory-safe).

    The earlier version streamed everything into a 462-way partitioned dataset at once. That kept ~13 GB in memory
    and crashed the Docker engine. Now each pass reads every species file, keeps only the rows of AOI_BATCH AOIs and
    writes one Parquet file per AOI. The folder tables/sdm_all/ read as a whole is the overall table.
    """
    from concurrent.futures import ThreadPoolExecutor
    files = sorted(glob.glob(os.path.join(SDM, "scan", "species", "*.parquet")))
    cols = None
    for f in files:  # column order from the first file that has change columns
        s = pq.read_schema(f)
        if "chg_pct_change" in s.names:
            cols = s.names
            break
    schema = schema_from(cols)
    aoi_ids = [r["aoi_id"] for r in csv.DictReader(open(AOI_CSV, encoding="utf-8"))]
    out_all = os.path.join(SDM_TABLES, "sdm_all")
    out_csv = os.path.join(SDM_TABLES, "sdm_by_aoi_csv")
    for d in (out_all, out_csv):
        os.makedirs(d, exist_ok=True)
    counts = {"species_files": len(files), "species_with_rows": 0, "rows": 0}
    nonempty = []
    for f in files:  # row counts from the Parquet footers (cheap); empty files have no columns at all
        n = pq.read_metadata(f).num_rows
        counts["species_with_rows"] += n > 0
        counts["rows"] += n
        if n:
            nonempty.append(f)
    overview = []

    def add_overview(aid, df):
        for (sc, dec), g in df.groupby(["scenario", df.decade.fillna("")]):
            overview.append(dict(aoi_id=aid, scenario=sc, decade=dec or None, species_with_valid_cells=len(g),
                                 species_with_suitable_area=int((g.stat_suitable_area_km2 > 0).sum()),
                                 protected_with_suitable_area=int(((g.stat_suitable_area_km2 > 0) & g.eu_protected).sum()),
                                 median_pct_change=g.chg_pct_change.median() if sc != "current" else None,
                                 species_losing_half=int((g.chg_pct_change <= -50).sum()) if sc != "current" else None))

    def norm(t):
        arrays = [t.column(c).cast(schema.field(c).type) if c in t.column_names
                  else pa.nulls(t.num_rows, schema.field(c).type) for c in schema.names]
        return pa.Table.from_arrays(arrays, schema=schema)

    # resume: AOIs written by an earlier (interrupted) build are only re-read for the overview
    done = [a for a in aoi_ids if os.path.exists(os.path.join(out_all, f"{a}.parquet"))
            and os.path.exists(os.path.join(out_csv, f"{a}.csv.gz"))]
    for aid in done:
        add_overview(aid, pd.read_parquet(os.path.join(out_all, f"{aid}.parquet")))
    todo = [a for a in aoi_ids if a not in set(done)]
    print(f"AOI tables: {len(done)} already written, {len(todo)} to build", flush=True)
    for b0 in range(0, len(todo), AOI_BATCH):
        batch = todo[b0:b0 + AOI_BATCH]
        want = pa.array(batch)

        def load(f):
            t = pq.read_table(f, filters=[("aoi_id", "in", batch)])
            return norm(t).combine_chunks() if t.num_rows else None

        pieces = []
        with ThreadPoolExecutor(READ_THREADS) as ex:
            for t in ex.map(load, nonempty):
                if t is not None:
                    pieces.append(t)
        big = pa.concat_tables(pieces).combine_chunks() if pieces else None
        del pieces
        for aid in batch:
            if big is None:
                break
            t = big.filter(pa.compute.equal(big.column("aoi_id"), aid))
            if t.num_rows == 0:
                continue
            df = t.to_pandas().sort_values(["taxonid", "scenario", "decade"], na_position="first")
            df.to_parquet(os.path.join(out_all, f"{aid}.parquet"), index=False)
            df[KEY_COLS].to_csv(os.path.join(out_csv, f"{aid}.csv.gz"), index=False, compression="gzip")
            add_overview(aid, df)
            del df, t
        del big
        print(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} AOIs {len(done) + b0 + len(batch)}/"
              f"{len(aoi_ids)} written", flush=True)
    pd.DataFrame(overview).to_csv(os.path.join(SDM_TABLES, "sdm_aoi_overview.csv"), index=False)
    counts["aois_with_rows"] = len(os.listdir(out_all))
    fail = pd.read_csv(os.path.join(SDM, "scan", "failures.csv"))
    fail.to_csv(os.path.join(SDM_TABLES, "sdm_failures.csv"), index=False)
    counts["failures_by_status"] = fail.status.value_counts().to_dict()
    counts["failed_layers"] = int((fail.scenario != "*").sum())
    counts["incomplete_species"] = int(fail[fail.scenario == "*"].taxonid.nunique())
    tr = os.path.join(SDM, "scan", "failures_attempt1_transient_dns.csv")
    if os.path.exists(tr):
        t = pd.read_csv(tr)
        counts["transient_failures_rerun_ok"] = {"layers": len(t), "species": sorted(t.taxonid.unique().tolist())}
    manifest["sdm_scan"]["counts"] = counts


def tool_tables(manifest):
    base = os.path.join(SDM, "tool_runs")
    if not os.path.isdir(base):
        return
    rows = []
    for f in glob.glob(os.path.join(base, "*", "*", "ssp_summary.csv")):
        aid = os.path.basename(os.path.dirname(os.path.dirname(f)))
        d = pd.read_csv(f)
        d.insert(0, "aoi_id", aid)
        rows.append(d)
    df = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    df.to_csv(os.path.join(SDM_TABLES, "tool_runs_protected.csv"), index=False)
    pairs = pd.read_csv(os.path.join(base, "runs.csv"))
    pairs = pairs.drop_duplicates(["aoi_id", "taxonid"], keep="last")
    pairs.to_csv(os.path.join(SDM_TABLES, "tool_pairs_protected.csv"), index=False)
    manifest["sdm_tool_runs"]["counts"] = {
        "pairs": len(pairs), "pairs_by_exit_code": {str(k): int(v) for k, v in pairs.exit_code.value_counts().items()},
        "runs": len(df), "runs_by_status": df.status.value_counts().to_dict() if len(df) else {},
        "summary_json_files": len(glob.glob(os.path.join(base, "*", "*", "*", "summary.json")))}
    v = os.path.join(SDM_TABLES, "tool_vs_scan_verification.csv")
    if os.path.exists(v):
        vv = pd.read_csv(v)
        manifest["sdm_tool_runs"]["verification_vs_scan"] = {"compared": len(vv), "match": int(vv["match"].sum())}


def habitat_tables(manifest):
    base = os.path.join(RUNS, "habitats")
    if not os.path.isdir(base):
        return
    summ, cls = [], []
    for f in glob.glob(os.path.join(base, "*", "summary.csv")):
        aid = os.path.basename(os.path.dirname(f))
        if aid.startswith("_"):  # kept earlier attempts, e.g. _<aoi>_no_eunis_attempt1
            continue
        s = pd.read_csv(f)
        s.insert(0, "aoi_id", aid)
        summ.append(s)
        c = pd.read_csv(os.path.join(os.path.dirname(f), "classes.csv"))
        c.insert(0, "aoi_id", aid)
        cls.append(c)
    S = pd.concat(summ, ignore_index=True)
    C = pd.concat(cls, ignore_index=True)
    S.to_csv(os.path.join(TABLES, "habitats_summary.csv"), index=False)
    C.to_csv(os.path.join(TABLES, "habitats_classes.csv"), index=False)
    # EUNIS 2019 codes from the class labels ("MB52: Atlantic infralittoral sand"), joined with the protected list
    ph = pd.read_csv(PROT_HAB_CSV)
    code2hab = {}
    for _, r in ph.iterrows():
        for code in str(r["eunis_codes"]).split(";"):
            if code and code != "nan":
                code2hab.setdefault(code.strip(), []).append((r["habitat_id"], r["name"], r["framework"], r["priority"]))
    E = C[C.scheme == "eunis"].copy()
    E["eunis_code"] = E.label.str.split(":").str[0].str.strip()
    out = []
    for _, r in E.iterrows():
        habs = code2hab.get(r.eunis_code, [])
        base_row = dict(aoi_id=r.aoi_id, eunis_code=r.eunis_code, eunis_label=r.label, area_km2=r.area_km2,
                        proportion=r.proportion)
        if not habs:
            out.append({**base_row, "protected": False, "habitat_id": None, "habitat_name": None,
                        "framework": None, "priority": None})
        for hid, name, fw, pr in habs:
            out.append({**base_row, "protected": True, "habitat_id": hid, "habitat_name": name, "framework": fw,
                        "priority": pr})
    P = pd.DataFrame(out)
    P.to_csv(os.path.join(TABLES, "habitats_eunis_protected.csv"), index=False)
    runs = pd.read_csv(os.path.join(base, "runs.csv")).drop_duplicates("aoi_id", keep="last")
    runs.to_csv(os.path.join(TABLES, "habitats_runs.csv"), index=False)
    manifest["habitats"]["counts"] = {
        "aois": len(runs), "by_status": runs.status.value_counts().to_dict(),
        "aois_with_eunis": int(E.aoi_id.nunique()),
        "aois_with_protected_habitat": int(P[P.protected].aoi_id.nunique()) if len(P) else 0,
        "total_runtime_h": round(runs.seconds.sum() / 3600, 2)}


def main():
    os.makedirs(TABLES, exist_ok=True)
    os.makedirs(SDM_TABLES, exist_ok=True)
    with open(os.path.join(RUNS, "runner", "run_params.json"), encoding="utf-8") as fh:
        params = json.load(fh)
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "description": "SDM statistics of MPA Europe models for all bundled AOIs, official per-run outputs for "
                       "EU-protected species, and habitat diversity for Natura 2000 sites",
        "tool": {"name": "BAT-SDM_MPAEU mpa_sdm_analysis", "version": M.__version__,
                 "image": "bmd-bat-sdm-mpaeu:1.0.0", "image_id": os.environ.get("SDM_IMAGE_ID")},
        "habitat_tool": {"name": "BAT-marine_habitat_diversity", "image": "bmd-bat-marine-habitat-diversity:1.0.0",
                         "image_id": os.environ.get("HAB_IMAGE_ID")},
        "repo_commit": os.environ.get("REPO_COMMIT"),
        "inputs": {
            "species_list": {"file": "src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv", "sha256": sha256(SPECIES_CSV),
                             "rows": sum(1 for _ in open(SPECIES_CSV, encoding="utf-8")) - 1, "built": "2026-12-01"},
            "aoi_index": {"file": "src/BAT-SDM_MPAEU/data/aoi/aois.csv", "sha256": sha256(AOI_CSV)},
            "protected_habitats": {"file": "src/BAT-LIST-Species_Habitats/eu_protected_marine_habitats.csv",
                                   "sha256": sha256(PROT_HAB_CSV) if os.path.exists(PROT_HAB_CSV) else None},
            "data_source": M.DEFAULT_BASE_URL},
        "parameters": params,
        "sdm_scan": {"runtime": log_span(os.path.join(SDM, "scan", "scan_progress.log"))},
        "sdm_tool_runs": {"runtime": log_span(os.path.join(SDM, "tool_runs", "progress.log"))},
        "habitats": {},
    }
    scan_tables(manifest)
    tool_tables(manifest)
    habitat_tables(manifest)
    with open(os.path.join(RUNS, "run_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, default=str)
    print(json.dumps(manifest, indent=2, default=str))


if __name__ == "__main__":
    main()
