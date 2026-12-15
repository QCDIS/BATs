# BAT-CAPTAIN: implementation plan

**Status:** implemented on 2026-12-15 as `captain_planning.py` (see [README.md](README.md), the deviations from this
plan in [REPORT.md](REPORT.md) §3, and the results in [VALIDATION.md](VALIDATION.md)). The plan below is kept as
written. It was written on 2026-12-15 from the upstream trees `src/BIO-captain-project-main` (CAPTAIN 0.1.15,
`captain/__init__.py`) and `src/BIO-captain-notebooks-main`. Neither tree is edited by this plan or by the BAT.

---

## 1. Goal and scope

### Policy question

> *With a budget of B, which planning units (sea areas) should be protected, and in what order, so that one
> stated policy objective is met as well as possible? What does that cost, and how much better is it than a
> simple rule applied with the same budget?*

The BAT wraps CAPTAIN (Conservation Area Prioritization Through Artificial INtelligence; Silvestro et al. 2022).
CAPTAIN uses a small neural-network policy. The policy is trained with reinforcement learning on simulated
biodiversity systems and then applied to real or simulated planning units.

The **budget** and the **objective** are required, first-class inputs. Every output reports what was spent, what
was left, and how far the objective was reached.

### Objectives the BAT offers (`--objective`)

| BAT objective | Meaning | How CAPTAIN supports it | Modes |
|---|---|---|---|
| `species_loss` | Minimise the number of species lost over the time horizon | Native: `rewardMode=0` (`BioDivEnv.step`, `captain/biodivsim/BioDivEnv.py:688`) with the pretrained model `full_species_monitoring_n4-2` | sim |
| `value_loss` | Minimise the loss of summed species value (for example a protected-species weight) | Native: `rewardMode=1` (`BioDivEnv.py:690`), `obsMode=4`, model `value_d4_n4-2` | sim; empirical via weights |
| `area` | Maximise protected area for the budget | Native: `rewardMode=2` (`BioDivEnv.py:695`), `obsMode=5`, model `area_d4_n4-0` | sim, empirical |
| `species_target` | Maximise the number of species that have at least `--target` (for example 10%) of their range or abundance protected | Native in empirical mode: `protect_fraction` gives `min_pop_requirement` (`EmpiricalBioDivEnv.py:69, 289`), `get_species_met_target()` (`:257`), model `full_monitor_protect_at_once_d4_n8-0` | empirical (main use) |
| `area_target` | Reach a coverage target (for example 30% of the AOI) at the lowest cost, or report the shortfall if the budget cannot reach it | BAT layer: runs the `area` policy, stops when the coverage reaches `--target` and reports `target_met` and the extra budget needed | empirical, sim |

`rewardMode=3` (phylogenetic-diversity loss) is marked "untested" upstream (`BioDivEnv.py:699`,
`geneticStrategies.py:440`), so the BAT leaves it out.

### Out of scope for v1

- Training new policies inside the default run (hours of CPU). There will be an opt-in `--train` path; see §5.4.
- Marxan as a baseline. `captain/algorithms/marxan_setup.py` needs an external Marxan binary and has a hard-coded
  developer path (`sys.path.insert(0, r"/Users/dsilvestro/...")`, line 10).
- Multi-objective trade-off fronts. You can get one by running the BAT once per objective; BAT-Policy or
  BAT-Output can merge the runs later.

---

## 2. How CAPTAIN works (source map)

### 2.1 Packages

| Area | Files | Role |
|---|---|---|
| Simulated system | `captain/biodivinit/SimulatorInit.py::init_simulated_system` (line 108) | Builds a square grid of `CellClass` objects (`biodivsim/CellClass.py`, numba-jitted) with N species. Abundances follow a truncated Weibull distribution and there is a climate gradient. The result is pickled to `<out_dir>/pickles/init_cell_<seed>_c<grid>_s<n>_….pkl`. |
| Dynamics | `biodivsim/SimGrid.py::SimGrid.step` (466) | Mortality, replacement and dispersal, driven by disturbance (`DisturbanceGenerator.py::get_disturbance`, 507, modes 0–8+) and climate (`ClimateGenerator.py::get_climate`, 120). |
| Gym environment (sim) | `biodivsim/BioDivEnv.py::BioDivEnv(gym.Env)` (189) | Actions: protect one *quadrant* (protection unit = `resolution` cells, default 5×5), observe, or do nothing. `RunMode` (148): `ORACLE` (protect one unit per step, re-observe every step), `NOUPDATEOBS`, `PROTECTATONCE` (observe for `start_protecting` steps, then spend the whole budget in one step). |
| Env factory (sim) | `algorithms/env_setup.py::simulate_biodiv_env` (102), `buildEnv` (77), namedtuple `EnvInput` | Wires a pickled system to a `BioDivEnv`. |
| Empirical system | `biodivsim/EmpiricalGrid.py::EmpiricalGrid.initGrid` (46) | Reads Marxan-style `puvsp` (`species,pu,amount`) into a species × PU × 1 array. It caches `hist.npy`, `pu_id.npy` and `sp_id.npy` for fast reloads. Static system: there are no dynamics. |
| Empirical environment | `biodivsim/EmpiricalBioDivEnv.py::BioDivEnvEmpirical` (35) | One action = protect one PU at `cost_pu[pu]`. It stops when the budget is below the cheapest PU (`stop_at_end_budget`), when all species meet the target (`stop_at_target_met`), or after `iterations` steps (`step`, 159–240). It keeps `protection_sequence`, which is the **order** in which units are protected. |
| Env factory (empirical) | `algorithms/empirical_env_setup.py::build_empirical_env` (25) | Reads `pu.csv` (`id,cost`) and rescales costs to a mean of 1. It sets the budget to `budget × min(cost) × n_PUs` and derives a *disturbance* from cost (`max_disturbance × cost / max(cost)`). That disturbance is used to subsample species presences at random in each replicate (`EmpiricalGrid.subsample_sp_h`, 196). |
| Policy | `agents/policy.py::PolicyNN` (7), `get_NN_model_prm` (159) | A numpy-only network with weights shared across units. Each unit's feature vector goes through a ReLU layer, an optional second layer and a scalar output. A softmax over units gives selection probabilities, and units already protected get probability 0 (`probs`, 66–153). |
| Features | `agents/state_monitor.py::get_feature_indx` (230), `extract_features` (306) | Per-unit features for each `obsMode`: 1 full species monitoring (Δpop, non-protected species, non-protected rare species, cost, protected), 2 citizen science, 3 one-time, 4 value, 5 area/cost, 6 `return_deltaVC_sp` (non-protected species / cost: **a greedy cost-effectiveness rule that is already built in**), 7 `return_deltaVC_val`. |
| Training | `algorithms/geneticStrategies.py::train_model` (428) → `runBatchGeneticStrategyRichPolicy` (111) | **Evolution strategies**, not gradient-based deep RL. Each epoch perturbs the weights with Gaussian noise, runs a batch of episodes on simulated pickles and updates `θ += α/(nσ) Σ (R_i − R̄) ε_i` (`computeEvolutionaryUpdate`, 80). The output is a tab-separated `.log` with one row per epoch and `coeff_*` columns. |
| Applying a policy (sim) | `algorithms/runOptimizedPolicy.py::run_policy` (1013) → `runOptimPolicy` (698) | Loads a trained `.log` (`_run_policy_init`, 928; it reads the header and the last or best epoch). `trained_model=None` gives a **random policy**. It writes a per-simulation `.log` and a `_steps.log` (`_write_epoch_data`, 323: protected cells, budget left, extant species/value/PD, species loss, value loss %, PD loss %). |
| Applying a policy (empirical) | `algorithms/runPolicyEmpirical.py::run_policy_empirical` (126), `load_policy_empirical` (`empirical_env_setup.py:105`) | Copies the environment once per replicate (seed + rep), runs `EvolutionPredictEmpirical` (27) in a `ProcessPoolExecutor` and pickles each final environment. `deterministic_policy=1` uses argmax and `update_features=k` recomputes features every k steps. |
| Plots | `plot/plot_env.py::plot_env_state` (473), `plot_biodiv_env` (104) | Multi-page PDFs (richness, density, phylogeny, disturbance and climate maps). |

### 2.2 Budget and cost

- **Sim:** `budget < 1` is a fraction of `PROTECT_COST (0.2) × n_cells` (`BioDivEnv.py:276-281`). A unit costs
  `baseline (0.2 × cells per unit) + 0.4 × Σ disturbance in the unit` (`getProtectCostQuadrant`, 522). Disturbed,
  economically used areas therefore cost more.
- **Empirical:** the costs come from `pu.csv`. Zeros are replaced by 1% of the cheapest non-zero cost, and the
  costs are rescaled to a mean of 1. A relative budget is `budget × min(cost) × n_PUs`
  (`empirical_env_setup.py:66-80`, `EmpiricalBioDivEnv.set_budget`, 272).
- The two modes **define the budget differently**, and both use rescaled cost units. The BAT will accept
  `--budget` either as an absolute amount in the units of the cost layer or as a share
  (`--budget-mode fraction_of_total_cost`). It converts this to CAPTAIN's internal units itself and reports both
  numbers.

### 2.3 Pretrained models

The upstream trees contain **no model files**. The notebooks download `trained_models.zip` from Zenodo record
5643665 (`Policy_implementation.ipynb`, `Analysis_empirical_data.ipynb`). The models the notebooks use:

| File | n_nodes | obsMode / observePolicy / rewardMode | BAT objective |
|---|---|---|---|
| `full_species_monitoring_n4-2.log` | [4,2] | 1 / 1 / 0 | `species_loss` (sim) |
| `citizen_science_d4_n4-2.log` | [4,2] | 2 / 1 / 0 | `species_loss` with cheap monitoring (optional) |
| `full_monitor_protect_at_once_d4_n8-0.log` | [8,0] | 1 / 2 / 0 | `species_target` (empirical default) |
| `value_d4_n4-2.log` | [4,2]* | 4 / 1 / 1 | `value_loss` |
| `area_d4_n4-0.log` | [4,0] | 5 / 1 / 2 | `area`, `area_target` |

\* The notebook passes `n_nodes=[8,0]` with `value_d4_n4-2.log` (`Policy_implementation.ipynb`). That looks like
a mistake in the notebook. The BAT will read the architecture from the model registry (§5.2) and check it against
the number of `coeff_*` columns, instead of trusting a flag.

Because the weights are shared across units, a policy trained on 50×50 simulated grids can be applied to any
number of planning units. This is what makes the empirical mode possible.

### 2.4 Notebook workflows

1. `Biodiversity_simulation.ipynb`: `init_simulated_system` → `simulate_biodiv_env` → `env.step()` loop →
   `plot_env_state`. The paper's datasets are 100 systems of 50×50 cells, 500 species and capacity 1000
   (Zenodo `data_dependencies.zip`).
2. `Policy_optimization.ipynb`: `train_model(budget=0.11, steps=25, epochs=10, …)` for each monitoring
   strategy and objective. It needs the simulated pickles in `wd`.
3. `Policy_implementation.ipynb`: `run_policy(simulations=5, budget=0.11, steps=20, trained_model=…)` with a
   random policy and with each trained policy.
4. `Analysis_empirical_data.ipynb`: `build_empirical_env(puvsp.csv, pu.csv, Planning_Units.csv)` →
   `run_policy_empirical(budget=0.1, protection_target=0.1, replicates=6)`. The data are about 1,500 species in
   about 22,000 PUs (Carrasco et al. 2020, Madagascar).
   **The notebook's `summarize_policy_empirical`, `FractionConservationTarget`, `RangeConservationTarget` and the
   `conservation_target=` argument exist only on the upstream *dev* branch, not in the vendored 0.1.15**
   (checked with grep). The BAT will compute the per-PU selection frequency ("Priority") itself, from
   `protection_matrix` and `protection_sequence` across replicates.

### 2.5 Upstream quirks to work around (without editing `BIO-*`)

- `np.int` (`geneticStrategies.py:171`, `runOptimizedPolicy.py:534`, `StateInitializer.py:39,75`) breaks with
  numpy ≥ 1.24. Pin numpy 1.21.x, which the upstream `pyproject.toml` requires anyway (`numpy ~= 1.21.0`).
- `gym ~= 0.21.0` is only used for the `gym.Env` base class and `spaces`. gym 0.21's `setup.py` is known not to
  build with recent setuptools and pip, so pin the build tooling (§5.3).
- In `run_policy_empirical`, `if rep == 1:` (line 197) is probably meant as `replicates == 1`. The BAT always
  treats the return values as lists.
- The empirical environment prints progress to stdout. The BAT must keep stdout clean (logs go to stderr) and
  redirect CAPTAIN's prints (`contextlib.redirect_stdout` → stderr).
- `EmpiricalGrid.length = sqrt(n_PUs)` assumes a square grid (`EmpiricalGrid.py:69`). Check that feature
  extraction with `flattened=True` works for non-square PU sets. The notebook dataset is not square, so it
  probably does. This needs a unit test.
- `build_empirical_env` ignores a PU `status` column (already protected). `BioDivEnvEmpirical` has a
  `starting_protection_matrix` argument (line 43), but `initGrid` sets `_protection_matrix` only when it is
  `None`. The BAT will build `EmpiricalGrid(protection_matrix=…)` itself to lock in existing MPAs. Verify this in
  M2.

---

## 3. Proposed BAT interface

Main script: `captain_planning.py`. Env prefix: `CAPTAIN_`. Precedence: **CLI > env > default**. Booleans accept
`true/false/1/0/yes/no/on/off`. An env-only run must work (Argo/NaaVRE).

### 3.1 Parameters

| Name | CLI flag | Env var | Type | Default | Allowed | Description |
|---|---|---|---|---|---|---|
| mode | `--mode` | `CAPTAIN_MODE` | str | `simulated` | `simulated`, `empirical` | Input type |
| objective | `--objective` | `CAPTAIN_OBJECTIVE` | str | `species_loss` (sim) / `species_target` (emp) | see §1 | Policy objective |
| budget | `--budget` | `CAPTAIN_BUDGET` | float > 0 | `0.11` | | Budget amount, interpreted by `--budget-mode` |
| budget mode | `--budget-mode` | `CAPTAIN_BUDGET_MODE` | str | `fraction` | `fraction`, `absolute` | `fraction` = share of the cost of protecting every unit; `absolute` = amount in cost-layer units |
| target | `--target` | `CAPTAIN_TARGET` | float 0–1 | `0.1` (species_target), `0.3` (area_target) | | Share of each species' range (species_target) or of the AOI area (area_target) |
| AOI | `--aoi` | `CAPTAIN_AOI` | bbox / GeoJSON path / name | none (sim), required (emp) | `minx,miny,maxx,maxy` EPSG:4326, `*.geojson`, `europe`, `northsea` | Clips the planning-unit grid. **Use the glued form for negative values: `--aoi=-4,51,9,61`** |
| PU size | `--pu-size` | `CAPTAIN_PU_SIZE` | float (deg) | `0.1` | > 0 | Planning-unit grid cell size when PUs are built from rasters |
| PU file | `--planning-units` | `CAPTAIN_PLANNING_UNITS` | path | none | CSV/GeoJSON | Ready-made PUs (`id, lon, lat[, geometry]`); this skips the grid builder |
| species input | `--species-input` | `CAPTAIN_SPECIES_INPUT` | path | none | dir of BAT-SDM_MPAEU outputs, or Marxan `puvsp.csv` | Species × PU amounts |
| species list | `--species-list` | `CAPTAIN_SPECIES_LIST` | path | bundled `data/eu_protected_marine_species.csv` | | Filters/weights species by AphiaID (protected only) |
| amount | `--amount` | `CAPTAIN_AMOUNT` | str | `suitability` | `suitability`, `binary`, `area` | How a raster becomes a `puvsp` amount |
| cost | `--cost` | `CAPTAIN_COST` | path / `area` / `uniform` | `area` | raster (COG), CSV `id,cost` | Cost per PU. `area` = PU sea area (km²) |
| locked in | `--locked-in` | `CAPTAIN_LOCKED_IN` | path | none | GeoJSON (for example BAT-Policy `aoi/*.geojson`) | Units overlapping these polygons by at least `--lock-overlap` count as already protected and cost nothing |
| lock overlap | `--lock-overlap` | `CAPTAIN_LOCK_OVERLAP` | float | `0.5` | 0–1 | |
| time steps | `--time-steps` | `CAPTAIN_TIME_STEPS` | int | `20` | ≥ 1 | Sim horizon. Empirical: maximum steps when `--stop` is `steps` |
| start protecting | `--start-protecting` | `CAPTAIN_START_PROTECTING` | int | `3` | ≥ 0 | Monitoring steps before the first protection |
| protection schedule | `--schedule` | `CAPTAIN_SCHEDULE` | str | `dynamic` | `dynamic`, `at_once` | `observePolicy` 1 (one unit per step) or 2 (whole budget at once) |
| stop rule | `--stop` | `CAPTAIN_STOP` | str | `budget` | `budget`, `target`, `steps` | Empirical stopping (`set_stopping_mode`) |
| model | `--model` | `CAPTAIN_MODEL` | str / path | `auto` | registry key, `random`, path to `.log` | `auto` picks the model registered for the objective; `random` = CAPTAIN random policy |
| model dir | `--model-dir` | `CAPTAIN_MODEL_DIR` | path | `/app/data/models` | | Where the pretrained `.log` files live |
| deterministic | `--deterministic` | `CAPTAIN_DETERMINISTIC` | bool | `true` | | Argmax policy instead of sampling |
| replicates | `--replicates` | `CAPTAIN_REPLICATES` | int | `10` | ≥ 1 | Sim: simulations. Empirical: replicates with resampled presences |
| baselines | `--baselines` | `CAPTAIN_BASELINES` | list | `random,greedy` | `none`, `random`, `greedy`, `greedy_complementarity` | Comparison policies at the same budget (§6) |
| seed | `--seed` | `CAPTAIN_SEED` | int | `1234` | ≥ 1 (0 is refused, because CAPTAIN treats 0 as "random") | Master seed |
| sim species / grid | `--sim-species`, `--sim-grid`, `--sim-capacity` | `CAPTAIN_SIM_*` | int | `50`, `30`, `100` | grid divisible by `--sim-resolution` | Small simulated system |
| sim resolution | `--sim-resolution` | `CAPTAIN_SIM_RESOLUTION` | int | `5` | | Cells per protection-unit side |
| disturbance / climate | `--disturbance-mode`, `--climate-mode` | `CAPTAIN_DISTURBANCE_MODE`, `CAPTAIN_CLIMATE_MODE` | int | `4`, `3` | as upstream | Sim drivers |
| workers | `--workers` | `CAPTAIN_WORKERS` | int | `1` | ≥ 1 | Upstream `max_workers`. 1 keeps runs deterministic and simple |
| output dir | `--output-dir` | `CAPTAIN_OUTPUT_DIR` | path | `/output` | | |
| quicklook | `--quicklook` | `CAPTAIN_QUICKLOOK` | bool | `true` | | PNG maps |
| train | `--train` | `CAPTAIN_TRAIN` | bool | `false` | | Opt-in short ES training run that writes a new `.log` (§5.4) |

Invalid combinations exit with 2, for example `--objective species_loss --mode empirical` (there are no dynamics
in empirical mode), or a negative bbox not given in glued form so that argparse fails.

### 3.2 Exit codes (repo convention)

| Code | Meaning |
|---|---|
| 0 | Run completed. This **includes** "target not reached with this budget"; see `objective.target_met` |
| 1 | Unexpected error (CAPTAIN exception, I/O) |
| 2 | Invalid input: bad flag/env value, budget ≤ 0, budget below the cheapest unit, AOI outside the data, model architecture mismatch |
| 3 | Not found: model file, species input, cost layer, AOI name, no species or PUs left after clipping |

### 3.3 Outputs (`--output-dir`)

| File | Content |
|---|---|
| `summary.json` | Stable schema below |
| `summary.csv` | `summary.json` flattened to one row per policy (`captain`, `random`, `greedy`, …) |
| `selected_units.csv` | `pu_id, lon, lat, selected (0/1), rank (protection order, from protection_sequence), step (sim: time step protected), cost, selection_frequency (share of replicates), locked_in` for the CAPTAIN policy |
| `selected_units.geojson` | The same rows as polygons (empirical) |
| `priority_cog.tif` | Empirical: selection frequency 0–100 per PU cell (uint8, 255 nodata), EPSG:4326 |
| `species_outcomes.csv` | Per species (AphiaID when empirical): total amount, protected amount and share, `target_met`, plus `extant_end` in sim mode |
| `policy_comparison.csv` | One row per policy × replicate: cost spent, budget left, units, area protected, species meeting target, species lost, value lost |
| `trajectory.csv` | Sim: per step and replicate: protected cells, budget left, extant species, value, PD (from CAPTAIN `_steps.log`) |
| `inputs/` | `puvsp.csv`, `pu.csv`, `planning_units.csv` as given to CAPTAIN (reproducibility; can be re-run with `--species-input inputs/puvsp.csv`) |
| `quicklook.png` | Map of priority / selected units over locked-in areas, and a bar chart comparing policies |
| `captain_raw/` | Optional (`--keep-raw`): upstream pickles and logs |

### 3.4 `summary.json` schema (v1, keys stable)

```json
{
  "tool": "bmd-bat-captain", "version": "1.0.0", "schema_version": 1,
  "run": {"started_utc": "...", "runtime_s": 0.0, "seed": 1234, "workers": 1,
          "captain_version": "0.1.15", "python": "3.10.x", "numpy": "1.21.6"},
  "parameters": {"mode": "empirical", "objective": "species_target", "budget": 0.1,
                 "budget_mode": "fraction", "target": 0.1, "aoi": "-4,51,9,61", "pu_size": 0.1,
                 "schedule": "at_once", "stop": "budget", "model": "full_monitor_protect_at_once_d4_n8-0",
                 "deterministic": true, "replicates": 10, "baselines": ["random", "greedy"], "...": "..."},
  "inputs": {"n_planning_units": 0, "n_species": 0, "n_locked_in": 0, "total_cost": 0.0,
             "species_source": "BAT-SDM_MPAEU outputs", "cost_source": "area",
             "sources": [{"name": "...", "url_or_path": "...", "licence": "..."}]},
  "budget": {"requested": 0.1, "absolute": 0.0, "captain_internal": 0.0, "unit": "km2 | cost units"},
  "model": {"key": "...", "file": "...", "sha256": "...", "n_nodes": [8, 0], "obs_mode": 1,
            "observe_policy": 2, "reward_mode": 0, "source": "Zenodo 10.5281/zenodo.5643665"},
  "results": {
    "captain":  {"cost_spent": 0.0, "budget_left": 0.0, "budget_used_fraction": 0.0,
                 "units_protected": 0, "area_protected_km2": 0.0, "area_protected_fraction": 0.0,
                 "species_target_met": 0, "species_target_met_fraction": 0.0,
                 "species_lost": null, "value_lost_fraction": null,
                 "replicate_sd": {"...": 0.0}},
    "random":   {"...": "same keys"},
    "greedy":   {"...": "same keys"}
  },
  "objective": {"name": "species_target", "metric": "species_target_met", "direction": "max",
                "captain_value": 0.0, "best_baseline": "greedy", "best_baseline_value": 0.0,
                "improvement_vs_best_baseline": 0.0, "target": 0.1, "target_met": true,
                "extra_budget_needed": null},
  "warnings": [],
  "licence": {"captain": "CC BY-NC-ND 4.0", "models": "see data/models/SOURCE.md", "outputs": "..."},
  "citation": ["Silvestro et al. 2022 ..."]
}
```

Metrics that do not apply in a mode are `null`, not left out. New keys may be added; keys are never renamed or
removed without a `schema_version` bump.

---

## 4. Inputs

### 4.1 Simulated mode (M1, first)

- The BAT calls `cn.init_simulated_system(seed, grid_size, n_species, cell_capacity, out_dir=<tmp>)` and
  `cn.simulate_biodiv_env(...)`, or upstream `run_policy(wd=<tmp>/pickles, ...)` with `random_sim=0` for
  replicable simulations.
- The default system is small (30×30 cells, 50 species, capacity 100, 5×5 units, so 36 units) and runs in
  seconds. The paper-sized system (50×50, 500 species, capacity 1000) is offered as `--sim-preset paper`.
- `data/sim_fixture/` bundles a tiny pickle (for example 10×10, 10 species) so the offline tests do not depend on
  the numba initialisation path being reproducible across platforms.

### 4.2 Empirical mode (M2)

The empirical mode turns other BATs' outputs into CAPTAIN's Marxan-style inputs (`puvsp`, `pu`,
`Planning_Units`). Each step can also take a user file instead.

| CAPTAIN input | Built from | Notes |
|---|---|---|
| Planning units | Regular `--pu-size` grid over `--aoi` (bbox or GeoJSON), sea cells only, **or** `--planning-units` | Sea mask = cells with at least one valid SDM value. The area per PU is computed on the sphere (EPSG:3035 or an equal-area formula) |
| `puvsp` (species, pu, amount) | **BAT-SDM_MPAEU** `suitability_cog.tif` / `binary_cog.tif` per species (one output directory per AphiaID, as produced by `BAT-Policy/run_sdm_batch.py` under `pilot_runs/sdm/`), aggregated to PUs (mean suitability, or suitable area) | Species id = **WoRMS AphiaID**. The scenario can be chosen (current by default; an SSP layer turns this into "protect future habitat") |
| Species filter and weights | **BAT-LIST-Species_Habitats** `eu_protected_marine_species.csv` (bundled copy, kept in sync with the `bundled-data-sync` skill) | Keeps protected species only. Optional weights per instrument (for example HD Annex II = 2) become `list_species_values` for `value_loss` |
| Locked-in units | **BAT-Policy** `aoi/<site>.geojson` (Natura 2000 from EMODnet) or any MPA GeoJSON | Existing sites start protected and cost nothing. The question becomes "where to extend the network" |
| Cost (`pu.csv`) | `area` (default: km², so the budget is an area cap), `uniform`, a user cost COG (for example fishing effort or opportunity cost) aggregated by sum per PU, or a CSV `id,cost` | The cost source and its licence go into `summary.json`. A fishing-effort layer from a public source is an open question (§8) |
| Ready-made Marxan files | `--species-input puvsp.csv --cost pu.csv --planning-units Planning_Units.csv` | Same format as the CAPTAIN notebook, so the Carrasco et al. dataset from Zenodo can be used as an integration test |

Input preparation is pure Python (rasterio and shapely) in `captain_inputs.py`, and it writes `inputs/` before
CAPTAIN runs. That way, a user can inspect the inputs and re-run CAPTAIN on them without the raster step.

The BAT itself does **not** call online services in v1. All inputs are local files: outputs of other BATs, or
files supplied by the user. Then `--network none` is enough for every run except fetching the models (§5.2).

---

## 5. Architecture

### 5.1 Files

```
src/BAT-CAPTAIN/
  PLAN.md                    this file
  captain_planning.py        main CLI: settings block, argument/env parsing, mode dispatch, CAPTAIN calls,
                             result extraction, summary.json/csv, quicklook (~600-800 lines)
  captain_inputs.py          AOI → PU grid, SDM COGs → puvsp, cost layer → pu, locked-in overlay (~300 lines)
  captain_baselines.py       random, greedy cost-effectiveness, greedy complementarity, run against the
                             same environment/budget (~150 lines)
  fetch_models.py            downloads trained_models.zip from Zenodo, checks sha256, unpacks into data/models
  data/
    models/                  pretrained .log files + models.json registry + SOURCE.md (if the licence allows)
    eu_protected_marine_species.csv   bundled copy (bundled-data-sync)
    sim_fixture/             tiny pickled simulated system for offline tests
    sample_empirical/        tiny puvsp/pu/PU CSVs + 2-3 tiny SDM COGs for offline tests, SOURCE.md
  tests/  test_unit.py  test_integration.py  validate_outputs.py
  Dockerfile  requirements.txt  .dockerignore  pytest.ini  run_validation.sh
  README.md  REPORT.md  VALIDATION.md  DESCRIPTION.md
```

The **settings block** at the top of `captain_planning.py` holds the defaults (budget 0.11, target 0.1, seed 1234,
PU size, sim preset), output file names, the objective → (obsMode, observePolicy, rewardMode, model key) table,
the Zenodo URL and sha256, and the env prefix.

### 5.2 Installing CAPTAIN and the models

- **CAPTAIN code:** `pip install captain-project==0.1.15` from PyPI, pinned with `--require-hashes`, unmodified.
  If PyPI does not have exactly 0.1.15 (to verify in M0), install from the upstream GitHub tag or commit, or `COPY`
  an unmodified copy of `src/BIO-captain-project-main/captain` into the image with its `LICENSE.md`. That last
  option needs a build context at the repo root, or a copy step in `run_validation.sh`. Under **CC BY-NC-ND** the
  code must not be modified and redistributed (§8), so compatibility fixes go **in our wrapper** (pinned
  dependencies, stdout redirection, our own result extraction), never in the CAPTAIN sources.
- **Models:** `fetch_models.py` downloads Zenodo 5643665 `trained_models.zip`, checks its sha256 and keeps only the
  five `.log` files we use. `data/models/models.json` maps each key to its file, `n_nodes`, `obsMode`,
  `observePolicy`, `rewardMode` and sha256. At startup the BAT checks the number of `coeff_*` columns against
  `get_NN_model_prm` and exits with 2 on a mismatch.
  Whether the `.log` files are committed and baked into the image depends on the Zenodo record's licence (open
  question). If they cannot be redistributed, the image is built without them, and `--model-dir` points to a
  mounted folder that `fetch_models.py` filled.

### 5.3 Dockerfile

- Base: `python:3.10-slim-bookworm`, pinned by digest. Python 3.10 is the newest version for which numba 0.55,
  numpy 1.21, pandas 1.3.5 and scipy 1.7.3 all have wheels.
- CPU only. **No TensorFlow or PyTorch:** CAPTAIN's network and its ES training are plain numpy
  (`agents/policy.py`, `geneticStrategies.py`). The heavy dependencies are numba/llvmlite, matplotlib and
  seaborn, plus rasterio (GDAL wheels) for the empirical inputs.
- `requirements.txt` (exact pins, to be resolved and frozen in M0): `numpy==1.21.6`, `numba==0.55.2`,
  `llvmlite==0.38.1`, `pandas==1.3.5`, `scipy==1.7.3`, `matplotlib==3.5.3`, `seaborn==0.11.2`,
  `dendropy==4.5.2`, `baltic==0.1.6`, `gym==0.21.0`, `captain-project==0.1.15`, `rasterio==1.3.x`,
  `shapely==2.0.x`, `pyproj==3.5.x`, `pytest`.
- gym 0.21 workaround: install with `pip<24.1`, `setuptools<66` and `wheel<0.40` in a separate earlier layer
  (gym 0.21's metadata is rejected by newer tooling). If that fails, fall back to an installed stub of the two
  `gym` symbols CAPTAIN uses. That stub would be our own package, not a change to CAPTAIN.
- `ENV NUMBA_CACHE_DIR=/tmp/numba`, `MPLBACKEND=Agg`, `PYTHONHASHSEED=0`. Non-root uid 1000. OCI labels including
  `org.opencontainers.image.licenses` naming CC-BY-NC-ND-4.0 for the CAPTAIN layer. `ENTRYPOINT ["python",
  "/app/captain_planning.py"]`. Image `bmd-bat-captain:1.0.0`, run with `--rm --name bmd-bat-captain`.
- Expected size: about 600–800 MB (numba, GDAL and matplotlib). Record it in VALIDATION.md.

### 5.4 Optional training (`--train`)

This wraps `cn.train_model(...)` on simulated pickles made by the BAT, with small epochs and batch size, and
writes `trained_<objective>.log` plus `models.json` metadata. Use it for objectives or budgets that no pretrained
model covers. It is documented as slow and not part of the default validation, apart from a 2-epoch smoke test.

---

## 6. Baselines and comparison

All policies run on **the same environment copy, budget, costs, locked-in units and replicate seeds**. Each
baseline uses the same stopping rule (spend until the cheapest affordable unit no longer fits).

| Policy | Implementation |
|---|---|
| `captain` | Pretrained `PolicyNN` via `run_policy` (sim) or `run_policy_empirical` (empirical) |
| `random` | Sim: upstream `run_policy(trained_model=None)`. Empirical: uniform choice among affordable unprotected PUs (`captain_baselines.py`) |
| `greedy` (cost-effectiveness) | Choose the unprotected affordable PU with the highest `objective gain / cost`. Gain = non-protected species (species objectives; the same quantity as upstream feature `return_deltaVC_sp`, `state_monitor.py:258`), species value (`value_loss`), or area (`area`/`area_target`, which reduces to cheapest-per-km²). Static scores |
| `greedy_complementarity` | Like greedy, but recomputes the gain after each pick, counting only species that have not yet met their target (Marxan-like heuristic, deterministic) |

Reported: the objective metric per policy (mean ± SD over replicates), cost spent, and CAPTAIN's improvement
over the best baseline (`objective.improvement_vs_best_baseline`). `policy_comparison.csv` holds the
per-replicate rows, and `validate_outputs.py` recomputes the comparison from them.

The honest expectation is that greedy complementarity is strong in the static empirical case. The BAT reports
whatever comes out and never claims that CAPTAIN wins.

---

## 7. Tests and validation

### 7.1 Offline unit tests (`tests/test_unit.py`, `--network none`)

- Parameter precedence (CLI > env > default), boolean parsing, glued negative bbox, error exit codes 2 and 3.
- Budget conversion: fraction ↔ absolute ↔ CAPTAIN-internal for both modes, against hand calculations.
- Input builder: synthetic 4×4 COGs for 3 species → expected `puvsp`; area cost; locked-in overlap at the
  threshold; AOI clip; non-square PU set works through `build_empirical_env` (§2.5).
- Model registry: architecture check fails on a deliberately mismatched `n_nodes`.
- Deterministic sim scenario: fixture pickle, seed 1234, `--workers 1`, `--deterministic`. Two runs give an
  identical `selected_units.csv` and `summary.json` results (excluding timestamps).
- Greedy baselines on a hand-made 6-PU / 4-species case with a known optimal selection.
- Budget is never exceeded; locked-in units are never charged; `target_met` is consistent with
  `species_outcomes.csv`.
- If the model files cannot be bundled, the tests use a tiny synthetic `.log` with the right header and `coeff_*`
  columns. This checks the plumbing, not the policy quality.

### 7.2 Integration tests (`tests/test_integration.py`, opt-in with `CAPTAIN_RUN_INTEGRATION=1`)

- `fetch_models.py` downloads the Zenodo zip and the sha256 matches.
- The notebook empirical example (Carrasco et al. dataset from Zenodo) runs with `budget=0.1, target=0.1,
  replicates=2`, and the selection frequencies are in [0,1].
- Optional: paper-sized simulated system, 5 simulations, compared with the notebook's reported behaviour
  (CAPTAIN loses fewer species than random).

### 7.3 `tests/validate_outputs.py` (independent checker, PASS/FAIL lines)

It recomputes from `selected_units.csv` + `inputs/`: cost spent = Σ cost of selected units ≤ budget; area
protected; species protected share and `target_met` per species from `puvsp`; the policy comparison table; the
`summary.json` keys against the schema. It uses pandas/numpy only and does not import CAPTAIN.

### 7.4 `run_validation.sh` (Git Bash, repo template)

`set -u`, `cd "$(dirname "$0")"`, `HERE="$(pwd -W 2>/dev/null || pwd)"`, `export MSYS_NO_PATHCONV=1`, output
folder argument (default `validation_runs`, wiped first). Then:

1. Build `bmd-bat-captain:1.0.0` (no stale image).
2. pytest offline (`--network none`), then online when `CAPTAIN_RUN_INTEGRATION=1`.
3. Real runs, all `--network none`:
   - (a) sim `species_loss`, default system, 10 replicates
   - (b) sim `area`
   - (c) empirical `species_target` on `data/sample_empirical`
   - (d) empirical `area_target --target 0.3`
   - (e) empirical with BAT-Policy pilot SDM outputs for the North Sea `--aoi=-4,51,9,61` and Doggersbank
     locked in, if `../BAT-Policy/pilot_runs/sdm` exists
   - (f) env-only run
4. Error cases: budget 0 → 2, unknown objective → 2, missing model → 3, AOI with no PUs → 3.
5. `validate_outputs.py` on every run directory.
6. Leftover containers: 0.

Everything is `tee`d into `$OUT/commands_and_results.txt`.

### 7.5 `VALIDATION.md` outline

Date, host, Docker version, image + size, commit; result line (tests passed, runs, PASS/FAIL counts, error cases);
1. inputs (fixture, sample, pilot SDM subset with species count); 2. per-run table (mode, objective, budget,
units, cost spent, objective value for CAPTAIN / random / greedy / greedy_complementarity, runtime);
3. reproducibility check (two identical runs); 4. independent checks; 5. error cases; 6. known warnings. Only
results that were actually run go in.

---

## 8. Milestones, open questions and risks

### Milestones

| M | Deliverable | Done when |
|---|---|---|
| M0 | Dependency spike | The image builds with the pins in §5.3. `import captain` works. The notebook `run_policy(trained_model=None)` runs on a tiny simulated system in the container. The PyPI 0.1.15 vs vendored tree diff, the Zenodo licences and the model file names are checked and recorded in REPORT.md |
| M1 | Simulated mode | `captain_planning.py --mode simulated` for `species_loss`, `value_loss`, `area`. Random baseline, outputs, summary schema, unit tests, deterministic check |
| M2 | Empirical mode | `captain_inputs.py` (PU grid, SDM → puvsp, cost, locked-in), `species_target` and `area_target`, priority COG, greedy baselines, sample data, `validate_outputs.py` |
| M3 | Validation and docs | `run_validation.sh`, VALIDATION.md from real output, README (parameter table, outputs, licences, citations), REPORT.md, DESCRIPTION.md, `captain-run` skill, `bat-validate` row, root README rows, bundled-data-sync entry |
| M4 (optional) | Integration | Natura 2000 extension scenario in BAT-Policy (`policy_aggregator.py` section "where to extend protection"), Argo manifest (argo-manifest skill), BAT-Output dashboard panel |

### Open questions for the user

1. **Licence (blocking for distribution):** CAPTAIN is **CC BY-NC-ND 4.0** (`LICENSE.md`, `pyproject.toml`). BMD
   use is presumably non-commercial, but "NoDerivatives" forbids sharing *modified* CAPTAIN code. Is installing
   the unmodified package inside a public BMD image and calling it from a wrapper acceptable to the project? Or
   should we contact the CAPTAIN team (address in the upstream README)? This also affects whether a public image
   may be pushed to a registry.
2. **Pretrained models:** what is the licence of Zenodo record 5643665, and may the `.log` files be committed and
   baked into the image?
3. **Default objective for the BMD policy use case:** `species_target` (protected species with a 10%/30% range
   target) or `area_target` (the 30x30 coverage question)? Which `--target` values matter for policy (10%, 30%)?
4. **Cost layer:** is area-as-cost good enough for v1? Or is there a preferred public opportunity-cost layer, for
   example fishing effort, that a sibling BAT should provide?
5. **Planning-unit size:** 0.1° (about 7×11 km in the North Sea) fits the SDM resolution (0.05°). Is that the
   right size for policy?
6. **Future scenarios:** should the empirical mode prioritise on SSP-projected suitability (climate-smart
   planning), or on current suitability only in v1?
7. **Training:** is the opt-in `--train` path wanted at all, given the runtime and that the pretrained models are
   trained on simulated terrestrial-like systems?

### Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Licence (NC-ND) prevents redistribution or adaptation | Blocks a public image or Argo deployment | Resolve Q1 before M3. Keep CAPTAIN unmodified. Keep everything BAT-specific in our files |
| Old pinned stack (numpy 1.21, numba 0.55, gym 0.21, Python 3.10) | Build failures, security scanner warnings, no updates | M0 spike first. Pin build tooling. Offer a gym stub fallback. Document as a limitation |
| Domain mismatch: pretrained on simulated terrestrial-style systems with disturbance/climate dynamics, applied to static marine SDM layers | Policy may not beat simple heuristics | Always report the baselines. State this caveat in the README and in the brief. Optional `--train` on marine-like simulations later |
| Upstream randomness (np.random global seeding, ProcessPoolExecutor, `seed=0` means random) | Non-reproducible results | `--workers 1` default, seed ≥ 1 enforced, each replicate seeded explicitly, reproducibility test in validation |
| Runtime for large AOIs (`update_features` recomputes features for all PUs; deep copies per step in `get_obsFeatures`) | Slow empirical runs (the notebook's 22k PUs × 1.5k species is minutes to hours) | Default PU size 0.1°, `--update-features` exposed, timing recorded in VALIDATION.md, warn above N PUs |
| Dev-branch features (conservation targets, summaries) not in 0.1.15 | The notebook API does not match the code | Implemented in our wrapper. Note the version gap in REPORT.md |
| Budget semantics differ between modes and use rescaled units | Misleading numbers | The BAT reports absolute, fraction and internal budget. Unit tests on the conversion |
| Upstream prints to stdout | Breaks machine-readable output and Argo logs | Redirect to stderr |

---

## 9. References

- Silvestro D, Goria S, Sterner T, Antonelli A (2022). Improving biodiversity protection through artificial
  intelligence. *Nature Sustainability* 5, 415–424. https://doi.org/10.1038/s41893-022-00851-6
- CAPTAIN data, scripts and trained models: Zenodo record 5643665, https://zenodo.org/record/5643665
- CAPTAIN code: https://github.com/captain-project/captain-project (vendored here as
  `src/BIO-captain-project-main`, v0.1.15); notebooks: https://github.com/captain-project/notebooks
  (`src/BIO-captain-notebooks-main`).
- Carrasco J, Price V, Tulloch V, Mills M (2020). Selecting priority areas for the conservation of endemic trees
  species and their ecosystems in Madagascar considering both conservation value and vulnerability to human
  pressure. *Biodiversity and Conservation* 29, 1841–1854. https://doi.org/10.1007/s10531-020-01947-1 (to verify
  in M0).
