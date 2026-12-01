#!/usr/bin/env python3
"""
Independent checks of edna_biodiversity.py outputs -> biodiversity_report.md.

For every result folder (one per run, with summary.json + parameters_used.json) it re-reads the INPUT table
itself and recomputes the key results another way (numpy, vectorised; not the tool's functions):
  totals, composition sums, alpha diversity (richness, Shannon, Simpson, Chao1), Bray-Curtis / Jaccard, the
  PCoA embedding, detection thresholds, occurrence <-> detection <-> metadata joins, plots;
and, when a ground truth is given (--truth RUN=truth.tsv with columns species + per-sample reads), checks that every
detected species is a true species of that sample (no false positive) and reports the recall. RUN=truth.tsv@genus
compares genera only (for an independent classifier whose training set lacks some of the true species).

Usage: python validate_biodiversity.py --results /runs --report /runs/biodiversity_report.md \
           [--truth RUN=/data/markers/12S/truth.tsv ...]
Exit code 0 only if every check passes.
"""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

LINES, FAILED, PASSED = [], [], []


def check(name, ok, detail=""):
    LINES.append(f"| {name} | {'PASS' if ok else '**FAIL**'} | {detail} |")
    (PASSED if ok else FAILED).append(name)


def tsv(path, delimiter="\t"):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def input_table(path):
    with open(path, newline="") as f:
        rows = [r for r in csv.reader(f, delimiter="\t") if r]
    h = rows[0]
    ti = [x.lower() for x in h].index("taxonomy")
    samples = h[1:ti]
    ids = [r[0] for r in rows[1:]]
    m = np.array([[float(x or 0) for x in r[1:ti]] for r in rows[1:]])
    return samples, ids, m


def norm(name):
    return " ".join(name.replace("_", " ").split()[:2])


def validate_run(d, truths):
    s = json.load(open(d / "summary.json"))
    p = json.load(open(d / "parameters_used.json"))
    LINES.append(f"\n### {d.name}\n")
    LINES.append(f"Input `{p['input']}`; detection rank {p['detection_rank']}, min_reads {p['min_reads']}, "
                 f"min_relative_abundance {p['min_relative_abundance']} %, rarefy {p['rarefy']}, "
                 f"diversity level {p['diversity_level']}; {s['runtime_seconds']} s\n")
    LINES.append("| check | result | detail |\n|---|---|---|")
    for k, ok in s["checks"].items():
        check(f"{d.name}: {k}", ok, "built-in consistency check (summary.json)")
    samples, ids, m = input_table(s["inputs"]["table"])
    tot = m.sum(axis=0)
    check(f"{d.name}: units and reads", s["units"]["n"] == len(ids) and s["units"]["total_reads"] == int(tot.sum()),
          f"{len(ids)} ASVs/OTUs, {int(tot.sum())} reads")

    # composition: every rank sums to the sample totals, relative abundances to 100
    ok, worst = True, 0.0
    for f in sorted((d / "composition").glob("*_counts.tsv")):
        rows = tsv(f)
        sums = np.array([sum(int(r[x]) for r in rows) for x in samples])
        ok &= bool(np.array_equal(sums, tot.astype(int)))
        rel = tsv(f.with_name(f.name.replace("_counts", "_relative_abundance")))
        for x, t in zip(samples, tot):
            if t:
                worst = max(worst, abs(sum(float(r[x]) for r in rel) - 100))
    check(f"{d.name}: composition sums", ok and worst < 1e-3,
          f"8 ranks; counts = sample totals, relative abundance 100 % (max dev. {worst:.1e})")

    # alpha + beta recomputed with numpy (no rarefaction, ASV level only: exact comparison)
    alpha = {r["sample"]: r for r in tsv(d / "diversity" / "alpha_diversity.tsv")}
    if p["diversity_level"] == "asv" and not p["rarefy"]:
        dev = 0.0
        for j, x in enumerate(samples):
            c = m[:, j][m[:, j] > 0]
            if not c.size:
                continue
            q = c / c.sum()
            f1, f2 = (c == 1).sum(), (c == 2).sum()
            ref = {"richness": c.size, "shannon": -(q * np.log(q)).sum(), "simpson": 1 - (q ** 2).sum(),
                   "chao1": c.size + f1 * (f1 - 1) / (2 * (f2 + 1))}
            for k, v in ref.items():
                dev = max(dev, abs(float(alpha[x][k]) - v) / max(1.0, abs(v)))
        check(f"{d.name}: alpha diversity recomputed", dev < 1e-5,
              f"richness, Shannon, Simpson, Chao1 for {len(alpha)} samples (max rel. dev. {dev:.1e}); "
              + ", ".join(f"{x}: S={alpha[x]['richness']}, H={float(alpha[x]['shannon']):.3f}" for x in list(alpha)[:6]))
        used = [x for x in samples if x in alpha]
        mm = np.stack([m[:, samples.index(x)] for x in used], axis=1)
        prop = mm / mm.sum(axis=0)
        bc_ref = 0.5 * np.abs(prop[:, :, None] - prop[:, None, :]).sum(axis=0)
        pa = mm > 0
        inter = (pa[:, :, None] & pa[:, None, :]).sum(axis=0)
        union = (pa[:, :, None] | pa[:, None, :]).sum(axis=0)
        jac_ref = 1 - inter / union
        for name, ref in (("braycurtis", bc_ref), ("jaccard", jac_ref)):
            rows = tsv(d / "diversity" / f"beta_{name}.tsv")
            got = np.array([[float(r[x]) for x in used] for r in rows])
            check(f"{d.name}: {name} recomputed", np.abs(got - ref).max() < 1e-5,
                  f"{len(used)} x {len(used)} matrix (max abs. dev. {np.abs(got - ref).max():.1e})")
    else:
        LINES.append(f"| {d.name}: alpha/beta recomputation | skipped | rarefied or {p['diversity_level']} level: "
                     "checked by the built-in checks |")
        if p["rarefy"]:
            depth = s["diversity"]["info"]["rarefaction_depth"]
            check(f"{d.name}: rarefied depth", all(int(r["reads"]) == depth for r in alpha.values()),
                  f"every sample at {depth} reads; dropped: {s['diversity']['info']['samples_dropped_by_rarefaction']}")

    # PCoA: coordinates reproduce Bray-Curtis (exact when there are no negative eigenvalues)
    pc = d / "diversity" / "pcoa_braycurtis.tsv"
    if pc.is_file():
        rows = tsv(pc)
        xy = np.array([[float(v) for k, v in r.items() if k != "sample"] for r in rows])
        dist = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2))
        bc = np.array([[float(v) for k, v in r.items() if k != "sample"]
                       for r in tsv(d / "diversity" / "beta_braycurtis.tsv")])
        neg = s["diversity"]["braycurtis"]["pcoa_explained_percent"]
        corr = np.corrcoef(dist[np.triu_indices(len(rows), 1)], bc[np.triu_indices(len(rows), 1)])[0, 1] \
            if len(rows) > 2 else 1.0
        check(f"{d.name}: PCoA embedding", corr > 0.95 or len(rows) <= 2,
              f"{xy.shape[1]} axes, explained {neg}; correlation of PCoA distances with Bray-Curtis {corr:.4f}")

    # detection: thresholds re-applied to the per-species reads
    rank = p["detection_rank"]
    reads = tsv(d / "detection" / f"{rank}_reads.tsv")
    pres = {r[rank]: r for r in tsv(d / "detection" / f"{rank}_presence_absence.tsv")}
    bad = 0
    for r in reads:
        for j, x in enumerate(samples):
            c = int(r[x])
            exp = c >= p["min_reads"] and tot[j] > 0 and 100 * c / tot[j] >= p["min_relative_abundance"]
            bad += int(exp != (pres[r[rank]][x] == "1"))
    n_pres = sum(int(r["n_samples_detected"]) for r in pres.values())
    check(f"{d.name}: detection thresholds", bad == 0,
          f"{len(reads)} {rank} names, {sum(1 for r in pres.values() if int(r['n_samples_detected']))} detected, "
          f"{n_pres} detections")

    # occurrences <-> detections <-> metadata
    occ = tsv(d / "occurrence" / "occurrences_dwc.csv", ",")
    pairs = {(o["eventID"], o["scientificName"]) for o in occ}
    exp_pairs = {(x, n) for n, r in pres.items() for x in samples if r[x] == "1"}
    check(f"{d.name}: occurrences = detections", pairs == exp_pairs and len(occ) == len(pairs),
          f"{len(occ)} records; reads in records match {rank}_reads.tsv: " +
          str(all(int(o["organismQuantity"]) == int(next(r for r in reads if r[rank] == o["scientificName"])
                                                       [o["eventID"]]) for o in occ)))
    if p["metadata"]:
        meta = {}
        with open(p["metadata"], newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                low = {k.lower(): v for k, v in r.items()}
                sid = low.get("sample_id") or low.get("sample")
                meta[sid] = (float(low.get("latitude") or low.get("decimallatitude")),
                             float(low.get("longitude") or low.get("decimallongitude")),
                             low.get("date") or low.get("eventdate"))
        ok = all(o["eventID"] in meta and abs(float(o["decimalLatitude"]) - meta[o["eventID"]][0]) < 1e-9
                 and abs(float(o["decimalLongitude"]) - meta[o["eventID"]][1]) < 1e-9
                 and o["eventDate"] == meta[o["eventID"]][2] and o["geodeticDatum"] == "WGS84" for o in occ)
        pts = tsv(d / "occurrence" / "sdm_presence_points.csv", ",")
        check(f"{d.name}: coordinates joined", ok and len(pts) == len(occ),
              f"{len(occ)} records with the metadata's latitude, longitude, date; {len(pts)} SDM points")
    with_id = sum(1 for o in occ if o["scientificNameID"].startswith("urn:lsid:marinespecies.org:taxname:"))
    if p["species_list"] or p["protected_list"]:
        LINES.append(f"| {d.name}: WoRMS IDs | info | {with_id}/{len(occ)} records with a scientificNameID; "
                     f"protected detected: {s['detection']['protected_species_detected']}; "
                     f"MPA Europe SDM taxonids: {s['detection']['mpaeu_sdm_taxonids']} |")

    # ground truth
    if d.name in truths:
        path, level = (truths[d.name].split("@") + ["species"])[:2]
        truth = tsv(path)

        def key(name):
            return norm(name).split()[0] if level == "genus" else norm(name)

        true = {(x, key(r["species"])) for r in truth for x in samples
                if r["species"].strip() and x in r and float(r[x] or 0) > 0}
        det = {(x, key(n)) for x, n in exp_pairs}
        fp = sorted(det - true)
        recall = len(det & true) / len(true) if true else float("nan")
        sp_fp = sorted({(x, norm(n)) for x, n in exp_pairs} -
                       {(x, norm(r["species"])) for r in truth for x in samples if x in r and float(r[x] or 0) > 0})
        check(f"{d.name}: detections vs ground truth ({level})", not fp,
              f"{len(det & true)}/{len(true)} true (sample, {level}) pairs detected (recall {recall:.0%}); "
              f"false positives: {fp or 'none'}"
              + (f"; species-level disagreements of the classifier: {sp_fp}" if level == "genus" and sp_fp else ""))

    # plots
    for f in s["plots"]:
        b = (d / f).read_bytes()[:8]
        check(f"{d.name}: {f}", b == b"\x89PNG\r\n\x1a\n", f"{(d / f).stat().st_size} bytes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--truth", action="append", default=[], metavar="RUN=PATH")
    a = ap.parse_args()
    truths = dict(t.split("=", 1) for t in a.truth)
    runs = sorted(x.parent for x in Path(a.results).glob("*/summary.json"))
    for d in runs:
        try:
            validate_run(d, truths)
        except Exception as e:  # a broken output is a failed check, not a crash
            check(f"{d.name}: readable outputs", False, f"{type(e).__name__}: {e}")
    head = [f"# edna_biodiversity.py validation report\n",
            f"{len(runs)} runs, {len(PASSED)} checks passed, {len(FAILED)} failed: "
            + ("**ALL CHECKS PASSED**" if not FAILED else f"**{len(FAILED)} CHECK(S) FAILED**") + "\n"]
    Path(a.report).write_text("\n".join(head + LINES) + "\n", encoding="utf-8")
    print("\n".join(head))
    for f in FAILED:
        print("FAIL", f)
    return 0 if not FAILED and runs else 1


if __name__ == "__main__":
    raise SystemExit(main())
