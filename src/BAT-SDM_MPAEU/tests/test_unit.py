"""Offline unit tests (no network)."""
import json
import math

import numpy as np
import pytest
from rasterio.transform import from_origin

import mpa_sdm_analysis as m
from conftest import TAXON

BASE = "https://obis-maps.s3.amazonaws.com/sdm/species"


# ---------------------------------------------------------------- parsing
def test_defaults_and_required():
    a = m.parse_args(["--taxonid", "151324"], env={})
    assert (a.model, a.scenario, a.decade, a.aoi, a.mask, a.threshold) == (
        "ensemble", "current", "dec50", "europe", "fit_region_max_depth", "p10")
    assert a.binary is True and a.compare_current is True and a.png is True
    with pytest.raises(m.InputError):
        m.parse_args([], env={})


def test_env_vars_and_cli_precedence():
    env = {"MPA_TAXONID": "151324", "MPA_MODEL": "rf", "MPA_SCENARIO": "ssp585", "MPA_DECADE": "dec100",
           "MPA_BINARY": "false", "MPA_AOI": "0,50,10,60", "MPA_THRESHOLD": "42.5"}
    a = m.parse_args([], env=env)
    assert (a.taxonid, a.model, a.scenario, a.decade, a.binary, a.aoi, a.threshold) == (
        151324, "rf", "ssp585", "dec100", False, "0,50,10,60", "42.5")
    a = m.parse_args(["--model", "maxent"], env=env)
    assert a.model == "maxent"


@pytest.mark.parametrize("env", [{"MPA_TAXONID": "1", "MPA_MODEL": "glm"},
                                 {"MPA_TAXONID": "1", "MPA_SCENARIO": "ssp999"},
                                 {"MPA_TAXONID": "abc"},
                                 {"MPA_TAXONID": "1", "MPA_BINARY": "maybe"},
                                 {"MPA_TAXONID": "-5"},
                                 {"MPA_TAXONID": "1", "MPA_THRESHOLD": "150"},
                                 {"MPA_TAXONID": "1", "MPA_THRESHOLD": "p99"}])
def test_bad_env_values(env):
    with pytest.raises(m.InputError):
        m.parse_args([], env=env)


def test_bad_cli_choice_exits():
    with pytest.raises(SystemExit) as e:
        m.parse_args(["--taxonid", "1", "--model", "glm"], env={})
    assert e.value.code == 2


@pytest.mark.parametrize("s,ok", [("-5,50,10,62", True), ("10,50,5,62", False), ("1,2,3", False),
                                  ("a,b,c,d", False), ("-200,0,0,10", False)])
def test_parse_bbox(s, ok):
    if ok:
        assert m.parse_bbox(s) == (-5.0, 50.0, 10.0, 62.0)
    else:
        with pytest.raises(m.InputError):
            m.parse_bbox(s)


def test_resolve_aoi_keywords_and_files(tmp_path):
    assert m.resolve_aoi("europe").bounds == m.EUROPE_BBOX
    assert m.resolve_aoi("global").bounds == (-180, -90, 180, 90)
    with pytest.raises(m.InputError):
        m.resolve_aoi("missing.geojson")
    gj = tmp_path / "aoi.geojson"
    gj.write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {},
        "geometry": {"type": "Polygon", "coordinates": [[[0, 50], [5, 50], [5, 55], [0, 50]]]}}]}))
    aoi = m.resolve_aoi(str(gj))
    assert aoi.kind == "polygon" and aoi.bounds == (0, 50, 5, 55)


def test_parse_threshold():
    assert m.parse_threshold("P10") == ("named", "p10")
    assert m.parse_threshold("37") == ("value", 37.0)


# ---------------------------------------------------------------- URLs
def test_build_urls_current_and_future():
    u = m.build_urls(BASE, 151324, "ensemble", "current", "dec100")
    root = f"{BASE}/taxonid=151324/model=mpaeu"
    assert u["prediction"] == f"{root}/predictions/taxonid=151324_model=mpaeu_method=ensemble_scen=current_cog.tif"
    assert u["mask"] == f"{root}/predictions/taxonid=151324_model=mpaeu_what=mask_cog.tif"
    assert u["thresholds"] == f"{root}/metrics/taxonid=151324_model=mpaeu_what=thresholds.parquet"
    u = m.build_urls(BASE + "/", 151324, "rf", "ssp245", "dec50")
    assert u["prediction"].endswith("method=rf_classification_ds_scen=ssp245_dec50_cog.tif")
    assert u["current"].endswith("method=rf_classification_ds_scen=current_cog.tif")
    assert "//taxonid" not in u["prediction"]


def test_build_urls_esm():
    u = m.build_urls(BASE, 111514, "esm", "ssp245", "dec50")
    assert u["prediction"].endswith("taxonid=111514_model=mpaeu_method=esm_scen=ssp245_dec50_cog.tif")
    assert u["current"].endswith("method=esm_scen=current_cog.tif")


def test_end_to_end_esm(fake_bucket, tmp_path):
    out = tmp_path / "esm"
    assert _run(fake_bucket, out, "--model", "esm", "--scenario", "ssp245", "--decade", "dec50",
                "--aoi", "-10,40,10,60", "--mask", "none") == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["parameters"]["model"] == "esm" and s["parameters"]["method_token"] == "esm"
    # threshold from the "esm" row (0.3 -> 30), not from another model's row
    assert s["threshold"]["value"] == 30
    assert s["change"]["loss_cells"] == 0


def test_build_urls_rejects_bad():
    with pytest.raises(m.InputError):
        m.build_urls(BASE, 1, "glm", "current", "dec50")
    with pytest.raises(m.InputError):
        m.build_urls(BASE, 1, "maxent", "ssp245", "dec75")


def test_gdal_path():
    assert m.gdal_path("https://x/y.tif") == "/vsicurl/https://x/y.tif"
    assert m.gdal_path("/data/y.tif") == "/data/y.tif"


# ---------------------------------------------------------------- statistics
def test_cell_area_matches_wgs84():
    tr = from_origin(-180, 90, 1.0, 1.0)
    a = m.cell_area_km2(tr, 180)
    # total surface of the WGS84 ellipsoid: 510,065,621.7 km2
    assert math.isclose(a.sum() * 360, 510_065_621.7, rel_tol=1e-8)
    assert a[0, 0] < a[89, 0]  # polar cells smaller than equatorial ones
    # equatorial 0.05 deg cell ~ 30.9 km2
    eq = m.cell_area_km2(from_origin(0, 0.05, 0.05, 0.05), 1)[0, 0]
    assert 30.5 < eq < 31.2


def test_suitability_stats_synthetic():
    v = np.ma.array([[10, 20], [30, 255]], mask=[[0, 0], [0, 1]])
    area = np.array([[2.0], [1.0]])
    s = m.suitability_stats(v, area, 20)
    assert s["n_cells"] == 3 and s["mean"] == 20 and s["median"] == 20
    assert math.isclose(s["sd"], np.std([10, 20, 30]))
    assert s["valid_area_km2"] == 5.0
    assert s["suitable_cells"] == 2 and s["suitable_area_km2"] == 3.0  # 20 (area 2) + 30 (area 1)
    assert math.isclose(s["area_weighted_mean"], (10 * 2 + 20 * 2 + 30) / 5)
    assert m.suitability_stats(np.ma.masked_all((2, 2)), area, 20)["mean"] is None


def test_change_stats_identities():
    rng = np.random.default_rng(0)
    cur = np.ma.array(rng.integers(0, 101, (50, 40)), mask=rng.random((50, 40)) < 0.1)
    fut = np.ma.array(rng.integers(0, 101, (50, 40)), mask=rng.random((50, 40)) < 0.1)
    area = m.cell_area_km2(from_origin(-10, 70, 0.05, 0.05), 50)
    s, code = m.change_stats(cur, fut, area, 50)
    assert math.isclose(s["gain_area_km2"] + s["stable_area_km2"], s["future_suitable_area_km2"])
    assert math.isclose(s["loss_area_km2"] + s["stable_area_km2"], s["current_suitable_area_km2"])
    assert math.isclose(s["pct_change"],
                        (s["future_suitable_area_km2"] / s["current_suitable_area_km2"] - 1) * 100)
    assert set(np.unique(code)) <= {0, 1, 2, 3, 255}
    assert (code == 3).sum() == s["gain_cells"]


def test_read_window_and_detect_scale(fake_bucket):
    u = m.build_urls(fake_bucket["base"], TAXON, "maxent", "current", "dec50")
    data, tr, prof = m.read_window(u["prediction"], (-5.5, 45.2, 4.9, 55))
    # window snapped outward to whole cells
    assert (tr.c, tr.f) == (-6.0, 55.0)
    assert data.shape == (10, 11)
    assert m.detect_scale(data, prof["dtype"]) == 100
    with pytest.raises(m.InputError):
        m.read_window(u["prediction"], (100, 0, 110, 10))
    with pytest.raises(m.NotFoundError):
        m.read_window(u["mask"], (0, 50, 5, 55), band_name="nope")


# ---------------------------------------------------------------- end-to-end (local mirror)
def _run(fake, out, *extra):
    argv = ["--taxonid", str(TAXON), "--base-url", fake["base"], "--species-csv", fake["csv"],
            "--output-dir", str(out), *extra]
    return m.main(argv)


def test_end_to_end_current(fake_bucket, tmp_path):
    import rasterio
    out = tmp_path / "o1"
    assert _run(fake_bucket, out, "--model", "maxent", "--aoi", "-10,40,10,60") == 0
    s = json.loads((out / "summary.json").read_text())
    for f in ("suitability_cog.tif", "binary_cog.tif", "summary.csv", "quicklook.png"):
        assert (out / f).exists()
    assert s["species"]["scientific_name"] == "Fakeus testus"
    assert s["threshold"]["value"] == 50  # p10 0.5 * 100
    st = s["statistics"]
    # mask removes the northern row (19 rows left); land removes 5x3 cells
    assert st["n_cells"] == 19 * 20 - 15
    cur = fake_bucket["cur"]
    valid = np.ones_like(cur, bool); valid[0, :] = False; valid[15:, :3] = False
    assert math.isclose(st["mean"], cur[valid].mean())
    with rasterio.open(out / "suitability_cog.tif") as r:
        assert r.crs.to_epsg() == 4326 and r.nodata == 255
        assert r.read(1)[0, 0] == 255
    with rasterio.open(out / "binary_cog.tif") as r:
        b = r.read(1)
        assert set(np.unique(b)) <= {0, 1, 255}


def test_end_to_end_future_change(fake_bucket, tmp_path):
    out = tmp_path / "o2"
    assert _run(fake_bucket, out, "--model", "ensemble", "--scenario", "ssp245", "--decade", "dec50",
                "--aoi", "-10,40,10,60", "--mask", "none") == 0
    s = json.loads((out / "summary.json").read_text())
    c = s["change"]
    assert (out / "change_cog.tif").exists()
    # shift +10 with threshold 50: cols with value 40,45 gain; none lost
    assert c["loss_cells"] == 0
    assert c["gain_cells"] == 2 * 20
    assert math.isclose(c["gain_area_km2"] + c["stable_area_km2"], c["future_suitable_area_km2"])
    assert math.isclose(c["loss_area_km2"] + c["stable_area_km2"], c["current_suitable_area_km2"])
    assert c["pct_change"] > 0


def test_polygon_aoi(fake_bucket, tmp_path):
    gj = tmp_path / "tri.geojson"
    gj.write_text(json.dumps({"type": "Feature", "properties": {}, "geometry": {
        "type": "Polygon", "coordinates": [[[-10, 40], [10, 40], [-10, 60], [-10, 40]]]}}))
    out = tmp_path / "o3"
    assert _run(fake_bucket, out, "--model", "maxent", "--aoi", str(gj), "--mask", "none") == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["parameters"]["aoi_kind"] == "polygon"
    assert 150 < s["statistics"]["n_cells"] < 210  # roughly half of 400 minus land


def test_unknown_taxon_and_missing_model(fake_bucket, tmp_path):
    assert m.main(["--taxonid", "12345", "--species-csv", fake_bucket["csv"], "--base-url",
                   fake_bucket["base"], "--output-dir", str(tmp_path / "x")]) == m.EXIT_NOTFOUND
    # in CSV but model not published (rf files absent) -> 3
    assert _run(fake_bucket, tmp_path / "y", "--model", "rf") == m.EXIT_NOTFOUND
    # not in CSV and CSV check skipped -> remote 404 -> 3
    assert m.main(["--taxonid", "12345", "--species-csv", "none", "--base-url", fake_bucket["base"],
                   "--output-dir", str(tmp_path / "z")]) == m.EXIT_NOTFOUND
    assert _run(fake_bucket, tmp_path / "w", "--aoi", "1,2") == m.EXIT_INPUT


def test_negative_bbox_on_cli():
    a = m.parse_args(["--taxonid", "1", "--aoi", "-4,51,9,61"], env={})
    assert m.resolve_aoi(a.aoi).bounds == (-4.0, 51.0, 9.0, 61.0)
