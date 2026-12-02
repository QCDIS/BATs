"""Offline checks of the bundled AOI library in data/aoi/ (built by build_aois.py)."""
import csv
from pathlib import Path

import pytest

import mpa_sdm_analysis as m

AOI_DIR = Path(__file__).resolve().parents[1] / "data" / "aoi"
INDEX = AOI_DIR / "aois.csv"

pytestmark = pytest.mark.skipif(not INDEX.exists(), reason="data/aoi/aois.csv not bundled")


def _rows():
    with open(INDEX, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_index_matches_files():
    rows = _rows()
    ids = [r["aoi_id"] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate aoi_id"
    listed = {r["file"] for r in rows}
    on_disk = {p.relative_to(AOI_DIR).as_posix() for p in AOI_DIR.rglob("*.geojson")}
    assert listed == on_disk
    for r in rows:
        assert r["licence"] and r["attribution"] and r["source"], r["aoi_id"]
        assert int(r["grid_cells"]) >= 1 and float(r["area_km2"]) > 0, r["aoi_id"]
    # the core sets are complete
    types = {r["type"] for r in rows}
    assert {"study_area", "msfd_region", "msfd_subregion", "eez", "ices_ecoregion", "iho_sea_area",
            "convention_area", "convention_subregion", "natura2000"} <= types


def test_every_aoi_loads_as_polygon():
    from shapely.geometry import shape

    for r in _rows():
        aoi = m.resolve_aoi(str(AOI_DIR / r["file"]))
        assert aoi.kind == "polygon", r["aoi_id"]
        assert shape(aoi.geometry).is_valid, r["aoi_id"]
        bbox = [float(v) for v in r["bbox"].split(",")]
        assert aoi.bounds == pytest.approx(bbox, abs=1e-3), r["aoi_id"]
