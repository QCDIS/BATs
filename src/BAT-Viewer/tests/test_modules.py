"""Offline tests of policy_modules.py (synthetic data; no network)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from shapely.geometry import box

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import site_viewer as sv  # noqa: E402
import policy_modules as pm  # noqa: E402

pm.core = sv
SITE = sv.Site("DE0000001", "Test", box(9.0, 54.0, 9.2, 54.1))
ARGS = SimpleNamespace(timeout=5)


@pytest.fixture(autouse=True)
def offline():
    pm.EXTRAS, pm.OFFLINE = {}, True     # any network access raises -> layers report a warning
    yield
    pm.EXTRAS, pm.OFFLINE = {}, False


def test_offline_layer_gives_warning_not_error():
    w = []
    assert pm.wfs_features(pm.SH_WFS, "x:y", (0, 0, 1, 1), sv.WGS84, 5, w, "test") is None
    assert w and "unavailable" in w[0]


def test_cached_json_reads_saved_response():
    key = "http://u?" + json.dumps({"a": 1}, sort_keys=True)
    pm.EXTRAS[key] = {"ok": True}
    assert pm.cached_json("http://u", {"a": 1}, 5) == {"ok": True}


def test_merge_annex1_prefers_maps():
    a1 = pd.DataFrame([{"code": "1110", "habitat": "Sandbanks", "priority": False, "area_single_km2": 0.0,
                        "area_max_km2": 5.0, "share_max_pct": 50.0, "eunis": "MC52", "match": "ambiguous",
                        "not_inferable": ""}])
    maps = pd.DataFrame([{"code": "1110", "area_mapped_km2": 2.0, "area_high_km2": 1.0, "confidence": "High",
                          "maps": "dk1", "n_polygons": 3},
                         {"code": "1170", "area_mapped_km2": 0.5, "area_high_km2": 0.5, "confidence": "High",
                          "maps": "dk1", "n_polygons": 1}])
    annex = pd.DataFrame({"code": ["1110", "1170"], "name": ["Sandbanks", "Reefs"], "priority": ["False", "False"]})
    m = pm.merge_annex1(a1, maps, annex).set_index("code")
    assert m.loc["1110", "main_source"] == "EMODnet Annex I map" and m.loc["1110", "area_mapped_km2"] == 2.0
    assert m.loc["1170", "match"] == "map only" and m.loc["1170", "habitat"] == "Reefs"


def test_nrl_group_matching(tmp_path, monkeypatch):
    groups = pd.DataFrame({"group_no": [1, 7, 7], "group": ["Seagrass beds", "Soft sediments", "Soft sediments"],
                           "eunis_code": ["MB522", "MB52", "MC52"], "eunis_name": ["", "", ""],
                           "region": ["Baltic Sea", "Baltic Sea", "Atlantic"], "annex1": ["", "", ""]})
    gp, sp = tmp_path / "g.csv", tmp_path / "s.csv"
    groups.to_csv(gp, index=False)
    pd.DataFrame({"scientific_name": ["Rhinobatidae", "Squatina squatina"], "accepted_name": ["Rhinobatidae",
                  "Squatina squatina"], "aphiaid": [105712, 105928], "rank": ["family", "species"],
                  "common_name": ["", ""], "annex_item": ["", ""]}).to_csv(sp, index=False)
    monkeypatch.setattr(sv, "NRR_GROUPS_CSV", gp)
    monkeypatch.setattr(sv, "NRR_SPECIES_CSV", sp)
    hab = pd.DataFrame({"code": ["MB52", "MB521", "MC52", "unmapped"], "area_km2": [4.0, 1.0, 2.0, 3.0]})
    inv = pd.DataFrame({"aphiaid": pd.array([105928, 7], dtype="Int64"), "family": ["Squatinidae", "Rhinobatidae"],
                        "records": [2, 1], "last_year": [2020, 2021], "species": ["Squatina squatina", "X y"]})
    out = pm.nrl_module(SITE, {"msfd_region": "Baltic Sea"}, hab, inv, ARGS, [], {})
    g = out["tables"]["nrl_habitat_groups"].set_index("group_no")
    # MB52 is coarser than seagrass MB522 -> possible only; MB52 and MB521 are soft sediments (Baltic row only)
    assert g.loc[1, "area_eunis_km2"] == 0 and g.loc[1, "area_possible_km2"] == 4.0
    assert g.loc[7, "area_eunis_km2"] == 5.0 and "MC52" not in g.loc[7, "eunis_classes"]
    s = out["tables"]["nrl_species"].set_index("species")
    assert bool(s.loc["Squatina squatina", "recorded"]) and bool(s.loc["Rhinobatidae", "recorded"])


def test_sdf_comparison(tmp_path, monkeypatch):
    p = tmp_path / "sdf.csv"
    pd.DataFrame({"SITECODE": ["DE0000001", "DE0000001", "XX"], "SPECIESCODE": ["1351", "A063", "1"],
                  "SPECIESNAME": ["Phocoena phocoena", "Somateria mollissima", "Other"], "SPGROUP": ["M", "B", "M"],
                  "POPULATION_TYPE": ["p", "w", "p"], "POPULATION": ["B", "B", "C"], "DATAQUALITY": ["M", "G", "G"],
                  "ABUNDANCE_CATEGORY": ["C", "", ""]}).to_csv(p, index=False)
    monkeypatch.setattr(sv, "SDF_SPECIES_CSV", p)
    monkeypatch.setattr(sv, "SDF_HABITATS_CSV", tmp_path / "none.csv")
    inv = pd.DataFrame({"species": ["Phocoena phocoena", "Gavia stellata"], "records": [5, 2],
                        "last_year": [2024, 2020]})
    cons = pd.DataFrame({"species": ["Phocoena phocoena", "Gavia stellata"], "hd_annex": ["II;IV", ""],
                         "bd_annex_i": ["", "True"], "records": [5, 2], "last_year": [2024, 2020]})
    out = pm.sdf_comparison(SITE, inv, cons, pd.DataFrame({"code": []}))["sdf_species"].set_index("species")
    assert out.loc["Phocoena phocoena", "status"] == "reported and recorded"
    assert out.loc["Somateria mollissima", "status"] == "reported, not recorded"
    assert out.loc["Gavia stellata", "status"] == "recorded, not reported"


def test_nis_baselines_and_red_lists(tmp_path, monkeypatch):
    j, e, r, h = (tmp_path / n for n in ("j.csv", "e.csv", "r.csv", "h.csv"))
    pd.DataFrame({"name": ["Mya arenaria", "Mya arenaria"], "status": ["non-indigenous", "non-indigenous"],
                  "msfd_area": ["Baltic Sea", "Black Sea"]}).to_csv(j, index=False)
    pd.DataFrame({"name_clean": ["Mya arenaria"], "status": ["A"], "first_introductions_eu": ["DK:1245"]}).to_csv(
        e, index=False)
    pd.DataFrame({"name": ["Gadus morhua"], "europe_category": ["LC"]}).to_csv(r, index=False)
    pd.DataFrame({"eunis_code": ["MB52", "MB52"], "rl_code": ["A", "B"], "eu28plus": ["LC", "VU"]}).to_csv(h, index=False)
    for k, v in (("NIS_JRC_CSV", j), ("EASIN_CSV", e), ("RL_SPECIES_CSV", r), ("RL_HABITATS_CSV", h)):
        monkeypatch.setattr(sv, k, v)
    nis = pd.DataFrame({"species": ["Mya arenaria", "Ensis leei"], "nis_status": ["alien in region"] * 2})
    out = pm.nis_baselines(nis, {"msfd_region": "Baltic Sea", "msfd_subregion": ""}, "DE").set_index("species")
    assert out.loc["Mya arenaria", "jrc_status"] == "non-indigenous" and out.loc["Ensis leei", "jrc_status"] == "not listed"
    assert out.loc["Mya arenaria", "easin_first_eu"] == "DK:1245"
    assert list(pm.red_list_species(pd.DataFrame({"species": ["Gadus morhua", "X y"]}))) == ["LC", ""]
    hb = pm.red_list_habitats(pd.DataFrame({"code": ["MB52", "MC52"]})).set_index("code")
    assert hb.loc["MB52", "rl_eu28plus"] == "VU" and hb.loc["MC52", "rl_eu28plus"] == ""


def test_wfd_outside_germany_is_pending():
    meta = {}
    out = pm.wfd_module(sv.Site("NL0000001", "x", box(3, 54, 4, 55)), ARGS, [], meta)
    assert out["tables"]["wfd_water_bodies"].empty and "pending" in out["note"]
