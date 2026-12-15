"""Opt-in integration tests (network). Run with CAPTAIN_RUN_INTEGRATION=1.

1. The bundled models are byte-identical to trained_models.zip on Zenodo 5643665.
2. The CAPTAIN notebook's empirical dataset (Carrasco et al. 2020, Madagascar; Zenodo 5643665
   empirical_data.zip) runs through the BAT on a regional subset, with zero costs handled as
   CAPTAIN does.
"""
import hashlib
import io
import json
import os
import urllib.request
import zipfile

import pytest

import captain_planning as cp
from conftest import MODELS

RUN = os.environ.get("CAPTAIN_RUN_INTEGRATION", "").lower() in ("1", "true", "yes")
pytestmark = pytest.mark.skipif(not RUN, reason="set CAPTAIN_RUN_INTEGRATION=1 to run network tests")
ZENODO = "https://zenodo.org/records/5643665/files/{}?download=1"
MD5 = {"trained_models.zip": "dec55065a390e8024bc909955192dcde",
       "empirical_data.zip": "1785eb06395a73bce407239b9c4f0ec7"}


def fetch(name):
    with urllib.request.urlopen(ZENODO.format(name), timeout=300) as r:
        data = r.read()
    assert hashlib.md5(data).hexdigest() == MD5[name], f"{name}: md5 differs from the Zenodo record"
    return zipfile.ZipFile(io.BytesIO(data))


def test_bundled_models_match_zenodo():
    z = fetch("trained_models.zip")
    reg = cp.load_registry(MODELS)
    for m in reg.values():
        assert z.read(f"trained_models/{m['file']}") == (MODELS / m["file"]).read_bytes(), m["file"]


def test_madagascar_subset(tmp_path):
    z = fetch("empirical_data.zip")
    z.extractall(tmp_path)
    d = tmp_path / "empirical_data"
    out = tmp_path / "out"
    rc = cp.main(["--mode", "empirical", "--species-input", str(d / "puvsp.csv"),
                  "--planning-units", str(d / "Planning_Units.csv"), "--cost", str(d / "pu.csv"),
                  "--aoi", "44.5,-25.7,46.5,-24.0", "--budget", "0.1", "--replicates", "2",
                  "--quicklook", "false", "--output-dir", str(out)])
    assert rc == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["inputs"]["n_planning_units"] > 100 and s["inputs"]["n_species"] > 50
    assert any("cost 0" in w for w in s["warnings"])
    for p, r in s["results"].items():
        assert r["cost_spent"] <= s["budget"]["absolute"] + 1e-6
        assert 0 <= r["species_target_met_fraction"] <= 1
