---
name: sdm-mpaeu-run
description: Run the MPA Europe marine SDM BAT (src/BAT-SDM_MPAEU) - mpa_sdm_analysis.py for one species/scenario/area, mpa_sdm_ssp_analysis.py for current + all SSP scenarios in one go, mpa_sdm_analysis.R to refit one species' SDM with obissdm (today's OBIS/GBIF data, Bio-ORACLE, maxent/rf/xgboost), batch runs over the EU protected species list - check which species and models are published (data/mpaeu_sdm_species.csv, build_species_list.py), and interpret the summaries. Use for questions like "habitat suitability of species X in the North Sea under SSP5-8.5", "how does species X fare across all climate scenarios", "is species X modelled", "run all protected species", or "refit species X with current data".
---

# Run the MPA Europe SDM BAT

Full reference: `src/BAT-SDM_MPAEU/README.md` (parameter table, outputs, caveats). Key facts:

- Input is a **WoRMS AphiaID** that exists in `src/BAT-SDM_MPAEU/data/species-details.csv` (12,039 species). For protected species, use `mpaeu_taxonid` from `src/BAT-LIST-Species_Habitats/eu_protected_marine_species.csv`; it differs from `aphiaid` for 7 taxa.
- **Before a run, look the taxon up in `data/mpaeu_sdm_species.csv`**: columns `methods`, `has_ensemble`, `fit_n_points`, `eu_protected`, and `valid_AphiaID` (428 names are not accepted in WoRMS).
  - Only 9,392 taxa have an ensemble. For the other 2,647, the default `--model ensemble` fails with exit 3, so pass a model from `methods`.
  - 1,284 rare taxa are ESM-only (ensemble of small models): analyse them with `--model esm` (single band, threshold row `esm`).
  - Refresh the list with `python build_species_list.py` (about 7 min, cached). Then follow the `bundled-data-sync` skill.
- Parameters (CLI or `MPA_*` env): `--model ensemble|maxent|rf|xgboost`, `--scenario current|ssp126|ssp245|ssp370|ssp460|ssp585`, `--decade dec50|dec100`. The periods are Bio-ORACLE v3 two-decade means: `current` = 2000–2020, `dec50` = 2030–2050, `dec100` = 2080–2100. Only these 11 combinations exist; other SSPs and years do not, and SSPs are not always ordered by severity for a given species (see the README "SSP scenarios" section). Further parameters: `--aoi europe|global|minx,miny,maxx,maxy|file.geojson`, `--mask` (default `fit_region_max_depth`), `--threshold p10|mtp|max_spec_sens|none|0-100`.
- Exit codes: 0 ok, 2 bad input, 3 not found, 1 other.
- Reads S3 anonymously (`https://obis-maps.s3.amazonaws.com/sdm/species`); needs internet.

## Single run (image `bmd-bat-sdm-mpaeu:1.0.0`; build it from `src/BAT-SDM_MPAEU` if `docker image ls` lacks it)

```powershell
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --scenario ssp245 --decade dec50 --aoi=-4,51,9,61
```

Polygon AOI: mount it read-only (`-v ${PWD}\aoi:/aoi:ro`, `--aoi /aoi/x.geojson`).

**Bundled EU marine AOIs** (468, already in the image at `/app/data/aoi/<category>/<aoi_id>.geojson`; index with names, areas, licences and attribution: `src/BAT-SDM_MPAEU/data/aoi/aois.csv`, notes: `data/aoi/README.md`). Look the area up in `aois.csv` before drawing a bbox:

- `study_area/mpaeu_study_area`: the irregular MPA Europe study area (use instead of the `europe` rectangle when the exact area matters);
- `msfd/`: MSFD regions and subregions, e.g. `msfd_ans_greater_north_sea`, `msfd_mwe_western_mediterranean_sea`, `msfd_bal_baltic_sea`;
- `regional_seas/`: OSPAR area and Regions I–V, HELCOM area and 17 sub-basins, Barcelona and Bucharest Convention areas;
- `ices_ecoregions/`, `iho_sea_areas/`, `eez/` (`eez_<iso3>`, e.g. `eez_irl`, `eez_prt_azores`, and `eu_eez_europe`);
- `natura2000/<sitecode>`: every Natura 2000 site ≥ 50 % marine covering ≥ 10 grid cells (smaller sites: `src/BAT-Policy/fetch_aois.py --site CODE`).

```powershell
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --aoi /app/data/aoi/natura2000/NL2008001.geojson
```

When reporting, cite the AOI's source from its `attribution` column. Rebuild the library with `build_aois.py` (see README "Bundled AOIs"). Bboxes starting with `-` need `--aoi=...`. Without Docker: `python mpa_sdm_analysis.py ... --output-dir out` after `pip install -r requirements.txt`.

## All scenarios for one species: `mpa_sdm_ssp_analysis.py`

Use it for "across all climate scenarios" questions. It runs current plus all 11 layers by default, about 36 s for a North Sea run. It takes the same parameters, but `--scenarios all|none|ssp126,...` and `--decades all|dec50,dec100` replace `--scenario`/`--decade`; `--continue-on-error` defaults to true. Override the image entrypoint:

```powershell
docker run --rm --name bmd-bat-sdm-mpaeu --entrypoint python -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 /app/mpa_sdm_ssp_analysis.py --taxonid 151324 --aoi=-4,51,9,61
```

Outputs:

- one sub-folder per layer;
- `ssp_summary.csv`/`.json`, with `status` per layer and the change compared with current;
- `ssp_overview.png`.

Exit codes: 3 if any layer was not found, but the combined files are still written.

## Batch runs

- One output folder per run, e.g. `out/<taxonid>_<scenario>_<decade|now>`.
- Parallel Docker runs need unique `--name` suffixes.
- Over the protected list, prefer **`src/BAT-Policy/run_sdm_batch.py`**. It runs inside the SDM image with a thread pool and picks the ensemble, or else a single algorithm. It lists ESM-only taxa in `not_modelled.csv`, resumes finished runs, and writes `runs.csv`. Choose the scenarios with `--plan AOI:current|compare|full` and filter the lists with `--instruments`. See the `policy-brief` skill.
- A hand-written loop works too: filter `has_mpaeu_sdm == True` and loop over `mpaeu_taxonid` (example in `src/BAT-LIST-Species_Habitats/README.md`).
- Afterwards, combine the `summary.csv` files into one table (as `run_all_scenarios_py.sh` does with `all_scenarios_summary.csv`) and list non-zero exits separately.
- Habitats: the tool handles species only. Habitat products are separate rasters under `s3://obis-maps/sdm/habitat/model=mpaeu/` — see the README of the lists BAT.

## Refit a model yourself: `mpa_sdm_analysis.R` (R image `bmd-bat-sdm-mpaeu-r:1.0.0`)

Use it only when the published model is not what is needed: refitting with today's OBIS/GBIF data, other SSPs, an own occurrence file, or a species without a published model. Otherwise read the published layers as above. It fits one species with `obissdm` (maxent, rf, xgboost, median ensemble; thresholds; 7-band mask) and writes the bucket layout, so the analysis tools read it with `--base-url`. Build it from `src/BAT-SDM_MPAEU`:

```powershell
docker build -f Dockerfile.r --build-context obissdm=../BIO-MPA-mpaeu_msdm-main -t bmd-bat-sdm-mpaeu-r:1.0.0 .
```

```powershell
docker run --rm --name bmd-bat-sdm-mpaeu-r -v ${PWD}\work:/work -v ${PWD}\sdm_out:/output bmd-bat-sdm-mpaeu-r:1.0.0 --taxonid 151324 --extent=-80,25,55,85 --scenarios ssp245 --decades all
```

```powershell
docker run --rm -v ${PWD}\sdm_out:/data:ro -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --base-url /data --scenario ssp245 --decade dec50 --aoi=-4,51,9,61
```

- Parameters are CLI flags or `SDMR_*` env: `--extent` (bbox or `global`), `--scenarios`, `--decades`, `--algorithms`, `--occurrences api|mpaeu|file`, `--tuning upstream|fast`, and others (`--help`; full table in the README section "R script").
- Exit codes: 0 ok, 2 bad input, 3 unknown AphiaID or too few fit points, 1 error / no good model.
- **ESM for rare species**: `--esm auto` (default) fits an ensemble of small models when 10 ≤ fit points < 30 (one Maxent per variable pair, score-weighted mean → `method=esm`); `--esm only` forces it, `--esm never` stops below 30. Works with all fit modes (pretrained/finetune use the published per-pair parameters). Analyse with `--model esm`. Note that today's OBIS/GBIF data can push a published ESM species above 30 points (Escharina alderi: 29 → 53), which then gets full models under `auto`.
- **Pick an extent that holds the species' records.** The background comes from realms ∩ extent; a North Sea-only extent truncates the niche. About 15 min for a North Atlantic run; keep `/work` mounted (cache).
- `--occurrences api` uses today's records, which can differ a lot from the 2024 snapshot behind the published maps. *S. norvegicus*: North Sea SSP2-4.5 change +34.7 % vs −24.2 % published. `--occurrences mpaeu` (the pipeline's own points) reproduces the published model closely (r ≈ 0.97). State which one you used.
- **Fit mode.** `--fit-mode tune` (default) trains from scratch with a grid search. `--fit-mode pretrained` reuses the best hyper-parameters and variable set from a `log.json`: `--params-from published` (the species' MPA Europe model, default) or a path/URL, e.g. an earlier run's log. No grid search (fitting about 1 min instead of 6–7), and the models are still refitted on this run's data. With the published parameters, maxent matches the published layer better (*S. norvegicus*, North Atlantic r 0.98 vs 0.91). `--fit-mode finetune` updates those parameters: a small grid around them (FINETUNE in the settings block), kept only where CV CBI improves; about 4 min of fitting. Use `pretrained` to stay close to the published model or to rerun quickly, `finetune` to adapt it to new data while staying close, and `tune` when the data or extent differ a lot.
- Only good models (mean CV CBI ≥ 0.3) are written. Choose `--model` from `model.good_models` in `taxonid={ID}_run_summary.json`. Predictions cover `--extent` only.
- Validation: `run_validation_r.sh`; record in VALIDATION.md, section "R model run".

## Reporting results

From `summary.json`: `statistics` (mean/median/sd suitability 0–100, `suitable_area_km2`, `suitable_fraction`), `threshold` (label and value), and for future scenarios `change` (`gain/loss/stable_area_km2`, `net_change_km2`, `pct_change`). State the model, mask, threshold, AOI and the scenario period in years (e.g. "SSP2-4.5, 2030–2050"). Always state the data licence from `species.licence` (CC BY-NC 4.0 for the dataset as a whole) and cite the dataset (Principe et al. 2025, doi:10.5281/zenodo.23018410). Remind that `europe` is a rectangle, not the study-area polygon (`/app/data/aoi/study_area/mpaeu_study_area.geojson`).
