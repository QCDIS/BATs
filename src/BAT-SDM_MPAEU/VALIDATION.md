# Validation record

**Date:** 2026-11-30
**Host:** Windows 11, Docker Desktop 28.5.1
**Image:** `bmd-bat-sdm-mpaeu:1.0.0` (1.01 GB)
**Test species:** AphiaID 151324, *Sebastes norvegicus*; licence CC-BY-NC
**Defaults used:** model `ensemble`, mask `fit_region_max_depth`, threshold `p10`
**Result: all checks passed.**

> **File names (2026-12-11):** the Python tool's files were renamed to `Dockerfile.py`, `run_validation_py.sh`,
> `run_aoi_validation_py.sh` and `run_all_scenarios_py.sh` (the R refit uses `Dockerfile.r` / `run_validation_r.sh`).
> The records below keep the names that were used when each run was made.

Every `docker run` uses `--rm --name bmd-bat-sdm-mpaeu`, so the container has the same name as the image; the commands below leave this out for brevity. After the last validation run, `docker ps -a` showed no leftover containers.

**Latest re-run:** 2026-11-30, about 10:44 UTC, with named containers (7 `docker run` calls in `run_validation.sh`).
- Build: exit 0.
- pytest: 31 passed (online) and 29 passed + 2 skipped (offline).
- Real runs: all exit 0. The error cases exit with 3/3/2/2/2.
- Output checks: 191 PASS, "ALL CHECKS PASSED".
- Leftover containers: 0.
- Every statistic below is identical to the earlier run.

**Re-run into a new folder:** 2026-11-30 11:51 UTC, command `bash run_validation.sh validation_runs_20261130T115116Z`. Outputs are in `validation_runs_20261130T115116Z/`, and `validation_runs/` was left untouched.
- Build: exit 0.
- pytest: 31 passed (online) and 29 passed + 2 skipped (offline).
- Real runs: all 5 exit 0. The error cases exit with 3/3/2/2/2.
- Output checks: 191 PASS, "ALL CHECKS PASSED".
- Leftover containers: 0.
- Compared with `validation_runs/`: the `statistics`, `change`, `statistics_current`, `threshold` and `grid` sections of every `summary.json` are identical, and `cur_full/suitability_cog.tif` is byte-identical.

All commands are in `run_validation.sh`, run from Git Bash. Its full output is in
`validation_runs/commands_and_results.txt`, and the per-run logs and outputs are in `validation_runs/`.

## 0. Pre-check: real S3 layout

```
aws s3 ls --no-sign-request s3://obis-maps/sdm/species/taxonid=151324/ --recursive
```

- Prediction files are named `predictions/taxonid=151324_model=mpaeu_method={ensemble|maxent|rf_classification_ds|xgboost}_scen={current|ssp126..ssp585_dec50|dec100}_cog.tif`.
- The mask file is `predictions/..._what=mask_cog.tif`, with 7 named bands.
- The thresholds file is `metrics/..._what=thresholds.parquet`. Its model rows are `maxent`, `rf`, `xgboost` and `ensemble`, and the values are on a 0–1 scale.
- This confirms the Python notebook's `sdm/species` + `_what=mask_cog.tif`. The R notebook's `results/species` + `_mask_cog.tif` is wrong.
- Probing the rasters with rasterio gave: global 7200×3600 at 0.05°, EPSG:4326, **uint8 on a 0–100 scale, nodata 255**, overviews 2/4/8.
- The file names have no depth token.

## 1. Build

| Command | Result |
|---|---|
| `docker build -t bmd-bat-sdm-mpaeu:1.0.0 .` | exit 0 |

## 2. pytest inside the container

| Command | Result |
|---|---|
| `docker run --rm --entrypoint python -w /app -e MPA_RUN_INTEGRATION=1 bmd-bat-sdm-mpaeu:1.0.0 -m pytest -v` | **31 passed** (29 unit + 2 S3 integration) |
| `docker run --rm --network none --entrypoint python -w /app bmd-bat-sdm-mpaeu:1.0.0 -m pytest -q` | **29 passed, 2 skipped** (offline; the integration tests skip themselves) |

The unit tests cover:
- parameter parsing: CLI, environment variables, precedence, bad values, and a bbox starting with a minus sign
- URL building, including the `rf` → `rf_classification_ds` mapping
- the bbox, keyword and GeoJSON AOI options
- cell areas: the sum over the globe equals the WGS84 surface area of 510,065,621.7 km²
- the statistics and change identities on synthetic arrays
- window snapping
- end-to-end runs against a synthetic local mirror of the bucket layout (current, future+change, polygon AOI)
- the exit codes for an unknown taxon, an unpublished model and a bad bbox

## 3. Real analyses (taxon 151324)

North Sea bbox = `-4,51,9,61`. "Full" = the default `europe` extent `-41,20,47,89`.

| Run | Command args | Exit | Grid (w×h) | n cells | mean | median | SD | P10 thr | suitable km² |
|---|---|---|---|---|---|---|---|---|---|
| cur_northsea | `--taxonid 151324 --scenario current --aoi -4,51,9,61` | 0 | 260×200 | 33,698 | 56.09 | 57 | 18.19 | 71 | 147,756 |
| cur_full | `--taxonid 151324 --scenario current` | 0 | 1760×1380 | 828,206 | 36.41 | 35 | 28.80 | 71 | 1,961,243 |
| ssp245_northsea | `... --scenario ssp245 --decade dec50 --aoi -4,51,9,61` | 0 | 260×200 | 33,698 | 56.36 | 54 | 14.22 | 71 | 112,061 |
| ssp245_full | `... --scenario ssp245 --decade dec50` | 0 | 1760×1380 | 828,206 | 43.09 | 51 | 28.05 | 71 | 1,776,817 |
| env_only_maxent_ssp585 | env `MPA_TAXONID=151324 MPA_MODEL=maxent MPA_SCENARIO=ssp585 MPA_DECADE=dec100 MPA_AOI=-4,51,9,61` | 0 | 260×200 | 33,698 | 38.91 | 35 | 16.02 | 38 | 246,563 |

Each run took 5–12 s in total, of which about 1–2 s is container start. Only the windowed blocks were fetched.

Change against current. All areas are in km² and computed on the cells valid in both layers:

| Run | current | future | gain | loss | stable | gain+stable | loss+stable | % change |
|---|---|---|---|---|---|---|---|---|
| ssp245_northsea | 147,756 | 112,061 | 35,291 | 70,986 | 76,770 | 112,061 ✔ | 147,756 ✔ | −24.16 |
| ssp245_full | 1,961,243 | 1,776,817 | 966,446 | 1,150,872 | 810,372 | 1,776,817 ✔ | 1,961,243 ✔ | −9.40 |
| maxent ssp585 dec100 (North Sea) | 377,702 | 246,563 | 36,080 | 167,219 | 210,483 | 246,563 ✔ | 377,702 ✔ | −34.72 |

The current suitable area in the future runs (147,756 / 1,961,243) is identical to the stand-alone current runs.

## 4. Output checks (`tests/validate_outputs.py`, run in the container against all 5 runs)

**191 checks, all PASS, exit 0.** For every run, the checker confirms:

- **Files:** all expected files exist and are non-empty: `suitability_cog.tif`, `binary_cog.tif`, `summary.json`, `summary.csv`, `quicklook.png`, plus `change_cog.tif` for future runs.
- **GeoTIFFs:**
  - Every GeoTIFF opens and has CRS **EPSG:4326**.
  - The bounds lie inside the AOI: `(-4.0, 51.0, 9.0, 61.0)` and `(-41.0, 20.0, 47.0, 89.0)` exactly.
  - The files are tiled COGs; the full-extent ones have overviews `[2, 4]`.
- **Value ranges:**
  - suitability in [0, 100] (for example, min 24 / max 90 in the North Sea, 0 / 97 for ssp245 full)
  - binary in {0, 1}
  - change in {0, 1, 2, 3}
  - the value scale is confirmed as **0–100 integers**, not 0–1
- **Statistics:** mean, median, SD, valid area and suitable area are all non-NaN. Every change field is non-NaN.
- **Area identities:**
  - gain + stable = future area, and loss + stable = current area (rel_tol 1e-9).
  - The future area on the common cells equals the scenario's own suitable area.
- **Independent recomputation:**
  - The checker re-reads the *source* COG and mask straight from S3 with its own window code. It then recomputes n_cells, mean and median, which are **identical**.
  - It recomputes the suitable area from **pyproj `Geod` polygon areas** on the WGS84 ellipsoid, rather than the tool's closed-form formula. Example: 147,756.429 vs 147,756.440 km², rel diff 7.7e-8.
  - `suitability_cog.tif` is **pixel-identical** to the masked source window.

As a further cross-check, GDAL's own `ComputeStatistics` (rasterio `statistics(approx=False)`, the same computation as `gdalinfo -stats`) was run on each `suitability_cog.tif`. It matches the tool exactly:

| Run | tool mean / SD | GDAL mean / SD |
|---|---|---|
| cur_northsea | 56.0857 / 18.1906 | 56.0857 / 18.1906 |
| cur_full | 36.4063 / 28.7975 | 36.4063 / 28.7975 |
| ssp245_northsea | 56.3636 / 14.2195 | 56.3636 / 14.2195 |
| ssp245_full | 43.0932 / 28.0483 | 43.0932 / 28.0483 |
| maxent ssp585 | 38.9061 / 16.0203 | 38.9061 / 16.0203 |

The `ssp245_northsea/quicklook.png` was inspected visually. It shows plausible suitability, with loss concentrated in the northern North Sea and gain along the shelf edges.

## 5. Error handling

| Case | Command | Exit | Message |
|---|---|---|---|
| Unknown AphiaID (CSV check) | `--taxonid 999999999` | **3** | `AphiaID 999999999 is not in the MPA Europe species list (species-details.csv); no published model exists for it` |
| Unknown AphiaID, CSV skipped (S3 404) | `--taxonid 999999999 --species-csv none` | **3** | `no published model for AphiaID 999999999: https://obis-maps.s3.amazonaws.com/.../taxonid=999999999_model=mpaeu_what=log.json not found` |
| Invalid bbox | `--taxonid 151324 --aoi 10,50,5,60` | **2** | `bbox must satisfy minx<maxx and miny<maxy` |
| Invalid model via env | `-e MPA_TAXONID=151324 -e MPA_MODEL=glm` | **2** | `model='glm' not in ['ensemble', 'maxent', 'rf', 'xgboost'] (check MPA_MODEL)` |
| No parameters | (none) | **2** | `taxonid is required (--taxonid or MPA_TAXONID)` |

## Issues found and fixed during validation

1. **Bbox starting with a minus sign.** argparse read `--aoi -4,51,9,61` as a flag and exited with 2.
   - Fixed by gluing `--aoi`/`--threshold` to their value.
   - Covered by a new unit test.
2. **`CMD ["--help"]` in the Dockerfile.** An env-only run (no CLI args) printed help and **exited 0 without validating**. For example, `MPA_MODEL=glm` returned 0.
   - Fixed by removing the CMD. Env-only runs now execute, and a bad value exits with 2.
3. **One extra row at the top of the window.** The published grid origin is 89.9999985 rather than 90, so the outputs ended at 61.05 instead of 61.0.
   - Fixed by snapping with a tolerance of 1/1000 of a cell. The bounds are now exact.
4. **Spherical cell areas.** The first version used authalic-sphere cell areas, which were 0.5–0.7% below the WGS84 geodesic areas.
   - Fixed by switching to the exact ellipsoidal zone-area formula, which now agrees with pyproj to under 1e-7.

## Not covered / known limitations

- Only taxon 151324 was run against S3. The `rf` and `xgboost` models and the other scenarios share the same code path, and the URL building for them is unit-tested.
- The polygon AOI was tested offline only, with a synthetic GeoJSON. No polygon run was made against S3.
- `europe` is the rectangular extent `-41,20,47,89`, not the irregular study-area polygon.
- The image is 1.01 GB. geopandas and pyarrow are the bulk of it; dropping polygon AOIs would shrink it.
- The integration tests need internet access and are opt-in via `MPA_RUN_INTEGRATION=1`.

## All SSP scenarios (taxon 151324, ensemble, mask `fit_region_max_depth`, P10 = 71)

**Command:** `bash run_all_scenarios.sh scenario_runs_20261130_all_ssp 151324 ensemble`, with named containers `bmd-bat-sdm-mpaeu`.
**Run time:** 2026-11-30 11:53–11:57 UTC.
**Output folder:** `scenario_runs_20261130_all_ssp/`. It holds one sub-folder per run with COGs, JSON/CSV and a PNG; `<run>.log`; `validate_outputs.log`; `all_scenarios_summary.csv` (combined); and `commands_and_results.txt`.

**Results:**
- All **22 runs exit 0**: 11 per area (current + 5 SSPs × dec50/dec100), on the North Sea `-4,51,9,61` and on `europe`.
- `tests/validate_outputs.py` over all 22 runs: **789 PASS, 0 FAIL**. This covers files, CRS and bounds, value ranges, no NaN, the gain/loss/stable identities, the independent S3 re-read and the geodesic area check.
- No containers were left behind.

Suitable area (km²) and change against current:

| Scenario | North Sea area | NS gain | NS loss | NS % | Europe area | EU gain | EU loss | EU % |
|---|---|---|---|---|---|---|---|---|
| current | 147,756 | – | – | – | 1,961,243 | – | – | – |
| ssp126 dec50 | 137,171 | 41,570 | 52,155 | −7.16 | 2,067,475 | 1,071,262 | 965,031 | +5.42 |
| ssp126 dec100 | 118,369 | 40,321 | 69,709 | −19.89 | 2,142,765 | 1,190,699 | 1,009,178 | +9.26 |
| ssp245 dec50 | 112,061 | 35,291 | 70,986 | −24.16 | 1,776,817 | 966,446 | 1,150,872 | −9.40 |
| ssp245 dec100 | 56,456 | 11,450 | 102,750 | −61.79 | 1,846,518 | 1,155,057 | 1,269,783 | −5.85 |
| ssp370 dec50 | 116,821 | 39,263 | 70,198 | −20.94 | 1,510,031 | 725,057 | 1,176,269 | −23.01 |
| ssp370 dec100 | 19,631 | 5,183 | 133,308 | −86.71 | 1,402,951 | 916,295 | 1,474,588 | −28.47 |
| ssp460 dec50 | 61,751 | 9,712 | 95,718 | −58.21 | 1,659,845 | 830,867 | 1,132,265 | −15.37 |
| ssp460 dec100 | 1,401 | 548 | 146,903 | −99.05 | 1,678,448 | 1,202,401 | 1,485,196 | −14.42 |
| ssp585 dec50 | 79,640 | 18,506 | 86,623 | −46.10 | 1,587,397 | 864,981 | 1,238,828 | −19.06 |
| ssp585 dec100 | 1,790 | 92 | 146,058 | −98.79 | 1,322,530 | 964,767 | 1,603,481 | −32.57 |

The ssp245 dec50 rows match the earlier validation runs exactly.

**Observations:** these describe the published data, not tool issues.
- In the North Sea, suitable habitat for *S. norvegicus* almost disappears by 2100 under ssp460 and ssp585.
- Over the whole European extent, losses are partly offset by gains elsewhere, and ssp126 even shows a net gain.
- ssp460 is more severe than ssp585 for dec50 in the North Sea and for dec100 across Europe. That is what the published layers contain; the scenarios are not ordered monotonically.

## Bundled AOI library (`data/aoi/`, 2026-12-02)

**Build:** `build_aois.py` in the image (`docker run --rm --entrypoint python -v ${PWD}:/work -w /work bmd-bat-sdm-mpaeu:1.0.0 build_aois.py`), 14:19–15:05 UTC, exit 0.
It wrote 468 AOIs in 7 category folders (8.8 MB) and `aois.csv`:

| Folder | AOIs | Size |
|---|---|---|
| `study_area/` | 1 | 248 KB |
| `msfd/` | 13 | 1.4 MB |
| `regional_seas/` | 26 | 1.8 MB |
| `ices_ecoregions/` | 17 | 1.2 MB |
| `iho_sea_areas/` | 29 | 1.0 MB |
| `eez/` | 26 | 1.2 MB |
| `natura2000/` | 356 (of 504 candidates ≥ 50 % marine and ≥ 100 km²; 148 skipped with < 10 SDM grid cells; 10–3,415 cells, median 28) | 1.9 MB |

Every file was read with the tool's own `resolve_aoi()`: all 468 are valid (Multi)Polygons in EPSG:4326 whose
bounds match the index.

**Image:** `docker build` exit 0; `bmd-bat-sdm-mpaeu:1.0.0` 1.01 GB → **1.02 GB** (`docker image inspect` size
234,833,285 → 237,281,563 bytes; `/app/data/aoi` is 8.75 MB uncompressed).

**Offline tests** (`--network none`): **47 passed, 2 skipped** (baseline 45 + 2; new `tests/test_bundled_aois.py`:
index ↔ files, licence/attribution present, every AOI loads as a valid polygon with the indexed bbox).

**Real runs** (S3, taxon 151324 *Sebastes norvegicus*, ensemble, mask `fit_region_max_depth`, P10 = 71;
`data/aoi` mounted read-only at `/aoi`). Command: `bash run_aoi_validation.sh validation_runs_20261202_aoi`
(the outputs in `validation_runs_20261202_aoi/` were produced with the same script before it was copied into the BAT
folder; full log in `commands_and_results.txt`).

| Run | `--aoi` | Exit | Cells | Valid area km² | Mean | Suitable km² | Change vs current |
|---|---|---|---|---|---|---|---|
| ospar_ii_current | `regional_seas/ospar_region_ii_greater_north_sea.geojson` | 0 | 44,049 | 747,633 | 56.51 | 205,232.0 | |
| msfd_ans_current | `msfd/msfd_ans_greater_north_sea.geojson` | 0 | 22,462 | 385,166 | 58.40 | 118,272.8 | |
| msfd_ans_ssp245 | same, `--scenario ssp245 --decade dec50` | 0 | 22,462 | 385,166 | 58.35 | 100,542.9 | gain 15,078.6, loss 32,808.5, −14.99 % |
| helcom_bornholm | `regional_seas/helcom_sea007_bornholm_basin.geojson` | 0 | 633 | 11,258 | 32.00 | 0.0 | |
| eez_irl_current | `eez/eez_irl.geojson` | 0 | 21,840 | 409,922 | 42.02 | 11,101.8 | |
| iho_norwegian_sea | `iho_sea_areas/iho_norwegian_sea.geojson` | 0 | 123,504 | 1,398,769 | 57.40 | 503,140.4 | |
| mpaeu_study_area | `study_area/mpaeu_study_area.geojson` | 0 | 428,208 | 5,558,289 | 43.31 | 1,109,813.5 | |
| n2k_NL2008001 | `natura2000/NL2008001.geojson` (Doggersbank) | 0 | 271 | 4,809 | 30.77 | 0.0 | |
| n2k_NL2008001_ssp585 | same, `--scenario ssp585 --decade dec100` | 0 | 271 | 4,809 | 29.11 | 0.0 | current 0 → `pct_change` None |
| n2k_FR5302015_ssp245 | `natura2000/FR5302015.geojson` (Mers Celtiques – Talus du golfe de Gascogne) | 0 | 2,707 | 56,602 | 19.77 | 0.0 | current 0 → `pct_change` None |
| bad_aoi_missing | `/aoi/does_not_exist.geojson` | **2** | | | | | `AOI file not found` |

Each run took 7–12 s. The suitable area is 0 in the two Natura 2000 sites and the Bornholm Basin because the ensemble
P10 threshold (71) is not reached there; their mean suitability is 20–32. The MSFD Greater North Sea polygon gives
118,273 km² suitable, against 147,756 km² for the `-4,51,9,61` rectangle used elsewhere in this record (different areas).

**Independent output checks** (`tests/validate_outputs.py`, now applying polygon AOIs from `VALIDATE_AOI_DIR=/aoi`):
**289 PASS, 0 FAIL, "ALL CHECKS PASSED"** for the 10 runs. For every run the cell count, mean, median, geodesic suitable
area (pyproj) and the pixel identity of `suitability_cog.tif` with the polygon-masked source window agree with the tool.

Validator changes made for polygon AOIs: (1) the AOI polygon is read from the GeoJSON (without geopandas) and applied
with the cell-centre rule; (2) output bounds may extend up to one cell beyond a polygon's bbox, because the tool snaps
the read window outward to whole cells; (3) `pct_change` must be `None` when the current suitable area is 0. A first
pass without (2) and (3) reported 21 FAILs, all from these two expectations, with every statistic matching.

During the build, two issues were found and fixed in `build_aois.py`: the MSFD code field `id` was dropped by the
GeoJSON reader (now parsed with `GeoDataFrame.from_features`), and GeoServer read `id IN (…)` as a feature-id filter
(now `id = … OR …`).

## R model run (`mpa_sdm_analysis.R`, 2026-12-11)

The script was called `mpaeu_sdm_run.R` when these runs were made and was renamed to `mpa_sdm_analysis.R` afterwards
(same code). The logs, `log.json` and `run_summary.json` files in `validation_runs_r_20261211/` keep the old name.

**Date:** 2026-12-11. **Host:** Windows 11, Docker Desktop 28.5.1. **Image:** `bmd-bat-sdm-mpaeu-r:1.0.0`
(3.16 GB, built from `Dockerfile.r`; R 4.4.2, CRAN snapshot `p3m.dev/cran/__linux__/noble/2025-02-27`; obissdm 1.2.0,
terra 1.8.29, sf 1.0.19, maxnet 0.1.4, randomForest 4.7.1.2, xgboost 1.7.8.1, blockCV 3.1.5, biooracler 1.0.0,
robis 2.11.3, rgbif 3.8.1, worrms 0.4.3, predicts 0.1.17, modEvA 3.30, isotree 0.6.1.4, rfishbase 5.0.1).
**Species:** AphiaID 151324, *Sebastes norvegicus* (WoRMS: accepted, group `others`; mode of life `pelagic` →
`depthsurf`, the same `hab_depth` as the published `log.json`).

Commands: `run_validation_r.sh` (Git Bash), run as `REUSE_RUNS=1 WORK_DIR=<cache> bash run_validation_r.sh
validation_runs_r_20261211`. Full output: `validation_runs_r_20261211/commands_and_results.txt`; per-run logs, outputs
and `taxonid=151324_run_summary.json` in the same folder. The `api_natl` run was made with the same arguments just
before the script's final version and reused by it (its log ends with `exit=0 runtime_s=923`). `mpaeu_natl` was run
by the script (`exit=0 runtime_s=624`). The derived steps (errors, analysis, comparison) were then re-run cleanly with
both runs reused.

**Result: all checks passed.** Build exit 0. Error cases exit as documented. Both real runs exit 0, with three good
models and an ensemble. All 5 analyses with `mpa_sdm_analysis.py --base-url` exit 0. The comparison script exits 0.

### Error handling

| Case | Exit | Message (stderr) |
|---|---|---|
| no arguments (offline) | 2 | `--taxonid is required and must be a positive AphiaID` |
| `--extent 10,50,5,60` | 2 | `--extent: need -180 <= xmin < xmax <= 180 and -90 <= ymin < ymax <= 90` |
| `--scenarios ssp999` | 2 | `--scenarios: unknown ssp999` |
| `--algorithms glm` | 2 | `--algorithms: comma list of maxent,rf,xgboost` |
| `--hab-depth deep` | 2 | `--hab-depth: auto, depthsurf or depthmean` |
| `--bogus 1` | 2 | `unknown option --bogus` |
| `--fit-mode guess` | 2 | `--fit-mode: tune or pretrained` (now `tune, pretrained or finetune`) |
| `--esm maybe` | 2 | `--esm: auto, never or only` |
| `--fit-mode pretrained --params-from /no/log.json` | 2 | `--params-from: 'published', a URL or an existing log.json` |
| env `SDMR_DECADES=dec75` | 2 | `--decades: use all or a comma list of dec50,dec100` |
| `--taxonid 999999999` | 3 | AphiaID not found in WoRMS (7 s) |
| `--extent=10,35,12,37` (no records) | 3 | `no_data: 0 fit points (< 30) inside the extent` (40 s) |

### Real runs (North Atlantic extent `-80,25,55,85`, upstream grids, current + SSP2-4.5 dec50 + dec100)

| | `api_natl` (today's OBIS + GBIF) | `mpaeu_natl` (pipeline's QC'd points) | Published model (`log.json`, 2025-05-22) |
|---|---|---|---|
| Records → QC | OBIS 18,082 + GBIF 9,444 → 10,948 after dedup → 6,901 fit + 14 eval cells (111 moved from land, 3 geographic outlier cells, 0 bathymetry) | 2,161 fit + 15 eval cells (file) | 2,161 fit + 15 eval |
| Fit points after SAC thinning | 242 | 465 | 461 |
| Background points | 14,390 | 12,051 | 27,246 |
| Realms (`ecoregions_included`) | 3, 4, 6, 8, 11, 18 | 3, 4, 6, 8, 11, 18 | 3, 4, 6, 8, 11, 18 |
| Depth range (m) | −4,514 to 0 | −3,527 to 0 | −3,527 to 0 |
| Block size | 20° | 20° | 20° |
| Best hypothesis | `complexity` (+ rugosity) | `basevars` | `basevars` |
| Mean CV CBI maxent / rf / xgboost | 0.875 / 0.875 / 0.688 | 0.751 / 0.831 / 0.744 | 0.755 / 0.895 / 0.813 |
| Mean CV AUC maxent / rf / xgboost | 0.754 / 0.765 / 0.756 | 0.724 / 0.717 / 0.727 | 0.861 / 0.874 / 0.866 |
| Good models | maxent, rf, xgboost + ensemble | maxent, rf, xgboost + ensemble | maxent, rf, xgboost + ensemble |
| P10 maxent / rf / xgboost / ensemble | 0.32 / 0.74 / 0.59 / 0.61 | 0.46 / 0.74 / 0.53 / 0.58 | 0.38 / 0.80 / 0.71 / 0.71 |
| Runtime | 15.3 min | 10.3 min | 143 min to post-evaluation, 11 scenarios, global (server) |

Chosen maxent settings: `api_natl` features `h`, regmult 2 (the published choice); `mpaeu_natl` features `lq`, regmult 4.
Output per run: 12 prediction COGs (4 methods × 3 scenarios, uint8, nodata 255, ensemble 2 bands), the 7-band mask,
14 metrics parquets, `fitocc.parquet`, `log.json` and the run summary: 17 MB (`api_natl`) and 11 MB (`mpaeu_natl`) with `--save-models false`.

### Outputs read by `mpa_sdm_analysis.py --base-url` (North Sea `-4,51,9,61`, mask `fit_region_max_depth`, P10)

| Analysis | Exit | Threshold | Mean suitability | Suitable km² | Change vs current |
|---|---|---|---|---|---|
| `api_natl` ensemble current | 0 | p10 0.61 | 49.4 | 178,717 | — |
| `api_natl` ensemble SSP2-4.5 2030–2050 | 0 | p10 0.61 | 53.6 | 240,762 | +34.7 % |
| `api_natl` maxent SSP2-4.5 2080–2100 | 0 | p10 0.32 | 68.2 | 573,884 | 0.0 % (all cells above P10) |
| `mpaeu_natl` ensemble SSP2-4.5 2030–2050 | 0 | p10 0.58 | 42.7 | 126,918 | −26.7 % |
| published ensemble SSP2-4.5 2030–2050 (S3) | 0 | p10 0.71 | 56.4 | 112,061 | −24.2 % |

### Comparison with the published layers (`tests/compare_r_published.py`)

Cells valid in both grids, no mask; binary maps at each side's own P10. Full table, including each side's own
`fit_region_max_depth` mask, in `commands_and_results.txt` and `compare_*/compare.csv`.

North Atlantic (`-80,25,55,85`, 1,910,882 cells), current:

| Method | `mpaeu_natl` Pearson / Spearman | `mpaeu_natl` Jaccard / kappa | `api_natl` Pearson / Spearman | `api_natl` Jaccard / kappa |
|---|---|---|---|---|
| ensemble | 0.970 / 0.952 | 0.752 / 0.839 | 0.859 / 0.884 | 0.480 / 0.603 |
| maxent | 0.911 / 0.943 | 0.736 / 0.783 | 0.832 / 0.882 | 0.587 / 0.606 |
| rf | 0.968 / 0.967 | 0.572 / 0.714 | 0.861 / 0.856 | 0.282 / 0.413 |
| xgboost | 0.962 / 0.960 | 0.805 / 0.871 | 0.828 / 0.859 | 0.503 / 0.611 |

SSP2-4.5 (North Atlantic, ensemble): `mpaeu_natl` r = 0.968 (2030–2050) and 0.964 (2080–2100); `api_natl` 0.804 and
0.789.

North Sea (`-4,51,9,61`, 33,698 cells), ensemble: `mpaeu_natl` r = 0.886 (current), 0.924 (2030–2050), 0.839
(2080–2100); `api_natl` 0.399, 0.418, 0.372. For `mpaeu_natl` in the North Sea, rf (r 0.95) and xgboost (0.93) agree
well. maxent does not (r −0.37 current): its values saturate there (mean 71; every North Sea cell is above its P10 of
0.46), so the correlation reflects small differences near the top of the scale.

**Why the results differ from the published layers.**

1. **Occurrence snapshot** (the main cause for `api`). Only 679 of the 0.05° cells are shared between today's QC'd
   records and the 2024 pipeline input. About 6,200 new cells are in the Norwegian/Barents Sea (median 16.8° E,
   70.8° N), and about 1,500 published cells in the NW Atlantic (median −51.5° E) are no longer returned for this
   AphiaID. This shifts the niche: SAC thinning keeps 242 points instead of 461, the `complexity` hypothesis wins, and
   the North Sea future change flips sign.
2. **Bounded extent.** The background is drawn from realms ∩ extent instead of whole realms worldwide (12,051–14,390
   vs 27,246 points). The environmental contrast is therefore smaller: CV AUC is 0.72–0.77 vs 0.86–0.87, while CBI
   is similar.
3. **Randomness.** Random draws in SAC thinning (465 vs 461), background sampling, block assignment and the rf/xgboost
   fits.
4. **Environmental layers** are downloaded today from the Bio-ORACLE ERDDAP for the extent. The published model used
   the 2024 downloads; any server-side updates since then are not checked here.
5. **Thresholds** are computed from these predictions, so P10 differs (ensemble 0.58 vs 0.71). Suitable areas
   therefore differ more than the continuous maps do.

### Pretrained hyper-parameters (`--fit-mode pretrained`, added later on 2026-12-11)

Two more runs in `run_validation_r.sh`, with the same extent and scenarios. The other runs were reused
(`REUSE_RUNS=1`), and the error cases, analyses and comparisons were re-run.

- `mpaeu_natl_pretrained`: pipeline points, `--fit-mode pretrained` with the published `log.json`;
- `api_natl_pretrained`: today's records, `--params-from` the `api_natl` run's own `log.json`.

Both exit 0, and their `mpa_sdm_analysis.py --base-url` analyses exit 0.

The first attempt of both runs failed at the first prediction (`invalid 'path' argument`). The new variable for the
pretrained log had the name `pre`, which already held the output file-name prefix. Renamed to `ptr`, rebuilt and
re-run; the results below are from that run.

| | `mpaeu_natl` (tune) | `mpaeu_natl_pretrained` | `api_natl` (tune) | `api_natl_pretrained` |
|---|---|---|---|---|
| Parameters | grid search | published log (2025-05-22) | grid search | `api_natl` log |
| Variable set | `basevars` (rf test) | `basevars` (from log) | `complexity` (rf test) | `complexity` (from log) |
| maxent | `lq`, regmult 4 | `h`, regmult 2 | `h`, regmult 2 | `h`, regmult 2 |
| rf mtry | — | `default` | `total` | `total` |
| xgboost depth / rounds / shrinkage | — | 3 / 50 / 0.1, balanced | 5 / 10 / 0.3, balanced | 5 / 10 / 0.3, balanced |
| Fit points after thinning | 465 | 463 | 242 | 242 |
| Mean CV CBI maxent / rf / xgboost | 0.751 / 0.831 / 0.744 | 0.572 / 0.777 / 0.650 | 0.875 / 0.875 / 0.688 | 0.875 / 0.813 / 0.688 |
| Model fit time | 6.3 min | 0.9 min | 7.2 min | 0.8 min |
| Run time | 10.3 min | 4.8 min | 15.3 min | 5.6 min (occurrences cached) |
| Ensemble P10 | 0.58 | 0.55 | 0.61 | 0.61 |

Pearson r with the published layers (no mask, current):

| Run | maxent North Atlantic | maxent North Sea | ensemble North Atlantic | ensemble North Sea |
|---|---|---|---|---|
| `mpaeu_natl` (tune) | 0.911 | −0.371 | 0.970 | 0.886 |
| `mpaeu_natl_pretrained` | 0.983 | 0.964 | 0.979 | 0.928 |
| `api_natl` (tune) | 0.832 | 0.417 | 0.859 | 0.399 |
| `api_natl_pretrained` | 0.832 | 0.417 | 0.860 | 0.412 |

North Sea, ensemble, SSP2-4.5 2030–2050 vs current (`mpa_sdm_analysis.py`, default mask, P10):
- `mpaeu_natl_pretrained`: −9.6 % (134,840 km² suitable);
- `api_natl_pretrained`: +31.8 %;
- for reference, `mpaeu_natl` −26.7 %, `api_natl` +34.7 %, published −24.2 %.

Findings:

- **The published hyper-parameters make maxent match the published layer** (r 0.98 / 0.96 vs 0.91 / −0.37). They are
  tuned on the published 27,246-point global background. On this bounded background the grid search prefers
  `lq`/regmult 4 instead.
- **CV CBI is lower with the published parameters** (maxent 0.57 vs 0.75), as expected: they were not chosen for
  this data. All three models still pass CBI ≥ 0.3.
- **The ensemble agrees with the published one about as well in both modes**, but the North Sea change differs
  (−9.6 % vs −26.7 % tuned, −24.2 % published). The future change near the range edge is sensitive to which
  combination is used.
- **Re-using a run's own log reproduces it.** maxent and xgboost maps are identical to `api_natl` (same r to three
  decimals); rf differs slightly (CV CBI 0.813 vs 0.875, r 0.863 vs 0.861) because of its random draws.
- **WoRMS hiccup.** In `mpaeu_natl_pretrained` the mode-of-life lookup got an HTTP 500 from WoRMS, so the run fell
  back to `NOT_FOUND` → `depthsurf`, as upstream does. That is the same depth layer as the lookup gives, so the run
  is unaffected, but a transient WoRMS error can change `hab_depth` for a benthic species. Use `--hab-depth` to fix it.

### Updating the pretrained hyper-parameters (`--fit-mode finetune`, 2026-12-11)

One more run in `run_validation_r.sh`, `mpaeu_natl_finetune`: the pipeline's points, the published `log.json` as
the start, and the same extent and scenarios. The other runs were reused, and the error cases, analyses and
comparisons were re-run. The `--fit-mode guess` error now lists all three modes; the image was rebuilt first.
Exit 0 in 492 s; its analysis and comparison exit 0.

| | `mpaeu_natl` (tune) | `mpaeu_natl_pretrained` | `mpaeu_natl_finetune` | published |
|---|---|---|---|---|
| Combinations tried maxent / rf / xgboost | 8 / 3 / 48 | 1 / 1 / 1 | 5 / 2 / 27 | — |
| maxent | `lq`, regmult 4 | `h`, regmult 2 | `h`, regmult **3** | `h`, regmult 2 |
| rf mtry | — | default | **double** | default |
| xgboost depth / rounds / shrinkage | — | 3 / 50 / 0.1 | 3 / **25** / **0.2** | 3 / 50 / 0.1 |
| Mean CV CBI maxent / rf / xgboost | 0.751 / 0.831 / 0.744 | 0.572 / 0.777 / 0.650 | 0.663 / 0.796 / 0.751 | 0.755 / 0.895 / 0.813 |
| Model fit time / run time | 6.3 / 10.3 min | 0.9 / 4.8 min | 4.1 / 8.0 min | — |
| Pearson r, North Atlantic: maxent / ensemble | 0.911 / 0.970 | 0.983 / 0.979 | 0.969 / 0.970 | 1 |
| Pearson r, North Sea: maxent / ensemble | −0.371 / 0.886 | 0.964 / 0.928 | 0.911 / 0.917 | 1 |
| North Sea ensemble P10, suitable km², SSP2-4.5 2030–2050 change | 0.58, 126,918, −26.7 % | 0.55, 134,840, −9.6 % | 0.54, 142,177, −22.8 % | 0.71, 112,061, −24.2 % |

Bold = changed by `finetune`. Fit points after SAC thinning: 465 / 463 / 465 (random thinning), so small CBI
differences between runs partly reflect different training sets.

Findings:
- **Every algorithm moved away from the published value.** CV CBI improved for each of them over the pretrained run.
- **finetune sits between pretrained and tune.** Its maps stay close to the published ones (North Atlantic r 0.96–0.97;
  North Sea maxent 0.91 instead of −0.37 when tuned from scratch). It costs about two-thirds of a full tune's fitting
  time.
- **The North Sea change is closest to the published value** (−22.8 % vs −24.2 %), but that is one species and one
  run, not a general result.

### ESM: ensemble of small models (`--esm`, `--model esm`, 2026-12-11)

**Python.** The image was rebuilt with `docker build -f Dockerfile.py`. Offline pytest: **49 passed, 2 skipped**.
That is 2 new tests: `test_build_urls_esm`, and `test_end_to_end_esm` on a synthetic ESM layer whose threshold is
taken from the `esm` row. `mpa_sdm_ssp_analysis.py --help` lists `esm` among the `--model` choices.

**R.** Four runs in `run_validation_r.sh` for *Escharina alderi* (AphiaID 111514), with extent `-20,45,15,70`,
current + SSP2-4.5 2030–2050, and `--save-models false`. The bucket has only an ESM for this species, fitted on 29
points (log of 2025-07-08). The other runs were reused.

| Run | Records → fit points | Path | Pairs kept | Score-weighted mean CV CBI / AUC | ESM P10 | Run time |
|---|---|---|---|---|---|---|
| `esm_mpaeu` (pipeline points, tune) | 29 → 10 after thinning | ESM (`auto`, 29 < 30) | 12 of 15 | 0.348 / 0.686 | 0.64 | 3.1 min |
| `esm_mpaeu_pretrained` (published per-pair parameters) | 29 → 10 | ESM, `pretrained` | 13 of 15 | 0.341 / 0.675 | 0.65 | 2.5 min |
| `esm_api` (today's OBIS 66 + GBIF 144 records) | 53 → 53 | **full models** (`auto`, 53 ≥ 30): only maxent good (CBI 0.438) | — | — | — | 4.4 min |
| `esm_api_only` (`--esm only`) | 53 → 53 | ESM | 13 of 15 | 0.382 / 0.688 | 0.54 | 4.7 min |
| published | 29 (no thinning) | ESM | 15 | — | 0.596 | — |

All four exit 0. The structure matches the published model: realms 3 and 18; record depth range −350 to −92 m
(today's records: to −2 m); 10,000 background points; `basevars`. Our blocks are 2.71° vs 2.87° published.
`esm_mpaeu_pretrained` used each pair's stored regmult/features, matched by variable pair. The output `log.json`
has `model_good = 1` and `model_bestparams$esm` (`individual_parameters`, `scores`, `variable_combinations`) in the
published layout.

**Python on the outputs** (`--model esm`, area `-8,54,6,62`, default mask and P10, SSP2-4.5 2030–2050 vs current):
all exit 0.

| Analysis | Threshold | Suitable km² current → future | Change |
|---|---|---|---|
| `esm_mpaeu` | p10 0.64 | 89,435 → 0 | −100 % |
| `esm_mpaeu_pretrained` | p10 0.65 | 87,623 → 0 | −100 % |
| `esm_api_only` | p10 0.54 | 183,788 → 128,148 | −30.3 % |
| `esm_api` (full models, `--model maxent`) | p10 0.60 | 145,956 → 95,678 | −34.4 % |
| published ESM (S3) | p10 0.596 | 64,927 → 6,640 | −89.8 % |

**Comparison with the published ESM layer** (`tests/compare_r_published.py`, current, Pearson r / kappa at own P10):

| Run | Scotland, no mask | Scotland, own `fit_region_max_depth` | NE Atlantic, no mask | NE Atlantic, own mask |
|---|---|---|---|---|
| `esm_mpaeu` | 0.733 / 0.531 | 0.889 / 0.733 | 0.308 / 0.065 | 0.851 / 0.666 |
| `esm_mpaeu_pretrained` | 0.750 / 0.529 | 0.880 / 0.730 | 0.369 / 0.097 | 0.837 / 0.666 |
| `esm_api_only` | 0.437 / 0.263 | 0.639 / 0.397 | −0.095 / 0.018 | 0.459 / 0.309 |

Findings:
- **Within the fitting region, the same points reproduce the published ESM well** (r 0.84–0.89). Outside it the
  agreement drops: the pairs were fitted on a bounded background and extrapolate differently from the published
  global prediction. Use the default mask for ESM species.
- **Thinning differs.** It kept 10 of the 29 points, while the published model kept all 29. The upstream ESM path
  calls the same `outqc_sac_mantel`, whose correlogram uses random resampling and permutations; with 29 points the
  first non-autocorrelated distance can fall either side of the 10 km pruning limit.
- **The SSP2-4.5 change around Scotland is more extreme in our runs** (−100 %) than published (−89.8 %), with the
  same direction. The current suitable area is larger than published (89,435 vs 64,927 km²).
- **Today's records change the picture.** 53 points (new shallow records to −2 m) give full models under `auto`,
  and a much smaller loss (−30 % to −34 %).
- **Pretrained per-pair parameters give almost the same map as tuning.** The current `esm_mpaeu` and
  `esm_mpaeu_pretrained` maps correlate at r = 0.995 over 246,495 cells, with a mean absolute difference of 1.8 on
  the 0–100 scale. Pretrained kept 13 pairs instead of 12.

**Not covered.** No offline unit tests for the R helpers (the error cases run with `--network none`). No ESM,
MESS/SHAPE, bootstrap or post-evaluation outputs (not implemented). No `global` extent run. Memory use not measured.
