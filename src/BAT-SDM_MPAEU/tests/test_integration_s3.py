"""Integration test against the public bucket s3://obis-maps (needs internet).

Skipped unless the environment variable MPA_RUN_INTEGRATION=1 is set.
"""
import json
import math
import os

import pytest

import mpa_sdm_analysis as m

pytestmark = pytest.mark.skipif(os.environ.get("MPA_RUN_INTEGRATION") != "1",
                                reason="set MPA_RUN_INTEGRATION=1 to hit S3")

NORTH_SEA = "-4,51,9,61"


def test_s3_current_and_future(tmp_path):
    out = tmp_path / "cur"
    assert m.main(["--taxonid", "151324", "--aoi", NORTH_SEA, "--output-dir", str(out)]) == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["species"]["scientific_name"] == "Sebastes norvegicus"
    assert s["grid"]["value_scale"] == "0-100"
    st = s["statistics"]
    assert st["n_cells"] > 0 and 0 <= st["mean"] <= 100 and not math.isnan(st["sd"])

    out = tmp_path / "fut"
    assert m.main(["--taxonid", "151324", "--scenario", "ssp245", "--decade", "dec50",
                   "--aoi", NORTH_SEA, "--output-dir", str(out)]) == 0
    c = json.loads((out / "summary.json").read_text())["change"]
    assert math.isclose(c["gain_area_km2"] + c["stable_area_km2"], c["future_suitable_area_km2"], rel_tol=1e-9)
    assert math.isclose(c["loss_area_km2"] + c["stable_area_km2"], c["current_suitable_area_km2"], rel_tol=1e-9)


def test_s3_unknown_taxon(tmp_path):
    assert m.main(["--taxonid", "999999999", "--output-dir", str(tmp_path)]) == m.EXIT_NOTFOUND
    assert m.main(["--taxonid", "999999999", "--species-csv", "none",
                   "--output-dir", str(tmp_path)]) == m.EXIT_NOTFOUND
