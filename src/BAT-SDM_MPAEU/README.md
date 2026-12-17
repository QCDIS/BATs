# BAT-SDM_MPAEU — MPA Europe marine SDM analysis (Python, Docker)

A single-file Python BAT (`mpa_sdm_analysis.py`) that **consumes the published
MPA Europe species distribution models** (OBIS, WP3: 12,039 marine species,
European waters) from the public bucket `s3://obis-maps/sdm/`. The upstream R
modelling pipeline is not portable as it is: it needs a 40–110-core server, full
OBIS/GBIF exports and hardcoded paths. For fitting a model yourself, the folder also
has **`mpa_sdm_analysis.R`**, a laptop-scale fork of that pipeline for one species
(own Docker image, see [R script: `mpa_sdm_analysis.R`](#r-script-mpa_sdm_analysisr-fit-the-sdm-yourself)).
Its outputs use the bucket layout, so `mpa_sdm_analysis.py --base-url <folder>` analyses them.

For one species (AphiaID), algorithm, scenario and decade, the tool:

1. Reads **only the window it needs** of the cloud-optimised GeoTIFF over anonymous HTTPS
   (`/vsicurl/https://obis-maps.s3.amazonaws.com/...`).
2. Optionally applies one of the published **mask** bands and a published **threshold** (P10 / MTP / MaxSSS, or a number you give).
3. Clips to an **area of interest**: the European study area (default), a bbox, a GeoJSON/GPKG polygon, or one of the
   468 **bundled EU marine AOIs** (see [Bundled AOIs](#bundled-aois-dataaoi)).
4. Computes the **mean, median and SD** of habitat suitability and the **area above the threshold** in km².
   Cell areas are exact cell areas on the WGS84 ellipsoid.
5. For future scenarios, fetches the **current** layer and computes the **gain / loss / stable area and % change**.
6. Writes clipped **COGs**, `summary.json`, `summary.csv` and a **quick-look PNG**.

## Data layout (verified 2026-11-30)

```
s3://obis-maps/sdm/species/taxonid={ID}/model=mpaeu/
  predictions/taxonid={ID}_model=mpaeu_method={METHOD}_scen={current|sspXXX_decNN}_cog.tif
  predictions/taxonid={ID}_model=mpaeu_what=mask_cog.tif        (7 bands, see --mask)
  metrics/taxonid={ID}_model=mpaeu_what=thresholds.parquet      (rows maxent/rf/xgboost/ensemble, or esm; values 0-1)
  taxonid={ID}_model=mpaeu_what=log.json | fitocc.parquet
```
`METHOD` is `ensemble`, `maxent`, `rf_classification_ds`, `xgboost` or `esm` (rare taxa only). The
predictions are global 0.05° EPSG:4326 grids (7200×3600) in **uint8 on a 0–100 suitability scale, nodata 255**.
Ensemble files also carry an SD band; the tool uses band 1 only.
Thresholds are stored on a 0–1 scale. They are converted with `round(th*100)`,
the same convention as the MPA Europe map platform.
The file names have **no depth token**, so depth is not a parameter. All published layers use the species' modelled habitat depth.
The R notebook in `mpaeu_maps` uses `results/species` and `_mask_cog.tif`; both are wrong. The Python notebook's `sdm/species` + `_what=mask_cog.tif` is correct.

## Input parameters

Every parameter can be given as a CLI flag **or** an environment variable.
The CLI flag wins over the environment variable, and the environment variable wins over the default.
Boolean environment values accept `true/false/1/0/yes/no/on/off`.

| Name | CLI flag | Environment variable | Type | Default | Allowed values | Description |
|---|---|---|---|---|---|---|
| taxonid | `--taxonid` | `MPA_TAXONID` | int | — (**required**) | positive WoRMS AphiaID in the MPA Europe list | Species to analyse |
| model | `--model` | `MPA_MODEL` | str | `ensemble` | `ensemble`, `maxent`, `rf`, `xgboost`, `esm` | SDM algorithm (`rf` → file token `rf_classification_ds`; `esm` = ensemble of small models, the only model of the 1,284 rare taxa with 10–29 fit points) |
| scenario | `--scenario` | `MPA_SCENARIO` | str | `current` | `current`, `ssp126`, `ssp245`, `ssp370`, `ssp460`, `ssp585` | Climate scenario |
| decade | `--decade` | `MPA_DECADE` | str | `dec50` | `dec50` (2030–2050), `dec100` (2080–2100) | Future period; ignored for `current`. See [SSP scenarios](#ssp-scenarios) |
| aoi | `--aoi` | `MPA_AOI` | str | `europe` | `europe`, `global`, bbox `minx,miny,maxx,maxy` (EPSG:4326 degrees), path to `.geojson`/`.json`/`.gpkg`/`.shp` | Area of interest. `europe` = study-area extent `-41,20,47,89` (from `mpaeu_sdm/codes/prepare_envdata.R`). Polygon files are reprojected to EPSG:4326 and cells are kept when their centre falls inside. Ready-made polygons: `/app/data/aoi/<category>/<aoi_id>.geojson` (see [Bundled AOIs](#bundled-aois-dataaoi)) |
| mask | `--mask` | `MPA_MASK` | str | `fit_region_max_depth` | `none`, `native_ecoregions`, `fit_ecoregions`, `fit_region`, `fit_region_max_depth`, `convex_hull`, `minbounding_circle`, `buffer100m` | Published mask band; only cells with mask = 1 are kept (the default matches the map platform) |
| threshold | `--threshold` | `MPA_THRESHOLD` | str | `p10` | `p10`, `mtp`, `max_spec_sens`, `none`, or a number 0–100 | Suitability threshold for the binary map, the suitable area and the change. `none` disables area/binary/change |
| binary | `--binary` | `MPA_BINARY` | bool | `true` | true/false | Write `binary_cog.tif` |
| compare_current | `--compare-current` | `MPA_COMPARE_CURRENT` | bool | `true` | true/false | Future scenarios: compare against current (gain/loss/stable) |
| png | `--png` | `MPA_PNG` | bool | `true` | true/false | Write `quicklook.png` |
| output_dir | `--output-dir` | `MPA_OUTPUT_DIR` | path | `./output` (`/output` in the image) | writable directory | Output directory (created if missing) |
| species_csv | `--species-csv` | `MPA_SPECIES_CSV` | path | `/app/data/species-details.csv` (bundled, 12,039 species) | path or `none` | Checks the AphiaID and supplies the species name, taxonomy and licence. `none` skips the check |
| base_url | `--base-url` | `MPA_BASE_URL` | str | `https://obis-maps.s3.amazonaws.com/sdm/species` | HTTPS URL or local directory | Root of the species tree (`https://obis-maps.s3.us-east-1.amazonaws.com/sdm/species` also works) |
| model_acro | `--model-acro` | `MPA_MODEL_ACRO` | str | `mpaeu` | as published | Model realisation acronym in the paths |
| log_level | `--log-level` | `MPA_LOG_LEVEL` | str | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` | Logging verbosity (logs go to stderr) |

Exit codes: `0` success · `2` invalid input (bad choice, bbox, threshold, missing taxonid) ·
`3` not found (AphiaID not in the species list, or prediction/mask/thresholds returns 404/403) · `1` other error.

## SSP scenarios

The tool reads the scenarios that MPA Europe published: `current` plus five
CMIP6 Shared Socioeconomic Pathway (SSP) scenarios, each for two future periods.
That is 11 prediction layers per species and algorithm.
It does not project anything itself.
Select a scenario with `--scenario` / `MPA_SCENARIO` and a period with `--decade` / `MPA_DECADE`.
The tool maps them to the file token `scen=current` or `scen={scenario}_{decade}`, e.g.
`.../predictions/taxonid=151324_model=mpaeu_method=ensemble_scen=ssp245_dec50_cog.tif`.

| `--scenario` | Scenario | Narrative (SSP) | Radiative forcing in 2100 | Periods in this BAT |
|---|---|---|---|---|
| `current` | Baseline | Present-day conditions | — | 2000–2020 (no `--decade`) |
| `ssp126` | SSP1-2.6 | SSP1, Sustainability | ≈ 2.6 W m⁻² (low) | `dec50`, `dec100` |
| `ssp245` | SSP2-4.5 | SSP2, Middle of the road | ≈ 4.5 W m⁻² (intermediate) | `dec50`, `dec100` |
| `ssp370` | SSP3-7.0 | SSP3, Regional rivalry | ≈ 7.0 W m⁻² (high) | `dec50`, `dec100` |
| `ssp460` | SSP4-6.0 | SSP4, Inequality | ≈ 6.0 W m⁻² (intermediate-high) | `dec50`, `dec100` |
| `ssp585` | SSP5-8.5 | SSP5, Fossil-fuelled development | ≈ 8.5 W m⁻² (very high) | `dec50`, `dec100` |

**Periods.** The environmental layers come from **Bio-ORACLE v3.0**, which provides
decadal layers derived from CMIP6 Earth System Models. The upstream pipeline
(`BIO-MPA-mpaeu_sdm-main/codes/get_env_data.R`, `time_steps`, `average_time = T`)
averages two Bio-ORACLE decades for each period:

- `current`: decades 2000–2010 and 2010–2020, i.e. **2000–2020** (baseline datasets `*_baseline_2000_20xx`);
- `dec50`: decades 2030–2040 and 2040–2050, i.e. **2030–2050** ("2050");
- `dec100`: decades 2080–2090 and 2090–2100, i.e. **2080–2100** ("2100").

**The 11 layers.** These are all the prediction layers MPA Europe published for each species and model.
The scenario name is the `scen=` token in the file name. It is also the run sub-folder name of
`mpa_sdm_ssp_analysis.py` and the `run` column of `ssp_summary.csv`.

| # | Scenario name in the tables | Scenario | Narrative (SSP) | Radiative forcing in 2100 | Period |
|---|---|---|---|---|---|
| 1 | `current` | Baseline | Present-day conditions | — | 2000–2020 |
| 2 | `ssp126_dec50` | SSP1-2.6 | Sustainability | ≈ 2.6 W m⁻² (low) | 2030–2050 |
| 3 | `ssp126_dec100` | SSP1-2.6 | Sustainability | ≈ 2.6 W m⁻² (low) | 2080–2100 |
| 4 | `ssp245_dec50` | SSP2-4.5 | Middle of the road | ≈ 4.5 W m⁻² (intermediate) | 2030–2050 |
| 5 | `ssp245_dec100` | SSP2-4.5 | Middle of the road | ≈ 4.5 W m⁻² (intermediate) | 2080–2100 |
| 6 | `ssp370_dec50` | SSP3-7.0 | Regional rivalry | ≈ 7.0 W m⁻² (high) | 2030–2050 |
| 7 | `ssp370_dec100` | SSP3-7.0 | Regional rivalry | ≈ 7.0 W m⁻² (high) | 2080–2100 |
| 8 | `ssp460_dec50` | SSP4-6.0 | Inequality | ≈ 6.0 W m⁻² (intermediate-high) | 2030–2050 |
| 9 | `ssp460_dec100` | SSP4-6.0 | Inequality | ≈ 6.0 W m⁻² (intermediate-high) | 2080–2100 |
| 10 | `ssp585_dec50` | SSP5-8.5 | Fossil-fuelled development | ≈ 8.5 W m⁻² (very high) | 2030–2050 |
| 11 | `ssp585_dec100` | SSP5-8.5 | Fossil-fuelled development | ≈ 8.5 W m⁻² (very high) | 2080–2100 |

In the single-scenario tool the name is split into `--scenario` (e.g. `ssp245`) and `--decade` (`dec50` / `dec100`;
ignored for `current`). Each future layer is compared with `current` of the same model, which gives the gain / loss /
stable area and the % change.

**Notes.**

- `--decade` is ignored for `current`, but it must still be `dec50` or `dec100`; any other value (or an unknown `--scenario`) exits with code 2.
- For future scenarios the tool also reads the `current` layer of the same algorithm to compute gain / loss / stable area (`--compare-current`, default on).
- Only these 11 combinations exist in the bucket. Other SSPs (e.g. SSP1-1.9, SSP4-3.4, SSP5-3.4-OS) and other periods are not available.
- The scenarios are not guaranteed to be ordered by severity for a given species and area.
  For example, ssp460 is more severe than ssp585 for some runs of *S. norvegicus* (see [VALIDATION.md](VALIDATION.md)).
- `run_all_scenarios_py.sh` runs all 11 combinations (see [Tests](#tests)).

### All scenarios in one run: `mpa_sdm_ssp_analysis.py`

`mpa_sdm_ssp_analysis.py` runs the analysis above for `current` and every selected SSP × period in one process.
By default that is all 11 layers.
Each run is a call to `mpa_sdm_analysis.run()`, so the results are identical to single runs.
It accepts every parameter in [Input parameters](#input-parameters) except `--scenario` / `--decade`, which are replaced by:

| Name | CLI flag | Environment variable | Type | Default | Allowed values | Description |
|---|---|---|---|---|---|---|
| scenarios | `--scenarios` | `MPA_SCENARIOS` | str | `all` | `all`, `none`, or a comma list of `ssp126,ssp245,ssp370,ssp460,ssp585` | Future scenarios to run (`none` = current only) |
| decades | `--decades` | `MPA_DECADES` | str | `all` | `all` or a comma list of `dec50,dec100` | Future periods to run |
| include_current | `--include-current` | `MPA_INCLUDE_CURRENT` | bool | `true` | true/false | Also run and report the `current` layer |
| continue_on_error | `--continue-on-error` | `MPA_CONTINUE_ON_ERROR` | bool | `true` | true/false | Keep going when a scenario is not published for the species; `false` stops at the first failure |

Outputs in `--output-dir`:

- one sub-folder per run (`current`, `ssp126_dec50`, …, `ssp585_dec100`) with the usual files (see [Outputs](#outputs-in---output-dir));
- `ssp_summary.csv`: one row per run with `status` (`ok` / `not_found` / `error`), `error`, scenario name, narrative and period, the statistics, and gain / loss / stable / % change vs current;
- `ssp_summary.json`: the parameters, species, threshold, AOI, scenario and period metadata, and the same rows;
- `ssp_overview.png`: suitable area, % change vs current and mean suitability per SSP, with `dec50` / `dec100` as grouped bars and current as a dashed line (`--png false` skips it).

Exit codes: 0 if all runs are ok, 2 for invalid input (checked before any run), and 3 if the AphiaID is not in the species list or at least one run was not found.
Any other error in a run gives exit code 1.
The combined files are still written when some runs fail.

```powershell
# all 11 layers, North Sea bbox (the image's entrypoint is the single-scenario tool, so override it)
docker run --rm --name bmd-bat-sdm-mpaeu --entrypoint python -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 /app/mpa_sdm_ssp_analysis.py --taxonid 151324 --aoi=-4,51,9,61
```

```powershell
# environment-only: SSP1-2.6 and SSP5-8.5 by 2100, maxent
docker run --rm --name bmd-bat-sdm-mpaeu --entrypoint python -e MPA_TAXONID=151324 -e MPA_MODEL=maxent -e MPA_SCENARIOS=ssp126,ssp585 -e MPA_DECADES=dec100 -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 /app/mpa_sdm_ssp_analysis.py
```

The current layer and the mask are re-read for each future run, as in a single run.
That took about 36 s for all 11 North Sea runs of *Sebastes norvegicus*.
Those results match `scenario_runs_20261130_all_ssp/all_scenarios_summary.csv` exactly.

### References

- O'Neill, B. C., Tebaldi, C., van Vuuren, D. P., Eyring, V., Friedlingstein, P., Hurtt, G., et al. (2016).
  The Scenario Model Intercomparison Project (ScenarioMIP) for CMIP6. *Geoscientific Model Development*, 9, 3461–3482.
  <https://doi.org/10.5194/gmd-9-3461-2016>
- Riahi, K., van Vuuren, D. P., Kriegler, E., Edmonds, J., O'Neill, B. C., Fujimori, S., et al. (2017).
  The Shared Socioeconomic Pathways and their energy, land use, and greenhouse gas emissions implications: An overview.
  *Global Environmental Change*, 42, 153–168. <https://doi.org/10.1016/j.gloenvcha.2016.05.009>
- Eyring, V., Bony, S., Meehl, G. A., Senior, C. A., Stevens, B., Stouffer, R. J., & Taylor, K. E. (2016).
  Overview of the Coupled Model Intercomparison Project Phase 6 (CMIP6) experimental design and organization.
  *Geoscientific Model Development*, 9, 1937–1958. <https://doi.org/10.5194/gmd-9-1937-2016>
- Assis, J., Fernández Bejarano, S. J., Salazar, V. W., Schepers, L., Gouvêa, L., Fragkopoulou, E., et al. (2024).
  Bio-ORACLE v3.0. Pushing marine data layers to the CMIP6 Earth System Models of climate change research.
  *Global Ecology and Biogeography*, 33(4), e13813. <https://doi.org/10.1111/geb.13813>.
  Data: <https://bio-oracle.org>; R client used by the pipeline: <https://github.com/bio-oracle/biooracler>
- Principe, S. C., Provoost, P., Appeltans, W., Assis, J., Burrows, M. T., Stephenson, F., et al. (2026).
  *Species distribution models for marine species occurring in European waters - OBIS/MPA Europe* (v1.0.0)
  [Data set]. Zenodo. <https://doi.org/10.5281/zenodo.23018410>
  (see [Citation](#citation)).
- MPA Europe SDM pipeline (environmental data, scenarios, model fitting): <https://github.com/iobis/mpaeu_sdm>;
  documentation: <https://iobis.github.io/mpaeu_docs/>.

## Outputs (in `--output-dir`)

| File | Content |
|---|---|
| `suitability_cog.tif` | Clipped and masked habitat suitability. COG, EPSG:4326, uint8 0–100, nodata 255 |
| `binary_cog.tif` | 1 = suitability ≥ threshold, 0 = below, 255 = nodata (when `binary` is on and a threshold is set) |
| `change_cog.tif` | Future scenarios only: 0 unsuitable in both, 1 loss, 2 stable, 3 gain, 255 nodata |
| `summary.json` | Parameters, species (name, family, class, licence), source URLs, grid, threshold (label and value), `statistics`, and for future scenarios `statistics_current` and `change` |
| `summary.csv` | The same content flattened to one row (`statistics.mean`, `change.gain_area_km2`, …) |
| `quicklook.png` | Suitability map, plus the change map (future) or the binary map (current) |

`statistics` holds: `n_cells`, `valid_area_km2`, `mean`, `median`, `sd`
(population), `min`, `max`, `area_weighted_mean`, `suitable_cells`,
`suitable_area_km2` and `suitable_fraction`.

`change` holds: `current_suitable_area_km2`, `future_suitable_area_km2`,
`gain/loss/stable_area_km2` (and `_cells`), `net_change_km2`, `pct_change`
and `mean_suitability_change`. They are computed on the cells valid in both
layers, so that gain + stable = future and loss + stable = current.

## Build and run

```powershell
cd C:\DockerShare\BATs\src\BAT-SDM_MPAEU
docker build -f Dockerfile.py -t bmd-bat-sdm-mpaeu:1.0.0 .
```

```powershell
# current, North Sea bbox
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --aoi=-4,51,9,61
```

```powershell
# SSP2-4.5 2050 vs current, whole European study area, maxent, MTP threshold
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --model maxent --scenario ssp245 --decade dec50 --threshold mtp
```

```powershell
# environment-only (Argo / BAT workflow step style)
docker run --rm --name bmd-bat-sdm-mpaeu -e MPA_TAXONID=151324 -e MPA_SCENARIO=ssp585 -e MPA_DECADE=dec100 -e MPA_AOI=-4,51,9,61 -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0
```

```powershell
# polygon AOI: mount the file read-only
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\aoi:/aoi:ro -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --aoi /aoi/my_area.geojson
```

```powershell
# bundled AOI (already in the image): MSFD Greater North Sea subregion
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --aoi /app/data/aoi/msfd/msfd_ans_greater_north_sea.geojson
```

The container is named after the image (`--name bmd-bat-sdm-mpaeu`), and `--rm` removes it when the run ends.
Docker allows only one container per name at a time. To run several analyses in parallel, give each one a suffix, e.g. `--name bmd-bat-sdm-mpaeu-151324-ssp245`.

A bbox that starts with a minus sign works both as `--aoi=-4,51,9,61` and as `--aoi -4,51,9,61`.
The container runs as the non-root user `bat` (uid 1000). On Linux hosts, make the output directory writable for that uid.

Running without Docker needs Python ≥ 3.10 and `pip install -r requirements.txt`:
`python mpa_sdm_analysis.py --taxonid 151324 --output-dir out`.

### Tests

```powershell
# offline unit tests (synthetic rasters in a local mirror of the bucket layout)
docker run --rm --name bmd-bat-sdm-mpaeu --network none --entrypoint python -w /app bmd-bat-sdm-mpaeu:1.0.0 -m pytest -q
```

```powershell
# plus the integration tests that hit S3
docker run --rm --name bmd-bat-sdm-mpaeu --entrypoint python -w /app -e MPA_RUN_INTEGRATION=1 bmd-bat-sdm-mpaeu:1.0.0 -m pytest -q
```

`run_all_scenarios_py.sh [OUT_DIR] [TAXONID] [MODEL]` runs current + all 5 SSPs × 2 decades on the North Sea bbox and the European extent, validates every run and writes `all_scenarios_summary.csv`.

`run_validation_py.sh [OUT_DIR]` (Git Bash; default `OUT_DIR` = `validation_runs`, which is wiped first) runs the complete validation recorded in [VALIDATION.md](VALIDATION.md).
It covers the build, both pytest modes, the real runs, the error cases and the independent output checks (`tests/validate_outputs.py`).

## Bundled AOIs (`data/aoi/`)

`data/aoi/` holds 468 ready-to-use polygon AOIs for the EU marine realm, one GeoJSON per AOI (EPSG:4326, one
dissolved, valid feature with its source, licence and attribution as properties), in one sub-folder per category, plus
the index [`data/aoi/aois.csv`](data/aoi/aois.csv). Full source and licence notes:
[`data/aoi/README.md`](data/aoi/README.md).

| Folder | AOIs | Source (licence) |
|---|---|---|
| `study_area/` | `mpaeu_study_area`: the irregular MPA Europe study area (the polygon behind the `europe` rectangle) | OBIS / MPA Europe, iobis/mpaeu_studyarea v3 (MIT) |
| `msfd/` | 13: all MSFD regions together, the 4 regions and the 8 subregions (`msfd_ans_greater_north_sea`, `msfd_mwe_western_mediterranean_sea`, …) | EEA MSFD regions and subregions v2 2022, via EMODnet (CC BY 4.0) |
| `regional_seas/` | 26: OSPAR maritime area and Regions I–V, HELCOM marine area and 17 sub-basins, Barcelona and Bucharest Convention areas | OSPAR ODIMS (CC0), HELCOM MADS (free use citing HELCOM), EMODnet/CETMAR (CC BY 4.0) |
| `ices_ecoregions/` | 17: all ICES ecoregions | ICES Spatial Facility (CC BY 4.0) |
| `iho_sea_areas/` | 29: IHO sea areas around Europe | Flanders Marine Institute, Marine Regions IHO v3 (CC BY 4.0) |
| `eez/` | 26: EEZ of each coastal EU member state (+ Azores, Madeira, Canaries) and their union | Flanders Marine Institute, Marine Regions EEZ v12 (CC BY 4.0) |
| `natura2000/` | 356: every Natura 2000 site ≥ 50 % marine covering ≥ 10 SDM grid cells (`<sitecode>.geojson`, e.g. `NL2008001`) | EEA / DG ENV Natura 2000 end 2024, via EMODnet (CC BY 4.0) |

`aois.csv` gives for each AOI its name, type, scale, file, geodesic area, the number of 0.05° grid cells whose centre
is inside, bbox, source, version, licence and attribution text. Cite the source given there when you publish results
for an AOI. WDPA/Protected Planet polygons are not bundled because their terms forbid redistribution.

The library is rebuilt by `build_aois.py` (settings block at the top: sources, AOI tables, simplification tolerances
0.01° / 0.005° / 0.002° for regions / EEZs / sites, Natura 2000 thresholds). It downloads from the WFS / ArcGIS REST
services and files listed above, selects, repairs (`make_valid`), dissolves, simplifies, drops slivers smaller than a
quarter cell and checks each AOI against the 0.05° grid. It needs geopandas, so run it in the image (about one hour,
mostly dissolving the large regions; downloads are cached in `.aoi_cache/`):

```powershell
docker run --rm --entrypoint python -v ${PWD}:/work -w /work bmd-bat-sdm-mpaeu:1.0.0 build_aois.py
```

Options: `--only ID,ID`, `--no-natura2000`, `--refresh`, `--list`, `--out`, `--cache-dir`, `--timeout` (env
`MPA_AOI_*`). Exit codes 0 ok, 1 download/other error, 2 invalid input, 3 selection matched nothing.
The AOIs add about 9 MB to the image (1.01 → 1.02 GB).

## R script: `mpa_sdm_analysis.R` (fit the SDM yourself)

`mpa_sdm_analysis.R` **fits** an MPA Europe-style SDM for one species, instead of reading the published one. It is a
fork of the upstream pipeline (`../BIO-MPA-mpaeu_sdm-main`: `codes/model_fit.R` → `functions/model_species.R` +
`components_model_species.R`) that calls the **`obissdm`** package (`../BIO-MPA-mpaeu_msdm-main`, v1.2.0,
installed unmodified from the vendored source) for every modelling step. Use it to refit a species with today's
OBIS/GBIF data, another area, other SSPs, or your own occurrence file. How the upstream code works is described
in [`DOCS-obissdm_mpaeu_sdm.md`](./DOCS-obissdm_mpaeu_sdm.md).

**What it does, per run (one AphiaID):**

1. **Species**: WoRMS record → SDM group (`sdm_conf.yml` rules, embedded in the script); mode of life via
   `obissdm::mp_get_ecoinfo` (SeaLifeBase → FishBase → WoRMS) → depth layer `depthmean` (benthic/demersal) or
   `depthsurf` (`hab_to_depth`).
2. **Environment**: Bio-ORACLE v3 via `obissdm::get_env_data` for `--extent` only: current (2000–2020) and each
   selected SSP × `dec50` (2030–2050) / `dec100` (2080–2100), each the mean of two decades; terrain
   (`bathymetry_mean`, `terrain_ruggedness_index` → `rugosity`); `wavefetch`/`distcoast` from the MPA Europe source
   bucket. Only the variables of the group's hypotheses are downloaded, in the `get_env_data` folder layout, and
   are cached in `--work-dir`.
3. **Occurrences** (`--occurrences api`): OBIS (`robis`) and GBIF (`rgbif`, backbone species key) inside
   `--extent`, then the `mp_standardize` QC: year ≥ 1950, no fossil/living specimens or absences, duplicates by
   geohash-6 + year (`outqc_dup_check`), land points moved to an adjacent sea cell or dropped, geographic outliers
   (isolation forest on 15-nearest-neighbour distances, ≤ 1 %) and bathymetry outliers (`outqc_env`, MAD, ≤ 1 %),
   one point per 0.05° cell, one dataset held out for evaluation.
4. **`model_species()`**: ≥ 30 fit points; coastal-hypothesis check; fitting region = Marine Realms with records
   (+ 0.2° buffer) ∩ record depth range ± 50 m; shallow-species check; SAC thinning (`outqc_sac_mantel`);
   quadrature = 1 % of the region's cells, at least 10,000 (`mp_prepare_data`); spatial blocks (`get_block_grid`,
   `mp_prepare_blocks`, manual, 5 folds, 300/800 iterations); hypothesis choice with rf (`sdm_multhypo`); maxent,
   rf and xgboost fitted with spatial CV (see **Model fit** below); a model is good when its mean CV CBI ≥ 0.3.
5. **ESM for rare species** (`--esm auto`, see **ESM** below): with 10–29 fit points the run fits an ensemble of
   small models instead of step 4's algorithms.
6. **Outputs**: predictions × 100 as uint8 COGs, median ensemble + SD band (≥ 2 good models), thresholds
   (`p10`, `mtp`, `max_spec_sens`, … from `predicts::threshold`) on the current predictions at the thinned training
   presences, 7-band mask, CV/full metrics, response curves, variable importance, models, fit points, `log.json`.

**Model fit: from scratch, with pretrained hyper-parameters, or updating them** (`--fit-mode`, function `fit_models`).
All modes call the same obissdm modules (`sdm_module_maxent`, `_rf`, `_xgboost`). A module fits each
hyper-parameter combination on 4 of the 5 spatial folds and predicts the fifth, five times. It keeps the
combination with the best mean CV CBI and refits it on all training data; that refit is the final model. It then
computes full metrics on the training data, and evaluation metrics on the held-out dataset when there is one.

| `--fit-mode` | Hyper-parameters | Variable set | Fitting time (validation run) |
|---|---|---|---|
| `tune` (default) | **Learnt from this data**: grid search over the upstream grids (`model_fit.R`): maxent features `lq`/`h` × regmult 1–4 (8 combinations), rf mtry default/double/total (3), xgboost 48 combinations; `--tuning fast` uses smaller grids | Chosen by `sdm_multhypo` (rf) among the group's hypotheses | 6.3–7.2 min |
| `pretrained` | **Taken from a `log.json`** (`model_bestparams`): each grid is reduced to that one combination, so there is no grid search. `--params-from published` (default) reads the species' published MPA Europe model; a path or URL reads any other log, e.g. one written by an earlier run of this script | With `--pretrained-variables true` (default), the log's `best_hypothesis` / `variables`; no hypothesis test | 0.8–0.9 min |
| `finetune` | **Pretrained values, updated on this data**: a small grid around each logged value (`FINETUNE` in the settings block): maxent regmult −1, −0.5, 0, +0.5, +1 with the same feature class (5); rf the logged mtry and its neighbours (2–3); xgboost depth ±1 × rounds ×0.5/1/2 × shrinkage ×0.5/1/2 (27), gamma and class weighting kept. The logged combination is in the grid, so it is only replaced when another one has a better mean CV CBI here | As `pretrained` | 4.1 min |

In `pretrained` and `finetune` mode the models are still **refitted on this run's data**: obissdm model objects cannot be moved
between data sets or extents. The 5-fold CV still runs for the one combination, so the CV metrics and the
good-model rule still apply.
- **xgboost weighting:** the log stores `scale_pos_weight` as a number (background/presence ratio of the original
  run). A value ≠ 1 is reused as the rule `balanced` and recomputed for this data; 1 is reused as `equal`.
- **Missing parameters:** an algorithm missing from the log is tuned, with a warning.
- **Missing variables:** a logged variable that is missing here (e.g. bathymetry dropped for a shallow species) is
  dropped, with a warning.
- **Record:** the mode used per algorithm, the parameter source and the options are recorded in
  `run_summary.json` (`fit`) and `log.json` (`other_details`). `fit.pretrained_params` (start) and
  `fit.chosen_params` (result) show what `finetune` changed.

**ESM: ensemble of small models for rare species** (`--esm`, functions `run_esm`, `fit_esm`). This is upstream's
separate pass (`codes/model_fit_esm.R` → `functions/model_species_esm.R`), built into the same run:

- **When:** `--esm auto` (default) fits an ESM when `--esm-min-points` (10) ≤ fit points < `--min-points` (30).
  `--esm only` fits an ESM whatever the number of points; `--esm never` exits 3 below 30 points.
- **Shared steps:** QC, environment, fitting region, thinning, background points and spatial blocks are the same as
  for the full models. ESM uses the group's **first hypothesis only** (`basevars`; the log's one in
  `pretrained`/`finetune`), with no hypothesis test. The coastal check is relaxed as upstream: ≥ 10 points with
  wave fetch.
- **Fit:** one Maxent model per **pair of variables** (6 variables → 15), each tuned on the spatial folds by CBI.
  `fit_esm` mirrors `obissdm::sdm_module_esm`, but as a loop so each pair can take its own hyper-parameters:
  - `tune`: `sdm_options("esm")`, i.e. features `lq` × regmult 2, 3;
  - `pretrained`: the pair's stored values from the log's `model_bestparams$esm`, which the published ESM logs have;
  - `finetune`: regmult ±0.5, ±1 around the stored value.

  Each pair's score is **Somers' D = 2 × mean CV AUC − 1**; pairs below 0 are dropped.
- **Acceptance:** the score-weighted mean of the pairs' mean CV CBI must be ≥ 0.3 (a pair with ≥ 3 missing folds
  counts as 0). Otherwise the run exits 1 with `no_good_model`.
- **Prediction:** each pair is predicted for every scenario (× 100, integer). The ESM map is their
  **score-weighted mean**, written as `method=esm_scen=…_cog.tif` (one band).
- **Other outputs:**
  - thresholds from the ESM map (row `esm`) and the 7-band mask;
  - `method=esm_what={cvmetrics,fullmetrics,parts,varimportance}.parquet`, where `parts` lists each pair with its
    score, parameters and CV metrics;
  - `log.json` with `model_good = 1` and `model_bestparams$esm` in the published layout, so a run's own log can be
    reused with `--fit-mode pretrained`.
- **Not used:** `--algorithms`, `--ensemble` and `--tuning`.

Analyse an ESM result with `mpa_sdm_analysis.py --base-url <output-dir> --model esm`.

**Kept, simplified, left out** (compared with the upstream pipeline):

| Upstream step | Here | Why |
|---|---|---|
| Occurrences from the full OBIS export and the GBIF AWS monthly export | OBIS and GBIF **APIs** inside `--extent` (GBIF ≤ 100,000 records); or `--occurrences mpaeu` = the pipeline's own QC'd points (`source/.../data/species/key=ID.parquet`); or a CSV/Parquet file | The exports are hundreds of GB |
| Geographic outliers on pre-computed **sea-path** distances (`outqc_get_distances`, 6 GB grid) | Same isolation forest, threshold 0.8 and 1 % cap, on **great-circle** distances | The distance grid is too large for a laptop |
| Bathymetry outliers on OBIS `xylookup` | Same MAD rule on Bio-ORACLE `bathymetry_mean` | No extra service; same variable |
| Global fitting and prediction (realms worldwide) | Realms and depth rules unchanged, but **clipped to `--extent`**; predictions cover `--extent` | Download size and memory; choose an extent that holds the species' records |
| 11 scenarios | current + the SSPs/periods you select | Runtime |
| `cogeo_optim` (`rio cogeo` CLI) | GDAL COG driver (`terra::writeRaster(filetype = "COG")`), DEFLATE | No Python in the image; same COG result |
| `_mask_cog.tif`, renamed later to `_what=mask_cog.tif` | written directly as `_what=mask_cog.tif` | Matches the bucket |
| `p10` counts NA predictions (`docs`, 3.9 #8); `.cm_calc_quad` undefined variables (3.9 #6) | NAs dropped before counting; variables fixed | Bugs |
| ESM for 10–29 points, a separate run upstream (`model_fit_esm.R`) | Same method, **in the same run** (`--esm auto`); per-pair loop instead of `sdm_module_esm` so pretrained/finetune parameters can be applied per pair; the pair predictions are not kept as files | One command per species |
| MESS/SHAPE maps, bias metrics (spatstat), thermal/niche/hypervolume post-evaluation, bootstrap (`what=bootcv`), figures, STAC | **Left out** | Not read by this BAT; large extra dependencies and runtime |

**Parameters** (CLI flag or environment variable `SDMR_<NAME>`; CLI > env > default; `Rscript mpa_sdm_analysis.R --help`):

| CLI flag | Default | Allowed values | Description |
|---|---|---|---|
| `--taxonid` | — (**required**) | positive WoRMS AphiaID | Species |
| `--extent` | `-41,20,47,89` | `xmin,ymin,xmax,ymax` (EPSG:4326) or `global` | Area for occurrences, environment, fitting and prediction (default = MPA Europe rectangle). Use the glued form for a leading minus |
| `--scenarios` | `ssp245` | `all`, `none`, comma list of `ssp126,ssp245,ssp370,ssp460,ssp585` | Future scenarios to predict |
| `--decades` | `dec50` | `all` or `dec50,dec100` | Future periods |
| `--algorithms` | `maxent,rf,xgboost` | subset of these | Algorithms (upstream: all three) |
| `--ensemble` | `true` | bool | Median ensemble of the good models |
| `--occurrences` | `api` | `api`, `mpaeu`, path to `.csv`/`.parquet` with `decimalLongitude`, `decimalLatitude` (optional `data_type` = `fit_points`/`eval_points`) | Occurrence source |
| `--gbif`, `--gbif-max` | `true`, `100000` | bool, int | Use GBIF; record cap |
| `--min-year` | `1950` | int | Oldest record year |
| `--group` | `auto` | `auto`, `seabirds`, `photosynthesizers`, `mammals`, `others` | SDM group |
| `--hab-depth` | `auto` | `auto`, `depthsurf`, `depthmean` | Depth layer |
| `--hypotheses` | `all` | `all` or comma list (`basevars,coastal,complexity`) | Variable sets to test |
| `--min-points` | `30` | int ≥ 5 | Minimum fit points for the full models |
| `--esm` | `auto` | `auto`, `never`, `only` | Ensemble of small models: `auto` = for `--esm-min-points` ≤ fit points < `--min-points` (see **ESM**) |
| `--esm-min-points` | `10` | int, 5 … `--min-points` | Minimum fit points for an ESM |
| `--depth-buffer`, `--limit-by-depth` | `50`, `true` | m, bool | Fitting-region depth rule |
| `--quad-samp` | `0.01` | share (0–1] or a number | Quadrature points (≥ 10,000 when a share) |
| `--fit-mode` | `tune` | `tune`, `pretrained`, `finetune` | Train from scratch (grid search), reuse the hyper-parameters of a `log.json`, or update them with a small grid around them (see **Model fit**) |
| `--params-from` | `published` | `published`, path or URL of a `log.json` | `pretrained`/`finetune`: where the hyper-parameters come from |
| `--pretrained-variables` | `true` | bool | `pretrained`/`finetune`: also reuse the log's variable set |
| `--tuning` | `upstream` | `upstream`, `fast` | `tune` only: hyper-parameter grids (`fast`: maxent regmult 1–2, rf mtry default, xgboost 8 combinations) |
| `--tg-metric`, `--tg-threshold` | `cbi`, `0.3` | `cbi`/`auc`/`pr`/`prg`, number | Good-model rule |
| `--n-iterate` | `300` | int | Block-assignment iterations |
| `--save-models` | `true` | bool | Write `models/…_what=model.rds` |
| `--model-acro` | `mpaeu` | string | `model=` token in paths and names |
| `--output-dir` | `./output` (`/output` in the image) | path | Results root, i.e. the `--base-url` for the analysis tool |
| `--work-dir` | `./work` (`/work` in the image) | path | Download cache (env layers per extent, realms, occurrences) |
| `--source-url` | `https://obis-maps.s3.amazonaws.com/sdm/source/model=mpaeu` | URL | MPA Europe source bucket |
| `--timeout`, `--seed`, `--log-level` | `600`, `2023`, `INFO` | | Download timeout (s), random seed, log level |

Exit codes: `0` succeeded · `2` invalid input · `3` not found (AphiaID unknown in WoRMS, or `low_data` / `no_data`:
fewer than `--esm-min-points` fit points, or than `--min-points` with `--esm never`) · `1` other error, `all_failed`
or `no_good_model` (also for an ESM). Logs go to stderr.

**Outputs** in `--output-dir`, with the bucket's names (only the scenarios you ran):

```
taxonid={ID}/model={acro}/predictions/taxonid={ID}_model={acro}_method={maxent|rf_classification_ds|xgboost|ensemble|esm}_scen={current|sspXXX_decNN}_cog.tif
taxonid={ID}/model={acro}/predictions/taxonid={ID}_model={acro}_what=mask_cog.tif
taxonid={ID}/model={acro}/metrics/taxonid={ID}_model={acro}_what=thresholds.parquet          (+ cvmetrics, fullmetrics, respcurves, varimportance per method)
taxonid={ID}/model={acro}/models/taxonid={ID}_model={acro}_method={m}_what=model.rds        (--save-models)
taxonid={ID}/model={acro}/taxonid={ID}_model={acro}_what=log.json | _what=fitocc.parquet
taxonid={ID}_run_summary.json   status, parameters, species, occurrence/QC counts, model details, CV metrics, thresholds, files, timings
```

Only good models are written, and an ensemble only with ≥ 2 of them, as upstream. Pick `--model` in the
analysis tool from `model.good_models` in the run summary (`esm` for an ESM run).

**Build and run** (image `bmd-bat-sdm-mpaeu-r:1.0.0`, 3.16 GB; `obissdm` comes from `../BIO-MPA-mpaeu_msdm-main` as a
named build context):

```powershell
cd C:\DockerShare\BATs\src\BAT-SDM_MPAEU
docker build -f Dockerfile.r --build-context obissdm=../BIO-MPA-mpaeu_msdm-main -t bmd-bat-sdm-mpaeu-r:1.0.0 .
```

```powershell
# Sebastes norvegicus, North Atlantic, current + SSP2-4.5 2030-2050 and 2080-2100 (about 15 min on a laptop)
docker run --rm --name bmd-bat-sdm-mpaeu-r -v ${PWD}\work:/work -v ${PWD}\sdm_out:/output bmd-bat-sdm-mpaeu-r:1.0.0 --taxonid 151324 --extent=-80,25,55,85 --scenarios ssp245 --decades all
```

```powershell
# analyse the result with the Python tool (North Sea, ensemble, SSP2-4.5 2030-2050)
docker run --rm -v ${PWD}\sdm_out:/data:ro -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --base-url /data --scenario ssp245 --decade dec50 --aoi=-4,51,9,61
```

```powershell
# same, but with the published model's hyper-parameters and variable set (no grid search); --fit-mode finetune updates them
docker run --rm --name bmd-bat-sdm-mpaeu-r -v ${PWD}\work:/work -v ${PWD}\sdm_out_pt:/output bmd-bat-sdm-mpaeu-r:1.0.0 --taxonid 151324 --extent=-80,25,55,85 --scenarios ssp245 --decades all --fit-mode pretrained
```

Environment-only: `-e SDMR_TAXONID=151324 -e SDMR_EXTENT=-80,25,55,85 -e SDMR_SCENARIOS=ssp126,ssp585 -e SDMR_DECADES=dec100`.
Keep `/work` mounted between runs: env layers are cached per extent and occurrences per species and extent.

**Pinned runtime** (`Dockerfile.r`): `rocker/r-ver:4.4.2` (R 4.4.2, Ubuntu 24.04), CRAN = Posit snapshot
`https://p3m.dev/cran/__linux__/noble/2025-02-27` (terra 1.8-29, sf 1.0-19, maxnet 0.1.4, randomForest 4.7-1.2,
xgboost 1.7.8.1, blockCV 3.1-5, robis 2.11.3, rgbif 3.8.1, predicts 0.1-17, rfishbase 5.0.1, …; xgboost < 2 is needed
by obissdm's xgboost module), GitHub `prg` @ `73ce510` and `biooracler` @ `71931e3`, plus the packages obissdm
calls without declaring (`automap` and `cowplot` for `blockCV::cv_spatial_autocor`). The container runs as uid 1000.

**Limits.**

- **Laptop scale, one species per run.** A run needs internet (WoRMS, OBIS, GBIF, Bio-ORACLE ERDDAP, the source
  bucket). The validation run (2,700 × 1,200-cell extent, 3 scenarios) took 15.3 min in Docker Desktop on a Windows laptop (14 logical CPUs, 32 GB):
  4.3 min downloads and QC, 1.3 min data preparation and hypothesis choice, 7.1 min fitting, 2.6 min prediction,
  ensemble and masks. Memory was not measured. `global` works, but downloads 7,200 × 3,600 layers.
- **The extent changes the model.** Background points come from the realms ∩ extent, so a smaller extent gives
  lower AUC and a different niche. Choose an extent that contains the species' records (check its
  `fit_n_points`/range first); a North Sea-only extent truncates the niche of most species.
- **Live data are not the published snapshot.** `api` uses today's OBIS/GBIF; the published models used the 2024
  exports. To reproduce a published model, use `--occurrences mpaeu`.
- Predictions cover `--extent` only (the published ones are global). Masks do not move with climate (as upstream).
- No MESS/SHAPE, bootstrap or post-evaluation (table above). ESM pair predictions are not written separately.

**Validation** (2026-12-11, *Sebastes norvegicus*, North Atlantic extent, upstream grids; details in
[VALIDATION.md](VALIDATION.md#r-model-run-mpa_sdm_analysisr-2026-12-11)):

- With the pipeline's own points (`--occurrences mpaeu`), the run reproduces the published model's structure:
  the same realms, depth range (−3,527 to 0 m), 20° blocks and hypothesis (`basevars`); 465 vs 461 thinned fit
  points; all three models good.
- Against the published layers over the North Atlantic, Pearson r is 0.97 (ensemble), 0.97 (rf), 0.96 (xgboost)
  and 0.91 (maxent).
- North Sea, SSP2-4.5 2030–2050, ensemble with the default mask and P10: −26.7 % suitable area (published −24.2 %).
- With today's OBIS/GBIF records (`api`), r = 0.79–0.86 over the North Atlantic. In the North Sea, the change
  becomes +34.7 %, because the records now include about 6,200 new Norwegian/Barents Sea cells and lack about
  1,500 NW Atlantic cells.
- `--fit-mode pretrained` with the published hyper-parameters and variable set (pipeline's points) fits in 0.9 min
  (run 4.8 min instead of 10.3).
  - Against the published layers over the North Atlantic: maxent r = 0.98 (tuned: 0.91), ensemble r = 0.98.
  - In the North Sea, maxent agrees too (r 0.96, against −0.37 tuned). The North Sea SSP2-4.5 2030–2050 ensemble
    change is −9.6 % (published −24.2 %, tuned −26.7 %).
- `--fit-mode finetune` from the published parameters (pipeline points) moved all three:
  - maxent regmult 2 → 3; rf mtry default → double; xgboost rounds 50 → 25, shrinkage 0.1 → 0.2;
  - mean CV CBI rose to 0.66 / 0.80 / 0.75 (pretrained 0.57 / 0.78 / 0.65);
  - fitting took 4.1 min (run 8.0 min); North Atlantic ensemble r = 0.97;
  - North Sea SSP2-4.5 2030–2050 change −22.8 %, the closest to the published −24.2 %.
- Re-using the `api_natl` run's own `log.json` reproduces that run: identical maxent and xgboost maps, an ensemble
  r = 0.86 vs published (0.86 before).
- **ESM** (*Escharina alderi*, 29 published points, ESM-only in the bucket), on the pipeline points:
  - the ESM path ran in 3.1 min (2.5 min pretrained), keeping 12 of 15 pairs;
  - within each model's own fitting-region mask, r = 0.89 around Scotland and 0.85 over the NE Atlantic vs the
    published ESM;
  - SSP2-4.5 2030–2050 around Scotland: −100 % vs −89.8 % published.

  Today's records give 53 points, so `--esm auto` fits full models instead. `mpa_sdm_analysis.py --model esm` reads
  both these and the published ESM layers.
- `run_validation_r.sh` reproduces everything; `tests/compare_r_published.py` does the comparison.

## Species with published models

`data/mpaeu_sdm_species.csv` lists every taxon that has outputs under `s3://obis-maps/sdm/species/`. It has 12,039 rows (built 2026-12-01), the same AphiaIDs as `species-details.csv`. Columns:

- `taxonid`: the WoRMS AphiaID, i.e. `--taxonid`.
- `scientificName`, `authority`, `status`, `valid_AphiaID`, `valid_name`, `rank`, `kingdom` … `genus`: from the project's source list `sdm/source/model=mpaeu/data/all_splist_*.csv`. The name is the one published with the model in its STAC item. 428 taxa are not `accepted` in WoRMS, so check `valid_AphiaID` before joining with other sources.
- `group`, `methods`, `has_ensemble`, `n_scenarios`, `scenarios`, `fit_n_points`, `hab_depth`: from the taxon's STAC item (`sdm/stac/species-catalog/species-mpaeu/species-mpaeu-collection/taxonid={ID}/taxonid={ID}.json`). `methods` uses the `--model` names (`rf` = `rf_classification_ds`). `scenarios` is `all` when all 11 scenario layers exist; at the time of the build every taxon had all 11.
- `in_bat_species_csv`: the AphiaID is in `species-details.csv`, so the tool accepts it.
- `eu_protected`: the id matches `aphiaid` or `mpaeu_taxonid` in `../BAT-LIST-Species_Habitats/eu_protected_marine_species.csv`. 333 taxa match.

**Not every taxon has an ensemble.** Only 9,392 of the 12,039 taxa have one, so the default `--model ensemble` fails for the other 2,647. Pick a model from `methods`. For 1,284 rare taxa the only model is `esm` (ensemble of small models: the score-weighted mean of bivariate Maxent models, one band, threshold row `esm`); analyse them with `--model esm`.

To refresh the list (standard library only, takes about 7 minutes; the STAC items are cached, so a re-run only fetches new taxa; `--refresh` ignores the cache):

```powershell
python build_species_list.py
```

Ids missing from the source list are resolved as AphiaIDs through the WoRMS REST API (`AphiaRecordsByAphiaIDs`). `name_source` records where each name came from (`splist`, `worms` or `stac`).

## Files

| Path | Purpose |
|---|---|
| `mpa_sdm_analysis.py` | The tool (argparse CLI + `MPA_*` environment variables) |
| `mpa_sdm_ssp_analysis.py` | Runs the tool for current + all SSP scenarios × periods and combines the results (see [SSP scenarios](#ssp-scenarios)) |
| `data/species-details.csv` | Species list copied from `BIO-MPA-mpaeu_maps-main` (AphiaID, taxonomy, `possibleLicense`) |
| `data/mpaeu_sdm_species.csv`, `build_species_list.py` | Every taxon that has outputs in the bucket, with its name and taxonomy, the methods and scenarios it has, and whether it is EU-protected. See "Species with published models" |
| `Dockerfile.py`, `requirements.txt` | `python:3.12-slim-bookworm`, pinned rasterio/numpy/pandas/pyarrow/matplotlib/geopandas; non-root user; `ENTRYPOINT` = the script |
| `data/aoi/`, `build_aois.py` | 468 bundled EU marine polygon AOIs in category sub-folders, their index `aois.csv` and source notes, and the script that builds them. See "Bundled AOIs" |
| `tests/` | `test_unit.py`, `test_ssp_unit.py` and `test_bundled_aois.py` (offline), `test_integration_s3.py` (`MPA_RUN_INTEGRATION=1`), `validate_outputs.py` (independent checker; applies polygon AOIs found under `VALIDATE_AOI_DIR`, default `/app/data/aoi`) |
| `run_validation_py.sh`, `VALIDATION.md`, `validation_runs/` | Validation script, its record, and its outputs |
| `mpa_sdm_analysis.R`, `Dockerfile.r` | R script that fits the SDM for one species with `obissdm`, and its pinned R image (see "R script: `mpa_sdm_analysis.R`") |
| `run_validation_r.sh`, `validation_runs_r_20261211/`, `tests/compare_r_published.py` | Validation of the R script (build, error cases, two real runs, analysis with `--base-url`, comparison with the published layers) and its outputs |
| `run_aoi_validation_py.sh`, `validation_runs_20261202_aoi/` | Validation of the bundled AOIs: image build, offline tests, real runs on 10 bundled AOIs and independent output checks (see VALIDATION.md, "Bundled AOI library") |

## Caveats

- `europe` is the rectangular study-area extent, not the irregular study-area polygon.
  For the exact polygon, use `--aoi /app/data/aoi/study_area/mpaeu_study_area.geojson`.
- The bundled AOIs are simplified for the 0.05° grid and are not legal boundaries (see `data/aoi/README.md`).
- Statistics are computed on the 0–100 integer values as published. The rounding to integers by the publishers limits the precision to 1 unit.
- The threshold value comes from the species' `thresholds.parquet` for the selected algorithm.
  For the ensemble, P10 can be high (0.71 for *Sebastes norvegicus*).
- Masks and thresholds are those chosen by the MPA Europe team. Follow their documentation and expert evaluations before using a model.

## Data source and licence

Data: MPA Europe project, WP3 species distribution models, produced by OBIS (IOC-UNESCO). The data are hosted in the public AWS bucket `s3://obis-maps` (anonymous read).
Landing page and notebooks: <https://github.com/iobis/mpaeu_maps>; viewer: `mpaeu_map_platform`; methods: R package `obissdm` (`mpaeu_msdm`).

**Licence:** the dataset as a whole is licensed under **CC BY-NC 4.0**, which respects the licences of the OBIS and GBIF occurrence data used to fit the models.
Many species were fitted with CC BY (or CC0) data only and may instead be used under **CC BY 4.0**.
Check `species.licence` in `summary.json`, which comes from the `possibleLicense` column in `species-details.csv`.
The upstream modelling pipeline (`iobis/mpaeu_sdm`) is licensed under CC BY 4.0.
The code in this folder is MIT-licensed. That licence does not change the data licence.

## Citation

Cite the dataset as:

> Principe, S. C., Provoost, P., Appeltans, W., Assis, J., Burrows, M. T., Stephenson, F., Addamo, A., & Costello, M. J. (2026). *Species distribution models for marine species occurring in European waters - OBIS/MPA Europe* (v1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.23018410

The title, author list and date come from the Zenodo record the DOI resolves to (concept DOI 10.5281/zenodo.23018410, v1.0.0 published 2026-09-28). The upstream `BIO-MPA-mpaeu_maps-main/CITATION.cff` (2025-10-21) still gives the working title *MPA Europe species range maps*, 2025, and lists IOC-UNESCO as an author; the Zenodo record does not.
