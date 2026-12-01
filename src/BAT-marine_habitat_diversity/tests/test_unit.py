"""Offline unit and end-to-end tests (synthetic data + bundled sample; no network)."""
import csv
import json
import math

import numpy as np
import pytest

import habitat_diversity_analysis as m
from conftest import SAMPLE, SAMPLE_AOI, base_args


# ---------------------------------------------------------------- parameters
def test_cli_overrides_env_and_env_only():
    env = {"MHD_AOI": "1,50,2,51", "MHD_RESOLUTION": "300", "MHD_PNG": "no", "MHD_SCHEMES": "landform"}
    a = m.parse_args([], env=env)
    assert a.aoi == "1,50,2,51" and a.resolution == 300 and a.png is False
    assert a.scheme_list == ["landform", "combined"]  # primary scheme is added
    a = m.parse_args(["--resolution", "100", "--png", "true"], env=env)
    assert a.resolution == 100 and a.png is True


def test_negative_bbox_after_flag():
    a = m.parse_args(["--aoi", "-5.25,48.3,-4.95,48.5"], env={})
    assert m.parse_bbox(a.aoi) == (-5.25, 48.3, -4.95, 48.5)


@pytest.mark.parametrize("argv,env", [
    ([], {}),                                                       # aoi missing
    (["--aoi", "1,2,3"], {}),
    (["--aoi", "1,50,2,51", "--window", "4"], {}),
    (["--aoi", "1,50,2,51", "--schemes", "landform,foo"], {}),
    (["--aoi", "1,50,2,51", "--env-vars", "thetao,xyz"], {}),
    (["--aoi", "1,50,2,51", "--depth-breaks", "80,30"], {}),
    (["--aoi", "1,50,2,51", "--bpi-fine", "1000,200"], {}),
    ([], {"MHD_AOI": "1,50,2,51", "MHD_PRIMARY_SCHEME": "nope"}),
    ([], {"MHD_AOI": "1,50,2,51", "MHD_RESOLUTION": "-5"}),
])
def test_invalid_parameters(argv, env):
    with pytest.raises(m.InputError):
        a = m.parse_args(argv, env=env)
        if "," in a.aoi:
            m.parse_bbox(a.aoi)


@pytest.mark.parametrize("text", ["5,50,4,51", "a,b,c,d", "0,0,200,1"])
def test_bad_bbox(text):
    with pytest.raises(m.InputError):
        m.parse_bbox(text)


def test_str2bool():
    assert m.str2bool("ON") and m.str2bool("1") and not m.str2bool("off") and not m.str2bool("No")


# ---------------------------------------------------------------- terrain
def test_slope_of_plane():
    res = 100.0
    x = np.arange(30) * res
    z = np.tile(0.05 * x, (30, 1))          # 5 % rise eastwards
    s = m.slope_deg(z, res)
    assert np.allclose(s[1:-1, 1:-1], math.degrees(math.atan(0.05)), atol=1e-9)
    gx, gy = m.gradient_horn(z, res)
    assert np.allclose(gx[5:-5, 5:-5], 0.05) and np.allclose(gy[5:-5, 5:-5], 0)
    # rows run north -> south: values increasing downwards = decreasing northwards
    gx, gy = m.gradient_horn(z.T.copy(), res)
    assert np.allclose(gy[5:-5, 5:-5], -0.05)
    # along a coastline (NaN = land) and at the grid edges the slope stays exact on a plane
    zc = z.copy()
    zc[:, :8] = np.nan
    zc[:4, :12] = np.nan
    s = m.slope_deg(zc, res)
    assert np.allclose(s[np.isfinite(zc)], math.degrees(math.atan(0.05)), atol=1e-9)


def test_bpi_hill_pit_plane():
    res = 100.0
    yy, xx = np.mgrid[0:81, 0:81]
    plane = -50 - 0.02 * xx * res
    assert np.nanmax(np.abs(m.bpi(plane, res, 0, 1000)[15:-15, 15:-15])) < 1e-6
    hill = plane + 20 * np.exp(-(((xx - 40) / 4) ** 2 + ((yy - 40) / 4) ** 2))
    b = m.bpi(hill, res, 100, 1000)
    assert b[40, 40] > 10
    pit = plane - 20 * np.exp(-(((xx - 40) / 4) ** 2 + ((yy - 40) / 4) ** 2))
    assert m.bpi(pit, res, 100, 1000)[40, 40] < -10
    # NaN (land) cells stay NaN and do not poison neighbours
    hill[:5, :5] = np.nan
    b = m.bpi(hill, res, 100, 1000)
    assert np.isnan(b[0, 0]) and np.isfinite(b[6, 6])


def test_vrm_flat_vs_rough():
    res = 50.0
    yy, xx = np.mgrid[0:40, 0:40]
    plane = -0.1 * xx * res
    assert np.nanmax(m.vrm(plane, res, 3)) < 1e-9
    rough = plane + np.random.default_rng(0).normal(0, 20, plane.shape)
    v = m.vrm(rough, res, 3)
    assert np.nanmean(v) > 0.01 and np.nanmax(v) <= 1


def test_landform_classes():
    z = np.zeros((3, 3))
    fz = np.array([[0, 0, 0], [2, -2, 0], [0, 0, 0]], float)
    bz = np.array([[2, -2, 0], [0, 0, 0], [0, 0, 0]], float)
    sl = np.array([[0, 0, 5], [0, 0, 0], [0, 0, 0]], float)
    lf = m.landform_classes(fz, bz, sl + z, 1.0, 2.0)
    assert lf.tolist() == [[2, 1, 3], [5, 4, 6], [6, 6, 6]]


def test_depth_zones():
    codes, labels = m.depth_zones(np.array([5, 30, 79.9, 250, 5000]), [30, 80, 200, 1000])
    assert codes.tolist() == [1, 2, 2, 4, 5]
    assert labels == {1: "0-30 m", 2: "30-80 m", 3: "80-200 m", 4: "200-1000 m", 5: ">1000 m"}


# ---------------------------------------------------------------- diversity
def test_diversity_from_counts():
    d = m.diversity_from_counts([50, 50])
    assert d["richness"] == 2 and math.isclose(d["shannon"], math.log(2))
    assert math.isclose(d["simpson"], 0.5) and math.isclose(d["inverse_simpson"], 2)
    assert math.isclose(d["evenness"], 1) and math.isclose(d["effective_number"], 2)
    d = m.diversity_from_counts([100, 0])
    assert d["richness"] == 1 and d["shannon"] == 0 and d["simpson"] == 0 and d["evenness"] is None
    d = m.diversity_from_counts([1, 2, 3, 4])
    p = np.array([1, 2, 3, 4]) / 10
    assert math.isclose(d["shannon"], -(p * np.log(p)).sum()) and math.isclose(d["simpson"], 1 - (p ** 2).sum())


def test_window_diversity_against_brute_force():
    rng = np.random.default_rng(1)
    cls = rng.integers(0, 5, size=(25, 30)).astype("uint16")   # 0 = no data
    valid = cls > 0
    w, mv = 5, 0.5
    r = m.window_diversity(cls, valid, w, mv)
    h = w // 2
    for i in range(cls.shape[0]):
        for j in range(cls.shape[1]):
            win = cls[max(0, i - h):i + h + 1, max(0, j - h):j + h + 1]
            v = win[win > 0]
            if not valid[i, j] or v.size < mv * w * w:
                assert np.isnan(r["shannon"][i, j])
                continue
            d = m.diversity_from_counts(np.bincount(v))
            assert r["richness"][i, j] == d["richness"]
            assert math.isclose(r["shannon"][i, j], d["shannon"], abs_tol=1e-9)
            assert math.isclose(r["simpson"][i, j], d["simpson"], abs_tol=1e-9)


def test_window_two_halves():
    cls = np.ones((11, 20), "uint16")
    cls[:, 10:] = 2
    r = m.window_diversity(cls, cls > 0, 3, 0.5)
    assert r["richness"][5, 2] == 1 and r["richness"][5, 10] == 2
    assert math.isclose(r["shannon"][5, 2], 0) and r["shannon"][5, 10] > 0.6


def test_kmeans_separated_blobs_and_determinism():
    rng = np.random.default_rng(3)
    X = np.vstack([rng.normal(0, 0.1, (300, 2)), rng.normal(5, 0.1, (200, 2)), rng.normal([0, 5], 0.1, (100, 2))])
    lab, C = m.kmeans(X, 3, seed=7)
    assert len(set(lab[:300])) == 1 and len(set(lab[300:500])) == 1 and len(set(lab[500:])) == 1
    assert len({lab[0], lab[300], lab[500]}) == 3
    lab2, _ = m.kmeans(X, 3, seed=7)
    assert (lab == lab2).all()
    with pytest.raises(m.InputError):
        m.kmeans(X[:2], 3)


# ---------------------------------------------------------------- end to end (synthetic)
def _summary(out):
    return json.loads((out / "summary.json").read_text())


def test_full_run_synthetic(synth):
    out = synth["tmp"] / "out"
    assert m.main(base_args(synth, out, "--png", "true")) == 0
    s = _summary(out)
    for f in ["terrain_cog.tif", "environment_cog.tif", "classes.csv", "summary.csv", "quicklook.png",
              "diversity_combined_cog.tif"] + [f"class_{k}_cog.tif" for k in m.ALL_SCHEMES]:
        assert (out / f).exists(), f
    assert set(s["diversity"]) == set(m.ALL_SCHEMES)
    assert s["diversity"]["substrate"]["richness"] == 2
    assert s["diversity"]["biozone"]["richness"] == 2
    assert s["diversity"]["kmeans"]["richness"] == 6
    assert "Broad crest / high" in [c["label"] for c in s["diversity"]["landform"]["classes"]]
    # combined = biozone x substrate x landform; the polygons couple biozone and substrate
    labels = [c["label"] for c in s["diversity"]["combined"]["classes"]]
    assert all(lab.count(" | ") == 2 for lab in labels)
    assert s["diversity"]["combined"]["richness"] >= s["diversity"]["landform"]["richness"]
    # 3-depth zones for 40-100 m with breaks 30,80,200
    assert [c["label"] for c in s["diversity"]["depth_zone"]["classes"]] == ["30-80 m", "80-200 m"]
    env = s["environment"]
    assert 34.1 < env["so"]["mean"] < 34.9 and 8.0 < env["thetao"]["mean"] < 8.6
    for d in s["diversity"].values():
        assert math.isclose(sum(c["proportion"] for c in d["classes"]), 1, abs_tol=1e-5)
    rows = list(csv.DictReader(open(out / "summary.csv")))
    assert {r["scheme"] for r in rows} == set(m.ALL_SCHEMES)
    import rasterio
    with rasterio.open(out / "class_combined_cog.tif") as src:
        assert src.crs.to_epsg() == 3035 and src.res == (500, 500)
        a = src.read(1)
    assert int((a > 0).sum()) == s["diversity"]["combined"]["classified_cells"]
    with rasterio.open(out / "diversity_combined_cog.tif") as src:
        assert src.descriptions == ("richness", "shannon", "simpson", "evenness")


def test_env_only_run(synth, monkeypatch):
    out = synth["tmp"] / "envonly"
    monkeypatch.setenv("MHD_AOI", synth["aoi"])
    monkeypatch.setenv("MHD_BATHYMETRY", synth["bathy"])
    monkeypatch.setenv("MHD_HABITATS", "none")
    monkeypatch.setenv("MHD_ENV_SOURCE", "none")
    monkeypatch.setenv("MHD_RESOLUTION", "500")
    monkeypatch.setenv("MHD_SCHEMES", "landform,depth_zone,combined,kmeans")
    monkeypatch.setenv("MHD_PNG", "0")
    monkeypatch.setenv("MHD_OUTPUT_DIR", str(out))
    assert m.main([]) == 0
    s = _summary(out)
    assert set(s["diversity"]) == {"landform", "depth_zone", "combined", "kmeans"}
    assert s["environment"] == {} and s["kmeans"]["features"] == ["depth", "slope", "vrm", "bpi_broad"]
    # without EUSeaMap, combined = depth zone x landform
    assert s["diversity"]["combined"]["note"] == "depth_zone x landform"


def test_polygon_aoi(synth):
    out = synth["tmp"] / "poly"
    args = base_args(synth, out)
    args[1] = synth["aoi_poly"]
    assert m.main(args) == 0
    s = _summary(out)
    assert s["parameters"]["aoi_kind"] == "polygon"
    # triangle 0.4 x 0.3 deg -> about half its bbox area
    bbox_out = synth["tmp"] / "polybbox"
    a2 = base_args(synth, bbox_out)
    a2[1] = "2.3,54.15,2.7,54.45"
    assert m.main(a2) == 0
    ratio = s["area"]["sea_area_km2"] / _summary(bbox_out)["area"]["sea_area_km2"]
    assert 0.4 < ratio < 0.6


def test_land_is_excluded(synth):
    out = synth["tmp"] / "land"
    args = base_args(synth, out)
    args[1] = "2.0,54.4,2.3,54.6"            # contains the land corner
    assert m.main(args) == 0
    assert 0.05 < _summary(out)["area"]["land_or_nodata_fraction"] < 0.6


def test_error_exit_codes(synth):
    out = synth["tmp"] / "err"
    a = base_args(synth, out)
    a[3] = str(synth["tmp"] / "missing.tif")
    assert m.main(a) == m.EXIT_NOTFOUND
    a = base_args(synth, out)
    a[1] = "2.0,54.52,2.1,54.59"              # all land
    assert m.main(a) == m.EXIT_NOTFOUND
    assert m.main(base_args(synth, out, "--max-cells", "100")) == m.EXIT_INPUT
    assert m.main(base_args(synth, out, "--crs", "EPSG:4326")) == m.EXIT_INPUT
    assert m.main(base_args(synth, out, "--window", "2")) == m.EXIT_INPUT
    a = base_args(synth, out)
    a[7] = str(synth["tmp"] / "noenv")
    assert m.main(a) == m.EXIT_NOTFOUND
    # primary scheme needs EUSeaMap but habitats are disabled
    a = base_args(synth, out, "--primary-scheme", "eunis")
    a[5] = "none"
    assert m.main(a) == m.EXIT_NOTFOUND
    assert m.main(["--aoi", str(synth["tmp"] / "nofile.geojson")]) == m.EXIT_NOTFOUND


def test_habitat_rasterization_independent_of_feature_order(tmp_path):
    """Overlapping polygons (as in the generalised EUSeaMap layer) must not depend on the WFS order."""
    import argparse
    import random

    def sq(i, x0, x1, sub):
        return {"type": "Feature", "id": f"f.{i}", "properties": {"substrate": sub},
                "geometry": {"type": "Polygon", "coordinates": [[[x0, 54.0], [x1, 54.0], [x1, 54.3], [x0, 54.3],
                                                                 [x0, 54.0]]]}}
    feats = [sq(1, 2.0, 2.6, "Sand"), sq(2, 2.4, 3.0, "Rock"), sq(3, 2.3, 2.5, "Mud")]
    grid = m.make_grid(m.resolve_aoi("2.0,54.0,3.0,54.3"), "EPSG:3035", 1000, 0, 10**6)
    rasters = []
    for seed in range(4):
        random.Random(seed).shuffle(feats)
        p = tmp_path / f"h{seed}.geojson"
        p.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
        args = argparse.Namespace(habitats=str(p), habitats_required=False)
        f = m.fetch_habitats(args, grid, {}, None, [])
        arr, labels = m.rasterize_attr(f, "substrate", grid)
        rasters.append(np.vectorize(lambda c: labels.get(int(c), ""))(arr))
    assert all((r == rasters[0]).all() for r in rasters)
    assert {"Sand", "Rock", "Mud"} <= set(np.unique(rasters[0]))   # small polygon drawn on top


def test_placeholder_and_case_labels(tmp_path):
    """'Na' / 'Seabed' are unclassified (and mask what lies below); 'SAND' and 'Sand' are one class."""
    import argparse

    def sq(i, x0, x1, sub, eun):
        return {"type": "Feature", "id": f"f.{i}", "properties": {"substrate": sub, "eunis2019d": eun},
                "geometry": {"type": "Polygon", "coordinates": [[[x0, 54.0], [x1, 54.0], [x1, 54.3], [x0, 54.3],
                                                                 [x0, 54.0]]]}}
    feats = [sq(1, 2.0, 3.0, "Sand", "MC52: Atlantic circalittoral sand"),
             sq(2, 2.4, 2.6, "Seabed", "Na"), sq(3, 2.7, 2.9, "SAND", "MC52: Atlantic circalittoral sand")]
    p = tmp_path / "h.geojson"
    p.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    grid = m.make_grid(m.resolve_aoi("2.0,54.0,3.0,54.3"), "EPSG:3035", 1000, 0, 10**6)
    f = m.fetch_habitats(argparse.Namespace(habitats=str(p), habitats_required=False), grid, {}, None, [])
    for attr in ("substrate", "eunis2019d"):
        arr, labels = m.rasterize_attr(f, attr, grid)
        assert len(labels) == 1 and list(labels.values())[0] in ("Sand", "MC52: Atlantic circalittoral sand")
        assert (arr == 0).sum() > 0.1 * arr.size          # the 'Seabed'/'Na' strip is unclassified


def test_eusm_layer_and_wcs_scale():
    assert m.eusm_layer_for("auto", 200).endswith("_200") and m.eusm_layer_for("auto", 500).endswith("_400")
    assert m.eusm_layer_for("auto", 1000).endswith("_800") and m.eusm_layer_for("x:y", 1000) == "x:y"
    assert m.wcs_scale_factor(200) == 1.0 and m.wcs_scale_factor(250) == 1.0
    assert 0.3 < m.wcs_scale_factor(1000) < 0.4


def test_fetch_bounds_limited_to_aoi_plus_pad():
    """EPSG:3035 rectangle around the MPA Europe extent spans -92..108 E; requests must stay near the AOI."""
    g = m.make_grid(m.resolve_aoi("-41,20,47,89"), "EPSG:3035", 5000, 170_000, 10**7)
    b = g.bounds_wgs84()
    assert b[0] >= -180 and b[2] <= 180 and b[1] > 18 and b[3] <= 90
    assert g.bounds_wgs84(margin_deg=0.005)[3] <= 90          # WFS rejects lat > 90 (HTTP 400)
    assert b[0] < -41 and b[2] > 47 and b[1] < 20
    small = m.make_grid(m.resolve_aoi("-5.25,48.30,-4.95,48.50"), "EPSG:3035", 200, 6800, 10**7)
    sb = small.bounds_wgs84()
    # AOI +- 6.8 km (+1 cell): ~0.06 deg lat, ~0.1 deg lon
    assert -5.40 < sb[0] < -5.30 and -4.90 < sb[2] < -4.80 and 48.22 < sb[1] < 48.25 and 48.55 < sb[3] < 48.58


def test_http_get_retries_bad_gateway(monkeypatch):
    import io
    import urllib.error
    import urllib.request
    calls = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout):
        calls.append(1)
        if len(calls) < 4:
            raise urllib.error.HTTPError(req.full_url, 502, "Bad Gateway", {}, io.BytesIO(b""))
        return Resp(b"ok")

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(m.time, "sleep", lambda s: None)
    assert m.http_get("https://x/y", 5, retries=2) == b"ok" and len(calls) == 4   # 5xx: >= 5 attempts
    calls.clear()
    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout: (_ for _ in ()).throw(
        urllib.error.HTTPError(req.full_url, 404, "nf", {}, io.BytesIO(b"x"))))
    with pytest.raises(m.NotFoundError):
        m.http_get("https://x/y", 5)


def test_tiled_wcs_mosaic(monkeypatch):
    """Large AOIs are fetched as several WCS tiles (server limit) and mosaicked without seams."""
    import argparse
    import re
    from rasterio.io import MemoryFile
    from rasterio.transform import from_origin

    def surface(lon, lat):
        return -50 - 10 * (lon - 2) - 5 * (lat - 54)

    calls = []

    def fake_get(url, timeout, retries=3):
        if "DescribeCoverage" in url:      # envelope lat 11..90, lon -70.5..4.5 (clips the AOI at 4.5 E)
            return b"<x><gml:lowerCorner>11.0 -70.5</gml:lowerCorner><gml:upperCorner>90.0 4.5</gml:upperCorner></x>"
        lon_lo = float(re.search(r"Long%28([-\d.]+)%2C", url).group(1))
        if lon_lo > 4.5:
            raise m.NotFoundError("HTTP 404: Empty intersection after subsetting")
        lat0, lat1 = map(float, re.search(r"Lat%28([-\d.]+)%2C([-\d.]+)%29", url).groups())
        lon0, lon1 = map(float, re.search(r"Long%28([-\d.]+)%2C([-\d.]+)%29", url).groups())
        sf = re.search(r"SCALEFACTOR=([\d.]+)", url)
        res = m.EMODNET_RES_DEG / (float(sf.group(1)) if sf else 1)
        assert lon1 - lon0 <= m.WCS_TILE_DEG + 0.05 and lat1 - lat0 <= m.WCS_TILE_DEG + 0.05
        lon = np.arange(lon0, lon1, res) + res / 2
        lat = np.arange(lat1, lat0, -res) - res / 2
        a = surface(*np.meshgrid(lon, lat)).astype("float32")
        calls.append(url)
        with MemoryFile() as mf:
            with mf.open(driver="GTiff", width=a.shape[1], height=a.shape[0], count=1, dtype="float32",
                         crs="EPSG:4326", transform=from_origin(lon0, lat1, res, res)) as d:
                d.write(a, 1)
            return mf.read()

    flaky = {"n": 0}

    def flaky_get(url, timeout, retries=3):
        # the first tile request fails after all retries once (server error burst) -> retried in pass 2
        if "GetCoverage" in url and flaky["n"] == 0:
            flaky["n"] += 1
            raise RuntimeError("request failed after 7 attempts: HTTP Error 502: Bad Gateway")
        return fake_get(url, timeout, retries)

    monkeypatch.setattr(m, "http_get", flaky_get)
    monkeypatch.setattr(m.time, "sleep", lambda s: None)
    aoi = m.resolve_aoi("1.0,53.0,6.0,56.0")
    grid = m.make_grid(aoi, "EPSG:3035", 2000, 0, 10**6)
    args = argparse.Namespace(bathymetry="emodnet", resolution=2000.0, wcs_url="https://x/wcs",
                              bathy_coverage="emodnet__mean", timeout=10)
    src = {}
    a, tr, crs = m.fetch_bathymetry(args, grid, src, None)
    # envelope clips the AOI at 4.5 E -> fewer tiles, all of them inside the coverage
    assert src["bathymetry"]["tiles"] == len(calls) >= 4 and src["bathymetry"]["scale_factor"] < 1
    assert all(float(re.search(r"Long%28([-\d.]+)%2C", u).group(1)) < 4.5 for u in calls)
    z = m.warp_to_grid(a, tr, crs, grid, "average")
    from rasterio.warp import transform as wt
    rows, cols = np.mgrid[0:grid.height, 0:grid.width]
    xs, ys = grid.transform * (cols + 0.5, rows + 0.5)
    lon, lat = wt(grid.crs, "EPSG:4326", xs.ravel(), ys.ravel())
    lon, lat = np.array(lon).reshape(z.shape), np.array(lat).reshape(z.shape)
    expected = surface(lon, lat)
    # corners outside the AOI and the part east of the coverage envelope are not fetched
    inside = (lon > 1.0) & (lon < 4.45) & (lat > 53.0) & (lat < 56.0)
    assert np.isnan(z[(lon > 4.6) & (lat > 53.2) & (lat < 55.8)]).all()
    assert np.isfinite(z[inside]).mean() > 0.99 and np.nanmax(np.abs(z - expected)[inside]) < 0.2


# ---------------------------------------------------------------- bundled real sample (offline)
def test_bundled_iroise_sample(tmp_path):
    out = tmp_path / "iroise"
    rc = m.main(["--aoi", SAMPLE_AOI, "--bathymetry", str(SAMPLE / "bathymetry.tif"),
                 "--habitats", str(SAMPLE / "habitats.geojson"), "--env-source", str(SAMPLE),
                 "--png", "false", "--output-dir", str(out)])
    assert rc == 0
    s = _summary(out)
    d = s["diversity"]
    assert d["substrate"]["richness"] >= 3 and d["eunis"]["richness"] >= 5
    assert d["combined"]["richness"] > d["landform"]["richness"]
    assert 400 < s["area"]["sea_area_km2"] < 500       # Ouessant island is excluded
    assert 0 < s["terrain"]["depth_m"]["min"] and s["terrain"]["depth_m"]["max"] < 250
    assert 10 < s["environment"]["thetao"]["mean"] < 14
