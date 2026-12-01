---
name: bat-validate
description: Build and validate a BAT in Docker and update its VALIDATION.md from the real results. Use when the user asks to validate, re-run validation, test, or check a BAT (BAT-SDM_MPAEU, BAT-eDNA_PEMA, BAT-marine_habitat_diversity, BAT-eu_protected_marine_lists) after a change.
---

# Validate a BAT

Each BAT has a `VALIDATION.md` that records what was actually run. Never edit numbers in it without running.

## Per-BAT commands (run from Git Bash via the Bash tool; long runs with `run_in_background`)

| BAT | Command | Needs | Time |
|---|---|---|---|
| `src/BAT-SDM_MPAEU` | `bash run_validation.sh validation_runs_<UTC>` | Docker, internet (S3 `obis-maps`) | minutes |
| `src/BAT-SDM_MPAEU` (all scenarios) | `bash run_all_scenarios.sh [OUT] [TAXONID] [MODEL]` | same | longer |
| `src/BAT-eDNA_PEMA` | `bash run_validation.sh [--skip-build] [--no-markers] [--no-dada2] --out validation_runs_<UTC>` | Docker, internet first time (~1.3 GB DBs into `data/dbs/`), `../BIO-PEMA` | long (DADA2 build adds 5.3 GB image) |
| `src/BAT-marine_habitat_diversity` | `bash run_validation.sh validation_runs_<UTC>` | Docker, internet (EMODnet WCS/WFS, Bio-ORACLE ERDDAP) | ~1 h (Europe extent ~45 min); EUSeaMap WFS and EMODnet WCS can be slow |
| `src/BAT-eu_protected_marine_lists` | `python -m pytest -q tests` then `python validate_lists.py` (rewrites `VALIDATION.md`; `--no-s3` skips the S3 spot check) | pandas, pytest; AWS CLI for the S3 spot check | short |

Use a new timestamped folder (`validation_runs_$(date -u +%Y%m%dT%H%M%SZ)`) unless the user wants `validation_runs/` replaced — the scripts **wipe** the target folder first. Output folders are git-ignored.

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
- eDNA: `OUT/validation_report.md` — "ALL CHECKS PASSED" and the `| PASS |` count.
- Protected lists: 12 unit tests pass; `VALIDATION.md` checks section all PASS.

## Updating VALIDATION.md

Add a dated re-run entry (UTC time, exact command, output folder, build/pytest/run/validator results, leftover containers) under the existing re-run notes. If results changed versus the previous run, say what changed and compare `summary.json` sections. Report failures plainly with the log excerpt.
