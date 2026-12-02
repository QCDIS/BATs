# Validation record

**Date:** 2026-11-30
**Host:** Windows 11, Docker Desktop 28.5.1
**Image:** `bmd-bat-sdm-mpaeu:1.0.0` (1.01 GB)
**Test species:** AphiaID 151324, *Sebastes norvegicus*; licence CC-BY-NC
**Defaults used:** model `ensemble`, mask `fit_region_max_depth`, threshold `p10`
**Result: all checks passed.**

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
