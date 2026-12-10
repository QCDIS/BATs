# **How the MPA Europe SDMs are made: the `obissdm` package and the `mpaeu_sdm` pipeline**

**This guide explains how the species distribution models published in `s3://obis-maps/sdm/` are produced, and what each file our [`BAT-SDM_MPAEU`](../src/BAT-SDM_MPAEU/README.md) reads actually means.**

Two upstream code bases are involved, both vendored read-only in this repository:

- **[`src/BIO-MPA-mpaeu_msdm-main`](../src/BIO-MPA-mpaeu_msdm-main/)**: the R package **`obissdm`** (v1.2.0, Silas Principe & Pieter Provoost, OBIS/UNESCO, MIT). It is the toolbox: occurrence download, QC, data preparation, spatial blocking, one fitting module per algorithm, evaluation metrics, ensembling, bootstrap, logging and COG writing.
- **[`src/BIO-MPA-mpaeu_sdm-main`](../src/BIO-MPA-mpaeu_sdm-main/)**: the MPA Europe (WP3) **project pipeline**. It runs `obissdm` for about 12,000 species and makes all the project-specific choices: variables, thresholds of acceptance, masks, file naming and the S3 layout.

In short: `obissdm` knows *how* to fit an SDM; `mpaeu_sdm` decides *what* is fitted and *what* is written.

All citations are `path:line` relative to `src/BIO-MPA-mpaeu_msdm-main/` (prefix `R/`) or `src/BIO-MPA-mpaeu_sdm-main/` (prefix `codes/`, `functions/`, `sdm_conf.yml`). Nothing was run; everything below comes from reading the code. Statements marked **(inferred)** could not be confirmed from the code alone.

---

## **Datasets required and their metadata**

This section lists every external dataset the pipeline reads, and what is assembled from them to fit one species model. It has four tables:

- **A.** sources, access and licences;
- **B.** spatial and temporal metadata;
- **C.** Bio-ORACLE layers in detail;
- **D.** training data for each species model.

Paths are relative to the pipeline root (`src/BIO-MPA-mpaeu_sdm-main/`). For OBIS and GBIF the licence is set per source dataset. Entries marked **(inferred)** are not stated in the code.

### **A. Sources, access and licences**

| # | Dataset | Provider / reference | Access (as in the code) | Version / date | Format | Licence | Used in | Role in the models |
|---|---|---|---|---|---|---|---|---|
| 1 | MPA Europe base files: study area (`mpa_europe_starea_v2.shp`), Marine Realms (`MarineRealms_BO.shp`), FAO zones (`World_Fao_Zones.shp`), FAO-area table (`fao_areas.parquet`) | MPA Europe / OBIS | `aws s3 cp --recursive s3://obis-maps/sdm/source/model=mpaeu/ . --no-sign-request` (`codes/p1_prepare_wd.R:16`) | study area v2 (v3 `.gpkg` used by some post scripts) | ESRI shapefile, parquet | study area: MIT (built from Marine Regions, CC BY 4.0); others not stated | P1 → all steps | Study area for the species list; realms for the fitting region; FAO areas for the `fao_confirmed` flag |
| 2 | Marine biogeographic realms | Costello et al. 2017, *Nat. Commun.* 8:1057 **(inferred from the name)** | inside item 1 (`data/shapefiles/MarineRealms_BO.shp`, `functions/model_species.R:157`) | 30 realms **(inferred)** | shapefile | CC BY 4.0 **(inferred)** | P4 | Fitting region and mask bands 1–4 |
| 3 | OBIS speciesgrids | OBIS ([iobis/speciesgrids](https://github.com/iobis/speciesgrids)) | DuckDB `read_parquet('s3://obis-products/speciesgrids/h3_7/*')` (`codes/get_species_list_grid.R:32`) | snapshot at run time | GeoParquet | per source dataset (CC0 / CC BY / CC BY-NC) | P2 | Candidate species list |
| 4 | WoRMS | World Register of Marine Species, VLIZ | `worrms::wm_record` (API), batches of 50 | at run time | JSON API | CC BY 4.0 | P2 | AphiaID, taxonomy, environment flags, SDM group |
| 5 | GBIF backbone | GBIF | `rgbif::name_backbone_checklist(strict = T)` | at run time | API | CC0 | P2 | GBIF `speciesKey` for each AphiaID |
| 6 | OBIS full occurrence export | OBIS | `https://api.obis.org/export?complete=true` → `obis-datasets.ams3.digitaloceanspaces.com` (`codes/get_species_data_full.R:19-29`); deprecated January 2026 in favour of [obis-open-data](https://github.com/iobis/obis-open-data) | snapshot `data/raw/obis_<date>.parquet` (e.g. 20240625) | parquet | per dataset (CC0 / CC BY / CC BY-NC) | P2 → P3 | Presence (and absence) records |
| 7 | GBIF occurrence monthly export | GBIF on AWS Open Data | `obissdm::occurrence_gbif_db(full_mode = F, …)` (`codes/get_species_data_full.R:52-54`) | monthly snapshot `data/raw/gbif_<date>/` (e.g. 20240726) | partitioned parquet | per dataset (CC0 / CC BY / CC BY-NC) | P2 → P3 | Presence records |
| 8 | Source-dataset citation list | OBIS (MPA Europe) | `datasets_citation.json` in the repo (built by `codes/post_gen_ds_list.R`) | v1.0, 2025-02-13 | JSON (`Title`, `Source`, `Nodes`, `URL`) | — | citation | Attribution of the occurrence data |
| 9 | Sea-path distance grid | derived (`obissdm::outqc_get_distances`) | `codes/get_distances_grid.R` → `data/distances` | built locally | RDS / zarr | — | P3 | Geographic outlier detection |
| 10 | OBIS xylookup values | OBIS xylookup service | `obistools::lookup_xy()` (`R/outqc_environmental.R`) | at run time | API | not stated | P3 | Environmental outlier detection |
| 11 | Mode of life | SeaLifeBase and FishBase (`rfishbase`), then WoRMS attributes | `obissdm::mp_get_ecoinfo()` (`codes/get_habitat_information.R:16-24`) | at run time → `data/species_ecoinfo.csv` | CSV | FishBase / SeaLifeBase CC BY-NC; WoRMS CC BY 4.0 | P2 → P4 | Chooses `depthmean` vs `depthsurf` (`hab_depth`) |
| 12 | FishBase / SeaLifeBase native FAO areas | FishBase, SeaLifeBase | `rfishbase::species()` + item 1 FAO table (`R/mp_standardize.R:700-740`) | at run time | parquet / API | CC BY-NC | P3 | `fao_confirmed` column only (not used to filter) |
| 13 | **Bio-ORACLE v3** ocean layers (table C) | Bio-ORACLE (Assis et al. 2024, *Global Ecol. Biogeogr.* 33:e13813) | ERDDAP `https://erddap.bio-oracle.org`, via `biooracler::download_layers` (`codes/get_env_data.R:29-80`) | v3.0 | NetCDF → GeoTIFF | CC BY 4.0 | P2 → P3/P4 | Predictor variables and the 0.05° base grid |
| 14 | Bio-ORACLE v3 terrain: `bathymetry_mean`, `slope`, `terrain_ruggedness_index` (→ `rugosity`) | Bio-ORACLE | `terrain_characteristics` dataset, same ERDDAP | v3.0 | GeoTIFF | CC BY 4.0 | P2 → P4 | Predictors; bathymetry also sets the depth limits of `fit_region` and is the base of the mask |
| 15 | Wave fetch | Figshare article 8668127 | `https://figshare.com/ndownloader/articles/8668127/versions/1` (`codes/get_add_env_data.R:15`) | version 1 | GeoTIFF | not stated | P2 → P4 | `wavefetch` in the `coastal` hypothesis |
| 16 | Estuaries 2003 v2 | UNEP-WCMC / Sea Around Us (Alder 2003) | manual download from `https://data.unep-wcmc.org/datasets/23` (`codes/get_add_env_data.R:79-80`) | v2 | shapefile | UNEP-WCMC terms (non-commercial) **(inferred)** | P2 | `distestuary` (built but unused) |
| 17 | Derived distance layers: `distcoast`, `seaicedist_*` | derived from items 13–14 | `codes/get_add_env_data.R:53-133` | built locally | GeoTIFF | — | P2 → P4 | `distcoast` for seabirds only; `seaicedist` unused |
| 18 | Post-processing areas: EEZ and protected-seas cells (`eez_cell.rds`, `eez_h3.rds`, `protseas_cell.rds`, `protseas_h3.rds`) | MPA Europe (from Marine Regions EEZ and ProtectedSeas **(inferred)**) | inside item 1 | — | RDS | not stated | post_* only | Richness/habitat summaries; not used by the SDMs |

### **B. Spatial and temporal metadata**

All grids are EPSG:4326 (WGS 84, longitude/latitude). The model grid is the Bio-ORACLE v3 grid: 0.05° cells, 7,200 × 3,600, from −180 to 180° E and −90 to 90° N. A 0.05° cell is about 5.6 km north–south and 5.6 km × cos(latitude) east–west, so about 3.6 km at 50° N.

| # | Dataset | Spatial coverage | Bounding box (W, S, E, N) | Grid / spatial unit | Time coverage | Fields or variables used |
|---|---|---|---|---|---|---|
| 1 | MPA Europe study area | European seas: NE Atlantic, Baltic, Mediterranean, Black Sea, Arctic part | v3 polygon: −35.59, 24.58, 41.80, 84.14 (computed from the bundled `data/aoi/study_area/mpaeu_study_area.geojson`). v2, used by the pipeline, not checked. Pipeline rectangle with a 5° margin: −41, 20, 47, 89 (`codes/prepare_envdata.R`, defined but not applied) | polygon | static | geometry |
| 2 | Marine Realms | global ocean | −180, −90, 180, 90 | 30 polygons **(inferred)** | static | realm polygons intersected with the records |
| 3 | OBIS speciesgrids | global (queried for the study area only) | study area (item 1) | H3 resolution 7 hexagons (mean area ≈ 5.2 km², edge ≈ 1.4 km) | all years in OBIS + GBIF at the snapshot date | `species`, `AphiaID`, `source_obis`, `source_gbif` |
| 4–5 | WoRMS, GBIF backbone | global taxonomy | — | taxon | at run time | `AphiaID`, `kingdom`…`species`, `rank`, `isMarine`/`isBrackish`/`isFreshwater`/`isTerrestrial`, `gbif_speciesKey` |
| 6–7 | OBIS and GBIF occurrences | **global**: all records of each listed species, not clipped to Europe | −180, −90, 180, 90 | points (`decimalLongitude`, `decimalLatitude`), then 1 per 0.05° cell | download: all years up to the snapshot (OBIS 2024-06, GBIF 2024-07). Used: **year ≥ 1950** (`mp_standardize` default `min_year = 1950`, not overridden in `codes/prepare_dataqc.R:36-41`) | coordinates, `year`, `basisOfRecord`, `datasetID`, `absence`, `minimumDepthInMeters` |
| 9 | Sea-path distance grid | global ocean | −180, −90, 180, 90 | 0.05° base aggregated to **0.8°** (`agg_res = 0.8`, `codes/get_distances_grid.R:24`) | static | distances between ocean cells |
| 10 | OBIS xylookup | global | — | point lookup | static climatologies **(inferred)** | `bathymetry`, `sstemperature`, `sssalinity`, `shoredistance` |
| 11–12 | Mode of life; native FAO areas | per species; FAO major fishing areas | — | species; FAO area polygons (0.2° buffer) | at run time | `mode_life`; FAO `AreaCode` |
| 13 | Bio-ORACLE v3 ocean layers | global ocean | −180, −90, 180, 90 | **0.05°, 7,200 × 3,600**; two depth layers: `depthsurf` (surface) and `depthmean` (mean over the water column at the seafloor depth) | current: decades 2000 and 2010 (2000–2020; dataset baselines end in 2018–2020, table C). Future: `dec50` = 2030 + 2040 decades (2030–2050), `dec100` = 2080 + 2090 (2080–2100). Each period is the mean of its two decades (`average_time = T`) | table C |
| 14 | Bio-ORACLE terrain | global ocean | −180, −90, 180, 90 | 0.05° | static (time stamp 1970-01-01) | `bathymetry_mean` (m, negative below sea level), `slope`, `rugosity` |
| 15 | Wave fetch | **European study area only** | extent of `mpa_europe_starea_v2.shp` (`codes/get_add_env_data.R:37-40`) | mosaicked and resampled to the 0.05° grid | static | `wavefetch` |
| 16 | Estuaries | global coasts | −180, −90, 180, 90 | points → 0.05° distance grid (aggregated × 2 for the computation) | 2003 | `distestuary` |
| 17 | `distcoast`, `seaicedist_*` | global ocean | −180, −90, 180, 90 | 0.05° (`distcoast` computed at × 4 aggregation, 0.2°, then disaggregated) | `distcoast` static; `seaicedist` per scenario/period of `siconc` | km |
| 18 | EEZ / protected seas | Europe | study area | 0.05° cells and H3 cells | — | area IDs |

### **C. Bio-ORACLE v3 layers downloaded**

Dataset IDs as in `codes/get_env_data.R:29-46`. Each is downloaded for `depthsurf` and `depthmean` (no `depthmax`), with statistics `min`, `mean` and `max`, for the current period and 5 SSPs × 2 periods. The future ID replaces `baseline_2000_20xx` with `<ssp>_2020_2100`. Units are those of Bio-ORACLE v3 **(inferred: they are not in the code)**.

| Variable | Bio-ORACLE dataset ID (current) | Baseline years | Unit | In `sdm_conf.yml` hypotheses |
|---|---|---|---|---|
| Sea water temperature `thetao` | `thetao_baseline_2000_2019_depthsurf` | 2000–2019 | °C | `thetao_max` (all groups); `thetao_range` (others; surface only, also `ltmin`/`ltmax` downloaded) |
| Salinity `so` | `so_baseline_2000_2019_depthsurf` | 2000–2019 | PSU | `so_min` (photosynthesizers, mammals, others) |
| Sea water speed `sws` | `sws_baseline_2000_2019_depthsurf` | 2000–2019 | m s⁻¹ | `sws_max` (all groups) |
| Dissolved oxygen `o2` | `o2_baseline_2000_2018_depthsurf` | 2000–2018 | mmol m⁻³ | `o2_min` (others) |
| Nitrate `no3` | `no3_baseline_2000_2018_depthsurf` | 2000–2018 | mmol m⁻³ | `no3_min` (photosynthesizers) |
| Photosynthetically active radiation `PAR_mean` | `PAR_mean_baseline_2000_2020_depthsurf` | 2000–2020 | E m⁻² day⁻¹ | `par_min` (photosynthesizers) |
| Sea-ice concentration `siconc` | `siconc_baseline_2000_2020_depthsurf` | 2000–2020 | fraction | `siconc_max` (seabirds, mammals); `seaicedist` |
| Air temperature `tas` | `tas_baseline_2000_2020_depthsurf` | 2000–2020 | °C | `tas_mean` (seabirds) |
| Phytoplankton `phyc` | `phyc_baseline_2000_2020_depthsurf` | 2000–2020 | mmol m⁻³ | not used |
| pH `ph` | `ph_baseline_2000_2018_depthsurf` | 2000–2018 | — | not used |
| Diffuse attenuation `KDPAR_mean` (→ `kd`) | `KDPAR_mean_baseline_2000_2020_depthsurf` | 2000–2020 | m⁻¹ | not used |
| Chlorophyll `chl` | `chl_baseline_2000_2018_depthsurf` | 2000–2018 | mg m⁻³ | not used (depthmean files deleted: no future layers) |
| Silicate `si` | `si_baseline_2000_2018_depthsurf` | 2000–2018 | mmol m⁻³ | not used |
| Mixed-layer depth `mlotst` | `mlotst_baseline_2000_2019_depthsurf` | 2000–2019 | m | not used |
| Terrain `bathymetry_mean`, `slope`, `terrain_ruggedness_index` | `terrain_characteristics` | static | m; °; — | `bathymetry_mean` (all groups); `rugosity` (coastal/complexity) |

The current period requests the 2000 and 2010 decades, but the baselines of `o2`, `no3`, `ph`, `chl` and `si` end in 2018. Bio-ORACLE's last baseline decade is therefore shorter for these variables.

### **D. Training data for each species model**

This is what `model_species()` (`functions/model_species.R`) assembles from the datasets above before fitting one species.

| Component | Built from | Spatial support | Time | Size / rule | Code |
|---|---|---|---|---|---|
| **Presence records (fit points)** | OBIS + GBIF (items 6–7) after QC | 1 point per 0.05° cell, global; then thinned at the first non-autocorrelated distance (5 km classes to 200 km, thinning only if ≥ 10 km) | year ≥ 1950 (no time matching with the environment) | ≥ 30 for full models, 10–29 for ESM; `model_fit_points` in `log.json` | `R/mp_standardize.R`, `outqc_sac_mantel` (`functions/model_species.R:188-195`) |
| QC applied to presences | items 6–7, 9, 10 | — | — | geohash-6 + year duplicates removed; land points moved to the nearest sea cell or dropped; fossil and living specimens dropped; geographic outliers (isolation forest) and bathymetry outliers (MAD) dropped, ≤ 1 % each | `R/mp_standardize.R:126` |
| **Evaluation points** | one whole source dataset held out | 1 per 0.05° cell | year ≥ 1950 | high-spread dataset with ≤ 10 % of the cells; often none; `model_eval_points` | `R/mp_standardize.R:68-100` |
| Absence records | OBIS/GBIF records flagged as absences | 1 per 0.05° cell, cells without presences | year ≥ 1950 | stored as `absence_points` in the species parquet, **not used for fitting** | `functions/components_model_species.R:1350` |
| **Background / quadrature points** | random 0.05° cells of the fitting region | inside `fit_region` | same period as the predictors | max(10,000, 1 % of the cells in the fitting region), or 2 × presences if more; `background_size` | `.cm_calc_quad`, `R/mp_prepare_data.R:57-77` |
| **Fitting region** (where background is drawn) | Marine Realms (item 2) + bathymetry (item 14) + wave fetch for coastal species | realms with records + realms within 0.2°, ∩ depth range of the records ± 50 m | static | mask band 3 (`fit_region`); `ecoregions`, `range_depth` in `log.json` | `.cm_check_ecoregions` |
| **Predictors** | Bio-ORACLE (items 13–14), wave fetch, `distcoast` | 0.05° | current = 2000–2020 mean | 5–8 variables of one hypothesis from `sdm_conf.yml`, chosen by RF CV; `depthmean` for benthic/demersal species, `depthsurf` otherwise; `bathymetry_mean`/`distcoast` dropped for species shallower than 50 m | `get_envofgroup`, `sdm_multhypo` |
| **Cross-validation blocks** | presences + background | square grid; size from the variogram range of the predictors, 0.2–20° | — | 5 folds, 300 (or 800) random assignments, the most balanced kept | `get_block_grid`, `mp_prepare_blocks` |
| **Projection layers** | Bio-ORACLE future layers | 0.05°, global (Europe only for coastal species) | 11 scenarios: current, SSP1-2.6/2-4.5/3-7.0/4-6.0/5-8.5 × 2030–2050 and 2080–2100 | same variables; static layers and layers without a projection kept at their current values | `.cm_predict_models` |

Items 1–2 and 18 are fetched in bulk from the MPA Europe source bucket. Items 3–7 and 10–12 are read live, so a re-run today would use a different snapshot from the published models. Use `log.json` (`model_date`) and `datasets_citation.json` (2025-02-13) to tie a published model to its data. The citation list counts 28,119 source datasets: 23,998 from GBIF, 1,476 from OBIS and 2,645 in both.

The occurrence records span 1950 to the 2024 snapshots, while the "current" environment is the 2000–2020 mean. Records are not matched to the environment of their year, so the models describe a long-term niche rather than a contemporary one.

---

## **1. Overview of the data flow**

An editable draw.io version of this diagram is in [DOCS-obissdm_mpaeu_sdm_dataflow.drawio](./DOCS-obissdm_mpaeu_sdm_dataflow.drawio) (open it with [app.diagrams.net](https://app.diagrams.net) or the draw.io desktop app / VS Code extension).

```mermaid
flowchart TD
    subgraph P1["p1_prepare_wd.R"]
      A0["S3 source files<br/>s3://obis-maps/sdm/source/model=mpaeu/<br/>(shapefiles, realms, FAO areas)"]
    end
    subgraph P2["p2_download_data.R"]
      A1["Species list<br/>get_species_list_grid.R<br/>OBIS speciesgrids H3-7 ∩ study area<br/>+ WoRMS taxonomy"]
      A2["Occurrences<br/>get_species_data_full.R<br/>OBIS full export + GBIF AWS export<br/>(occurrence_gbif_db)"]
      A3["Bio-ORACLE v3<br/>get_env_data.R → obissdm::get_env_data<br/>min/mean/max, depthsurf + depthmean<br/>current, 5 SSP × dec50/dec100"]
      A4["Extra layers<br/>get_add_env_data.R<br/>wavefetch, distcoast, …"]
      A5["Mode of life<br/>get_habitat_information.R<br/>mp_get_ecoinfo (SeaLifeBase/FishBase/WoRMS)"]
    end
    subgraph P3["p3_prepare_data.R"]
      B1["QC + fit/eval split<br/>prepare_dataqc.R → mp_standardize<br/>dedup, land, outliers, 1 pt per 0.05° cell<br/>data/species/key=ID.parquet"]
      B2["VIF screening (manual)<br/>prepare_envdata.R → sdm_conf.yml"]
    end
    subgraph P4["p4_model_distributions.R → model_fit.R → model_species()"]
      C1["≥30 fit points?"]
      C2["Realm + depth mask, SAC thinning<br/>quadrature, spatial blocks<br/>hypothesis choice (RF)"]
      C3["maxent · rf (down-sampled) · xgboost<br/>tuned by spatial-block CV on CBI"]
      C4["Keep models with mean CV CBI ≥ 0.3"]
      C5["Predict 11 scenarios ×100 → uint8 COG<br/>ensemble = median of good models"]
      C6["thresholds.parquet · 7-band mask<br/>metrics · log.json"]
    end
    subgraph ESM["model_fit_esm.R (separate run)"]
      E1["10–29 fit points:<br/>ESM = bivariate Maxent,<br/>Somers' D-weighted mean"]
    end
    subgraph POST["post_* (separate runs)"]
      D1["post_bootstrap.R → what=bootcv"]
      D2["post_generate_stac.R → STAC → s3://obis-maps/sdm/stac"]
    end
    A0 --> P2
    A1 --> A2 --> B1
    A3 --> B2
    A4 --> B2
    A5 --> C2
    B1 --> C1
    B2 --> C2
    C1 -- yes --> C2 --> C3 --> C4 --> C5 --> C6
    C1 -- "no (low_data / no_data)" --> E1
    C6 --> D1 --> D2
    E1 --> D2
    D2 --> S3["s3://obis-maps/sdm/species/taxonid=ID/model=mpaeu/…<br/>(upload of the results is not in the repo)"]
    S3 --> BAT["BAT-SDM_MPAEU<br/>windowed COG reads, mask, threshold, statistics"]
```

---

## **2. The `obissdm` package**

### **2.1 Purpose and dependencies**

`obissdm` was written "to hold the functions used to generate the SDMs for the MPA Europe project" (`DESCRIPTION`). The README still calls it "under development" and only mentions OBIS/GBIF download; the code is far ahead of that. `NEWS.md` is nearly empty (1.2.0: "Added new information on log file").

**Declared imports** (`DESCRIPTION`): cli, arrow, dplyr, rgbif, tidyr, terra, modEvA, precrec, robis, geohashTools, sf, blockCV (≥ 3.1.3), glue, maxnet, glmnet, randomForest, dismo, lightgbm, mgcv, fs, yaml, ecodist, spThin, future, furrr, reticulate.

**Used but not declared** (from `pkg::` calls in `R/`): `xgboost`, `gbm`, `prg`, `isotree`, `obistools`, `worrms`, `rfishbase`, `stringr`, `rlang`, `jsonlite`, `sys`, `leaflet`, `listviewer`, `DBI`, `duckdb`, `gbifdb`, `lubridate`, `virtualspecies`, `ecospat`, `biomod2`, `assertthat`, `storr`, `minioclient`, `data.table`, `biooracler` (and the Python `polars` via reticulate, and the `rio-cogeo` CLI). A clean `install_github` gives a package that installs but fails at run time. The pipeline's `requirements.R` installs these separately.

**Not attached:** `NAMESPACE` imports `arrow`, `dplyr`, `parallel`, `reticulate`, `rgbif`, `tidyr`, but **not `terra`**. Many functions call bare `rast()`, `mask()`, `global()`, `nlyr()`, `ext()` (e.g. `R/sdm_addons.R:230`, `:513`; `R/sdm_tools.R:30`). They only work when the user has run `library(terra)` first, as the pipeline does.

### **2.2 Key data structures**

| Class | Made by | Contents |
|---|---|---|
| `sdm_dat` | `mp_prepare_data()` (`R/mp_prepare_data.R:38`) | `training` (data.frame: `presence` 0/1 + one column per variable), `coord_training` (lon/lat), `eval_data`, `coord_eval`, `sp_range` (sf or NULL), `quad_number`, `species`. `mp_prepare_blocks()` adds `blocks = list(n, folds = list(spatial_grid = <fold id per row>, …), gen_method, grid_resolution)` (`R/mp_prepare_blocks.R:276`). |
| `sdm_options` | `sdm_options()` (`R/sdm_modules.R:89`) | Named list of hyper-parameter grids, one per algorithm (table 2.5). |
| `sdm_result` | each `sdm_module_*()` | `name` (e.g. `maxent`, `rf_classification_ds`, `xgboost`), `model` (the native fitted object), `variables`, `n_pts`, `timings`, `cv_method`, `parameters` (best tune), `cv_metrics` (one row per fold), `full_metrics` (fit-data metrics), `eval_metrics` (independent data, if any). An S4 `predict` method dispatches on `name` (`R/sdm_addons.R:817`). |
| `sdm_esm_result` | `sdm_module_esm()` (`R/sdm_modules.R:2094`) | A list of bivariate `sdm_result` Maxent models with `attr(, "scores")` = their weights. |
| `sdm_mult_result` | `sdm_multhypo()` (`R/sdm_modules.R:203`) | Best model plus the metric for each variable "hypothesis". |
| log list | `gen_log()` (`R/sdm_tools.R:226`) | Skeleton of `log.json` (section 4.4). |

### **2.3 Function reference**

Exported functions grouped by workflow stage. "Used" = called by the MPA Europe pipeline.

| Stage | Function | File | What it does | Used |
|---|---|---|---|---|
| **Taxonomy** | `name_to_aphia`, `key_to_aphia` | `R/taxon_matching.R:22, 130` | WoRMS AphiaID from a name or a GBIF key (via `worrms`) | alt. |
| | `get_gbif_keys` | `R/gbif_keys.R:55` | GBIF taxon keys from names/AphiaIDs | alt. |
| **Occurrences** | `mp_get_obis` | `R/mp_get.R:32` | OBIS download (`start_year = 1950`), saved as parquet | alt. |
| | `mp_get_gbif` | `R/mp_get.R:164` | GBIF download request (`SIMPLE_PARQUET`) | alt. |
| | `occurrence_gbif`, `occurrence_gbif_db` | `R/gbif_download.R:68, 329` | GBIF API search/download; or a query of the GBIF AWS monthly export with duckdb/`gbifdb` | **yes** (`_db`) |
| | `mp_get_local`, `split_dataset` | `R/mp_get.R:409`, `R/split_dataset.R:72` | Split a big local export into one parquet per species | alt. |
| **Ecology** | `mp_get_ecoinfo` | `R/mp_get_ecoinfo.R:39` | Mode of life (benthic/pelagic/…) from SeaLifeBase → FishBase → WoRMS, optionally from higher taxa | **yes** |
| **QC** | `mp_standardize` | `R/mp_standardize.R:126` | The full per-species QC (2.4.1) | **yes** |
| | `outqc_dup_check` | `R/mp_dup_check.R:27` | Duplicates by geohash (precision 6) + year | via standardize |
| | `outqc_geo` | `R/outqc_geographic.R:39` | Geographic outliers: mean distance to k = 15 nearest records (IQR × 3, MAD × 6) or isolation forest ≥ 0.8; max 1 % removed | via standardize |
| | `outqc_env` | `R/outqc_environmental.R:47` | Environmental outliers on `obistools::lookup_xy` values (bathymetry, SST, SSS, shore distance) | via standardize |
| | `outqc_get_distances`, `outqc_dist_tozarr`, `outqc_dist_tords`, `outqc_query_distances`, `outqc_get_base` | `R/outqc_get_info.R` | Pre-compute sea-path distances between grid cells (barrier aware) for `outqc_geo` | **yes** (`get_distances_grid.R`) |
| | `outqc_sac`, `outqc_sac_mantel` | `R/outqc_sac.R:49, 272` | First non-autocorrelated distance (5 km classes up to 200 km); thin with `spThin` if ≥ 10 km | **yes** (`_mantel`) |
| **Environment** | `get_env_data` | `R/get_env_data.R:110` | Bio-ORACLE v3 download via `biooracler` ERDDAP; optional time averaging | **yes** |
| | `gen_configuration`, `get_conf` | `R/gen_get_conf.R:19, 93` | Write / read `sdm_conf.yml` | **yes** |
| | `get_listbygroup` | `R/gen_get_conf.R:132` | Assign `sdm_group` to each species from the YAML rules | **yes** |
| | `get_envofgroup` | `R/gen_get_conf.R:271` | Load the variable stack for a group, depth, scenario, period and hypothesis | **yes** |
| **Data / quadrature** | `mp_prepare_data` | `R/mp_prepare_data.R:38` | Build `sdm_dat`; sample quadrature (background) points; extract env values | **yes** |
| | `as_cell` | `R/sdm_tools.R:17` | One point per raster cell | — |
| **Blocking / CV** | `get_block_grid` | `R/mp_prepare_blocks.R:518` | Block size from `blockCV::cv_spatial_autocor` on the variables, clamped to 0.2–20° | **yes** |
| | `mp_prepare_blocks` | `R/mp_prepare_blocks.R:60` | Folds: `spatial_grid`, `spatial_lat`, `random`; `blockcv` or `manual` method | **yes** (manual) |
| | `manual_block` | `R/mp_prepare_blocks.R:318` | Fast random assignment of grid cells to k folds; keeps the iteration with the most even presences | via blocks |
| | `folds_info`, `plot_folds` | `R/mp_prepare_blocks.R:476, 405` | Diagnostics | — |
| **Fitting** | `sdm_fit` | `R/sdm_modules.R:29` | Dispatcher to the modules (ESM is not in the switch) | — |
| | `sdm_options` | `R/sdm_modules.R:89` | Default hyper-parameter grids | **yes** |
| | `sdm_multhypo` | `R/sdm_modules.R:203` | Fit one model per variable set; return the best by mean CV metric | **yes** (with rf) |
| | `sdm_module_maxent` | `R/sdm_modules.R:308` | `maxnet` | **yes** |
| | `sdm_module_rf` | `R/sdm_modules.R:964` | `randomForest`, classification, down-sampled | **yes** |
| | `sdm_module_xgboost` | `R/sdm_modules.R:1627` | `xgboost`, `binary:logistic` | **yes** |
| | `sdm_module_esm` | `R/sdm_modules.R:2094` | Ensemble of small (bivariate Maxent) models | **yes** |
| | `sdm_module_glm`, `_gam`, `_lasso`, `_brt`, `_lgbm` | `R/sdm_modules.R:1216, 1400, 475, 697, 1834` | GLM, GAM (`mgcv::bam`), glmnet, `gbm`, LightGBM | no |
| **Evaluation** | `eval_metrics` | `R/sdm_addons.R:111` | AUC, CBI, PR-AUC, PRG and threshold metrics (2.6) | **yes** |
| | `ensemble_eval` | `R/sdm_addons.R:626` | Metrics for an ensemble raster (broken, 2.7) | no |
| | `variable_importance`, `variable_importance_esm` | `R/sdm_addons.R:368, 430` | Permutation importance: 1 − cor(original, shuffled) prediction, 10 iterations | **yes** |
| | `resp_curves`, `plot.sdm_respcur` | `R/sdm_addons.R:217, 275` | Response curves (other variables at their mean) | **yes** |
| **Ensemble** | `ensemble_models` | `R/sdm_addons.R:505` | `mean` / `median` (+ SD layer) or committee averaging of rasters | **yes** (median) |
| | `ensemble_respcurves` | `R/sdm_addons.R:562` | Ensemble of response curves | **yes** |
| **Uncertainty** | `model_bootstrap` | `R/post_bootstrap.R:25` | Refit with fixed best parameters on resampled data | **yes** |
| **Output** | `cogeo_optim` | `R/sdm_tools.R:141` | `rio cogeo create` + `validate`; renames `x.tif` → `x_cog.tif` and deletes the original | **yes** |
| | `gen_log`, `save_log`, `view_log` | `R/sdm_tools.R:226, 297, 307` | Log skeleton → JSON | **yes** |
| | `save_sdm` | `R/sdm_addons.R:331` | Save model/metrics (broken, 2.7) | no |
| **Post-processing** | `post_prepare` | `R/post_processing.R:106` | Zonation layers: mask, threshold ×100, subtract weighted bootstrap SD | (Zonation) |
| | `find_file`, `parquet_to`, `deband`, `recent_file` | `R/post_tools.R`, `R/utils.R:29` | Utilities | `recent_file` |
| **Testing** | `gen_vsp` | `R/gen_vsp.R:88` | Virtual species via `virtualspecies` | pre-tests |
| | `plot_leaflet` | `R/sdm_tools.R:68` | Quick map | — |

`.maxent_cv`, `.rf_cv`, `.xgb_cv`, `.glm_cv`, … are exported internal helpers that run the per-fold fits.

### **2.4 Workflow stages in detail**

#### **2.4.1 Occurrence QC: `mp_standardize()`**

Documented in `R/mp_standardize.R:68-120`. For each species:

1. Read the most recent OBIS and GBIF files (duckdb, arrow or polars).
2. Keep records with `year >= min_year` (1950). Drop `FOSSIL_SPECIMEN` and `LIVING_SPECIMEN` by default. Absence records are kept separately.
3. Remove duplicates across OBIS and GBIF by geohash (precision 6, about 1.2 km × 0.6 km) and year (`outqc_dup_check`).
4. Remove points on land (`remove_land = TRUE`), or move them to the nearest valid sea cell of the base raster if they are within `approximate_limit` cells (`approximate_land = TRUE`).
5. Tag outliers on one-point-per-cell data (only if ≥ 5 cells):
   - **geographic** by default `isoforest` (`geo_method`), using the pre-computed sea-path distances;
   - **environmental** by default `mad` on `bathymetry` (`env_method`, `env_variable`).
   At most `out_threshold = 0.01` (1 %) of records can be removed by each method.
6. Thin to **one record per cell of the base raster**. The pipeline passes `thetao_baseline_depthsurf_mean.tif`, so 0.05°.
7. **Hold out one dataset for evaluation.** Datasets are ranked by the spatial spread of their points (RMS deviation of coordinates). Among the top 50 %, the one with the smallest share of all cells is chosen, provided its share is ≤ `eval_max_impact = 10` %. Its points become `eval_points`; the rest are `fit_points`.
8. Flag `fao_confirmed` = point inside a FAO area listed as native in FishBase/SeaLifeBase (0.2° buffer).
9. Write `data/species/key=<taxonID>.parquet` with `decimalLongitude, decimalLatitude, data_type, dataset_sel, taxonID, species, fao_confirmed` (+ min/max year per cell).

The pipeline calls it with `reader = "duckdb", narm_out = FALSE` (`codes/prepare_dataqc.R:36-41`).

#### **2.4.2 Environmental data: `get_env_data()` and `get_envofgroup()`**

- `get_env_data()` downloads Bio-ORACLE datasets through `biooracler::download_layers` for each statistic (`min`, `mean`, `max`), each period and each SSP (dataset IDs are rewritten from `baseline_2000_20xx` to `<ssp>_2020_2100`). With `average_time = TRUE`, multi-decade downloads are averaged into one layer (`R/get_env_data.R:180-186`). Files go to `data/env/current/`, `data/env/future/<ssp>/`, `data/env/terrain/`.
- `get_envofgroup()` (`R/gen_get_conf.R:271`) resolves names like `thetao_max` to files. The search order matters for interpretation:
  1. the requested depth layer (`depthsurf` / `depthmean`) for that scenario/period;
  2. **the surface layer** if that depth is missing (`surface_ifnot = TRUE`);
  3. the terrain folder (static layers such as bathymetry, rugosity, wavefetch);
  4. for a future scenario, **the current layer** (`keep_in_future = TRUE`).

  So a variable without a future projection is held constant in the future, and a missing bottom layer silently becomes a surface layer. A variable not found at all is just dropped, with a message.

#### **2.4.3 Quadrature / background: `mp_prepare_data()`**

- Presences get `presence = 1` and their env values.
- `quad_number` points (default 10,000) are sampled **without replacement from all non-NA cells** of the env stack and get `presence = 0` (`R/mp_prepare_data.R:57-77`). These are background/quadrature points, not absences, and they may fall on presence cells.
- If the evaluation set has only presences, 10 × as many background points are added to it (`:108-120`).
- The pipeline sets the number itself (section 3.4): 1 % of the non-NA cells of the masked fitting region, at least 10,000, or 2 × the presences if there are more presences than that.

#### **2.4.4 Spatial blocking: `get_block_grid()` + `mp_prepare_blocks()`**

- `get_block_grid()` fits a variogram range with `blockCV::cv_spatial_autocor` on the environmental variables (subsampled to 5,000 points if > 10,000), converts metres to degrees with `/1000/111`, clamps to `[0.2°, 20°]`, and returns a raster grid covering the layers (`R/mp_prepare_blocks.R:518-574`).
- `mp_prepare_blocks(method = "manual")` assigns grid cells containing points randomly to `nfolds = 5` folds, `n_iterate` times, and keeps the assignment with the smallest SD of presences per fold (`manual_block`, `:318-379`). With `retry_if_zero`, the grid is aggregated or disaggregated by 2 until no fold has zero presences or background points.
- Folds are used **only for tuning and CV metrics**. The final model is refitted on all training data.

#### **2.4.5 Algorithms and hyper-parameters**

Every module follows the same pattern: expand the grid → for each combination, fit on k−1 folds and predict the left-out fold (`.xxx_cv`) → average the per-fold metrics → **choose the combination with the highest mean CV metric (default `cbi`, Continuous Boyce Index)** → refit on all training data → compute `full_metrics` on the training data and `eval_metrics` on the held-out dataset.

| Algorithm | Engine | Package default grid (`sdm_options`) | Grid used by MPA Europe (`codes/model_fit.R:70-77`) | Output scale | Name / file token |
|---|---|---|---|---|---|
| **Maxent** | `maxnet::maxnet(addsamplestobackground = T)` (`R/sdm_modules.R:366`) | features `"lq"`; regmult 0.5–2 by 0.5 | features `c("lq", "h")` (linear+quadratic, or hinge only); regmult 1, 2, 3, 4 → 8 combinations | **cloglog** (0–1) | `maxent` |
| **Random forest** | `randomForest`, `presence` as factor, `sampsize = c(n_pres, n_pres)` (`:1070-1082`) | 500 trees; mtry = floor(√p), 2 × that, or p; classification; down-sampled | package default (3 combinations) | **class-1 vote fraction** (0–1) | `rf_classification_ds` |
| **XGBoost** | `xgboost(objective = "binary:logistic", nthread = 1)` (`:1712`) | shrinkage 0.1/0.3/0.5; gamma 0/2/4; depth 3/5; rounds 10/50/100; scale_pos_weight 1 | shrinkage 0.1/0.3; gamma 0/4; depth 3/5; rounds 10/50/100; scale_pos_weight `"balanced"` (n_bg / n_pres) or `"equal"` (1) → 48 combinations | **logistic probability** (0–1) | `xgboost` |
| **ESM** | `sdm_module_maxent` on every pair of variables (`:2094-2170`) | features `"lq"`; regmult 2, 3 | package default | weighted mean of cloglog | `esm` |
| GLM | `glm` binomial, linear + quadratic, presences weight 1 and background weight n_pres/n_bg (`:1216`) | naive weighting | not used | — | `glm_normal` |
| GAM | `mgcv::bam`, `s(x, k, bs = "cr")`, fREML (`:1400`) | k 5/10; select F/T | not used | — | `gam_normal` |
| LASSO / elastic net | `glmnet::cv.glmnet` on linear + squared terms, `lambda.1se` (`:475`) | alpha 0/0.5/1 | not used | — | `lasso`/`elasticnet`/`ridge` |
| BRT | `gbm` bernoulli (`:697`) | 100 trees, depth 1, lr 0.01, bag 0.75 | not used | — | `brt` |
| LightGBM | `lightgbm::lgb.train`, 1000 iterations (`:1834`) | depth 2–4, lr 0.001–0.1 | not used | — | `lgbm` |

GLM, GAM, LASSO and BRT can also use IWLR (`wt = 10^6^(1−p)`) or DWPR (Poisson with weights `total_area / n_bg`) point-process weighting, followed by 0–1 min–max normalisation.

**ESM in detail** (Breiner et al. 2018):

- One Maxent model per pair of variables. With 6 variables that is 15 models, each tuned on the spatial folds by CBI.
- Score = **Somers' D = 2 × mean CV AUC − 1** (`esm_metric = "dsomers"`). Pairs with a score below 0 are dropped (`:2134-2160`).
- The scores become the weights of the weighted mean prediction. That weighted mean is computed by the pipeline, not by the package.

The three "full" algorithms do not produce the same kind of number. Maxent cloglog, the RF vote fraction and the XGBoost logistic output are on different scales, so the "ensemble" is a median of three differently calibrated suitability indices, not of probabilities of presence.

#### **2.4.6 Evaluation metrics: `eval_metrics()`**

`R/sdm_addons.R:111-193` returns a named vector:

| Metric | Source | Note |
|---|---|---|
| `auc` | `precrec` ROC AUC | presence vs background |
| `pr` | `precrec` PR AUC | |
| `prg` | `prg::calc_auprg` | precision-recall-gain |
| `cbi` | `modEvA::Boyce` | **the tuning and acceptance metric** |
| `tss_*`, `spec_*`, `sens_*`, `kap_*`, `fmeas_*`, `opr_*`, `upr_*` | `modEvA::threshMeasures` | each at three thresholds: `maxsss`, `mtp`, `p10` |

The thresholds inside `eval_metrics()` come from `modEvA::getThreshold`. `p10` is implemented as `MTP` with `quant = 0.1` (`:141-144`). These thresholds are used **only to compute metrics**. The thresholds published in `thresholds.parquet` are computed separately by the pipeline (section 3.5).

#### **2.4.7 Prediction**

`predict(<sdm_result>, layers)` dispatches on `name` (`R/sdm_addons.R:817-995`):

- Maxent: `predict(layers, model, type = "cloglog")`.
- RF: `type = "prob"`, second layer (class "1").
- XGBoost: extracts the layer values to a matrix, predicts, and writes the values back into a raster.

There is no predict method for `sdm_esm_result`; the pipeline predicts each part and weights them itself.

#### **2.4.8 Ensemble: `ensemble_models()`**

`ensemble_models(ens_method, ...)` stacks rasters and returns:

- for `mean` or `median`: that statistic plus `stdev()` across models as a second layer `sd_ensemble`;
- for `comm_average`: `sum / length(stack)` (see bug 7 in section 2.7).

The pipeline uses `median`.

#### **2.4.9 Bootstrap: `model_bootstrap()`**

`model_bootstrap()` refits an algorithm with the best parameters from the log (no tuning) on a resampled `sdm_dat` (`R/post_bootstrap.R:25`). ESM is rebuilt from the stored variable pairs and per-part parameters.

#### **2.4.10 Output: `cogeo_optim()` and `gen_log()`**

- `cogeo_optim(file)` shells out to `rio cogeo create` and then `rio cogeo validate`. On success it **deletes the original and leaves `<name>_cog.tif`** (`R/sdm_tools.R:141-175`). That is where the `_cog` suffix in every S3 file name comes from.
- `gen_log(algos)` builds the log skeleton (section 4.4).

### **2.5 Typical call sequence**

This is a condensed version of what `functions/model_species.R` does for one species:

```r
library(obissdm); library(terra)
env   <- get_envofgroup("others", depth = "depthmean", load_all = TRUE)   # list(layers, hypothesis)
pts   <- arrow::read_parquet("data/species/key=127160.parquet")
fit   <- pts[pts$data_type == "fit_points", ]; ev <- pts[pts$data_type == "eval_points", ]
fit   <- outqc_sac_mantel(fit[, 1:2], env$layers[[env$hypothesis[[1]]]])  # SAC thinning
sp    <- mp_prepare_data(fit, eval_data = ev, species_id = "Solea solea",
                         env_layers = env$layers, quad_number = 10000)
grid  <- get_block_grid(sp, env$layers, sel_vars = env$hypothesis$basevars)
sp    <- mp_prepare_blocks(sp, method = "manual", block_types = "spatial_grid",
                           n_iterate = 300, retry_if_zero = TRUE, manual_shp = grid)
best  <- sdm_multhypo(sp, sdm_method = "rf", variables = env$hypothesis)  # pick variable set
opts  <- sdm_options(); opts$maxent$features <- c("lq", "h"); opts$maxent$remult <- 1:4
m_max <- sdm_module_maxent(sp, options = opts$maxent)                       # tune on CBI, refit
m_rf  <- sdm_module_rf(sp); m_xgb <- sdm_module_xgboost(sp)
p     <- predict(m_max, env$layers[[m_max$variables]])                      # 0-1 raster
ens   <- ensemble_models("median", p_max, p_rf, p_xgb)                      # median + sd
```

### **2.6 Behaviour that is easy to miss**

1. **Hyper-parameters are chosen on the same spatial folds that produce the reported CV metrics.** `cv_metrics` is the CV result of the winning combination (`R/sdm_modules.R:390`). It is therefore slightly optimistic: there is no nested CV.
2. **The variable set is chosen with RF only**, then reused for Maxent and XGBoost (`sdm_multhypo` with `sdm_method = "rf"` in the pipeline).
3. **Maxent adds presences to the background** (`addsamplestobackground = T`, with a code comment "Change to F", `:372`).
4. **RF down-sampling** draws n_pres background points per tree (`sampsize = c(n_pres, n_pres)`), so each tree sees a balanced sample. It aborts if there are more presences than background points (`:1025`).
5. **`full_metrics` are computed on the training data**, including background points, so they are optimistic. Only `eval_metrics` (the held-out dataset) are independent; that dataset is often absent.
6. **Random folds** always use `sample(1:5)` whatever `nfolds` is (`R/mp_prepare_blocks.R:131, 270`).
7. **Quadrature points are sampled without replacement from all valid cells.** `mp_prepare_data` errors if `quad_number` exceeds the number of cells (`R/mp_prepare_data.R:67`). NA rows are only removed when quadrature points were generated (`:72-76`).
8. **The environmental outlier cap only removes high values.** In `outqc_env`, only the top `limit_rem` share of values **ordered decreasingly** can be flagged (`R/outqc_environmental.R`, `order(x, decreasing = T)`). For bathymetry this means only one tail can ever be removed.
9. **`get_envofgroup()` substitutes silently** (surface for bottom, current for future), as described in 2.4.2.

### **2.7 Bugs noticed in `obissdm`**

None of these affects the three algorithms MPA Europe actually publishes, except where noted.

| # | Where | Problem |
|---|---|---|
| 1 | `R/sdm_modules.R:612-618` (`lasso`) | `pred_final` is normalised but `pred_full` is evaluated; with IWLR/DWPR the full metrics use un-normalised values. |
| 2 | `R/sdm_modules.R:745` (`brt`, DWPR) | `total_area` is never read from options → error. |
| 3 | `R/sdm_modules.R:1004, 1018` (`rf`, regression) | `ncol(preds)` on a scalar gives `NULL`, so mtry is always 1. Classification (used) is fine. |
| 4 | all `.xxx_cv` | Loop over `seq_len(length(unique(blocks)))` assumes fold IDs 1..k; a fold that ends up empty shifts the IDs. |
| 5 | `R/sdm_addons.R:332-337` (`save_sdm`) | Uses `x` instead of `model` → error. |
| 6 | `R/sdm_addons.R:636, 646` (`ensemble_eval`) | Typo `emsemble` → error. |
| 7 | `R/sdm_addons.R:526` (`ensemble_models`, `comm_average`) | Divides by `length(SpatRaster)` (cells × layers) instead of `nlyr`. |
| 8 | `R/post_bootstrap.R:139, 301, 426` (`model_bootstrap`) | `final_alpha_param` (lasso), `var_names` (glm), `to_hold` (lgbm) undefined. BRT is always Poisson. maxent/rf/xgboost/esm (used) are fine. |
| 9 | `R/post_tools.R:150` (`deband`) | `save_file` undefined. `find_file` hard-codes `../mpaeu_sdm/`. |
| 10 | `R/gen_get_conf.R:166` (`get_listbygroup`) | `str_split(…, "&\\|")` splits only on the literal `&\|`, so the column-existence check sees whole expressions. The grouping still works because `case_when` evaluates them. |
| 11 | `R/mp_prepare_blocks.R:184` | Retries call `manual_block` without `legacy`. |
| 12 | `DESCRIPTION` / `NAMESPACE` | Many undeclared dependencies; `terra` not imported (2.1). |

---

## **3. The `mpaeu_sdm` pipeline**

### **3.1 Run order**

The pipeline is run from the repository root in four steps. The README also names a `p5_stack_habitats.R` that does not exist.

| Step | Script | What it does |
|---|---|---|
| **P1** | `codes/p1_prepare_wd.R` | **Manual** `aws s3 cp s3://obis-maps/sdm/source/model=mpaeu/ .` (shapefiles, realms, FAO zones); `requirements.R`; `check.R`. |
| **P2** | `codes/p2_download_data.R` | Species list (`get_species_list_grid.R`), occurrences (`get_species_data_full.R`), Bio-ORACLE (`get_env_data.R`), extra layers (`get_add_env_data.R`), mode of life (`get_habitat_information.R`). |
| **P3** | `codes/p3_prepare_data.R` | QC (`prepare_dataqc.R` → `mp_standardize`, 6 workers); VIF screening (`prepare_envdata.R`, then a manual variable choice). |
| **P4** | `codes/p4_model_distributions.R` | Only `codes/model_fit.R`: `model_species()` for every species, 40 cores, status tracked in a `storr` store. |
| ESM | `codes/model_fit_esm.R` | **Separate, not called by P4.** Re-runs species with status `low_data` / `no_data` through `model_species_esm()`. |
| Post | `codes/post_bootstrap.R`, `model_thermal.R`, `post_restrict.R`, `post_div_richness.R`, `post_habitat.R`, `post_prep_layers_zonation.R`, `post_gen_ds_list.R`, `post_generate_stac.R` | Bootstrap uncertainty, thermal envelope, dispersal restriction, richness/habitat stacks, Zonation inputs, dataset list, STAC catalogue. |

Not called by any `p*` script but needed: `codes/get_distances_grid.R`, which pre-computes the sea-path distances that the geographic outlier QC reads.

The external datasets each step needs are listed, with their metadata, in [Datasets required and their metadata](#datasets-required-and-their-metadata) at the top of this guide.

### **3.2 Species list and groups**

- `get_species_list_grid.R` intersects H3 resolution-7 cells of the study area (`mpa_europe_starea_v2.shp`) with the OBIS **speciesgrids** product (OBIS + GBIF) in DuckDB.
- It keeps rank `Species`, drops Archaea/Bacteria/Fungi/Protozoa/Viruses and freshwater-only taxa (using the WoRMS environment flags), adds GBIF keys, and writes `data/all_splist_<date>.csv` with `taxonID = AphiaID`.
- **SDM groups** (`sdm_conf.yml:260-264`), assigned by `get_listbygroup`:

| Group | Rule | Hypotheses (variable sets) |
|---|---|---|
| `seabirds` | `class == 'Aves'` | `basevars`: tas_mean, siconc_max, thetao_max, bathymetry_mean, distcoast, sws_max; `coastal`: + wavefetch |
| `photosynthesizers` | kingdom Chromista or Plantae | `basevars`: thetao_max, bathymetry_mean, sws_max, so_min, no3_min, par_min; `coastal`: + wavefetch + rugosity; `complexity`: + rugosity |
| `mammals` | `class == 'Mammalia'` | `basevars`: siconc_max, thetao_max, bathymetry_mean, sws_max, so_min; `coastal`; `complexity` |
| `others` | everything else (fish, invertebrates, …) | `basevars`: thetao_max, thetao_range, bathymetry_mean, sws_max, so_min, o2_min; `coastal`: + wavefetch + rugosity; `complexity`: + rugosity |

Variable codes: `thetao` = sea temperature, `so` = salinity, `sws` = sea water speed, `o2` = dissolved oxygen, `no3` = nitrate, `par` = photosynthetically active radiation, `siconc` = sea-ice concentration, `tas` = air temperature, `wavefetch` = wave exposure, `rugosity` = terrain ruggedness index.

- **Depth layer per species.** `mode_life` comes from SeaLifeBase/FishBase/WoRMS (gap-filled from genus and family). It maps to `depthmean` if it contains benthic/demersal/bottom, otherwise to `depthsurf` (`functions/components_model_species.R:1334-1347`). This is the `hab_depth` field in `log.json` and the STAC item.

### **3.3 Environmental layers**

`codes/get_env_data.R`:

- **Bio-ORACLE v3** variables: thetao, so, PAR, phyc, ph, sws, siconc, o2, KDPAR, no3, chl, tas, si, mlotst. Each is downloaded as `depthsurf` and `depthmean`; no `depthmax`.
- Statistics: min, mean, max. Temperature also has range, ltmin and ltmax, but **surface only**.
- Periods, each the mean of two Bio-ORACLE decades (`average_time = TRUE`):
  - `current` = decades 2000 + 2010 (2000–2020);
  - `dec50` = 2030 + 2040 (2030–2050);
  - `dec100` = 2080 + 2090 (2080–2100).
- Scenarios: ssp126, ssp245, ssp370, ssp460, ssp585.
- Terrain (static): `bathymetry_mean`, `slope`, `terrain_ruggedness_index` (renamed `rugosity`).
- Resolution: native Bio-ORACLE **0.05°**.

`codes/get_add_env_data.R` builds:

- `wavefetch`, from Figshare 8668127 and **cropped to the European study area**;
- `distcoast`, `distestuary`, `seaicedist_*`.

In the YAML only `wavefetch` is used, plus `distcoast` for seabirds.

`codes/prepare_envdata.R` runs `usdm::vifstep(th = 5)` per group and depth. The final lists in `sdm_conf.yml` were then chosen by hand: SST and O₂ were kept despite high VIF. The extent `ext(-41, 47, 20, 89)` defined there is never applied.

### **3.4 Model fitting: `model_species()`**

Settings in `codes/model_fit.R:51-89`:

| Setting | Value |
|---|---|
| `algos` | `c("maxent", "rf", "xgboost")` |
| `limit_by_depth` / `depth_buffer` | `TRUE` / 50 m |
| `quad_samp` | 0.01 (1 % of cells) |
| `tg_metric` / `tg_threshold` | `cbi` / 0.3 |
| `outacro` / `outfolder` | `mpaeu` / `results` |
| cores | 40 |

Per species (`functions/model_species.R`, helpers in `functions/components_model_species.R`):

1. **Gate:** at least **30 fit points** (`minptslim`). Otherwise the status is `low_data`/`no_data` and the species goes to the ESM run.
2. **Variables:** `get_envofgroup(group, depth = hab_depth, load_all = TRUE)`. The `coastal` hypothesis is kept only if ≥ 15 points have wavefetch values and ≤ 5 % are NA. In practice that means mostly European, coastal species.
3. **Fitting region:**
   - Marine Realms (`MarineRealms_BO.shp`) touched by the points, plus realms within a 0.2° buffer;
   - intersected with the **depth range of the records ± 50 m** (bathymetry between the deepest record − 50 m and the shallowest + 50 m, capped at 0 m).
   - If the deepest record is shallower than 50 m (shallow species), `bathymetry_mean` and `distcoast` are dropped.
   - The env stack is masked to this region; this is the area the quadrature points are drawn from.
4. **Spatial autocorrelation thinning** of fit points: `outqc_sac_mantel()` on the first hypothesis. On error, all points are kept.
5. **Quadrature:** n = max(10,000, 1 % of non-NA cells in the region), or 2 × the number of points if there are more points than that; `mp_prepare_data()`.
6. **Blocks:** `get_block_grid()` on `basevars`, then `mp_prepare_blocks(method = "manual", n_iterate = 300, retry_if_zero = TRUE)`. If a fold is still empty, retry with 800 iterations, else stop.
7. **Bias diagnostics:** Ripley's K/L envelopes → `what=biasmetrics.rds`. Informational only.
8. **Hypothesis selection** with `sdm_multhypo(sdm_method = "rf")` if there is more than one hypothesis.
9. **Fit** `sdm_module_maxent`, `_rf`, `_xgboost` (tuning by CBI on the spatial folds).
10. **Acceptance:** a model is "good" if its **mean CV CBI ≥ 0.3** and fewer than 4 of the 5 folds have NA CBI (`components_model_species.R:343-372`). No good model → status `no_good_model` and the folder is deleted.
11. **Prediction** of the good models for 11 scenarios (current + 5 SSP × 2 periods), with the same variables. Values are **× 100, stored as `INT1U` (0–100), then COG** (`components_model_species.R:435-442`). Predictions are global, except for species whose best hypothesis is `coastal`: these are restricted to the wavefetch (European) extent.
12. **MESS and SHAPE** extrapolation maps (11 bands, aggregated × 12) → `what=mess_cog.tif`, `what=shape_cog.tif`.
13. Response curves, variable importance.
14. **Ensemble** if there is more than one good model: per scenario, **`ensemble_models("median", …)`** over the good models' rasters. Band 1 = median, band 2 = SD across models. Written as `method=ensemble`.
15. **Thresholds** (3.5) and **masks** (3.6).
16. Post-evaluation: thermal range (`sst`), niche equivalency (`niche`), hypervolume overlap (`hyper`).
17. Metrics parquet files, reduced model RDS, `what=fitocc.parquet` (the fit points), `what=log.json`. Status `succeeded`.

**ESM path** (`codes/model_fit_esm.R`, `functions/model_species_esm.R`):

| Fit points | Model |
|---|---|
| ≥ 30 | full models (maxent, rf, xgboost; ensemble if more than one is good) |
| 10–29 | **ESM** |
| < 10 | none |

ESM differs from the full path in these ways:

- It uses the first hypothesis only, without `sdm_multhypo`.
- It calls `sdm_module_esm()`.
- It is accepted if the **score-weighted mean CV CBI ≥ 0.3**.
- The parts are predicted and combined into a **score-weighted mean** (not a median) → `method=esm`.
- `log.json` has `model_good = 1` (a number instead of algorithm names). Downstream code uses this to recognise an ESM species.

Species that fail the full path for other reasons (`no_good_model`, `failed`) are **not** sent to ESM.

**Bootstrap** (`codes/post_bootstrap.R`, `functions/bootstrap.R`):

- 20 iterations; presences and quadrature (≤ 50,000) are resampled with replacement inside the `fit_region` mask.
- Each iteration refits with the best parameters (`model_bootstrap`) and predicts on env **aggregated × 4** (0.2°).
- The SD and mean of the iterations are disaggregated back and written as a 2-band `INT2U` file, `method=<m>_scen=<s>_what=bootcv_cog.tif`.

### **3.5 Thresholds: `.cm_save_bin_info()`**

Computed in `functions/components_model_species.R:782-821`:

- **Input:** the **current** prediction of each good model and of the ensemble, divided by 100.
- **Points:** extracted at the **training presences after SAC thinning** (`sp_data$coord_training`). The evaluation dataset and CV folds are not used.

| Column | Definition |
|---|---|
| `p10` | `rev(sort(v))[ceiling(0.9·n)]`: suitability that 90 % of training presences equal or exceed (10th-percentile training presence) |
| `mtp` | `min(v)`: minimum training presence |
| `max_spec_sens` | from `predicts::threshold(predicts::pa_evaluate(p = presences, a = quadrature points))`: maximises sensitivity + specificity against the background |
| other `predicts::threshold` columns | e.g. `kappa`, `spec_sens`, `no_omission`, `prevalence`, `equal_sens_spec`, `sensitivity` **(inferred: the exact set depends on the `predicts` version)** |

- **Rows:** one per good model, with `model` = algorithm name (`maxent`, `rf`, `xgboost`) plus `ensemble`; for ESM species a single `esm` row.
- **Scale:** 0–1, on predictions already rounded to 0.01, so `round(th × 100)` recovers the integer scale exactly.
- **File:** `metrics/taxonid=<id>_model=mpaeu_what=thresholds.parquet`.

### **3.6 Masks: `.cm_save_masks()`**

Written in `functions/components_model_species.R:825-891`. The base is `bathymetry_mean.tif` (global ocean). Each band is **1 inside, 0 in ocean outside, NA on land**, `INT1U`:

| Band | Name | Meaning |
|---|---|---|
| 1 | `native_ecoregions` | Marine Realms that contain fit or eval points |
| 2 | `fit_ecoregions` | Those realms + realms within 0.2° of a point |
| 3 | `fit_region` | The **fitting region**: `fit_ecoregions` ∩ depth range of the records ± 50 m (∩ wavefetch extent for coastal species). Background points were drawn here. |
| 4 | `fit_region_max_depth` | `fit_region` minus cells **deeper than the deepest record** (removes the 50 m buffer on the deep side). Default of the map platform and our BAT. |
| 5 | `convex_hull` | Convex hull of the training presences |
| 6 | `minbounding_circle` | Minimum bounding circle of the training presences |
| 7 | `buffer100m` | `terra::buffer(width = 100000)`: a **100 km** (not 100 m) buffer around the training presences |

"Training presences" here are again the fit points after SAC thinning. None of the masks depends on the scenario: the same fit-region mask is applied to future predictions, so a range shift beyond the current realms and depth range is masked out by bands 1–4.

The pipeline writes `…_model=mpaeu_mask.tif` → `_mask_cog.tif`. The published file (and the STAC builder, `codes/post_generate_stac.R:85`) is `…_what=mask_cog.tif`, so it was renamed after the run **(inferred: probably by the missing `patch.R`)**.

### **3.7 Outputs and S3**

Layout: `results/taxonid=<id>/model=mpaeu/{predictions,metrics,models,figures}/` plus root files. On S3 the same tree sits under `s3://obis-maps/sdm/species/`.

| Folder | Files (`taxonid=<id>_model=mpaeu_` + …) |
|---|---|
| root | `what=log.json`, `what=fitocc.parquet` (fit points), sometimes `what=experteval.json` |
| `predictions/` | `method=<maxent\|rf_classification_ds\|xgboost\|ensemble\|esm>_scen=<current\|sspXXX_dec50\|sspXXX_dec100>_cog.tif`; `what=mask_cog.tif`; `what=mess_cog.tif`; `what=shape_cog.tif`; `method=<m>_scen=<s>_what=bootcv_cog.tif`; `what=thermenvelope_cog.tif`; `method=<m>_what=postrestrict_cog.tif` |
| `metrics/` | `what=thresholds.parquet`, `method=<m>_what=cvmetrics.parquet`, `fullmetrics.parquet`, `respcurves.parquet`, `varimportance.parquet`, `what=biasmetrics.rds`, `what=posteval_niche.parquet`, `what=posteval_hyperniche.parquet`, `what=thermmetrics.json` |
| `models/` | `method=<m>_what=model.rds` |
| `figures/` | response curves, SHAPE plot |

The only upload in the repository is the STAC catalogue: `aws s3 sync stac s3://obis-maps/sdm/stac` (`codes/post_generate_stac.R:727-731`). How the per-species results reached `s3://obis-maps/sdm/species/` is not in the code.

### **3.8 Configuration parameters that matter**

| Parameter | Where | Value | Effect on the published maps |
|---|---|---|---|
| groups and hypotheses | `sdm_conf.yml:260-381` | 4 groups, 2–3 variable sets each | which variables drive each species |
| `hab_depth` mapping | `components_model_species.R:1334` | benthic/demersal → `depthmean`, else `depthsurf` | which Bio-ORACLE depth layer is used |
| `time_steps`, `average_time` | `codes/get_env_data.R:57-74` | two decades per period, averaged | meaning of `current`, `dec50`, `dec100` |
| `minptslim` | `model_species.R`, `model_species_esm.R` | 30 / 10 | full models vs ESM vs nothing |
| `depth_buffer` | `codes/model_fit.R:81` | 50 m | `fit_region` depth limits |
| `quad_samp` | `codes/model_fit.R:85` | 1 % of cells, ≥ 10,000 | background size |
| `algos` and grids | `codes/model_fit.R:70-77` | maxent, rf, xgboost | published methods |
| `tg_metric`, `tg_threshold` | `codes/model_fit.R:87-89` | CBI ≥ 0.3 | which models (and so whether an ensemble) exist |
| ensemble rule | `components_model_species.R:636` | median of good models | `method=ensemble` |
| bootstrap | `functions/bootstrap.R:259` | 20 iterations, ≤ 50,000 background points, × 4 aggregation | `what=bootcv` |

All except the groups and variables are hard-coded in R, not in the YAML.

### **3.9 Problems noticed in the pipeline**

1. `codes/p2_download_data.R:17` sources `get_species_lists_grid.R`; the file is `get_species_list_grid.R`. The README also lists files that do not exist (`p5_stack_habitats.R`, `patch.R`, `expert_evaluation.R`) or have other names.
2. P4 does not run the ESM pass, the bootstrap or the STAC build; these are separate manual steps.
3. **Ensemble grouping relies on the `_cog` suffix.** The regex `"scen=*.*_"` (`components_model_species.R:629`) only separates `ssp126_dec50` from `ssp126_dec100` because the file names end in `_cog`.
4. **The ensemble response curve uses `to_ensemble[[2]]` instead of `[[k]]`** (`:753`).
5. **The thermal post-evaluation in `log.json` is probably wrong for full models.** It compares a 0–1 `p10` with 0–100 predictions (`:947`).
6. `.cm_calc_quad` references undefined `est_size`/`model_log` (`:226-228`). It would error when 2 × points exceed the number of cells.
7. In `model_species_esm.R`, `good_models` is used before it is defined (614 vs 691), and the model-size reduction is inverted (722-724).
8. `p10` can be NA, or slightly off, if a presence falls on an NA prediction cell: the index counts NAs that `sort()` dropped (`:789`).
9. RF is named `rf_classification_ds` in STAC/S3 but `rf_ds_classification` in `post_restrict.R` and `post_proc_functions.R`.
10. `model_fit.R` does not skip `all_failed`/`no_data` on relaunch.
11. `get_habitat_information.R:70` contains an interactive `View()` call.

---

## **4. What our BAT reads, and where it comes from**

### **4.1 Mapping**

| BAT input | Produced by | Meaning |
|---|---|---|
| `predictions/…_method=maxent_scen=<s>_cog.tif` | `sdm_module_maxent` → `predict` (cloglog) → × 100 → `INT1U` → `cogeo_optim` (`components_model_species.R:396-442`) | Maxent cloglog suitability × 100, rounded. Same variables and fitted model for every scenario; only the env layers change. |
| `…_method=rf_classification_ds_…` | `sdm_module_rf` (classification, down-sampled) | Share of the 500 trees voting "presence" × 100. With balanced down-sampling this is **not** calibrated to prevalence. |
| `…_method=xgboost_…` | `sdm_module_xgboost` | Logistic output × 100; with `scale_pos_weight = "balanced"` it is not a calibrated probability either. |
| `…_method=ensemble_…` | `ensemble_models("median", good models)` | **Band 1 = median** of the good models (only those with CV CBI ≥ 0.3), band 2 = SD across them. Exists only when ≥ 2 models passed. |
| `…_method=esm_…` (not read by the BAT) | `sdm_module_esm` + weighted mean in `model_species_esm.R` | Species with 10–29 fit points. |
| nodata 255 | terra's default NA for `INT1U` | Land, plus cells outside the prediction extent. |
| `predictions/…_what=mask_cog.tif` | `.cm_save_masks` | 7 bands, table 3.6. 1 = inside, 0 = ocean outside, NA (nodata) = land. |
| `metrics/…_what=thresholds.parquet` | `.cm_save_bin_info` | Table 3.5. Rows by algorithm name (`rf`, not `rf_classification_ds`); 0–1 scale; from current predictions at the thinned training presences. |
| `…_what=log.json` | `gen_log` + `model_species` + `save_log` | Fields in 4.4. |
| STAC item (`build_species_list.py`) | `codes/post_generate_stac.R` | `group`, `methods`, `hab_depth`, `fit_n_points`, … |

### **4.2 Implications for interpreting BAT results**

- **Suitability is a relative index, not a probability.** It is comparable across scenarios for one species and method, but not across methods or species.
- **The thresholds are optimistic and only valid for the current climate.** They come from the current predictions at the same points the model was trained on. Applying them to future layers (as our change maps do) is the standard practice, but assumes the score scale keeps the same meaning.
- **`fit_region_max_depth` and the realm-based bands do not move with climate.** Habitat gained outside today's realms or depth range cannot appear in a masked future map. For range-expansion questions use `--mask none` or `convex_hull`/`buffer100m`, knowing these are extrapolations (see the MESS/SHAPE files).
- **Coastal-hypothesis species are predicted only within the wavefetch (European) extent**, so AOIs outside Europe can be empty for them even with `--mask none`.
- **Future layers hold static variables constant** (bathymetry, rugosity, wavefetch) and fall back to the current layer for anything not projected (`get_envofgroup`, `keep_in_future`).

### **4.3 What our README/REPORT gets wrong or leaves out**

| Doc | Statement | Correction |
|---|---|---|
| README "Outputs/inputs" and REPORT 3.1 | The pipeline "fits MaxEnt, random forest, XGBoost and an ensemble" | Ensemble = **median** of the models with mean CV CBI ≥ 0.3, only if ≥ 2 pass; that is why 2,647 taxa have no ensemble. Species with 10–29 fit points get only `esm`. |
| README `--mask` | Lists band names without meaning | Add table 3.6. Especially: `buffer100m` is a **100 km** buffer; `fit_region_max_depth` = fitting region (realms + 0.2° + record depth range) cut at the deepest record. |
| README / REPORT | "Ensemble files also carry an SD band" | Correct; add that it is the SD across the good models, not a bootstrap uncertainty. The bootstrap uncertainty is in the separate `what=bootcv_cog.tif` files, which the BAT does not read. |
| README thresholds | "P10 / MTP / MaxSSS" | Add: computed on **current** predictions at **training (fit, SAC-thinned) presences**; `max_spec_sens` uses quadrature/background points, not absences. ESM species have one `esm` row. |
| README "depth" note | "All published layers use the species' modelled habitat depth" | More precise: `depthmean` (seafloor average) for benthic/demersal mode of life, `depthsurf` otherwise; variables without a bottom layer (e.g. `thetao_range`) silently use the surface layer. |
| REPORT 5 (line 115) | `prepare_envdata.R` "defines the study-area extent `ext(-41, 47, 20, 89)`" | It is defined but **never applied**; predictions are global (except coastal-hypothesis species). |
| REPORT "R notebook uses `_mask_cog.tif`; wrong" | — | The R pipeline itself writes `_mask_cog.tif`; the published name `_what=mask_cog.tif` comes from a later rename. Both statements are true, but "wrong" is only wrong for the bucket. |
| README (missing) | — | Algorithm scales differ (cloglog, vote fraction, logistic); the ensemble median mixes them. |
| README (missing) | — | No-data handling: 255 = land/outside; mask 0 = ocean outside the band. |

### **4.4 `log.json` fields worth knowing**

From `gen_log` (`R/sdm_tools.R:226-279`) and `model_species`:

| Field | Content |
|---|---|
| `taxonID`, `scientificName`, `group`, `hab_depth`, `model_date`, `model_acro` | identity, SDM group, depth layer |
| `n_init_points`, `model_fit_points`, `model_eval_points` | points before thinning, fit points used, independent eval points |
| `algorithms`, `algorithms_parameters` | grids tried |
| `model_result` | `succeeded`/`failed` per algorithm and for the ensemble |
| `model_good`, `model_good_metric`, `model_good_threshold` | accepted models (names, or `1` for ESM), `cbi`, `0.3` |
| `model_bestparams` | chosen hyper-parameters |
| `model_details` | `ecoregions`, `ecoregions_included`, `limited_by_depth`, `depth_buffer`, `block_size`, `background_size`, `hypothesis_tested`, `best_hypothesis`, `variables` |
| `range_depth` | depth range used for `fit_region` |
| `model_posteval` | thermal range/envelope, niche and hypervolume results (thermal fields probably wrong for full models, 3.9 #5) |
| `model_uncertainty` | `bootstrap_status`, `bootstrap_iterations`, `bootstrap_models`, `bootstrap_max_n` |
| `timings`, `obissdm_version` | run metadata |

The BAT could usefully surface `model_good`, `best_hypothesis`, `variables`, `model_fit_points` and the CV CBI from `method=<m>_what=cvmetrics.parquet` in `summary.json`.

---

## **5. Open questions**

1. **Rename step:** where are `_mask_cog.tif` → `_what=mask_cog.tif` and the results upload to `s3://obis-maps/sdm/species/` done? `patch.R` and any upload script are absent from the vendored repo.
2. **Code version vs published data:** is the vendored pipeline (`sdm_conf.yml` version 4, 2025-03-28; obissdm 1.2.0) the one that produced the current bucket? `log.json` has `obissdm_version` and `model_date` to check.
3. **Full `thresholds.parquet` schema:** which extra `predicts::threshold` columns are present (read one file to confirm)?
4. **`thetao_range` for benthic species:** only the surface layer exists, so `get_envofgroup` falls back to surface. Was this intended?
5. **RF method token:** `rf_classification_ds` (STAC, bucket) vs `rf_ds_classification` (`post_restrict.R`). Does `what=postrestrict` exist for RF in the bucket?
6. **ESM in the BAT:** 1,284 taxa have only `esm` (BAT README). The threshold row is `esm` and the layer is single-band, so supporting it in the BAT looks straightforward.
7. **Thermal post-evaluation scale bug:** have the `model_posteval` thermal values in published `log.json` been corrected?
8. **Expert evaluation:** `what=experteval.json` is mentioned but its producer is not in the repo; it might be worth surfacing in the BAT.
