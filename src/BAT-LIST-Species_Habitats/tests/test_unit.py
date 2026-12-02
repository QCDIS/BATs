"""Offline unit tests for the OBIS / Catalogue of Life matching in build_lists.py (no network: every API call is patched).

Run:  python -m pytest -q tests
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import build_lists as B  # noqa: E402


@pytest.fixture(autouse=True)
def _clear_memos(monkeypatch):
    for m in (B._obis_mem, B._col_mem, B._col_ds, B._source_ds):
        m.clear()
    monkeypatch.setattr(B, "_DELAY", 0)

    def no_network(*a, **k):
        raise AssertionError(f"unexpected network call {a}")
    monkeypatch.setattr(B, "_cached_get", no_network)
    yield


# ------------------------------------------------------------------ OBIS
def test_pick_obis_prefers_aphiaid_then_accepted():
    res = [{"taxonID": 1, "taxonomicStatus": "accepted", "acceptedNameUsageID": 1},
           {"taxonID": 2, "taxonomicStatus": "unaccepted", "acceptedNameUsageID": 42}]
    assert B.pick_obis(res, 42)["taxonID"] == 2
    assert B.pick_obis(res, 99)["taxonID"] == 1
    assert B.pick_obis([], 1) is None


def _obis_fake(table):
    def f(path, params=None):
        key = path + (f"?{params['taxonid']}" if params else "")
        return table.get(key)
    return f


def test_obis_exact_agrees(monkeypatch):
    monkeypatch.setattr(B, "record", lambda aid: {"scientificname": "Phocoena phocoena"})
    monkeypatch.setattr(B, "obis", _obis_fake({
        "taxon/Phocoena%20phocoena": {"results": [{"taxonID": 137117, "scientificName": "Phocoena phocoena",
                                                   "taxonomicStatus": "accepted", "acceptedNameUsageID": 137117}]},
        "statistics?137117": {"records": 10}}))
    o = B.obis_for(137117)
    assert (o["obis_taxon_id"], o["obis_match_type"], o["obis_xcheck"], o["obis_records"]) == (137117, "EXACT", "agrees", 10)
    assert o["notes"] == []


def test_obis_synonym_is_flagged_mismatch(monkeypatch):
    monkeypatch.setattr(B, "record", lambda aid: {"scientificname": "Zostera noltei"})
    monkeypatch.setattr(B, "obis", _obis_fake({
        "taxon/Zostera%20noltei": {"results": [{"taxonID": 145796, "scientificName": "Zostera noltei",
                                                "taxonomicStatus": "superseded combination", "acceptedNameUsageID": 1873041}]},
        "taxon/1873041": {"results": [{"taxonID": 1873041, "scientificName": "Nanozostera noltei"}]},
        "statistics?1873041": {"records": 5}}))
    o = B.obis_for(145796)
    assert o["obis_taxon_id"] == 1873041 and o["obis_match_type"] == "SYNONYM" and o["obis_xcheck"] == "MISMATCH"
    assert o["obis_scientific_name"] == "Nanozostera noltei"
    assert any("cross-check" in n for n in o["notes"])


def test_obis_by_id_and_none(monkeypatch):
    monkeypatch.setattr(B, "record", lambda aid: {"scientificname": "Foo bar"})
    monkeypatch.setattr(B, "obis", _obis_fake({
        "taxon/Foo%20bar": {"results": []},
        "taxon/7": {"results": [{"taxonID": 7, "scientificName": "Foo baz", "taxonomicStatus": "accepted",
                                 "acceptedNameUsageID": 7}]},
        "statistics?7": {"records": 3}}))
    o = B.obis_for(7)
    assert (o["obis_taxon_id"], o["obis_match_type"], o["obis_xcheck"]) == (7, "BY_ID", "agrees")
    B._obis_mem.clear()
    o = B.obis_for(8)
    assert (o["obis_taxon_id"], o["obis_match_type"], o["obis_xcheck"], o["obis_records"]) == ("", "NONE", "no OBIS taxon", "")


# ------------------------------------------------------------------ COL
@pytest.mark.parametrize("resp,expected", [
    (None, ("none", None, None)),
    ({"type": "exact", "usage": {"id": "A", "status": "accepted"}}, ("exact", "A", "A")),
    ({"type": "variant", "usage": {"id": "S", "status": "synonym", "parentId": "A"}}, ("variant", "S", "A")),
    ({"type": "higherrank", "usage": {"id": "G", "status": "accepted"}}, ("higherrank", "G", None)),
    ({"type": "ambiguous", "usage": {}}, ("ambiguous", None, None)),
])
def test_col_decision(resp, expected):
    assert B.col_decision(resp) == expected


def _clb_fake(table):
    def f(path, params=None):
        if params:
            key = path + "|" + "|".join(f"{k}={v}" for k, v in sorted(params.items()))
        else:
            key = path
        return table.get(key)
    return f


DS = {"dataset/3LR": {"key": 1, "alias": "COL26.11", "version": "2026-11-11", "doi": "x"},
      "dataset/3LXR": {"key": 2, "alias": "COL26.11 XR", "version": "2026-11-20", "doi": "y"},
      "dataset/2011": {"alias": "WoRMS", "url": "https://www.marinespecies.org"},
      "dataset/2144": {"alias": "ITIS", "url": "https://itis.gov"},
      "dataset/9": {"alias": "WCVP", "url": "https://powo.science.kew.org"}}


def test_col_source_check_worms_itis_other(monkeypatch):
    t = dict(DS)
    t["dataset/1/taxon/W/source"] = {"sourceDatasetKey": 2011, "sourceId": "urn:lsid:marinespecies.org:taxname:100"}
    t["dataset/1/taxon/X/source"] = {"sourceDatasetKey": 2011, "sourceId": "200"}
    t["dataset/1/taxon/I/source"] = {"sourceDatasetKey": 2144, "sourceId": "555"}
    t["dataset/1/taxon/P/source"] = {"sourceDatasetKey": 9, "sourceId": "zz"}
    monkeypatch.setattr(B, "clb", _clb_fake(t))
    monkeypatch.setattr(B, "synonym_ids", lambda aid: {300})
    monkeypatch.setattr(B, "worms", lambda path, params=None: ["555"] if params == {"type": "tsn"} else None)
    assert B.col_source_check(1, "W", 100)[:2] == ("WoRMS", "agrees (WoRMS AphiaID)")
    assert B.col_source_check(1, "X", 100)[1] == "MISMATCH"
    assert B.col_source_check(1, "I", 100)[:2] == ("ITIS", "agrees (ITIS tsn)")
    assert B.col_source_check(1, "P", 100)[:2] == ("WCVP", "no cross-reference")


def test_col_for_falls_back_to_xr(monkeypatch):
    rec = {"scientificname": "Phymatolithon calcareum", "authority": "(Pallas) W.H.Adey & D.L.McKibbin",
           "rank": "Species", "kingdom": "Plantae"}
    monkeypatch.setattr(B, "record", lambda aid: rec)
    t = dict(DS)
    base = {"q": rec["scientificname"], "rank": "species", "authorship": rec["authority"]}

    def key(ds, **extra):
        p = dict(base, **extra)
        return f"dataset/{ds}/match/nameusage|" + "|".join(f"{k}={v}" for k, v in sorted(p.items()))
    t[key(1, kingdom="Plantae")] = {"type": "higherrank", "usage": {"id": "G", "status": "accepted", "label": "Phymatolithon"}}
    t[key(1)] = {"type": "higherrank", "usage": {"id": "G", "status": "accepted", "label": "Phymatolithon"}}
    t[key(2, kingdom="Plantae")] = {"type": "variant", "usage": {"id": "RZ7SJ", "status": "accepted", "rank": "species",
                                                                  "name": "Phymatolithon calcareum",
                                                                  "label": "Phymatolithon calcareum (Pallas) Adey & McKibbin"}}
    t["dataset/2/taxon/RZ7SJ/source"] = {"sourceDatasetKey": 9, "sourceId": "q"}
    monkeypatch.setattr(B, "clb", _clb_fake(t))
    c = B.col_for(145170)
    assert c["col_id"] == "RZ7SJ" and c["col_dataset"] == "COL26.11 XR" and c["col_match_type"] == "variant"
    assert any("eXtended Release" in n for n in c["notes"])


def test_col_for_none_leaves_id_empty(monkeypatch):
    monkeypatch.setattr(B, "record", lambda aid: {"scientificname": "Nihil nihil", "rank": "Species", "kingdom": "Animalia"})
    monkeypatch.setattr(B, "clb", _clb_fake(dict(DS)))
    c = B.col_for(1)
    assert c["col_id"] == "" and c["col_match_type"] == "none" and c["col_dataset"] == "" and c["col_xcheck"] == "no COL id"
