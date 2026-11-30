#!/usr/bin/env python3
"""
Check the outputs of the test runs (inside the bmd-bat-edna-pema image) and write validation_report.md.

Usage: python validate_outputs.py --results /runs --data /data --pema-dir /pema --report /runs/validation_report.md
Exit code 0 only if every check passes.
"""
import argparse
import csv
import json
import re
from pathlib import Path

LINES, FAILED = [], []


def check(name, ok, detail=""):
    LINES.append(f"| {name} | {'PASS' if ok else '**FAIL**'} | {detail} |")
    if not ok:
        FAILED.append(name)


def table(path):
    with open(path) as f:
        r = csv.reader(f, delimiter="\t")
        header = next(r)
        return header, [row for row in r if row]


def fasta(path):
    name, seq = None, []
    for line in open(path):
        line = line.strip()
        if line.startswith(">"):
            if name:
                yield name, "".join(seq)
            name, seq = line[1:], []
        elif line:
            seq.append(line)
    if name:
        yield name, "".join(seq)


def common(run_dir, label):
    s = json.load(open(run_dir / "run_summary.json"))
    LINES.append(f"\n### {label}\n")
    LINES.append(f"Run: `{run_dir.name}` - {s['marker_gene']}, {s['clustering_algo']}, {s['classifier']}, "
                 f"{s['runtime_seconds']} s\n")
    LINES.append("| sample | merged reads | unique amplicons | reads in ASVs/OTUs |\n|---|---|---|---|")
    for name, v in s["samples"].items():
        LINES.append(f"| {name} | {v['merged_or_filtered_reads']} | {v['unique_amplicons']} | {v['reads_in_clusters']} |")
    LINES.append("\n| check | result | detail |\n|---|---|---|")
    for k, ok in s["checks"].items():
        check(f"{label}: {k}", ok, "built-in consistency check (run_summary.json)")
    tax = run_dir / s["tax_assigned_table"]
    check(f"{label}: tax_assigned_table exists", tax.is_file() and tax.stat().st_size > 0, s["tax_assigned_table"])
    check(f"{label}: ASVs/OTUs > 0", s["clusters"] > 0, f"{s['clusters']} clusters, {s['reads_in_clusters']} reads")
    check(f"{label}: taxonomy assigned", s["clusters_with_taxonomy"] > 0,
          f"{s['clusters_with_taxonomy']}/{s['clusters']} clusters, "
          f"{s['reads_with_taxonomy']}/{s['reads_in_clusters']} reads "
          f"({100 * s['reads_with_taxonomy'] / max(s['reads_in_clusters'], 1):.1f} %)")
    return s, tax


def validate_16s_crest(run_dir):
    s, tax = common(run_dir, "16S real data, VSEARCH + crest4 silvamod138pr2")
    h, rows = table(tax)
    ti = h.index("Taxonomy")
    def reads(pred):
        return sum(sum(int(x) for x in r[1:ti]) for r in rows if pred(r[ti]))
    prok = reads(lambda t: "Bacteria" in t or "Archaea" in t)
    chloro = reads(lambda t: "Chloroplast" in t)
    total = max(s["reads_in_clusters"], 1)
    check("16S/crest: reads classified as Bacteria/Archaea or chloroplast 16S", (prok + chloro) / total > 0.9,
          f"Bacteria/Archaea {prok}, Chloroplast {chloro}, of {total} reads "
          f"({100 * (prok + chloro) / total:.1f} %); the rest only 'root; Main genome'")


def validate_16s_dada2(run_dir):
    s, tax = common(run_dir, "16S real data, DADA2 + RDP (DADA2 image)")
    track = run_dir / "dada2" / "dada2_read_tracking.tsv"
    h, rows = table(track)
    detail = "; ".join(f"{r[0]}: " + ", ".join(f"{k} {v}" for k, v in zip(h[1:], r[1:])) for r in rows)
    check("16S/DADA2: read tracking written, non-chimeric reads > 0", all(float(r[-1]) > 0 for r in rows), detail)
    check("16S/DADA2: error-rate plots written", (run_dir / "dada2" / "dada2_errors.pdf").is_file(), "dada2_errors.pdf")


def validate_16s(run_dir, pema):
    s, tax = common(run_dir, "16S real data, Swarm + RDP")
    # PEMA's swarm module test input (tests/data/swarm/all_samples.fa) is the hash_all_samples.fa of a PEMA run on
    # several samples, among which this one (14free14): every amplicon (SHA1 of the merged, QC'd sequence) found
    # here should be in it, with an abundance not above PEMA's total over its samples
    ref = {h: s_ for h, s_ in fasta(pema / "tests" / "data" / "swarm" / "all_samples.fa")}
    ours = {h: s_ for h, s_ in fasta(run_dir / "hash_all_samples.fa")}
    ref_h = {h.rsplit("_", 1)[0]: int(h.rsplit("_", 1)[1]) for h in ref}
    our_h = {h.rsplit("_", 1)[0]: int(h.rsplit("_", 1)[1]) for h in ours}
    shared = set(ref_h) & set(our_h)
    frac = len(shared) / max(len(our_h), 1)
    reads_frac = sum(our_h[h] for h in shared) / max(sum(our_h.values()), 1)
    not_above = sum(1 for h in shared if our_h[h] <= ref_h[h])
    check("16S: amplicons found in PEMA's hash_all_samples (tests/data/swarm/all_samples.fa)",
          frac > 0.99 and reads_frac > 0.99,
          f"{len(shared)}/{len(our_h)} amplicons ({100 * frac:.2f} %), {100 * reads_frac:.2f} % of the reads; "
          f"abundance <= PEMA's multi-sample total for {not_above}/{len(shared)}; PEMA file: {len(ref_h)} amplicons, "
          f"{sum(ref_h.values())} reads (more samples)")
    hashes_ok = all(__import__("hashlib").sha1(seq.encode()).hexdigest() == h.rsplit("_", 1)[0]
                    for h, seq in list(ours.items())[:2000])
    check("16S: amplicon names are SHA1 of their sequence", hashes_ok, "first 2000 amplicons")
    h, rows = table(tax)
    ti = h.index("Taxonomy")
    phyla = {}
    for r in rows:
        parts = [x.strip() for x in r[ti].split(";")]
        key = parts[1] if len(parts) > 1 else parts[0]
        phyla[key] = phyla.get(key, 0) + sum(int(x) for x in r[1:ti])
    top = sorted(phyla.items(), key=lambda kv: -kv[1])[:6]
    bacteria = sum(sum(int(x) for x in r[1:ti]) for r in rows if "Bacteria" in r[ti] or "Archaea" in r[ti])
    check("16S: reads classified as Bacteria/Archaea", bacteria / max(s["reads_in_clusters"], 1) > 0.9,
          f"{bacteria}/{s['reads_in_clusters']}; top phyla: " + ", ".join(f"{k} ({v})" for k, v in top))
    ncbi = run_dir / "ncbi_taxonomy" / "tax_assigned_with_ncbi.tsv"
    if ncbi.is_file():
        nh, nrows = table(ncbi)
        with_id = sum(1 for r in nrows if r[nh.index("ncbi_taxid")])
        check("16S: NCBI Taxonomy mapping", with_id > 0, f"{with_id}/{len(nrows)} ASVs got an NCBI taxid")


def validate_mock(run_dir, data, label):
    s, tax = common(run_dir, label)
    th, truth = table(data / "COI_mock" / "truth.tsv")
    truth = [dict(zip(th, r)) for r in truth]
    h, rows = table(tax)
    ti = h.index("Taxonomy")
    samples = h[1:ti]
    reps = {}
    hash_table = run_dir / ("asvs_contingency_hash.tsv" if s["clustering_algo"] != "vsearch" else "otus_contingency_hash.tsv")
    hh, hrows = table(hash_table)
    seed_of = {r[0]: r[1] for r in hrows}
    rep_file = run_dir / ("asvs_representatives.fa" if s["clustering_algo"] != "vsearch" else "otus_representatives.fa")
    seqs = dict(fasta(rep_file))

    def norm(x):
        return x.strip().replace("_", " ").lower()

    LINES.append("\n| species | expected A / B | found A / B | clusters | representative = true amplicon |\n|---|---|---|---|---|")
    found_species, exact = 0, 0
    found_by_species = {}
    max_dev = 0.0
    for t in truth:
        sp = norm(t["species"])
        hits = [r for r in rows if norm(r[ti].split(";")[-1]) == sp]
        got = [sum(int(r[1 + samples.index(x)]) for r in hits) for x in ("A", "B")]
        exp = [int(t["A"]), int(t["B"])]
        rep_ok = any(seqs.get(seed_of[r[0]]) == t["amplicon"] for r in hits)
        found_species += bool(hits)
        exact += rep_ok
        found_by_species[t["species"]] = (got, exp)
        for g, e in zip(got, exp):
            if e:
                max_dev = max(max_dev, abs(g - e) / e)
        LINES.append(f"| {t['species']} | {exp[0]} / {exp[1]} | {got[0]} / {got[1]} | {len(hits)} | {rep_ok} |")
    LINES.append("")
    names = {norm(t["species"]) for t in truth}
    false_pos = [r for r in rows if r[ti] and norm(r[ti].split(";")[-1]) not in names
                 and r[ti] not in ("No hits", "Unassigned")
                 and len([x for x in r[ti].split(";") if x.strip()]) >= 7]
    fp_reads = sum(sum(int(x) for x in r[1:ti]) for r in false_pos)
    check(f"{label}: all 12 mock species recovered", found_species == len(truth), f"{found_species}/{len(truth)}")
    check(f"{label}: representative sequence = true amplicon (primers removed)", exact == len(truth),
          f"{exact}/{len(truth)}")
    # relative abundance per sample (VSEARCH removes the amplicons seen once before clustering, by design,
    # which loses many reads of the simulated 0.3 %/base errors: absolute counts are only checked for Swarm)
    prop_dev = 0.0
    for i in (0, 1):
        tg = sum(v[0][i] for v in found_by_species.values()) or 1
        te = sum(v[1][i] for v in found_by_species.values()) or 1
        for got, exp in found_by_species.values():
            prop_dev = max(prop_dev, abs(got[i] / tg - exp[i] / te))
    check(f"{label}: per-sample relative abundances within 5 percentage points of truth", prop_dev <= 0.05,
          f"max difference {100 * prop_dev:.2f} points")
    retained = sum(sum(v[0]) for v in found_by_species.values()) / sum(sum(v[1]) for v in found_by_species.values())
    if s["clustering_algo"] == "swarm":
        check(f"{label}: per-species read counts within 15 % of truth", max_dev <= 0.15,
              f"max deviation {100 * max_dev:.1f} %; {100 * retained:.1f} % of the simulated reads in the table")
    else:
        LINES.append(f"| {label}: reads retained (info) | - | {100 * retained:.1f} % of the simulated reads "
                     f"(VSEARCH --minuniquesize 2 drops error-containing singleton amplicons, as in PEMA) |")
    check(f"{label}: no species-level false positives", fp_reads == 0, f"{len(false_pos)} clusters, {fp_reads} reads")


MARKER_RUNS = {
    # run name: (marker, label, classifier database is the one the mock was drawn from)
    "markers_16S_swarm_crest": ("16S", "16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2", True),
    "markers_16S_vsearch_rdp": ("16S", "16S rRNA (Bacteria), VSEARCH + RDP 16S (independent)", False),
    "markers_18S_swarm_crest": ("18S", "18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2", True),
    "markers_ITS_swarm_crest": ("ITS", "ITS (Fungi), Swarm + crest4 unite2025", True),
    "markers_ITS_vsearch_rdp": ("ITS", "ITS (Fungi), VSEARCH + RDP fungalits_unite (independent)", False),
    "markers_12S_swarm_crest": ("12S", "12S rRNA (fish), Swarm + crest4 mitofish", True),
    "markers_12S_swarm_rdp": ("12S", "12S rRNA (fish), Swarm + RDP 12S_v200 (independent)", False),
    "markers_COI_swarm_crest": ("COI", "COI (Metazoa), Swarm + crest4 midori253darn", True),
}


def norm(x):
    """Taxon name for comparisons: no UNITE '|SH...' suffix, spaces, lower case, no numbered variants
    ('Bacillaceae 2' in RDP, 'Bacillaceae6' in SILVA)."""
    x = x.split("|")[0].strip().replace("_", " ").lower()
    return re.sub(r"(?<=[a-z])\s?\d+$", "", x)


def validate_marker(run_dir, data, marker, label, same_db):
    s, tax = common(run_dir, label)
    th, truth = table(data / "markers" / marker / "truth.tsv")
    truth = [dict(zip(th, r)) for r in truth]
    h, rows = table(tax)
    ti = h.index("Taxonomy")
    samples = h[1:ti]
    id_col = "OTU" if s["clustering_algo"] == "vsearch" else "ASV"
    _, hrows = table(run_dir / f"{id_col.lower()}s_contingency_hash.tsv")
    seed_of = {r[0]: r[1] for r in hrows}
    seqs = dict(fasta(run_dir / f"{id_col.lower()}s_representatives.fa"))
    row_of_amp = {seqs.get(seed_of[r[0]]): r for r in rows}

    LINES.append("\n| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |"
                 "\n|---|---|---|---|---|---|")
    found, genus_ok, species_ok, consistent, wrong = 0, 0, 0, 0, []
    got_exp, truth_reads = [], 0
    for t in truth:
        r = row_of_amp.get(t["amplicon"])
        exp = [int(t["A"]), int(t["B"])]
        got = [int(r[1 + samples.index(x)]) for x in ("A", "B")] if r else [0, 0]
        got_exp.append((got, exp))
        truth_reads += sum(got)
        names = [norm(x) for x in r[ti].split(";") if x.strip()] if r else []
        lineage = {norm(x) for x in t["lineage"].split(";")}
        g = norm(t["genus"]) in names
        sp = norm(t["species"]) in names
        deepest = names[-1] if names else ""
        cons = g or (deepest in lineage) or deepest.split(" ")[0] == norm(t["genus"])
        found += bool(r)
        genus_ok += g
        species_ok += sp
        consistent += cons
        if r and not cons and deepest not in ("", "no hits", "unassigned"):
            wrong.append(f"{t['species']} -> {r[ti]}")
        short = "; ".join(x.strip() for x in r[ti].split(";")[-3:]) if r else "(no ASV/OTU)"
        LINES.append(f"| {t['species']} | {exp[0]} / {exp[1]} | {got[0]} / {got[1]} | {short} | "
                     f"{'yes' if g else 'no'} | {'yes' if sp else 'no'} |")
    LINES.append("")
    n = len(truth)
    check(f"{label}: all {n} taxa recovered as an ASV/OTU with the exact true amplicon (primers removed)",
          found == n, f"{found}/{n}")
    prop_dev = 0.0
    for i in (0, 1):
        tg = sum(g[i] for g, _ in got_exp) or 1
        te = sum(e[i] for _, e in got_exp) or 1
        prop_dev = max(prop_dev, max(abs(g[i] / tg - e[i] / te) for g, e in got_exp))
    check(f"{label}: per-sample relative abundances within 5 percentage points of truth", prop_dev <= 0.05,
          f"max difference {100 * prop_dev:.2f} points")
    other = s["reads_in_clusters"] - truth_reads
    check(f"{label}: reads in spurious ASVs/OTUs < 2 %", other / max(s["reads_in_clusters"], 1) < 0.02,
          f"{other} reads in {s['clusters'] - found} other clusters")
    if s["clustering_algo"] == "swarm":
        # 15 %, or 3 binomial standard deviations for the rare taxa (60 reads)
        bad = [(g, e) for gg, ee in got_exp for g, e in zip(gg, ee) if e and abs(g - e) > max(0.15 * e, 3 * e ** 0.5)]
        worst = max(abs(g - e) / e for gg, ee in got_exp for g, e in zip(gg, ee) if e)
        check(f"{label}: per-taxon read counts within 15 % of truth (or 3 SD for < 400 reads)", not bad,
              f"max deviation {100 * worst:.1f} %" + (f"; outside: {bad}" if bad else ""))
    detail = f"{consistent}/{n} consistent" + (f"; disagreements: {'; '.join(wrong)}" if wrong else "")
    if same_db:
        check(f"{label}: no taxonomy conflicting with the truth (deepest assigned rank is in the true lineage)",
              not wrong, detail)
    else:
        check(f"{label}: taxonomy consistent with the truth for >= 75 % of the taxa (independent training set)",
              len(wrong) <= n // 4 and consistent >= 0.75 * n, detail)
    LINES.append(f"| {label}: taxonomic resolution (info) | - | genus {genus_ok}/{n}, species {species_ok}/{n} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--pema-dir", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    a = ap.parse_args()
    runs = {"16S_swarm_rdp": lambda d: validate_16s(d, a.pema_dir),
            "COI_mock_swarm_crest": lambda d: validate_mock(d, a.data, "COI mock, Swarm + crest4"),
            "COI_mock_vsearch_rdp": lambda d: validate_mock(d, a.data, "COI mock, VSEARCH + RDP"),
            "16S_vsearch_crest": validate_16s_crest,
            "16S_dada2_rdp": validate_16s_dada2}
    optional = {"16S_vsearch_crest", "16S_dada2_rdp"} | set(MARKER_RUNS)
    for name, (marker, label, same_db) in MARKER_RUNS.items():
        runs[name] = (lambda m, l, sd: lambda d: validate_marker(d, a.data, m, l, sd))(marker, label, same_db)
    for name, fn in runs.items():
        d = a.results / name
        if name in optional and not d.exists():
            continue
        if not (d / "run_summary.json").is_file():
            LINES.append(f"\n### {name}\n")
            check(f"{name}: run finished", False, "no run_summary.json")
            continue
        fn(d)
    verdict = "ALL CHECKS PASSED" if not FAILED else f"{len(FAILED)} CHECK(S) FAILED: " + "; ".join(FAILED)
    text = "# pema_edna test validation\n\n**" + verdict + "**\n" + "\n".join(LINES) + "\n"
    a.report.write_text(text)
    print(text)
    return 0 if not FAILED else 1


if __name__ == "__main__":
    raise SystemExit(main())
