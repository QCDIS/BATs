# Datasets and variables used by the BATs

This file lists the external datasets, bundled data files and variables that each BAT in [src/](./src/) reads.
Endpoints, layer IDs and variable names are given as they appear in the code. To change one, edit the settings
block near the top of the script. Each BAT's `README.md` has the full parameter list and citations.

Status: compiled from the repository on 2026-12-10. Live services (OBIS, GBIF, EMODnet, Bio-ORACLE, S3) were last
checked by the BATs on 2026-11-30 to 2026-12-02 (see each README).

## Overview

| Dataset | Provider | Access | Used by |
|---|---|---|---|
| [MPA Europe SDM predictions](#a1-mpa-europe-sdm-predictions) | MPA Europe / OBIS (IOC-UNESCO) | S3 `s3://obis-maps/sdm/species/` (HTTPS, COG) | SDM_MPAEU, Policy (via SDM) |
| [MPA Europe STAC catalogue and source species list](#a2-mpa-europe-stac-catalogue-and-source-species-list) | MPA Europe / OBIS | S3 `s3://obis-maps/sdm/stac/`, `sdm/source/` | SDM_MPAEU (`build_species_list.py`) |
| [AOI boundaries](#a3-aoi-boundary-sources) (MSFD, EEZ, IHO, ICES, OSPAR, HELCOM, Barcelona/Bucharest, Natura 2000) | EEA, VLIZ Marine Regions, ICES, OSPAR, HELCOM, EMODnet HA | WFS / ArcGIS REST / ZIP | SDM_MPAEU (`build_aois.py`), Policy (`fetch_aois.py`) |
| [EMODnet Bathymetry DTM](#c1-emodnet-bathymetry-dtm) | EMODnet Bathymetry | WCS 2.0.1 | marine_habitat_diversity |
| [EUSeaMap 2025](#c2-emodnet-seabed-habitats-euseamap-2025) | EMODnet Seabed Habitats | WFS 2.0.0 | marine_habitat_diversity |
| [Bio-ORACLE v3](#c3-bio-oracle-v3) | Bio-ORACLE | ERDDAP griddap | marine_habitat_diversity |
| [OBIS occurrences](#d1-obis-api-v3) | OBIS (IOC-UNESCO) | REST API v3 | temporal_trends |
| [GBIF occurrences](#d2-gbif-api-v1) | GBIF | REST API v1 | temporal_trends |
| [Darwin Core files](#d3-darwin-core-input) | user supplied | CSV/TSV, DwC-A | temporal_trends |
| [Amplicon reads](#e1-amplicon-reads) | user supplied / test sets | paired-end FASTQ | eDNA_PEMA |
| [Taxonomic reference databases](#e2-reference-databases) | SILVA/PR2, MitoFish, MIDORI2, UNITE, RDP | crest4 servers, Zenodo, built in | eDNA_PEMA |
| [Legal and red-list source texts](#b2-source-documents) (HD, BD, Reg. 2019/1241, OSPAR, Barcelona, HELCOM) | EUR-Lex, OSPAR, UNEP/MAP, HELCOM | transcribed files in `raw/` | LIST-Species_Habitats |
| [EUNIS 2022 crosswalks, EUNIS species checklist](#b2-source-documents) | EEA | CSV / DwC-A in `raw/` | LIST-Species_Habitats |
| [Taxonomic APIs](#b1-taxonomic-apis) (WoRMS, GBIF, OBIS, Catalogue of Life) | WoRMS, GBIF, OBIS, ChecklistBank | REST, cached in `raw/*_cache/` | LIST-Species_Habitats, SDM_MPAEU |
| [Shared reference lists](#shared-reference-lists) | built in this repository | CSV | all BATs |

Licences of the main sources: MPA Europe SDMs CC BY-NC 4.0 overall (many species CC BY 4.0; see
`possibleLicense`); EMODnet, Bio-ORACLE, Marine Regions, ICES and MSFD layers CC BY 4.0; OSPAR CC0 1.0; OBIS and
GBIF records CC0, CC BY or CC BY-NC per dataset; EUNIS crosswalks CC0.

---

## Shared reference lists

These lists are built by BAT-LIST-Species_Habitats and copied into other BATs. Keep the copies in sync with
[.claude/skills/bundled-data-sync/SKILL.md](./.claude/skills/bundled-data-sync/SKILL.md).

| File | Rows | Built by | Copies |
|---|---|---|---|
| `eu_protected_marine_species.csv` | 406 | `BAT-LIST-Species_Habitats/build_lists.py` | `BAT-temporal_trends/data/`, `BAT-Policy/data/` |
| `eu_protected_marine_habitats.csv` | 314 | `BAT-LIST-Species_Habitats/build_lists.py` | `BAT-Policy/data/` |
| `mpaeu_sdm_species.csv` | 12,039 | `BAT-SDM_MPAEU/build_species_list.py` | `BAT-LIST-Species_Habitats/mpaeu_s3_sdm_species.csv`, `BAT-Policy/data/` |
| `eu_directives.csv` | 1,445 | `BAT-LIST-Species_Habitats/build_eu_directives.py` | not copied |
| `species-details.csv` | 12,039 | copied from `BIO-MPA-mpaeu_maps-main` | `BAT-SDM_MPAEU/data/` (also read by eDNA_PEMA) |

### `eu_protected_marine_species.csv` (38 columns)

| Columns | Meaning |
|---|---|
| `aphiaid` | Accepted WoRMS AphiaID; the main species key across all BATs |
| `scientific_name`, `name_as_listed`, `common_name_en` | Accepted name, name as printed in the legal text, English name |
| `kingdom`, `phylum`, `class`, `order`, `family`, `group` | Taxonomy; `group` = invertebrate, fish, bird, mammal, algae, reptile, plant |
| `hd_annex` | Habitats Directive annexes, e.g. `II;IV` |
| `bd_annex_i` | Birds Directive Annex I (true/false) |
| `ospar` | On the OSPAR list (true/false) |
| `barcelona_annex` | Barcelona Convention SPA/BD Protocol annex (II or III) |
| `helcom_category` | HELCOM Red List 2024 category (CR, EN, VU) |
| `other_lists`, `sources`, `notes` | Other instruments (e.g. Reg. 2019/1241), provenance, remarks |
| `has_mpaeu_sdm`, `mpaeu_license`, `mpaeu_taxonid` | Whether an MPA Europe SDM exists (333 taxa), its licence, and the taxon id it is published under on S3 (differs from `aphiaid` for 7 taxa) |
| `gbif_taxon_key`, `gbif_scientific_name`, `gbif_rank`, `gbif_match_type`, `gbif_confidence` | GBIF Backbone match |
| `obis_taxon_id`, `obis_scientific_name`, `obis_match_type`, `obis_records`, `obis_xcheck` | OBIS match and record count |
| `col_id`, `col_scientific_name`, `col_rank`, `col_match_type`, `col_dataset`, `col_source`, `col_xcheck` | Catalogue of Life (COL26.11) match |

### `eu_protected_marine_habitats.csv` (14 columns)

`habitat_id`, `name`, `framework` (Barcelona 267, OSPAR 18, HELCOM 15, HD Annex I 14), `code_original`, `priority`,
`eunis_codes` (EUNIS 2022), `regions`, `mpaeu_habitat_product`, `key_species_aphiaids`, `key_species_gbif_keys`,
`key_species_obis_ids`, `key_species_col_ids`, `sources`, `notes`.

### `mpaeu_sdm_species.csv` (23 columns)

`taxonid` (AphiaID used on S3), `scientificName`, `authority`, `status`, `valid_AphiaID`, `valid_name`, `rank`,
`kingdom`…`genus`, `group` (others, photosynthesizers, seabirds, mammals), `methods` (available models, `;`-separated),
`has_ensemble` (9,392 true), `n_scenarios`, `scenarios`, `fit_n_points` (number of fitting records), `hab_depth`
(depthmean or depthsurf), `name_source`, `in_bat_species_csv`, `eu_protected` (333 true).

### `species-details.csv` (9 columns)

`AphiaID`, `species`, `kingdom`, `phylum`, `class`, `order`, `family`, `genus`, `possibleLicense` (CC-BY-NC 10,512;
CC-BY 1,527).

---

## A. BAT-SDM_MPAEU

Scripts: `mpa_sdm_analysis.py`, `mpa_sdm_ssp_analysis.py`, `build_species_list.py`, `build_aois.py`.
See [README](./src/BAT-SDM_MPAEU/README.md).

### A1. MPA Europe SDM predictions

- **Citation:** Principe et al. (2025), *MPA Europe species range maps*, Zenodo, doi:10.5281/zenodo.23018410.
- **Access:** `https://obis-maps.s3.amazonaws.com/sdm/species`. Anonymous, read through GDAL `/vsicurl/`. Override with `--base-url` / `MPA_BASE_URL`, which also accepts a local folder.
- **Files per taxon** (`{root} = {base}/taxonid={ID}/model=mpaeu`):
  - `predictions/taxonid={ID}_model=mpaeu_method={METHOD}_scen={SCEN}_cog.tif`: habitat suitability
  - `predictions/taxonid={ID}_model=mpaeu_what=mask_cog.tif`: masks
  - `metrics/taxonid={ID}_model=mpaeu_what=thresholds.parquet`: thresholds
  - `taxonid={ID}_model=mpaeu_what=log.json`: only checked to tell "not modelled" apart from "layer missing"
- **Grid:** global, 0.05°, EPSG:4326, 7200 × 3600 cells. uint8 with suitability 0–100 and nodata 255. Band 1 is used; the ensemble's SD band is ignored.
- **Environmental basis:** Bio-ORACLE v3 (CMIP6), used upstream. The BAT does not read it.

| Variable | Values |
|---|---|
| Model (`--model`) | `ensemble` (default), `maxent`, `rf` (file token `rf_classification_ds`), `xgboost`. ESM-only taxa are not read |
| Scenario (`--scenario`) | `current` (2000–2020), `ssp126`, `ssp245`, `ssp370`, `ssp460`, `ssp585` |
| Period (`--decade`) | `dec50` (2030–2050), `dec100` (2080–2100); 11 layers in total |
| Mask band (`--mask`) | `fit_region_max_depth` (default), `native_ecoregions`, `fit_ecoregions`, `fit_region`, `convex_hull`, `minbounding_circle`, `buffer100m`, `none`; a cell is kept where the mask is 1 |
| Threshold (`--threshold`) | Columns of `thresholds.parquet`: `p10` (default, 10th-percentile training presence), `mtp` (minimum training presence), `max_spec_sens`, stored on a 0–1 scale. A number 0–100 or `none` is also accepted |
| AOI (`--aoi`) | `europe` = bbox `(-41, 20, 47, 89)`, `global`, a bbox, or a GeoJSON polygon (cell centre inside) |
| Cell area | Exact WGS84 ellipsoidal area per row, used for km² |

Derived output variables: suitability statistics (`mean`, `median`, `sd`, `min`, `max`, `area_weighted_mean`),
`suitable_area_km2`, `suitable_fraction`, and for future scenarios `gain/loss/stable_area_km2`, `net_change_km2`,
`pct_change` and `mean_suitability_change`. Rasters: `suitability_cog.tif`, `binary_cog.tif` (1/0), and
`change_cog.tif` (0 unsuitable, 1 loss, 2 stable, 3 gain).

### A2. MPA Europe STAC catalogue and source species list

Used by `build_species_list.py` to write `data/mpaeu_sdm_species.csv`:

- **Bucket listing:** S3 ListObjectsV2 on `sdm/species/`. Each `taxonid=<id>/` folder counts as one taxon.
- **STAC item per taxon:** `sdm/stac/species-catalog/species-mpaeu/species-mpaeu-collection/taxonid={id}/taxonid={id}.json`.
  - Properties used: `scientificName`, `group`, `methods`, `fit_n_points`, `hab_depth`.
  - Scenarios come from the asset keys.
- **Source species list:** the newest `sdm/source/model=mpaeu/data/all_splist_*.csv`.
  - Columns used: `AphiaID`, `scientificName`, `authority`, `status`, `valid_AphiaID`, `valid_name`, `kingdom`…`genus`.
- **WoRMS REST** `AphiaRecordsByAphiaIDs`: only for ids missing from the source list (none in the current build).

### A3. AOI boundary sources

`build_aois.py` builds the 468 bundled AOIs in `data/aoi/` (index `data/aoi/aois.csv`). They are simplified and
reprojected to EPSG:4326.

| Key | Provider | Access | Version | Field used |
|---|---|---|---|---|
| `mpaeu_studyarea` | OBIS (iobis/mpaeu_studyarea) | GitHub raw `mpa_europe_starea_v3.gpkg` @ 723a9f6 | v3 (2025-03-24) | — |
| `msfd` | EEA via EMODnet Human Activities | WFS `https://ows.emodnet-humanactivities.eu/wfs`, `emodnet:reportingunits` | EEA v2, 2022-10-14 | `id` |
| `ices_ecoregions` | ICES | `https://gis.ices.dk/shapefiles/ICES_ecoregions.zip` | 2017-12-07 | `Ecoregion` |
| `iho` | VLIZ Marine Regions | WFS `https://geo.vliz.be/geoserver/MarineRegions/wfs`, `MarineRegions:iho` | v3 (2018) | `id` |
| `eez` | VLIZ Marine Regions | same WFS, `MarineRegions:eez` | v12 (2023) | `mrgid` |
| `ospar_area`, `ospar_regions` | OSPAR ODIMS | WFS `https://odims.ospar.org/geoserver/wfs` | 2020-10 / 2017-01 | `Region` |
| `helcom_area`, `helcom_basins` | HELCOM MADS | ArcGIS REST `MADS/Monitoring/MapServer/87`, `/107` | assessment units 2022 | `HELCOM_ID` |
| `conventions` | EMODnet HA (CETMAR) | `emodnet:barcelona`, `emodnet:bucharest` | at build | — |
| `natura2000` | EEA via EMODnet HA | `emodnet:natura2000areas`, filter `mar_perc >= 50 AND area_ha >= 10000` | end 2024 | `sitecode` |

`aois.csv` columns: `aoi_id`, `name`, `type`, `scale`, `file`, `area_km2`, `grid_cells`, `bbox`, `source`,
`source_id`, `source_url`, `version`, `licence`, `attribution`, `retrieved`, `note`.

---

## B. BAT-LIST-Species_Habitats

Scripts: `build_lists.py`, `build_eu_directives.py`, `validate_lists.py`.
See [README](./src/BAT-LIST-Species_Habitats/README.md). Outputs are the [shared reference lists](#shared-reference-lists)
and `eu_directives.csv`.

### B1. Taxonomic APIs

Every response is cached under `raw/`, so the lists rebuild offline.

| Service | Endpoint | Calls | Cache |
|---|---|---|---|
| WoRMS | `https://www.marinespecies.org/rest/` | `AphiaRecordsByMatchNames`, `AphiaRecordByAphiaID`, `AphiaChildrenByAphiaID`, `AphiaDistributionsByAphiaID`, `AphiaVernacularsByAphiaID`, `AphiaSynonymsByAphiaID`, `AphiaExternalIDByAphiaID` | `raw/worms_cache/` |
| GBIF | `https://api.gbif.org/` | `v1/species/match` (v2 as fallback), `v1/species/{key}`, WoRMS checklist dataset `2d59e5db-…` | `raw/gbif_cache/` |
| OBIS | `https://api.obis.org/v3/` | `taxon/{name\|id}`, `statistics?taxonid=` | `raw/obis_cache/` |
| ChecklistBank (Catalogue of Life) | `https://api.checklistbank.org/` | name-usage match, taxon source; COL26.11 (`3LR`) and COL26.11 XR (`3LXR`) | `raw/col_cache/` |

WoRMS variables used:
- the accepted AphiaID and name;
- `isMarine` and `isBrackish` (marine filter);
- European distribution records;
- English vernacular names;
- synonyms.

Fuzzy matches are accepted when the genus scores ≥ 0.85 and the epithet ≥ 0.8. A GBIF fuzzy match needs confidence ≥ 90.

### B2. Source documents

| File in `raw/` | Source | Version | Fields used |
|---|---|---|---|
| `hd_92-43-EEC_annexes_II_IV_V_transcribed.tsv` | Habitats Directive Annexes II, IV, V | consolidated 2025-07-14 | `annex`, `group`, `entry` (symbols `*`, `(o)`, `(V)`) |
| `hd_92-43-EEC_annex_I_marine_coastal_transcribed.tsv` | HD Annex I marine/coastal habitats | same | `code`, `name`, `section` |
| `bd_2009-147-EC_annex_I_transcribed.tsv` | Birds Directive Annex I | consolidated 2019-06-26 | `family`, `entry` |
| `ospar_2008-06_list_transcribed.tsv` | OSPAR Agreement 2008-06 (amended 2021) | — | `part`, `group`, `entry`, `common_name_en`, `regions_occurs`, `regions_threat_decline` |
| `eu_2019-1241_annex_I_prohibited_species_transcribed.tsv` | Reg. (EU) 2019/1241 Annex I | consolidated 2026-01-01 | `item`, `entry`, `common_name_en`, `scope` |
| `barcelona_decision_IG26-4_COP23_2023.txt`, `barcelona_decision_IG27-7.txt` | Barcelona SPA/BD Protocol Annexes II and III, with amendments | COP23 (2023), COP24 (2025) | species under "Annex II:" / "Annex III:" |
| `barcelona_decision_IG24-7_COP21_2019.txt` | Barcelona reference list of marine habitat types | COP21 (2019) | habitat codes and names |
| `helcom_rl2024/*.xlsx` | HELCOM Red List II species and habitats/biotopes | 2024 | category (CR/EN/VU kept), criteria, name |
| `eunis/crosswalk_Annex_I_to_EUNIS_M_2022.csv`, `eunis/eunis_marine_2022_codes.csv` | EEA, via R package `eunis.habitats` 0.1.0 | EUNIS marine 2022 | `from`, `to`; `code`, `level`, `name` |
| `hd_…_eurlex.txt`, `bd_…_eurlex.txt` | EUR-Lex full texts (`build_eu_directives.py`) | saved 2026-12-02 | all annexes |
| `eunis_species/eunis_dwca_gbif_2015-02-23.zip` | EEA EUNIS species checklist (DwC-A) | 2010 export (per the README; the filename says 2015) | `ID_SPECIES`, `NAME`, `VALID_NAME` |

MPA Europe habitat products (seagrass, kelp, corals, bivalve beds, maerl, polychaete reefs) are linked through
`mpaeu_habitat_product` and their key-species AphiaIDs. Their rasters are not read.

---

## C. BAT-marine_habitat_diversity

Script: `habitat_diversity_analysis.py`. See [README](./src/BAT-marine_habitat_diversity/README.md).
The analysis grid defaults to EPSG:3035 with 200 m cells.

### C1. EMODnet Bathymetry DTM

| Item | Value |
|---|---|
| Access | WCS 2.0.1 `https://ows.emodnet-bathymetry.eu/wcs`, coverage `emodnet__mean` (latest DTM; e.g. `emodnet__mean_2022`) |
| Format | GeoTIFF, EPSG:4326, 1/960° (~115 m); fetched in tiles of ≤ 2° |
| Variable | Elevation (m, negative below sea level). `depth = -elevation`; sea cells are those with `elevation < -min_depth` |

### C2. EMODnet Seabed Habitats, EUSeaMap 2025

| Item | Value |
|---|---|
| Access | WFS 2.0.0 `https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs` |
| Layer | `emodnet_view:eusm2025_eunis2019_{full\|200\|400\|800}`. With `auto`, the layer is chosen from the grid resolution (`_200` below 400 m) |
| Attributes used | `substrate`, `biozone`, `eunis2019d` (EUNIS 2019 code and label, e.g. `MC12: Atlantic circalittoral rock`) |
| Not used | `energy`, `oxygen`, `salinity`, `eunis2019c`, `all2019d`, `all2019dl2` |

### C3. Bio-ORACLE v3

- **Access:** ERDDAP `https://erddap.bio-oracle.org/erddap/griddap`.
- **Time step:** `(last)`, described in the README as 2010–2019.
- **Depth:** sea floor (`depthmax`).
- **Statistic:** `_mean`.
- **Resolution:** 0.05°.
- **Processing:** gaps are filled with the nearest value, then the layer is resampled bilinearly to the grid.
- **Local layers:** `--env-source <folder>` reads `<var>.tif` instead.

| `--env-vars` | Dataset ID | Variable | Unit |
|---|---|---|---|
| `thetao` (default) | `thetao_baseline_2000_2019_depthmax` | `thetao_mean` | °C |
| `so` (default) | `so_baseline_2000_2019_depthmax` | `so_mean` | PSU |
| `sws` (default) | `sws_baseline_2000_2019_depthmax` | `sws_mean` | m/s |
| `o2` | `o2_baseline_2000_2018_depthmax` | `o2_mean` | mmol/m³ |
| `ph`, `no3`, `po4`, `si`, `chl` | `<var>_baseline_2000_2018_depthmax` | `<var>_mean` | — |
| `phyc` | `phyc_baseline_2000_2020_depthmax` | `phyc_mean` | — |

### C4. Derived variables

| Variable | Method | Default parameters |
|---|---|---|
| `depth_m`, `depth_zone` | −elevation; zones by depth breaks | `--depth-breaks 30,80,200,1000` m |
| `slope_deg` | Horn (1981) | — |
| `vrm` | Vector ruggedness measure (Sappington et al. 2007) | `--vrm-window 3` cells |
| `bpi_fine_m`, `bpi_broad_m` (+ `_z`) | Bathymetric position index over an annulus | `--bpi-fine 200,1000` m, `--bpi-broad 1000,5000` m |
| `landform` | Simplified BTM, 6 classes: broad depression, broad crest, slope, local depression, local crest, flat | `--bpi-threshold 1.0` SD, `--slope-threshold 2.0`° |
| `combined` | biozone (or depth zone) × substrate × landform | — |
| `kmeans` | k-means on z-scored depth, slope, VRM, broad BPI and environment | `--n-clusters 6`, `--seed 42` |
| Diversity per scheme | richness, Shannon (ln), Gini-Simpson, inverse Simpson, Pielou evenness, effective number exp(H); also in a moving window | `--window 9` cells |

### C5. Bundled sample

`data/sample_iroise/` (AOI `-5.25,48.30,-4.95,48.50`, saved 2026-12-01; provenance in `SOURCE.md`):

| File | Contents |
|---|---|
| `bathymetry.tif` | Elevation, 632 × 428 px at 1/960° |
| `habitats.geojson` | 667 EUSeaMap polygons |
| `thetao.tif`, `so.tif`, `sws.tif` | Bio-ORACLE layers, 18 × 14 px at 0.05° |

---

## D. BAT-temporal_trends

Script: `temporal_trends_analysis.py`. See [README](./src/BAT-temporal_trends/README.md).

### D1. OBIS API v3

- **Base URL:** `https://api.obis.org/v3`.
- **Endpoints:**
  - `/taxon/{id|name}`: taxon check
  - `/occurrence`: records mode, paged with `after`
  - `/checklist`: checklist mode, per time bin
- **Query:** `geometry` (WKT of the AOI), `taxonid` or `scientificname`, `startdate`, `enddate`, `absence=false`, `size=5000`.
- **Mode:** `--obis-mode auto` uses records when there are at most `--max-records` (100,000), otherwise checklist.
- **Fields requested:** `id, scientificName, species, speciesid, aphiaID, taxonRank, eventDate, date_year, decimalLatitude, decimalLongitude, eventID, dataset_id, individualCount, organismQuantity, occurrenceStatus, absence, kingdom, phylum, class, order, family, genus`.

### D2. GBIF API v1

- **Base URL:** `https://api.gbif.org/v1`.
- **Name matching:** `/species/match`, which gives `usageKey`.
- **Search:** `/occurrence/search` with `hasCoordinate=true`, `occurrenceStatus=PRESENT`, `hasGeospatialIssue=false`, `geometry`, and `taxonKey`. Results are paged per year.
- **Limit:** at most 100,000 records.

### D3. Darwin Core input

`--source csv` accepts:
- a CSV or TSV file;
- a DwC-A zip with an Occurrence core;
- a DwC-A zip with an Event core plus an Occurrence extension, joined on `eventID`.

An optional `--event-file` is also joined on `eventID`.

### D4. Variables read

Column names are matched case-insensitively.

| Internal variable | Darwin Core / API terms |
|---|---|
| species | `species`, else `scientificName` reduced to a binomial (uses `taxonRank`) |
| AphiaID | `aphiaID`, `speciesid`, or `scientificNameID` (`urn:lsid:marinespecies.org:taxname:<id>`) |
| GBIF key | `speciesKey`, `acceptedTaxonKey`, `taxonKey` |
| year, date | `year` / `date_year`, else `eventDate` |
| coordinates | `decimalLatitude`, `decimalLongitude` |
| dataset | `dataset_id`, `datasetKey`, `datasetID`, `datasetName`, `collectionCode` |
| sampling event | `eventID`, else dataset + date + coordinates |
| abundance | `individualCount`, else `organismQuantity` |
| absence filter | `occurrenceStatus`, `absence` |
| group | `kingdom`, `phylum`, `class`, `order`, `family`, `genus` (`--group-rank class` by default) |

Settings:
- **Period:** `--start-year 1990` to `--end-year 2019`, in `--bin-years 5` bins.
- **Area:** `--aoi europe` = `(-41, 20, 47, 89)`.
- **Protected species:** `--protected-only` reads `data/eu_protected_marine_species.csv`, using the columns `aphiaid`, `scientific_name`, `mpaeu_taxonid`, `gbif_taxon_key`, `gbif_scientific_name` and the listing columns.

Metrics:
- **Per time bin:**
  - effort: `n_records`, `n_events`, `n_datasets`
  - `n_species` and `richness_rarefied` (Hurlbert rarefaction)
  - `chao1`, `shannon`, `simpson`, `pielou`
  - `abundance_total`, `share_records`
- **Trends:** Mann-Kendall p-value, Sen slope, OLS slope, % change per decade.
- **Species:** reporting-rate trends, giving winners, losers and stable species.
- **Turnover:** Jaccard, Sørensen, Baselga β_sim and β_sne, Bray-Curtis.
- **Species changes:** species gained, lost and persistent.

---

## E. BAT-eDNA_PEMA

Scripts: `pema_edna.py` (reads → ASV/OTU table) and `edna_biodiversity.py` (table → diversity, detections, Darwin Core).
See [README](./src/BAT-eDNA_PEMA/README.md).

### E1. Amplicon reads

Input: paired-end gzipped FASTQ files named `<sample>_R1/_R2.fastq.gz`. The test sets are built by
`tests/make_test_data.py`:

| Folder | Marker / primers | Source | Samples |
|---|---|---|---|
| `data/16S_real/` | 16S | Real PEMA test reads (`BIO-PEMA/tests/data/fastp/14free14_*`), split into 2 samples | S1, S2 |
| `data/COI_mock/` | COI, Folmer LCO1490 / HCO2198 | Simulated from PEMA's Amvrakikos reference (12 species) | A, B |
| `data/markers/16S/` | 16S V4, 515F-Y / 806R | In-silico PCR on `silvamod138pr2` (Bacteria) | A, B |
| `data/markers/18S/` | 18S V4, TAReuk454FWD1 / TAReukREV3 | `silvamod138pr2` (Metazoa) | A, B |
| `data/markers/ITS/` | ITS1, ITS1F / ITS2 | `unite2025` (Fungi) | A, B |
| `data/markers/12S/` | 12S MiFish-U | `mitofish` (Actinopteri) | A, B |
| `data/markers/COI/` | COI Leray mlCOIintF / jgHCO2198 | `midori253darn` (Metazoa) | A, B |

Each mock folder has a `truth.tsv` with the expected composition.

### E2. Reference databases

Downloaded by `run_validation.sh` into `data/dbs/` (~8 GB, not in Git).

| Database | Classifier | Markers | Source |
|---|---|---|---|
| `silvamod138pr2` | crest4 | 16S, 18S | SILVA 138 (modified) + PR2, from crest4's servers |
| `mitofish` | crest4 | 12S | MitoFish, from crest4's servers |
| `midori253darn` | crest4 | COI | MIDORI2 (release 253), from crest4's servers |
| `ssuome` | crest4 | — | supported, not used in tests |
| `unite2025` | crest4 (PEMA) | ITS | UNITE 2025, `https://zenodo.org/records/23298141/files/unite2025.tar.gz` |
| `12S_v200` | RDPClassifier (PEMA) | 12S | same Zenodo record, `12S_v200.tar.gz` |
| `midori_1`, `midori_2` | RDPClassifier (PEMA) | COI | same Zenodo record; supported, not used in tests |
| `16srrna`, `fungallsu`, `fungalits_warcup`, `fungalits_unite` | RDPClassifier 2.13 built in | 16S, LSU, ITS | bioconda `rdp_classifier` |
| custom (`amvrakikos_*`) | crest4 / RDP | COI | built from user FASTA and taxonomy |

NCBI Taxonomy (`https://api.ncbi.nlm.nih.gov/datasets/v2`) is used for optional taxid lookups.

### E3. Variables in `edna_biodiversity.py`

- **Inputs from PEMA:**
  - `tax_assigned_table.tsv`: ASV/OTU × sample read counts and `Taxonomy`
  - `parameters_used.json`: marker, clustering, classifier, database, primers
- **Sample metadata:** columns are matched by alias, case-insensitively.
  - Recognised fields: `sample`, `latitude`, `longitude`, `date`, `depth`, `min_depth`, `max_depth`, `site`, `ecosystem`, `coordinate_uncertainty`.
  - Darwin Core names are accepted, e.g. `decimalLatitude` or `eventDate`.
- **Reference lists:**
  - the protected species list (`aphiaid`, `scientific_name`, the listing columns, `mpaeu_taxonid`, `has_mpaeu_sdm`);
  - `species-details.csv` (`AphiaID`, `species`).
  - Names are matched as binomials, offline.
- **Metrics:**
  - alpha diversity: richness, Chao1, Shannon, Simpson, inverse Simpson, Pielou, Good's coverage;
  - beta diversity: Bray-Curtis and Jaccard, each with a PCoA;
  - rarefaction curves.
- **Darwin Core terms written** (`occurrence/occurrences_dwc.csv`):
  - identifiers: `occurrenceID`, `eventID`, `materialSampleID`, `basisOfRecord`, `occurrenceStatus`
  - taxon: `scientificName`, `scientificNameID` (WoRMS LSID), `taxonID` (NCBI), `taxonRank`, `kingdom`…`genus`
  - quantity: `organismQuantity`, `organismQuantityType`, `sampleSizeValue`, `sampleSizeUnit`
  - location and date: `decimalLatitude`, `decimalLongitude`, `geodeticDatum`, `coordinateUncertaintyInMeters`, `eventDate`, `minimumDepthInMeters`, `maximumDepthInMeters`, `locality`, `habitat`
  - method: `samplingProtocol`, `identificationRemarks`, `identificationReferences`, `datasetName`
- **DNA-derived data extension:** `DNA_sequence`, `target_gene`, `otu_class_appr`, `otu_seq_comp_appr`, `otu_db`, `pcr_primer_forward`, `pcr_primer_reverse`.

---

## F. BAT-Policy

Scripts: `fetch_aois.py`, `run_sdm_batch.py`, `policy_aggregator.py`. See [README](./src/BAT-Policy/README.md).

### F1. Natura 2000 site boundaries

- **Access:** EMODnet Human Activities WFS `https://ows.emodnet-humanactivities.eu/wfs`, layer `emodnet:natura2000areas` (a copy of the EEA Natura 2000 dataset). Sites are requested with `CQL_FILTER=sitecode='<code>'`.
- **Attributes kept:** `sitecode`, `sitename`, `ms`, `sitetype`, `sitedesc`, `area_ha`, `mar_perc`, `release_da`.
- **Pilot sites** (`aoi/aois.csv`):
  - NL2008001 Doggersbank (NL)
  - ESZZ16001 Golfo de León canyons (ES)
  - DE1003301 Doggerbank (DE)
  - NL2008002 Klaverbank (NL)
- **Reference boxes:** Greater North Sea `-4,51,9,61`; Gulf of Lion `0,40,6.5,43.7`.
- **Context boxes:** each site's bbox + 0.5°.

### F2. Inputs from the other BATs

All joins use WoRMS AphiaID (or `mpaeu_taxonid` for SDM runs), EUNIS code prefix and `aoi_id`.

| From | Files | Fields used |
|---|---|---|
| LIST-Species_Habitats | `eu_protected_marine_species.csv`, `eu_protected_marine_habitats.csv` (copies in `data/`) | species: `aphiaid`, `mpaeu_taxonid`, names, `group`, listing columns, `has_mpaeu_sdm`, `mpaeu_license`; habitats: `habitat_id`, `name`, `framework`, `code_original`, `priority`, `eunis_codes` |
| SDM_MPAEU | `mpaeu_sdm_species.csv`; per run `summary.json`, `binary_cog.tif`, `change_cog.tif` | `taxonid`, `methods`, `has_ensemble`, `fit_n_points`; `statistics.*`, `change.pct_change`, `threshold.value`, `species.licence` |
| marine_habitat_diversity | `summary.json`, `class_eunis_cog.tif`, `diversity_<scheme>_cog.tif` | `diversity.eunis.classes` (code, label, area_km2), diversity per scheme, `area.sea_area_km2` |
| eDNA_PEMA | `protected_species_detected.tsv`, `species_detections.tsv`, `sdm_presence_points.csv`, `summary.json` | `aphia_id`, `samples_detected`, `total_reads`, `mean_best_hit_identity`, sample coordinates and dates |
| temporal_trends | `summary.json`, `species_trends.csv`, `trends.csv` | trend, Sen slope and Mann-Kendall p per metric; per-species `status` |

`run_sdm_batch.py` runs the SDM BAT for the protected species over the scenario sets `current`, `compare`
(current, ssp245_dec50, ssp585_dec50) or `full` (all 11 layers).

### F3. Derived indicators and layers

- **Indicators** (`indicators.json`):
  - protected taxa with suitable habitat now (overall and per instrument);
  - taxa losing more than 30 % / 50 % of suitable area by 2050 or 2100;
  - median % change per SSP;
  - share of the regional habitat inside the site;
  - SDM confidence;
  - richness decline/increase area;
  - habitat heterogeneity and the ratio to the context box;
  - EUNIS representativity;
  - candidate protected habitat types;
  - protected taxa detected by eDNA;
  - trend headlines.
- **Tables:**
  - `art17_support.csv` (future prospects and confidence per taxon)
  - `msfd_support.csv` and `msfd_broad_habitat_types.csv` (EUNIS 2019 mapped to MSFD broad habitat types, Decision 2017/848)
  - `species_indicators.csv`, `habitat_types.csv`, `protected_habitat_types.csv`, `network_comparison.csv`
- **GeoTIFFs** (int16, SDM 0.05° grid):
  - `richness_<scenario>_cog.tif`: number of protected taxa suitable per cell
  - `refugia_<ssp>_<dec>_cog.tif`: number of taxa stable per cell

---

## Known gaps

- Versions of the crest4 databases `mitofish`, `midori253darn` and the PR2 part of `silvamod138pr2` are only implied by their names.
- `data/16S_real/` has no public read accession; it is PEMA's bundled test file.
- For the Bio-ORACLE datasets named 2000–2018 and 2000–2020, the `(last)` time step is assumed to be 2010–2019. This has not been checked against the server.
- EUSeaMap gives EUNIS 2019 codes, while the protected habitat list uses EUNIS 2022. BAT-Policy matches them by code prefix only.
- OBIS and GBIF are live queries; no snapshot version is pinned.
