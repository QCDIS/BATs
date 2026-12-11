import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mpa_sdm_analysis as m  # noqa: E402

TAXON = 999001


def _write_tif(path, arrays, transform, descriptions, dtype="uint8", nodata=255):
    import rasterio
    path.parent.mkdir(parents=True, exist_ok=True)
    h, w = arrays[0].shape
    with rasterio.open(path, "w", driver="GTiff", width=w, height=h, count=len(arrays), dtype=dtype,
                       crs="EPSG:4326", transform=transform, nodata=nodata) as dst:
        for i, (a, d) in enumerate(zip(arrays, descriptions), start=1):
            dst.write(a.astype(dtype), i)
            dst.set_band_description(i, d)


@pytest.fixture
def fake_bucket(tmp_path):
    """Local mirror of the S3 layout for one synthetic species on a 1-degree grid.

    Grid: lon -10..10, lat 40..60 (20x20). Current = 0..95 increasing west->east,
    future (ssp245_dec50) = current shifted +10 (capped 100); land (nodata) in the
    south-west corner; mask band fit_region_max_depth excludes the northern row.
    """
    from rasterio.transform import from_origin
    import pandas as pd

    tr = from_origin(-10, 60, 1.0, 1.0)
    cols = np.tile(np.arange(20) * 5, (20, 1)).astype("int16")  # 0..95
    cur = cols.copy()
    fut = np.clip(cols + 10, 0, 100)
    cur[15:, :3] = 255
    fut[15:, :3] = 255
    mask_other = np.ones((20, 20))
    fit = np.ones((20, 20))
    fit[0, :] = 0
    root = tmp_path / "species" / f"taxonid={TAXON}" / "model=mpaeu"
    pre = f"taxonid={TAXON}_model=mpaeu"
    for meth in ("ensemble", "maxent", "esm"):
        _write_tif(root / "predictions" / f"{pre}_method={meth}_scen=current_cog.tif", [cur], tr, ["current"])
        _write_tif(root / "predictions" / f"{pre}_method={meth}_scen=ssp245_dec50_cog.tif", [fut], tr, ["ssp245_dec50"])
    names = ["native_ecoregions", "fit_ecoregions", "fit_region", "fit_region_max_depth",
             "convex_hull", "minbounding_circle", "buffer100m"]
    _write_tif(root / "predictions" / f"{pre}_what=mask_cog.tif",
               [mask_other, mask_other, mask_other, fit, mask_other, mask_other, mask_other], tr, names)
    (root / "metrics").mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"model": ["maxent", "rf", "xgboost", "ensemble", "esm"], "p10": [0.5, 0.6, 0.7, 0.5, 0.3],
                  "mtp": [0.1, 0.1, 0.1, 0.1, 0.1], "max_spec_sens": [0.4, 0.4, 0.4, 0.4, 0.4]}
                 ).to_parquet(root / "metrics" / f"{pre}_what=thresholds.parquet")
    (root / f"{pre}_what=log.json").write_text(json.dumps({"taxonID": [[TAXON]]}))
    csv = tmp_path / "species.csv"
    csv.write_text('"AphiaID","species","kingdom","phylum","class","order","family","genus","possibleLicense"\n'
                   f'{TAXON},"Fakeus testus","Animalia","Chordata","Teleostei","X","Fakidae","Fakeus","CC-BY"\n')
    return {"base": str(tmp_path / "species"), "csv": str(csv), "transform": tr, "cur": cur, "fut": fut,
            "tmp": tmp_path}
