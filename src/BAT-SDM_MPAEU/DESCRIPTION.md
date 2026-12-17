# BAT-SDM_MPAEU: marine species distribution and habitat suitability

## Overview

BAT-SDM_MPAEU is a Biodiversity Analysis Tool (BAT) of the BMD project. It answers where a marine species finds
suitable habitat today and how that will change under future climate, for any area from a single marine protected
area to the whole of Europe. It builds on the species distribution models that OBIS (IOC-UNESCO) produced for 12,039
marine species in the MPA Europe project. Users can analyse these published models directly, or refit a species'
model with the same modelling code when newer occurrence data matter.

## Current status

As of December 2026 the tool is at version 1.0.0 and runs in two Docker images, a Python image for analysis and an
R image for refitting models. It has been validated against the real MPA Europe data. Its statistics agree with an
independent re-read of the source maps, and the offline test suite passes (49 tests, with 2 skipped because they need
the network). It has also been used at scale: 585,431 runs over all 468 bundled areas, every species and all 11
climate layers completed successfully. Its outputs already feed the area briefs of BAT-Policy, and the full record is
in [VALIDATION.md](VALIDATION.md).

## Features

The tool reads only the part of each continental map that covers the area being analysed, so a run takes seconds.
The area can be a bounding box or any polygon file, and 468 ready-made areas are included. These cover the MPA
Europe study area and the Marine Strategy Framework Directive (MSFD) regions and subregions. They also cover the four
regional sea convention areas, the ICES ecoregions and IHO sea areas, the national exclusive economic zones, and 356
marine Natura 2000 sites. The tool handles the present day and five climate scenarios (SSP1-2.6 to SSP5-8.5) for
2030–2050 and 2080–2100, and a companion script runs all eleven layers at once. All published model types are
supported, including the ensembles of small models used for rare species. An R script refits a species' model with
today's OBIS and GBIF records and produces files that the analysis reads like the published ones. A bundled species
list shows which models exist for each species and flags the 333 species protected under EU or regional legislation.

## User inputs

Every input can be given as a command-line option or as an environment variable, with the option taking precedence,
so the tool works both by hand and as an automated workflow step. The only required input is the species, given by
its WoRMS AphiaID. Users may also choose the model, the climate scenario and period, and the area of interest. They
can also set the mask that limits the analysis to the region the model was fitted for, and the suitability threshold,
either a published one or a custom value. Refitting a model also takes the extent, the source of occurrence records,
the algorithms and whether to tune, reuse or update the published model settings.

## Methods

The tool reads habitat suitability on a 0–100 scale from the published global maps at 0.05° resolution. It keeps the
cells inside the chosen mask whose centre lies in the area of interest. It then computes the mean, median and spread
of suitability and the area of habitat above the threshold, calculating each cell's area exactly on the Earth's
ellipsoid. For a future scenario, the projection is compared cell by cell with the present-day map of the same
model. This shows where habitat is gained, lost or stays suitable, and gives the percentage change in suitable area.
The R refit follows the MPA Europe pipeline. It cleans and thins the occurrence records, takes environmental
conditions from the Bio-ORACLE v3 layers and cross-validates on spatial blocks. It then selects models by their
scores and computes the same thresholds as the published models. Refitted on the pipeline's own records, it
reproduces the published maps closely, with correlations of 0.91 to 0.97.

## Outputs

Each run writes map layers clipped to the area of interest as cloud-optimised GeoTIFFs. These are habitat
suitability, a suitable/unsuitable map and, for future scenarios, a map of habitat lost, kept and gained, together
with a quick-look image. Two summary files, `summary.json` and `summary.csv`, record the settings, the species and
its data licence, the source files, the statistics and the change figures, so that every result can be traced and
reproduced. The multi-scenario script adds a combined table and chart, and refitted models are written in the layout
of the published archive.

## Planned future updates

The next steps improve accuracy, coverage and integration. The precise outline of the MPA Europe study area will
become the default European area, replacing its bounding rectangle. The random forest and XGBoost models will be
tested against the live archive. National protected areas outside Natura 2000 will be added to the bundled areas.
Multi-scenario runs will be made faster, and a lighter image will serve users who only need bounding boxes. Finally,
BAT-Policy will be able to use the rare-species models, the R code will gain offline tests, and a workflow manifest
will let the tool run as a step in BMD workflows.

## Policy relevance

The tool turns a continental model archive into area-specific, reproducible evidence for European marine policy.
Projected habitat change supports the "future prospects" parameter of Habitats Directive Article 17 reporting, and
each marine Natura 2000 site can be assessed for the species it protects. Because the bundled areas follow official
boundaries, results can be reported per MSFD region and subregion for Descriptor 1 (biodiversity) and per regional
sea convention area. The maps of where habitat persists also feed climate-refugia layers for planning the
protected-area network and the 30x30 target. BAT-Policy already builds such layers, Article 17 support tables and
site briefs from this tool's runs (see
[docs/DOCS-policy_eu_marine_biodiversity.md](../../docs/DOCS-policy_eu_marine_biodiversity.md)). The results describe
modelled habitat suitability, not observed presence or an official assessment. The data are the MPA Europe species
range maps (Principe et al. 2026, doi:10.5281/zenodo.23018410), licensed CC BY-NC 4.0, and CC BY 4.0 for many
species.
