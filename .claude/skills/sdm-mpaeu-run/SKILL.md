---
name: sdm-mpaeu-run
description: Run the MPA Europe marine SDM BAT (src/BAT-SDM_MPAEU, mpa_sdm_analysis.py) for one or many species, scenarios and areas of interest, including batch runs over the EU protected species list, and interpret summary.json. Use for questions like "habitat suitability of species X in the North Sea under SSP5-8.5" or "run all protected species".
---

# Run the MPA Europe SDM BAT

Full reference: `src/BAT-SDM_MPAEU/README.md` (parameter table, outputs, caveats). Key facts:

- Input is a **WoRMS AphiaID** that exists in `src/BAT-SDM_MPAEU/data/species-details.csv` (12,039 species). Resolve names → AphiaID with that CSV first; for protected species use `mpaeu_taxonid` from `src/BAT-eu_protected_marine_lists/eu_protected_marine_species.csv` (differs from `aphiaid` for 7 taxa).
- Parameters (CLI or `MPA_*` env): `--model ensemble|maxent|rf|xgboost`, `--scenario current|ssp126|ssp245|ssp370|ssp460|ssp585`, `--decade dec50|dec100`. The periods are Bio-ORACLE v3 two-decade means: `current` = 2000–2020, `dec50` = 2030–2050, `dec100` = 2080–2100. Only these 11 combinations exist; other SSPs and years do not, and SSPs are not always ordered by severity for a given species (see the README "SSP scenarios" section). Further parameters: `--aoi europe|global|minx,miny,maxx,maxy|file.geojson`, `--mask` (default `fit_region_max_depth`), `--threshold p10|mtp|max_spec_sens|none|0-100`.
- Exit codes: 0 ok, 2 bad input, 3 not found, 1 other.
- Reads S3 anonymously (`https://obis-maps.s3.amazonaws.com/sdm/species`); needs internet.

## Single run (image `bmd-bat-sdm-mpaeu:1.0.0`; build it from `src/BAT-SDM_MPAEU` if `docker image ls` lacks it)

```powershell
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --scenario ssp245 --decade dec50 --aoi=-4,51,9,61
```

Polygon AOI: mount it read-only (`-v ${PWD}\aoi:/aoi:ro`, `--aoi /aoi/x.geojson`). Bboxes starting with `-` need `--aoi=...`. Without Docker: `python mpa_sdm_analysis.py ... --output-dir out` after `pip install -r requirements.txt`.

## Batch runs

- One output folder per run, e.g. `out/<taxonid>_<scenario>_<decade|now>`.
- Parallel Docker runs need unique `--name` suffixes.
- Over the protected list: filter `has_mpaeu_sdm == True`, loop `mpaeu_taxonid` (loop example in `src/BAT-eu_protected_marine_lists/README.md`, "How to feed the lists to the SDM tool").
- Afterwards, combine the `summary.csv` files into one table (as `run_all_scenarios.sh` does with `all_scenarios_summary.csv`) and list non-zero exits separately.
- Habitats: the tool handles species only. Habitat products are separate rasters under `s3://obis-maps/sdm/habitat/model=mpaeu/` — see the README of the lists BAT.

## Reporting results

From `summary.json`: `statistics` (mean/median/sd suitability 0–100, `suitable_area_km2`, `suitable_fraction`), `threshold` (label and value), and for future scenarios `change` (`gain/loss/stable_area_km2`, `net_change_km2`, `pct_change`). State the model, mask, threshold, AOI and the scenario period in years (e.g. "SSP2-4.5, 2030–2050"). Always state the data licence from `species.licence` (CC BY-NC 4.0 for the dataset as a whole) and cite the dataset (Principe et al. 2025, doi:10.5281/zenodo.23018410). Remind that `europe` is a rectangle, not the study-area polygon.
