# BAT-CAPTAIN — budget-limited conservation prioritisation with CAPTAIN (Python, Docker)

**Policy question:** *with a budget B, which planning units should be protected, and in what order, so that one
objective is met as well as possible, and how does that compare with simple rules at the same budget?*

`captain_planning.py` applies the pretrained policies of **CAPTAIN** (Conservation Area Prioritization Through
Artificial INtelligence; Silvestro et al. 2022) to:

- **`--mode simulated`**: a CAPTAIN-simulated system (species, dispersal, growing anthropogenic disturbance,
  climate change). One unit is protected per time step while the budget lasts. The result is the species and
  value lost after the time horizon.
- **`--mode empirical`**: real planning units (PUs). They are built from BAT-SDM_MPAEU habitat-suitability
  rasters on a regular grid over an area of interest, or read from Marxan-style CSV files. Each PU has a cost,
  and existing protected areas (for example a Natura 2000 site from BAT-Policy) can be locked in. The result is
  how many species reach a protection target, or how much area is protected.

The **budget** and the **objective** are required inputs. Every run also runs **baselines** on the same system,
budget, costs and random seeds: `random`, `greedy` (objective gain per unit cost) and, in empirical mode,
`greedy_complementarity` (gain recomputed after each pick, Marxan-like). The comparison is part of every result.

![captain_planning.py run flow, overview](captain_planning.drawio-3.%20Overview%20(report).png)

Diagrams: [captain_planning.drawio](captain_planning.drawio), with tab *1. Run flow* (function-level data flow, [PNG](captain_planning.drawio-1.%20Run%20flow.png)) and tab *3. Overview (report)* (the simplified picture above).

Background:
- [PLAN.md](PLAN.md): design.
- [DOCS-CAPTAIN.md](DOCS-CAPTAIN.md) and its diagram: how CAPTAIN works.
- [REPORT.md](REPORT.md): what was built and why.
- [VALIDATION.md](VALIDATION.md): test results.

## Objectives

| `--objective` | Modes | Metric (direction) | CAPTAIN model (`--model auto`) |
|---|---|---|---|
| `species_loss` (sim default) | simulated | `species_lost` (min) | `full_species_monitoring` (rewardMode 0) |
| `value_loss` | simulated | `value_lost_fraction` (min) | `value_monitoring` (rewardMode 1) |
| `area` | both | `area_protected_fraction` (max) | `area_monitoring` (rewardMode 2) |
| `area_target` | both | `cost_spent` (min) to reach `--target` (default 0.3) of the area; `target_met` and `extra_budget_needed` are reported | `area_monitoring` |
| `species_target` (empirical default) | empirical | `species_target_met` (max): species with at least `--target` (default 0.1) of their total amount protected | `full_monitor_protect_at_once` |

## Parameters

Every parameter is a CLI flag and a `CAPTAIN_*` environment variable. **CLI > env > default.** Booleans accept
true/false, 1/0, yes/no and on/off. A bbox that starts with `-` must be glued to its flag: `--aoi=-4,51,9,61`.

| Name | CLI flag | Env var | Type | Default | Allowed | Description |
|---|---|---|---|---|---|---|
| mode | `--mode` | `CAPTAIN_MODE` | str | `simulated` | simulated, empirical | Input type |
| objective | `--objective` | `CAPTAIN_OBJECTIVE` | str | per mode | see above | Policy objective |
| budget | `--budget` | `CAPTAIN_BUDGET` | float | `0.11` | > 0 (≤ 1 for fraction) | Budget |
| budget mode | `--budget-mode` | `CAPTAIN_BUDGET_MODE` | str | `fraction` | fraction, absolute | `fraction` = share of the cost of protecting every unit (empirical: every unit that is not locked in; simulated: CAPTAIN's `0.2 × cells`); `absolute` = cost units |
| target | `--target` | `CAPTAIN_TARGET` | float | 0.1 / 0.3 | (0, 1] | Species share (`species_target`) or area share (`area_target`) |
| stop | `--stop` | `CAPTAIN_STOP` | str | `budget` | budget, target | Empirical: keep spending, or stop once every species meets the target |
| AOI | `--aoi` | `CAPTAIN_AOI` | str | – | europe, northsea, bbox, GeoJSON | Empirical: area of the PU grid (SDM input) or PU filter (CSV input) |
| PU size | `--pu-size` | `CAPTAIN_PU_SIZE` | float | `0.1` | > 0 | PU grid cell size in degrees (SDM input) |
| species input | `--species-input` | `CAPTAIN_SPECIES_INPUT` | path | – | folder or CSV | BAT-SDM_MPAEU output folder (`<taxonid>/<scenario>/suitability_cog.tif` + `summary.json`) or Marxan `puvsp` CSV (`species,pu,amount`) |
| planning units | `--planning-units` | `CAPTAIN_PLANNING_UNITS` | path | – | CSV | With a puvsp CSV: `id,lon,lat[,area_km2]` (also `PUID,Coord_x,Coord_y`) |
| scenario | `--scenario` | `CAPTAIN_SCENARIO` | str | `current` | current, `ssp245_dec50`, … | Which SDM layer to use |
| species list | `--species-list` | `CAPTAIN_SPECIES_LIST` | path | bundled EU protected list | CSV with `aphiaid`, or `none` | Keeps only these taxa (SDM input) |
| amount | `--amount` | `CAPTAIN_AMOUNT` | str | `suitability` | suitability, binary | SDM → amount: suitability-weighted km², or km² of suitable habitat (`binary_cog.tif`, else ≥ `--suit-threshold`) |
| suit threshold | `--suit-threshold` | `CAPTAIN_SUIT_THRESHOLD` | float | `50` | 0–100 | Only for `binary` without `binary_cog.tif` |
| cost | `--cost` | `CAPTAIN_COST` | str | `area` | area, uniform, raster, CSV | Cost per PU: km², 1, mean raster value × PU area, or `id,cost` table. Zero costs become 1 % of the cheapest non-zero cost (as CAPTAIN does) |
| locked in | `--locked-in` | `CAPTAIN_LOCKED_IN` | path | – | GeoJSON | Existing protected areas: PUs overlapping them start protected and cost nothing |
| lock overlap | `--lock-overlap` | `CAPTAIN_LOCK_OVERLAP` | float | `0.5` | (0, 1] | Share of a PU (5×5 sample points) inside the polygons |
| uncertainty | `--uncertainty` | `CAPTAIN_UNCERTAINTY` | float | `0.95` | 0–1 | Empirical: CAPTAIN's `max_disturbance`. Each replicate drops a species from a PU with probability `uncertainty × cost/max(cost) × sensitivity`. `0` uses the data as is |
| update features | `--update-features` | `CAPTAIN_UPDATE_FEATURES` | int | `10` | ≥ 1 | Empirical: recompute CAPTAIN features every n picks |
| time steps | `--time-steps` | `CAPTAIN_TIME_STEPS` | int | `20` | ≥ 1 | Simulated horizon |
| start protecting | `--start-protecting` | `CAPTAIN_START_PROTECTING` | int | `3` | < time steps | Simulated: monitoring steps before the first protection |
| model | `--model` | `CAPTAIN_MODEL` | str | `auto` | auto, registry key, `.log` path, none | Pretrained policy (`data/models/models.json`) |
| model dir | `--model-dir` | `CAPTAIN_MODEL_DIR` | path | `/app/data/models` | | |
| deterministic | `--deterministic` | `CAPTAIN_DETERMINISTIC` | bool | `true` | | Most probable unit (false: sample from the policy) |
| replicates | `--replicates` | `CAPTAIN_REPLICATES` | int | `5` | ≥ 1 | Simulated: disturbance/climate draws; empirical: presence draws |
| baselines | `--baselines` | `CAPTAIN_BASELINES` | list | `random,greedy,greedy_complementarity` | or `none` | Comparison policies (complementarity: empirical only) |
| seed | `--seed` | `CAPTAIN_SEED` | int | `1234` | ≥ 1 | Replicate r uses seed + r |
| sim file | `--sim-file` | `CAPTAIN_SIM_FILE` | path | – | `init_cell_*.pkl` | Use an existing CAPTAIN system |
| sim grid / species / capacity | `--sim-grid`, `--sim-species`, `--sim-capacity` | `CAPTAIN_SIM_*` | int | `50`, `100`, `200` | | Simulated system (CAPTAIN training systems are 50×50) |
| sim resolution | `--sim-resolution` | `CAPTAIN_SIM_RESOLUTION` | int | `5` | divides grid | Protection-unit side in cells |
| disturbance / climate mode | `--disturbance-mode`, `--climate-mode` | `CAPTAIN_DISTURBANCE_MODE`, `CAPTAIN_CLIMATE_MODE` | int | `4`, `3` | {0,3,4,5}, {0–3} | CAPTAIN drivers (DOCS-CAPTAIN.md §4.3) |
| quicklook | `--quicklook` | `CAPTAIN_QUICKLOOK` | bool | `true` | | PNG |
| output dir | `--output-dir` | `CAPTAIN_OUTPUT_DIR` | path | `/output` | | |
| log level | `--log-level` | `CAPTAIN_LOG_LEVEL` | str | `INFO` | DEBUG…ERROR | |

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Completed. This includes a target that the budget cannot reach: see `objective.target_met` |
| 1 | Unexpected error (traceback in the log) |
| 2 | Invalid input (bad value, objective not available in the mode, budget ≤ 0 or below the cheapest unit, bad bbox, model shape mismatch) |
| 3 | Not found (species input, cost/locked-in file, model, no PU or SDM layer in the AOI) |

## Outputs (`--output-dir`)

| File | Content |
|---|---|
| `summary.json` | Parameters, inputs (counts, sources, the locked-in-only outcome), budget (requested, absolute, CAPTAIN-internal, total cost), model (file, sha256, shape, monitoring mode), `results` per policy (means + `replicate_sd`), `objective` (metric, CAPTAIN vs best baseline, `target_met`, `extra_budget_needed`), warnings, licences, citations. `schema_version` 1: keys are only ever added |
| `summary.csv` | One row per policy: parameters, budget, objective and results flattened |
| `selected_units.csv` | Per unit: `selection_frequency` of the CAPTAIN policy across replicates, `selected` (≥ 0.5), `mean_rank` (protection order), `mean_step` (simulated: time step), `cost`, `locked_in` |
| `selected_units.geojson` | Empirical: the same as polygons (grid) or points |
| `priority_cog.tif` | Empirical with SDM input: selection frequency 0–100 per PU (uint8, 255 = no data, EPSG:4326) |
| `selections.csv` | Every pick of every policy and replicate: `policy, replicate, pu_id, rank, step, cost` |
| `policy_comparison.csv` | One row per policy × replicate: cost spent, budget left, units, area share, species meeting the target, species/value/PD lost |
| `species_outcomes.csv` | Empirical: per species (AphiaID), total amount, locked-in share, protected share and target-met frequency per policy. Simulated: value and extinction frequency per policy |
| `trajectory.csv` | Simulated: per step, policy and replicate: protected cells, budget left, extant species, value and PD shares, mean disturbance |
| `inputs/` | What CAPTAIN received: `puvsp.csv`, `pu.csv` (`status` 2 = locked in), `planning_units.csv` (empirical, re-runnable with `--species-input inputs/puvsp.csv`), or the simulated system pickle |
| `quicklook.png` | Map of the CAPTAIN selection frequency (locked-in outlined) and a bar chart of the objective metric per policy |
| `captain_stdout.log` | CAPTAIN's own console output (kept off stdout) |

## Build and run

The image holds CAPTAIN v0.1.15 **unmodified**, copied from `src/BIO-captain-project-main` at build time:

```powershell
docker build --build-context captain_src=../BIO-captain-project-main -t bmd-bat-captain:1.0.0 .
```

Simulated system, minimise species loss, default budget (about 3 minutes):

```powershell
docker run --rm --name bmd-bat-captain -v "${PWD}/out_sim:/output" bmd-bat-captain:1.0.0
```

Bundled synthetic sample (offline), 10 % species target, with an existing protected area locked in:

```powershell
docker run --rm --name bmd-bat-captain --network none -v "${PWD}/out_emp:/output" bmd-bat-captain:1.0.0 --mode empirical --species-input /app/data/sample_empirical/puvsp.csv --planning-units /app/data/sample_empirical/planning_units.csv --cost /app/data/sample_empirical/pu.csv --locked-in /app/data/sample_empirical/locked_in.geojson --replicates 10
```

Real data: BAT-SDM_MPAEU outputs (one folder per AphiaID), Doggersbank locked in, 30 % area target:

```powershell
docker run --rm --name bmd-bat-captain --network none -v "${PWD}/sdm_runs:/sdm:ro" -v "${PWD}/../BAT-Policy/aoi:/aoi:ro" -v "${PWD}/out_dogger:/output" bmd-bat-captain:1.0.0 --mode empirical --species-input /sdm --aoi=2.26,53.88,4.76,56.15 --locked-in /aoi/NL2008001.geojson --objective area_target --target 0.3 --budget 0.3
```

Environment-only (Argo style):

```powershell
docker run --rm --name bmd-bat-captain -e CAPTAIN_OBJECTIVE=value_loss -e CAPTAIN_REPLICATES=3 -v "${PWD}/out_env:/output" bmd-bat-captain:1.0.0
```

To produce SDM inputs, run BAT-SDM_MPAEU once per taxon, writing to `<folder>/<aphiaid>/current`. `run_validation.sh`
shows the loop.

### Tests

```powershell
docker run --rm --name bmd-bat-captain --network none --entrypoint python -w /app bmd-bat-captain:1.0.0 -m pytest -q
```

```powershell
docker run --rm --name bmd-bat-captain -e CAPTAIN_RUN_INTEGRATION=1 --entrypoint python -w /app bmd-bat-captain:1.0.0 -m pytest -v tests/test_integration.py
```

- `tests/test_unit.py`: offline. Covers parameters, models, input builders (synthetic COGs), baselines on a hand case,
  end-to-end runs, reproducibility, and a cross-check against CAPTAIN's own loader and runner.
- `tests/test_integration.py`: network. Checks that the bundled models are byte-identical to Zenodo, and runs the
  CAPTAIN notebook's Madagascar dataset.
- `tests/validate_outputs.py`: independent checker. It recomputes the results from the written files.
- `bash run_validation.sh` runs everything (Git Bash).

## Files

| File | Purpose |
|---|---|
| `captain_planning.py` | The tool (settings block at the top) |
| `Dockerfile`, `requirements.txt`, `.dockerignore`, `pytest.ini` | Image: Python 3.10, numpy 1.21, numba 0.55, gym 0.21 (CAPTAIN's pinned stack), rasterio, shapely; CPU only, no TensorFlow |
| `data/models/` | 5 pretrained CAPTAIN policies (Zenodo, CC BY 4.0), `models.json`, `SOURCE.md` |
| `data/eu_protected_marine_species.csv` | Bundled copy of the protected list (`bundled-data-sync`) |
| `data/sample_empirical/` | Synthetic 144-PU / 30-species sample with a locked-in polygon (`tests/make_sample_data.py`) |
| `data/sim_fixture/` | Tiny 10×10-cell CAPTAIN system for the tests |
| `tests/` | Unit, integration and independent output tests; sample generator |
| `run_validation.sh` | Full validation |
| `captain_planning.drawio` (+ PNG per tab) | Run-flow diagram (tab 1) and simplified overview for reports (tab 3) |
| `PLAN.md`, `REPORT.md`, `VALIDATION.md`, `DESCRIPTION.md`, `DOCS-CAPTAIN.md` (+ `.drawio`, `.png`) | Documentation |

## Caveats

- **Domain mismatch.** The policies were trained on simulated terrestrial-style systems with dispersal,
  disturbance and climate dynamics. Marine SDM layers are static, so in empirical mode the network sees only the
  current distribution and the cost. Simple heuristics can do as well or better, which is why every run reports
  the baselines. `greedy_complementarity` is often the strongest.
- **Amounts and presence.** CAPTAIN counts a species as present in a PU when its amount is ≥ 1. SDM amounts are
  therefore km² of (suitability-weighted) habitat, and smaller amounts are dropped. PUs without any species are
  left out, because CAPTAIN cannot handle them.
- **Uncertainty draws.** With `--uncertainty > 0`, presences are thinned at random per replicate, in proportion to
  cost, exactly as in CAPTAIN. All policies see the same thinned data. They are evaluated on the full data.
- **Simulated systems** are small by default, and outcomes vary strongly between replicates: use ≥ 5 replicates.
- **Wrapper fixes.** The BAT works around upstream problems without editing CAPTAIN (REPORT.md §4): the empirical
  weight loader, PU index 0, the integer run mode, and softmax underflow. Its CAPTAIN results therefore differ from
  CAPTAIN's own `run_policy_empirical`.
- **Licence.** CAPTAIN is CC BY-NC-ND 4.0 (non-commercial, no derivatives). The image contains it unmodified;
  check that a public image fits your use. The models are CC BY 4.0. This tool's code is Apache 2.0 (repository licence).

## Data licences and citation

- CAPTAIN code: CC BY-NC-ND 4.0 (Silvestro, Goria, Sterner, Antonelli). Pretrained models and the Madagascar test
  data: Zenodo 5643665, CC BY 4.0.
- SDM inputs: MPA Europe / OBIS, licence per species (CC BY / CC BY-NC; see each `summary.json`).
- Natura 2000 polygons: EEA, free re-use with attribution.

## References

- Silvestro D, Goria S, Sterner T, Antonelli A (2022). Improving biodiversity protection through artificial
  intelligence. *Nature Sustainability* 5, 415–424. https://doi.org/10.1038/s41893-022-00851-6
- Silvestro D, Goria S, Sterner T, Antonelli A (2022). Supplementary data for: Improving biodiversity protection
  through artificial intelligence. Zenodo. https://doi.org/10.5281/zenodo.5643665
- Carrasco J, Price V, Tulloch V, Mills M (2020). Selecting priority areas for the conservation of endemic trees
  species and their ecosystems in Madagascar considering both conservation value and vulnerability to human
  pressure. *Biodiversity and Conservation* 29, 1841–1854. https://doi.org/10.1007/s10531-020-01947-1
- Ball IR, Possingham HP, Watts M (2009). Marxan and relatives: software for spatial conservation prioritisation.
  In Moilanen A, Wilson KA, Possingham HP (eds) *Spatial Conservation Prioritization*, Oxford University Press,
  185–195. https://doi.org/10.1093/oso/9780199547760.003.0014
