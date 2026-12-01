"""Offline unit tests for mpa_sdm_ssp_analysis.py (no network).

The fake bucket (conftest.py) publishes only `current` and `ssp245_dec50`,
so the other SSP x period combinations exercise the not-found path.
"""
import csv
import json

import pytest

import mpa_sdm_analysis as m
import mpa_sdm_ssp_analysis as s
from conftest import TAXON


def _argv(fb, out, *extra):
    return ["--taxonid", str(TAXON), "--base-url", fb["base"], "--species-csv", fb["csv"],
            "--aoi", "global", "--output-dir", str(out), *extra]


# ---------------------------------------------------------------- parsing
def test_defaults_select_all_eleven_runs():
    a = s.parse_args(["--taxonid", "151324"], env={})
    assert a.scenario_list == ["ssp126", "ssp245", "ssp370", "ssp460", "ssp585"]
    assert a.decade_list == ["dec50", "dec100"]
    assert a.include_current and a.continue_on_error
    runs = s.plan_runs(a)
    assert len(runs) == 11 and runs[0] == ("current", "current", None)
    assert runs[-1] == ("ssp585_dec100", "ssp585", "dec100")


def test_lists_env_and_cli_precedence():
    env = {"MPA_TAXONID": "1", "MPA_SCENARIOS": "ssp585, ssp126,ssp585", "MPA_DECADES": "dec100",
           "MPA_INCLUDE_CURRENT": "false"}
    a = s.parse_args([], env=env)
    assert a.scenario_list == ["ssp126", "ssp585"] and a.decade_list == ["dec100"]
    assert [r[0] for r in s.plan_runs(a)] == ["ssp126_dec100", "ssp585_dec100"]
    a = s.parse_args(["--scenarios", "ssp370"], env=env)
    assert a.scenario_list == ["ssp370"]
    a = s.parse_args(["--scenarios", "none"], env={"MPA_TAXONID": "1"})
    assert s.plan_runs(a) == [("current", "current", None)]


@pytest.mark.parametrize("argv", [
    ["--scenarios", "ssp999"], ["--scenarios", "current"], ["--decades", "dec70"], ["--decades", ""],
    ["--scenarios", "none", "--include-current", "false"],
    ["--threshold", "none"],                       # compare-current needs a threshold
    ["--aoi", "10,50,5,62"],
])
def test_bad_inputs(argv):
    with pytest.raises(m.InputError):
        s.parse_args(["--taxonid", "1", *argv], env={})


def test_no_single_scenario_flags():
    with pytest.raises(SystemExit) as e:
        s.parse_args(["--taxonid", "1", "--scenario", "ssp245"], env={})
    assert e.value.code == 2


# ---------------------------------------------------------------- end to end
def test_selected_scenarios_match_single_runs(fake_bucket, tmp_path):
    out = tmp_path / "ssp"
    rc = s.main(_argv(fake_bucket, out, "--scenarios", "ssp245", "--decades", "dec50"))
    assert rc == 0
    rows = list(csv.DictReader(open(out / "ssp_summary.csv", encoding="utf-8")))
    assert [r["run"] for r in rows] == ["current", "ssp245_dec50"]
    assert all(r["status"] == "ok" for r in rows)
    assert rows[1]["scenario_name"] == "SSP2-4.5" and rows[1]["period"] == "2030-2050"
    assert rows[0]["period"] == "2000-2020" and rows[0]["decade"] == ""
    # identical to the single-scenario tool
    single = tmp_path / "single"
    assert m.main(_argv(fake_bucket, single, "--scenario", "ssp245", "--decade", "dec50")) == 0
    ref = json.load(open(single / "summary.json"))
    sub = json.load(open(out / "ssp245_dec50" / "summary.json"))
    assert sub["statistics"] == ref["statistics"] and sub["change"] == ref["change"]
    assert float(rows[1]["pct_change"]) == pytest.approx(ref["change"]["pct_change"])
    js = json.load(open(out / "ssp_summary.json"))
    assert js["n_runs"] == js["n_ok"] == 2
    assert js["species"]["scientific_name"] == "Fakeus testus"
    assert (out / "ssp_overview.png").stat().st_size > 0
    for run in ("current", "ssp245_dec50"):
        assert (out / run / "suitability_cog.tif").exists()


def test_all_scenarios_partial_publication(fake_bucket, tmp_path):
    out = tmp_path / "all"
    rc = s.main(_argv(fake_bucket, out))
    assert rc == 3                                  # some runs not published
    js = json.load(open(out / "ssp_summary.json"))
    status = {r["run"]: r["status"] for r in js["runs"]}
    assert len(status) == 11
    assert status["current"] == status["ssp245_dec50"] == "ok"
    assert sum(v == "not_found" for v in status.values()) == 9
    assert js["outputs"]["overview"] == "ssp_overview.png"
    missing = next(r for r in js["runs"] if r["run"] == "ssp585_dec100")
    assert "scen=ssp585_dec100" in missing["error"] and missing["mean"] is None


def test_stop_on_first_failure(fake_bucket, tmp_path):
    out = tmp_path / "stop"
    rc = s.main(_argv(fake_bucket, out, "--continue-on-error", "false"))
    assert rc == 3
    rows = list(csv.DictReader(open(out / "ssp_summary.csv", encoding="utf-8")))
    assert [r["run"] for r in rows] == ["current", "ssp126_dec50"]


def test_no_compare_and_no_png(fake_bucket, tmp_path):
    out = tmp_path / "nocmp"
    rc = s.main(_argv(fake_bucket, out, "--scenarios", "ssp245", "--decades", "dec50",
                      "--include-current", "false", "--compare-current", "false", "--png", "false"))
    assert rc == 0
    js = json.load(open(out / "ssp_summary.json"))
    assert [r["run"] for r in js["runs"]] == ["ssp245_dec50"]
    assert js["runs"][0]["pct_change"] is None
    assert not (out / "ssp_overview.png").exists() and "overview" not in js["outputs"]


def test_unknown_species_exit_3(fake_bucket, tmp_path):
    # in the species list check: fails before any run, no combined outputs
    argv = _argv(fake_bucket, tmp_path / "x")
    argv[1] = "123456789"
    assert s.main(argv) == 3
    assert not (tmp_path / "x" / "ssp_summary.json").exists()
    # check skipped: every run is not found
    argv = _argv(fake_bucket, tmp_path / "y", "--species-csv", "none")
    argv[1] = "123456789"
    assert s.main(argv) == 3
    js = json.load(open(tmp_path / "y" / "ssp_summary.json"))
    assert js["n_ok"] == 0 and js["species"] is None


def test_exit_code_mapping():
    def summ(*st):
        return {"runs": [{"status": x} for x in st]}
    assert s.exit_code(summ("ok", "ok")) == 0
    assert s.exit_code(summ("ok", "not_found")) == 3
    assert s.exit_code(summ("not_found", "error")) == 1
