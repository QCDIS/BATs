# BAT-CAPTAIN — report

## 1. Task

Build a BAT, based on CAPTAIN (`src/BIO-captain-project-main`, v0.1.15), that optimises a conservation policy
under a limited budget for one policy objective. The work followed [PLAN.md](PLAN.md), which was written after
reading the upstream code (summarised in [DOCS-CAPTAIN.md](DOCS-CAPTAIN.md)). The deliverables are one Python
script, tests, the Docker image, a validation run and documentation.

## 2. What was built

- `captain_planning.py`: one script with a settings block at the top. It has two modes:
  - `simulated`: a CAPTAIN system built by `init_simulated_system`, run with `BioDivEnv`.
  - `empirical`: planning units built from BAT-SDM_MPAEU rasters or Marxan CSV files, run with `EmpiricalGrid` +
    `BioDivEnvEmpirical`.

  It covers five objectives, three baselines, locked-in areas, cost layers and a stable `summary.json`.
- An image `bmd-bat-captain:1.0.0`. CAPTAIN is copied unmodified via `docker build --build-context
  captain_src=../BIO-captain-project-main`.
- `data/models/`: 5 of the 7 pretrained policies from Zenodo 5643665, with a registry (`models.json`) and
  `SOURCE.md`.
- Tests:
  - 35 offline unit tests;
  - 2 network integration tests;
  - an independent output checker.
- `run_validation.sh`, and validation evidence in `validation_runs/`.

## 3. Decisions and deviations from the plan

| Plan | Built | Why |
|---|---|---|
| `captain_planning.py`, `captain_inputs.py`, `captain_baselines.py`, `fetch_models.py` | One file, `captain_planning.py` | The repo convention (and the request) is one tool script. The models are bundled, so no fetch script is needed. The integration test re-downloads them and checks they are byte-identical |
| Install CAPTAIN from PyPI 0.1.15 | Copy the vendored tree into the image with a BuildKit build context | PyPI has only 0.1.16, whose pins (pandas 1.4) differ from the vendored 0.1.15 that DOCS-CAPTAIN.md describes. The copy is verbatim, which CC BY-NC-ND allows |
| Upstream `run_policy` / `run_policy_empirical` | The BAT's own episode loops around CAPTAIN's `BioDivEnv`, `BioDivEnvEmpirical`, `PolicyNN`, feature extraction and adaptors | Every policy (CAPTAIN and baselines) must run on exactly the same system, budget and seeds. The upstream runners also have bugs (§4). Each loop mirrors the matching upstream runner, with one change per bug, documented in the code |
| `--schedule dynamic/at_once`, `--workers`, `--train`, `--keep-raw` | Not implemented | Simulated mode uses the dynamic schedule (one unit per step), and empirical mode is sequential by nature. Single-process runs keep results reproducible. Training is hours of CPU and out of scope for v1 |
| Budget fraction (empirical) = CAPTAIN's `budget × min(cost) × n_PU` | Share of the total cost of all unlocked PUs | Easier to read: 0.3 with `--cost area` means 30 % of the free area. `summary.json` gives the absolute and the CAPTAIN-internal (cost / mean cost) budget |
| `value_loss` in empirical mode via species weights | Simulated only | Value loss needs dynamics, and empirical systems are static |
| Exit code for "target not reached" | Exit 0 with `objective.target_met = false` and `extra_budget_needed` | As planned |
| Default simulated system 30×30 / 50 species | 50×50 cells, 100 species, capacity 200, 5×5-cell units | With 30×30 the default budget bought only 2–3 of 36 units. 50×50 matches the training systems (budget 55 = 7–8 units) and takes about 11 s per episode |
| Empirical default `--uncertainty` | 0.95 (CAPTAIN's `max_disturbance`) | Kept from upstream. `0` disables the presence thinning |

## 4. Upstream problems found and how the BAT handles them

CAPTAIN is not modified. Every workaround is in `captain_planning.py`, and each is covered by a test.

1. **The empirical model loader shifts the weights.** `load_policy_empirical` (`empirical_env_setup.py:105`)
   takes all columns from the first `coeff_` column onwards, which includes `threshold_0`. It then appends the
   reversed threshold again. The network's last-layer weights are therefore shifted by one column. The BAT loads
   the weights as the simulation loader `_run_policy_init` does. `test_loader_matches_captain_simulation_loader`
   and `test_upstream_empirical_loader_shifts_weights` cover this.
2. **PU index 0 cannot be protected.** `EmpiricalGrid.update_protection_matrix` uses `if indx:`, which is false
   for index 0. Upstream "protects" PU 0 again and again and pays each time (seen in
   `test_captain_loop_vs_upstream_runner`: the upstream sequence repeats PU 0 until the budget is gone). The BAT
   sets the protection itself after the step.
3. **Softmax underflow.** When the policy puts all its probability on an already protected or unaffordable unit,
   `PolicyNN.probs` returns a flat distribution, and argmax then picks units in index order (upstream does the
   same). `candidate_probs()` recomputes the softmax with a smaller temperature until the candidates are ranked;
   this keeps the policy's order. Covered by `test_candidate_probs_underflow`.
4. **Integer run mode.** `simulate_biodiv_env` passes `observePolicy` as an int to `BioDivEnv`, which compares
   it with the `RunMode` enum. The ORACLE observations are therefore never made. The BAT builds the environment
   with `RunMode.ORACLE`.
5. **No-op steps in ORACLE mode.** ORACLE refuses non-protect actions, and protecting an already protected unit
   charges the baseline price again. When nothing should be protected (budget spent, area target reached, before
   `--start-protecting`), the BAT observes, switches to `STANDARD` for one `NoAction` step, and switches back.
6. **Unaffordable units in the simulation runner.** `runOptimPolicy` does not mask unaffordable units. The
   argmax unit can be too expensive, and the step is then wasted. The BAT masks them, as the empirical runner
   does.
7. **Zero costs.** These are handled as `build_empirical_env` does: 1 % of the cheapest non-zero cost.
8. **The value model's network shape.** The notebook uses `n_nodes=[8,0]` for `value_d4_n4-2.log`. The file has
   26 coefficients, which fits only [4,2] with the 4 value features. The BAT checks each model's shape against its
   coefficient count.

## 5. Implementation steps carried out

1. M0 spike. Pinned stack: Python 3.10, numpy 1.21.6, numba 0.55.2, pandas 1.3.5, scipy 1.7.3, matplotlib
   3.5.3, seaborn 0.11.2, dendropy 4.5.2, baltic 0.1.6, gym 0.21.0 (installed with pip 23.3.2 / setuptools 65.5 /
   wheel 0.38.4 and no build isolation), rasterio 1.3.9 and shapely 2.0.2. The image built at the first attempt.
   `import captain` takes 1.7 s; a 30×30 system initialises in 5 s; a 20-step episode runs in 0.5 s.
2. Downloaded `trained_models.zip` and `empirical_data.zip` from Zenodo, with the user's consent; the md5 matched
   the record. Checked each model's network shape against its coefficient count.
3. Wrote the script: parameters, model registry and loader, AOI and input builders, empirical environment,
   episode loops, baselines, evaluation, aggregation and outputs.
4. Generated the synthetic sample (`tests/make_sample_data.py`) and the 10×10 simulated-system fixture.
5. Wrote the tests and ran them offline. They exposed problems 2 and 3 of §4, which were then fixed.
6. Wrote `tests/validate_outputs.py` and `run_validation.sh`. The real-data step runs BAT-SDM_MPAEU for 33
   EU-protected taxa around Doggersbank, then runs CAPTAIN on those rasters with the NL2008001 polygon locked in.
7. Ran the full validation and wrote [VALIDATION.md](VALIDATION.md) from its output.

## 6. Results in short

See [VALIDATION.md](VALIDATION.md). The pretrained policies run correctly in both modes.
- **Simulated systems:** CAPTAIN lost slightly fewer species (19.8 vs 20.0 for greedy and 21.8 for random, of 100)
  and less value (32.7 % vs 34.5 % and 43.1 %). The difference from greedy is within one replicate SD.
- **Static species targets:** `greedy_complementarity` met the target for clearly more species at the same budget
  (sample: 22.6 vs 16.1 of 30). On the Doggersbank rasters, CAPTAIN picked many small, cheap coastal-edge units with
  little habitat.
- **Area objectives:** CAPTAIN's area policy and the cheapest-per-km² rule chose (almost) the same units.

This matches the domain mismatch noted in PLAN.md §8, and it is why the BAT always reports the comparison.

## 7. Open points

- Licence: CC BY-NC-ND 4.0 for CAPTAIN. Pushing a public image needs a decision (PLAN.md §8, Q1).
- Training marine-like policies (`--train`) and a PROTECTATONCE schedule in simulated mode.
- Wiring into BAT-Policy (`policy_aggregator.py`: "where to extend protection") and an Argo manifest (milestone M4).
