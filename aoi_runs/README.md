# BAT results for every EU marine AOI: species distributions, temporal trends, habitat diversity

This folder holds the results of three Biodiversity Analysis Tools (BATs) run over the same library of areas of
interest (AOIs):

1. **Species distribution models** (`sdm/`): BAT-SDM_MPAEU, MPA Europe SDMs, all species × 11 climate scenarios.
2. **Temporal trends** (`trends/`): BAT-temporal_trends, OBIS occurrences 1990–2024: richness, diversity, turnover,
   species gained/lost and winners/losers.
3. **Habitat diversity** (`diversity/`, plus the earlier `habitats/` + `tables/`): BAT-marine_habitat_diversity:
   seabed terrain, EUSeaMap/EUNIS habitats and habitat diversity.

The result folders are local-only and kept out of git through `.git/info/exclude`; only `runner/` (batch scripts and
`run_params.json`) and this README are committed. `trends/` and `diversity/` each have their own `run_manifest.json`
(versions, image digests, git commit, counts, checksums); `sdm/` and `habitats/` share the top-level
`run_manifest.json`.

## Overview

| # | Analysis | Folder | AOIs | Tool and image | Batch scripts | Outcome | Runtime |
|---|---|---|---|---|---|---|---|
| 1 | Species distribution models | `sdm/` | 468 (library) | `mpa_sdm_analysis.py`, `mpa_sdm_ssp_analysis.py` (BAT-SDM_MPAEU) | `scan_aois.py`, `run_tool_batch.py`, `verify_scan.py`, `aggregate.py` | Scan: 28.3 M rows, 0 failed layers. Stage B: 585,431 runs, all `ok` | Scan 2026-12-03 06:07–12:26 UTC; stage B 2026-12-03 06:24 – 12-04 15:05 UTC |
| 2 | Temporal trends | `trends/` | 476 (library + Policy) | `temporal_trends_analysis.py`, `bmd-bat-temporal-trends:1.0.0` | `run_trends.sh`, `run_trends.py` | 474 done, 2 no data (exit 3), 0 failed | 2026-12-09 06:14–09:01 UTC (incl. an 82-min network outage), 3.5 h container time |
| 3 | Habitat diversity | `diversity/` | 476 (library + Policy) | `habitat_diversity_analysis.py`, `bmd-bat-marine-habitat-diversity:1.0.0` | `run_diversity.sh`, `run_diversity.py` | 476 done, 0 failed | 2026-12-05 05:04–11:30 UTC, 11.2 h container time |
| 3a | Habitat diversity, first run | `habitats/`, `tables/` | 468 (library) | same tool, 5 resolution tiers | `run_habitats.py` | 468 `ok` | 18.1 h |

## AOIs

| Catalogue | AOIs | Types | Run ids |
|---|---|---|---|
| SDM BAT AOI library, `src/BAT-SDM_MPAEU/data/aoi/aois.csv` | 468 | 1 study area, 5 MSFD regions + 8 subregions, 4 regional-sea convention areas + 22 subregions, 17 ICES ecoregions, 29 IHO sea areas, 26 EEZs, 356 Natura 2000 sites | `aoi_id` |
| BAT-Policy pilot AOIs, `src/BAT-Policy/aoi/aois.csv` | 8 | 4 Natura 2000 pilot/compare sites, 2 context boxes, 2 reference regions | `policy_<aoi_id>` (4 site ids also exist in the library) |
| First habitat run, `aoi_runs/habitats/runs.csv` (run log of `run_habitats.py`) | 468 AOIs in 477 records | The 468 library AOIs, same types as above (356 Natura 2000, 29 IHO, 26 EEZ, 22 convention subregions, 17 ICES, 8 MSFD subregions, 5 MSFD regions, 4 convention areas, 1 study area); no Policy AOIs | `aoi_id` (library ids). 9 AOIs have 2 records: 7 errors (3 EMODnet/Bio-ORACLE request failures, 2 incomplete reads, 2 out-of-memory) and 1 `--max-cells` refusal (FR5302016) that succeeded on the rerun, plus a rerun of `msfd_atl_north_east_atlantic` after its first `ok` run had no EUSeaMap habitats. Last record `ok` for all 468; 2026-12-03 06:10–20:01 UTC |

The `file` column of each `aois.csv` is the GeoJSON polygon, relative to that folder. The batch scripts mount both
folders read-only as `/aoi/library` and `/aoi/policy` and pass the polygon with `--aoi`. The trends and diversity
batches cover the same 476 run ids (`run_trends.sh` checks this against `diversity/scan/aoi_tiers.tsv`: 0
differences); the SDM runs cover the 468 library AOIs.

## Policy

These results are evidence for EU marine policy. The full mapping is in the EU policy report
[`docs/DOCS-policy_eu_marine_biodiversity.md`](../docs/DOCS-policy_eu_marine_biodiversity.md)
([HTML](../docs/DOCS-policy_eu_marine_biodiversity.html), [中文](../docs/DOCS-policy_eu_marine_biodiversity.zh.md)), status
December 2026. It has 21 instrument sections and a 106-row findings table with sources.

The policy links are strongest where a legal text asks three questions: where are the protected features, how much of
their habitat does an area hold, and how may that habitat change under climate change? That is what the SDM change
under 5 SSPs × 2 periods (`sdm/`), the observed trends (`trends/`) and the EUNIS and protected habitat types
(`diversity/`) give, for every Natura 2000 site, MSFD (sub)region, convention area, EEZ and sea area in the library.
Other evidence these BATs cannot yet supply includes:

- habitat condition;
- seabed loss and pressures;
- non-indigenous species and bycatch;
- Art. 17 population and reference values.

All numbers are **supporting information, not an official assessment**.

The 10 policy hooks from the report's executive summary (section 2):

| # | Policy hook | Instrument | Key date / status (Dec 2026) | What `aoi_runs/` supplies |
|---|---|---|---|---|
| 1 | Climate projections in restoration plans: reference areas and areas for re-establishment "taking into account … projected changes … due to climate change" | Nature Restoration Regulation (EU) 2024/1991, Art. 14(2) | Draft national plans due 1 Sep 2026; revisions by 30 Jun 2032 | `sdm/`: suitable area now and % change under 5 SSPs × 2050/2100 per AOI and species; gain / loss / stable areas |
| 2 | "Future prospects" of species and habitats | Habitats Directive 92/43/EEC, Art. 17 and Art. 1(e)/(i) | 2019–2024 reports due 2025; State of Nature not yet published | `sdm/` scenario change for the 322 protected species in 356 Natura 2000 sites; `trends/` observed change. SSP horizons are longer than the Art. 17 horizon (≈12 years) |
| 3 | Species distribution and habitat for the species (D1C4, D1C5); broad habitat type extent | MSFD 2008/56/EC, Decision (EU) 2017/848 | Third cycle: Art. 8/9/10 updates were due 15 Oct 2024; Art. 11 monitoring due 15 Oct 2026 (unverified) | `sdm/` per MSFD region and subregion; `diversity/` EUNIS classes and habitat heterogeneity; `trends/` richness and turnover |
| 4 | 30 % protected and 10 % strictly protected by 2030 | EU Biodiversity Strategy for 2030; GBF Target 3; OSPAR, HELCOM and Barcelona targets | EU marine protection 13.8 % (2024 data), target judged "unlikely" | Comparison of Natura 2000 sites with EEZs and regions: protected-species suitable area, climate refugia (area that stays suitable under each SSP), habitat heterogeneity |
| 5 | Fishing measures to protect Natura 2000 habitats; Dogger Bank bottom-gear ban (habitat 1110) | Common Fisheries Policy Reg. (EU) 1380/2013, Art. 11; Delegated Reg. (EU) 2025/2191 | Adopted (OJ 29 Oct 2025); covers NL2008001 and DE1003301 | `diversity/` protected habitat types for the Dogger Bank sites (library and `policy_` runs); `trends/` to follow the effect of the measures |
| 6 | Ban mobile bottom fishing in Natura 2000 MPAs that protect the seabed; phase out in all MPAs by 2030; bycatch measures | Marine Action Plan, COM(2023) 102 | No Commission progress report found | `diversity/` seabed habitat types per MPA; `sdm/` distribution of protected bycatch species |
| 7 | Ocean Act (revision of MSP); OceanEye; Digital Twin of the Ocean | European Ocean Pact, COM(2025) 281 | Ocean Act not yet proposed (now early 2027); DTO operational by 2030 | Reproducible, documented runs (`run_manifest.json`, image digests, COG rasters) that fit a digital-twin workflow |
| 8 | Make the ecosystem-based approach in maritime spatial plans spatial, not "largely narrative" | MSP Directive 2014/89/EU | 20 of 22 coastal Member States have plans; COM(2026) 174 review | `sdm/` protected-species richness and climate refugia; `diversity/` habitat heterogeneity per EEZ and sea area |
| 9 | Regional assessments and lists | OSPAR (12.0 % MPA coverage end 2025; Intermediate Assessment 2029), HELCOM (Red List II 2025), Barcelona (COP24 Annex II/III changes) | Ongoing; protected list to be updated to HELCOM Red List II | Results per OSPAR region, HELCOM sub-basin and Barcelona area (the 26 convention AOIs); EUNIS classes match the Barcelona habitat reference list |
| 10 | Open environmental data under CC BY 4.0 | High-Value Datasets Regulation (EU) 2023/138; Open Data Directive (EU) 2019/1024 | In force | Licence lineage in `run_manifest.json`. SDM-derived layers are CC BY-NC (MPA Europe), so they cannot become official high-value datasets without a licence change |

The per-site policy products (`brief.html`, `art17_support.csv`, `msfd_support.csv`, `network_comparison.csv`) are
made by `src/BAT-Policy/policy_aggregator.py`. See [`src/BAT-Policy/README.md`](../src/BAT-Policy/README.md).

## 1. Species distribution models (`sdm/`)

Results of the BAT-SDM_MPAEU species distribution models over every library AOI. Parameters: `sdm` and
`tool_runs_stage_B` in `runner/run_params.json`.

### Counts

| Item | Count |
|---|---|
| **AOIs** | **468** (library only): 1 study area, 13 MSFD (5 regions + 8 subregions), 26 regional-sea convention areas, 17 ICES ecoregions, 29 IHO sea areas, 26 EEZs, 356 Natura 2000 sites |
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

### Climate scenarios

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

### Settings

- Mask: `fit_region_max_depth`.
- Threshold: `p10`.
- Model: the ensemble where it was published, otherwise maxent, rf or xgboost (the first of these the species has).
- These are the tool's defaults.

### ESM models (not included)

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

### Where the model parameters are stored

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

### Verification

The scan gives exactly the same results as the official tool (`verify_scan.py`).

- It matched all 80 pilot runs.
- It matched **all 585,431** stage-B runs (2026-12-04), with no differences in statistics, change, threshold or
  mask.
- The comparison is recorded in `sdm/tables/tool_vs_scan_verification.csv`.

## 2. Temporal trends (`trends/`)

Runs of `src/BAT-temporal_trends/temporal_trends_analysis.py` (image `bmd-bat-temporal-trends:1.0.0`) for all
**476 AOIs**. The tool reads OBIS occurrences of all taxa for 1990–2024 and reports, per class and for the whole
community (`ALL`): effort-standardised (rarefied) richness, Shannon, Gini-Simpson, Mann-Kendall / Sen trends,
compositional turnover (Jaccard, Baselga turnover/nestedness, Bray-Curtis), species gained/lost between the first and
last bin, and species winners/losers, with EU-protected species flagged. Method details and caveats:
`src/BAT-temporal_trends/README.md`.

- Scripts: `runner/run_trends.sh` (batch, Git Bash; resumable; at most 2 containers at once to be polite to OBIS;
  one automatic retry after 120 s for exit 1 or the 3 h batch timeout) and `runner/run_trends.py` (AOI list, result
  tables, manifest; runs inside the tool image). Parameters: `trends` in `runner/run_params.json`.
- The same parameters for every AOI; everything else is the tool default:

| Parameter | Value | Why |
|---|---|---|
| `--source` | `obis` | Marine occurrences, WoRMS taxonomy |
| `--taxon` | not set (all taxa) | Whole community, with classes as groups |
| `--start-year`, `--end-year`, `--bin-years` | 1990, 2024, 5 | 7 complete bins (1990–1994 … 2020–2024); Mann-Kendall needs ≥ 5 bins to reach p < 0.05 |
| `--group-rank` | `class` | Groups by WoRMS class, plus `ALL` |
| `--obis-mode`, `--max-records` | `auto`, 100,000 | Records mode (download, de-duplication, event and dataset counts) when the AOI query has ≤ 100,000 records; otherwise per-bin checklist (species × record counts aggregated by OBIS; no de-duplication, events, datasets or abundance) |
| defaults | `--weight records --effort rarefy --rarefy-n 0 --min-records-bin 50 --min-bins-species 3 --min-bins-trend 4 --alpha 0.05 --dedupe true --protected-only false` | Richness rarefied to the smallest sufficient bin; bins with < 50 species-level records are left out of tests, turnover and gained/lost; the bundled protected list (406 species) only flags species |

- Status rules: exit 0 with `summary.json` = `done`; exit 3 = `no_data` (no OBIS records left in the AOI and
  period; recorded, final, not a batch failure); exit 1 or timeout = retried; exit 2 = failed, not retried.
- Order: Natura 2000 sites and Policy AOIs first, then the regional AOIs from small to large.
- Long polygons are simplified (and buffered) for the OBIS query. In records mode the records are then filtered
  exactly to the polygon; in checklist mode OBIS aggregates per taxon over the simplified query polygon.
- Presence-only data: trends reflect changes in sampling and data mobilisation as well as in biodiversity. Read
  `n_records`, and in records mode `n_events` and `n_datasets`, per bin before interpreting a trend. Winners/losers
  are screening results without multiple-testing correction.

Result: **all 476 AOIs have an outcome: 474 `done`, 2 `no_data`, 0 failed** (522 attempts in `tool_runs/attempts.tsv`).

- `no_data` (exit 3, no OBIS records 1990–2024 in the polygon): ROSCI0311 Canionul Viteaz (RO), SE0630260
  Finngrundet-Östra banken (SE).
- OBIS mode used: records mode for 336 AOIs (all ≤ 100,000 records), checklist mode for 138 (larger Natura 2000
  sites and the regional AOIs). Per-run tool time: median 7 s, maximum 139 s (EU EEZ); container time median 8 s
  (records) / 15 s (checklist).
- Sufficient bins (≥ 50 species-level records) in the `ALL` group: 7 of 7 in 251 AOIs, ≥ 5 in 328, < 4 in 109
  (108 Natura 2000 sites and the ICES Arctic Ocean with 3). These 109 get no trend test: 77 are marked "insufficient
  data", and 32 small sites without any sufficient bin have empty trend and turnover columns.
- Rarefied richness (`ALL`): 60 AOIs increasing, 4 decreasing (Natura 2000 SE0430187, NL4000017, DE2104301,
  ES0000506; −7 to −12 % per decade), 301 no trend, 77 insufficient data. Of the regional AOIs, 27 increase
  (13 convention subregions, 7 EEZs, 6 IHO sea areas, 1 ICES ecoregion) and none decrease; the 5 MSFD regions, 8 MSFD
  subregions, 4 convention areas and the study area show no trend (study area: Sen −46 species per year in rarefied
  units, −4.6 % per decade, p = 0.37). Observed species (`n_species`) increase in 100 AOIs, in line with more
  records (`n_records` increasing in 117), which is why the rarefied metric is the headline.
- Turnover first vs last sufficient bin (`ALL`), medians over AOIs: Jaccard dissimilarity 0.86, of which β_sim
  (turnover) 0.53 and β_sne (nestedness) 0.13; Bray-Curtis 0.85. Large areas have lower values (study area: Jaccard
  0.66) because most species occur in both bins.
- Species winners/losers (`ALL`, reporting-rate trends): EU-protected species most often classed as losers are
  *Gadus morhua* (loser in 55 AOIs, winner in 2), *Cyclopterus lumpus* (40 / 2), *Merlangius merlangus* (39 / 5),
  *Enchelyopus cimbrius* (35 / 0) and *Lagenorhynchus albirostris* (26 / 0); the most frequent protected winners
  are coastal birds (*Actitis hypoleucos*, *Calidris alpina*: winners in 106 AOIs), which mainly reflects the growth of
  bird observation data in OBIS. Screening results only (presence-only data, no multiple-testing correction).
- Retries: 22 AOIs used 3 attempts. They hit a tool bug (`KeyError: 'trend'` when no bin is sufficient) on the first
  image; the bug was fixed (`src/BAT-temporal_trends/VALIDATION.md`, fix 4), the image rebuilt, and those AOIs rerun
  with a third attempt. Other failed attempts: 11 exit 137 and 2 exit 143 from a stopped first batch invocation that
  kept running in parallel (containers of the same name removed each other), 1 DNS failure during a network outage
  (07:08–08:30 UTC). Two AOIs finished by orphaned containers of that invocation (SE0430002, SE0430095) were rerun
  cleanly; the orphan outputs are kept in `tool_runs/_orphan_runs/`.
- Images: 223 AOIs ran on the first image (`sha256:60cccc07…`), 253 on the fixed one (`sha256:47853208…`); the column
  `image_id` of `tables/aoi_parameters.csv` gives the image of each run. The fix only changes runs without a
  sufficient bin; for a normal AOI (DE1123491) both images give identical outputs.
- Tables: `species_status.csv` has 700,042 species × AOI rows. Provenance (git commit, image ids, attempts,
  checksums of the AOI lists, protected list, tool and tables) in `trends/run_manifest.json`.

Re-run or resume (skips AOIs with a `summary.json` or a `no_data` outcome):

```bash
TT_BATCH_AOI_REPO=/c/DockerShare/BATs bash aoi_runs/runner/run_trends.sh /c/DockerShare/BATs/aoi_runs/trends
TT_BATCH_MAX_ATTEMPTS=3 bash aoi_runs/runner/run_trends.sh /c/DockerShare/BATs/aoi_runs/trends <run_id>,<run_id>   # one more attempt
```

Per AOI, `trends/tool_runs/<run_id>/` holds `records.csv` (records mode only), `bin_metrics.csv`, `trends.csv`,
`species_trends.csv`, `species_by_bin.csv`, `turnover.csv`, `species_changes.csv`, `summary.json`, `summary.csv`,
`timeseries.png`, `species_trends.png` and `<run_id>.log`.

| Table (`trends/tables/`) | Content |
|---|---|
| `aoi_parameters.csv` | One row per AOI: status, exit code, attempts, the CLI string, every parameter as echoed in `summary.json` (incl. `obis_mode_used`, AOI kind and bounds), OBIS query total, number of API queries, query-polygon length, tool version, image tag and the image id of the run |
| `aoi_results.csv` | One row per AOI: records, species, groups, datasets, events, sufficient bins; for `ALL` the trend, Mann-Kendall p and tau, Sen's slope per year, % change per decade and first/last value of `richness_rarefied`, `n_species`, `shannon`, `simpson` and `n_records`; first-last Jaccard, β_sim, β_sne and Bray-Curtis; winner / loser / stable / insufficient counts and the top 5 winners and losers; gained / lost / persistent; protected species; runtime; exit code |
| `species_status.csv` | The `ALL`-group rows of every AOI's `species_trends.csv`, with run id, AOI id, type and OBIS mode |
| `failures.csv` | AOIs whose last attempt is not `done` (incl. `no_data`), with their attempt history |

## 3. Habitat diversity (`diversity/`; first run in `habitats/` + `tables/`)

### `diversity/`: 476 AOIs incl. BAT-Policy

The main habitat diversity batch, over **476 AOIs**: the 468 library AOIs plus the 8 BAT-Policy pilot AOIs. It
keeps every output of the tool and the exact parameters of each run. It differs from the first habitat run
(`habitats/`, below) in the resolution tiers (4 tiers instead of 5), so compare the two only within one resolution.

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

### First run: `habitats/` + `tables/` (468 library AOIs)

Made with `runner/run_habitats.py` (parameters: `habitats` in `runner/run_params.json`; 5 resolution tiers by AOI
area, 200 m to 5 km).

Result: all 468 AOIs (356 Natura 2000 sites + 112 regional AOIs) are `ok`.

- 456 AOIs have EUNIS habitat classes. The other 12 have no EUSeaMap coverage: 11 Natura 2000 sites and the ICES Arctic
  Ocean.
- 446 AOIs contain at least one EU-protected habitat type; 140 protected habitat types are found in total.
- Total runtime: 18.1 h.

## Folder layout

```
runner/            batch scripts (scan_aois.py, run_tool_batch.py, run_habitats.py, verify_scan.py, aggregate.py,
                   run_diversity.sh, run_diversity.py,
                   run_trends.sh, run_trends.py) + run_params.json
sdm/               all SDM results
  scan/            stage A: species/<taxonid>.parquet (all AOIs x 11 scenarios), aoi_index.npz, failures*.csv, scan_progress.log
  tool_runs/       stage B: <aoi_id>/<taxonid>/<scenario>[_<decade>]/summary.json + summary.csv, ssp_summary.csv/.json, runs.csv
  tables/          sdm_all/<aoi_id>.parquet (one file per AOI, all columns; read the folder as one table = overall table),
                   sdm_by_aoi_csv/<aoi_id>.csv.gz (key columns per AOI), sdm_aoi_overview.csv, sdm_failures.csv,
                   tool_runs_protected.csv, tool_pairs_protected.csv, tool_vs_scan_verification.csv
habitats/          habitat runs: <aoi_id>/summary.json, summary.csv, classes.csv, quicklook.png, class_<scheme>_cog.tif; runs.csv
tables/            habitat tables: habitats_summary.csv, habitats_classes.csv, habitats_eunis_protected.csv, habitats_runs.csv
trends/            temporal trends for 476 AOIs (library + BAT-Policy), same structure as diversity/; run_manifest.json
  scan/            aoi_list.csv (+ .tsv): run id, catalogue, type, area, group, polygon file; aoi_list_check.txt
  tool_runs/       <run_id>/ (all tool outputs + <run_id>.log), attempts.tsv, _attempt_logs/, batch logs
  tables/          aoi_parameters.csv, aoi_results.csv, species_status.csv, failures.csv
diversity/         habitat diversity for 476 AOIs (library + BAT-Policy), same structure as sdm/; README.md, run_manifest.json
  scan/            pre-run tier scan: aoi_tiers.csv (+ .tsv)
  tool_runs/       <run_id>/ (all tool outputs + <run_id>.log), attempts.tsv, _attempt_logs/, batch logs
  tables/          aoi_parameters.csv, aoi_results.csv, failures.csv, heterogeneity_ranking_by_tier.csv,
                   validate_outputs.txt (+ note and earlier tries)
run_manifest.json  provenance and counts of all stages (diversity/ and trends/ have their own run_manifest.json)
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
| CFP | Common Fisheries Policy |
| DTO | Digital Twin of the Ocean |
| GBF | Kunming-Montreal Global Biodiversity Framework (CBD) |
| MSP | Maritime spatial planning |
| NRR | Nature Restoration Regulation (EU) 2024/1991 |
| VRM | Vector Ruggedness Measure |
| WoRMS / AphiaID | World Register of Marine Species / its taxon identifier |
| dec50 / dec100 | Future periods 2030–2050 / 2080–2100 |
| Gini-Simpson | 1 − Σp², probability that two random records belong to different species/classes |
| MK | Mann-Kendall trend test |
| Sen | Sen's (Theil-Sen) slope: median of pairwise slopes |
| β_sim / β_sne | Baselga's turnover / nestedness components of Sørensen dissimilarity |
