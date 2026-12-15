"""Shared pytest fixtures: make captain_planning importable and provide small inputs."""
import sys
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

SAMPLE = APP / "data" / "sample_empirical"
SIM_FIXTURE = APP / "data" / "sim_fixture" / "init_cell_42_c10_s12_d0.3_t0.25.pkl"
MODELS = APP / "data" / "models"


@pytest.fixture
def sample_args():
    """CLI arguments of an empirical run on the bundled sample (without --output-dir)."""
    return ["--mode", "empirical", "--species-input", str(SAMPLE / "puvsp.csv"),
            "--planning-units", str(SAMPLE / "planning_units.csv"), "--cost", str(SAMPLE / "pu.csv"),
            "--locked-in", str(SAMPLE / "locked_in.geojson"), "--quicklook", "false"]


@pytest.fixture
def sim_args():
    """CLI arguments of a tiny simulated run on the bundled 10x10 system (4 protection units)."""
    return ["--mode", "simulated", "--sim-file", str(SIM_FIXTURE), "--sim-resolution", "5",
            "--time-steps", "6", "--start-protecting", "2", "--budget", "0.5", "--replicates", "1",
            "--quicklook", "false"]
