"""
Unit and end-to-end tests of edna_biodiversity.py (offline, synthetic data; run with --network none).

    docker run --rm --name bmd-bat-edna-pema --network none -v ${PWD}:/app -w /app --entrypoint python \
        bmd-bat-edna-pema:1.0.0 -m pytest -q tests/test_edna_biodiversity.py

The real reference lists are used when the sibling BAT folders are mounted (EDNA_BIO_TEST_PROTECTED_LIST /
EDNA_BIO_TEST_SPECIES_LIST, or ../BAT-eu_protected_marine_lists and ../BAT-SDM_MPAEU next to this BAT).
"""
import csv
import json
import math
import os
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import edna_biodiversity as eb  # noqa: E402
import make_biodiversity_data as mk  # noqa: E402


def read(path, delimiter="\t"):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


@pytest.fixture(scope="module")
def data(tmp_path_factory):
    return mk.make_synthetic(tmp_path_factory.mktemp("synthetic"))


@pytest.fixture(scope="module")
def full_run(data, tmp_path_factory):
    out = tmp_path_factory.mktemp("full")
    code = eb.main(["--input", str(data / "synthetic_run"), "--outdir", str(out),
                    "--metadata", str(data / "metadata.csv"),
                    "--protected-list", str(data / "protected_mini.csv"),
                    "--species-list", str(data / "species_mini.csv")], environ={})
    return code, out


# ------------------------------------------------------------------ diversity maths
def test_alpha_metrics_by_hand():
    m = eb.alpha_metrics([1, 1, 2, 0])
    assert m["reads"] == 4 and m["richness"] == 3
    assert m["shannon"] == pytest.approx(-(2 * 0.25 * math.log(0.25) + 0.5 * math.log(0.5)))
    assert m["simpson"] == pytest.approx(1 - (0.0625 * 2 + 0.25))
    assert m["inverse_simpson"] == pytest.approx(1 / 0.375)
    assert m["chao1"] == pytest.approx(3 + 2 * 1 / (2 * (1 + 1)))   # S + F1(F1-1)/(2(F2+1))
    assert m["goods_coverage"] == pytest.approx(0.5)
    assert m["pielou_evenness"] == pytest.approx(m["shannon"] / math.log(3))
    assert math.isnan(eb.alpha_metrics([0, 0])["shannon"])


def test_beta_distances():
    assert eb.bray_curtis([10, 0], [0, 5]) == pytest.approx(1.0)
    assert eb.bray_curtis([2, 2], [20, 20]) == pytest.approx(0.0)          # on proportions
    assert eb.bray_curtis([3, 1], [1, 3]) == pytest.approx(0.5)
    assert eb.jaccard([1, 1, 0], [0, 4, 4]) == pytest.approx(1 - 1 / 3)
    assert eb.jaccard([1, 0], [1, 0]) == 0.0


def test_pcoa_reproduces_euclidean_distances():
    pts = [(0, 0), (3, 0), (0, 4), (3, 4), (1, 1)]
    d = [[math.dist(a, b) for b in pts] for a in pts]
    coords, expl, neg = eb.pcoa(d)
    assert len(coords[0]) == 2 and neg == pytest.approx(0, abs=1e-9)
    assert sum(expl) == pytest.approx(100)
    for i in range(5):
        for j in range(5):
            assert math.dist(coords[i], coords[j]) == pytest.approx(d[i][j], abs=1e-9)


def test_rarefaction():
    samples, mat = eb.rarefy_counts([[50, 5], [30, 0], [20, 10]], ["a", "b"], 10, seed=1)
    assert samples == ["a", "b"] and [sum(r[k] for r in mat) for k in range(2)] == [10, 10]
    assert mat[1][1] == 0                               # never more reads than in the sample
    samples, _ = eb.rarefy_counts([[50, 5], [30, 0]], ["a", "b"], 20, seed=1)
    assert samples == ["a"]
    curve = dict(eb.expected_richness([5, 3, 1, 1], [1, 2, 10]))
    assert curve[1] == pytest.approx(1) and curve[10] == pytest.approx(4)
    assert 1 < curve[2] < 2


# ------------------------------------------------------------------ taxonomy parsing
@pytest.mark.parametrize("lineage, expected", [
    ("root; Cellular organisms; Eukaryota; Amorphea; Metazoa; Chordata; Actinopteri; Siluriformes; Plotosidae; "
     "Plotosus; Plotosus canius",
     dict(domain="Eukaryota", kingdom="Metazoa", phylum="Chordata", class_="Actinopteri", order="Siluriformes",
          family="Plotosidae", genus="Plotosus", species="Plotosus canius")),
    ("root; Main genome; Bacteria; Bacteria (superkingdom); FCB group; Bacteroidota; Bacteroidia; "
     "Flavobacteriales; Flavobacteriaceae; Robiginitalea",
     dict(domain="Bacteria", phylum="Bacteroidota", class_="Bacteroidia", order="Flavobacteriales",
          family="Flavobacteriaceae", genus="Robiginitalea")),
    ("root; Eukaryota; Annelida; Polychaeta; Orbiniidae; Orbiniidae; Naineris; Naineris_laevigata",
     dict(domain="Eukaryota", phylum="Annelida", class_="Polychaeta", family="Orbiniidae", genus="Naineris",
          species="Naineris laevigata")),
    ("meta; Fungi; Basidiomycota; Agaricomycetes; Russulales; Hericiaceae; Pseudowrightoporia; "
     "Pseudowrightoporia_hamata; SH0002007.10FU",
     dict(kingdom="Fungi", phylum="Basidiomycota", class_="Agaricomycetes", order="Russulales",
          family="Hericiaceae", genus="Pseudowrightoporia", species="Pseudowrightoporia hamata")),
    ("root; Main genome; Eukaryota; Amorphea; Metazoa; Arthropoda; Ellipura; Collembola",
     dict(domain="Eukaryota", kingdom="Metazoa", phylum="Arthropoda", class_="Ellipura")),
    ("root; Eukaryota; Chordata; Actinopteri; Gadiformes; Gadidae; Gadus; Gadus sp.",
     dict(domain="Eukaryota", phylum="Chordata", class_="Actinopteri", order="Gadiformes", family="Gadidae",
          genus="Gadus")),
    ("No hits", {}),
    ("Unassigned", {}),
])
def test_heuristic_ranks(lineage, expected):
    expected = {k.rstrip("_"): v for k, v in expected.items()}
    assert eb.parse_lineage_heuristic(lineage) == expected


def test_rank_labels():
    labels = "-,domain,phylum,class,order,family,genus,species".split(",")
    r = eb.parse_lineage_labels("root; Eukaryota; Annelida; Polychaeta; Orbiniidae; Orbiniidae; Naineris; "
                                "Naineris_laevigata", labels)
    assert r == {"domain": "Eukaryota", "phylum": "Annelida", "class": "Polychaeta", "order": "Orbiniidae",
                 "family": "Orbiniidae", "genus": "Naineris", "species": "Naineris laevigata"}
    # epithet-only species column is joined to the genus
    r = eb.parse_lineage_labels("Animalia; Chordata; Gadus; morhua", ["kingdom", "phylum", "genus", "species"])
    assert r["species"] == "Gadus morhua"


def test_rdp_assignments(tmp_path):
    f = tmp_path / "rdp.txt"
    f.write_text("h1\t\tr__cellularOrganisms\tcellularOrganisms\t1.0\tsk__Eukaryota\tsuperkingdom\t1.0\t"
                 "k__Metazoa\tkingdom\t1.0\tp__Chordata\tphylum\t1.0\tc__Actinopteri\tclass\t1.0\t"
                 "o__Siluriformes\torder\t0.79\tf__Sisoridae\tfamily\t0.17\n"
                 "h2\t\tRoot\trootrank\t1.0\tFungi\tdomain\t1.0\tAscomycota\tphylum\t0.9\n")
    rdp = eb.read_rdp_assignments(f, 0.8)
    names, ranks, confs = rdp["h1"]
    assert names == ["Eukaryota", "Metazoa", "Chordata", "Actinopteri"]         # stops at order (0.79 < 0.8)
    assert ranks == {"domain": "Eukaryota", "kingdom": "Metazoa", "phylum": "Chordata", "class": "Actinopteri"}
    assert confs["phylum"] == 1.0
    assert rdp["h2"][1] == {"kingdom": "Fungi", "phylum": "Ascomycota"}


def test_crest_identity(tmp_path):
    f = tmp_path / "hits"
    f.write_text("# BLASTN\nq1\tA\t300\t150\t150\nq1\tB\t310\t160\t152\n"
                 "q2\tC\t98.4\t186\t3\t0\t1\t186\t1\t1518\t-1\t0\nq2\tD\t99.5\t186\t1\t0\t1\t186\t1\t1518\t-1\t0\n")
    ident = eb.read_crest_identity(f)
    assert ident["q1"] == pytest.approx(95.0)       # BLAST: hit with the highest bit-score, 152/160
    assert ident["q2"] == pytest.approx(99.5)       # VSEARCH blast6out: highest identity


# ------------------------------------------------------------------ parameters and exit codes
def test_precedence_cli_env_config(tmp_path):
    cfg = tmp_path / "c.yaml"
    cfg.write_text("input: from_config\nmin_reads: 7\ntop_taxa: 5\nplots: false\n")
    args = eb.build_parser().parse_args(["--config", str(cfg), "--min-reads", "3"])
    p = eb.resolve_params(args, environ={"EDNA_BIO_MIN_READS": "9", "EDNA_BIO_TOP_TAXA": "6",
                                         "EDNA_BIO_RAREFY": "min"})
    assert p["input"] == "from_config" and p["min_reads"] == 3 and p["top_taxa"] == 6
    assert p["plots"] is False and p["rarefy"] == "min"
    p = eb.resolve_params(eb.build_parser().parse_args([]), environ={"EDNA_BIO_INPUT": "x", "EDNA_BIO_PLOTS": "no"})
    assert p["input"] == "x" and p["plots"] is False


@pytest.mark.parametrize("argv", [
    ["--input", "x", "--rarefy", "abc"],
    ["--input", "x", "--min-reads", "0"],
    ["--input", "x", "--min-confidence", "1.5"],
    ["--input", "x", "--detection-rank", "family"],
    ["--input", "x", "--plot-ranks", "phylum,tribe"],
    ["--input", "x", "--top-taxa", "12"],
    ["--input", "x", "--min-reads", "two"],
    [],                                   # input missing
    ["--unknown-option"],                 # argparse
])
def test_bad_options_exit_2(argv, tmp_path):
    assert eb.main(argv + ["--outdir", str(tmp_path)], environ={}) == eb.EXIT_OPTION


def test_missing_input_exit_1(tmp_path, capsys):
    assert eb.main(["--input", str(tmp_path / "nope"), "--outdir", str(tmp_path / "o")], environ={}) == 1
    assert "ERROR input:" in capsys.readouterr().err


def test_bad_metadata_exit_1(data, tmp_path, capsys):
    bad = tmp_path / "meta.csv"
    bad.write_text("sample,lat,lon\nS01,95.0,2.0\n")
    assert eb.main(["--input", str(data / "synthetic_run"), "--outdir", str(tmp_path / "o"),
                    "--metadata", str(bad), "--no-plots"], environ={}) == 1
    assert "out of range" in capsys.readouterr().err


def test_print_config(capsys):
    assert eb.main(["--input", "x", "--print-config"], environ={}) == 0
    assert json.loads(capsys.readouterr().out)["min_reads"] == 2


# ------------------------------------------------------------------ end to end on the synthetic survey
def test_full_run_outputs(full_run):
    code, out = full_run
    assert code == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["all_checks_passed"] and s["units"]["n"] == 17
    for f in ["asv_taxonomy_ranks.tsv", "composition/species_counts.tsv", "composition/phylum_relative_abundance.tsv",
              "diversity/alpha_diversity.tsv", "diversity/beta_braycurtis.tsv", "diversity/pcoa_braycurtis.tsv",
              "diversity/rarefaction_curves.tsv", "detection/species_presence_absence.tsv",
              "detection/species_detections.tsv", "detection/protected_species_detected.tsv",
              "occurrence/occurrences_dwc.csv", "occurrence/dna_derived_data.csv",
              "occurrence/sdm_presence_points.csv", "summary.csv", "edna_biodiversity.log"]:
        assert (out / f).is_file(), f
    if s["plots"]:
        assert {"plots/composition_phylum.png", "plots/alpha_diversity.png", "plots/pcoa_braycurtis.png"} \
            <= set(s["plots"])


def test_composition_sums(full_run, data):
    _, out = full_run
    rows = read(out / "composition" / "phylum_counts.tsv")
    by = {r["taxon"]: r for r in rows}
    totals = {s: sum(a[5][i] for a in mk.ASVS) for i, s in enumerate(mk.SAMPLES)}
    for s in mk.SAMPLES:
        assert sum(int(r[s]) for r in rows) == totals[s]
    assert int(by["Mollusca"]["S06"]) == 1100 and int(by[eb.UNASSIGNED]["S05"]) == 20
    rel = read(out / "composition" / "species_relative_abundance.tsv")
    for s in mk.SAMPLES:
        assert sum(float(r[s]) for r in rel) == pytest.approx(100, abs=1e-3)


def test_detections(full_run):
    _, out = full_run
    pa = {r["species"]: r for r in read(out / "detection" / "species_presence_absence.tsv")}
    assert pa["Gadus morhua"]["S04"] == "1"                     # 0 + 10 reads from two ASVs
    assert pa["Anguilla anguilla"]["S05"] == "0" and pa["Anguilla anguilla"]["S06"] == "1"   # 1 read < min_reads
    assert pa["Raja clavata"]["S01"] == "1"
    assert "Hyperoplus" not in pa                                # genus only
    reads = {r["species"]: r for r in read(out / "detection" / "species_reads.tsv")}
    assert int(reads["Gadus morhua"]["S01"]) == 900 and reads["Gadus morhua"]["n_asvs"] == "2"
    det = {r["scientificName"]: r for r in read(out / "detection" / "species_detections.tsv")}
    assert len(det) == 13
    assert det["Gadus morhua"]["protected"] == "true" and "OSPAR" in det["Gadus morhua"]["protection_lists"]
    assert det["Clupea harengus"]["protected"] == "false" and det["Clupea harengus"]["aphia_id"] == "126417"
    assert det["Alosa fallax"]["protection_lists"].startswith("HD Annex II;V")
    assert det["Lophius piscatorius"]["mean_best_hit_identity"] == "88.24"
    prot = {r["detected_name"] for r in read(out / "detection" / "protected_species_detected.tsv")}
    assert prot == {"Gadus morhua", "Alosa fallax", "Anguilla anguilla", "Raja clavata", "Phocoena phocoena"}


def test_occurrences_darwin_core(full_run):
    _, out = full_run
    occ = read(out / "occurrence" / "occurrences_dwc.csv", ",")
    pa = read(out / "detection" / "species_presence_absence.tsv")
    assert len(occ) == sum(int(r["n_samples_detected"]) for r in pa)
    cod = [r for r in occ if r["scientificName"] == "Gadus morhua" and r["eventID"] == "S01"][0]
    assert cod["decimalLatitude"] == "54.7512" and cod["decimalLongitude"] == "2.2031"
    assert cod["eventDate"] == "2025-06-03" and cod["minimumDepthInMeters"] == "25"
    assert cod["scientificNameID"] == "urn:lsid:marinespecies.org:taxname:126436"
    assert cod["organismQuantity"] == "900" and cod["kingdom"] == "Animalia" and cod["basisOfRecord"] == "MaterialSample"
    assert cod["locality"] == "Dogger Bank" and cod["habitat"] == "offshore sandbank"
    dna = {r["occurrenceID"]: r for r in read(out / "occurrence" / "dna_derived_data.csv", ",")}
    assert dna[cod["occurrenceID"]]["target_gene"] == "12S" and len(dna[cod["occurrenceID"]]["DNA_sequence"]) == 170
    assert dna[cod["occurrenceID"]]["asv_ids"] == "ASV_1;ASV_13"
    pts = read(out / "occurrence" / "sdm_presence_points.csv", ",")
    assert len(pts) == len(occ)


def test_alpha_and_beta_values(full_run):
    _, out = full_run
    alpha = {r["sample"]: r for r in read(out / "diversity" / "alpha_diversity.tsv")}
    col = [a[5][0] for a in mk.ASVS]
    ref = eb.alpha_metrics(col)
    assert float(alpha["S01"]["shannon"]) == pytest.approx(ref["shannon"], rel=1e-5)
    assert int(alpha["S01"]["richness"]) == sum(1 for x in col if x)
    assert alpha["S05"]["ecosystem"] == "estuary"
    bc = {r["sample"]: r for r in read(out / "diversity" / "beta_braycurtis.tsv")}
    c5, c6 = [a[5][4] for a in mk.ASVS], [a[5][5] for a in mk.ASVS]
    assert float(bc["S05"]["S06"]) == pytest.approx(eb.bray_curtis(c5, c6), abs=1e-6)
    # estuary samples are more similar to each other than to the offshore ones
    assert float(bc["S05"]["S06"]) < float(bc["S05"]["S01"])


def test_thresholds_and_rarefaction(data, tmp_path):
    out = tmp_path / "strict"
    code = eb.main(["--input", str(data / "synthetic_run"), "--outdir", str(out), "--no-plots",
                    "--min-identity", "97", "--min-relative-abundance", "0.1", "--rarefy", "min",
                    "--diversity-level", "species"], environ={})
    assert code == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["detection"]["excluded_asvs"]["below_min_identity"] == 1
    pa = {r["species"]: r for r in read(out / "detection" / "species_presence_absence.tsv")}
    assert "Lophius piscatorius" not in pa
    assert pa["Raja clavata"]["S01"] == "0"                     # 3 reads = 0.08 % of S01
    depth = s["diversity"]["info"]["rarefaction_depth"]
    assert depth == min(sum(a[5][i] for a in mk.ASVS if a[3] == "species" and a[4] is not None)
                        for i in range(6))
    assert all(v["alpha"]["reads"] == depth for v in s["samples"].values())


def test_generic_table_without_run_folder(tmp_path):
    t = tmp_path / "table.tsv"
    t.write_text("OTU\tx\ty\tTaxonomy\nOTU_1\t5\t0\tAnimalia; Chordata; Gadus; morhua\n"
                 "OTU_2\t3\t9\tAnimalia; Chordata; Clupea; harengus\n")
    out = tmp_path / "o"
    assert eb.main(["--input", str(t), "--outdir", str(out), "--no-plots",
                    "--rank-labels", "kingdom,phylum,genus,species"], environ={}) == 0
    pa = {r["species"]: r for r in read(out / "detection" / "species_presence_absence.tsv")}
    assert pa["Gadus morhua"]["x"] == "1" and pa["Gadus morhua"]["y"] == "0"


def _real_list(env, rel):
    p = os.environ.get(env)
    if p:
        return Path(p)
    p = HERE.parents[1] / rel
    return p if p.is_file() else None


def test_real_reference_lists(data, tmp_path):
    prot = _real_list("EDNA_BIO_TEST_PROTECTED_LIST", "BAT-eu_protected_marine_lists/eu_protected_marine_species.csv")
    spl = _real_list("EDNA_BIO_TEST_SPECIES_LIST", "BAT-SDM_MPAEU/data/species-details.csv")
    if not prot or not spl:
        pytest.skip("real reference lists not mounted")
    out = tmp_path / "real"
    assert eb.main(["--input", str(data / "synthetic_run"), "--outdir", str(out), "--no-plots",
                    "--protected-list", str(prot), "--species-list", str(spl)], environ={}) == 0
    det = {r["scientificName"]: r for r in read(out / "detection" / "species_detections.tsv")}
    assert det["Gadus morhua"]["aphia_id"] == "126436" and det["Gadus morhua"]["has_mpaeu_sdm"] == "true"
    assert det["Phocoena phocoena"]["protected"] == "true"
    assert det["Clupea harengus"]["protected"] == "false" and det["Clupea harengus"]["mpaeu_taxonid"] == "126417"
