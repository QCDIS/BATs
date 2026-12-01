"""Integration test against EMODnet Bathymetry, EMODnet Seabed Habitats and Bio-ORACLE (needs internet).

Skipped unless the environment variable MHD_RUN_INTEGRATION=1 is set.
"""
import json
import os

import pytest

import habitat_diversity_analysis as m

pytestmark = pytest.mark.skipif(os.environ.get("MHD_RUN_INTEGRATION") != "1",
                                reason="set MHD_RUN_INTEGRATION=1 to query the online services")


def test_online_small_aoi(tmp_path):
    out = tmp_path / "online"
    # 0.1 x 0.08 deg off Ouessant at 250 m: bathymetry WCS, EUSeaMap WFS and Bio-ORACLE ERDDAP
    assert m.main(["--aoi", "-5.20,48.40,-5.10,48.48", "--resolution", "250", "--png", "false", "--habitats-required", "true",
                   "--output-dir", str(out)]) == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["sources"]["bathymetry"]["source"] == "EMODnet Bathymetry DTM"
    assert s["sources"]["habitats"]["layer"] == m.EUSM_LAYER
    assert set(s["sources"]["environment"]) == {"thetao", "so", "sws"}
    assert s["diversity"]["substrate"]["richness"] >= 1 and s["diversity"]["combined"]["richness"] >= 2
    assert s["area"]["sea_cells"] > 0


def test_online_outside_coverage(tmp_path):
    # middle of the Sahara: no sea cells in the EMODnet DTM -> exit 3
    assert m.main(["--aoi", "10,25,10.1,25.1", "--habitats", "none", "--env-source", "none",
                   "--output-dir", str(tmp_path)]) == m.EXIT_NOTFOUND
