"""Offline unit tests for captain_planning.py (run with --network none).

Synthetic inputs only: the bundled sample planning units, a tiny pickled CAPTAIN system and
COG rasters written on the fly.
"""
import contextlib
import csv
import io
import json
from pathlib import Path

import numpy as np
import pytest

import captain_planning as cp
from conftest import MODELS, SAMPLE, SIM_FIXTURE


def read_csv(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------- parameters
def test_precedence_cli_env_default():
    a = cp.parse_args([], env={})
    assert a.budget == cp.DEFAULT_BUDGET and a.objective == "species_loss"
    a = cp.parse_args([], env={"CAPTAIN_BUDGET": "0.2", "CAPTAIN_DETERMINISTIC": "no"})
    assert a.budget == 0.2 and a.deterministic is False
    a = cp.parse_args(["--budget", "0.3"], env={"CAPTAIN_BUDGET": "0.2"})
    assert a.budget == 0.3


def test_empty_env_keeps_default_and_bad_env_value():
    assert cp.parse_args([], env={"CAPTAIN_SEED": ""}).seed == cp.DEFAULT_SEED
    with pytest.raises(cp.InputError):
        cp.parse_args([], env={"CAPTAIN_SEED": "abc"})
    with pytest.raises(cp.InputError):
        cp.parse_args([], env={"CAPTAIN_DETERMINISTIC": "maybe"})


def test_mode_dependent_defaults_and_glued_bbox():
    a = cp.parse_args(["--mode", "empirical", "--species-input", "x.csv", "--aoi", "-4,51,9,61"], env={})
    assert a.objective == "species_target" and a.target == 0.1 and a.aoi == "-4,51,9,61"
    a = cp.parse_args(["--mode", "empirical", "--species-input", "x", "--objective", "area_target"], env={})
    assert a.target == 0.3
    a = cp.parse_args(["--baselines", "random,greedy_complementarity"], env={})
    assert a.baselines == ["random"]            # complementarity is dropped in simulated mode


@pytest.mark.parametrize("argv", [
    ["--objective", "species_target"],                                  # empirical-only objective
    ["--mode", "empirical", "--species-input", "x", "--objective", "species_loss"],
    ["--budget", "0"], ["--budget", "1.5"], ["--seed", "0"], ["--replicates", "0"],
    ["--baselines", "marxan"], ["--target", "1.2"], ["--sim-grid", "12", "--sim-resolution", "5"],
    ["--start-protecting", "20", "--time-steps", "20"], ["--mode", "empirical"],
])
def test_invalid_inputs(argv):
    with pytest.raises(cp.InputError):
        cp.parse_args(argv, env={})


def test_aoi_parsing(tmp_path):
    assert cp.parse_aoi("northsea")[0] == (-4.0, 51.0, 9.0, 61.0)
    assert cp.parse_aoi("-4,51,9,61")[0] == (-4.0, 51.0, 9.0, 61.0)
    with pytest.raises(cp.InputError):
        cp.parse_aoi("9,51,-4,61")
    with pytest.raises(cp.NotFoundError):
        cp.parse_aoi(str(tmp_path / "missing.geojson"))
    bbox, poly, _ = cp.parse_aoi(str(SAMPLE / "locked_in.geojson"))
    assert bbox == pytest.approx((3.0, 54.85, 3.32, 55.2)) and poly is not None


# ---------------------------------------------------------------- models
@pytest.mark.parametrize("key,nf,nodes", [
    ("full_species_monitoring", 5, [4, 2]), ("citizen_science", 3, [4, 2]), ("value_monitoring", 4, [4, 2]),
    ("area_monitoring", 2, [4, 0]), ("full_monitor_protect_at_once", 5, [8, 0])])
def test_model_registry_shapes(key, nf, nodes):
    reg = cp.load_registry(MODELS)
    m = reg[key]
    assert m["n_nodes"] == nodes and cp.sha256(MODELS / m["file"]) == m["sha256"]
    coeff, thr, got, info = cp.read_model_weights(str(MODELS / m["file"]), nf, nodes)
    assert got == nodes and info["epochs"] == 1000 and len(thr) == 1


def test_model_shape_mismatch_is_input_error():
    with pytest.raises(cp.InputError):
        cp.read_model_weights(str(MODELS / "value_d4_n4-2.log"), 4, [8, 0])   # the notebook's shape


def test_loader_matches_captain_simulation_loader():
    """Our weights equal what CAPTAIN _run_policy_init passes to PolicyNN (coeff + reversed threshold)."""
    from captain.algorithms.runOptimizedPolicy import _run_policy_init
    path = str(MODELS / "full_species_monitoring_n4-2.log")
    with contextlib.redirect_stdout(io.StringIO()):
        _rm, w_nn, _c, _cd = _run_policy_init(obsMode=1, observePolicy=1, n_nodes=[4, 2], trained_model=path)
    coeff, thr, _n, _i = cp.read_model_weights(path, 5, [4, 2])
    assert np.allclose(np.append(coeff, thr), w_nn)


def test_upstream_empirical_loader_shifts_weights():
    """Documents the upstream bug: load_policy_empirical appends threshold_0 to the network weights."""
    from captain.algorithms.empirical_env_setup import load_policy_empirical
    path = str(MODELS / "full_monitor_protect_at_once_d4_n8-0.log")
    up = load_policy_empirical(obsMode=1, trained_model=path, n_NN_nodes=[8, 0], num_output=10)
    m = dict(cp.load_registry(MODELS)["full_monitor_protect_at_once"], path=path)
    ours, _ = cp.load_policy(m, 10, flattened=True)
    assert len(up.coeff) == len(ours.coeff) + 1
    assert not np.allclose(up.coeff[:-1][-8:], ours.coeff[:-1][-8:])       # last-layer weights differ


def test_resolve_model(tmp_path):
    reg = cp.load_registry(MODELS)
    a = cp.parse_args(["--model-dir", str(MODELS)], env={})
    assert cp.resolve_model(a, reg)["key"] == "full_species_monitoring"
    a.model = "none"
    assert cp.resolve_model(a, reg) is None
    a.model = str(tmp_path / "nope.log")
    with pytest.raises(cp.NotFoundError):
        cp.resolve_model(a, reg)


# ---------------------------------------------------------------- empirical inputs
def test_load_marxan_inputs():
    a = cp.parse_args(["--mode", "empirical", "--species-input", str(SAMPLE / "puvsp.csv"),
                       "--planning-units", str(SAMPLE / "planning_units.csv"), "--cost", str(SAMPLE / "pu.csv"),
                       "--locked-in", str(SAMPLE / "locked_in.geojson")], env={})
    d = cp.load_marxan_inputs(a, None, None)
    rows = read_csv(SAMPLE / "puvsp.csv")
    assert d.n_species == len({r["species"] for r in rows})
    assert d.amounts.sum() == pytest.approx(sum(float(r["amount"]) for r in rows), rel=1e-9)
    assert d.locked.sum() == 9 and (d.lon[d.locked] < 3.32).all() and (d.lat[d.locked] > 54.85).all()
    d2 = cp.load_marxan_inputs(a, (3.0, 54.0, 3.6, 54.6), None)
    assert d2.n_pu < d.n_pu and (d2.lon <= 3.6).all()


def write_cog(path, arr, x0, y0, res, nodata=255):
    import rasterio
    from rasterio.transform import from_origin
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", driver="GTiff", width=arr.shape[1], height=arr.shape[0], count=1, dtype="uint8",
                       nodata=nodata, crs="EPSG:4326", transform=from_origin(x0, y0 + arr.shape[0] * res, res, res)) as dst:
        dst.write(arr.astype("uint8"), 1)


def make_sdm_tree(root, scenario="current"):
    """Two species on a 0.05 deg grid over 3.0-3.4 E, 54.0-54.4 N (8 x 8 pixels); row 0 = north."""
    s1 = np.full((8, 8), 100)
    s1[:, 4:] = 0                                 # species 1: only the western half, suitability 1.0
    s2 = np.full((8, 8), 50)                       # species 2: everywhere, suitability 0.5
    s2[0, 0] = 255                                 # one nodata pixel
    for tid, arr in ((101, s1), (102, s2)):
        d = root / str(tid) / scenario
        write_cog(d / "suitability_cog.tif", arr, 3.0, 54.0, 0.05)
        summ = {"parameters": {"taxonid": tid, "scenario": scenario, "decade": None,
                               "aoi_bounds": [3.0, 54.0, 3.4, 54.4]}, "species": {"scientific_name": f"sp {tid}"}}
        (d / "summary.json").write_text(json.dumps(summ))


def test_build_sdm_inputs(tmp_path):
    make_sdm_tree(tmp_path / "sdm")
    sl = tmp_path / "list.csv"
    sl.write_text("aphiaid\n101\n102\n")
    lock = tmp_path / "lock.geojson"
    lock.write_text(json.dumps({"type": "Polygon", "coordinates": [[[3.0, 54.0], [3.1, 54.0], [3.1, 54.1],
                                                                    [3.0, 54.1], [3.0, 54.0]]]}))
    a = cp.parse_args(["--mode", "empirical", "--species-input", str(tmp_path / "sdm"), "--aoi", "3,54,3.4,54.4",
                       "--pu-size", "0.1", "--species-list", str(sl), "--locked-in", str(lock)], env={})
    d = cp.build_sdm_inputs(a, *cp.parse_aoi(a.aoi)[:2])
    assert d.grid[3:] == (4, 4) and d.n_pu == 16 and list(d.species_ids) == [101, 102]
    lat = 54.0 + 0.025 + 0.05 * np.arange(8)
    pix = (cp.KM_PER_DEG * 0.05) ** 2 * np.cos(np.radians(lat))           # pixel areas by row (south -> north)
    # species 1: western half (2 PU columns) fully suitable = area of 4 pixel columns
    assert d.amounts[0].sum() == pytest.approx(4 * pix.sum(), rel=1e-6)
    # species 2: half suitability everywhere except the NW pixel (row 0 = northernmost)
    assert d.amounts[1].sum() == pytest.approx(0.5 * (8 * pix.sum() - pix[-1]), rel=1e-6)
    assert d.locked.sum() == 1 and d.pu_ids[d.locked][0] == 1                  # south-west PU
    assert d.costs == pytest.approx(d.areas)                                    # --cost area
    a.species_list = str(tmp_path / "list.csv")
    sl.write_text("aphiaid\n102\n")
    d2 = cp.build_sdm_inputs(a, *cp.parse_aoi(a.aoi)[:2])
    assert list(d2.species_ids) == [102]
    a.amount = "binary"
    a.suit_threshold = 60
    sl.write_text("aphiaid\n101\n102\n")
    d3 = cp.build_sdm_inputs(a, *cp.parse_aoi(a.aoi)[:2])
    assert list(d3.species_ids) == [101]                                        # species 2 below threshold


def test_cost_raster_and_missing_sdm(tmp_path):
    make_sdm_tree(tmp_path / "sdm")
    cost = np.full((8, 8), 2)
    write_cog(tmp_path / "cost.tif", cost, 3.0, 54.0, 0.05)
    a = cp.parse_args(["--mode", "empirical", "--species-input", str(tmp_path / "sdm"), "--aoi", "3,54,3.4,54.4",
                       "--species-list", "none", "--cost", str(tmp_path / "cost.tif")], env={})
    d = cp.build_sdm_inputs(a, *cp.parse_aoi(a.aoi)[:2])
    assert d.costs == pytest.approx(2 * d.areas, rel=1e-6)
    a.scenario = "ssp245_dec50"
    with pytest.raises(cp.NotFoundError):
        cp.build_sdm_inputs(a, *cp.parse_aoi(a.aoi)[:2])


# ---------------------------------------------------------------- baselines
def test_baselines_hand_case():
    """6 PUs, 4 species, target 50 %. Complementarity must pick the PUs that complete different species."""
    obs = np.array([[10, 10, 0, 0, 0, 0],
                    [10, 10, 0, 0, 0, 0],
                    [0, 0, 10, 0, 0, 0],
                    [0, 0, 0, 10, 10, 0]], dtype=float)
    costs = np.ones(6)
    areas = np.ones(6)
    locked = np.zeros(6, dtype=bool)
    rng = np.random.default_rng(1)
    g = cp.baseline_picks("greedy_complementarity", 3, costs, areas, locked, obs, 0.5, "species_target", "budget",
                          None, rng)
    assert sorted(g) == [0, 2, 3]
    for kind in ("random", "greedy", "greedy_complementarity"):
        p = cp.baseline_picks(kind, 2.5, costs, areas, locked, obs, 0.5, "species_target", "budget", None, rng)
        assert len(p) == 2 and len(set(p)) == 2
    # stop rule 'target': stop once every species meets 50 %
    t = cp.baseline_picks("greedy_complementarity", 6, costs, areas, locked, obs, 0.5, "species_target", "target",
                          None, rng)
    assert sorted(t) == [0, 2, 3]
    # locked PU 0 is never picked or charged
    locked[0] = True
    t = cp.baseline_picks("greedy", 6, costs, areas, locked, obs, 0.5, "species_target", "budget", None, rng)
    assert 0 not in t and len(t) == 5


# ---------------------------------------------------------------- end-to-end runs
def run_main(argv, out):
    return cp.main(argv + ["--output-dir", str(out)])


def test_empirical_run(tmp_path, sample_args):
    out = tmp_path / "emp"
    assert run_main(sample_args + ["--uncertainty", "0", "--replicates", "2"], out) == 0
    s = json.loads((out / "summary.json").read_text())
    for k in ("tool", "version", "schema_version", "run", "parameters", "inputs", "budget", "model", "results",
              "objective", "warnings", "licence", "citation"):
        assert k in s
    assert s["model"]["key"] == "full_monitor_protect_at_once" and s["model"]["n_nodes"] == [8, 0]
    assert set(s["results"]) == {"captain", "random", "greedy", "greedy_complementarity"}
    pus = {r["id"]: r for r in read_csv(out / "inputs" / "planning_units.csv")}
    cost = {r["id"]: float(r["cost"]) for r in read_csv(out / "inputs" / "pu.csv")}
    sel = read_csv(out / "selections.csv")
    budget = s["budget"]["absolute"]
    assert budget == pytest.approx(0.11 * s["inputs"]["total_cost_unlocked"])
    for pol in s["results"]:
        for rep in (1, 2):
            ids = [r["pu_id"] for r in sel if r["policy"] == pol and r["replicate"] == str(rep)]
            assert len(ids) == len(set(ids))
            assert sum(cost[i] for i in ids) <= budget + 1e-6
            assert not any(pus[i]["locked_in"] == "1" for i in ids)
    # uncertainty 0 + deterministic: replicates are identical for captain and greedy
    for pol in ("captain", "greedy", "greedy_complementarity"):
        r1 = [r["pu_id"] for r in sel if r["policy"] == pol and r["replicate"] == "1"]
        r2 = [r["pu_id"] for r in sel if r["policy"] == pol and r["replicate"] == "2"]
        assert r1 == r2
    for f in ("selected_units.csv", "selected_units.geojson", "species_outcomes.csv", "policy_comparison.csv",
              "summary.csv", "inputs/puvsp.csv"):
        assert (out / f).exists()
    # rerun with the same seed: identical selections
    out2 = tmp_path / "emp2"
    assert run_main(sample_args + ["--uncertainty", "0", "--replicates", "2"], out2) == 0
    assert (out / "selections.csv").read_text() == (out2 / "selections.csv").read_text()


def test_empirical_area_target(tmp_path, sample_args):
    out = tmp_path / "area"
    assert run_main(sample_args + ["--objective", "area_target", "--target", "0.15", "--budget", "0.3",
                                   "--replicates", "1"], out) == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["model"]["key"] == "area_monitoring"
    for pol, r in s["results"].items():
        assert r["area_protected_fraction"] >= 0.15 - 1e-9
    assert s["objective"]["target_met"] is True and s["objective"]["metric"] == "cost_spent"


def test_empirical_errors(tmp_path, sample_args):
    assert run_main(sample_args + ["--budget", "0.00001"], tmp_path / "e1") == 2          # below cheapest PU
    assert run_main(sample_args + ["--aoi", "10,40,11,41"], tmp_path / "e2") == 3          # no PU in AOI
    bad = [x if x != str(SAMPLE / "puvsp.csv") else str(tmp_path / "none.csv") for x in sample_args]
    assert run_main(bad, tmp_path / "e3") == 3
    assert run_main(sample_args + ["--model", str(tmp_path / "x.log")], tmp_path / "e4") == 3
    assert run_main(["--budget", "-1"], tmp_path / "e5") == 2


def test_captain_loop_vs_upstream_runner(tmp_path, sample_args):
    """Compare our empirical CAPTAIN loop with CAPTAIN's own EvolutionPredictEmpirical runner.

    Same policy, same features: the first pick must be identical. Upstream then shows its two known
    problems, which our loop avoids: PU index 0 is "protected" (and paid for) again and again because
    EmpiricalGrid.update_protection_matrix ignores index 0, and once the softmax underflows on the
    remaining units it falls back to index order.
    """
    from captain.algorithms.runPolicyEmpirical import EvolutionPredictEmpirical
    import copy
    a = cp.parse_args(sample_args[:-2] + ["--uncertainty", "0"], env={})
    a.locked_in = None
    d = cp.load_marxan_inputs(a, None, None)
    cost_int = d.costs / d.costs.mean()
    budget_abs = 0.11 * d.costs.sum()
    with contextlib.redirect_stdout(io.StringIO()):
        env = cp.build_empirical_env(d, budget_abs / d.costs.mean(), cost_int, 0.1, 0.0, 1234, tmp_path)
        m = dict(cp.load_registry(MODELS)["full_monitor_protect_at_once"],
                 path=str(MODELS / "full_monitor_protect_at_once_d4_n8-0.log"))
        policy, _ = cp.load_policy(m, d.n_pu, flattened=True)
        env.reset_w_seed(1234)
        ours = cp.emp_captain_episode(copy.deepcopy(env), policy, budget_abs, d.costs, d.locked,
                                      env.bioDivGrid._h[:, :, 0].copy(), 0.1, "budget", None, 10, True,
                                      np.random.default_rng(1))
        up_env = copy.deepcopy(env)
        EvolutionPredictEmpirical(update_features=10, deterministic_policy=1).run_episode(up_env, policy)
    upstream = [int(x) for x in up_env.protection_sequence]
    assert ours[0] == upstream[0]
    assert len(ours) == len(set(ours)) and d.costs[ours].sum() <= budget_abs + 1e-6
    if 0 in upstream:                                       # documents the upstream PU-0 bug
        assert upstream.count(0) > 1
    assert ours[1:6] != list(range(min(ours[1:6]), min(ours[1:6]) + 5))   # no index-order fallback


def test_candidate_probs_underflow():
    """When all mass sits on non-candidates, candidate_probs still ranks the candidates by score."""
    class FakePolicy:
        temperature = 1.0

        def setTemperature(self, t):
            self.temperature = t

        def probs(self, state, lastObs=None):
            h = np.array([1000.0, 3.0, 2.0, 1.0]) * self.temperature
            e = np.exp(h - h.max())
            return e / e.sum()
    cand = np.array([False, True, True, True])
    pr, t = cp.candidate_probs(FakePolicy(), None, cand)
    assert t < 1 and int(np.argmax(pr)) == 1 and pr[0] == 0 and abs(pr.sum() - 1) < 1e-12


def test_simulated_run(tmp_path, sim_args):
    out = tmp_path / "sim"
    assert run_main(sim_args, out) == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["inputs"]["n_planning_units"] == 4 and s["inputs"]["n_species"] == 12
    assert set(s["results"]) == {"captain", "random", "greedy"}
    traj = read_csv(out / "trajectory.csv")
    assert len([t for t in traj if t["policy"] == "captain"]) == 6
    sel = read_csv(out / "selections.csv")
    for r in sel:
        assert int(r["step"]) > 2                          # nothing protected before --start-protecting
    for p, r in s["results"].items():
        assert r["cost_spent"] <= s["budget"]["absolute"] + 1e-9
        assert r["species_lost"] >= 0
    comp = read_csv(out / "policy_comparison.csv")
    for row in comp:
        assert int(row["species_lost"]) == int(row["species_initial"]) - int(row["species_extant_end"])
    out2 = tmp_path / "sim2"
    assert run_main(sim_args, out2) == 0
    assert (out / "policy_comparison.csv").read_text() == (out2 / "policy_comparison.csv").read_text()


def test_simulated_area_target_and_env_only(tmp_path, sim_args, monkeypatch):
    out = tmp_path / "simarea"
    assert run_main(sim_args + ["--objective", "area_target", "--target", "0.25", "--budget", "0.9",
                                "--baselines", "none"], out) == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["results"]["captain"]["area_protected_fraction"] == pytest.approx(0.25)   # 1 of 4 units, then stop
    # env-only run (Argo style)
    monkeypatch.setenv("CAPTAIN_SIM_FILE", str(SIM_FIXTURE))
    monkeypatch.setenv("CAPTAIN_TIME_STEPS", "5")
    monkeypatch.setenv("CAPTAIN_START_PROTECTING", "1")
    monkeypatch.setenv("CAPTAIN_BUDGET", "0.3")
    monkeypatch.setenv("CAPTAIN_REPLICATES", "1")
    monkeypatch.setenv("CAPTAIN_QUICKLOOK", "false")
    monkeypatch.setenv("CAPTAIN_OUTPUT_DIR", str(tmp_path / "envonly"))
    assert cp.main([]) == 0
    assert (tmp_path / "envonly" / "summary.json").exists()
