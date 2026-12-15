"""Offline tests of the BAT-Viewer brief mode (policy_aggregator.py --viewer) on a synthetic site_viewer.py folder."""
import csv
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import policy_aggregator as pa  # noqa: E402


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


@pytest.fixture
def viewer_dir(tmp_path):
    d = tmp_path / "XX0000001"
    d.mkdir()
    (d / "summary.json").write_text(json.dumps({
        "site": {"code": "XX0000001", "name": "Test site", "area_km2": 10.0, "msfd_region": "Baltic Sea",
                 "msfd_subregion": ""},
        "parameters": {"start_year": 2000, "end_year": 2025, "max_uncertainty_m": 100.0},
        "kpis": {"species": 3, "records": 40, "eunis_classes": 2, "mapped_share_pct": 90.0,
                 "characteristic_expected": 0, "characteristic_recorded": 0},
        "warnings": ["a warning"], "tool": {"name": "BAT-Viewer site_viewer", "version": "0.1.0"}}))
    write(d / "species_conservation.csv", [
        {"species": "Phocoena phocoena", "listing": "HD II;IV", "hd_annex": "II;IV", "bd_annex_i": "", "records": 5,
         "last_year": 2024, "recent": "True"},
        {"species": "Gavia stellata", "listing": "BD I", "hd_annex": "", "bd_annex_i": "True", "records": 2,
         "last_year": 2010, "recent": "False"}])
    write(d / "annex1_types.csv", [{"code": "1110", "habitat": "Sandbanks", "area_single_km2": 2.0,
                                    "area_max_km2": 5.0, "match": "single candidate"}])
    write(d / "ias_species.csv", [{"species": "Eriocheir sinensis", "first_year": 2021, "aphiaid": 107451}])
    write(d / "nis_species.csv", [
        {"species": "Eriocheir sinensis", "class": "Malacostraca", "nis_status": "alien in region", "records": 3,
         "first_year": 2021, "last_year": 2024, "union_list": "True", "new_in_period": "True"},
        {"species": "Mytilus edulis", "class": "Bivalvia", "nis_status": "alien elsewhere", "records": 9,
         "first_year": 2000, "last_year": 2024, "union_list": "False", "new_in_period": "False"}])
    write(d / "habitat_area.csv", [{"code": "MB53", "habitat": "Baltic infralittoral sand", "area_km2": 9.0,
                                    "share_pct": 90.0}])
    return d


def test_viewer_brief_content(viewer_dir, tmp_path):
    b = pa.viewer_brief("XX0000001", str(viewer_dir), str(tmp_path / "out"))
    assert [s["milestone"] for s in b["sections"]] == ["MS24", "MS25", "MS26", "MS27"]
    assert [s["status"] for s in b["sections"]] == ["done", "planned", "done", "planned"]
    ias = b["sections"][0]
    assert "Eriocheir sinensis" in ias["findings"][0]
    assert [r["species"] for r in ias["tables"][0]["rows"]] == ["Eriocheir sinensis"]   # only 'alien in region'
    hd = b["sections"][2]
    assert hd["findings"][0].startswith("1 Habitats Directive species and 1 Birds Directive")
    assert "1110 Sandbanks (single 2.0 km², max 5.0 km²)" in hd["findings"][1]
    assert "a warning" in b["data_gaps"]
    assert b["credits"] == pa.VIEWER_CREDITS
    out = tmp_path / "out" / "viewer" / "XX0000001"
    assert json.loads((out / "brief.json").read_text(encoding="utf-8"))["site"]["code"] == "XX0000001"
    assert "## Habitats Directive and Birds Directive (MS26)" in (out / "brief.md").read_text(encoding="utf-8")


def test_viewer_brief_wrong_site_and_missing_files(viewer_dir, tmp_path):
    with pytest.raises(pa.InputError):
        pa.viewer_brief("XX9999999", str(viewer_dir), str(tmp_path))
    os.remove(viewer_dir / "nis_species.csv")
    with pytest.raises(pa.NotFound):
        pa.viewer_brief("XX0000001", str(viewer_dir), str(tmp_path))


def test_viewer_cli_exit_codes(viewer_dir, tmp_path):
    assert pa.main(["--viewer", f"XX0000001={viewer_dir}", "--output-dir", str(tmp_path / "o")]) == 0
    assert pa.main(["--viewer", "XX0000001", "--output-dir", str(tmp_path / "o")]) == 2
    assert pa.main(["--viewer", f"XX0000001={tmp_path / 'nope'}", "--output-dir", str(tmp_path / "o")]) == 3
