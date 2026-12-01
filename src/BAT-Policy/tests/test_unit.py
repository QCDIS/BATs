"""Offline tests of policy_aggregator.py: pure functions, and an end-to-end run on synthetic BAT outputs whose
indicators are known by construction."""
import csv
import json
import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import policy_aggregator as pa  # noqa: E402

# the real protected lists: next to this BAT in the repository, or mounted (POL_TEST_LISTS) in the container
LISTS = os.environ.get("POL_TEST_LISTS") or os.path.join(os.path.dirname(HERE), "..", "BAT-eu_protected_marine_lists")


# ------------------------------------------------------------------------------------------------- pure functions
@pytest.mark.parametrize("code,expected", [
    ("MB52", "Infralittoral sand"), ("MC32", "Circalittoral coarse sediment"),
    ("MD451", "Offshore circalittoral mixed sediment"), ("MB12", "Infralittoral rock and biogenic reef"),
    ("MB25", "Infralittoral rock and biogenic reef"), ("ME65", "Upper bathyal sediment"),
    ("MF12", "Lower bathyal rock and biogenic reef"), ("MH", ""), ("X12", ""), ("MA", ""),
])
def test_msfd_bht(code, expected):
    assert pa.msfd_bht(code) == expected


def test_eunis_code_and_protected_match():
    assert pa.eunis_code("MB32: Atlantic infralittoral coarse sediment") == "MB32"
    habs = [{"habitat_id": "HD1110", "eunis_codes": "MB32;MB52", "framework": "HD Annex I", "code_original": "1110"},
            {"habitat_id": "BARC_MD4.5", "eunis_codes": "MD45", "framework": "Barcelona", "code_original": "MD4.5"},
            {"habitat_id": "OSPAR_01", "eunis_codes": "", "framework": "OSPAR"}]
    assert [h["habitat_id"] for h in pa.protected_habitats_for("MB52", habs)] == ["HD1110"]
    assert [h["habitat_id"] for h in pa.protected_habitats_for("MD451", habs)] == ["BARC_MD4.5"]
    assert pa.protected_habitats_for("MC12", habs) == []


def test_habitat_match_kinds():
    assert pa.habitat_match("MB52", {"framework": "HD Annex I", "code_original": "1160", "eunis_codes": "MB52"}) \
        == "not inferable"
    assert pa.habitat_match("MB52", {"framework": "HD Annex I", "code_original": "1110", "eunis_codes": "MB52"}) \
        == "candidate"
    assert pa.habitat_match("MB25", {"framework": "Barcelona", "code_original": "MB2.5", "eunis_codes": "MB25"}) \
        == "candidate"
    assert pa.habitat_match("MB25", {"framework": "Barcelona", "code_original": "MB2.54", "eunis_codes": "MB25"}) \
        == "possible sub-type"
    assert pa.habitat_match("MC32", {"framework": "OSPAR", "code_original": "x", "eunis_codes": ""}) == ""


def test_sdm_confidence_rules():
    assert pa.sdm_confidence("ensemble", "500", [-1, -1, -1], 10.0)[0] == "high"
    assert pa.sdm_confidence("ensemble", "500", [-1, 1], 10.0)[0] == "medium"
    assert pa.sdm_confidence("maxent", "500", [-1], 10.0)[0] == "medium"
    assert pa.sdm_confidence("ensemble", "60", [-1], 10.0)[0] == "medium"
    assert pa.sdm_confidence("ensemble", "12", [-1], 10.0)[0] == "low"
    assert pa.sdm_confidence("ensemble", "500", [], 0.0)[0] == "low"


def test_future_prospects():
    base = {"present_now": True}
    assert pa.future_prospects({**base, "pct_change_min_dec50": -60, "pct_change_max_dec50": -10}).startswith("poor")
    assert pa.future_prospects({**base, "pct_change_min_dec50": -35, "pct_change_max_dec50": -2}).startswith(
        "inadequate")
    assert pa.future_prospects({**base, "pct_change_min_dec50": -20, "pct_change_max_dec50": 15}).startswith(
        "uncertain")
    assert pa.future_prospects({**base, "pct_change_min_dec50": 0, "pct_change_max_dec50": 20}).startswith("good")
    assert pa.future_prospects({"present_now": False}) == "not suitable now"


def test_point_in_rings():
    sq = [np.array([[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]], float)]
    assert pa.point_in_rings(1, 1, sq)
    assert not pa.point_in_rings(3, 1, sq)
    assert not pa.point_in_rings(1, -0.5, sq)


def test_cell_area_matches_globe():
    from rasterio.transform import from_origin
    tr = from_origin(-180, 90, 1.0, 1.0)
    total = pa._cell_area_km2(tr, (180, 360)).sum()
    assert abs(total - 510_065_621.7) / 510_065_621.7 < 1e-6


def test_trend_headline():
    summ = {"trends_all_groups": {"n_species": {"trend": "increasing", "mk_p": 0.01, "sen_slope_per_year": 0.5,
                                                "n_bins": 6}},
            "species_status_all": {"winner": 2, "loser": 1}, "totals": {"records": 100, "species": 9}}
    h = dict(pa.trend_headline(summ))
    assert "increasing" in h["n_species"] and "p = 0.01" in h["n_species"]
    assert "winner: 2" in h["protected species status"]


# ------------------------------------------------------------------------------------------------- end to end
def _write_tif(path, arr, west, north, res, nodata):
    import rasterio
    from rasterio.transform import from_origin
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with rasterio.open(path, "w", driver="GTiff", width=arr.shape[1], height=arr.shape[0], count=1,
                       dtype="uint8" if nodata == 255 else "uint16", crs="EPSG:4326" if res < 1 else "EPSG:3035",
                       transform=from_origin(west, north, res, res), nodata=nodata) as ds:
        ds.write(arr, 1)


def _sdm_run(root, aid, tid, tag, cur_area, fut_area=None, binary=None, change=None, model="ensemble", n_cells=16):
    d = os.path.join(root, aid, tid, tag)
    os.makedirs(d, exist_ok=True)
    s = {"parameters": {"model": model, "scenario": tag.split("_")[0]}, "threshold": {"value": 50},
         "species": {"scientific_name": f"Taxon {tid}", "licence": "CC-BY-NC"},
         "statistics": {"n_cells": n_cells, "valid_area_km2": 100.0, "mean": 40,
                        "suitable_area_km2": fut_area if fut_area is not None else cur_area, "suitable_fraction": 0.1}}
    if not n_cells:   # the published mask excludes the whole area: the SDM BAT reports no values
        s["statistics"] = {"n_cells": 0, "valid_area_km2": 0.0, "mean": None, "suitable_area_km2": None,
                           "suitable_fraction": None}
    if tag != "current":
        pct = None if not cur_area else 100.0 * (fut_area - cur_area) / cur_area
        s["change"] = {"current_suitable_area_km2": cur_area, "future_suitable_area_km2": fut_area,
                       "stable_area_km2": min(cur_area, fut_area), "pct_change": pct}
    with open(os.path.join(d, "summary.json"), "w") as fh:
        json.dump(s, fh)
    if binary is not None:
        _write_tif(os.path.join(d, "binary_cog.tif"), binary, 3.0, 55.0, 0.05, 255)
    if change is not None:
        _write_tif(os.path.join(d, "change_cog.tif"), change, 3.0, 55.0, 0.05, 255)


@pytest.fixture()
def world(tmp_path):
    """Two taxa from the real protected list in a synthetic 4x4-cell area, plus habitat, eDNA and trend outputs."""
    species_csv = os.path.join(LISTS, "eu_protected_marine_species.csv")
    habitats_csv = os.path.join(LISTS, "eu_protected_marine_habitats.csv")
    if not os.path.exists(species_csv):
        pytest.skip("protected lists not available")
    aoi = tmp_path / "aoi"
    aoi.mkdir()
    poly = {"type": "Polygon", "coordinates": [[[3.0, 54.8], [3.2, 54.8], [3.2, 55.0], [3.0, 55.0], [3.0, 54.8]]]}
    (aoi / "SITE.geojson").write_text(json.dumps(poly))
    (aoi / "REF.geojson").write_text(json.dumps(poly))
    with open(aoi / "aois.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["aoi_id", "kind", "role", "name", "file", "bbox", "area_ha_official", "reference_aoi",
                    "context_aoi", "note"])
        w.writerow(["SITE", "natura2000", "pilot", "Test site", "SITE.geojson", "3,54.8,3.2,55", "40000", "REF",
                    "CTX", ""])
        w.writerow(["REF", "reference_bbox", "reference", "Region", "REF.geojson", "3,54.8,3.2,55", "", "", "", ""])
    sdm = tmp_path / "sdm"
    # cod (126436): suitable in all 16 cells now; ssp245_dec50 keeps 4 (-75 %), ssp585_dec50 keeps 8 (-50 %)
    ones = np.ones((4, 4), np.uint8)
    half = ones.copy()
    half[2:, :] = 0
    quarter = np.zeros((4, 4), np.uint8)
    quarter[0, :] = 1
    _sdm_run(sdm, "SITE", "126436", "current", 16.0, binary=ones)
    _sdm_run(sdm, "SITE", "126436", "ssp245_dec50", 16.0, 4.0, binary=quarter,
             change=np.where(quarter == 1, 2, 1).astype(np.uint8))
    _sdm_run(sdm, "SITE", "126436", "ssp585_dec50", 16.0, 8.0, binary=half,
             change=np.where(half == 1, 2, 1).astype(np.uint8))
    _sdm_run(sdm, "REF", "126436", "current", 64.0)
    # harbour porpoise (137117): suitable in 8 cells now, +25 % in both scenarios
    _sdm_run(sdm, "SITE", "137117", "current", 8.0, binary=half)
    _sdm_run(sdm, "SITE", "137117", "ssp245_dec50", 8.0, 10.0, binary=ones,
             change=np.where(half == 1, 2, 3).astype(np.uint8))
    _sdm_run(sdm, "SITE", "137117", "ssp585_dec50", 8.0, 10.0, binary=ones,
             change=np.where(half == 1, 2, 3).astype(np.uint8))
    # twaite shad (126415): its modelled range does not reach the area (n_cells = 0)
    _sdm_run(sdm, "SITE", "126415", "current", None, n_cells=0)
    # habitat diversity: two EUNIS classes, one of which is in HD 1110 (MB52)
    hab = tmp_path / "habitat" / "SITE"
    hab.mkdir(parents=True)
    hsum = {"parameters": {"crs": "EPSG:3035", "resolution_m": 200.0, "window": 9, "primary_scheme": "combined"},
            "area": {"sea_area_km2": 100.0},
            "diversity": {"eunis": {"richness": 2, "shannon": 0.5, "simpson": 0.3, "effective_number": 1.65,
                                    "evenness": 0.7, "classified_fraction": 1.0,
                                    "classes": [{"code": 1, "label": "MB52: Atlantic infralittoral sand",
                                                 "area_km2": 80.0, "proportion": 0.8},
                                                {"code": 2, "label": "MH: Pelagic", "area_km2": 20.0,
                                                 "proportion": 0.2}]},
                          "combined": {"richness": 5, "shannon": 1.2, "simpson": 0.6, "effective_number": 3.32,
                                       "evenness": 0.75, "classified_fraction": 1.0, "classes": []}},
            "warnings": []}
    (hab / "summary.json").write_text(json.dumps(hsum))
    ctxd = tmp_path / "habitat" / "CTX"
    ctxd.mkdir()
    csum = json.loads(json.dumps(hsum))
    csum["diversity"]["combined"]["effective_number"] = 6.64
    csum["diversity"]["eunis"]["classes"].append({"code": 3, "label": "MC32: Atlantic circalittoral coarse sediment",
                                                  "area_km2": 10, "proportion": 0.1})
    (ctxd / "summary.json").write_text(json.dumps(csum))
    # eDNA: cod detected in S1 (inside the site, suitable cell) and S2 (outside)
    ed = tmp_path / "edna"
    (ed / "detection").mkdir(parents=True)
    (ed / "occurrence").mkdir()
    (ed / "detection" / "protected_species_detected.tsv").write_text(
        "detected_name\tlisted_scientific_name\taphia_id\tgroup\tlists\tn_samples_detected\tsamples_detected\t"
        "total_reads\nGadus morhua\tGadus morhua\t126436\tfish\tOSPAR\t2\tS1,S2\t900\n")
    (ed / "detection" / "species_detections.tsv").write_text(
        "scientificName\ttaxonRank\taphia_id\tmean_best_hit_identity\nGadus morhua\tspecies\t126436\t99.7\n")
    (ed / "occurrence" / "sdm_presence_points.csv").write_text(
        "scientificName,aphia_id,mpaeu_taxonid,decimalLongitude,decimalLatitude,eventDate,sampleID,reads\n"
        "Gadus morhua,126436,126436,3.1,54.9,2025-06-01,S1,500\n"
        "Gadus morhua,126436,126436,5.0,56.0,2025-06-01,S2,400\n")
    (ed / "summary.json").write_text(json.dumps({"samples": {
        "S1": {"reads": 1000, "metadata": {"_lat": 54.9, "_lon": 3.1, "_date": "2025-06-01"}},   # as edna_biodiversity.py
        "S2": {"reads": 1000, "metadata": {"latitude": 56.0, "longitude": 5.0}}}}))             # raw column names
    # trends
    trd = tmp_path / "trends"
    trd.mkdir()
    (trd / "summary.json").write_text(json.dumps({"trends_all_groups": {"n_species": {
        "trend": "no trend", "mk_p": 0.4, "sen_slope_per_year": 0.1, "n_bins": 6}}}))
    (trd / "species_trends.csv").write_text(
        "group,species,aphiaid,gbif_key,protection,n_records,n_bins_present,first_bin_present,last_bin_present,"
        "rate_first_bin,rate_last_bin,mean_rate,mk_tau,mk_p,sen_slope_per_decade,status\n"
        "Mammalia,Phocoena phocoena,137117,,HD II,50,6,1990,2015,0.1,0.3,0.2,0.8,0.01,0.05,winner\n"
        "Teleostei,Clupea harengus,126417,,,80,6,1990,2015,0.2,0.2,0.2,0,0.9,0,stable\n")
    return dict(tmp=tmp_path, species=species_csv, habitats=habitats_csv)


def _run(world, extra=()):
    out = world["tmp"] / "out"
    args = ["--aoi-dir", str(world["tmp"] / "aoi"), "--aois", "SITE", "--species-csv", world["species"],
            "--habitats-csv", world["habitats"], "--sdm-species-csv", "", "--sdm-runs", str(world["tmp"] / "sdm"),
            "--habitat-runs", str(world["tmp"] / "habitat"), "--key-scenarios", "ssp245_dec50",
            "--output-dir", str(out), *extra]
    return pa.main(args), out


def test_end_to_end(world):
    code, out = _run(world, ["--edna", f"SITE={world['tmp'] / 'edna'}", "--trends", f"SITE={world['tmp'] / 'trends'}"])
    assert code == 0
    ind = json.loads((out / "SITE" / "indicators.json").read_text())
    assert ind["sdm_taxa_assessed"] == 3
    assert ind["sdm_taxa_outside_model_extent"] == 1
    assert ind["protected_taxa_with_suitable_habitat_now"] == 2
    assert ind["taxa_losing_gt50pct_dec50_any_ssp"] == 1          # cod -75 % under ssp245
    assert ind["taxa_losing_gt50pct_dec50_all_ssp"] == 1          # and exactly -50 % under ssp585
    assert ind["median_share_of_region_pct"] == pytest.approx(25.0)   # only cod has a reference run: 16/64
    assert ind["protected_habitat_types_present"] >= 1
    assert "1110" in ind["hd_annex_i_types_present"]
    assert ind["heterogeneity_ratio_to_context"]["combined"] == pytest.approx(0.5)
    assert ind["eunis_representativity_pct"] == pytest.approx(200 / 3)
    assert ind["edna_protected_taxa_detected"] == 1 and ind["edna_samples_inside_area"] == 1
    assert ind["trends_protected_taxa"] == 1
    sp = {r["aphiaid"]: r for r in csv.DictReader(open(out / "SITE" / "species_indicators.csv"))}
    assert float(sp["126436"]["pct_change_ssp245_dec50"]) == pytest.approx(-75.0)
    assert sp["126436"]["future_prospects"].startswith("poor")
    assert sp["137117"]["future_prospects"].startswith("good")
    assert sp["126415"]["in_model_extent"] == "False" and sp["126415"]["suitable_area_km2"] == ""
    det = list(csv.DictReader(open(out / "SITE" / "edna_protected_detections.csv")))
    assert det[0]["modelled_suitable_at_samples"] == "yes (1/1 sample points)"   # S2 lies outside every SDM grid
    import rasterio
    with rasterio.open(out / "SITE" / "richness_current_cog.tif") as ds:
        r = ds.read(1)
    assert r[0, 0] == 2 and r[3, 0] == 1                 # porpoise only in the top half now
    with rasterio.open(out / "SITE" / "refugia_ssp245_dec50_cog.tif") as ds:
        rf = ds.read(1)
    assert rf[0, 0] == 2 and rf[3, 3] == 0
    cells = pa._cell_area_km2(ds.transform, r.shape)
    # ssp245: cod only in row 0, porpoise everywhere -> rows 0/1/2/3 = 2/1/1/1 taxa vs 2/2/1/1 now: row 1 declines
    assert ind["area_km2_richness_declines_ssp245_dec50"] == pytest.approx(float(cells[1, :].sum()), rel=1e-6)
    assert ind["area_km2_richness_increases_ssp245_dec50"] == 0
    for f in ("brief.html", "art17_support.csv", "msfd_support.csv", "habitat_types.csv", "assessability_gaps.csv",
              "map_richness_current.png", "map_edna_samples.png"):
        assert (out / "SITE" / f).stat().st_size > 0
    assert (out / "index.html").exists() and (out / "network_comparison.csv").exists()
    html_text = (out / "SITE" / "brief.html").read_text(encoding="utf-8")
    assert "Read this first" in html_text and "not an official assessment" in html_text


def test_area_without_sdm_runs(world):
    """An area with habitat data but no SDM runs still gets a brief (no maps of scenarios, a warning instead)."""
    empty = world["tmp"] / "no_sdm"
    empty.mkdir()
    code, out = _run(world, ["--sdm-runs", str(empty)])
    assert code == 0
    ind = json.loads((out / "SITE" / "indicators.json").read_text())
    assert "no SDM runs for this area" in ind["warnings"]
    assert ind["protected_habitat_types_present"] >= 1
    assert (out / "SITE" / "brief.html").stat().st_size > 0


def test_exit_codes(world):
    assert _run(world, ["--key-scenarios", "ssp999_dec50"])[0] == 2
    assert _run(world, ["--aois", "NOPE"])[0] == 2
    assert _run(world, ["--edna", "SITE"])[0] == 2
    assert _run(world, ["--edna", f"SITE={world['tmp'] / 'missing'}"])[0] == 3
    code = pa.main(["--aoi-dir", str(world["tmp"] / "nothing"), "--output-dir", str(world["tmp"] / "o")])
    assert code == 3


def test_env_variables(world, monkeypatch):
    monkeypatch.setenv("POL_KEY_SCENARIOS", "ssp585_dec50")
    a = pa.build_parser().parse_args([])
    assert a.key_scenarios == "ssp585_dec50"
    a = pa.build_parser().parse_args(["--key-scenarios", "ssp245_dec100"])
    assert a.key_scenarios == "ssp245_dec100"
