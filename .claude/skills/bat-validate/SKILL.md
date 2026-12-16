---
name: bat-validate
description: Build and validate a BAT in Docker and update its VALIDATION.md from the real results. Use when the user asks to validate, re-run validation, test, or check a BAT (BAT-SDM_MPAEU, BAT-eDNA_PEMA incl. edna_biodiversity.py, BAT-marine_habitat_diversity, BAT-temporal_trends, BAT-Policy, BAT-LIST-Species_Habitats) after a change.
---

# Validate a BAT

Each BAT has a `VALIDATION.md` that records what was actually run. Never edit numbers in it without running.

## Per-BAT commands (run from Git Bash via the Bash tool; long runs with `run_in_background`)

| BAT | Command | Needs | Time |
|---|---|---|---|
| `src/BAT-SDM_MPAEU` | `bash run_validation_py.sh validation_runs_<UTC>` | Docker, internet (S3 `obis-maps`) | minutes |
| `src/BAT-SDM_MPAEU` (all scenarios) | `bash run_all_scenarios_py.sh [OUT] [TAXONID] [MODEL]` | same | longer |
| `src/BAT-eDNA_PEMA` | `bash run_validation.sh [--skip-build] [--no-markers] [--no-dada2] --out validation_runs_<UTC>` | Docker, internet first time (~1.3 GB DBs into `data/dbs/`), `../BIO-PEMA` | long (DADA2 build adds 5.3 GB image) |
| `src/BAT-marine_habitat_diversity` | `bash run_validation.sh validation_runs_<UTC>` | Docker, internet (EMODnet WCS/WFS, Bio-ORACLE ERDDAP) | ~1 h (Europe extent ~45 min); EUSeaMap WFS and EMODnet WCS can be slow |
| `src/BAT-eDNA_PEMA` (`edna_biodiversity.py`) | `bash run_biodiversity_validation.sh [--build] [OUT_DIR]` | the image; `validation_runs/` of `run_validation.sh` (PEMA results to analyse) | minutes |
| `src/BAT-temporal_trends` | `bash run_validation.sh [OUT_DIR]` | Docker, internet (OBIS, GBIF APIs; GBIF paging is slow) | tens of minutes |
| `src/BAT-Viewer` | `bash run_validation.sh [OUT_DIR]` (builds bmd-bat-viewer, bmd-bat-viewer-ui and bmd-bat-policy; three sites DE1123491, NL2008001, ES0000518; GBIF credentials from `.env` if present) | Docker, internet (OBIS, GBIF, WoRMS, EMODnet Seabed Habitats and Human Activities, UBA) | ~45–75 min (GBIF paging, WoRMS matching, EMODnet layers) |
| `src/BAT-Policy` | `bash run_pilot.sh [OUT_DIR]` (pilot of 4 Natura 2000 sites; reuses `pilot_runs/`), then `tests/validate_outputs.py` | the SDM, habitat, trends and eDNA images built; internet | ~1 h first time (9,660 SDM runs), minutes on reruns |
| `src/BAT-LIST-Species_Habitats` | `python -m pytest -q tests` then `python validate_lists.py` (rewrites `VALIDATION.md`; `--no-s3` skips the S3 spot check) | pandas, pytest; AWS CLI for the S3 spot check | short |

Use a new timestamped folder (`validation_runs_$(date -u +%Y%m%dT%H%M%SZ)`) unless the user wants `validation_runs/` replaced, because the scripts **wipe** the target folder first.

**Validation and scenario outputs are tracked in Git**, so the numbers in `VALIDATION.md` can be checked against the files. Some are large: the eDNA runs are about 385 MB each, and the habitat Europe run about 157 MB. So:

- never wipe a tracked folder unasked;
- tell the user the size of a new output folder before committing it;
- `biodiversity_runs*/` and `data/biodiversity_synthetic/` are git-ignored;
- `*.aux.xml` GDAL sidecars are git-ignored, so don't commit them.

Quick checks without the full script (SDM):

```bash
docker run --rm --name bmd-bat-sdm-mpaeu --network none --entrypoint python -w /app bmd-bat-sdm-mpaeu:1.0.0 -m pytest -q
docker run --rm --name bmd-bat-sdm-mpaeu --entrypoint python -w /app -e MPA_RUN_INTEGRATION=1 bmd-bat-sdm-mpaeu:1.0.0 -m pytest -q
```

## Windows/Git Bash gotchas

- `export MSYS_NO_PATHCONV=1` and mount with `$(pwd -W)` paths, as the scripts do.
- Only one container per `--name`; for parallel runs add a suffix (`--name bmd-bat-sdm-mpaeu-151324-ssp245`).
- After a run, `docker ps -a --filter name=bmd-bat` should show no leftovers.

## Reading the results

- `OUT/commands_and_results.txt`: build exit, pytest counts, per-run exit codes, error-case messages, validator summary.
- SDM: expect build 0, pytest 31 passed online / 29 passed + 2 skipped offline, real runs 0, error cases 3/3/2/2/2, validator "ALL CHECKS PASSED" (191 PASS at last record). Differences from these are findings to report.
- Habitat diversity: expect build 0, pytest 38 passed online / 36 passed + 2 skipped offline, 6 real runs 0 (incl. `northsea_sdm_aoi` -4,51,9,61 at 1 km and `europe_sdm_extent` -41,20,47,89 at 5 km; the Europe run takes ~45 min), error cases 2/2/2/2/2/3/3, "offline == online" True for every section (kmeans only within rel 1e-6), validator 497 PASS + 1 SKIP "ALL CHECKS PASSED", 0 leftover containers. EMODnet WCS 502 bursts are retried (watch for `request failed` in the logs). If the EUSeaMap WFS timed out, the runs still exit 0 but `summary.json` has `warnings` and fewer schemes. Treat that as a service problem and rerun, not as a pass.
- SDM `mpa_sdm_ssp_analysis.py`: `tests/test_ssp_unit.py` is part of the pytest counts above. The all-scenario results must match `scenario_runs_20261130_all_ssp/all_scenarios_summary.csv` exactly.
- eDNA: `OUT/validation_report.md`: 14/14 runs exit 0, 5/5 error cases, 182/182 checks, "ALL CHECKS PASSED".
- eDNA biodiversity: `biodiversity_runs/biodiversity_report.md`: 188/188 checks, "ALL CHECKS PASSED".
- Temporal trends: build 0; pytest 35 passed offline; 6 real runs exit 0; 7 error cases with the expected codes; validator 122 PASS, 0 FAIL. Live OBIS/GBIF data change over time, so record counts may differ from earlier runs. Report the change rather than calling it a failure.
- Policy: 20 unit tests passed; SDM batch 9,660 runs, 0 failed; habitat 6/6, trends 4/4, eDNA 1/1 exit 0; aggregator exit 0 for 4 areas; validator 78 PASS, 0 FAIL; 5 error cases exit 2/2/2/3/3.
- Protected lists: 12 unit tests pass; `VALIDATION.md` checks section all PASS.

## Updating VALIDATION.md

After a change to a shared list, check the bundled copies first (`bundled-data-sync` skill). A stale copy makes the BATs disagree.

Add a dated re-run entry (UTC time, exact command, output folder, build/pytest/run/validator results, leftover containers) under the existing re-run notes. If results changed versus the previous run, say what changed and compare `summary.json` sections. Report failures plainly with the log excerpt.
