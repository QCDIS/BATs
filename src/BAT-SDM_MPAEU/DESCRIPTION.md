# BAT-SDM_MPAEU: marine species distribution and habitat suitability

## Overview

BAT-SDM_MPAEU is a Biodiversity Analysis Tool (BAT) of the BMD project. It answers the question "where is suitable
habitat for a marine species today, and how does it change under future climate?" for any area from a single marine
protected area to the whole of Europe. It builds on the **MPA Europe** species distribution models (SDMs) produced by
OBIS (IOC-UNESCO) for 12,039 marine species. It can analyse the published models directly, or refit a species' model
with current data.

## Current status (December 2026)

- **Version 1.0.0**, running in Docker: a Python image for analysis (`Dockerfile.py`) and an R image for model fitting
  (`Dockerfile.r`).
- **Validated** against the real MPA Europe bucket. The output checks pass; statistics match an independent re-read
  and GDAL. The offline test suite passes (49 passed, 2 skipped). See [VALIDATION.md](VALIDATION.md).
- **Used at scale.** It ran over all 468 bundled areas, every species and all 11 climate layers (585,431 runs, all
  successful). It also feeds BAT-Policy's area briefs.

## Features

- **Fast reads.** It downloads only the part of each map that covers the area of interest, so a run takes seconds.
- **Areas of interest.** A bounding box, any polygon file, or one of **468 bundled areas**: the MPA Europe study
  area, MSFD regions and subregions, regional-sea convention areas, ICES ecoregions, IHO seas, EEZs and 356 marine
  Natura 2000 sites.
- **Climate scenarios.** Present day (2000–2020) and five CMIP6 SSPs (SSP1-2.6 to SSP5-8.5) for 2030–2050 and
  2080–2100. One script runs all 11 layers at once.
- **Models.** Ensemble, MaxEnt, random forest, XGBoost, and ensembles of small models (ESM) for rare species.
- **Refitting.** `mpa_sdm_analysis.R` refits one species with today's OBIS/GBIF records using the upstream `obissdm`
  package. It writes files that the Python analysis reads unchanged.
- **Species list.** A list of every species with published models, showing which models it has and whether it is
  EU-protected (333 species).

## User inputs

Every input is a command-line flag or an `MPA_*` environment variable (the flag wins), so the tool runs the same way
on a laptop or in a workflow engine:

- species (WoRMS AphiaID, required);
- model;
- climate scenario and period;
- area of interest;
- mask (the area the model applies to);
- suitability threshold (P10, MTP, MaxSSS, a number, or none);
- output options and directory.

The R refit adds the extent, occurrence source, algorithms, scenarios and fitting mode (tune, pretrained or
finetune).

## Methods

- **Reading.** Habitat suitability (0–100) is read from the published cloud-optimised GeoTIFFs on the 0.05° grid.
- **Cell selection.** The selected mask is applied, and cells whose centre falls inside the polygon are kept.
- **Statistics.** Mean, median, SD, and the suitable area above the threshold. Areas are exact cell areas on the
  WGS84 ellipsoid.
- **Change.** For future scenarios, the projection is compared with the present-day layer using the same threshold.
  The result is gain, loss and stable area, and % change.
- **Refit.** The R refit follows the MPA Europe pipeline:
  - quality-controlled and thinned occurrences;
  - Bio-ORACLE v3 environmental layers;
  - spatial-block cross-validation;
  - CBI-based model selection;
  - P10, MTP and MaxSSS thresholds.

  Refitted on the pipeline's own points, it reproduces the published maps closely (correlation 0.91–0.97).

## Outputs

- **Maps.** Clipped suitability, binary suitable/unsuitable, and change (loss / stable / gain) maps as
  cloud-optimised GeoTIFFs, plus a quick-look PNG.
- **Summaries.** `summary.json` and `summary.csv` with the parameters, species, licence, source files, statistics and
  change figures.
- **Multi-scenario.** The all-scenarios script adds a combined table and a chart.
- **Refit.** The R refit writes prediction, threshold, mask, metric and log files in the MPA Europe layout.

## Planned future updates

- Make `europe` mean the irregular study-area polygon instead of the rectangle.
- Test the random forest and XGBoost models against the bucket.
- Add national MPAs outside Natura 2000 to the bundled areas.
- Read the present-day layer once per multi-scenario run.
- A slimmer image for bounding-box-only use.
- Let BAT-Policy use ESM models for rare species.
- Offline tests for the R helpers.
- An Argo workflow manifest for BMD workflows.

## Policy relevance

The tool turns a continental model archive into area-specific, reproducible evidence for EU marine policy:

- **Habitats Directive Article 17.** Projected habitat change supports the "future prospects" parameter for
  protected species.
- **Natura 2000 management.** Each marine site can be assessed for the species it protects.
- **MSFD Descriptor 1 (biodiversity).** Results can be reported per MSFD region or subregion.
- **Regional sea conventions.** Results can be reported per OSPAR, HELCOM, Barcelona or Bucharest area.
- **Network planning.** The per-cell gain, loss and stable maps feed climate-refugia layers for MPA network and
  30x30 planning.

BAT-Policy builds those layers, the Art. 17 support tables and its area briefs from this BAT's runs. See
[docs/DOCS-policy_eu_marine_biodiversity.md](../../docs/DOCS-policy_eu_marine_biodiversity.md).

Results describe modelled habitat suitability, not observed presence or official assessments. Data: MPA Europe
species range maps (Principe et al. 2025, doi:10.5281/zenodo.23018410), CC BY-NC 4.0 (CC BY 4.0 for many species).
Details are in [README.md](README.md) and [REPORT.md](REPORT.md).
