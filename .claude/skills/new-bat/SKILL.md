---
name: new-bat
description: Scaffold a new Biodiversity Analysis Tool (BAT) under src/BAT-<name>/ following this repo's conventions (single Python file, CLI + env vars, exit codes, Dockerfile, tests, run_validation.sh, VALIDATION.md, README). Use when the user wants to start a new marine BAT (e.g. temporal trends in marine biodiversity, or the still-open 5th BAT) or port an upstream tool from src/BIO-* or src/Example-* into a BAT.
---

# Create a new BAT

The existing BATs are the templates. Read the closest one before writing anything:

- `src/BAT-marine_habitat_diversity/` — newest and most complete template for a BAT that **fetches several online services** (WCS/WFS/ERDDAP). It has per-request timeouts and retries, degrades gracefully with `warnings` when an optional source fails, can work fully from local files (`--bathymetry/--habitats/--env-source`), saves the downloaded inputs (`--save-sources`), bundles a small offline sample in `data/` with a `SOURCE.md`, and has an offline-equals-online reproduction check. **Default template for new marine BATs.**
- `src/BAT-SDM_MPAEU/` — a BAT that reads a single cloud dataset (S3 COGs, anonymous HTTPS), using a slim Python image.
- `src/BAT-eDNA_PEMA/` — bioinformatics BAT wrapping CLI tools in a micromamba image, YAML config.
- `src/BAT-eu_protected_marine_lists/` — data-product BAT (build + validate scripts, cached API responses, CSV outputs, no Docker).

Status (see root `README.md` and `BMD-Slack.md`): SDM, eDNA and habitat diversity are built. **Temporal trends in marine biodiversity** is still planned, and the 5th marine BAT is undecided. For temporal trends, likely inputs are OBIS/GBIF occurrences. Use `obis_taxon_id` / `gbif_taxon_key` from the protected species list (`protected-lists` skill) and read `docs/GBIF-OBIS_WoRMS.md` first.

## Conventions every BAT follows

1. **Folder**: `src/BAT-<Topic>_<Source>/` (`BAT-` = built here; `BIO-` = upstream reference code, never edited; `Example-` = BMD examples).
2. **One Python file** as the tool (`<topic>_<verb>.py`), Python ≥ 3.10, argparse.
3. **Every parameter is a CLI flag *and* an env var** with a short common prefix (`MPA_*` in SDM, `MHD_*` in habitat diversity). Precedence: CLI > env > default. Booleans accept `true/false/1/0/yes/no/on/off`. Env-only runs must work (that is how Argo/NaaVRE call it).
4. **Exit codes**: `0` ok, `1` other error, `2` invalid input, `3` not found (see `EXIT_*`, `InputError`, `NotFoundError` in `mpa_sdm_analysis.py`). Log to stderr with a clear `ERROR` line.
5. **Outputs** in `--output-dir` (`/output` in the image): data files (COG/CSV/TSV), `summary.json` (parameters, sources, licence, results), a flat `summary.csv`, optional quick-look PNG.
6. **Dockerfile**: pinned base (`python:3.12-slim-bookworm` or `mambaorg/micromamba`), pinned `requirements.txt`, OCI labels, non-root user (uid 1000), `ENTRYPOINT` = the script. Image tag `bmd-bat-<name>:1.0.0`; containers always run with `--rm --name bmd-bat-<name>`.
7. **Tests** in `tests/`: `test_unit.py` runs offline (`--network none`) with synthetic data; network tests gated by an env var (`<PREFIX>_RUN_INTEGRATION=1`); `validate_outputs.py` is an *independent* checker that recomputes key results a different way and prints `PASS`/`FAIL` lines, exit 0 only if all pass.
8. **`run_validation.sh`** (Git Bash): `set -u`, `cd "$(dirname "$0")"`, `HERE="$(pwd -W 2>/dev/null || pwd)"`, `export MSYS_NO_PATHCONV=1`, output folder argument (default `validation_runs`, wiped first), build → pytest online/offline → real runs → error cases → `validate_outputs.py`, all `tee`d into `$OUT/commands_and_results.txt`.
9. **`VALIDATION.md`**: date, host, image + size, test inputs, result line, then actual numbers. Only record results that were really run.
10. **README.md** sections: what it does, data sources (endpoints, with the date they were verified, plus licence), parameter table (Name | CLI flag | Env var | Type | Default | Allowed | Description), exit codes, outputs table, build and run (PowerShell blocks: online, offline, env-only), tests, files, caveats, data licences and citation, references (full citations with DOIs for the methods and the data).
11. **REPORT.md**: the task, plan, design decisions and the implementation steps actually carried out, as in `BAT-marine_habitat_diversity/REPORT.md` and `BAT-eu_protected_marine_lists/REPORT.md`.
12. **Online data**: per-request timeout and retries, `--timeout` parameter, and endpoint/layer URLs as parameters. A missing optional source gives a `warnings` entry, not a crash. Offer a local-file alternative for every remote input. Record the source URLs and licences in `summary.json`.
13. Add `.dockerignore` (exclude `validation_runs*/`, `scenario_runs*/`, `data/dbs/`, caches). Add any new large/generated paths to the root `.gitignore`.
14. Add a row to the BAT table and the layout tree in the root `README.md`, update the sentence that counts the BATs with a `Dockerfile`/`VALIDATION.md`, and update the "Planned marine BATs" line.
15. Add a `<bat>-run` skill in `.claude/skills/` (like `habitat-diversity-run`) and a row in the `bat-validate` skill table with the expected results.

## Steps

1. Ask (only if unclear): scientific question, input data source, parameters, outputs, upstream code to port.
2. Read the upstream code in `src/BIO-*`/`src/Example-*` and any scan report in `docs/`. Note where paper and code disagree.
3. Verify the real data layout (e.g. `aws s3 ls --no-sign-request ...`, API calls) before coding against it; record it in the README with the date checked.
4. Write the tool, tests, Dockerfile, scripts and docs per the conventions above.
5. Build and run the validation (see the `bat-validate` skill); write `VALIDATION.md` from the actual output.
6. Optionally write the Argo manifest (see the `argo-manifest` skill).
