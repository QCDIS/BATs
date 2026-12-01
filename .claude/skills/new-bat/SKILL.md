---
name: new-bat
description: Scaffold a new Biodiversity Analysis Tool (BAT) under src/BAT-<name>/ following this repo's conventions (single Python file, CLI + env vars, exit codes, Dockerfile, tests, run_validation.sh, VALIDATION.md, README). Use when the user wants to start a new marine BAT (e.g. temporal trends in marine biodiversity, or the still-open 5th BAT) or port an upstream tool from src/BIO-* or src/Example-* into a BAT.
---

# Create a new BAT

The existing BATs are the templates. Read the closest one before writing anything:

- `src/BAT-marine_habitat_diversity/` — newest and most complete template for a BAT that **fetches several online services** (WCS/WFS/ERDDAP). It has per-request timeouts and retries, degrades gracefully with `warnings` when an optional source fails, can work fully from local files (`--bathymetry/--habitats/--env-source`), saves the downloaded inputs (`--save-sources`), bundles a small offline sample in `data/` with a `SOURCE.md`, and has an offline-equals-online reproduction check. **Default template for new marine BATs.**
- `src/BAT-temporal_trends/` — template for a BAT that reads **occurrence APIs (OBIS/GBIF) or a user-supplied Darwin Core file**. It has paging, hard per-request time limits with retries, a never-silently-truncated `--max-records`, and a statistics module checked by an independent scipy-based validator.
- `src/BAT-SDM_MPAEU/` — a BAT that reads a single cloud dataset (S3 COGs, anonymous HTTPS), using a slim Python image. It also shows a **companion runner** (`mpa_sdm_ssp_analysis.py` calls `run()` of the main tool) and a **catalogue builder** (`build_species_list.py`).
- `src/BAT-Policy/` — an **integration layer**: it reads the other BATs' outputs, joins them on AphiaID/EUNIS, and has a multi-step Argo workflow. Use it as the model when a new BAT should feed the policy briefs.
- `src/BAT-eDNA_PEMA/` — bioinformatics BAT wrapping CLI tools in a micromamba image, YAML config.
- `src/BAT-eu_protected_marine_lists/` — data-product BAT (build + validate scripts, cached API responses, CSV outputs, no Docker).

Status (see root `README.md` and `BMD-Slack.md`): all four planned marine BATs are built (SDM, temporal trends, habitat diversity, eDNA), plus BAT-Policy. Only the **5th marine BAT is still open**. The 2026-12-01 WP5 note asks for outputs aimed at policy makers. Ask the user what the new BAT is before scaffolding.

Integration rules for a new BAT:

- Key species by **WoRMS AphiaID**, and habitats by **EUNIS** codes. That is how BAT-Policy joins outputs (`docs/GBIF-OBIS_WoRMS.md` explains the ids).
- Use the same AOI conventions: bbox/GeoJSON in EPSG:4326, `europe` = −41,20,47,89, and the North Sea test box −4,51,9,61.
- If the BAT needs the protected lists, bundle a copy in `data/` and add it to the `bundled-data-sync` skill.
- Once the BAT works, wire it into `BAT-Policy/policy_aggregator.py` and `argo/workflow.yaml` if it should appear in the briefs.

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
13. Add `.dockerignore` (exclude `validation_runs*/`, `scenario_runs*/`, `data/dbs/`, caches).
    - **Validation outputs, test data and API caches are committed to Git** (root README, "Validation results and test data"), so reviewers can check `VALIDATION.md` against the files.
    - Git-ignore only what can't or shouldn't be committed: downloaded reference databases, large rasters that a script re-creates, `*.aux.xml`.
    - Add the new folder to the root README's validation table with its size.
    - Comment the tool for readers. The existing tools all got explanatory comments.
14. Add a row to the BAT table and the layout tree in the root `README.md`, update the sentence that counts the BATs with a `Dockerfile`/`VALIDATION.md`, and update the "Planned marine BATs" line.
15. Add a `<bat>-run` skill in `.claude/skills/` (like `habitat-diversity-run`), a row in the root README's "Claude Code skills" table, and a row in the `bat-validate` skill table with the expected results.

## Steps

1. Ask (only if unclear): scientific question, input data source, parameters, outputs, upstream code to port.
2. Read the upstream code in `src/BIO-*`/`src/Example-*` and any scan report in `docs/`. Note where paper and code disagree.
3. Verify the real data layout (e.g. `aws s3 ls --no-sign-request ...`, API calls) before coding against it; record it in the README with the date checked.
4. Write the tool, tests, Dockerfile, scripts and docs per the conventions above.
5. Build and run the validation (see the `bat-validate` skill); write `VALIDATION.md` from the actual output.
6. Optionally write the Argo manifest (see the `argo-manifest` skill).
