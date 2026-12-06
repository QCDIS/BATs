# Species and habitats distribution results for the EU marine AOIs

This folder holds the results of running the BAT-SDM_MPAEU species distribution models over every bundled AOI, plus
the BAT-marine_habitat_diversity runs. It is local-only and kept out of git through `.git/info/exclude`.
Parameters are in `runner/run_params.json`. Provenance (versions, image digests, checksums, counts) is in
`run_manifest.json`.

## Counts

| Item | Count |
|---|---|
| **AOIs** | **468**: 1 study area, 13 MSFD (5 regions + 8 subregions), 26 regional-sea convention areas, 17 ICES ecoregions, 29 IHO sea areas, 26 EEZs, 356 Natura 2000 sites |
| **Species** | **12,039** modelled by MPA Europe; **10,755** readable by the BAT (9,392 with an ensemble, 1,363 with single algorithms only). The other 1,284 have only an ESM model, which the tool cannot read, so they are skipped |
| **Scenarios** | **11**: current, plus 5 SSPs (SSP1-2.6, SSP2-4.5, SSP3-7.0, SSP4-6.0, SSP5-8.5) × 2 periods (2030–2050, 2080–2100) |
| **All AOIs × all species × all scenarios** | **55,366,740** combinations (468 × 10,755 × 11). With all 12,039 modelled species it would be 61,976,772 |

How the two totals are calculated:

| Total | Calculation | Meaning |
|---|---|---|
| **55,366,740** | 468 AOIs × **10,755** readable species × 11 scenarios (10,755 × 11 = 118,305; × 468) | What the scan actually covered |
| **61,976,772** | 468 AOIs × **12,039** modelled species × 11 scenarios (12,039 × 11 = 132,429; × 468) | Theoretical total if every modelled species were included |
| 6,610,032 | 468 × **1,284** ESM-only species × 11 (the difference) | Combinations left out: MPA Europe modelled these species, but BAT-SDM_MPAEU cannot read ESM files (see [ESM models](#esm-models-not-included)) |

The fast scan (stage A) evaluated all 55.4 M combinations.

- A row is written only when the species' model has at least one valid cell in the AOI, i.e. a cell inside the
  species' published modelling-region mask.
- A missing row means the species has no modelled habitat there.
- Result (from `run_manifest.json`, `sdm_scan.counts`):
  - **28,339,542 rows**, i.e. 51 % of the 55.4 M combinations;
  - **10,163** of the 10,755 species have valid cells in at least one AOI;
  - **462** of the 468 AOIs have rows;
  - 0 failed layers.
- The scan ran from 06:07 to 12:26 UTC on 2026-12-03.

The official per-run outputs (stage B) are a subset:

| Item | Count |
|---|---|
| AOIs | 369 (356 Natura 2000 + 13 MSFD regions/subregions) |
| EU-protected species readable by the BAT | 322 of 333 |
| (AOI, protected species) pairs with suitable area under current conditions | 53,221 |
| Official runs (pairs × 11 scenarios) | 585,431 |

Stage B result: all 53,221 pairs have exit code 0, and all 585,431 runs are `ok`, each with its own `summary.json`.

- 24 pairs hit transient network errors (DNS, SSL, timeouts). They were re-run automatically and succeeded.
- Runtime: 2026-12-03 06:24 to 2026-12-04 15:05 UTC, including pauses.

Habitat diversity: all 468 AOIs (356 Natura 2000 sites + 112 regional AOIs) are `ok`.

- 456 AOIs have EUNIS habitat classes. The other 12 have no EUSeaMap coverage: 11 Natura 2000 sites and the ICES Arctic
  Ocean.
- 446 AOIs contain at least one EU-protected habitat type; 140 protected habitat types are found in total.
- Total runtime: 18.1 h.

## Habitat diversity for every AOI, incl. BAT-Policy (`diversity/`)

A second, self-contained habitat diversity batch over **476 AOIs**: the 468 library AOIs plus the 8 BAT-Policy pilot
AOIs (`src/BAT-Policy/aoi`: 4 Natura 2000 sites, 2 context boxes, 2 reference regions; run ids `policy_<aoi_id>`,
because 4 of the site ids also exist in the library). It keeps every output of the tool and the exact parameters of
each run. It differs from `habitats/` above in the resolution tiers (4 tiers instead of 5, see below), so compare
the two only within one resolution.

- Scripts: `runner/run_diversity.sh` (batch, Git Bash; resumable, at most 2 containers at once, one retry) and
  `runner/run_diversity.py` (tier table, result tables, manifest; runs inside the tool image).
- Tool: `src/BAT-marine_habitat_diversity/habitat_diversity_analysis.py`, image
  `bmd-bat-marine-habitat-diversity:1.0.0`. Defaults except resolution and BPI radii: EUSeaMap `--eusm-layer auto`,
  Bio-ORACLE `thetao,so,sws`, all 7 schemes, primary `combined`, window 9 cells, no `--save-sources`.
- Tiers, chosen from `area_km2` (Policy AOIs: polygon area in EPSG:3035) and checked with the tool's `make_grid`
  against `--max-cells` 4,000,000 (padding included); none needed bumping:

| Tier | `area_km2` | Resolution | `--bpi-fine` | `--bpi-broad` | Other | AOIs |
|---|---|---|---|---|---|---|
| small | ≤ 3,000 | 200 m | 200,1000 | 1000,5000 | | 321 |
| medium | ≤ 50,000 | 500 m | 500,2500 | 2500,12500 | | 72 |
| large | ≤ 1,000,000 | 1 km | 1000,5000 | 5000,25000 | | 65 |
| continental | above | 5 km | 5000,25000 | 25000,125000 | `--timeout 300` | 18 |

- A run that exits 0 but warns "EUSeaMap WFS unavailable" or "EUSeaMap WFS returned N of M features" is a service
  failure and is retried.

Result: **476 of 476 AOIs done, 0 failed** (483 attempts; 7 AOIs needed their one retry: 6 EUSeaMap WFS outages, 1
Bio-ORACLE 503). 2026-12-05 05:04–11:30 UTC, 11.2 h of container time, 2.1 GB. 12 AOIs have (almost) no EUSeaMap
coverage, so their substrate/EUNIS schemes are missing. `validate_outputs.py` on 28 runs (every catalogue × type ×
tier): 2,303 PASS, 22 SKIP, 0 FAIL, after a fix to the checker (see `diversity/tables/validate_outputs_note.txt`).
Rankings by combined Shannon within each tier: `diversity/tables/heterogeneity_ranking_by_tier.csv` and
`diversity/README.md`.

Re-run or resume (skips AOIs with a valid `summary.json`):

```bash
bash aoi_runs/runner/run_diversity.sh                       # all AOIs, one attempt each
bash aoi_runs/runner/run_diversity.sh ../diversity all --retry   # second attempt for failures
```

See `diversity/README.md` for the folder layout.

## Climate scenarios

All 11 prediction layers that MPA Europe published for each species and model. Environmental layers come from
Bio-ORACLE v3.0 (CMIP6). Each period averages two decades.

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

How the scenario name is stored:

- In the scan tables it is split over two columns: `scenario` (e.g. `ssp245`) and `decade` (`dec50` / `dec100`; empty
  for `current`).
- Stage-B folders use the combined name (e.g. `sdm/tool_runs/<aoi_id>/<taxonid>/ssp245_dec50/`).

Each future layer is compared with `current` of the same model, which gives the gain / loss / stable area and the
% change. The scenarios are not guaranteed to be ordered by severity for a given species and area.

## Settings

- Mask: `fit_region_max_depth`.
- Threshold: `p10`.
- Model: the ensemble where it was published, otherwise maxent, rf or xgboost (the first of these the species has).
- These are the tool's defaults.

## ESM models (not included)

**ESM** stands for **Ensemble of Small Models**. It is a standard method for modelling **rare species with very few
occurrence records** (Lomba et al. 2010; Breiner et al. 2015).

**The method.** A normal SDM with many environmental predictors overfits when only a handful of records exist. An ESM
instead:

- fits **many small models, each with only two predictors**;
- weights each small model by how well it performs in cross-validation;
- averages them into one map that draws on all predictors without overfitting any single model.

**How MPA Europe uses it** (upstream code in `src/BIO-MPA-mpaeu_sdm-main`, `codes/model_fit_esm.R` and
`functions/model_species_esm.R`):

- The main pipeline first tries the full algorithms: maxent, rf, xgboost and their ensemble.
- Species that fail with status `low_data` or `no_data` (too few points) are then refitted with ESM.
- The small models are fitted with `obissdm::sdm_module_esm`.
- The ESM is kept only when its weighted mean CBI (Continuous Boyce Index) is at least 0.3. Otherwise the species
  gets no published model.
- The kept models are combined by a score-weighted mean.
- The result is published as `..._method=esm_scen=..._cog.tif`, with its own P10 / MTP / MaxSSS thresholds, for the
  same 11 scenarios.

**In this data** (`src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv`):

- **1,284 taxa** have *only* an ESM model. They were fitted with **5–29 occurrence points** (median 17).
- The 10,755 taxa with full models have a median of 132 points.
- **11 EU-protected species** are ESM-only.

**Why they are not in these runs.** BAT-SDM_MPAEU reads only the `ensemble`, `maxent`, `rf` and `xgboost` files, so the
`method=esm` files are skipped. That is why the scan covers 10,755 of the 12,039 species.

Adding ESM support would mean a small change to `MODELS` in `mpa_sdm_analysis.py`, followed by re-validation. The
1,284 rare species could then be added. These maps rest on very few records, so treat them with more caution than
the full models.

References:

- Lomba, A., Pellissier, L., Randin, C., Vicente, J., Moreira, F., Honrado, J., & Guisan, A. (2010). Overcoming the
  rare species modelling paradox: a novel hierarchical framework applied to an Iberian endemic plant. *Biological
  Conservation*, 143(11), 2647–2657. <https://doi.org/10.1016/j.biocon.2010.07.007>
- Breiner, F. T., Guisan, A., Bergamini, A., & Nobis, M. P. (2015). Overcoming limitations of modelling rare species
  by using ensembles of small models. *Methods in Ecology and Evolution*, 6(10), 1210–1218.
  <https://doi.org/10.1111/2041-210X.12403>

## Where the model parameters are stored

The model parameters are recorded at three levels.

**1. Per row of the scan (all AOIs × all species × all scenarios).** Each row of `sdm/scan/species/<taxonid>.parquet`, and
of the combined tables in `sdm/tables/`, carries the parameters it used:

| Column | Content |
|---|---|
| `model` | SDM algorithm read: `ensemble`, `maxent`, `rf` or `xgboost` |
| `method_token` | Algorithm name in the bucket file names (`rf` → `rf_classification_ds`) |
| `scenario`, `decade` | `current`, or `ssp126` … `ssp585` with `dec50` (2030–2050) / `dec100` (2080–2100) |
| `mask` | Published mask band applied (`fit_region_max_depth`) |
| `threshold` | Threshold type (`p10`) |
| `threshold_label` | Source of the threshold and its raw 0–1 value from the species' `thresholds.parquet`, e.g. `p10:0.74` |
| `threshold_value` | Threshold applied on the 0–100 suitability scale (`round(raw × 100)`) |

The scan rows do not repeat the source URLs. They follow from `taxonid`, `method_token` and `scenario`, using the bucket
pattern in `src/BAT-SDM_MPAEU/README.md`:
`s3://obis-maps/sdm/species/taxonid={ID}/model=mpaeu/predictions/taxonid={ID}_model=mpaeu_method={METHOD}_scen={SCEN}_cog.tif`.

**2. Per official run (stage B, protected species).** Each
`sdm/tool_runs/<aoi_id>/<taxonid>/<scenario>[_<decade>]/summary.json` holds the full record written by the tool:

| Block | Content |
|---|---|
| `tool` | Tool name, version, run time (UTC) |
| `parameters` | taxonid, model, method token, scenario, decade, AOI file, AOI kind and bounds, mask, threshold, binary, compare_current, model acronym |
| `species` | Scientific name, family, class, licence |
| `sources` | Exact S3 URLs of the prediction, mask, thresholds and (future scenarios) current layer |
| `grid` | CRS, resolution, window size and bounds, value scale, source dtype and nodata |
| `threshold` | Label and value applied |
| `statistics`, `statistics_current`, `change` | Results for this scenario, for current, and the gain / loss / stable / % change |

`summary.csv` holds the same content as one flat row. `ssp_summary.json` / `ssp_summary.csv`, one folder up, combine
the 11 scenarios of an (AOI, species) pair.

**3. For the whole batch.**

- `runner/run_params.json` holds the settings shared by all runs:
  - the AOI set and the species set;
  - the rule for choosing a model, the scenarios, the mask and the threshold;
  - the rule for which cells are in an AOI, and the rule for which rows are kept;
  - the stage-B selection;
  - the habitat resolution rules and the protected-habitat join.
- `run_manifest.json` (written by `runner/aggregate.py`) holds:
  - tool versions, Docker image digests and the repo commit;
  - SHA-256 checksums of the species list, the AOI index and the protected-habitat list;
  - the data source URL, the parameters, runtimes, and ok/failed counts per stage.

## Folder layout

```
runner/            batch scripts (scan_aois.py, run_tool_batch.py, run_habitats.py, verify_scan.py, aggregate.py,
                   run_diversity.sh, run_diversity.py) + run_params.json
sdm/               all SDM results
  scan/            stage A: species/<taxonid>.parquet (all AOIs x 11 scenarios), aoi_index.npz, failures*.csv, scan_progress.log
  tool_runs/       stage B: <aoi_id>/<taxonid>/<scenario>[_<decade>]/summary.json + summary.csv, ssp_summary.csv/.json, runs.csv
  tables/          sdm_all/<aoi_id>.parquet (one file per AOI, all columns; read the folder as one table = overall table),
                   sdm_by_aoi_csv/<aoi_id>.csv.gz (key columns per AOI), sdm_aoi_overview.csv, sdm_failures.csv,
                   tool_runs_protected.csv, tool_pairs_protected.csv, tool_vs_scan_verification.csv
habitats/          habitat runs: <aoi_id>/summary.json, summary.csv, classes.csv, quicklook.png, class_<scheme>_cog.tif; runs.csv
tables/            habitat tables: habitats_summary.csv, habitats_classes.csv, habitats_eunis_protected.csv, habitats_runs.csv
diversity/         habitat diversity for 476 AOIs (library + BAT-Policy), same structure as sdm/; README.md, run_manifest.json
  scan/            pre-run tier scan: aoi_tiers.csv (+ .tsv)
  tool_runs/       <run_id>/ (all tool outputs + <run_id>.log), attempts.tsv, _attempt_logs/, batch logs
  tables/          aoi_parameters.csv, aoi_results.csv, failures.csv, heterogeneity_ranking_by_tier.csv,
                   validate_outputs.txt (+ note and earlier tries)
run_manifest.json  provenance and counts of all stages (diversity/ has its own run_manifest.json)
```

## Abbreviations

| Abbreviation | Meaning |
|---|---|
| AOI | Area of interest |
| BAT | Biodiversity Analysis Tool |
| BMD | Biodiversity Meets Data (EU project hosting the BATs) |
| BPI | Bathymetric Position Index |
| CBI | Continuous Boyce Index (model evaluation metric) |
| CMIP6 | Coupled Model Intercomparison Project, Phase 6 |
| COG | Cloud-Optimised GeoTIFF |
| CSV | Comma-separated values |
| EEZ | Exclusive Economic Zone |
| EMODnet | European Marine Observation and Data Network |
| ESM | Ensemble of small models (MPA Europe model type for rare species; not readable by the BAT) |
| EU | European Union |
| EUNIS | European Nature Information System (habitat classification) |
| EUSeaMap | EMODnet Seabed Habitats broad-scale habitat map |
| HD | Habitats Directive (92/43/EEC) |
| HELCOM | Baltic Marine Environment Protection Commission (Helsinki Commission) |
| ICES | International Council for the Exploration of the Sea |
| IHO | International Hydrographic Organization |
| MPA | Marine protected area |
| MPA Europe | EU project that produced the species distribution models used here |
| MSFD | Marine Strategy Framework Directive (2008/56/EC) |
| MTP | Minimum training presence (threshold) |
| OBIS | Ocean Biodiversity Information System |
| OSPAR | Convention for the Protection of the Marine Environment of the North-East Atlantic (Oslo–Paris) |
| P10 | 10th-percentile training presence threshold |
| RF | Random forest |
| SD | Standard deviation |
| SDM | Species distribution model |
| SSP | Shared Socioeconomic Pathway (climate scenario) |
| VRM | Vector Ruggedness Measure |
| WoRMS / AphiaID | World Register of Marine Species / its taxon identifier |
| dec50 / dec100 | Future periods 2030–2050 / 2080–2100 |

## Verification

The scan gives exactly the same results as the official tool (`verify_scan.py`).

- It matched all 80 pilot runs.
- It matched **all 585,431** stage-B runs (2026-12-04), with no differences in statistics, change, threshold or
  mask.
- The comparison is recorded in `sdm/tables/tool_vs_scan_verification.csv`.
