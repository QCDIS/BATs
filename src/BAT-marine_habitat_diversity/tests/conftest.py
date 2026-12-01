import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import habitat_diversity_analysis as m  # noqa: E402

SAMPLE = ROOT / "data" / "sample_iroise"
SAMPLE_AOI = "-5.25,48.30,-4.95,48.50"


def write_tif(path, arr, transform, crs="EPSG:4326", nodata=None):
    import rasterio
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", driver="GTiff", width=arr.shape[1], height=arr.shape[0], count=1,
                       dtype="float32", crs=crs, transform=transform, nodata=nodata) as dst:
        dst.write(arr.astype("float32"), 1)


@pytest.fixture
def synth(tmp_path):
    """Synthetic seascape in EPSG:4326 (lon 2-3, lat 54-54.6, 0.005 deg cells).

    Elevation: plane deepening eastwards (-40 m at lon 2 to -100 m at lon 3), a Gaussian
    seamount (+30 m) at (2.5, 54.3) and land (+5 m) in the north-west corner (lon<2.15, lat>54.5).
    Habitats: two polygons split at lon 2.5 (west Sand / shallow, east Rock / deep).
    Environment: thetao gradient in lat, so gradient in lon (0.05 deg grid).
    """
    from rasterio.transform import from_origin
    res = 0.005
    lon = 2.0 + res / 2 + np.arange(200) * res
    lat = 54.6 - res / 2 - np.arange(120) * res
    LON, LAT = np.meshgrid(lon, lat)
    elev = -40 - 60 * (LON - 2.0)
    elev += 30 * np.exp(-(((LON - 2.5) / 0.05) ** 2 + ((LAT - 54.3) / 0.03) ** 2))
    elev[(LON < 2.15) & (LAT > 54.5)] = 5.0
    write_tif(tmp_path / "bathy.tif", elev, from_origin(2.0, 54.6, res, res))

    def poly(x0, x1, props):
        return {"type": "Feature", "properties": props,
                "geometry": {"type": "Polygon", "coordinates": [[[x0, 53.9], [x1, 53.9], [x1, 54.7],
                                                                 [x0, 54.7], [x0, 53.9]]]}}
    fc = {"type": "FeatureCollection", "features": [
        poly(1.9, 2.5, {"substrate": "Sand", "biozone": "Shallow circalittoral",
                        "eunis2019d": "MC52: Atlantic circalittoral sand"}),
        poly(2.5, 3.1, {"substrate": "Rock or other hard substrata", "biozone": "Deep circalittoral",
                        "eunis2019d": "MD12: Atlantic offshore circalittoral rock"}),
    ]}
    (tmp_path / "hab.geojson").write_text(json.dumps(fc))
    env = tmp_path / "env"
    elon = 1.9 + 0.025 + np.arange(26) * 0.05
    elat = 54.7 - 0.025 - np.arange(16) * 0.05
    ELON, ELAT = np.meshgrid(elon, elat)
    write_tif(env / "thetao.tif", 8 + (ELAT - 54), from_origin(1.9, 54.7, 0.05, 0.05))
    write_tif(env / "so.tif", 34 + (ELON - 2), from_origin(1.9, 54.7, 0.05, 0.05))
    aoi = tmp_path / "aoi.geojson"
    aoi.write_text(json.dumps({"type": "Feature", "properties": {}, "geometry": {
        "type": "Polygon", "coordinates": [[[2.3, 54.15], [2.7, 54.15], [2.5, 54.45], [2.3, 54.15]]]}}))
    return {"bathy": str(tmp_path / "bathy.tif"), "hab": str(tmp_path / "hab.geojson"), "env": str(env),
            "aoi": "2.2,54.1,2.8,54.5", "aoi_poly": str(aoi), "tmp": tmp_path}


def base_args(s, out, *extra):
    return ["--aoi", s["aoi"], "--bathymetry", s["bathy"], "--habitats", s["hab"], "--env-source", s["env"],
            "--env-vars", "thetao,so", "--resolution", "500", "--bpi-fine", "500,1500",
            "--bpi-broad", "1500,6000", "--png", "false", "--output-dir", str(out), *extra]
