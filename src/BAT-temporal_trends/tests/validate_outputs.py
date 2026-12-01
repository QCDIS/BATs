"""Independent validation of analysis outputs (run inside the container).

Usage: python tests/validate_outputs.py RUN_DIR [RUN_DIR ...]

For each run directory it checks that the files exist and that summary.json is
NaN-free, then re-computes the key results a different way from the tool's
own code (it does not import temporal_trends_analysis):

* per group and bin: records and species from records.csv with pandas
  crosstabs (or from species_by_bin.csv in OBIS checklist runs), Shannon with
  scipy.stats.entropy, Gini-Simpson, Chao1, and rarefied richness by Monte
  Carlo subsampling (1,000 random draws without replacement) instead of the
  Hurlbert formula,
* trends: Sen's slope with scipy.stats.theilslopes, the Mann-Kendall S
  statistic as the sign of Kendall's tau from scipy.stats.kendalltau, and the
  OLS slope with numpy.polyfit,
* turnover: Jaccard and Bray-Curtis with scipy.spatial.distance,
* species gained / lost from set differences, and reporting rates summing to 1.

Exit code 0 only if every check passes.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import braycurtis, jaccard
from scipy.stats import entropy, kendalltau, theilslopes

FAIL = []
RNG = np.random.default_rng(42)


def check(cond, msg):
    print(("  PASS " if cond else "  FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


def close(a, b, rel=1e-6, abs_=1e-9):
    if (a is None or (isinstance(a, float) and math.isnan(a))) and (b is None or (isinstance(b, float) and math.isnan(b))):
        return True
    return math.isclose(float(a), float(b), rel_tol=rel, abs_tol=abs_)


def has_nan(o):
    if isinstance(o, dict):
        return any(has_nan(v) for v in o.values())
    if isinstance(o, list):
        return any(has_nan(v) for v in o)
    return isinstance(o, float) and not math.isfinite(o)


def mc_rarefy(counts, n, reps=1000):
    pool = np.repeat(np.arange(len(counts)), counts)
    return float(np.mean([len(np.unique(RNG.choice(pool, n, replace=False))) for _ in range(reps)]))


def validate(run: Path):
    print(f"== {run}")
    s = json.loads((run / "summary.json").read_text())
    p = s["parameters"]
    for f in s["outputs"].values():
        check((run / f).exists(), f"output {f} exists")
    check(not has_nan(s), "summary.json has no NaN/inf")
    bm = pd.read_csv(run / "bin_metrics.csv")
    sbb = pd.read_csv(run / "species_by_bin.csv")
    weight_ab = p["weight"] == "abundance"

    # ---------- counts per group/bin
    if (run / "records.csv").exists():
        rec = pd.read_csv(run / "records.csv", dtype={"species": str})
        rank = p["group_rank"]
        rec["group"] = rec[rank].fillna("unassigned").astype(str) if rank != "none" else "ALL"
        if p["groups"]:
            rec = rec[rec["group"].isin(p["groups"].split(","))]
        frames = [rec] if rank == "none" else [rec, rec.assign(group="ALL")]
        long = pd.concat(frames)
        tab = long.groupby(["group", "bin", "species"]).agg(n=("species", "size"), ab=("abundance", "sum")).reset_index()
        check(int(rec.shape[0]) == s["totals"]["records"], f"records.csv rows {len(rec)} == totals.records")
        check(rec["species"].nunique() == s["totals"]["species"], "species count matches records.csv")
        check(rec["year"].between(p["start_year"], p["end_year"]).all(), "all records inside the period")
        b = p["aoi_bounds"]
        check(rec["lon"].between(b[0], b[2]).all() and rec["lat"].between(b[1], b[3]).all(),
              "all records inside the AOI bounds")
        src = "records.csv"
    else:
        tab = sbb.rename(columns={"n_records": "n", "abundance": "ab"})
        src = "species_by_bin.csv"
    n_checked = 0
    for (g, bn), grp in tab.groupby(["group", "bin"]):
        row = bm[(bm["group"] == g) & (bm["bin"] == bn)]
        if row.empty or (src != "records.csv" and not bool(row["sufficient"].iloc[0])):
            continue
        row = row.iloc[0]
        cnt = grp["n"].to_numpy(int)
        cnt = cnt[cnt > 0]
        w = grp["ab"].to_numpy(float) if weight_ab else cnt.astype(float)
        w = w[w > 0]
        ok = (cnt.sum() == row["n_records"] and len(cnt) == row["n_species"]
              and close(entropy(w), row["shannon"], 1e-5) and close(1 - ((w / w.sum()) ** 2).sum(), row["simpson"], 1e-5))
        f1, f2 = (cnt == 1).sum(), (cnt == 2).sum()
        ok &= close(len(cnt) + f1 * (f1 - 1) / (2 * (f2 + 1)), row["chao1"], 1e-5)
        if ok and pd.notna(row["richness_rarefied"]) and n_checked < 12:
            mc = mc_rarefy(cnt, int(row["rarefy_n"]))
            ok &= abs(mc - row["richness_rarefied"]) <= max(0.15, 0.02 * mc)
            n_checked += 1
        if not ok:
            check(False, f"metrics {g} {bn} from {src}")
    check(not any("metrics" in f for f in FAIL), f"n_records/n_species/Shannon/Simpson/Chao1 match {src} "
          f"for all group-bins; rarefied richness matches Monte Carlo ({n_checked} group-bins)")

    # ---------- reporting rates
    rs = sbb.groupby(["group", "bin"])["reporting_rate"].sum()
    check(bool(np.allclose(rs, 1.0)), f"reporting rates sum to 1 in each of {len(rs)} group-bins")

    # ---------- trends
    tr = pd.read_csv(run / "trends.csv")
    bad = 0
    tested = tr[tr["trend"] != "insufficient data"]
    for r in tested.itertuples():
        sub = bm[(bm["group"] == r.group) & bm["sufficient"]].sort_values("bin_start")
        sub = sub[sub[r.metric].notna()]
        x = sub["bin_mid"].to_numpy(float)
        y = np.array([float(f"{v:.9g}") for v in sub[r.metric]])  # the tool tests at 9 significant digits
        sen = theilslopes(y, x)[0]
        tau = kendalltau(x, y)[0] if np.ptp(y) else 0.0
        ols = np.polyfit(x, y, 1)[0] if np.ptp(y) else 0.0
        ok = close(sen, r.sen_slope_per_year, 1e-5, 1e-7) and close(ols, r.ols_slope_per_year, 1e-5, 1e-7)
        ok &= np.sign(np.nan_to_num(tau)) == np.sign(r.mk_s)
        ok &= (r.trend == "no trend") == (r.mk_p >= p["alpha"])
        if not ok:
            bad += 1
            print(f"    mismatch {r.group}/{r.metric}: sen {sen} vs {r.sen_slope_per_year}, ols {ols} vs "
                  f"{r.ols_slope_per_year}, tau {tau} vs S {r.mk_s}")
    check(bad == 0 and len(tested) > 0, f"Sen slope (theilslopes), OLS (polyfit), MK sign (kendalltau) and trend label "
          f"agree for {len(tested)} group-metric tests")

    # ---------- turnover
    tu = pd.read_csv(run / "turnover.csv")
    bad = 0
    for r in tu.itertuples():
        sg = sbb[sbb["group"] == r.group]
        col = "abundance" if weight_ab else "n_records"
        mat = sg.pivot_table(index="species", columns="bin", values=col, aggfunc="sum", fill_value=0)
        a, b2 = mat[r.bin_first].to_numpy(float), mat[r.bin_second].to_numpy(float)
        jac = jaccard(a > 0, b2 > 0)
        bc = braycurtis(a / a.sum(), b2 / b2.sum())
        if not (close(jac, r.jaccard, 1e-9) and close(bc, r.bray_curtis, 1e-6)):
            bad += 1
    check(bad == 0 and len(tu) > 0, f"Jaccard and Bray-Curtis (scipy) agree for {len(tu)} bin pairs")

    # ---------- gained / lost
    ch = pd.read_csv(run / "species_changes.csv")
    bad = 0
    for g, c in ch.groupby("group"):
        b1, b2 = c["bin_first"].iloc[0], c["bin_last"].iloc[0]
        sg = sbb[(sbb["group"] == g) & (sbb["n_records"] > 0)]
        s1 = set(sg[sg["bin"] == b1]["species"])
        s2 = set(sg[sg["bin"] == b2]["species"])
        if set(c[c["change"] == "gained"]["species"]) != s2 - s1 or set(c[c["change"] == "lost"]["species"]) != s1 - s2:
            bad += 1
    check(bad == 0, f"species gained/lost equal the set differences in {ch['group'].nunique()} groups")
    if "gained_lost_all" in s and s["gained_lost_all"]:
        c = ch[ch["group"] == "ALL"]["change"].value_counts().to_dict()
        check(c == s["gained_lost_all"], "summary gained_lost_all matches species_changes.csv")


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    for d in argv:
        try:
            validate(Path(d))
        except Exception as exc:  # noqa: BLE001
            check(False, f"{d}: validator crashed: {exc!r}")
    print(f"\n{'ALL PASS' if not FAIL else f'{len(FAIL)} FAIL'}")
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
