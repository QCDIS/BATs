# MPA Europe marine SDM analysis: task plan, implementation and detailed steps

This document records **what was asked**, **how it was planned**, **how it was implemented** and **each step that
was carried out** to build `BAT-SDM_MPAEU` (2026-11-30 to 2026-12-01). For parameters, outputs and references, see
[README.md](./README.md). For the check results, see [VALIDATION.md](./VALIDATION.md).

---

## 1. Task

Build a Biodiversity Analysis Tool (BAT) for **marine species distribution and habitat suitability** (BMD WP5, item 1
of the marine BATs in `BMD-Slack.md`):

> Model the potential distribution and habitat suitability of marine species under present and future environmental
> conditions, considering changes in oceanographic variables and habitat characteristics, from local marine protected
> areas to the European scale.

Requirements and follow-up requests:

- One Python file per tool, every parameter as CLI flag and environment variable, exit codes 0/1/2/3, Dockerfile,
  offline tests, `run_validation_py.sh`, `VALIDATION.md`, README (this BAT set the convention the later BATs follow).
- Areas from a single MPA (bbox or polygon) to the European study area; present and future (SSP) conditions.
- Build and validate in Docker and record the real results.
- Follow-ups on 2026-12-01: document the SSP scenarios with references; a list of every species with published
  models; one run over all SSP scenarios; comments for readers; named constants instead of hardcoded values; this report.

## 2. Plan

| # | Step | Output |
|---|---|---|
| 1 | Study the upstream MPA Europe code (`BIO-MPA-mpaeu_sdm-main`, `_msdm-main`, `_maps-main`, `_map_platform-main`) and decide between re-running and consuming the models | Design: consume published outputs |
| 2 | Verify the real bucket layout, file names, data type and scale on `s3://obis-maps/sdm/` | Data-access design |
| 3 | Write `mpa_sdm_analysis.py`: parameters → URLs → AOI → windowed read → mask → threshold → statistics → change → outputs | The tool |
| 4 | `Dockerfile.py`, pinned `requirements.txt`, bundled species list | Image `bmd-bat-sdm-mpaeu:1.0.0` |
| 5 | Offline tests on a synthetic local mirror of the bucket, opt-in S3 tests, independent output checker, `run_validation_py.sh` | `tests/`, `run_validation_py.sh` |
| 6 | Validate in Docker; fix what the runs reveal; write `VALIDATION.md` from the actual output | `VALIDATION.md` |
| 7 | All 11 scenario layers for two areas (`run_all_scenarios_py.sh`) | `scenario_runs_20261130_all_ssp/` |
| 8 | Follow-ups: SSP docs, species list, SSP runner, comments, constants, report | Sections 5.6–5.10 |

## 3. Design decisions

### 3.1 Consume the published models, do not re-run them

The upstream R pipeline (`iobis/mpaeu_sdm`, R package `obissdm`) fits MaxEnt, random forest, XGBoost and an ensemble
for 12,039 species. It needs a 40–110-core server, full OBIS/GBIF exports and hardcoded paths, so it cannot run as a
portable container step. MPA Europe publishes every result as cloud-optimised GeoTIFFs (COGs) in the public bucket
`s3://obis-maps/sdm/`. The BAT therefore **reads those outputs** and does the analysis a user needs on top of them:
clip to an area, apply a mask and threshold, compute statistics and compare future with present. Fitting new models
was out of scope for the Python tool. A laptop-scale R fork of the pipeline for one species was added later
(`mpa_sdm_analysis.R`, Step 12).

### 3.2 Data access

- **Windowed reads over anonymous HTTPS.** The predictions are global 7200×3600 grids. Through GDAL's `/vsicurl/`
  only the tiles covering the area of interest are fetched, so a North Sea run takes seconds.
- **File names built from parameters.** `taxonid={ID}_model=mpaeu_method={METHOD}_scen={current|sspXXX_decNN}_cog.tif`;
  `rf` maps to the file token `rf_classification_ds`. The `log.json` file of a species tells "species not modelled"
  apart from "this model / scenario not published".
- **Existence checks first** (HTTP HEAD, 403/404 = missing) so the user gets a clear exit code 3 instead of a GDAL
  traceback.
- **Local mirror.** `--base-url` also accepts a local folder with the same layout; the offline tests use this.

### 3.3 Analysis

- **AOI:** `europe` (study-area extent `-41,20,47,89` from `prepare_envdata.R`), `global`, a bbox, or a
  GeoJSON/GPKG/Shapefile polygon (reprojected to EPSG:4326; a cell counts when its centre is inside).
- **Mask:** one of the 7 published mask bands (default `fit_region_max_depth`, as on the map platform); cells with
  mask = 1 are kept.
- **Threshold:** `p10`, `mtp` or `max_spec_sens` from the species' `thresholds.parquet` (0–1, converted with
  `round(th*100)` like the map platform), a number 0–100, or `none`.
- **Statistics:** mean, median, population SD, min, max, area-weighted mean, suitable area and fraction.
- **Cell areas:** exact zone areas on the WGS84 ellipsoid (Snyder 1987), one value per grid row.
- **Change:** both layers thresholded the same way; gain / loss / stable on the cells valid in both, so gain + stable =
  future area and loss + stable = current area.

### 3.4 Conventions (later reused by the other BATs)

A single `PARAMS` table drives argparse and the `MPA_*` environment variables (CLI > env > default); choices are
re-checked for env-provided values; a bbox starting with `-` is glued to its flag; `InputError` / `NotFoundError` map
to exit 2 / 3; logs go to stderr; `summary.json` plus a flat `summary.csv`; `python:3.12-slim-bookworm`; non-root user
`bat` (uid 1000); `ENTRYPOINT` = the script; container name = image name; an output checker that does not import the
tool.

## 4. Implementation

| File | Content |
|---|---|
| `mpa_sdm_analysis.py` | The single-scenario tool (1,045 lines). Sections: constants; parameter parsing; AOI; URL building and HTTP checks; species list; raster helpers (GDAL env, cell areas, windowed read, AOI mask, scale); statistics; outputs (COG, PNG, flatten); `load_threshold`, `run`, `main` |
| `mpa_sdm_ssp_analysis.py` | Multi-scenario runner (529 lines): calls `mpa_sdm_analysis.run()` for current + each SSP × period, writes `ssp_summary.csv/json` and `ssp_overview.png` |
| `build_species_list.py` | Builds `data/mpaeu_sdm_species.csv` from the bucket listing, STAC items, the project's source species list and WoRMS (333 lines, standard library only) |
| `build_aois.py`, `data/aoi/` | Builds the 468 bundled EU marine polygon AOIs (category sub-folders, `aois.csv`, source and licence notes in `data/aoi/README.md`); `run_aoi_validation_py.sh` validates them |
| `data/species-details.csv` | Species list from `BIO-MPA-mpaeu_maps-main` (AphiaID, taxonomy, `possibleLicense`); used to check the AphiaID |
| `data/mpaeu_sdm_species.csv` | 12,039 taxa with published outputs: names, taxonomy, methods, scenarios, EU-protected flag |
| `Dockerfile.py`, `requirements.txt`, `.dockerignore`, `pytest.ini` | numpy 2.2.6, rasterio 1.4.3, pandas 2.2.3, pyarrow 20.0.0, matplotlib 3.10.3, shapely 2.1.1, pyproj 3.7.1, pyogrio 0.11.0, geopandas 1.1.0, pytest 8.4.1; image 1.01 GB |
| `tests/conftest.py` | Synthetic local mirror of the bucket layout (predictions, mask, thresholds, log) |
| `tests/test_unit.py` | Offline tests: parameters and env vars, URL building, AOIs, cell areas (globe = 510,065,621.7 km²), statistics and change identities, window snapping, end-to-end runs, exit codes |
| `tests/test_ssp_unit.py` | Offline tests of the SSP runner: list parsing, run plan, parameter checks, combined outputs, exit codes |
| `tests/test_integration_s3.py` | Two runs against the real bucket (opt-in, `MPA_RUN_INTEGRATION=1`) |
| `tests/validate_outputs.py` | Independent checker: re-reads the source COG and mask from S3, recomputes statistics, geodesic areas with pyproj `Geod`, checks CRS, bounds, value ranges and area identities |
| `run_validation_py.sh` | Build → pytest (online and offline) → 5 real runs → 5 error cases → output checks |
| `run_all_scenarios_py.sh` | Current + 5 SSPs × 2 periods on the North Sea bbox and the European extent, validated |

Outputs per run: `suitability_cog.tif`, `binary_cog.tif`, `change_cog.tif` (future only), `quicklook.png`,
`summary.json`, `summary.csv`. The SSP runner adds `ssp_summary.csv`, `ssp_summary.json` and `ssp_overview.png`.

## 5. Detailed steps as executed

### Step 1: Context and upstream code

Read the four upstream MPA Europe folders. Findings that shaped the design:

- The modelling pipeline is not portable (section 3.1).
- The R notebook in `mpaeu_maps` uses `results/species` and `_mask_cog.tif`; both are wrong. The Python notebook's
  `sdm/species` and `_what=mask_cog.tif` are correct (confirmed on S3 in step 2).
- The map platform applies `round(th*100)` to thresholds and uses the `fit_region_max_depth` mask by default.
- `prepare_envdata.R` defines the study-area extent `ext(-41, 47, 20, 89)`; `get_env_data.R` averages two Bio-ORACLE
  v3 decades per period (2000–2020, 2030–2050, 2080–2100).

### Step 2: Bucket layout (2026-11-30)

`aws s3 ls --no-sign-request s3://obis-maps/sdm/species/taxonid=151324/ --recursive` and probing with rasterio gave:
four methods (`ensemble`, `maxent`, `rf_classification_ds`, `xgboost`); 11 scenario tokens; a 7-band mask file; a
thresholds parquet with rows `maxent`/`rf`/`xgboost`/`ensemble` on a 0–1 scale; global 0.05° EPSG:4326 grids, **uint8
0–100, nodata 255**, overviews 2/4/8; no depth token in the file names.

### Step 3: Tool, image and tests

Wrote the tool, Dockerfile and tests as in section 4. Test species: AphiaID 151324, *Sebastes norvegicus*.

### Step 4: Validation runs and fixes

`run_validation.sh` was run in Docker. Four problems were found and fixed (details in VALIDATION.md):

1. **Bbox starting with a minus sign.** argparse read `--aoi -4,51,9,61` as a flag (exit 2). Fixed by gluing
   `--aoi` / `--threshold` to their value; unit test added.
2. **`CMD ["--help"]` in the Dockerfile.** An env-only run printed help and exited 0 without validating (e.g.
   `MPA_MODEL=glm` returned 0). The CMD was removed; a bad env value now exits 2.
3. **One extra row at the top of the window.** The published grid origin is 89.9999985, not 90, so outputs ended at
   61.05 instead of 61.0. Fixed by snapping with a tolerance of 1/1000 of a cell.
4. **Spherical cell areas** were 0.5–0.7 % below the WGS84 geodesic areas. Replaced by the exact ellipsoidal
   zone-area formula, which agrees with pyproj to under 1e-7.

Final validation (2026-11-30, re-run into `validation_runs_20261130T115116Z/`): build exit 0; pytest 31 passed online,
29 passed + 2 skipped offline; 5 real runs exit 0; error cases exit 3/3/2/2/2; 191 output checks PASS; statistics
identical to the earlier run; GDAL `ComputeStatistics` matches the tool's mean and SD exactly.

### Step 5: All SSP scenarios (2026-11-30)

`bash run_all_scenarios.sh scenario_runs_20261130_all_ssp 151324 ensemble`: 22 runs (11 layers × North Sea and
Europe), all exit 0; 789 output checks PASS, 0 FAIL. The results are in VALIDATION.md, section "All SSP scenarios".

### Step 6: SSP scenarios documented (2026-12-01, commit `d7f53113`)

Scanned the code and the upstream R scripts for the supported scenarios and periods and added the README section
"SSP scenarios": a table of `current` + SSP1-2.6, SSP2-4.5, SSP3-7.0, SSP4-6.0, SSP5-8.5 with periods, notes, and
references (O'Neill et al. 2016; Riahi et al. 2017; Eyring et al. 2016; Assis et al. 2024, Bio-ORACLE v3.0;
Principe et al. 2025, the dataset; the `mpaeu_sdm` pipeline). The `decade` row was corrected from "2050 / 2100" to
the averaged periods 2030–2050 / 2080–2100.

### Step 7: Species with published models (commit `6ae7ea16`)

`build_species_list.py` lists the `taxonid=` prefixes in the bucket, reads each taxon's STAC item, joins the project's
source species list, resolves missing ids through WoRMS and flags taxa in the bundled CSV and the EU protected lists.
Result: 12,039 taxa, all named, 333 EU-protected, every taxon with all 11 scenario layers. **2,647 taxa have no
ensemble**, so the default `--model ensemble` fails for them. For 1,284 rare taxa the only model is `esm`, which this
tool did not read at the time (`--model esm` was added in Step 15). The README documents the columns and how to refresh the list (about 7 minutes, cached).

### Step 8: Multi-scenario runner (commit `1f78aaea`)

`mpa_sdm_ssp_analysis.py` runs current + every selected SSP × period in one process (`--scenarios`, `--decades`,
`--include-current`, `--continue-on-error`), records `ok` / `not_found` / `error` per run and writes the combined
table, JSON and chart. All inputs are checked before the first download. All 11 North Sea runs for *S. norvegicus*
took about 36 s and match `scenario_runs_20261130_all_ssp/all_scenarios_summary.csv` exactly. Offline tests were
added and the script was copied into the image.

### Step 9: Comments for readers (commits `66389d80`, `db381eae`)

Added a data-flow overview, section headers, docstrings and inline comments to both analysis scripts (S3 file-name
tokens, windowed reads, mask semantics, thresholds, cell areas, change logic, CLI > env > default). Comments only;
identical syntax tree; offline tests unchanged.

### Step 10: Named constants (commit `76a6c5f8`)

Moved hardcoded values in the three scripts to named, commented constants at the top of each file: bucket paths and
patterns, HTTP retries / timeouts / back-off, WoRMS batch size, nodata and scale values, the mask "inside" value,
change codes, GDAL settings, output file names, COG tiling and compression, and plot styling. The SSP runner reuses
the core tool's constants. Behaviour unchanged: **45 passed + 2 skipped offline, 47 passed with S3** (2026-12-01).
`build_species_list.py` is not in the image; it was checked locally (compiles, `--help`, STAC scenario parsing).

A second pass (2026-12-02) moved the remaining values into the settings blocks: the parameter defaults used by
`PARAMS` (`DEFAULT_MODEL`, `DEFAULT_MASK`, `DEFAULT_THRESHOLD`, …), the `current` token, boolean spellings, the
raster CRS (`RASTER_EPSG`) and longitude/latitude ranges, the HTTP "not found" codes, the run-status strings and the
overview chart's fonts, line widths and panel titles in the SSP runner, and the name-source labels in
`build_species_list.py`. Again 45 passed + 2 skipped offline and 47 passed with S3; `--help` shows the same defaults;
`build()` of `build_species_list.py` was run once with stubbed network calls.

### Step 11: Bundled EU marine AOIs (2026-12-02)

Task: research openly licensed boundary datasets for the EU marine realm and bundle ready-to-use polygon AOIs, from
single MPAs to the European scale, with a reproducible build script. Follow-up request: include all EU AOIs of each
kind, in one sub-folder per category.

1. **Research.** Sources checked for publisher, version, licence, redistribution and script access (notes in
   `data/aoi/README.md`): EEA MSFD regions and subregions v2 (CC BY 4.0; EEA servers were down, the same data are
   served by the EMODnet WFS `emodnet:reportingunits`); OSPAR ODIMS regions and maritime area (CC0); HELCOM MADS
   sub-basins (free use citing HELCOM); EMODnet Barcelona/Bucharest convention areas (CC BY 4.0); ICES ecoregions
   (CC BY 4.0); Marine Regions IHO v3 and EEZ v12 (CC BY 4.0); Natura 2000 end 2024 via EMODnet (CC BY 4.0, the same
   service as `BAT-Policy/fetch_aois.py`); the MPA Europe study area, published in `iobis/mpaeu_studyarea` (MIT).
   Not bundled: WDPA/Protected Planet (terms forbid redistribution) and GFCM GSAs (no licence found).
2. **Select.** 468 AOIs: the study area; 13 MSFD; 26 regional-sea convention areas and subregions; 17 ICES ecoregions;
   29 IHO sea areas; the EEZ of each coastal EU member state (+ Azores, Madeira, Canaries) and their union; and
   every Natura 2000 site ≥ 50 % marine covering ≥ 10 cells of the 0.05° grid (356 of 504 candidates).
3. **Build.** `build_aois.py` (settings block, CLI + `MPA_AOI_*` env, exit codes 0/1/2/3): download (cached) →
   select → EPSG:4326 → `make_valid` → dissolve → simplify (0.01° / 0.005° / 0.002°) → drop sub-quarter-cell slivers
   → round → one GeoJSON per AOI in `data/aoi/<category>/` with source, licence and attribution properties, plus
   `aois.csv` (area km², grid cells, bbox, source, licence). About 50 minutes in the image, mostly dissolving the
   large regions. Two bugs found while building were fixed (MSFD `id` field dropped by the GeoJSON reader; GeoServer
   reading `id IN (…)` as a feature-id filter).
4. **Verify.** Image 1.01 → 1.02 GB (+8.75 MB of AOIs); offline tests 47 passed + 2 skipped (new
   `tests/test_bundled_aois.py`); 10 real S3 runs on bundled AOIs (OSPAR region, MSFD subregion current and SSP2-4.5,
   HELCOM basin, Irish EEZ, IHO Norwegian Sea, study area, two Natura 2000 sites incl. future scenarios) exit 0 and a
   missing file exits 2; `tests/validate_outputs.py`, extended to apply polygon AOIs, gives 289 PASS. Script:
   `run_aoi_validation.sh`; outputs in `validation_runs_20261202_aoi/`; numbers in VALIDATION.md.

### Step 12: R script that fits the SDM: `mpa_sdm_analysis.R` (2026-12-11)

Task: one R script in this BAT that runs the SDM itself for one AphiaID, forked from the upstream pipeline
(`BIO-MPA-mpaeu_sdm-main`) and using `obissdm` (`BIO-MPA-mpaeu_msdm-main`). Outputs must use the bucket's layout and
names, so `mpa_sdm_analysis.py --base-url` can analyse them. Laptop scale; BAT conventions; a real run, compared with
the published layers.

1. **Read** `DOCS-obissdm_mpaeu_sdm.md` (this folder), `codes/model_fit.R`, `functions/model_species.R`,
   `components_model_species.R`, `codes/get_env_data.R`, `sdm_conf.yml` and the `obissdm` functions used
   (`get_env_data`, `get_envofgroup`, `mp_standardize`, `outqc_*`, `mp_prepare_data`, `get_block_grid`,
   `mp_prepare_blocks`, `sdm_multhypo`, `sdm_module_*`, `predict`, `ensemble_models`, `gen_log`).
2. **Data access checked.** WoRMS, the OBIS and GBIF APIs, the Bio-ORACLE ERDDAP and the MPA Europe source bucket
   (`sdm/source/model=mpaeu/`: Marine Realms, `wavefetch`, `distcoast`, and the pipeline's QC'd points
   `data/species/key=ID.parquet`) are all public. The sea-path distance grid is about 6 GB, so it is not used.
3. **Script** (`mpa_sdm_analysis.R`, about 1,000 lines, one file). It has a settings block, CLI + `SDMR_*` env,
   exit codes 0/1/2/3, logs on stderr, and a `taxonid={ID}_run_summary.json`. It mirrors `model_species()` step by
   step, calling `obissdm` for each step. The `mp_standardize` QC is rebuilt around the API downloads with the same
   rules. Two changes from upstream: great-circle instead of sea-path distances for the geographic outliers, and
   Bio-ORACLE instead of `xylookup` bathymetry. The kept / simplified / left-out table is in the README.
4. **Runtime** (`Dockerfile.r`): `rocker/r-ver:4.4.2` with the dated Posit snapshot 2025-02-27, so all CRAN versions
   are pinned and xgboost is 1.7.8.1, the old API that obissdm uses. `prg` and `biooracler` are pinned to commits.
   `obissdm` is installed unmodified from the vendored source through `--build-context obissdm=...`. Image: 3.16 GB.
5. **Smoke run and fixes.** A North Sea-only run (`--tuning fast`) found that `blockCV::cv_spatial_autocor` needs
   `automap` and `cowplot`, which obissdm does not declare. They were added to the image, and the run then succeeded
   in 2.4 min (only rf good: the North Sea alone truncates the niche). The analysis tool read its outputs with
   `--base-url` without changes.
6. **Validation** (`run_validation_r.sh` → `validation_runs_r_20261211/`). Seven input errors exit 2 (offline);
   an unknown AphiaID and an extent without records exit 3. Two real runs of *Sebastes norvegicus* used the North
   Atlantic extent `-80,25,55,85`, the upstream grids and current + SSP2-4.5 × 2 periods:
   - `api_natl`, today's OBIS + GBIF: 15.3 min;
   - `mpaeu_natl`, the pipeline's own QC'd points: 10.3 min.

   Both exit 0 with three good models and an ensemble. `mpa_sdm_analysis.py --base-url` analysed both (exit 0).
   `tests/compare_r_published.py` compared them with the published layers (numbers in VALIDATION.md).
7. **Result.** With the same input points the fork reproduces the published model closely: same realms, depth range,
   blocks and hypothesis; North Atlantic r = 0.91–0.97 per method; North Sea SSP2-4.5 2030–2050 change −26.7 %
   vs −24.2 % published. With today's records the niche shifts: about 6,200 new Norwegian/Barents Sea cells, and
   about 1,500 NW Atlantic cells of the 2024 snapshot are no longer returned. Agreement is then r = 0.79–0.86, and
   the North Sea change flips to +34.7 %. Remaining differences with the same points come from:
   - the bounded extent, which gives a smaller background (12,051 vs 27,246 points) and so a lower AUC;
   - random seeds in thinning, background and blocks;
   - the Bio-ORACLE layers as served today.

### Step 13: Train from scratch or with pretrained hyper-parameters (2026-12-11)

Task: make the model fit explicit in the script, and let users choose between training from scratch and using the
pretrained hyper-parameters of a model.

1. **Fit step** moved into `fit_models()`, with a header comment on how obissdm fits:
   - each grid combination is fitted on 4 of the 5 spatial folds, five times;
   - the best mean CV CBI is kept;
   - that combination is refitted on all data.
2. **`--fit-mode tune|pretrained`**, with `--params-from published|<log.json path or URL>` and
   `--pretrained-variables`.
   - `load_pretrained()` reads `model_bestparams`, `best_hypothesis` and `variables` from the published `log.json`
     or from any log, including one written by this script.
   - `pretrained_options()` reduces each grid to that one combination. obissdm still runs the 5-fold CV for it, so the
     good-model rule applies, then refits on this run's data. Model objects are not transferred.
   - xgboost `scale_pos_weight` (a stored number) becomes the rule `balanced` (≠ 1) or `equal` (1).
   - An algorithm missing from the log is tuned, with a warning.
   - The mode, source and options are recorded in `run_summary.json` (`fit`) and `log.json` (`other_details`).
3. **Bug found while testing.** The first pretrained runs failed at the first prediction (`invalid 'path'
   argument`). The new variable `pre` had overwritten the file-name prefix of the same name. It is now `ptr`.
4. **Validation** (`run_validation_r.sh`, numbers in VALIDATION.md):
   - two new input errors exit 2;
   - the published-parameter run on the pipeline's points fits in 0.9 min and takes 4.8 min in total, with maxent
     closer to the published layer (North Atlantic r 0.98 vs 0.91 tuned);
   - re-using the `api_natl` log reproduces that run.

### Step 14: Update the pretrained hyper-parameters: `--fit-mode finetune` (2026-12-11)

Task: add a fit mode that updates the pretrained hyper-parameters instead of only reusing them.

1. **`--fit-mode finetune`** starts like `pretrained`, reading `model_bestparams` and the variable set from the
   published or another `log.json`. `finetune_options()` then widens each value into a small neighbourhood, defined
   in the settings block (`FINETUNE`):
   - maxent regmult −1 … +1 in steps of 0.5, same feature class;
   - rf: the logged mtry and its neighbours;
   - xgboost depth ±1 × rounds ×0.5/1/2 × shrinkage ×0.5/1/2.

   Invalid values are dropped. The logged combination is always in the grid, so obissdm's CV selection only replaces
   it when another combination scores a better mean CV CBI on this run's folds. The start and the result are stored
   in `run_summary.json` (`fit.pretrained_params`, `fit.chosen_params`).
2. **Validation** (`mpaeu_natl_finetune`: pipeline points, published parameters as the start):
   - exit 0 in 8.0 min, of which 4.1 min fitting (5 + 2 + 27 combinations);
   - all three algorithms updated, with higher CV CBI than `pretrained`;
   - North Sea SSP2-4.5 2030–2050 change −22.8 % vs published −24.2 %.

   Numbers in VALIDATION.md.

### Step 15: ESM for rare species in both tools (2026-12-11)

Task: fit the ensemble of small models (ESM) in `mpa_sdm_analysis.R`, read it in the Python tools, then update the
diagram.

1. **R** (`--esm auto|never|only`, `--esm-min-points 10`).
   - With 10–29 fit points (`auto`) the run takes the ESM path (`run_esm`). It shares QC, environment, fitting
     region, thinning, background points and blocks with the full models.
   - Like upstream `model_species_esm.R`, it uses the first hypothesis only and relaxes the coastal check to
     ≥ 10 points.
   - `fit_esm` mirrors `obissdm::sdm_module_esm`: one Maxent model per variable pair, Somers' D scores, pairs < 0
     dropped. It is written as a loop so that `--fit-mode pretrained|finetune` can apply the published per-pair
     parameters (`model_bestparams$esm`).
   - A model is good when the score-weighted mean CV CBI is ≥ 0.3. The ESM map is the score-weighted mean of the
     pair predictions (`method=esm`).
   - Also written: the `esm` threshold row, the mask, CV/full/parts/importance metrics, and a `log.json` in the
     published layout (`model_good = 1`).
2. **Python.** `MODELS` gains `esm` (file token and threshold row `esm`), so `mpa_sdm_analysis.py` and
   `mpa_sdm_ssp_analysis.py` accept `--model esm`. Two new offline tests: URL building, and an end-to-end run on a
   synthetic ESM layer whose threshold comes from the `esm` row. 49 passed, 2 skipped.
3. **Validation.** *Escharina alderi* (AphiaID 111514), ESM-only in the bucket with 29 published fit points; NE
   Atlantic extent `-20,45,15,70`.
   - **Pipeline points, tuned and pretrained:** within each model's own fitting-region mask, the maps correlate with
     the published ESM at r = 0.89 / 0.88 around Scotland and 0.85 / 0.84 over the NE Atlantic. Thinning kept 10 of
     the 29 points (published: 29); the Mantel correlogram behind the thinning is random.
   - **Today's records:** 53 fit points, so `--esm auto` fitted the full models (only maxent good). An `--esm only`
     run was added as well.
   - **Python:** the analyses of all three ESM runs and of the published ESM (S3) exit 0.

   Numbers in VALIDATION.md.
4. **Diagram:** `mpa_sdm_analysis.R.drawio` has a points gate that branches to ESM; the Python diagram lists `esm`
   among the models.

## 6. Results summary

See [VALIDATION.md](./VALIDATION.md) for all numbers. In short, for *Sebastes norvegicus* (ensemble, P10 = 71):

- North Sea (`-4,51,9,61`): 147,756 km² suitable today; −24.16 % under SSP2-4.5 by 2030–2050; −98.79 % under
  SSP5-8.5 and −99.05 % under SSP4-6.0 by 2080–2100.
- European extent: 1,961,243 km² today; losses are partly offset by gains elsewhere (SSP1-2.6 by 2080–2100: +9.26 %;
  SSP5-8.5: −32.57 %).
- The scenarios are not ordered by severity: SSP4-6.0 is more severe than SSP5-8.5 in some runs. This is in the
  published layers, not a tool issue.
- Every statistic was confirmed by an independent re-read of the source data, geodesic areas and GDAL statistics.
- Refitting with `mpa_sdm_analysis.R` (Step 12) on the pipeline's own points reproduces the published layers closely.
  Over the North Atlantic, r = 0.97 (ensemble); in the North Sea, SSP2-4.5 2030–2050 gives −26.7 % vs −24.2 %
  published. With today's OBIS/GBIF records the result differs markedly (+34.7 %), because the occurrence data have
  changed since the 2024 snapshot.

## 7. Open points and possible follow-ups

- Use the irregular study-area polygon for `europe` instead of the rectangular extent. The polygon is now bundled
  (`data/aoi/study_area/mpaeu_study_area.geojson`); `europe` still means the rectangle, to keep earlier results stable.
- Run the `rf` / `xgboost` models against S3 (so far tested offline / by URL building only). Polygon AOIs were run
  against S3 on 2026-12-02 (Step 11).
- Bundled AOIs: add national MPAs outside Natura 2000 (EMODnet `marineprotectedareas`, CC BY 4.0) or the OSPAR MPA
  network if needed; re-check the MSFD layer against the EEA download once the EEA services are back.
- Read the current layer and mask once in the SSP runner instead of once per future run.
- A smaller image without geopandas/pyarrow for bbox-only use.
- Re-fitting many species, or global/bootstrap outputs, still needs the upstream R pipeline on a compute cluster.
  `mpa_sdm_analysis.R` covers one species on a bounded extent (no MESS/SHAPE, bootstrap or post-evaluation).
- `src/BAT-Policy/run_sdm_batch.py` still lists ESM-only taxa as not modelled; it could now pass `--model esm`.
- `mpa_sdm_analysis.R`: optionally use the published sea-path distance grid for the
  geographic outliers; offline unit tests for the R helpers.
- An Argo manifest (`argo-manifest` skill) for BMD workflows.

## 8. Reproduce

```powershell
cd C:\DockerShare\BATs\src\BAT-SDM_MPAEU
docker build -f Dockerfile.py -t bmd-bat-sdm-mpaeu:1.0.0 .
```

```powershell
docker run --rm --name bmd-bat-sdm-mpaeu --network none --entrypoint python -w /app bmd-bat-sdm-mpaeu:1.0.0 -m pytest -q
```

```powershell
bash run_validation_py.sh
```

```powershell
bash run_all_scenarios_py.sh scenario_runs_new 151324 ensemble
```

```powershell
# R model run (Step 12): build the R image, then validate (about 30 min; REUSE_RUNS=1 keeps finished model runs)
docker build -f Dockerfile.r --build-context obissdm=../BIO-MPA-mpaeu_msdm-main -t bmd-bat-sdm-mpaeu-r:1.0.0 .
bash run_validation_r.sh validation_runs_r_new
```
