#!/usr/bin/env python3
"""
Build the test datasets in data/ (used by run_validation.sh / .ps1; runs inside the bmd-bat-edna-pema image).

1. 16S_real/  real 16S V3-V4 reads shipped with PEMA (tests/data/fastp/14free14_*: one sample, 130,200 pairs),
              split into two samples (odd / even read pairs: S1, S2), to exercise the multi-sample tables.
2. COI_mock/  a simulated COI mock community with a known composition (truth.tsv): 12 species of PEMA's
              sanity-check reference database (sanity_check/custom_*/custom_ref_db), 300 bp amplicons with
              Folmer-like primers attached, 2 x 250 bp reads, 0.3 % substitution errors, two samples (A, B).

Usage: python make_test_data.py --pema-dir /pema --out /data [--markers] [--force]
"""
import argparse
import gzip
import random
import re
from pathlib import Path

FWD_PRIMER = "GGTCAACAAATCATAAAGATATTGG"      # LCO1490
REV_PRIMER = "TAAACTTCAGGGTGACCAAAAAATCA"     # HCO2198
READ_LEN = 250
ERROR_RATE = 0.003
COUNTS_A = [3000, 2000, 1500, 1000, 800, 600, 400, 300, 200, 100, 60, 0]
COUNTS_B = [0, 100, 300, 600, 900, 1200, 1500, 1800, 2000, 400, 60, 1000]


def revcomp(s):
    return s[::-1].translate(str.maketrans("ACGTN", "TGCAN"))


def fasta(path):
    name, seq = None, []
    for line in open(path):
        line = line.strip()
        if line.startswith(">"):
            if name:
                yield name, "".join(seq)
            name, seq = line[1:].split()[0], []
        elif line:
            seq.append(line.upper())
    if name:
        yield name, "".join(seq)


def split_real(pema, out):
    src = pema / "tests" / "data" / "fastp"
    d = out / "16S_real"
    d.mkdir(parents=True, exist_ok=True)
    for mate in ("R1", "R2"):
        f_in = gzip.open(src / f"14free14_S357_L001_{mate}_001.fastq.gz", "rt")
        outs = [gzip.open(d / f"S{i}_{mate}.fastq.gz", "wt", compresslevel=4) for i in (1, 2)]
        for n, line in enumerate(f_in):
            outs[(n // 4) % 2].write(line)
        for o in outs:
            o.close()
    print(f"16S_real: S1 and S2 written to {d}")


def mutate(seq, rng):
    s = list(seq)
    for i in range(len(s)):
        if rng.random() < ERROR_RATE:
            s[i] = rng.choice([b for b in "ACGT" if b != s[i]])
    return "".join(s)


def mock_coi(pema, out):
    ref = pema / "sanity_check" / "custom_rdp" / "custom_ref_db"
    tax = {}
    with open(ref / "amvrakikos_species_2019_taxonomy_file.tsv") as f:
        ranks = f.readline().rstrip("\n").split("\t")[1:]
        for line in f:
            cols = line.rstrip("\n").split("\t")
            tax[cols[0]] = cols[1:]
    seqs = dict(fasta(ref / "amvrakikos_species_2019_sequences_file.fasta"))
    frag = {acc: s[30:330] for acc, s in seqs.items() if len(s) >= 360 and set(s[30:330]) <= set("ACGT")}
    # one reference sequence (haplotype) per species, whose fragment no other species has;
    # species of different genera first
    species_of_frag = {}
    for acc, fr in frag.items():
        species_of_frag.setdefault(fr, set()).add(tax[acc][-1])
    rng = random.Random(42)
    by_species = {}
    for acc in sorted(frag):
        if len(species_of_frag[frag[acc]]) == 1:
            by_species.setdefault(tax[acc][-1], []).append(acc)
    species = sorted(by_species)
    rng.shuffle(species)
    chosen, genera = [], set()
    for sp in species:
        acc = rng.choice(by_species[sp])
        if tax[acc][-2] not in genera:
            chosen.append(acc)
            genera.add(tax[acc][-2])
    for sp in species:
        if len(chosen) >= len(COUNTS_A):
            break
        if not any(tax[a][-1] == sp for a in chosen):
            chosen.append(rng.choice(by_species[sp]))
    chosen = chosen[:len(COUNTS_A)]

    d = out / "COI_mock"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "truth.tsv", "w") as t:
        t.write("accession\tspecies\tlineage\tA\tB\tamplicon\n")
        for acc, a, b in zip(chosen, COUNTS_A, COUNTS_B):
            t.write(f"{acc}\t{tax[acc][-1]}\t{';'.join(tax[acc])}\t{a}\t{b}\t{frag[acc]}\n")
    for sample, counts in (("A", COUNTS_A), ("B", COUNTS_B)):
        reads = []
        for acc, n in zip(chosen, counts):
            full = FWD_PRIMER + frag[acc] + revcomp(REV_PRIMER)
            reads += [full] * n
        rng.shuffle(reads)
        q = "F" * READ_LEN
        with gzip.open(d / f"{sample}_R1.fastq.gz", "wt") as r1, gzip.open(d / f"{sample}_R2.fastq.gz", "wt") as r2:
            for i, full in enumerate(reads, start=1):
                r1.write(f"@mock{sample}_{i} 1:N:0:1\n{mutate(full[:READ_LEN], rng)}\n+\n{q}\n")
                r2.write(f"@mock{sample}_{i} 2:N:0:1\n{mutate(revcomp(full)[:READ_LEN], rng)}\n+\n{q}\n")
    print(f"COI_mock: {len(chosen)} species, A={sum(COUNTS_A)} B={sum(COUNTS_B)} read pairs, in {d}")


# ---------------------------------------------------------------------------------------------------------------
# Marker mocks: in-silico PCR on the real reference database of each marker gene
# ---------------------------------------------------------------------------------------------------------------
# primers 5'->3' (IUPAC; inosine written as N), database, lineage filter, amplicon length range
MARKER_MOCKS = {
    "16S": dict(fwd="GTGYCAGCMGCCGCGGTAA", rev="GGACTACNVGGGTWTCTAAT", db="silvamod138pr2", taxon="Bacteria",
                lengths=(240, 270), note="16S V4, 515F-Y / 806R (Earth Microbiome Project)"),
    "18S": dict(fwd="CCAGCASCYGCGGTAATTCC", rev="ACTTTCGTTCTTGATYRA", db="silvamod138pr2", taxon="Metazoa",
                lengths=(330, 420), note="18S V4, TAReuk454FWD1 / TAReukREV3 (Stoeck et al. 2010)"),
    "ITS": dict(fwd="CTTGGTCATTTAGAGGAAGTAA", rev="GCTGCGTTCTTCATCGATGC", db="unite2025", taxon="Fungi",
                lengths=(120, 330), fwd_site=False,
                note="ITS1, ITS1F / ITS2; UNITE sequences start at ITS1, so the amplicon runs from the sequence "
                     "start to the ITS2 site; amplicons shorter than the reads make the reads run into the primers"),
    "12S": dict(fwd="GTCGGTAAAACTCGTGCCAGC", rev="CATAGTGGGGTATCTAATCCCAGTTTG", db="mitofish", taxon="Actinopteri",
                lengths=(150, 190), note="12S, MiFish-U (Miya et al. 2015); amplicons shorter than the reads"),
    "COI": dict(fwd="GGWACWGGWTGAACWGTWTAYCCYCC", rev="TANACYTCNGGRTGNCCRAARAAYCA", db="midori253darn",
                taxon="Metazoa", lengths=(300, 330), note="COI, mlCOIintF / jgHCO2198 (Leray et al. 2013)"),
}
IUPAC = {"A": "A", "C": "C", "G": "G", "T": "T", "R": "AG", "Y": "CT", "S": "CG", "W": "AT", "K": "GT", "M": "AC",
         "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT"}
SPECIES_RE = re.compile(r"^([A-Z][a-z]+)[ _]([a-z]{3,})$")


def iupac_rc(p):
    comp = str.maketrans("ACGTRYSWKMBDHVN", "TGCAYRSWMKVHDBN")
    return p.translate(comp)[::-1]


def iupac_regex(p):
    return re.compile("".join(f"[{IUPAC[c]}]" if len(IUPAC[c]) > 1 else c for c in p))


def crest_lineages(db_dir, name):
    """accession -> lineage (list of names from the root), from the crest4 .tre/.names/.map files."""
    names = {}
    for line in open(db_dir / f"{name}.names"):
        parts = line.rstrip("\n").split(",")
        names[parts[0]] = parts[1]
    parent, groups = {}, [[]]
    tokens = re.findall(r"\(|\)|,|;|[^(),;]+", (db_dir / f"{name}.tre").read_text())
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t == "(":
            groups.append([])
        elif t == ")":
            kids, node = groups.pop(), None
            if i + 1 < len(tokens) and tokens[i + 1] not in "(),;":
                node, i = tokens[i + 1].strip(), i + 1
            for k in kids:
                parent[k] = node
            groups[-1].append(node)
        elif t not in ",;":
            groups[-1].append(t.strip())
        i += 1
    lineage_of = {}
    for line in open(db_dir / f"{name}.map"):
        node, acc = line.rstrip("\n").split(",", 1)
        out = []
        while node is not None:
            out.append(names.get(node, node))
            node = parent.get(node)
        lineage_of[acc] = out[::-1]
    return lineage_of


def ensure_crest_db(dbs, name):
    """Download a crest4 database into <dbs>/crest4 if needed (crest4's own, or PEMA's unite2025)."""
    import os, sys
    target = dbs / "crest4" / name
    if (target / f"{name}.names").is_file():
        return target
    os.environ["CREST4_DIR"] = str(dbs / "crest4")
    if name == "unite2025":
        sys.path.insert(0, "/opt/pema")
        import pema_edna
        pema_edna.download_crest_db({"database": name, "mount_crest_dbs": str(dbs / "crest4"), "download_url": None})
    else:
        from crest4 import databases
        db = getattr(databases, name)
        if not db.downloaded:
            db.download()
    return target


def marker_mock(marker, dbs, out, n_taxa=12):
    cfg = MARKER_MOCKS[marker]
    db_dir = ensure_crest_db(dbs, cfg["db"])
    lineage_of = crest_lineages(db_dir, cfg["db"])
    fwd_re, rev_re = iupac_regex(cfg["fwd"]), iupac_regex(iupac_rc(cfg["rev"]))
    lo, hi = cfg["lengths"]
    species_of_amp, picks = {}, {}
    for acc, seq in fasta(db_dir / f"{cfg['db']}.fasta"):
        seq = seq.replace("U", "T")
        if cfg.get("fwd_site", True):
            m1 = fwd_re.search(seq)
            if not m1:
                continue
            start = m1.end()
        else:
            # sequences trimmed at the primer site (UNITE) may still start with the end of the forward primer
            start = 0
            for k in range(len(cfg["fwd"]), 7, -1):
                if iupac_regex(cfg["fwd"][-k:]).match(seq):
                    start = k
                    break
        m2 = rev_re.search(seq, start)
        if not m2:
            continue
        amp = seq[start:m2.start()]
        if not (lo <= len(amp) <= hi) or set(amp) - set("ACGT"):
            continue
        lin = lineage_of.get(acc)
        if not lin:
            continue
        if re.match(r"^SH\d+\.\d+FU$", lin[-1]):          # UNITE: the species hypothesis is the last node
            lin = lin[:-1]
        sp = lin[-1].replace("_", " ")
        species_of_amp.setdefault(amp, set()).add(sp)
        m = SPECIES_RE.match(lin[-1])
        if m and cfg["taxon"] in lin and len(lin) >= 3 and lin[-2].replace("_", " ") == m.group(1):
            picks.setdefault(sp, []).append((acc, amp, lin))

    rng = random.Random(f"{marker}-42")
    species = sorted(sp for sp, lst in picks.items() if any(len(species_of_amp[a]) == 1 for _, a, _ in lst))
    rng.shuffle(species)
    chosen, genera, amps = [], set(), set()
    for sp in species:
        options = [x for x in picks[sp] if len(species_of_amp[x[1]]) == 1 and x[1] not in amps]
        if not options:
            continue
        acc, amp, lin = rng.choice(sorted(options))
        if lin[-2] in genera:
            continue
        chosen.append((acc, sp, lin, amp))
        genera.add(lin[-2])
        amps.add(amp)
        if len(chosen) == n_taxa:
            break
    if len(chosen) < n_taxa:
        raise SystemExit(f"{marker}: only {len(chosen)} suitable taxa found in {cfg['db']}")

    d = out / "markers" / marker
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "truth.tsv", "w") as t:
        t.write("accession\tspecies\tgenus\tlineage\tA\tB\tamplicon\n")
        for (acc, sp, lin, amp), a, b in zip(chosen, COUNTS_A, COUNTS_B):
            t.write(f"{acc}\t{sp}\t{lin[-2].replace('_', ' ')}\t{';'.join(lin)}\t{a}\t{b}\t{amp}\n")
    (d / "README.txt").write_text(f"{marker} mock: {cfg['note']}\nreference database: crest4 {cfg['db']}\n"
                                  f"primers: {cfg['fwd']} / {cfg['rev']}\n")

    def primer_instance(p):                              # a degenerate primer: one variant per read
        return "".join(rng.choice(IUPAC[c]) for c in p)

    q = "F" * READ_LEN
    for sample, counts in (("A", COUNTS_A), ("B", COUNTS_B)):
        reads = [amp for (_, _, _, amp), n in zip(chosen, counts) for _ in range(n)]
        rng.shuffle(reads)
        with gzip.open(d / f"{sample}_R1.fastq.gz", "wt") as r1, gzip.open(d / f"{sample}_R2.fastq.gz", "wt") as r2:
            for i, amp in enumerate(reads, start=1):
                full = primer_instance(cfg["fwd"]) + amp + revcomp(primer_instance(cfg["rev"]))
                # reads longer than the amplicon run into the opposite primer and then into the adapter
                s1 = (full + "AGATCGGAAGAGCACACGTCTGAACTCCAGTCA" + "A" * READ_LEN)[:READ_LEN]
                s2 = (revcomp(full) + "AGATCGGAAGAGCGTCGTGTAGGGAAAGAGTGT" + "A" * READ_LEN)[:READ_LEN]
                r1.write(f"@{marker}{sample}_{i} 1:N:0:1\n{mutate(s1, rng)}\n+\n{q}\n")
                r2.write(f"@{marker}{sample}_{i} 2:N:0:1\n{mutate(s2, rng)}\n+\n{q}\n")
    print(f"{marker} mock: {len(chosen)} taxa from {cfg['db']} "
          f"(amplicons {min(len(c[3]) for c in chosen)}-{max(len(c[3]) for c in chosen)} bp), in {d}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pema-dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--markers", nargs="*", default=None, metavar="MARKER",
                    help=f"also build the marker mocks from the reference databases ({', '.join(MARKER_MOCKS)}; "
                         "no value = all); needs --dbs")
    ap.add_argument("--dbs", type=Path, default=Path("/data/dbs"), help="database cache (crest4/ and rdp/ inside)")
    ap.add_argument("--force", action="store_true", help="rebuild datasets that already exist (they are deterministic)")
    a = ap.parse_args()

    def todo(path, done_file):
        if (path / done_file).is_file() and not a.force:
            print(f"{path}: exists, kept (--force to rebuild)")
            return False
        return True

    if todo(a.out / "16S_real", "S2_R2.fastq.gz"):
        split_real(a.pema_dir, a.out)
    if todo(a.out / "COI_mock", "B_R2.fastq.gz"):
        mock_coi(a.pema_dir, a.out)
    if a.markers is not None:
        for marker in (a.markers or list(MARKER_MOCKS)):
            if todo(a.out / "markers" / marker, "B_R2.fastq.gz"):
                marker_mock(marker, a.dbs, a.out)
