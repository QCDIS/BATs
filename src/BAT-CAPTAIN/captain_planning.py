#!/usr/bin/env python3
"""BAT-CAPTAIN: budget-limited conservation prioritisation with CAPTAIN.

Answers one policy question: *with a budget B, which planning units should be
protected, in which order, so that one objective is met as well as possible,
and how does that compare with simple rules at the same budget?*

The decision policy is CAPTAIN (Silvestro et al. 2022, Nature Sustainability
5:415-424): a small neural network trained by reinforcement learning (evolution
strategies) on simulated biodiversity systems. Its pretrained weights (Zenodo
5643665) are applied to

* ``--mode simulated``: a CAPTAIN-simulated system (species, dispersal,
  growing anthropogenic disturbance and climate change). Units are protected
  one per time step; the outcome is species / value lost after the horizon.
* ``--mode empirical``: real planning units (PUs) built from BAT-SDM_MPAEU
  habitat-suitability rasters (or from Marxan-style CSV files), with a cost per
  PU and optionally existing protected areas (for example Natura 2000) locked
  in. The outcome is how many species reach a protection target, or how much
  area is protected.

Every run also runs baselines on the *same* system, budget, costs and seeds:
``random``, ``greedy`` (objective gain / cost, scored once) and, in empirical
mode, ``greedy_complementarity`` (gain recomputed after every pick).

Data flow of one run (see ``run()``)::

    CLI flags / CAPTAIN_* env --> parse_args()          validated parameters
    --mode simulated          --> build_sim_system()    pickled CAPTAIN system (or --sim-file)
                                  run_sim_replicate()   one BioDivEnv per policy and replicate
    --mode empirical          --> load_marxan_inputs()  puvsp/pu/planning-unit CSV files, or
                                  build_sdm_inputs()    PU grid over --aoi from SDM COGs + cost + locked-in
                                  build_empirical_env() CAPTAIN EmpiricalGrid + BioDivEnvEmpirical
                                  run_emp_replicate()   CAPTAIN loop + baselines on one presence draw
    --model                   --> load_policy()         PolicyNN from a trained-model .log
    all replicates            --> evaluate/aggregate    per-policy metrics, objective, comparison
    everything                --> output dir            CSV, GeoJSON, COG, PNG, summary.json/.csv

CAPTAIN itself (v0.1.15, CC BY-NC-ND 4.0) is used unmodified from
``/opt/captain-project``. Workarounds for upstream bugs live here, in the
wrapper (see REPORT.md / DOCS-CAPTAIN.md section 11).

Every CLI flag can also be set via a ``CAPTAIN_*`` environment variable (CLI
wins over env, env wins over default). See README.md.

Exit codes: 0 ok (also when a target is not reached; see summary.json
objective.target_met), 2 invalid input, 3 input file / model not found,
1 any other error.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import csv
import hashlib
import json
import logging
import math
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

__version__ = "1.0.0"

# ==========================================================================
# SETTINGS (defaults and file names; every default can be overridden by a
# CLI flag or a CAPTAIN_* environment variable, see PARAMS below)
# ==========================================================================
APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
MODEL_DIR_DEFAULT = DATA_DIR / "models"
MODEL_REGISTRY = "models.json"
SPECIES_LIST_DEFAULT = DATA_DIR / "eu_protected_marine_species.csv"

MODES = ["simulated", "empirical"]
# objective -> (modes it is valid in, CAPTAIN rewardMode, default model key,
#               metric in the results, direction of "better")
OBJECTIVES = {
    "species_loss":   (("simulated",), 0, "full_species_monitoring", "species_lost", "min"),
    "value_loss":     (("simulated",), 1, "value_monitoring", "value_lost_fraction", "min"),
    "area":           (("simulated", "empirical"), 2, "area_monitoring", "area_protected_fraction", "max"),
    "area_target":    (("simulated", "empirical"), 2, "area_monitoring", "cost_spent", "min"),
    "species_target": (("empirical",), 0, "full_monitor_protect_at_once", "species_target_met", "max"),
}
DEFAULT_OBJECTIVE = {"simulated": "species_loss", "empirical": "species_target"}
DEFAULT_TARGET = {"species_target": 0.1, "area_target": 0.3}
BUDGET_MODES = ["fraction", "absolute"]
DEFAULT_BUDGET = 0.11            # CAPTAIN's own default (11 % of the cost of protecting everything)
STOP_RULES = ["budget", "target"]
AMOUNTS = ["suitability", "binary"]
BASELINES = ["random", "greedy", "greedy_complementarity"]
DEFAULT_BASELINES = "random,greedy,greedy_complementarity"
DEFAULT_SEED = 1234
DEFAULT_REPLICATES = 5
DEFAULT_TIME_STEPS = 20
DEFAULT_START_PROTECTING = 3     # CAPTAIN: first steps only monitor (trend features need 2 observations)
DEFAULT_PU_SIZE = 0.1            # degrees; the MPA Europe SDM grid is 0.05 deg
DEFAULT_SCENARIO = "current"
DEFAULT_SUIT_THRESHOLD = 50.0    # 0-100, only for --amount binary without a binary_cog.tif
DEFAULT_LOCK_OVERLAP = 0.5
DEFAULT_UNCERTAINTY = 0.95       # CAPTAIN build_empirical_env max_disturbance
DEFAULT_UPDATE_FEATURES = 10     # CAPTAIN run_policy_empirical default
# simulated system (about 11 s per episode; the paper used 50x50, 500 species, capacity 1000)
DEFAULT_SIM_GRID = 50              # CAPTAIN training systems: 50x50 cells, 5x5-cell units
DEFAULT_SIM_SPECIES = 100
DEFAULT_SIM_CAPACITY = 200
DEFAULT_SIM_RESOLUTION = 5
DEFAULT_SIM_DISPERSAL = 0.3      # init_simulated_system default
DEFAULT_DISTURBANCE_MODE = 4     # CAPTAIN default (time-incremental Gaussian peaks)
DEFAULT_CLIMATE_MODE = 3         # CAPTAIN default (warming + random anomalies)
SIM_DISPERSAL_RATE = 0.1         # run_policy default dispersal_rate
SIM_ALPHA = 0.01                 # natural mortality (run_policy)
SIM_GROWTH_RATES = [0.1]         # run_policy default
SIM_EDGE_EFFECT = 1              # run_policy default buffer zone
SIM_PROTECT_COST = 0.2           # CAPTAIN Action.PROTECT_COST per cell
DEFAULT_OUTPUT_DIR = "/output"
DEFAULT_LOG_LEVEL = "INFO"
LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]

NAMED_AOIS = {"europe": (-41.0, 20.0, 47.0, 89.0), "northsea": (-4.0, 51.0, 9.0, 61.0)}
AOI_FILE_EXTENSIONS = (".geojson", ".json")
NEGATIVE_VALUE_OPTIONS = ("--aoi",)   # values that may start with '-' (glue: --aoi=-4,51,9,61)
TRUE_STRINGS = ("1", "true", "yes", "on", "y", "t")
FALSE_STRINGS = ("0", "false", "no", "off", "n", "f", "")

KM_PER_DEG = 111.32              # km per degree of latitude (spherical approximation)
MIN_AMOUNT = 1.0                 # CAPTAIN counts a species as present in a PU when amount >= 1
LOCK_SAMPLES = 5                 # 5x5 sample points per PU for the locked-in overlap
SUITABILITY_MAX = 100.0
NODATA_UINT8 = 255
SDM_SUITABILITY = "suitability_cog.tif"
SDM_BINARY = "binary_cog.tif"
SDM_SUMMARY = "summary.json"

# output files
SUMMARY_JSON = "summary.json"
SUMMARY_CSV = "summary.csv"
SELECTED_CSV = "selected_units.csv"
SELECTED_GEOJSON = "selected_units.geojson"
SELECTIONS_CSV = "selections.csv"
COMPARISON_CSV = "policy_comparison.csv"
SPECIES_CSV = "species_outcomes.csv"
TRAJECTORY_CSV = "trajectory.csv"
PRIORITY_COG = "priority_cog.tif"
QUICKLOOK_PNG = "quicklook.png"
CAPTAIN_LOG = "captain_stdout.log"
INPUTS_DIR = "inputs"
SUMMARY_SCHEMA_VERSION = 1
LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"
CITATIONS = [
    "Silvestro D, Goria S, Sterner T, Antonelli A (2022). Improving biodiversity protection through artificial "
    "intelligence. Nature Sustainability 5, 415-424. https://doi.org/10.1038/s41893-022-00851-6",
    "Silvestro D et al. (2021). Supplementary data for: Improving biodiversity protection through artificial "
    "intelligence. Zenodo. https://doi.org/10.5281/zenodo.5643665",
]

LOG = logging.getLogger("captain_planning")


class InputError(Exception):
    """Invalid user input -> exit code 2."""


class NotFoundError(Exception):
    """Input file / model not found -> exit code 3."""


# ==========================================================================
# Parameter parsing
# ==========================================================================
def str2bool(v) -> bool:
    """Parse a boolean (true/false, 1/0, yes/no, on/off). Raises ArgumentTypeError otherwise."""
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in TRUE_STRINGS:
        return True
    if s in FALSE_STRINGS:
        return False
    raise argparse.ArgumentTypeError(f"not a boolean: {v!r}")


# (dest, flag, env, type, default, help, choices). Defaults of None are resolved
# in parse_args() because they depend on the mode / objective.
PARAMS = [
    ("mode", "--mode", "CAPTAIN_MODE", str, "simulated", "Input type", MODES),
    ("objective", "--objective", "CAPTAIN_OBJECTIVE", str, None,
     "Policy objective (default: species_loss in simulated mode, species_target in empirical mode)",
     list(OBJECTIVES)),
    ("budget", "--budget", "CAPTAIN_BUDGET", float, DEFAULT_BUDGET, "Budget, interpreted by --budget-mode", None),
    ("budget_mode", "--budget-mode", "CAPTAIN_BUDGET_MODE", str, "fraction",
     "fraction = share of the cost of protecting every unit; absolute = amount in cost units", BUDGET_MODES),
    ("target", "--target", "CAPTAIN_TARGET", float, None,
     "species_target: share of each species' total amount to protect (default 0.1); "
     "area_target: share of the area to protect (default 0.3)", None),
    ("stop", "--stop", "CAPTAIN_STOP", str, "budget",
     "Empirical species_target: stop when the budget is spent, or as soon as all species meet the target",
     STOP_RULES),
    ("aoi", "--aoi", "CAPTAIN_AOI", str, None,
     "Empirical: 'europe', 'northsea', bbox 'minx,miny,maxx,maxy' (EPSG:4326; glue negatives: "
     "--aoi=-4,51,9,61) or a GeoJSON polygon file", None),
    ("pu_size", "--pu-size", "CAPTAIN_PU_SIZE", float, DEFAULT_PU_SIZE,
     "Planning-unit grid cell size in degrees (empirical mode with --species-input = SDM folder)", None),
    ("species_input", "--species-input", "CAPTAIN_SPECIES_INPUT", str, None,
     "Empirical: folder with BAT-SDM_MPAEU outputs (<taxonid>/<scenario>/suitability_cog.tif) "
     "or a Marxan puvsp CSV (species,pu,amount)", None),
    ("planning_units", "--planning-units", "CAPTAIN_PLANNING_UNITS", str, None,
     "With a puvsp CSV: planning units CSV (id,lon,lat[,area_km2])", None),
    ("scenario", "--scenario", "CAPTAIN_SCENARIO", str, DEFAULT_SCENARIO,
     "SDM layer to use: current or e.g. ssp245_dec50", None),
    ("species_list", "--species-list", "CAPTAIN_SPECIES_LIST", str, str(SPECIES_LIST_DEFAULT),
     "CSV with an aphiaid column: keep only these species (SDM input); 'none' keeps all", None),
    ("amount", "--amount", "CAPTAIN_AMOUNT", str, "suitability",
     "How SDM rasters become amounts: suitability-weighted km2, or km2 of suitable habitat", AMOUNTS),
    ("suit_threshold", "--suit-threshold", "CAPTAIN_SUIT_THRESHOLD", float, DEFAULT_SUIT_THRESHOLD,
     "0-100 threshold for --amount binary when no binary_cog.tif exists", None),
    ("cost", "--cost", "CAPTAIN_COST", str, "area",
     "Cost per PU: area (km2), uniform, a cost raster (GeoTIFF, summed per PU) or a CSV id,cost", None),
    ("locked_in", "--locked-in", "CAPTAIN_LOCKED_IN", str, None,
     "GeoJSON of existing protected areas; overlapping PUs start protected", None),
    ("lock_overlap", "--lock-overlap", "CAPTAIN_LOCK_OVERLAP", float, DEFAULT_LOCK_OVERLAP,
     "Share of a PU inside --locked-in polygons needed to lock it in", None),
    ("uncertainty", "--uncertainty", "CAPTAIN_UNCERTAINTY", float, DEFAULT_UNCERTAINTY,
     "Empirical: CAPTAIN max_disturbance; each replicate drops a species from a PU with probability "
     "uncertainty x cost/max(cost) x species sensitivity (0 = use the data as is)", None),
    ("update_features", "--update-features", "CAPTAIN_UPDATE_FEATURES", int, DEFAULT_UPDATE_FEATURES,
     "Empirical: recompute CAPTAIN features every n protections", None),
    ("time_steps", "--time-steps", "CAPTAIN_TIME_STEPS", int, DEFAULT_TIME_STEPS, "Simulated: time horizon", None),
    ("start_protecting", "--start-protecting", "CAPTAIN_START_PROTECTING", int, DEFAULT_START_PROTECTING,
     "Simulated: monitoring steps before the first protection", None),
    ("model", "--model", "CAPTAIN_MODEL", str, "auto",
     "auto (model registered for the objective), a registry key, a path to a trained .log, or none", None),
    ("model_dir", "--model-dir", "CAPTAIN_MODEL_DIR", str, str(MODEL_DIR_DEFAULT),
     "Folder with the trained .log files and models.json", None),
    ("deterministic", "--deterministic", "CAPTAIN_DETERMINISTIC", str2bool, True,
     "CAPTAIN picks the most probable unit (false: sample from the policy)", None),
    ("replicates", "--replicates", "CAPTAIN_REPLICATES", int, DEFAULT_REPLICATES,
     "Simulated: runs with different disturbance/climate draws; empirical: presence draws", None),
    ("baselines", "--baselines", "CAPTAIN_BASELINES", str, DEFAULT_BASELINES,
     "Comma-separated baselines (random, greedy, greedy_complementarity) or none", None),
    ("seed", "--seed", "CAPTAIN_SEED", int, DEFAULT_SEED, "Master seed (>= 1; replicate r uses seed + r)", None),
    ("sim_file", "--sim-file", "CAPTAIN_SIM_FILE", str, None,
     "Simulated: existing CAPTAIN system pickle (init_cell_*.pkl) instead of simulating one", None),
    ("sim_grid", "--sim-grid", "CAPTAIN_SIM_GRID", int, DEFAULT_SIM_GRID, "Simulated: grid side (cells)", None),
    ("sim_species", "--sim-species", "CAPTAIN_SIM_SPECIES", int, DEFAULT_SIM_SPECIES, "Simulated: species", None),
    ("sim_capacity", "--sim-capacity", "CAPTAIN_SIM_CAPACITY", int, DEFAULT_SIM_CAPACITY,
     "Simulated: individuals per cell", None),
    ("sim_resolution", "--sim-resolution", "CAPTAIN_SIM_RESOLUTION", int, DEFAULT_SIM_RESOLUTION,
     "Simulated: protection-unit side (cells); must divide --sim-grid", None),
    ("disturbance_mode", "--disturbance-mode", "CAPTAIN_DISTURBANCE_MODE", int, DEFAULT_DISTURBANCE_MODE,
     "Simulated: CAPTAIN disturbance mode", [0, 3, 4, 5]),
    ("climate_mode", "--climate-mode", "CAPTAIN_CLIMATE_MODE", int, DEFAULT_CLIMATE_MODE,
     "Simulated: CAPTAIN climate mode", [0, 1, 2, 3]),
    ("quicklook", "--quicklook", "CAPTAIN_QUICKLOOK", str2bool, True, "Write quicklook.png", None),
    ("output_dir", "--output-dir", "CAPTAIN_OUTPUT_DIR", str, DEFAULT_OUTPUT_DIR, "Output directory", None),
    ("log_level", "--log-level", "CAPTAIN_LOG_LEVEL", str, DEFAULT_LOG_LEVEL, "Logging level", LOG_LEVELS),
]


def build_parser(env=None) -> argparse.ArgumentParser:
    """Build the argparse parser from PARAMS (CLI > CAPTAIN_* env > default)."""
    env = os.environ if env is None else env
    p = argparse.ArgumentParser(
        prog="captain_planning",
        description="Budget-limited conservation prioritisation with CAPTAIN plus random/greedy baselines.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    for dest, flag, envname, typ, default, hlp, choices in PARAMS:
        # an empty env var counts as "not set"
        if envname in env and env[envname] != "":
            try:
                default = typ(env[envname])
            except (ValueError, argparse.ArgumentTypeError) as exc:
                raise InputError(f"bad value for {envname}={env[envname]!r}: {exc}") from exc
        kw = dict(dest=dest, type=typ, default=default, help=f"{hlp} [env {envname}]")
        if choices:
            kw["choices"] = choices
        if typ is str2bool:
            kw["metavar"] = "BOOL"
        p.add_argument(flag, **kw)
    p.add_argument("--version", action="version", version=__version__)
    return p


def parse_args(argv=None, env=None) -> argparse.Namespace:
    """Parse CLI + env, resolve mode-dependent defaults and validate. Raises InputError."""
    env = os.environ if env is None else env
    p = build_parser(env)
    argv = list(sys.argv[1:] if argv is None else argv)
    for i in range(len(argv) - 2, -1, -1):      # glue "--aoi -4,51,9,61" -> "--aoi=-4,51,9,61"
        if argv[i] in NEGATIVE_VALUE_OPTIONS and argv[i + 1].startswith("-"):
            argv[i:i + 2] = [f"{argv[i]}={argv[i + 1]}"]
    a = p.parse_args(argv)
    for dest, _f, envname, _t, _d, _h, choices in PARAMS:   # choices are not checked for env defaults
        v = getattr(a, dest)
        if choices and v is not None and v not in choices:
            raise InputError(f"{dest}={v!r} not in {choices} (check {envname})")
    if a.objective is None:
        a.objective = DEFAULT_OBJECTIVE[a.mode]
    modes_ok = OBJECTIVES[a.objective][0]
    if a.mode not in modes_ok:
        raise InputError(f"objective {a.objective!r} is not available in {a.mode} mode (only {', '.join(modes_ok)})")
    if a.target is None:
        a.target = DEFAULT_TARGET.get(a.objective)
    if a.target is not None and not 0 < a.target <= 1:
        raise InputError(f"target must be in (0, 1], got {a.target}")
    if not a.budget > 0:
        raise InputError(f"budget must be > 0, got {a.budget}")
    if a.budget_mode == "fraction" and a.budget > 1:
        raise InputError(f"a fractional budget must be in (0, 1], got {a.budget} (use --budget-mode absolute)")
    if a.seed < 1:
        raise InputError("seed must be >= 1 (CAPTAIN treats 0 as 'random')")
    if a.replicates < 1:
        raise InputError("replicates must be >= 1")
    if a.update_features < 1:
        raise InputError("update-features must be >= 1")
    if not 0 <= a.uncertainty <= 1:
        raise InputError("uncertainty must be in [0, 1]")
    if not 0 < a.lock_overlap <= 1:
        raise InputError("lock-overlap must be in (0, 1]")
    if not a.pu_size > 0:
        raise InputError("pu-size must be > 0")
    if a.baselines.strip().lower() in ("", "none"):
        a.baselines = []
    else:
        a.baselines = [b.strip() for b in a.baselines.split(",") if b.strip()]
        bad = [b for b in a.baselines if b not in BASELINES]
        if bad:
            raise InputError(f"unknown baseline(s) {bad}; allowed: {BASELINES} or none")
    if a.mode == "simulated":
        a.baselines = [b for b in a.baselines if b != "greedy_complementarity"]   # static-only heuristic
        if a.time_steps < 1 or a.start_protecting < 0:
            raise InputError("time-steps must be >= 1 and start-protecting >= 0")
        if a.start_protecting >= a.time_steps:
            raise InputError("start-protecting must be smaller than time-steps")
        if a.sim_grid < 2 or a.sim_species < 1 or a.sim_capacity < 1 or a.sim_resolution < 1:
            raise InputError("sim-grid, sim-species, sim-capacity and sim-resolution must be positive")
        if a.sim_grid % a.sim_resolution:
            raise InputError(f"sim-resolution {a.sim_resolution} must divide sim-grid {a.sim_grid}")
    else:
        if not a.species_input:
            raise InputError("empirical mode needs --species-input (SDM output folder or puvsp CSV)")
    return a


# ==========================================================================
# CAPTAIN import and output capture
# ==========================================================================
_CN = {}


def captain():
    """Import CAPTAIN lazily (its import prints nothing but is slow) and return the needed names."""
    if not _CN:
        import captain as cn  # noqa: F401  (registers the sub-modules)
        from captain.agents.policy import PolicyNN, get_NN_model_prm
        from captain.agents.state_monitor import get_feature_indx, get_thresholds_reverse
        from captain.algorithms.env_setup import EnvInput, buildEnv, init_sp_sensitivities, init_sp_values
        from captain.algorithms.reinforce import RichStateAdaptor, RichProtectActionAdaptor
        from captain.biodivsim.BioDivEnv import Action, ActionType, RunMode
        from captain.biodivsim.ClimateGenerator import get_climate
        from captain.biodivsim.DisturbanceGenerator import get_disturbance
        from captain.biodivsim.EmpiricalBioDivEnv import BioDivEnvEmpirical
        from captain.biodivsim.EmpiricalGrid import EmpiricalGrid
        from captain.biodivsim.StateInitializer import PickleInitializer
        _CN.update(locals())
        _CN["version"] = getattr(cn, "__version__", "unknown")
    return _CN


class CaptainOutput:
    """Context manager: send CAPTAIN's print() output to a log file instead of stdout."""

    def __init__(self, path: Path):
        self.path = path
        self._fh = None
        self._ctx = None

    def __enter__(self):
        self._fh = open(self.path, "a", encoding="utf-8")
        self._ctx = contextlib.redirect_stdout(self._fh)
        self._ctx.__enter__()
        return self

    def __exit__(self, *exc):
        self._ctx.__exit__(*exc)
        self._fh.close()
        return False


def seed_all(seed: int):
    """Seed the global RNGs CAPTAIN uses (numpy and random)."""
    np.random.seed(seed)
    random.seed(seed)


# ==========================================================================
# Models
# ==========================================================================
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_registry(model_dir: Path) -> dict:
    """Read models.json (key -> file, obs_mode, n_nodes, ...). Missing file -> empty registry."""
    f = model_dir / MODEL_REGISTRY
    if not f.exists():
        return {}
    with open(f, encoding="utf-8") as fh:
        return json.load(fh)["models"]


def infer_n_nodes(n_coeff: int, n_features: int) -> list:
    """Find the [l1, l2] network shape whose parameter count equals n_coeff (CAPTAIN get_NN_model_prm)."""
    hits = []
    for l1 in (1, 2, 4, 8, 16, 32):
        for l2 in (0, 1, 2, 4, 8, 16):
            l3 = 0 if l1 == 1 else (l1 if l2 == 0 else l2)
            if l1 == 1 and l2:
                continue
            if n_features * l1 + l1 * l2 + l3 == n_coeff:
                hits.append([l1, l2])
    return hits


def resolve_model(a, registry: dict) -> dict | None:
    """Turn --model into a model description dict, or None for --model none."""
    key = a.model.strip()
    if key.lower() == "none":
        return None
    if key.lower() == "auto":
        key = OBJECTIVES[a.objective][2]
    if key in registry:
        m = dict(registry[key])
        m["key"] = key
        m["path"] = str(Path(a.model_dir) / m["file"])
    else:
        path = Path(key)
        if not path.exists():
            raise NotFoundError(f"model {key!r} is neither a registry key ({sorted(registry)}) nor an existing file")
        stem = path.name
        known = [dict(v, key=k) for k, v in registry.items() if v["file"] == stem]
        m = known[0] if known else {"key": stem, "file": stem, "obs_mode": None, "n_nodes": None}
        m["path"] = str(path)
    if not Path(m["path"]).exists():
        raise NotFoundError(f"model file not found: {m['path']} (see data/models/SOURCE.md)")
    if m.get("obs_mode") is None:
        raise InputError(f"unknown monitoring mode for model {m['path']}: add it to {MODEL_REGISTRY}")
    return m


def read_model_weights(path: str, n_features: int, expected_nodes=None):
    """Read the last epoch of a trained CAPTAIN .log and return (coeff, threshold, n_nodes, header info).

    Mirrors CAPTAIN _run_policy_init (runOptimizedPolicy.py:928): the coefficients are the coeff_*
    columns; threshold_0 is stored after the logistic transform and is transformed back. Unlike
    load_policy_empirical (empirical_env_setup.py:105), the threshold column is NOT appended to the
    network weights (that upstream function shifts the last-layer weights by one; see REPORT.md).
    """
    cn = captain()
    with open(path, encoding="utf-8") as fh:
        head = fh.readline().split()
    if "reward" not in head or not any(h.startswith("coeff_") for h in head):
        raise InputError(f"{path} is not a CAPTAIN trained-model log (no coeff_* columns)")
    w = np.loadtxt(path, skiprows=1, ndmin=2)
    last = w[-1]
    ci = [i for i, h in enumerate(head) if h.startswith("coeff_")]
    ti = [i for i, h in enumerate(head) if h.startswith("threshold_")]
    coeff = last[ci].astype(float)
    if len(ti) != 1:
        raise InputError(f"{path}: expected one threshold_ column, found {len(ti)}")
    thr = cn["get_thresholds_reverse"](np.array([last[ti[0]]], dtype=float))
    shapes = infer_n_nodes(len(coeff), n_features)
    if expected_nodes is not None:
        if list(expected_nodes) not in shapes:
            raise InputError(f"model {path}: {len(coeff)} coefficients do not fit n_nodes={expected_nodes} "
                             f"with {n_features} features (possible: {shapes})")
        nodes = list(expected_nodes)
    elif len(shapes) == 1:
        nodes = shapes[0]
    else:
        raise InputError(f"model {path}: cannot infer the network shape from {len(coeff)} coefficients ({shapes})")
    info = {"epochs": int(w.shape[0]), "last_epoch_reward": float(last[head.index("reward")])}
    return coeff, thr, nodes, info


def load_policy(m: dict, n_units: int, flattened: bool):
    """Build a CAPTAIN PolicyNN from a model description (see resolve_model)."""
    cn = captain()
    nf = len(cn["get_feature_indx"](mode=m["obs_mode"]))
    coeff, thr, nodes, info = read_model_weights(m["path"], nf, m.get("n_nodes"))
    _out, n_meta, l1, l2, l3, n_prms = cn["get_NN_model_prm"](nf, nodes, n_units)
    policy = cn["PolicyNN"](nf, n_meta, n_units, coeff, thr, temperature=1, mode=m["obs_mode"],
                            observe_error=0, nodes_l1=l1, nodes_l2=l2, nodes_l3=l3, sp_threshold=1,
                            flattened=flattened, verbose=0)
    m = dict(m, n_nodes=nodes, n_features=nf, n_parameters=int(n_prms), **info)
    return policy, m


# ==========================================================================
# Areas of interest and geometry helpers
# ==========================================================================
def parse_aoi(aoi):
    """Return (bbox, polygon or None, label). bbox = (minx, miny, maxx, maxy) in EPSG:4326."""
    if aoi is None or str(aoi).strip() == "":
        return None, None, None
    s = str(aoi).strip()
    if s.lower() in NAMED_AOIS:
        return NAMED_AOIS[s.lower()], None, s.lower()
    if s.lower().endswith(AOI_FILE_EXTENSIONS):
        geom = read_polygons(s)
        return tuple(geom.bounds), geom, Path(s).name
    parts = s.split(",")
    if len(parts) != 4:
        raise InputError(f"AOI {s!r} is not a name, a bbox 'minx,miny,maxx,maxy' or a .geojson file")
    try:
        b = tuple(float(x) for x in parts)
    except ValueError as exc:
        raise InputError(f"AOI bbox {s!r} is not numeric") from exc
    if not (b[0] < b[2] and b[1] < b[3] and -180 <= b[0] and b[2] <= 180 and -90 <= b[1] and b[3] <= 90):
        raise InputError(f"AOI bbox {s!r} is not a valid minx,miny,maxx,maxy in EPSG:4326")
    return b, None, s


def read_polygons(path):
    """Union of all (multi)polygons in a GeoJSON file (EPSG:4326)."""
    from shapely.geometry import shape
    from shapely.ops import unary_union
    p = Path(path)
    if not p.exists():
        raise NotFoundError(f"GeoJSON file not found: {path}")
    try:
        with open(p, encoding="utf-8") as fh:
            gj = json.load(fh)
    except (OSError, ValueError) as exc:
        raise InputError(f"cannot read GeoJSON {path}: {exc}") from exc
    feats = gj.get("features", [gj] if gj.get("type") == "Feature" else [{"geometry": gj}])
    geoms = [shape(f["geometry"]) for f in feats if f.get("geometry")]
    geoms = [g for g in geoms if g.geom_type in ("Polygon", "MultiPolygon")]
    if not geoms:
        raise InputError(f"no polygons in {path}")
    return unary_union(geoms)


def cell_area_km2(lat_deg, size_deg):
    """Area of a size_deg x size_deg cell centred at lat_deg (spherical approximation)."""
    return (KM_PER_DEG * size_deg) ** 2 * np.cos(np.radians(lat_deg))


# ==========================================================================
# Empirical inputs
# ==========================================================================
class PUData:
    """Planning units and species amounts as passed to CAPTAIN.

    amounts: float array (n_species, n_pu); costs, areas: (n_pu,); locked: bool (n_pu,).
    grid: (x0, y0, size, ncol, nrow) when the PUs form a regular lon/lat grid (for the COG), else None.
    """

    def __init__(self, pu_ids, lon, lat, areas, costs, amounts, species_ids, locked, grid=None,
                 sources=None, warnings=None, species_names=None):
        self.pu_ids = np.asarray(pu_ids, dtype=int)
        self.lon = np.asarray(lon, dtype=float)
        self.lat = np.asarray(lat, dtype=float)
        self.areas = np.asarray(areas, dtype=float)
        self.costs = np.asarray(costs, dtype=float)
        self.amounts = np.asarray(amounts, dtype=float)
        self.species_ids = np.asarray(species_ids, dtype=np.int64)
        self.locked = np.asarray(locked, dtype=bool)
        self.grid = grid
        self.sources = sources or []
        self.warnings = warnings or []
        self.species_names = species_names or {}

    @property
    def n_pu(self):
        return len(self.pu_ids)

    @property
    def n_species(self):
        return len(self.species_ids)


def _read_csv_dicts(path):
    p = Path(path)
    if not p.exists():
        raise NotFoundError(f"file not found: {path}")
    with open(p, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise InputError(f"{path} has no data rows")
    return rows


def _col(row, *names):
    """Value of the first matching column (case-insensitive)."""
    low = {k.lower().strip(): v for k, v in row.items()}
    for n in names:
        if n in low:
            return low[n]
    raise InputError(f"none of the columns {names} found (have {list(row)})")


def load_marxan_inputs(a, bbox, poly) -> PUData:
    """Read Marxan-style inputs: puvsp (species,pu,amount), PU table (id,lon,lat[,area_km2]), cost."""
    rows = _read_csv_dicts(a.species_input)
    try:
        trip = np.array([[float(_col(r, "species", "sp")), float(_col(r, "pu")), float(_col(r, "amount"))]
                         for r in rows])
    except ValueError as exc:
        raise InputError(f"{a.species_input}: non-numeric species/pu/amount ({exc})") from exc
    if not a.planning_units:
        raise InputError("a puvsp CSV needs --planning-units (id,lon,lat[,area_km2])")
    pus = _read_csv_dicts(a.planning_units)
    pu_ids = np.array([int(float(_col(r, "id", "puid", "pu"))) for r in pus])
    lon = np.array([float(_col(r, "lon", "longitude", "coord_x", "x")) for r in pus])
    lat = np.array([float(_col(r, "lat", "latitude", "coord_y", "y")) for r in pus])
    has_area = "area_km2" in {k.lower() for k in pus[0]}
    areas = np.array([float(_col(r, "area_km2")) for r in pus]) if has_area else np.ones(len(pus))
    keep = np.isin(pu_ids, trip[:, 1].astype(int))              # CAPTAIN only sees PUs with species
    if bbox is not None:
        keep &= (lon >= bbox[0]) & (lon <= bbox[2]) & (lat >= bbox[1]) & (lat <= bbox[3])
    if poly is not None:
        from shapely import contains_xy
        keep &= contains_xy(poly, lon, lat)
    if not keep.any():
        raise NotFoundError("no planning units with species inside the AOI")
    pu_ids, lon, lat, areas = pu_ids[keep], lon[keep], lat[keep], areas[keep]
    order = np.argsort(pu_ids)
    pu_ids, lon, lat, areas = pu_ids[order], lon[order], lat[order], areas[order]
    trip = trip[np.isin(trip[:, 1].astype(int), pu_ids)]
    trip = trip[trip[:, 2] >= MIN_AMOUNT]
    sp_ids = np.unique(trip[:, 0].astype(np.int64))
    amounts = np.zeros((len(sp_ids), len(pu_ids)))
    si = np.searchsorted(sp_ids, trip[:, 0].astype(np.int64))
    pi = np.searchsorted(pu_ids, trip[:, 1].astype(int))
    np.add.at(amounts, (si, pi), trip[:, 2])
    costs, csrc = pu_costs(a.cost, pu_ids, lon, lat, areas, None)
    warnings = []
    costs = fix_costs(costs, warnings)
    locked = locked_in(a, lon, lat, None)
    unit = "km2" if has_area else "planning units"
    src = [{"name": "species amounts (puvsp)", "path": a.species_input},
           {"name": "planning units", "path": a.planning_units}, csrc]
    d = PUData(pu_ids, lon, lat, areas, costs, amounts, sp_ids, locked, None, src, warnings)
    d.area_unit = unit
    return d


def scan_sdm_folder(root: Path, scenario: str, warnings: list) -> dict:
    """Find BAT-SDM_MPAEU runs: {taxonid: (run_dir, summary dict)} for the requested scenario."""
    if scenario == "current":
        want = ("current", None)
    else:
        parts = scenario.split("_")
        if len(parts) != 2:
            raise InputError(f"scenario {scenario!r} must be 'current' or like 'ssp245_dec50'")
        want = (parts[0], parts[1])
    runs = {}
    for f in sorted(root.rglob(SDM_SUMMARY)):
        try:
            with open(f, encoding="utf-8") as fh:
                s = json.load(fh)
            p = s["parameters"]
        except (OSError, ValueError, KeyError):
            continue
        if (p.get("scenario"), p.get("decade")) != want or not (f.parent / SDM_SUITABILITY).exists():
            continue
        tid = int(p["taxonid"])
        if tid in runs:
            warnings.append(f"taxon {tid}: several runs for {scenario}; using {runs[tid][0]}")
            continue
        runs[tid] = (f.parent, s)
    return runs


def read_species_list(path) -> set | None:
    if path is None or str(path).strip().lower() in ("", "none"):
        return None
    rows = _read_csv_dicts(path)
    return {int(float(_col(r, "aphiaid", "taxonid", "species"))) for r in rows}


def build_sdm_inputs(a, bbox, poly) -> PUData:
    """Build a regular PU grid over the AOI and aggregate SDM rasters, cost and locked-in areas onto it."""
    import rasterio
    from rasterio.windows import from_bounds
    warnings = []
    root = Path(a.species_input)
    runs = scan_sdm_folder(root, a.scenario, warnings)
    if not runs:
        raise NotFoundError(f"no BAT-SDM_MPAEU runs for scenario {a.scenario!r} under {root}")
    keep = read_species_list(a.species_list)
    if keep is not None:
        dropped = sorted(set(runs) - keep)
        runs = {k: v for k, v in runs.items() if k in keep}
        if dropped:
            warnings.append(f"{len(dropped)} SDM taxa are not in the species list and were skipped")
        if not runs:
            raise NotFoundError("none of the SDM taxa is in the species list")
    if bbox is None:     # union of the SDM extents
        bs = [r[1].get("parameters", {}).get("aoi_bounds") for r in runs.values()]
        bs = [b for b in bs if b]
        if not bs:
            raise InputError("empirical SDM input needs --aoi")
        bbox = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
    size = a.pu_size
    x0 = math.floor(bbox[0] / size) * size
    y0 = math.floor(bbox[1] / size) * size
    ncol = max(1, int(math.ceil((bbox[2] - x0) / size - 1e-9)))
    nrow = max(1, int(math.ceil((bbox[3] - y0) / size - 1e-9)))
    npu_all = ncol * nrow
    sp_ids = sorted(runs)
    amounts = np.zeros((len(sp_ids), npu_all))
    sea_area = np.zeros(npu_all)
    names = {}
    for k, tid in enumerate(sp_ids):
        run_dir, summ = runs[tid]
        names[tid] = (summ.get("species") or {}).get("scientific_name", "")
        with rasterio.open(run_dir / SDM_SUITABILITY) as src:
            try:
                win = from_bounds(*bbox, transform=src.transform).round_offsets().round_lengths()
                suit = src.read(1, window=win, boundless=True, fill_value=NODATA_UINT8).astype(float)
                tr = src.window_transform(win)
            except Exception as exc:  # noqa: BLE001 - window outside raster
                warnings.append(f"taxon {tid}: cannot read window ({exc})")
                continue
            nod = src.nodata if src.nodata is not None else NODATA_UINT8
        valid = suit != nod
        if a.amount == "binary":
            bf = run_dir / SDM_BINARY
            if bf.exists():
                with rasterio.open(bf) as bsrc:
                    b = bsrc.read(1, window=from_bounds(*bbox, transform=bsrc.transform).round_offsets()
                                  .round_lengths(), boundless=True, fill_value=NODATA_UINT8)
                weight = (b[: suit.shape[0], : suit.shape[1]] == 1).astype(float)
            else:
                weight = (suit >= a.suit_threshold).astype(float)
        else:
            weight = np.clip(suit, 0, SUITABILITY_MAX) / SUITABILITY_MAX
        rows, cols = np.indices(suit.shape)
        xs = tr.c + (cols + 0.5) * tr.a
        ys = tr.f + (rows + 0.5) * tr.e
        inside = valid & (xs >= bbox[0]) & (xs <= bbox[2]) & (ys >= bbox[1]) & (ys <= bbox[3])
        if poly is not None:
            from shapely import contains_xy
            inside &= contains_xy(poly, xs, ys)
        pix_area = (KM_PER_DEG ** 2) * abs(tr.a * tr.e) * np.cos(np.radians(ys))
        ci = np.floor((xs - x0) / size).astype(int)
        ri = np.floor((ys - y0) / size).astype(int)
        ok = inside & (ci >= 0) & (ci < ncol) & (ri >= 0) & (ri < nrow)
        idx = ri[ok] * ncol + ci[ok]
        amounts[k] = np.bincount(idx, weights=(weight * pix_area)[ok], minlength=npu_all)
        sea_area = np.maximum(sea_area, np.bincount(idx, weights=pix_area[ok], minlength=npu_all))
    amounts[amounts < MIN_AMOUNT] = 0.0
    use = sea_area > 0
    has_sp = amounts.sum(axis=0) > 0
    if not (use & has_sp).any():
        raise NotFoundError("no planning unit inside the AOI has SDM data")
    if (use & ~has_sp).any():
        warnings.append(f"{int((use & ~has_sp).sum())} sea PUs have no species amount >= {MIN_AMOUNT} km2 and "
                        "are left out (CAPTAIN only handles PUs with species)")
    use &= has_sp
    sp_keep = amounts[:, use].sum(axis=1) > 0
    if (~sp_keep).any():
        warnings.append(f"{int((~sp_keep).sum())} taxa have no habitat in the AOI and were dropped")
    sp_ids = np.array(sp_ids, dtype=np.int64)[sp_keep]
    amounts = amounts[sp_keep][:, use]
    gidx = np.nonzero(use)[0]
    pu_ids = gidx + 1                                   # 1-based ids, row-major from the south-west
    lon = x0 + (gidx % ncol + 0.5) * size
    lat = y0 + (gidx // ncol + 0.5) * size
    areas = sea_area[use]
    costs, csrc = pu_costs(a.cost, pu_ids, lon, lat, areas, size)
    costs = fix_costs(costs, warnings)
    locked = locked_in(a, lon, lat, size)
    src = [{"name": f"BAT-SDM_MPAEU {a.scenario} habitat suitability ({len(sp_ids)} taxa)", "path": str(root),
            "licence": "per species, see the SDM summary.json files (CC BY / CC BY-NC)"}, csrc]
    d = PUData(pu_ids, lon, lat, areas, costs, amounts, sp_ids, locked, (x0, y0, size, ncol, nrow), src,
               warnings, {int(t): names.get(int(t), "") for t in sp_ids})
    d.area_unit = "km2"
    return d


def fix_costs(costs, warnings):
    """Zero costs -> 1 % of the cheapest non-zero cost (as CAPTAIN build_empirical_env); negative -> error."""
    costs = np.asarray(costs, dtype=float).copy()
    if not np.isfinite(costs).all() or (costs < 0).any():
        raise InputError("costs must be finite and >= 0")
    zero = costs == 0
    if zero.all():
        warnings.append("all costs are 0; using a cost of 1 per planning unit")
        return np.ones_like(costs)
    if zero.any():
        costs[zero] = 0.01 * costs[~zero].min()
        warnings.append(f"{int(zero.sum())} planning units have cost 0; set to 1 % of the cheapest non-zero "
                        f"cost ({costs[zero][0]:.4g}) as CAPTAIN does")
    return costs


def pu_costs(cost, pu_ids, lon, lat, areas, size):
    """Cost per PU from --cost: area, uniform, a raster (summed per PU) or a CSV id,cost."""
    c = (cost or "area").strip()
    if c.lower() == "area":
        return areas.astype(float).copy(), {"name": "cost = planning-unit area", "path": "area"}
    if c.lower() == "uniform":
        return np.ones(len(pu_ids)), {"name": "cost = 1 per planning unit", "path": "uniform"}
    p = Path(c)
    if not p.exists():
        raise NotFoundError(f"cost file not found: {c}")
    if p.suffix.lower() == ".csv":
        rows = _read_csv_dicts(p)
        m = {int(float(_col(r, "id", "pu", "puid"))): float(_col(r, "cost")) for r in rows}
        missing = [int(i) for i in pu_ids if int(i) not in m]
        if missing:
            raise InputError(f"cost CSV has no cost for {len(missing)} planning units (e.g. {missing[:5]})")
        return np.array([m[int(i)] for i in pu_ids]), {"name": "cost table", "path": str(p)}
    if size is None:
        raise InputError("a cost raster needs a planning-unit grid (SDM input); use a CSV id,cost instead")
    import rasterio
    with rasterio.open(p) as src:
        out = np.zeros(len(pu_ids))
        n = np.zeros(len(pu_ids))
        sub = 5                                          # 5x5 samples per PU
        offs = (np.arange(sub) + 0.5) / sub - 0.5
        for dx in offs:
            for dy in offs:
                vals = np.array([v[0] for v in src.sample(zip(lon + dx * size, lat + dy * size))], dtype=float)
                ok = np.isfinite(vals) & (vals != (src.nodata if src.nodata is not None else np.nan))
                out[ok] += vals[ok]
                n[ok] += 1
    costs = np.where(n > 0, out / np.maximum(n, 1) * areas, np.nan)   # mean value x PU area
    if np.isnan(costs).all():
        raise InputError(f"cost raster {c} has no data over the planning units")
    if np.isnan(costs).any():
        costs[np.isnan(costs)] = np.nanmedian(costs)
    return costs, {"name": "cost raster (mean value x PU area)", "path": str(p)}


def locked_in(a, lon, lat, size):
    """Bool array: PU overlaps the --locked-in polygons by at least --lock-overlap."""
    if not a.locked_in:
        return np.zeros(len(lon), dtype=bool)
    from shapely import contains_xy
    geom = read_polygons(a.locked_in)
    if size is None:
        return contains_xy(geom, lon, lat)
    offs = (np.arange(LOCK_SAMPLES) + 0.5) / LOCK_SAMPLES - 0.5
    hits = np.zeros(len(lon))
    for dx in offs:
        for dy in offs:
            hits += contains_xy(geom, lon + dx * size, lat + dy * size)
    return hits / LOCK_SAMPLES ** 2 >= a.lock_overlap


def write_inputs(d: PUData, out: Path):
    """Write the CAPTAIN inputs (Marxan-style) so the run can be inspected and repeated."""
    inp = out / INPUTS_DIR
    inp.mkdir(parents=True, exist_ok=True)
    with open(inp / "puvsp.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["species", "pu", "amount"])
        si, pj = np.nonzero(d.amounts)
        for s, j in zip(si, pj):
            w.writerow([int(d.species_ids[s]), int(d.pu_ids[j]), round(float(d.amounts[s, j]), 4)])
    with open(inp / "pu.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "cost", "status"])
        for i in range(d.n_pu):
            w.writerow([int(d.pu_ids[i]), round(float(d.costs[i]), 6), 2 if d.locked[i] else 0])
    with open(inp / "planning_units.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "lon", "lat", "area_km2", "locked_in"])
        for i in range(d.n_pu):
            w.writerow([int(d.pu_ids[i]), round(float(d.lon[i]), 6), round(float(d.lat[i]), 6),
                        round(float(d.areas[i]), 4), int(d.locked[i])])


# ==========================================================================
# Empirical mode: CAPTAIN environment, policies, evaluation
# ==========================================================================
def build_empirical_env(d: PUData, budget_internal, cost_internal, target, uncertainty, seed, work: Path):
    """Create CAPTAIN EmpiricalGrid + BioDivEnvEmpirical directly from arrays.

    Like CAPTAIN build_empirical_env (empirical_env_setup.py:25) but (1) the species x PU histogram is
    written as hist.npy instead of parsing puvsp row by row, (2) locked-in PUs are passed as the
    starting protection matrix (upstream ignores Marxan 'status'), (3) costs and budget are given
    explicitly. The pseudo-disturbance (uncertainty x cost / max cost) drives CAPTAIN's per-replicate
    presence resampling (EmpiricalGrid.subsample_sp_h).
    """
    cn = captain()
    work.mkdir(parents=True, exist_ok=True)
    np.save(work / "hist.npy", d.amounts[:, :, None])
    np.save(work / "pu_id.npy", d.pu_ids.astype(int))
    np.save(work / "sp_id.npy", d.species_ids.astype(np.int64))
    pm = d.locked.astype(float)[:, None] if d.locked.any() else None
    emp = cn["EmpiricalGrid"](protection_matrix=pm)
    emp.initGrid(hist_file=str(work / "hist.npy"), pu_id_file=str(work / "pu_id.npy"),
                 sp_id_file=str(work / "sp_id.npy"))
    emp.set_disturbance_matrix(uncertainty * cost_internal / np.max(cost_internal))
    env = cn["BioDivEnvEmpirical"](emp, budget_internal, runMode=cn["RunMode"].ORACLE, cost_pu=cost_internal,
                                   stop_at_end_budget=True, verbose=0, iterations=None,
                                   protect_fraction=target if target else 0.1, h_seed=seed)
    return env


def met_target(amount_protected, total, target):
    return amount_protected >= target * total - 1e-9


def candidate_probs(policy, rich_state, cand, last_obs=None):
    """Policy probabilities restricted to the candidate units.

    PolicyNN.probs is a softmax over all units; when it puts (numerically) all its mass on units that
    cannot be chosen (unaffordable), the candidates underflow to 0 and CAPTAIN's own runners fall back
    to the first unit in index order (PolicyNN.probs even returns a flat distribution when everything
    underflows). Here the softmax is recomputed with a smaller temperature
    (dividing the scores by 10, 100, ...) until the candidates get a usable share: the ranking of the
    candidates, and thus the deterministic choice, is that of the trained policy.
    Returns (probs over all units, temperature used).
    """
    t0 = policy.temperature
    temp = t0
    try:
        for _ in range(12):
            policy.setTemperature(temp)
            pr = policy.probs(rich_state, lastObs=last_obs) if last_obs is not None else policy.probs(rich_state)
            pr = np.where(cand, pr, 0.0)
            v = pr[cand]
            # usable: some mass on the candidates and not the flat fallback PolicyNN returns after
            # an underflow (all equal); a single candidate is always usable
            if pr.sum() > 1e-12 and (len(v) == 1 or v.max() > v.min() * (1 + 1e-9)):
                return pr / pr.sum(), temp
            temp /= 10.0
        pr = cand.astype(float)
        return pr / pr.sum(), 0.0
    finally:
        policy.setTemperature(t0)


def emp_captain_episode(env, policy, budget_left, costs, locked, observed, target, stop_rule, area_stop,
                        update_every, deterministic, rng):
    """Run the CAPTAIN policy on one empirical replicate. Returns the list of (pu_index, cost) picks.

    Mirrors CAPTAIN EvolutionPredictEmpirical.run_episode (runPolicyEmpirical.py:88): features are
    recomputed every `update_every` picks (get_obsFeatures), already protected and unaffordable PUs
    are masked. Differences: (1) the loop ends when nothing affordable is left (upstream can loop
    when the cheapest PU is already protected); (2) PU index 0 is protected explicitly after the step
    (EmpiricalGrid.update_protection_matrix skips index 0 because `if indx:` is False for 0, so
    upstream pays for PU 0 again and again); (3) candidate_probs() avoids the index-order fallback
    when the softmax underflows on the candidates.
    """
    cn = captain()
    adaptor = cn["RichStateAdaptor"]()
    state = env._enrichObs()
    info = env._getInfo()
    protected = locked.copy()
    picks = []
    counter = 0
    while True:
        cand = (~protected) & (costs <= budget_left + 1e-12)
        if not cand.any() or (area_stop is not None and area_stop(protected)):
            break
        if stop_rule == "target" and met_target(observed[:, protected].sum(axis=1), observed.sum(axis=1),
                                                target).all():
            break
        if counter % update_every == 0:
            env_tmp = copy.deepcopy(env)
            st, _r, _d, inf = env_tmp.step()
            _, last_obs = policy.probs(adaptor.adapt(st, inf), return_lastObs=True)
            env.set_lastObs(last_obs)
        probs, _t = candidate_probs(policy, adaptor.adapt(state, info), cand, env.lastObs)
        a = int(np.argmax(probs)) if deterministic else int(rng.choice(len(probs), p=probs))
        state, _r, _done, info = env.step(cn["Action"](cn["ActionType"].Protect, a, a))
        if env.bioDivGrid._protection_matrix[a, 0] == 0:          # upstream skips index 0
            env.bioDivGrid._protection_matrix[a, 0] = 1
        protected[a] = True
        budget_left -= costs[a]
        picks.append(a)
        counter += 1
    return picks


def baseline_picks(kind, budget_left, costs, areas, locked, observed, target, objective, stop_rule, area_stop,
                   rng):
    """Random / greedy / greedy_complementarity selection on one replicate (same budget rule as CAPTAIN)."""
    protected = locked.copy()
    picks = []
    total = observed.sum(axis=1)
    need = np.maximum(target * total, 1e-12) if target else np.maximum(total, 1e-12)
    present = (observed >= MIN_AMOUNT)
    if objective in ("area", "area_target"):
        static_gain = areas.astype(float)
    else:
        # species present in the PU that are not already present in a locked-in PU
        prot_sp = present[:, locked].any(axis=1) if locked.any() else np.zeros(present.shape[0], dtype=bool)
        static_gain = (present & ~prot_sp[:, None]).sum(axis=0).astype(float)
    score_static = static_gain / costs
    while True:
        cand = (~protected) & (costs <= budget_left + 1e-12)
        if not cand.any() or (area_stop is not None and area_stop(protected)):
            break
        prot_amount = observed[:, protected].sum(axis=1)
        if stop_rule == "target" and met_target(prot_amount, total, target).all():
            break
        idx = np.nonzero(cand)[0]
        if kind == "random":
            a = int(rng.choice(idx))
        elif kind == "greedy" or objective in ("area", "area_target"):
            a = int(idx[np.argmax(score_static[idx])])
        else:   # greedy_complementarity: progress towards the remaining per-species need, per cost
            remaining = np.maximum(need - prot_amount, 0)
            gain = (np.minimum(observed[:, idx], remaining[:, None]) / need[:, None]).sum(axis=0)
            a = int(idx[np.argmax(gain / costs[idx])])
        protected[a] = True
        budget_left -= costs[a]
        picks.append(a)
    return picks


def evaluate_empirical(d: PUData, picks, target):
    """Metrics of one selection on the full input data (locked-in PUs count as protected)."""
    sel = d.locked.copy()
    sel[picks] = True
    prot_amount = d.amounts[:, sel].sum(axis=1)
    total = d.amounts.sum(axis=1)
    met = met_target(prot_amount, total, target) if target else np.zeros(d.n_species, dtype=bool)
    cost_spent = float(d.costs[picks].sum())
    return {
        "cost_spent": cost_spent,
        "units_protected": int(len(picks)),
        "area_protected_km2": float(d.areas[sel].sum()),
        "area_protected_fraction": float(d.areas[sel].sum() / d.areas.sum()),
        "species_target_met": int(met.sum()),
        "species_target_met_fraction": float(met.mean()),
        "mean_species_share_protected": float(np.mean(prot_amount / total)),
        "species_lost": None,
        "value_lost_fraction": None,
    }, prot_amount / total, met


def run_empirical(a, out: Path, d: PUData, model, warnings):
    """All replicates x policies on the empirical PUs. Returns (records, selections, species rows, extra)."""
    cn = captain()
    total_cost = float(d.costs[~d.locked].sum())
    if a.budget_mode == "fraction":
        budget_abs = a.budget * total_cost
    else:
        budget_abs = a.budget
    free = ~d.locked
    if not free.any():
        raise InputError("all planning units are already locked in")
    if budget_abs < d.costs[free].min():
        raise InputError(f"budget {budget_abs:.4g} is below the cheapest planning unit ({d.costs[free].min():.4g})")
    mean_cost = float(d.costs.mean())
    cost_int = d.costs / mean_cost                     # CAPTAIN rescales costs to a mean of 1
    budget_int = budget_abs / mean_cost
    sp_target =a.target if a.objective == "species_target" else 0.1
    area_stop = None
    if a.objective == "area_target":
        tgt = a.target
        area_stop = (lambda prot: d.areas[prot].sum() / d.areas.sum() >= tgt - 1e-12)
    policies = (["captain"] if model else []) + a.baselines
    records, selections = [], []
    species_share = {p: [] for p in policies}
    species_met = {p: [] for p in policies}
    with CaptainOutput(out / CAPTAIN_LOG):
        seed_all(a.seed)
        env0 = build_empirical_env(d, budget_int, cost_int, sp_target, a.uncertainty, a.seed, out / INPUTS_DIR)
        policy = None
        if model:
            policy, model = load_policy(model, d.n_pu, flattened=True)
        for r in range(a.replicates):
            s = a.seed + r
            seed_all(s)
            env = copy.deepcopy(env0)
            env.set_budget(budget_int, relative_budget=False)
            env.set_stopping_mode(None, True, False)
            env.set_conservation_target(sp_target)
            env.set_print_freq(10)
            env.reset_w_seed(s)                         # CAPTAIN resamples presences for this replicate
            observed = env.bioDivGrid._h[:, :, 0].copy()
            for pol in policies:
                rng = np.random.default_rng(s)
                if pol == "captain":
                    picks = emp_captain_episode(copy.deepcopy(env), policy, budget_abs, d.costs, d.locked,
                                                observed, sp_target, a.stop, area_stop, a.update_features,
                                                a.deterministic, rng)
                else:
                    picks = baseline_picks(pol, budget_abs, d.costs, d.areas, d.locked, observed, sp_target,
                                           a.objective, a.stop, area_stop, rng)
                m, share, met = evaluate_empirical(d, picks, sp_target)
                m.update(policy=pol, replicate=r + 1, seed=s, budget=budget_abs, budget_left=budget_abs - m["cost_spent"])
                records.append(m)
                species_share[pol].append(share)
                species_met[pol].append(met)
                for rank, j in enumerate(picks, 1):
                    selections.append({"policy": pol, "replicate": r + 1, "pu_id": int(d.pu_ids[j]), "rank": rank,
                                       "step": "", "cost": float(d.costs[j])})
                LOG.info("replicate %d %-22s units %4d  cost %.4g  species meeting target %d/%d  area %.1f%%",
                         r + 1, pol, m["units_protected"], m["cost_spent"], m["species_target_met"], d.n_species,
                         100 * m["area_protected_fraction"])
    sp_rows = []
    tot = d.amounts.sum(axis=1)
    for k in range(d.n_species):
        row = {"species_id": int(d.species_ids[k]), "scientific_name": d.species_names.get(int(d.species_ids[k]), ""),
               "total_amount": round(float(tot[k]), 4),
               "n_planning_units": int((d.amounts[k] > 0).sum()),
               "locked_in_share": round(float(d.amounts[k, d.locked].sum() / tot[k]), 6)}
        for p in policies:
            row[f"{p}_protected_share"] = round(float(np.mean([x[k] for x in species_share[p]])), 6)
            row[f"{p}_target_met_frequency"] = round(float(np.mean([x[k] for x in species_met[p]])), 6)
        sp_rows.append(row)
    locked_eval, _, _ = evaluate_empirical(d, [], sp_target)
    extra = {"budget_absolute": budget_abs, "budget_captain_internal": budget_int, "total_cost": total_cost,
             "mean_cost": mean_cost, "locked_only": locked_eval, "model": model}
    if a.objective == "area_target":
        extra["extra_budget_needed"] = extra_budget_for_area(d, a.target, records, selections)
    return records, selections, sp_rows, extra


def extra_budget_for_area(d: PUData, target, records, selections):
    """Cheapest-per-km2 cost still needed after the CAPTAIN selection to reach the area target (replicate 1)."""
    pol = "captain" if any(r["policy"] == "captain" for r in records) else records[0]["policy"]
    chosen = {s["pu_id"] for s in selections if s["policy"] == pol and s["replicate"] == 1}
    sel = d.locked | np.isin(d.pu_ids, list(chosen))
    need = target * d.areas.sum() - d.areas[sel].sum()
    if need <= 0:
        return 0.0
    idx = np.nonzero(~sel)[0]
    idx = idx[np.argsort(d.costs[idx] / d.areas[idx])]
    extra, got = 0.0, 0.0
    for j in idx:
        if got >= need:
            break
        extra += d.costs[j]
        got += d.areas[j]
    return float(extra) if got >= need else None


# ==========================================================================
# Simulated mode
# ==========================================================================
def build_sim_system(a, out: Path) -> str:
    """Simulate (or reuse) a CAPTAIN system pickle and return its path."""
    cn = captain()
    if a.sim_file:
        if not Path(a.sim_file).exists():
            raise NotFoundError(f"simulated system not found: {a.sim_file}")
        return a.sim_file
    work = out / INPUTS_DIR / "sim"
    work.mkdir(parents=True, exist_ok=True)
    seed_all(a.seed)
    import captain as capmod
    return capmod.init_simulated_system(seed=a.seed, disp_rate=DEFAULT_SIM_DISPERSAL, grid_size=a.sim_grid,
                                        n_species=a.sim_species, cell_capacity=a.sim_capacity,
                                        out_dir=str(work), verbose=0)


def make_sim_env(a, sim_file, seed, budget_value, reward_mode, obs_mode, resolution):
    """One CAPTAIN BioDivEnv for a replicate, built as CAPTAIN runOptimPolicy does with random_sim=0.

    The run mode is passed as a RunMode enum: CAPTAIN simulate_biodiv_env passes the integer
    observePolicy instead, which silently disables the ORACLE observations (see REPORT.md).
    """
    cn = captain()
    seed_all(seed)
    gi = cn["PickleInitializer"](sim_file)
    h = gi.getInitialState()
    n_sp, n_cells = h.shape[0], h.shape[1]
    k_max = np.einsum("xyz -> yz", h)[0][0]
    ds, ss, cs = cn["init_sp_sensitivities"](n_sp, seed=a.seed)          # species traits: fixed per system
    values = cn["init_sp_values"](n_sp, seed=a.seed, grid_size=n_cells)
    seed_all(seed)
    dist, sel = cn["get_disturbance"](a.disturbance_mode, seed=seed)       # drivers: per replicate
    clim, clim_dist = cn["get_climate"](a.climate_mode)
    ei = cn["EnvInput"](budget_value, gi, n_cells, n_sp, SIM_ALPHA, k_max, SIM_DISPERSAL_RATE, dist, ds, sel, ss,
                        clim, cs, a.time_steps, cn["RunMode"].ORACLE, 1, obs_mode, 1, 0, -1, reward_mode, values,
                        np.array([resolution, resolution]), clim_dist, 0, 0, 1, SIM_EDGE_EFFECT, SIM_GROWTH_RATES,
                        a.start_protecting)
    seed_all(seed)
    return cn["buildEnv"](ei)


def sim_greedy_scores(env, objective):
    """Objective gain per unit from the last observation: non-protected species / value / cells."""
    grid = env.grid_obj_most_recent
    h = grid.h                                         # species x X x Y
    pm = env.bioDivGrid.protection_matrix > 0
    protected_sp = (h * pm[None]).sum(axis=(1, 2)) >= 1
    vals = np.asarray(env.list_species_values, dtype=float)
    gains = []
    for xs, ys in env.quadrant_coords_list:
        sub = h[:, xs[0]:xs[-1] + 1, ys[0]:ys[-1] + 1].sum(axis=(1, 2))
        new = (sub >= 1) & ~protected_sp
        if objective == "value_loss":
            gains.append(vals[new].sum())
        elif objective in ("area", "area_target"):
            gains.append(len(xs) * len(ys))
        else:
            gains.append(new.sum())
    return np.array(gains, dtype=float)


def run_sim_episode(a, env, pol, policy, objective, rng):
    """Run one simulated episode with one policy. Returns (picks [(q, step, cost)], trajectory rows)."""
    cn = captain()
    adaptor = cn["RichStateAdaptor"]()
    act = cn["RichProtectActionAdaptor"](env.length, env.resolution)
    nq = env.num_quadrants
    n_cells = env.length ** 2
    state = env._enrichObs()
    picks, traj = [], []
    done = False
    while not done:
        t = env.currentIteration
        costs = np.asarray(env._baseline_cost + np.asarray(env.getProtectCostQuadrant(), dtype=float), dtype=float)
        prot = np.zeros(nq, dtype=bool)
        prot[list(env.protected_quadrants)] = True
        cand = (~prot) & (costs <= env.budget + 1e-12)
        area_ok = (objective != "area_target" or
                   np.sum(env.bioDivGrid.protection_matrix > 0) / n_cells < a.target - 1e-12)
        q = None
        if t >= env._start_protecting and cand.any() and area_ok:
            if pol == "captain":
                probs, _t = candidate_probs(policy, adaptor.adapt(state, None), cand)
                q = int(np.argmax(probs)) if a.deterministic else int(rng.choice(nq, p=probs))
            elif pol == "random":
                q = int(rng.choice(np.nonzero(cand)[0]))
            else:
                score = sim_greedy_scores(env, objective) / costs
                score[~cand] = -np.inf
                q = int(np.argmax(score))
        if q is not None:
            cost_q = float(costs[q])
            state, _r, done, info = env.step(act.adapt(q))
            if q in env.protected_quadrants:
                picks.append((q, t, cost_q))
        else:                                           # no protection this step: let time pass
            env.observe()                               # ORACLE observes every step
            env.runMode = cn["RunMode"].STANDARD        # ORACLE refuses non-protect actions
            state, _r, done, info = env.step(cn["Action"](cn["ActionType"].NoAction, 0, 0))
            env.runMode = cn["RunMode"].ORACLE
        traj.append({"step": t + 1, "protected_cells": int(info["NumberOfProtectedCells"]),
                     "budget_left": float(info["budget_left"]),
                     "extant_species": int(env.bioDivGrid.numberOfSpecies()),
                     "extant_species_share": float(info["ExtantSpecies"]),
                     "extant_value_share": float(info["ExtantSpeciesValue"]),
                     "extant_pd_share": float(info["ExtantSpeciesPD"]),
                     "mean_disturbance": float(np.mean(env.bioDivGrid.disturbance_matrix))})
    return picks, traj


def run_simulated(a, out: Path, model, warnings):
    """All replicates x policies on a simulated system."""
    reward_mode = OBJECTIVES[a.objective][1]
    records, selections, trajectories = [], [], []
    extinct = {}
    with CaptainOutput(out / CAPTAIN_LOG):
        sim_file = build_sim_system(a, out)
        h0 = captain()["PickleInitializer"](sim_file).getInitialState()
        n_sp, n_cells = h0.shape[0], h0.shape[1]
        if n_cells % a.sim_resolution:
            raise InputError(f"sim-resolution {a.sim_resolution} does not divide the system's grid ({n_cells})")
        n_q = (n_cells // a.sim_resolution) ** 2
        full_cost = SIM_PROTECT_COST * n_cells ** 2      # CAPTAIN: budget fraction x 0.2 x cells
        budget_abs = a.budget * full_cost if a.budget_mode == "fraction" else a.budget
        budget_value = budget_abs if budget_abs >= 1 else budget_abs / full_cost   # <1 means fraction to CAPTAIN
        policy = None
        obs_mode = model["obs_mode"] if model else 1
        if model:
            policy, model = load_policy(model, n_q, flattened=False)
        policies = (["captain"] if model else []) + a.baselines
        sp_values = None
        for r in range(a.replicates):
            s = a.seed + r
            for pol in policies:
                env = make_sim_env(a, sim_file, s, budget_value, reward_mode, obs_mode, a.sim_resolution)
                if sp_values is None:
                    sp_values = np.asarray(env.list_species_values, dtype=float)
                n_extant0 = int(env.bioDivGrid.numberOfSpecies())
                seed_all(s + 7919)                      # identical RNG stream for every policy
                picks, traj = run_sim_episode(a, env, pol, policy, a.objective, np.random.default_rng(s))
                info = env._getInfo()
                cells = int(info["NumberOfProtectedCells"])
                m = {"policy": pol, "replicate": r + 1, "seed": s, "budget": budget_abs,
                     "cost_spent": float(budget_abs - info["budget_left"]) if budget_abs >= 1
                     else float(sum(p[2] for p in picks)),
                     "budget_left": float(info["budget_left"]), "units_protected": len(picks),
                     "area_protected_km2": None, "area_protected_fraction": cells / n_cells ** 2,
                     "species_target_met": None, "species_target_met_fraction": None,
                     "mean_species_share_protected": None,
                     "species_initial": n_extant0, "species_extant_end": int(env.bioDivGrid.numberOfSpecies()),
                     "species_lost": n_extant0 - int(env.bioDivGrid.numberOfSpecies()),
                     "value_lost_fraction": float(1 - info["ExtantSpeciesValue"]),
                     "pd_lost_fraction": float(1 - info["ExtantSpeciesPD"])}
                records.append(m)
                ext = np.zeros(n_sp, dtype=bool)
                ext[env.bioDivGrid.extantSpeciesID()] = True
                extinct.setdefault(pol, []).append(~ext)
                for rank, (q, t, c) in enumerate(picks, 1):
                    selections.append({"policy": pol, "replicate": r + 1, "pu_id": q, "rank": rank,
                                       "step": t + 1, "cost": c})
                for row in traj:
                    trajectories.append(dict(policy=pol, replicate=r + 1, **row))
                LOG.info("replicate %d %-8s units %2d  cost %.2f/%.2f  species lost %d/%d  value lost %.1f%%",
                         r + 1, pol, len(picks), m["cost_spent"], budget_abs, m["species_lost"], n_extant0,
                         100 * m["value_lost_fraction"])
    sp_rows = []
    for k in range(n_sp):
        row = {"species_id": k, "value": round(float(sp_values[k]), 6) if sp_values is not None else ""}
        for p in extinct:
            row[f"{p}_extinct_frequency"] = round(float(np.mean([x[k] for x in extinct[p]])), 6)
        sp_rows.append(row)
    res = a.sim_resolution
    qcoords = [((i // (n_cells // res)) * res + res / 2, (i % (n_cells // res)) * res + res / 2) for i in range(n_q)]
    extra = {"budget_absolute": budget_abs, "budget_captain_internal": budget_abs, "total_cost": full_cost,
             "sim_file": str(sim_file), "n_cells": n_cells, "n_species": n_sp, "n_units": n_q,
             "unit_coords": qcoords, "trajectories": trajectories, "model": model}
    return records, selections, sp_rows, extra


# ==========================================================================
# Aggregation and outputs
# ==========================================================================
METRICS = ["cost_spent", "budget_left", "units_protected", "area_protected_km2", "area_protected_fraction",
           "species_target_met", "species_target_met_fraction", "mean_species_share_protected",
           "species_lost", "value_lost_fraction", "pd_lost_fraction"]


def aggregate(records, policies):
    """Mean and SD per policy and metric (None where a metric does not apply)."""
    res = {}
    for p in policies:
        rs = [r for r in records if r["policy"] == p]
        out = {"replicates": len(rs)}
        sd = {}
        for k in METRICS:
            vals = [r.get(k) for r in rs if r.get(k) is not None]
            out[k] = float(np.mean(vals)) if vals else None
            sd[k] = float(np.std(vals)) if vals else None
        out["budget_used_fraction"] = (out["cost_spent"] / rs[0]["budget"]) if rs and rs[0]["budget"] else None
        out["replicate_sd"] = sd
        res[p] = out
    return res


def objective_block(a, results, target_info):
    """Objective metric for CAPTAIN vs the best baseline."""
    _modes, _rm, _key, metric, direction = OBJECTIVES[a.objective]
    blk = {"name": a.objective, "metric": metric, "direction": direction, "target": a.target}
    cap = results.get("captain", {}).get(metric)
    base = {p: v.get(metric) for p, v in results.items() if p != "captain" and v.get(metric) is not None}
    blk["captain_value"] = cap
    if base:
        best = (min if direction == "min" else max)(base, key=base.get)
        blk["best_baseline"], blk["best_baseline_value"] = best, base[best]
        if cap is not None:
            diff = base[best] - cap if direction == "min" else cap - base[best]
            blk["improvement_vs_best_baseline"] = diff
    else:
        blk["best_baseline"] = blk["best_baseline_value"] = blk["improvement_vs_best_baseline"] = None
    blk.setdefault("improvement_vs_best_baseline", None)
    blk.update(target_info)
    return blk


def write_csv(path, rows, fields=None):
    fields = fields or (list(rows[0]) if rows else [])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fields})


def selected_units(units, selections, n_rep, policy, costs=None, locked=None):
    """Per-unit selection frequency / mean rank / mean step of one policy."""
    rows = []
    by = {}
    for s in selections:
        if s["policy"] == policy:
            by.setdefault(s["pu_id"], []).append(s)
    for i, (pid, x, y) in enumerate(units):
        ss = by.get(pid, [])
        freq = len(ss) / n_rep
        steps = [s["step"] for s in ss if s["step"] != ""]
        rows.append({"pu_id": pid, "x": round(x, 6), "y": round(y, 6),
                     "selection_frequency": round(freq, 6), "selected": int(freq >= 0.5),
                     "mean_rank": round(float(np.mean([s["rank"] for s in ss])), 3) if ss else "",
                     "mean_step": round(float(np.mean(steps)), 3) if steps else "",
                     "cost": round(float(costs[i]), 6) if costs is not None else
                     (round(float(np.mean([s["cost"] for s in ss])), 6) if ss else ""),
                     "locked_in": int(locked[i]) if locked is not None else 0})
    return rows


def write_priority_cog(path, d: PUData, freq):
    """Selection frequency (0-100, uint8, 255 nodata) on the regular PU grid as a COG."""
    import rasterio
    from rasterio.transform import from_origin
    x0, y0, size, ncol, nrow = d.grid
    arr = np.full((nrow, ncol), NODATA_UINT8, dtype=np.uint8)
    g = d.pu_ids - 1
    rows = nrow - 1 - g // ncol                         # raster rows run north -> south
    arr[rows, g % ncol] = np.clip(np.round(np.asarray(freq) * 100), 0, 100).astype(np.uint8)
    prof = dict(driver="COG", width=ncol, height=nrow, count=1, dtype="uint8", nodata=NODATA_UINT8,
                crs="EPSG:4326", transform=from_origin(x0, y0 + nrow * size, size, size), compress="deflate")
    with rasterio.open(path, "w", **prof) as dst:
        dst.write(arr, 1)


def write_geojson(path, rows, size):
    feats = []
    for r in rows:
        x, y = r["x"], r["y"]
        if size:
            h = size / 2
            geom = {"type": "Polygon", "coordinates": [[[x - h, y - h], [x + h, y - h], [x + h, y + h],
                                                        [x - h, y + h], [x - h, y - h]]]}
        else:
            geom = {"type": "Point", "coordinates": [x, y]}
        feats.append({"type": "Feature", "geometry": geom, "properties": {k: v for k, v in r.items()
                                                                           if k not in ("x", "y")}})
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"type": "FeatureCollection", "features": feats}, fh)


def write_quicklook(path, a, unit_rows, results, objective, sim_grid=None):
    """Map of CAPTAIN (or first policy) selection frequency + bar chart of the objective metric."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
    xs = np.array([r["x"] for r in unit_rows])
    ys = np.array([r["y"] for r in unit_rows])
    fr = np.array([r["selection_frequency"] for r in unit_rows])
    lk = np.array([r["locked_in"] for r in unit_rows], dtype=bool)
    if sim_grid:
        res = a.sim_resolution
        m = np.zeros((sim_grid // res, sim_grid // res))
        for r in unit_rows:
            m[int(r["x"] // res), int(r["y"] // res)] = r["selection_frequency"]
        im = ax1.imshow(m, cmap="viridis", vmin=0, vmax=1, origin="lower")
        ax1.set_xlabel("unit column")
        ax1.set_ylabel("unit row")
    else:
        size = a.pu_size if a.species_input and Path(a.species_input).is_dir() else None
        mk = "s" if size else "o"
        ax1.scatter(xs[~lk], ys[~lk], c="#e0e0e0", s=8, marker=mk, linewidths=0)
        im = ax1.scatter(xs[fr > 0], ys[fr > 0], c=fr[fr > 0], cmap="viridis", vmin=0, vmax=1, s=12, marker=mk,
                         linewidths=0)
        if lk.any():
            ax1.scatter(xs[lk], ys[lk], facecolors="none", edgecolors="#d62728", s=14, marker=mk, linewidths=0.8,
                        label="locked in")
            ax1.legend(loc="lower left", fontsize=8)
        ax1.set_xlabel("longitude")
        ax1.set_ylabel("latitude")
        ax1.set_aspect(1 / max(np.cos(np.radians(np.mean(ys))), 0.2))
    fig.colorbar(im, ax=ax1, label="selection frequency")
    ax1.set_title(f"{unit_rows and 'Selected units'} ({a.mode}, {objective['name']})")
    metric = objective["metric"]
    names = [p for p in results if results[p].get(metric) is not None]
    vals = [results[p][metric] for p in names]
    sds = [results[p]["replicate_sd"].get(metric) or 0 for p in names]
    colours = ["#1f77b4" if p == "captain" else "#9e9e9e" for p in names]
    ax2.bar(names, vals, yerr=sds, color=colours, capsize=4)
    ax2.set_ylabel(f"{metric} ({'lower' if objective['direction'] == 'min' else 'higher'} is better)")
    ax2.set_title(f"Policies at the same budget ({a.replicates} replicates)")
    ax2.tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        elif isinstance(v, (list, tuple)):
            out[key] = ";".join(str(x) for x in v)
        else:
            out[key] = v
    return out


# ==========================================================================
# Run
# ==========================================================================
def run(a) -> dict:
    """Execute one BAT run and write all outputs. Returns the summary dict."""
    t0 = time.time()
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    out = Path(a.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / CAPTAIN_LOG).write_text("", encoding="utf-8")
    warnings = []
    registry = load_registry(Path(a.model_dir))
    model = resolve_model(a, registry)
    if model and model.get("trained_for") and a.objective not in model["trained_for"]:
        warnings.append(f"model {model['key']} was trained for {model['trained_for']}, not {a.objective}")
    if not model and not a.baselines:
        raise InputError("nothing to run: --model none and no baselines")
    cn = captain()
    inputs = {}
    if a.mode == "empirical":
        bbox, poly, aoi_label = parse_aoi(a.aoi)
        sp_in = Path(a.species_input)
        if not sp_in.exists():
            raise NotFoundError(f"species input not found: {a.species_input}")
        d = build_sdm_inputs(a, bbox, poly) if sp_in.is_dir() else load_marxan_inputs(a, bbox, poly)
        warnings.extend(d.warnings)
        write_inputs(d, out)
        LOG.info("empirical input: %d planning units (%d locked in), %d species, total cost %.4g",
                 d.n_pu, int(d.locked.sum()), d.n_species, d.costs[~d.locked].sum())
        records, selections, sp_rows, extra = run_empirical(a, out, d, model, warnings)
        units = list(zip(d.pu_ids.tolist(), d.lon.tolist(), d.lat.tolist()))
        unit_costs, unit_locked = d.costs, d.locked
        inputs = {"n_planning_units": d.n_pu, "n_species": d.n_species, "n_locked_in": int(d.locked.sum()),
                  "total_cost": float(d.costs.sum()), "total_cost_unlocked": float(d.costs[~d.locked].sum()),
                  "total_area": float(d.areas.sum()), "area_unit": getattr(d, "area_unit", "km2"),
                  "aoi": aoi_label, "pu_grid": list(d.grid) if d.grid else None, "sources": d.sources,
                  "locked_in_only": extra["locked_only"]}
    else:
        if a.aoi:
            warnings.append("--aoi is ignored in simulated mode")
        records, selections, sp_rows, extra = run_simulated(a, out, model, warnings)
        units = [(q, x, y) for q, (x, y) in enumerate(extra["unit_coords"])]
        unit_costs, unit_locked = None, None
        d = None
        inputs = {"n_planning_units": extra["n_units"], "n_species": extra["n_species"], "n_cells": extra["n_cells"],
                  "n_locked_in": 0, "total_cost": extra["total_cost"], "sim_file": extra["sim_file"],
                  "sources": [{"name": "CAPTAIN simulated system", "path": extra["sim_file"]}]}
        write_csv(out / TRAJECTORY_CSV, extra["trajectories"])
    model = extra.get("model") or model
    policies = list(dict.fromkeys(r["policy"] for r in records))
    results = aggregate(records, policies)
    main_pol = "captain" if "captain" in policies else policies[0]
    unit_rows = selected_units(units, selections, a.replicates, main_pol, unit_costs, unit_locked)
    write_csv(out / SELECTED_CSV, unit_rows)
    write_csv(out / SELECTIONS_CSV, selections, ["policy", "replicate", "pu_id", "rank", "step", "cost"])
    rec_fields = ["policy", "replicate", "seed", "budget"] + METRICS + ["species_initial", "species_extant_end"]
    write_csv(out / COMPARISON_CSV, records, rec_fields)
    write_csv(out / SPECIES_CSV, sp_rows)
    outputs = [SUMMARY_JSON, SUMMARY_CSV, SELECTED_CSV, SELECTIONS_CSV, COMPARISON_CSV, SPECIES_CSV, CAPTAIN_LOG]
    if a.mode == "empirical":
        write_geojson(out / SELECTED_GEOJSON, unit_rows, d.grid[2] if d.grid else None)
        outputs += [SELECTED_GEOJSON, INPUTS_DIR + "/"]
        if d.grid:
            write_priority_cog(out / PRIORITY_COG, d, [r["selection_frequency"] for r in unit_rows])
            outputs.append(PRIORITY_COG)
    else:
        outputs += [TRAJECTORY_CSV, INPUTS_DIR + "/"]
    target_info = {"target_met": None, "extra_budget_needed": None}
    if a.objective == "area_target":
        cap = results[main_pol]
        target_info["target_met"] = bool(cap["area_protected_fraction"] >= a.target - 1e-9)
        target_info["extra_budget_needed"] = extra.get("extra_budget_needed")
    elif a.objective == "species_target":
        target_info["target_met"] = bool(results[main_pol]["species_target_met_fraction"] >= 1 - 1e-9)
    obj = objective_block(a, results, target_info)
    if a.quicklook:
        write_quicklook(out / QUICKLOOK_PNG, a, unit_rows, results, obj,
                        sim_grid=extra.get("n_cells") if a.mode == "simulated" else None)
        outputs.append(QUICKLOOK_PNG)
    params = {k: getattr(a, k) for k, *_ in PARAMS}
    model_info = None
    if model:
        model_info = {k: model.get(k) for k in ("key", "file", "obs_mode", "n_nodes", "n_features", "n_parameters",
                                                 "epochs", "last_epoch_reward", "trained_for", "observe_policy",
                                                 "reward_mode")}
        model_info["sha256"] = sha256(Path(model["path"]))
        model_info["source"] = "Zenodo 10.5281/zenodo.5643665 (trained_models.zip), CC BY 4.0"
    summary = {
        "tool": "bmd-bat-captain", "version": __version__, "schema_version": SUMMARY_SCHEMA_VERSION,
        "run": {"started_utc": started, "runtime_s": None, "seed": a.seed, "captain_version": cn["version"],
                "python": sys.version.split()[0], "numpy": np.__version__},
        "parameters": params,
        "inputs": inputs,
        "budget": {"requested": a.budget, "mode": a.budget_mode, "absolute": extra["budget_absolute"],
                   "captain_internal": extra["budget_captain_internal"],
                   "total_cost_of_all_units": extra["total_cost"],
                   "unit": "CAPTAIN cost units" if a.mode == "simulated" else
                   ("km2" if (a.cost or "area") == "area" else "cost-layer units")},
        "model": model_info,
        "results": results,
        "objective": obj,
        "warnings": warnings,
        "outputs": outputs,
        "licence": {"tool": "Apache-2.0", "captain": "CC BY-NC-ND 4.0 (used unmodified)",
                    "models": "CC BY 4.0 (Zenodo 5643665)", "inputs": "see inputs.sources"},
        "citation": CITATIONS,
    }
    summary["run"]["runtime_s"] = round(time.time() - t0, 2)
    with open(out / SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    rows = []
    base = flatten({k: v for k, v in summary.items() if k in ("tool", "version", "parameters", "budget",
                                                                "objective")})
    for p in policies:
        row = dict(base)
        row["policy"] = p
        row.update(flatten({k: v for k, v in results[p].items() if k != "replicate_sd"}, "result."))
        rows.append(row)
    write_csv(out / SUMMARY_CSV, rows)
    for w in warnings:
        LOG.warning(w)
    LOG.info("objective %s (%s): captain %s, best baseline %s = %s; runtime %.1f s", obj["name"], obj["metric"],
             obj["captain_value"], obj["best_baseline"], obj["best_baseline_value"], summary["run"]["runtime_s"])
    return summary


def main(argv=None) -> int:
    """CLI entry point; maps errors to exit codes (0 ok, 2 invalid input, 3 not found, 1 other)."""
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, stream=sys.stderr)
    try:
        a = parse_args(argv)
        logging.getLogger().setLevel(a.log_level)
        run(a)
        return 0
    except InputError as e:
        LOG.error("invalid input: %s", e)
        return 2
    except NotFoundError as e:
        LOG.error("not found: %s", e)
        return 3
    except Exception as e:  # noqa: BLE001
        LOG.exception("failed: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
