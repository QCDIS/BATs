"""Offline unit tests for site_viewer.py (synthetic data; run with --network none).

    pytest -q tests/test_unit.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from shapely.geometry import Point, Polygon, box

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import site_viewer as sv  # noqa: E402

SITE_BOX = box(9.0, 54.0, 9.2, 54.1)      # ~13 x 11 km


def make_site():
    return sv.Site("DE0000001", "Test site", SITE_BOX)


def args(**kw):
    base = dict(start_year=2000, end_year=2024, depth_check=True, max_uncertainty_m=100.0,
                missing_uncertainty="exclude", max_records=1000, gbif_credentials=False, timeout=5,
                gbif_url="http://invalid", obis_url="http://invalid")
    base.update(kw)
    return type("A", (), base)()


def rec_frame(rows):
    df = pd.DataFrame(rows)
    for c in sv.REC_COLS:
        if c not in df.columns:
            df[c] = np.nan
    df["flags"] = df["flags"].fillna("")
    return df[sv.REC_COLS]


# ---- parameters -------------------------------------------------------------------------------------------------------
def test_cli_overrides_env_overrides_default():
    env = {"VIEWER_SITE": "NL2008001", "VIEWER_START_YEAR": "2010"}
    a = sv.parse_args(["--start-year", "2015"], env)
    assert a.site == "NL2008001" and a.start_year == 2015
    a = sv.parse_args([], env)
    assert a.start_year == 2010
    a = sv.parse_args(["--site", "NL2008001"], {})
    assert a.start_year == sv.DEFAULT_START_YEAR


@pytest.mark.parametrize("argv", [[], ["--site", "x"], ["--site", "NL2008001", "--start-year", "2020",
                                                          "--end-year", "2010"],
                                  ["--site", "NL2008001", "--sources", "obis,ebird"],
                                  ["--site", "NL2008001", "--modules", "hd_bd,foo"]])
def test_invalid_input_exit_2(argv):
    assert sv.main(argv, {}) == sv.EXIT_INPUT


def test_bad_choice_exit_2():
    assert sv.main(["--site", "NL2008001", "--eusm-level", "123"], {}) == sv.EXIT_INPUT


def test_credentials_detected_never_in_params():
    env = {"GBIF_USER": "u", "GBIF_PWD": "secret-pw", "GBIF_EMAIL": "e@x"}
    a = sv.parse_args(["--site", "NL2008001"], env)
    assert a.gbif_credentials is True
    assert "secret-pw" not in json.dumps({d: str(getattr(a, d)) for d, *_ in sv.PARAMS})
    assert sv.parse_args(["--site", "NL2008001"], {"GBIF_USER": "u"}).gbif_credentials is False


def test_unknown_site_not_in_catalogue_and_offline_is_not_found(tmp_path, monkeypatch):
    def fake(url, params=None, **kw):
        return {"type": "FeatureCollection", "features": []}
    monkeypatch.setattr(sv, "http_json", fake)
    a = sv.parse_args(["--site", "XX9999999", "--output-dir", str(tmp_path)], {})
    with pytest.raises(sv.NotFoundError):
        sv.load_site(a, {})


# ---- GBIF limits ------------------------------------------------------------------------------------------------------
def test_gbif_over_search_cap_without_credentials_is_input_error(monkeypatch):
    monkeypatch.setattr(sv, "http_json", lambda *a, **k: {"count": sv.GBIF_SEARCH_CAP + 1})
    with pytest.raises(sv.InputError, match="GBIF_USER"):
        sv.fetch_gbif(args(max_records=10 ** 7), make_site(), {}, env={})


def test_max_records_never_truncates(monkeypatch):
    monkeypatch.setattr(sv, "http_json", lambda *a, **k: {"count": 5000, "total": 5000})
    with pytest.raises(sv.InputError, match="max-records"):
        sv.fetch_gbif(args(max_records=100), make_site(), {}, env={})
    with pytest.raises(sv.InputError, match="max-records"):
        sv.fetch_obis(args(max_records=100), make_site(), {})


def test_gbif_download_predicate():
    p = sv.gbif_download_predicate({"geometry": "POLYGON((0 0,1 0,1 1,0 0))", "year": "2001,2005"})
    keys = {x.get("key"): x.get("value") for x in p["predicates"]}
    assert keys["YEAR"] in ("2001", "2005") and keys["OCCURRENCE_STATUS"] == "PRESENT"
    assert p["predicates"][0] == {"type": "within", "geometry": "POLYGON((0 0,1 0,1 1,0 0))"}


def test_query_wkt_short_and_covers_site():
    from shapely import wkt
    poly = Point(9.1, 54.05).buffer(0.05, quad_segs=400)   # many vertices
    s = sv.Site("DE0000002", "round", poly)
    text = s.wkt_for_query()
    assert len(text) <= sv.WKT_MAX_LEN
    q = wkt.loads(text)
    assert q.buffer(1e-9).covers(poly.simplify(0.0005))
    assert q.exterior.is_ccw


# ---- cleaning and de-duplication --------------------------------------------------------------------------------------
def test_cleaning_steps_and_flags():
    site = make_site()
    rows = [
        dict(source="OBIS", record_id="1", species="Gadus morhua", year=2010, lat=54.05, lon=9.1),       # ok
        dict(source="OBIS", record_id="2", species="Gadus morhua", year=2010, lat=55.0, lon=9.1),        # outside
        dict(source="OBIS", record_id="3", species="Gadus morhua", year=1990, lat=54.05, lon=9.1),       # period
        dict(source="OBIS", record_id="4", species=None, year=2010, lat=54.05, lon=9.1),                 # genus
        dict(source="GBIF", record_id="5", species="Gadus morhua", year=2010, lat=54.05, lon=9.1,
             flags="ZERO_COORDINATE"),
        dict(source="GBIF", record_id="6", species="Gadus morhua", year=2010, lat=54.05, lon=9.1,
             basis="FOSSIL_SPECIMEN"),
        dict(source="OBIS", record_id="7", species="Gadus morhua", year=2010, lat=54.06, lon=9.1,
             flags="ABSENT"),
        dict(source="OBIS", record_id="8", species="Gadus morhua", year=2011, lat=54.07, lon=9.1,
             depth_m=80, bathymetry_m=20, flags="ON_LAND"),
        dict(source="OBIS", record_id="9", species="Gadus morhua", year=2011, lat=None, lon=9.1),
    ]
    log = []
    out = sv.clean_records(rec_frame(rows), args(), site, log)
    assert sorted(out["record_id"]) == ["1", "8"]
    steps = {(d["step"], d["source"]): d["removed"] for d in log}
    assert steps[("outside site", "OBIS")] == 1 and steps[("outside period", "OBIS")] == 1
    assert steps[("absence records", "OBIS")] == 1 and steps[("coordinate issues", "GBIF")] == 1
    assert steps[("fossil / living specimen", "GBIF")] == 1 and steps[("no coordinates", "OBIS")] == 1
    r8 = out.set_index("record_id").loc["8"]
    assert bool(r8["on_land"]) and bool(r8["depth_conflict"])
    # removals + remaining add up per source
    for src in ("OBIS", "GBIF"):
        first = [d for d in log if d["source"] == src][0]["remaining"]
        removed = sum(d["removed"] for d in log if d["source"] == src)
        last = [d for d in log if d["source"] == src][-1]["remaining"]
        assert first - removed == last


def test_dedupe_within_and_between_sources():
    base = dict(species="Gadus morhua", event_date="2010-05-01", lat=54.05, lon=9.1, year=2010)
    rows = [dict(source="OBIS", record_id="o1", occurrence_id="A", dataset="d1", **base),
            dict(source="OBIS", record_id="o2", occurrence_id="B", dataset="d1", **base),      # within OBIS
            dict(source="GBIF", record_id="g1", occurrence_id="A", dataset="x", **{**base, "lat": 54.06}),  # same id
            dict(source="GBIF", record_id="g2", occurrence_id="Z", dataset="x", **base),        # same key as OBIS
            dict(source="GBIF", record_id="g3", occurrence_id="Q", dataset="x",
                 **{**base, "species": "Mya arenaria"})]                                          # unique
    log = []
    out = sv.deduplicate(rec_frame(rows), log)
    assert sorted(out["record_id"]) == ["g3", "o1"]
    between = [d for d in log if d["step"] == "duplicates between sources"][0]
    assert between["removed"] == 2


# ---- habitats ---------------------------------------------------------------------------------------------------------
def fc(polys):
    from shapely.geometry import mapping
    return {"type": "FeatureCollection", "features": [
        {"type": "Feature", "id": f"f{i}", "properties": {"eunis2019c": c, "eunis2019d": f"{c}: name {c}",
                                                          "biozone": "Infralittoral", "substrate": "Sand"},
         "geometry": mapping(p)} for i, (c, p) in enumerate(polys)]}


def test_habitat_areas_no_double_count_and_sum_to_100():
    site = make_site()
    # two overlapping polygons covering the west 70 % of the site, plus one outside
    a = box(9.0, 54.0, 9.1, 54.1)
    b = box(9.08, 54.0, 9.14, 54.1)          # overlaps a by 0.02 deg
    far = box(10.0, 54.0, 10.1, 54.1)
    pieces = sv.habitat_pieces(fc([("MB52", a), ("MB23", b), ("MC32", far)]), site)
    hab = sv.habitat_area_table(pieces, site, {})
    assert set(hab["code"]) == {"MB52", "MB23", "unmapped"}
    assert hab["share_pct"].sum() == pytest.approx(100.0, abs=1e-6)
    union = sv.to_ea(a).union(sv.to_ea(b)).intersection(site.geom_ea).area / 1e6
    assert hab.loc[hab["code"] != "unmapped", "area_km2"].sum() == pytest.approx(union, rel=1e-6)


def test_annex1_classes_and_parent_lookup():
    hab = pd.DataFrame({"code": ["MB23", "MB521", "MD52", "MA12", "unmapped"],
                        "habitat": ["a", "b", "c", "d", "-"], "area_km2": [1.0, 2.0, 3.0, 0.5, 1.0],
                        "share_pct": [10, 20, 30, 5, 10]})
    cross = pd.DataFrame({"from": ["MB23", "MB52", "MB52", "MD5", "MA12", "MA12"],
                          "to": ["1110", "1110", "1130", "NA", "8330", "1170"]})
    annex = pd.DataFrame({"code": ["1110", "1130", "1170", "8330"], "name": ["Sandbanks", "Estuaries", "Reefs",
                                                                              "Sea caves"],
                          "priority": ["False"] * 4})
    per, types = sv.annex1_table(hab, cross, annex)
    m = per.set_index("eunis")
    assert m.loc["MB23", "match"] == "single candidate"
    assert m.loc["MB521", "match"] == "ambiguous" and m.loc["MB521", "via_code"] == "MB52"
    assert m.loc["MD52", "match"] == "unresolved"
    assert "8330" in m.loc["MA12", "not_inferable"]
    t = types.set_index("code")
    assert t.loc["1110", "area_single_km2"] == 1.0 and t.loc["1110", "area_max_km2"] == 3.0
    assert "unmapped" not in set(per["eunis"])


def test_link_records_threshold_and_missing():
    site = make_site()
    pieces = sv.habitat_pieces(fc([("MB52", box(9.0, 54.0, 9.1, 54.1)), ("MB23", box(9.1, 54.0, 9.2, 54.1))]),
                               site)
    rec = rec_frame([dict(record_id="a", lat=54.05, lon=9.05, uncertainty_m=50),
                     dict(record_id="b", lat=54.05, lon=9.15, uncertainty_m=150),
                     dict(record_id="c", lat=54.05, lon=9.15, uncertainty_m=None)])
    link = sv.link_records(rec, pieces, args())
    assert list(link) == ["MB52", "", ""]
    link = sv.link_records(rec, pieces, args(missing_uncertainty="include"))
    assert list(link) == ["MB52", "", "MB23"]


# ---- characteristic species -----------------------------------------------------------------------------------------
def test_merge_characteristic_no_duplicates():
    rows = pd.DataFrame([
        dict(eunis_code="MB2", aphiaid=1, scientific_name="A a", rank="species", role="key", source="S1", region="all"),
        dict(eunis_code="MB23", aphiaid=1, scientific_name="A a", rank="species", role="characteristic",
             source="S2", region="all"),                                           # parent already lists it
        dict(eunis_code="MB23", aphiaid=2, scientific_name="B b", rank="species", role="key", source="S1",
             region="all"),
        dict(eunis_code="MB23", aphiaid=3, scientific_name="B b syn", rank="species", role="characteristic",
             source="S2", region="all"),                                           # synonym of 2
        dict(eunis_code="MB23", aphiaid=4, scientific_name="B b sub", rank="subspecies", role="key", source="S3",
             region="all"),                                                        # subspecies of 2
        dict(eunis_code="MB23", aphiaid=5, scientific_name="C c", rank="species", role="key", source="S3",
             region="Baltic Sea"),
    ])
    accepted = {3: (2, "B b", "species"), 4: (2, "B b", "species")}
    m = sv.merge_characteristic(rows, accepted)
    assert not m.duplicated(["eunis_code", "aphiaid", "region"]).any()
    assert len(m) == 3
    b = m[m["aphiaid"] == 2].iloc[0]
    assert b["sources"] == "S1;S2;S3" and b["n_sources"] == 3 and b["roles"] == "key;characteristic" or \
        b["roles"] == "characteristic;key"
    assert set(m.loc[m["aphiaid"] == 1, "eunis_code"]) == {"MB2"}


def test_characteristic_for_site_region_and_ancestors():
    char = pd.DataFrame([dict(eunis_code="MB2", aphiaid=1, scientific_name="A a", rank="species", roles="key",
                              sources="S", n_sources=1, region="all"),
                         dict(eunis_code="MB23", aphiaid=2, scientific_name="B b", rank="species", roles="key",
                              sources="S", n_sources=1, region="Mediterranean Sea"),
                         dict(eunis_code="MC2", aphiaid=3, scientific_name="C c", rank="species", roles="key",
                              sources="S", n_sources=1, region="all")])
    cs = sv.characteristic_for_site(char, ["MB232"], ["Baltic Sea", ""])
    assert set(cs["aphiaid"]) == {1}
    cs = sv.characteristic_for_site(char, ["MB232"], ["Mediterranean Sea", "Western Mediterranean Sea"])
    assert set(cs["aphiaid"]) == {1, 2}


def test_characteristic_match_genus_and_species():
    cs = pd.DataFrame([dict(eunis_code="MB2", aphiaid=1, scientific_name="Aa aa", rank="species", class_code="MB23"),
                       dict(eunis_code="MB2", aphiaid=9, scientific_name="Zostera", rank="genus", class_code="MB23"),
                       dict(eunis_code="MB2", aphiaid=2, scientific_name="Bb bb", rank="species", class_code="MB23")])
    inv = pd.DataFrame({"aphiaid": pd.array([1, 7], dtype="Int64"), "genus": ["Aa", "Zostera"],
                        "records": [3, 1], "last_year": [2020, 2019]})
    rec = pd.DataFrame({"accepted_aphiaid": [1.0, 7.0]})
    link = pd.Series(["MB23", ""])
    out, summ = sv.characteristic_match(cs, inv, rec, link)
    assert list(out["recorded_site"]) == [True, True, False]
    assert list(out["recorded_in_class"]) == [True, False, False]
    assert summ.iloc[0]["n_expected"] == 3 and summ.iloc[0]["n_recorded_site"] == 2


# ---- reference matching and modules -----------------------------------------------------------------------------------
def test_match_list_by_id_key_then_name():
    ref = pd.DataFrame({"aphiaid": [10.0, np.nan, np.nan], "gbif_taxon_key": [np.nan, 200.0, np.nan],
                        "scientific_name": ["X x", "Y y", "Z z"]})
    inv = pd.DataFrame({"aphiaid": [10, 11, 12, 13], "gbif_key": [np.nan, 200, np.nan, np.nan],
                        "species": ["?", "?", "Z z", "Q q"]})
    got = sv.match_list(inv, ref)
    assert list(got[:3]) == [0, 1, 2] and pd.isna(got[3])


class FakeWorms:
    def __init__(self, dist):
        self.dist = dist

    def distributions(self, ids):
        return {str(i): self.dist.get(int(i), []) for i in ids}


def test_nis_regional_status_and_new_in_period():
    inv = pd.DataFrame({"aphiaid": pd.array([1, 2, 3], dtype="Int64"), "species": ["Ensis leei", "Mya arenaria",
                                                                                   "Gadus morhua"],
                        "class": ["Bivalvia", "Bivalvia", "Teleostei"], "records": [5, 2, 9],
                        "first_year": [2021, 2000, 2000], "last_year": [2024, 2024, 2024], "gbif_key": [np.nan] * 3})
    dist = {1: [{"locality": "North Sea", "establishmentMeans": "Alien"}],
            2: [{"locality": "Black Sea", "establishmentMeans": "Alien"},
                {"locality": "North Sea", "establishmentMeans": "Native"}],
            3: [{"locality": "North Sea", "establishmentMeans": "Native"}]}
    union = pd.DataFrame({"aphiaid": [np.nan], "gbif_key": [np.nan], "scientific_name": ["Eriocheir sinensis"]})
    site = sv.Site("NL0000001", "x", SITE_BOX)
    u, nis, tl = sv.ias_tables(inv, None, union, FakeWorms(dist),
                               {"msfd_region": "North-east Atlantic Ocean", "msfd_subregion": "Greater North Sea",
                                "iho_seas": ["North Sea"]}, site, args(start_year=2000, end_year=2024))
    assert u.empty
    s = nis.set_index("species")
    assert s.loc["Ensis leei", "nis_status"] == "alien in region" and bool(s.loc["Ensis leei", "new_in_period"])
    assert s.loc["Mya arenaria", "nis_status"] == "alien elsewhere"
    assert "Gadus morhua" not in s.index
    assert tl.set_index("year").loc[2021, "new_nis"] == 1 and tl["new_nis"].sum() == 1


def test_r6_json_safe():
    out = sv.r6({"a": np.int64(3), "b": float("nan"), "c": [np.float32(1.23456789)], "d": np.bool_(True)})
    assert out == {"a": 3, "b": None, "c": [1.234568], "d": True}
    json.dumps(out)


def test_offline_worms_cache_is_never_written_back(tmp_path):
    f = tmp_path / "worms.json"
    f.write_text(json.dumps({"matches": {}, "ids": {}, "dist": {}}))
    before = f.read_text()
    w = sv.Worms("http://invalid", f, 5, offline=True)
    w.c["ids"]["1"] = {"AphiaID": 1}
    w.save()                                   # offline: no write-back (the sample folder is read-only in the image)
    assert f.read_text() == before
    out = tmp_path / "copy" / "worms.json"
    w.save(out)                                # an explicit target is still written (--save-sources)
    assert json.loads(out.read_text())["ids"]["1"] == {"AphiaID": 1}
    assert w.records([1]) == {"1": {"AphiaID": 1}} and w.calls == 0   # offline: answers from cache, no requests


def test_region_words_exclude_ocean_wide_localities():
    w = sv.region_words({"msfd_region": "North-east Atlantic Ocean", "msfd_subregion": "Greater North Sea",
                         "iho_seas": ["North Sea"]}, "NL")
    hit = lambda loc: any(x in loc.lower() for x in w)  # noqa: E731
    assert hit("Belgian part of the North Sea") and hit("Dutch Exclusive Economic Zone") and hit("Wadden Sea")
    assert not hit("Brazilian part of the North Atlantic Ocean")
    assert not hit("Canadian part of the North Atlantic Ocean")
    assert not hit("Dutch part of the Caribbean Sea")
    b = sv.region_words({"msfd_region": "Baltic Sea", "msfd_subregion": "", "iho_seas": ["Kattegat"]}, "DE")
    assert any(x in "german part of the baltic sea" for x in b) and any(x in "kiel bay" for x in b)


def test_msfd_bht_and_cycles():
    assert sv.msfd_bht("MD52") == "Offshore circalittoral sand"
    assert sv.msfd_bht("MB12") == "Infralittoral rock and biogenic reef"
    assert sv.msfd_bht("ME65") == "Upper bathyal sediment"
    assert sv.msfd_bht("MH") == "" and sv.msfd_bht("X12") == ""
    assert sv.msfd_cycle(2011) == "before 2012" and sv.msfd_cycle(2012) == "2012-2017"
    assert sv.msfd_cycle(2023) == "2018-2023" and sv.msfd_cycle(2025) == "2024-2029"


def test_msfd_module_tables():
    inv = pd.DataFrame({"aphiaid": pd.array([1, 2, 3, 4], dtype="Int64"),
                        "class": ["Aves", "Teleostei", "Bivalvia", "Mammalia"], "records": [5, 3, 2, 1]})
    cons = pd.DataFrame({"aphiaid": [1, 4]})
    nis = pd.DataFrame({"aphiaid": [3], "species": ["Ensis leei"], "nis_status": ["alien in region"],
                        "first_year": [2019]})
    rec = pd.DataFrame({"year": [2010, 2015, 2019, 2019]})
    hab = pd.DataFrame({"code": ["MD52", "MC52", "unmapped"], "area_km2": [6.0, 3.0, 1.0],
                        "share_pct": [60.0, 30.0, 10.0]})
    m = sv.msfd_module(inv, cons, nis, rec, hab)
    g = m["tables"]["msfd_species_groups"].set_index("msfd_group")
    assert g.loc["birds", "listed_species"] == 1 and g.loc["other", "nis_species"] == 1
    assert list(g.index) == sv.MSFD_GROUP_ORDER
    c = m["tables"]["nis_per_cycle"].set_index("cycle")
    assert c.loc["2018-2023", "nis_first_recorded"] == 1 and c.loc["2018-2023", "records_all_species"] == 2
    assert c.loc["before 2012", "records_all_species"] == 1
    b = m["tables"]["msfd_broad_habitats"].set_index("bht")
    assert b.loc["Offshore circalittoral sand", "area_km2"] == 6.0 and "unmapped" not in b.index


def test_characteristic_subtypes_reported_separately():
    char = pd.DataFrame([dict(eunis_code="MB5", aphiaid=1, scientific_name="A a", rank="species", roles="key",
                              sources="S", n_sources=1, region="all"),
                         dict(eunis_code="MB5311", aphiaid=2, scientific_name="B b", rank="species",
                              roles="characteristic", sources="S", n_sources=1, region="Baltic Sea"),
                         dict(eunis_code="MB5312", aphiaid=1, scientific_name="A a", rank="species",
                              roles="characteristic", sources="S", n_sources=1, region="Baltic Sea")])
    cs = sv.characteristic_for_site(char, ["MB53"], ["Baltic Sea", ""])
    lv = dict(zip(cs["aphiaid"], cs["match_level"]))
    assert lv == {1: "class or parent", 2: "sub-type"}        # species 1 is not repeated as a sub-type
    inv = pd.DataFrame({"aphiaid": pd.array([2], dtype="Int64"), "genus": ["B"], "records": [4], "last_year": [2020]})
    out, summ = sv.characteristic_match(cs, inv, pd.DataFrame({"accepted_aphiaid": []}), pd.Series([], dtype=object))
    r = summ.iloc[0]
    assert (r["n_expected"], r["n_recorded_site"], r["n_subtype_species"], r["n_subtype_recorded"]) == (1, 0, 1, 1)


def test_worms_distribution_failure_does_not_stop_the_run(tmp_path, monkeypatch):
    w = sv.Worms("http://invalid", tmp_path / "w.json", 5)

    def fake_get(path, params=None):
        if path.endswith("/2"):
            raise RuntimeError("request failed after 6 attempts: HTTP Error 500")
        return [{"locality": "North Sea", "establishmentMeans": "Alien"}]
    monkeypatch.setattr(w, "_get", fake_get)
    d = w.distributions([1, 2])
    assert d["1"] and d["2"] is None and w.failed == {"2"} and "2" not in w.c["dist"]


def test_geom_json_survives_invalid_polygon():
    from shapely.geometry import Polygon
    bow = Polygon([(0, 0), (1, 1), (1, 0), (0, 1), (0, 0)])       # self-intersecting
    gj = sv.geom_json(bow)
    assert gj["type"] in ("Polygon", "MultiPolygon", "GeometryCollection")
