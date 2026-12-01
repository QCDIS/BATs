#!/usr/bin/env python3
"""
Synthetic test data for edna_biodiversity.py (deterministic, no network).

Writes, under --out (default data/biodiversity_synthetic):
  synthetic_run/                 a PEMA-like output folder of a 12S fish survey (crest4 layout):
      crest_assignment/tax_assigned_table.tsv, crest_assignment/search.hits (BLAST format),
      asvs_contingency_hash.tsv, asvs_representatives.fa, parameters_used.json, run_summary.json
  metadata.csv                   6 samples at 3 North Sea sites (coordinates, date, depth, site, ecosystem)
  truth.tsv                      the design: ASV -> species, expected rank resolution, best-hit identity
  metadata_mock_AB.csv           made-up coordinates for the samples A/B of PEMA's validation mocks
                                 (markers_12S_swarm_crest, COI_mock_swarm_crest)
  protected_mini.csv, species_mini.csv   small extracts in the format of the EU protected list and of the
                                 MPA Europe species list (for the unit tests; the real lists are used if mounted)

Usage: python make_biodiversity_data.py [--out DIR]
"""
import argparse
import csv
import hashlib
import json
import random
from pathlib import Path

SAMPLES = ["S01", "S02", "S03", "S04", "S05", "S06"]
METADATA = [
    # sample, lat, lon, date, depth, site, ecosystem
    ("S01", 54.7512, 2.2031, "2025-06-03", 25, "Dogger Bank", "offshore sandbank"),
    ("S02", 54.6833, 2.4167, "2025-06-03", 30, "Dogger Bank", "offshore sandbank"),
    ("S03", 52.3021, 3.0144, "2025-06-10", 20, "Southern Bight", "coastal shelf"),
    ("S04", 52.1488, 3.2203, "2025-06-10", 22, "Southern Bight", "coastal shelf"),
    ("S05", 53.4502, 5.6011, "2025-06-17", 5, "Wadden Sea", "estuary"),
    ("S06", 53.3950, 5.8012, "2025-06-17", 4, "Wadden Sea", "estuary"),
]
ROOT = "root; Cellular organisms; Eukaryota; Amorphea; Metazoa; Chordata"
ACT = ROOT + "; Actinopteri"
# id, lineage (crest4/MitoFish style), species (truth), deepest rank, identity %, reads per sample S01..S06
ASVS = [
    ("ASV_1", ACT + "; Gadiformes; Gadidae; Gadus; Gadus morhua", "Gadus morhua", "species", 100.0,
     [820, 640, 120, 90, 0, 0]),
    ("ASV_2", ACT + "; Clupeiformes; Clupeidae; Clupea; Clupea harengus", "Clupea harengus", "species", 100.0,
     [910, 1100, 1300, 1250, 400, 380]),
    ("ASV_3", ACT + "; Pleuronectiformes; Pleuronectidae; Pleuronectes; Pleuronectes platessa",
     "Pleuronectes platessa", "species", 99.4, [300, 280, 520, 610, 700, 650]),
    ("ASV_4", ACT + "; Scombriformes; Scombridae; Scomber; Scomber scombrus", "Scomber scombrus", "species", 100.0,
     [450, 500, 300, 0, 0, 0]),
    ("ASV_5", ACT + "; Gadiformes; Gadidae; Merlangius; Merlangius merlangus", "Merlangius merlangus", "species",
     100.0, [260, 300, 410, 380, 120, 90]),
    ("ASV_6", ACT + "; Pleuronectiformes; Soleidae; Solea; Solea solea", "Solea solea", "species", 99.4,
     [0, 0, 350, 400, 600, 720]),
    ("ASV_7", ACT + "; Perciformes; Ammodytidae; Ammodytes; Ammodytes tobianus", "Ammodytes tobianus", "species",
     100.0, [700, 820, 90, 60, 30, 0]),
    ("ASV_8", ACT + "; Clupeiformes; Alosidae; Alosa; Alosa fallax", "Alosa fallax", "species", 100.0,
     [0, 0, 0, 25, 210, 260]),
    ("ASV_9", ACT + "; Anguilliformes; Anguillidae; Anguilla; Anguilla anguilla", "Anguilla anguilla", "species",
     100.0, [0, 0, 0, 0, 1, 45]),                     # 1 read in S05: below min_reads 2
    ("ASV_10", ROOT + "; Chondrichthyes; Rajiformes; Rajidae; Raja; Raja clavata", "Raja clavata", "species", 99.4,
     [3, 40, 55, 0, 0, 0]),                           # 3 reads in S01 (< 0.1 % of the sample)
    ("ASV_11", ROOT + "; Mammalia; Artiodactyla; Phocoenidae; Phocoena; Phocoena phocoena", "Phocoena phocoena",
     "species", 100.0, [0, 12, 0, 30, 0, 0]),
    ("ASV_12", "root; Cellular organisms; Eukaryota; Amorphea; Metazoa; Mollusca; Bivalvia; Mytilida; Mytilidae; "
               "Mytilus; Mytilus edulis", "Mytilus edulis", "species", 98.8, [0, 0, 150, 220, 900, 1100]),
    ("ASV_13", ACT + "; Gadiformes; Gadidae; Gadus; Gadus morhua", "Gadus morhua", "species", 99.4,
     [80, 60, 0, 10, 0, 0]),                          # second ASV of cod: summed with ASV_1
    ("ASV_14", ACT + "; Perciformes; Ammodytidae; Hyperoplus", "", "genus", 98.2, [150, 200, 0, 0, 0, 0]),
    ("ASV_15", ACT + "; Lophiiformes; Lophiidae; Lophius; Lophius piscatorius", "Lophius piscatorius", "species",
     88.1, [40, 35, 0, 0, 0, 0]),                     # poor hit: removed by --min-identity 97
    ("ASV_16", ACT + "; Gobiiformes; Gobiidae", "", "family", 97.0, [10, 20, 200, 180, 450, 520]),
    ("ASV_17", "No hits", "", "none", None, [5, 0, 12, 8, 20, 9]),
]
MIFISH_F, MIFISH_R = "GTCGGTAAAACTCGTGCCAGC", "CATAGTGGGGTATCTAATCCCAGTTTG"


def make_synthetic(out):
    out = Path(out)
    run = out / "synthetic_run"
    (run / "crest_assignment").mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261201)
    seqs = {}
    for asv in ASVS:
        seq = "".join(rng.choice("ACGT") for _ in range(170))
        seqs[asv[0]] = (hashlib.sha1(seq.encode()).hexdigest(), seq)
    with open(run / "crest_assignment" / "tax_assigned_table.tsv", "w", newline="") as f:
        f.write("\t".join(["ASV"] + SAMPLES + ["Taxonomy"]) + "\n")
        for a in ASVS:
            f.write("\t".join([a[0]] + [str(x) for x in a[5]] + [a[1]]) + "\n")
    with open(run / "asvs_contingency_hash.tsv", "w", newline="") as f:
        f.write("\t".join(["ASV", "Seed"] + SAMPLES) + "\n")
        for a in ASVS:
            f.write("\t".join([a[0], seqs[a[0]][0]] + [str(x) for x in a[5]]) + "\n")
    with open(run / "asvs_contingency_table.tsv", "w", newline="") as f:
        f.write("\t".join(["ASV"] + SAMPLES) + "\n")
        for a in ASVS:
            f.write("\t".join([a[0]] + [str(x) for x in a[5]]) + "\n")
    with open(run / "asvs_representatives.fa", "w", newline="") as f:
        for a in ASVS:
            f.write(f">{seqs[a[0]][0]}\n{seqs[a[0]][1]}\n")
    with open(run / "crest_assignment" / "search.hits", "w", newline="") as f:
        for a in ASVS:
            if a[4] is None:
                continue
            h = seqs[a[0]][0]
            f.write(f"# BLASTN 2.17.0+\n# Query: {h}\n# Database: synthetic\n# 2 hits found\n")
            nident = round(170 * a[4] / 100.0)
            f.write(f"{h}\tREF{a[0]}\t{2 * nident - 20}\t170\t{nident}\n")
            f.write(f"{h}\tREF{a[0]}b\t{2 * nident - 40}\t170\t{nident - 3}\n")
    params = {"marker_gene": "12S", "clustering_algo": "swarm", "classifier": "crest", "min_oligotons": 1,
              "outdir": str(run), "crest": {"database": "mitofish", "search_algo": "blast"},
              "cutadapt": {"enabled": True, "forward_primer": MIFISH_F, "reverse_primer": MIFISH_R}}
    (run / "parameters_used.json").write_text(json.dumps(params, indent=2))
    total = sum(sum(a[5]) for a in ASVS)
    summary = {"pema_edna_version": "synthetic", "marker_gene": "12S", "clustering_algo": "swarm",
               "classifier": "crest", "clusters": len(ASVS), "reads_in_clusters": total,
               "tax_assigned_table": "crest_assignment/tax_assigned_table.tsv", "all_checks_passed": True}
    (run / "run_summary.json").write_text(json.dumps(summary, indent=2))

    with open(out / "metadata.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "latitude", "longitude", "date", "depth", "site", "ecosystem"])
        w.writerows(METADATA)
    with open(out / "truth.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["asv", "species", "deepest_rank", "best_hit_identity"] + SAMPLES)
        for a in ASVS:
            w.writerow([a[0], a[2], a[3], "" if a[4] is None else a[4]] + a[5])
    with open(out / "metadata_mock_AB.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sample", "decimalLatitude", "decimalLongitude", "eventDate", "depth", "site", "ecosystem",
                    "remarks"])
        w.writerow(["A", 52.4501, 4.3502, "2025-05-20", 12, "Station A", "coastal",
                    "made-up position for the PEMA validation mock"])
        w.writerow(["B", 51.9020, 2.9033, "2025-05-21", 35, "Station B", "offshore",
                    "made-up position for the PEMA validation mock"])
    # extracts in the format of the real lists (values copied from them, 2026-11-30)
    with open(out / "protected_mini.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["aphiaid", "scientific_name", "name_as_listed", "group", "hd_annex", "bd_annex_i", "ospar",
                    "barcelona_annex", "helcom_category", "other_lists", "has_mpaeu_sdm", "mpaeu_taxonid",
                    "gbif_scientific_name"])
        w.writerow([126436, "Gadus morhua", "Gadus morhua", "fish", "", "False", "True", "", "EN", "", "True",
                    126436, "Gadus morhua Linnaeus, 1758"])
        w.writerow([126415, "Alosa fallax", "Alosa fallax", "fish", "II;V", "False", "False", "III", "", "", "True",
                    126415, ""])
        w.writerow([126281, "Anguilla anguilla", "Anguilla anguilla", "fish", "", "False", "True", "III", "CR", "",
                    "True", 126281, ""])
        w.writerow([105883, "Raja clavata", "Raja clavata", "fish", "", "False", "True", "", "VU", "", "True",
                    105883, ""])
        w.writerow([137117, "Phocoena phocoena", "Phocoena phocoena", "mammal", "II;IV", "False", "True", "II", "CR",
                    "", "True", 137117, ""])
        w.writerow([127380, "Hippocampus hippocampus", "Hippocampus hippocampus", "fish", "", "False", "True", "II",
                    "", "", "True", 127380, ""])
    with open(out / "species_mini.csv", "w", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC)
        w.writerow(["AphiaID", "species", "kingdom", "phylum", "class", "order", "family", "genus", "possibleLicense"])
        for aid, sp in [(126436, "Gadus morhua"), (126417, "Clupea harengus"), (127143, "Pleuronectes platessa"),
                        (127023, "Scomber scombrus"), (126438, "Merlangius merlangus"), (127160, "Solea solea"),
                        (140480, "Mytilus edulis")]:
            w.writerow([aid, sp, "Animalia", "", "", "", "", sp.split()[0], "CC-BY-NC"])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="data/biodiversity_synthetic")
    a = ap.parse_args()
    print(f"synthetic data written to {make_synthetic(a.out)}")
