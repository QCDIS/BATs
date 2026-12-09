"""Offline unit tests (no network)."""
import io
import json
import math
import zipfile
from itertools import combinations

import numpy as np
import pandas as pd
import pytest

import temporal_trends_analysis as m
from conftest import DESIGN, NBINS, make_records, run_args


# ---------------------------------------------------------------- parsing
def test_defaults():
    a = m.parse_args([], env={})
    assert (a.source, a.aoi, a.start_year, a.end_year, a.bin_years, a.group_rank, a.weight, a.effort) == (
        "obis", "europe", 1990, 2019, 5, "class", "records", "rarefy")
    assert a.dedupe is True and a.protected_only is False and a.png is True
    assert a.aoi_obj.bounds == m.EUROPE_BBOX and a.taxa == []


def test_env_vars_and_cli_precedence():
    env = {"TT_SOURCE": "gbif", "TT_TAXON": "204, Gadus morhua", "TT_BIN_YEARS": "10", "TT_PNG": "off",
           "TT_AOI": "-4,51,9,61", "TT_GROUP_RANK": "order", "TT_ALPHA": "0.1"}
    a = m.parse_args([], env=env)
    assert (a.source, a.taxa, a.bin_years, a.png, a.group_rank, a.alpha) == (
        "gbif", ["204", "Gadus morhua"], 10, False, "order", 0.1)
    assert a.aoi_obj.bounds == (-4, 51, 9, 61)
    a = m.parse_args(["--bin-years", "4", "--aoi", "-10,40,0,50"], env=env)
    assert a.bin_years == 4 and a.aoi_obj.bounds == (-10, 40, 0, 50)


@pytest.mark.parametrize("env", [{"TT_SOURCE": "inat"}, {"TT_BIN_YEARS": "x"}, {"TT_PNG": "maybe"},
                                 {"TT_START_YEAR": "2010", "TT_END_YEAR": "2000"},
                                 {"TT_START_YEAR": "2000", "TT_END_YEAR": "2003", "TT_BIN_YEARS": "5"},
                                 {"TT_SOURCE": "csv"}, {"TT_ALPHA": "1.5"}, {"TT_AOI": "10,50,5,60"},
                                 {"TT_AOI": "nowhere"}, {"TT_WEIGHT": "biomass"}, {"TT_MIN_BINS_TREND": "2"},
                                 {"TT_PROTECTED_ONLY": "true", "TT_PROTECTED_CSV": "none"}])
def test_bad_values(env):
    with pytest.raises(m.InputError):
        m.parse_args([], env=env)


def test_bad_cli_choice_exits():
    with pytest.raises(SystemExit) as e:
        m.parse_args(["--group-rank", "tribe"], env={})
    assert e.value.code == 2


def test_aoi_wkt_and_geojson(tmp_path):
    a = m.resolve_aoi("POLYGON((0 50,10 50,10 60,0 60,0 50))")
    assert a.kind == "polygon" and a.bounds == (0, 50, 10, 60)
    assert list(a.contains([5, 11, 0], [55, 55, 50])) == [True, False, True]
    gj = tmp_path / "a.geojson"
    gj.write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [
            [[0, 50], [10, 50], [5, 60], [0, 50]]]}}]}))
    a = m.resolve_aoi(str(gj))
    assert a.label == "a.geojson" and list(a.contains([5, 9], [52, 58])) == [True, False]
    assert a.wkt().startswith("POLYGON")
    with pytest.raises(m.NotFoundError):
        m.resolve_aoi(str(tmp_path / "missing.geojson"))


def test_bins():
    b = m.make_bins(1990, 2012, 5)
    assert list(b["bin"]) == ["1990-1994", "1995-1999", "2000-2004", "2005-2009", "2010-2012"]
    assert list(b["bin_complete"]) == [True] * 4 + [False]
    assert list(m.assign_bin([1990, 1994, 1995, 2012], 1990, 5)) == [0, 0, 1, 4]


# ---------------------------------------------------------------- statistics
def test_rarefaction_matches_enumeration():
    counts = [3, 2, 1, 1]
    pool = [i for i, c in enumerate(counts) for _ in range(c)]
    for n in range(1, 8):
        sub = [len(set(pool[j] for j in c)) for c in combinations(range(len(pool)), n)]
        assert m.rarefied_richness(counts, n) == pytest.approx(np.mean(sub), rel=1e-9)
    assert math.isnan(m.rarefied_richness(counts, 8))


def test_chao1_and_diversity():
    assert m.chao1([1, 1, 2, 5]) == pytest.approx(4 + 2 * 1 / (2 * 2))
    d = m.diversity([1, 1, 1, 1])
    assert d["shannon"] == pytest.approx(math.log(4)) and d["simpson"] == pytest.approx(0.75)
    assert d["pielou"] == pytest.approx(1.0)
    assert math.isnan(m.diversity([0, 0])["shannon"])


def test_mann_kendall_and_sen():
    mk = m.mann_kendall([1, 2, 3, 4, 5])
    assert mk["mk_s"] == 10 and mk["mk_tau"] == 1
    assert mk["mk_var"] == pytest.approx(5 * 4 * 15 / 18)
    assert mk["mk_z"] == pytest.approx(9 / math.sqrt(5 * 4 * 15 / 18))
    assert mk["mk_p"] == pytest.approx(0.0275, abs=5e-4)
    tied = m.mann_kendall([1, 1, 2, 2])  # ties: t=(2,2) -> var = (4*3*13 - 2*2*1*9)/18 = 6.667
    assert tied["mk_var"] == pytest.approx((4 * 3 * 13 - 2 * 18) / 18)
    b, a = m.sens_slope([0, 1, 2, 3, 4], [1, 3, 5, 7, 100])  # robust to the outlier
    assert b == pytest.approx(2.0)
    t = m.trend_test([1, 2, 3, 4, 5, 6], [6, 5, 4, 3, 2, 1], 0.05, 4)
    assert t["trend"] == "decreasing" and t["sen_slope_per_year"] == pytest.approx(-1)
    assert m.trend_test([1, 2, 3], [1, 2, 3], 0.05, 4)["trend"] == "insufficient data"
    assert m.trend_test([1, 2, 3, 4], [2, 2, 2, 2], 0.05, 4)["trend"] == "no trend"


def test_beta_pair():
    r = m.beta_pair({"a", "b", "c"}, {"b", "c", "d", "e"}, np.array([.5, .5, 0, 0]), np.array([0, .5, .5, 0]))
    assert (r["n_shared"], r["n_only_first"], r["n_only_second"]) == (2, 1, 2)
    assert r["jaccard"] == pytest.approx(3 / 5) and r["sorensen"] == pytest.approx(3 / 7)
    assert r["beta_sim_turnover"] == pytest.approx(1 / 3)
    assert r["beta_sne_nestedness"] == pytest.approx(3 / 7 - 1 / 3)
    assert r["bray_curtis"] == pytest.approx(0.5)


# ---------------------------------------------------------------- input handling
def test_binomial():
    assert m.binomial("Gadus morhua Linnaeus, 1758") == "Gadus morhua"
    assert m.binomial("Gadus cf. morhua") == "Gadus morhua"
    assert m.binomial("Gadus") is None and m.binomial("Gadus sp.") is None and m.binomial(None) is None


def test_normalise_records():
    raw = make_records()
    rec, drops = m.normalise_records(raw, "csv")
    assert drops["absence_records"] == 1 and drops["not_species_level"] == 1
    assert rec["aphiaid"].dropna().astype(int).isin([v[1] for v in DESIGN.values()]).all()
    assert rec["year"].between(1985, 2019).all()
    assert rec["abundance"].notna().all()


def test_join_events_with_parents():
    occ = pd.DataFrame({"eventID": ["c1", "c2"], "scientificName": ["Gadus morhua", "Raja clavata"]})
    ev = pd.DataFrame({"eventID": ["p", "c1", "c2"], "parentEventID": [None, "p", "p"],
                       "eventDate": ["2001-05-01", None, "2002-01-01"], "decimalLatitude": ["53", None, None],
                       "decimalLongitude": ["4", None, None]})
    j = m.join_events(occ, ev)
    assert list(j["eventDate"]) == ["2001-05-01", "2002-01-01"]
    assert list(j["decimalLatitude"]) == ["53", "53"]


def _dwca(path, event_core=True):
    occ = make_records().head(50)
    z = zipfile.ZipFile(path, "w")
    if event_core:
        ev = occ[["eventID", "eventDate", "decimalLatitude", "decimalLongitude"]]
        oc = occ.drop(columns=["eventDate", "decimalLatitude", "decimalLongitude"])
        z.writestr("event.txt", ev.to_csv(sep="\t", index=False))
        z.writestr("occurrence.txt", oc.to_csv(sep="\t", index=False))
        dwc = "http://rs.tdwg.org/dwc/terms/"
        ef = "".join(f'<field index="{i}" term="{dwc}{c}"/>' for i, c in enumerate(ev.columns))
        of = "".join(f'<field index="{i}" term="{dwc}{c}"/>' for i, c in enumerate(oc.columns))
        oi = list(oc.columns).index("eventID")
        meta = (f'<archive xmlns="http://rs.tdwg.org/dwc/text/"><core rowType="{dwc}Event" '
                f'fieldsTerminatedBy="\\t" ignoreHeaderLines="1"><files><location>event.txt</location></files>'
                f'<id index="0"/>{ef}</core><extension rowType="{dwc}Occurrence" fieldsTerminatedBy="\\t" '
                f'ignoreHeaderLines="1"><files><location>occurrence.txt</location></files><coreid index="{oi}"/>'
                f'{of}</extension></archive>')
        z.writestr("meta.xml", meta)
    z.close()
    return occ


def test_read_dwca_event_core(tmp_path):
    p = tmp_path / "a.zip"
    occ = _dwca(p)
    df = m.read_dwca(str(p))
    assert len(df) == 50
    assert list(df["eventDate"]) == list(occ["eventDate"])
    with pytest.raises(m.InputError):
        (tmp_path / "bad.zip").write_text("x")
        m.read_dwca(str(tmp_path / "bad.zip"))


# ---------------------------------------------------------------- end to end (csv)
def test_run_csv_synthetic(tmp_path, synth_csv, prot_csv):
    out = tmp_path / "out"
    a = run_args(out, "--source", "csv", "--input", str(synth_csv), "--aoi", "0,50,10,56",
                 "--protected-csv", str(prot_csv))
    res = m.run(a)
    for f in ("records.csv", "bin_metrics.csv", "trends.csv", "species_trends.csv", "species_by_bin.csv",
              "turnover.csv", "species_changes.csv", "summary.json", "summary.csv", "timeseries.png",
              "species_trends.png"):
        assert (out / f).exists(), f
    total = sum(sum(v[2]) for v in DESIGN.values())
    assert res["totals"]["records"] == total and res["totals"]["species"] == len(DESIGN)
    assert res["filtering"]["outside_period"] == 1 and res["filtering"]["outside_aoi"] == 1
    assert res["filtering"]["no_coordinates"] == 1
    bm = pd.read_csv(out / "bin_metrics.csv")
    allb = bm[bm["group"] == "ALL"].sort_values("bin_start")
    assert list(allb["n_records"]) == [sum(v[2][i] for v in DESIGN.values()) for i in range(NBINS)]
    assert list(allb["n_species"]) == [5] * NBINS
    assert allb["richness_rarefied"].max() <= 5 + 1e-9
    tele = bm[bm["group"] == "Teleostei"]
    assert (tele["share_records"] + bm[bm["group"] == "Elasmobranchii"]["share_records"].values).round(9).eq(1).all()
    st = pd.read_csv(out / "species_trends.csv")
    s = st[st["group"] == "ALL"].set_index("species")["status"]
    assert s["Mullus surmuletus"] == "winner" and s["Gadus morhua"] == "loser"
    assert s["Clupea harengus"] == "stable" and s["Raja clavata"] == "loser"
    chg = pd.read_csv(out / "species_changes.csv")
    c = chg[chg["group"] == "ALL"].set_index("species")["change"]
    assert c["Sardina pilchardus"] == "gained" and c["Raja clavata"] == "lost"
    assert c["Gadus morhua"] == "persistent"
    tu = pd.read_csv(out / "turnover.csv")
    fl = tu[(tu["group"] == "ALL") & (tu["comparison"] == "first_last")].iloc[0]
    assert (fl["n_shared"], fl["n_only_first"], fl["n_only_second"]) == (4, 1, 1)
    assert st.set_index(["group", "species"]).loc[("ALL", "Raja clavata"), "protection"] == "OSPAR"
    js = json.loads((out / "summary.json").read_text())
    assert js["totals"]["protected_species"] == 1 and js["gained_lost_all"]["gained"] == 1
    assert "Mullus surmuletus" in js["winners"] and "Gadus morhua" in js["losers"]


def test_protected_only_groups_and_abundance(tmp_path, synth_csv, prot_csv):
    a = run_args(tmp_path / "p", "--source", "csv", "--input", str(synth_csv), "--protected-csv", str(prot_csv),
                 "--protected-only", "true", "--png", "false", "--min-records-bin", "1")
    res = m.run(a)
    assert res["totals"]["species"] == 1
    a = run_args(tmp_path / "g", "--source", "csv", "--input", str(synth_csv), "--groups", "Elasmobranchii",
                 "--weight", "abundance", "--png", "false", "--group-rank", "class")
    res = m.run(a)
    assert res["totals"]["groups"] == ["Elasmobranchii"] and res["totals"]["species"] == 2
    bm = pd.read_csv(tmp_path / "g" / "bin_metrics.csv")
    assert bm["abundance_total"].notna().all()


def test_no_sufficient_bin(tmp_path, synth_csv):
    """Tiny AOI: no bin reaches --min-records-bin -> outputs with 'insufficient data', not a crash (exit 1)."""
    out = tmp_path / "few"
    a = run_args(out, "--source", "csv", "--input", str(synth_csv), "--min-records-bin", "100000")
    res = m.run(a)
    assert res["totals"]["sufficient_bins_all"] == 0 and res["significant_group_trends"] == []
    assert res["trends_all_groups"] == {} and res["turnover_all"] is None
    tr = pd.read_csv(out / "trends.csv")
    assert list(tr.columns) == m.TREND_COLUMNS and len(tr) == 0
    assert (out / "summary.json").exists() and m.main(["--source", "csv", "--input", str(synth_csv),
                                                       "--min-records-bin", "100000", "--png", "false",
                                                       "--output-dir", str(tmp_path / "few2")]) == 0


def test_taxon_filter_csv_and_effort_none(tmp_path, synth_csv):
    a = run_args(tmp_path / "t", "--source", "csv", "--input", str(synth_csv), "--taxon", "Gadus morhua,105883",
                 "--effort", "none", "--png", "false", "--min-records-bin", "1", "--group-rank", "none")
    res = m.run(a)
    assert res["totals"]["species"] == 2
    bm = pd.read_csv(tmp_path / "t" / "bin_metrics.csv")
    assert bm["richness_rarefied"].isna().all() and set(bm["group"]) == {"ALL"}


# ---------------------------------------------------------------- mocked APIs
def _obis_records():
    df = make_records().head(-5)
    df = df.rename(columns={"occurrenceID": "id"})
    df["aphiaID"] = df["scientificNameID"].str.extract(r"(\d+)$")[0].astype(int)
    df["species"] = df["scientificName"]
    df["date_year"] = df["eventDate"].str[:4].astype(int)
    df["dataset_id"] = df.pop("datasetID")
    return df.drop(columns=["scientificNameID"])


def test_obis_records_mode(tmp_path, monkeypatch):
    recs = _obis_records().sort_values("id").to_dict("records")

    def fake(url, params=None, **kw):
        if "/taxon/" in url:
            return {"results": [{"taxonID": 1}]}
        if params.get("size") == 1:
            return {"total": len(recs)}
        after = params.get("after")
        rest = [r for r in recs if after is None or r["id"] > after]
        return {"total": len(recs), "results": rest[:5000]}

    monkeypatch.setattr(m, "http_json", fake)
    a = run_args(tmp_path / "o", "--source", "obis", "--taxon", "11676", "--aoi", "0,50,10,56", "--png", "false")
    res = m.run(a)
    assert res["parameters"]["obis_mode_used"] == "records"
    assert res["totals"]["records"] == sum(sum(v[2]) for v in DESIGN.values())


def test_obis_checklist_mode(tmp_path, monkeypatch):
    def fake(url, params=None, **kw):
        if "/taxon/" in url:
            return {"results": [{"taxonID": 1}]}
        if url.endswith("/occurrence"):
            return {"total": 10 ** 7}
        i = (int(params["startdate"][:4]) - 2000) // 3
        res = [{"taxonRank": "Species", "species": sp, "speciesid": aph, "records": n[i], "class": cls}
               for sp, (cls, aph, n) in DESIGN.items() if n[i]]
        res.append({"taxonRank": "Genus", "scientificName": "Gadus", "records": 99, "class": "Teleostei"})
        return {"total": len(res), "results": res if params.get("skip", 0) == 0 else []}

    monkeypatch.setattr(m, "http_json", fake)
    a = run_args(tmp_path / "c", "--source", "obis", "--png", "false")
    res = m.run(a)
    assert res["parameters"]["obis_mode_used"] == "checklist"
    assert res["totals"]["records"] == sum(sum(v[2]) for v in DESIGN.values())
    st = pd.read_csv(tmp_path / "c" / "species_trends.csv")
    s = st[st["group"] == "ALL"].set_index("species")["status"]
    assert s["Mullus surmuletus"] == "winner" and s["Gadus morhua"] == "loser"
    a = run_args(tmp_path / "c2", "--source", "obis", "--obis-mode", "records", "--max-records", "1000")
    with pytest.raises(m.InputError):
        m.run(a)


def test_gbif_limit_and_records(tmp_path, monkeypatch):
    recs = _obis_records().rename(columns={"id": "key"})
    recs["year"] = recs.pop("date_year")
    recs = recs.drop(columns=["aphiaID"]).to_dict("records")

    def fake(url, params=None, **kw):
        if url.endswith("/species/match"):
            return {"usageKey": 8084280} if params["name"] == "Gadus morhua" else {}
        if params.get("limit") == 0:
            return {"count": len(recs)}
        sel = [r for r in recs if r["year"] == int(params["year"])]  # paged per year
        o = params["offset"]
        return {"count": len(sel), "results": sel[o:o + 300], "endOfRecords": o + 300 >= len(sel)}

    monkeypatch.setattr(m, "http_json", fake)
    a = run_args(tmp_path / "g", "--source", "gbif", "--aoi", "0,50,10,56", "--png", "false")
    res = m.run(a)
    assert res["totals"]["records"] == sum(sum(v[2]) for v in DESIGN.values())
    a = run_args(tmp_path / "g2", "--source", "gbif", "--max-records", "10")
    with pytest.raises(m.InputError):
        m.run(a)
    a = run_args(tmp_path / "g3", "--source", "gbif", "--taxon", "Nonexistus")
    with pytest.raises(m.NotFoundError):
        m.run(a)


# ---------------------------------------------------------------- exit codes
def test_main_exit_codes(tmp_path, synth_csv):
    o = str(tmp_path / "x")
    assert m.main(["--source", "csv", "--input", str(tmp_path / "missing.csv"), "--output-dir", o]) == 3
    assert m.main(["--source", "csv", "--output-dir", o]) == 2
    assert m.main(["--source", "csv", "--input", str(synth_csv), "--aoi", "100,0,110,10", "--output-dir", o]) == 3
    assert m.main(["--source", "csv", "--input", str(synth_csv), "--start-year", "2000", "--end-year", "2017",
                   "--bin-years", "3", "--png", "false", "--output-dir", o]) == 0


def test_bundled_protected_list():
    p = m.load_protected(m.PROTECTED_CSV_DEFAULT)
    assert p["n"] > 300 and 137117 in p["aphia"]  # Phocoena phocoena
    assert m.protection_of("Phocoena phocoena", np.nan, np.nan, p) != ""


def test_independent_validator_on_synthetic(tmp_path, synth_csv, capsys):
    import validate_outputs as v
    out = tmp_path / "v"
    m.run(run_args(out, "--source", "csv", "--input", str(synth_csv), "--aoi", "0,50,10,56", "--png", "false"))
    v.FAIL.clear()
    assert v.main([str(out)]) == 0, capsys.readouterr().out


def test_trend_ignores_float_noise():
    t = m.trend_test([1, 2, 3, 4, 5, 6], [5.0, 4.999999999999, 5.0, 5.000000000001, 5.0, 4.9999999999], 0.05, 4)
    assert t["mk_s"] == 0 and t["mk_p"] == 1.0 and t["sen_slope_per_year"] == 0
