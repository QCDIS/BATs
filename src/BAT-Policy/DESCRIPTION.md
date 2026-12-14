# BAT-Policy: marine BAT outputs for policy makers

## Overview

BAT-Policy turns the outputs of the BMD marine Biodiversity Analysis Tools (BATs) into products for marine managers
and reporting teams. For an area of interest such as a Natura 2000 site, it produces indicators, a one-page area
brief, support tables for Habitats Directive Art. 17 and the Marine Strategy Framework Directive (MSFD), GIS layers
and a comparison dashboard. It does not re-run any BAT. It reads their results and joins them on WoRMS AphiaID for
species and on EUNIS codes for habitats. All outputs are supporting information, not official assessments.

## Current status

Version 1.0.0 is available as the Docker image `bmd-bat-policy:1.0.0` under the Apache 2.0 licence. It was validated
on 1 December 2026 ([VALIDATION.md](VALIDATION.md)) on two pilot sites, Doggersbank (NL2008001) and the Gulf of Lion
canyons (ESZZ16001), and on two North Sea comparison sites. All 9,660 species distribution model (SDM) runs succeeded.
The unit tests and all 78 independent output checks passed. The Argo workflow passes linting but has not yet run on
the BMD cluster. The eDNA example uses synthetic data, and policy users have not yet reviewed the briefs.

## Features

Each area receives a brief written for non-specialists. It opens with plain-language caveats, then gives key numbers
and maps. It names the ten protected taxa most exposed to climate change and the candidate protected habitat types,
and it adds eDNA and trend sections when those data are available. Every protected taxon is given a "future
prospects" reading and a confidence label. When several areas are reported together, the tool compares them as a
network and shows what each area adds. All parameters can be set as command-line flags or environment variables, so
the tool runs as an Argo or NaaVRE workflow step. A manifest records the version and settings behind every result,
and a single script rebuilds the whole pilot.

## User inputs

The user names the areas, either as Natura 2000 sitecodes or as a prepared library. The helper `fetch_aois.py` builds
this library from the official site boundaries. For each site it adds a reference region, used for the share of
regional habitat, and a surrounding context box, used for the seabed comparison. The user may restrict the analysis to
species listed under particular instruments, choose how many climate scenarios to run, and select the scenarios to
map. The tool then reads the outputs of the species distribution and habitat diversity BATs, and optionally of the
eDNA and temporal-trends BATs.

## Methods

For every EU-protected taxon with an MPA Europe model, the tool measures the suitable habitat in the area today. It
then measures how that habitat changes under five climate scenarios for 2030–2050 and 2080–2100. Stacking the maps of
all taxa shows protected-species richness. Counting the taxa whose habitat stays suitable shows climate refugia.

The future-prospects reading is *poor* when the worst scenario loses at least half of the habitat and *inadequate*
for a loss of 30–50 %. It is *uncertain* when the scenarios disagree, and otherwise *good* or *slight decline*.
Confidence depends on the model type, the number of records the model was fitted on, and whether the scenarios agree.

Seabed habitat classes from EUSeaMap are matched to the protected habitat lists and translated into MSFD broad habitat
types. The heterogeneity of a site is compared with that of its surroundings. Each eDNA detection is checked against
the modelled habitat at its sample points. Observed trends identify protected taxa that are increasing or declining.
The detailed rules are in [README.md](README.md#rules).

## Outputs

For each area the tool writes the brief together with an indicator table, a species table, the Art. 17 and MSFD
support tables, habitat tables and a record of the protected taxa that the models cannot assess. It also writes maps of
species richness and climate refugia, both as GeoTIFF layers for GIS and as images for reports. Across all areas it writes a comparison table, a static dashboard that links every brief, and a run manifest. All
tables are plain CSV or JSON, so they can be read by reporting systems and spreadsheets.

## Planned future updates

The roadmap in [PLAN-BATs_for_policy.md](PLAN-BATs_for_policy.md) and [REPORT.md](REPORT.md) starts with a review of
the briefs and indicators by three to five policy users. They range from an Art. 17 reporting team to an MPA manager
and a maritime spatial planner. The workflow will then be run on the BMD cluster and offered in NaaVRE.

The tool will be scaled up from the pilot sites to all marine Natura 2000 sites and MSFD sub-regions, with official
boundaries as reference regions. The model runs over the full area library in `aoi_runs/` already provide the inputs
for this. Users will also be able to request results for areas they draw themselves.

Further work will replace the synthetic eDNA example with a real survey and add the MPA Europe habitat products, such
as seagrass and kelp. It will also link the OSPAR and HELCOM habitat lists to EUNIS and add basemaps to the maps.

## Policy relevance

The outputs answer three questions that EU marine policy asks repeatedly. Where are the protected features? How much
of their habitat does an area hold? How may that habitat change with the climate? The full analysis, with sources, is
in the [EU policy report](../../docs/DOCS-policy_eu_marine_biodiversity.md).

The closest match is the Nature Restoration Regulation (EU) 2024/1991. Its Art. 14(2) asks restoration plans to take
projected climate change into account, and draft national plans were due on 1 September 2026. The tool also supports
the "future prospects" parameter of Habitats Directive Art. 17 reporting and the MSFD criteria on species distribution
and habitat. It helps with gap analysis for the target to protect 30 % of EU seas, of which 13.8 % is protected today.
It also provides evidence for fisheries measures in protected sites, such as the 2025 Dogger Bank bottom-trawling ban,
which covers the pilot site.

The tool cannot yet assess habitat condition, human pressures or bycatch. The model layers carry a non-commercial
licence (CC BY-NC), which limits their use as official open data.
