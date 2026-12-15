# Validation record

**Date:** 2026-12-15
**Host:** Windows 11 Pro, Docker Desktop 28.5.1 (BuildKit, buildx 0.29.1), Git Bash
**Image:** `bmd-bat-captain:1.0.0` (1.11 GB). Built by `run_validation.sh` from this folder, with
`--build-context captain_src=../BIO-captain-project-main` (CAPTAIN v0.1.15 copied unmodified). The real-data step
also used `bmd-bat-sdm-mpaeu:1.0.0`.
**Command:** `bash run_validation.sh` (log: `validation_runs/commands_and_results.txt`)

**Result: all checks passed.**
- Unit tests: **35 passed**, offline (`--network none`). The 2 skipped tests are the integration tests.
- Integration tests: **2 passed** (network). The bundled models are byte-identical to Zenodo 5643665
  `trained_models.zip`. The Madagascar dataset of the CAPTAIN notebook runs (regional subset).
- Real runs: **13/13 exit 0**:
  - 3 simulated;
  - 6 on the synthetic sample (one is a repeat for the reproducibility check);
  - 1 env-only;
  - 2 on real BAT-SDM_MPAEU rasters around Doggersbank;
  - plus the 33 SDM runs feeding the real-data step: 30 exit 0, and 3 exit 3 as expected (see §4).
- Reproducibility: two runs with the same seed wrote an identical `selections.csv`. The three simulated runs
  generated the same 50 MB system pickle (md5 `e215daebe4fad315665bdab3de3c8d02`).
- Independent output checks (`tests/validate_outputs.py`): **229 PASS, 0 FAIL** over 10 run folders.
- Error cases: 7/7 with the expected exit codes (2, 2, 2, 3, 3, 3, 2).
- Leftover containers: 0.

The pickles are git-ignored (`.gitignore`); `run_validation.sh` re-creates them from seed 1234. So are the `*.log`
files (root rule); `commands_and_results.txt` keeps their content. Committed size of `validation_runs/`: about
4 MB.

## 1. Tests

| Suite | Result | Covers |
|---|---|---|
| `tests/test_unit.py` (offline) | 35 passed | CLI > env > default; empty and bad env values; glued bbox; 11 invalid inputs → `InputError`; AOI parsing; shapes and sha256 of the 5 models; shape mismatch (the notebook's `[8,0]` for the value model) → exit 2; the weights equal CAPTAIN `_run_policy_init`; documents the shifted weights of upstream `load_policy_empirical`; Marxan loader and locked-in overlap; SDM grid builder on synthetic COGs (amounts checked against hand-computed pixel areas, species list, binary threshold, cost raster, missing scenario → exit 3); baselines on a hand case (complementarity picks {0, 2, 3}; locked-in units never picked); end-to-end empirical and simulated runs (budget never exceeded, no locked or repeated units, identical reruns); area target; error exit codes; first pick identical to CAPTAIN's own runner, and the upstream PU-0 repeat bug shown; softmax-underflow fix; env-only run |
| `tests/test_integration.py` (network) | 2 passed (50.8 s) | Models byte-identical to Zenodo (md5 of the zip checked); Madagascar subset (`--aoi 44.5,-25.7,46.5,-24.0`), with zero costs handled and a warning written |

## 2. Simulated runs (CAPTAIN system: 50×50 cells, 100 species, capacity 200, 5×5-cell units = 100 units, 20 steps, disturbance mode 4, climate mode 3, budget 0.11 = 55 cost units)

| Run | Objective (metric) | Replicates | captain | random | greedy | Runtime |
|---|---|---|---|---|---|---|
| `sim_species_loss` | species_loss (species lost, of 100) | 5 | **19.8** ± 2.9 (7.2 units) | 21.8 ± 0.7 | 20.0 ± 3.2 | 201 s |
| `sim_value_loss` | value_loss (share of value lost) | 3 | **0.327** ± 0.069 | 0.431 ± 0.001 | 0.345 ± 0.081 | 126 s |
| `sim_area_target` | area_target 8 % (cost spent) | 3 | **41.45** ± 0.60, target met | 54.08 (7 % only) | 41.45 | 145 s |

The pretrained policies did slightly better than both baselines on species and value loss. The difference from
greedy is well within one SD over 3–5 replicates, so it is not a clear win. For the area target, CAPTAIN and greedy
(cheapest per cell) chose the same units. Random spent the whole budget and still got only 7 %.

## 3. Empirical runs on the bundled synthetic sample (144 PUs, 30 species, 9 PUs locked in, cost = area × fishing gradient)

The locked-in units alone meet the 10 % target for 2 species and cover 6.2 % of the area.

| Run | Settings | captain | random | greedy | greedy_compl. |
|---|---|---|---|---|---|
| `emp_sample_species_target` | target 10 %, budget 0.11, 10 replicates | 16.1 ± 1.5 species | 14.2 ± 2.1 | 17.8 ± 1.5 | **22.6** ± 1.1 |
| `emp_sample_stop_target` | stop when all species meet 10 %, budget 0.5 | **27.7** (spent 6,106) | 26.3 (9,879) | **27.7** (9,886) | 22.3 (2,220) |
| `emp_sample_area_target` | area 30 %, budget 0.5 (cost spent) | **3,552** | 5,330 | 3,558 | 3,558 |
| `emp_sample_area` | maximise area, uniform cost | **16.0 %** | 15.9 % | **16.0 %** | **16.0 %** |
| `env_only_sample` | env vars only, budget 0.2, 3 replicates | 22.0 | 21.0 | 15.3 | **25.7** |

- With the species target, greedy complementarity met the target for the most species in both budget runs
  (22.6 vs 16.1 for CAPTAIN at budget 0.11).
- With `--stop target`, every policy stops as soon as the target is met on the *thinned* presences it sees
  (`--uncertainty 0.95`). They are then evaluated on the full data. Complementarity stops first and cheapest
  (2,220), so it reaches fewer targets on the full data.
- For the area objectives, CAPTAIN's area policy matches the cheapest-per-km² rule: identical units, or within
  0.2 % of the cost.

## 4. Real data: BAT-SDM_MPAEU rasters around Doggersbank (NL2008001)

- **SDM inputs:** 33 EU-protected taxa: every 10th of the 322 that BAT-Policy ran for NL2008001.
  - BAT-SDM_MPAEU was run with `--scenario current --aoi=2.26,53.88,4.76,56.15` (the BAT-Policy context box
    CTX_NL2008001).
  - 30 runs exit 0. 3 exit 3, because the default ensemble prediction is not published for them: 123989
    *Asterina pancerii*, 127178 *Coregonus albula*, 1605284 *Apricaphanius iberus*.
  - 9 of the 30 taxa have no habitat in the box and are dropped (warning), which leaves **21 taxa**.
- **Planning units:** 0.1° grid, sea PUs only, giving **598 PUs**. The cost is the PU area in km². **67 PUs**
  overlap the Doggersbank polygon (BAT-Policy `aoi/NL2008001.geojson`) by at least 50 % and are locked in; they
  cover 11.9 % of the area.

| Run | Settings | captain | random | greedy | greedy_compl. | Runtime |
|---|---|---|---|---|---|---|
| `sdm_doggersbank_species_target` | target 30 %, budget 0.1 (3,521 km²), 5 replicates | 0 species (mean share 20.8 %) | 0.4 (21.4 %) | **1** (22.8 %) | **1** (22.1 %) | 8.7 s |
| `sdm_doggersbank_area_target` | area 30 %, budget 0.3, 3 replicates (km² spent) | 7,284 | 7,278 | **7,266** | **7,266** | 7.1 s |

- A 10 % extra budget is far too little to bring the 21 taxa to 30 % of their habitat. Doggersbank alone protects
  12.6 % on average, and every policy reaches about 21–23 %. CAPTAIN chose many small coastal-edge PUs (82.8 on
  average vs 51 for greedy). With area as the cost, these are cheap, but they hold little habitat. It had the
  lowest mean protected share.
- All policies reach the 30 % area target. They spend between 7,266 and 7,284 km² beyond the site.
  `extra_budget_needed` = 0.
- With a 10 % species target (first validation pass, same day), the site alone already met it for 20 of 21 taxa,
  and all policies met it for 21. That is why the final run uses 30 %.

## 5. Independent checks (`tests/validate_outputs.py`)

229 PASS, 0 FAIL over:
- `sim_species_loss`, `sim_value_loss`, `sim_area_target`;
- `emp_sample_species_target`, `emp_sample_stop_target`, `emp_sample_area_target`, `emp_sample_area`;
- `env_only_sample`;
- `sdm_doggersbank_species_target`, `sdm_doggersbank_area_target`.

Recomputed from the written files only:
- **Empirical:**
  - budget = fraction × cost of the unlocked PUs;
  - per policy and replicate: cost spent ≤ budget and equal to the reported value, no repeated or locked-in unit,
    rank sequence;
  - area share including the locked-in PUs;
  - species meeting the target, recomputed from `inputs/puvsp.csv`;
  - replicate means = `summary.json`;
  - selection frequencies;
  - `priority_cog.tif` = frequency × 100 at every PU.
- **Simulated:**
  - cost from `selections.csv` = cost spent ≤ budget;
  - no protection before `--start-protecting`;
  - trajectory length = time steps, monotone protected cells and budget;
  - species lost = initial − extant, and the end of the trajectory agrees.
- **All runs:** required keys, listed outputs, the best baseline and the improvement.

## 6. Error handling

| Case | Exit | Message |
|---|---|---|
| `--budget 0` | 2 | budget must be > 0 |
| `--objective nonsense` | 2 | argparse: invalid choice |
| `--objective species_target` (simulated) | 2 | not available in simulated mode |
| `--model …/missing.log` | 3 | neither a registry key nor an existing file |
| `--species-input /app/data/none.csv` | 3 | species input not found |
| sample with `--aoi 10,40,11,41` | 3 | no planning units with species inside the AOI |
| sample with `--budget 0.00001` | 2 | budget 0.1981 is below the cheapest planning unit (85.61) |

## 7. Known warnings

- CAPTAIN's `SimGrid.py:534` gives a numpy `RuntimeWarning: divide by zero` in climate mode 3 (a zero climate
  range for some species). It does not affect the results and is upstream behaviour.
- The upstream problems worked around by the wrapper are listed in [REPORT.md](REPORT.md) §4.
