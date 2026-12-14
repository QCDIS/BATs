# BAT-temporal_trends: temporal trends in marine biodiversity

**Image** `bmd-bat-temporal-trends:1.0.0` · **Language** Python 3.12, Docker · **Licence** Apache 2.0 ·
Details: [README](README.md) · [REPORT](REPORT.md) · [VALIDATION](VALIDATION.md)

## Overview

This tool tracks long-term change in marine biodiversity for any area and period. For each taxonomic group and for
the whole community, it shows changes in species composition, community structure and species occurrence or
abundance. It works from a local site up to European scale, and its data can come from OBIS, GBIF or a monitoring
dataset supplied by the user in Darwin Core format.

## Current status

- **Version 1.0.0, validated** (2026-12-01, fix on 2026-12-09):
  - 36 offline unit tests pass;
  - 6 real runs (CSV, DwC-A, OBIS records, OBIS checklist, GBIF, environment variables only) and 7 error cases give
    the expected exit codes;
  - an independent checker that recomputes the results without the tool passes 122 of 122 checks.
- **Run over all 476 EU marine areas of interest** (OBIS, 1990–2024): 474 completed, 2 had no data
  ([aoi_runs](../../aoi_runs/README.md)).
- **Chained into [BAT-Policy](../BAT-Policy/README.md)**: its area briefs show observed trends and protected
  winners and losers next to the modelled future change. The BAT-Policy Argo workflow includes this tool, but that
  workflow has not yet been run on a BMD cluster.

## Features

- Three data sources, all mapped to one record table: OBIS, GBIF, or the user's own Darwin Core files.
- Areas can be Europe, the whole globe, a bounding box, a WKT polygon or a GeoJSON file.
- OBIS checklist mode handles queries of millions of records, such as 4 M fish records in the North Sea.
- Sampling effort is taken into account, so that more sampling does not look like more species.
- Optional flags for EU-protected species, or analysis of only those species.
- Every parameter is a CLI flag or a `TT_*` environment variable; documented exit codes; machine-readable
  `summary.json`.

## User inputs

| Input | Default |
|---|---|
| Data source: OBIS, GBIF or a CSV/TSV/DwC-A file (optionally with an event table) | OBIS |
| Area of interest | Europe |
| Taxa: WoRMS AphiaIDs, GBIF keys or scientific names | all taxa |
| Period and width of the time bins | 1990–2019, 5-year bins |
| Rank that defines the groups, and which groups to keep | class, all groups |
| Diversity weights (records or abundance); effort correction (rarefaction or none) | records, rarefaction |
| Minimum records per bin, minimum bins per trend test, significance level | 50 records, 4 bins, α = 0.05 |
| Protected species only | no |

## Methods

1. **Clean the records.** Remove absences, records not identified to species, records outside the period or area,
   records without coordinates, and duplicates. Every removal is counted.
2. **Group and bin.** Assign records to time bins and taxonomic groups. An extra group, `ALL`, holds the whole
   community.
3. **Compute metrics per bin:**
   - records, sampling events and datasets;
   - observed species and **rarefied richness** (Hurlbert);
   - **Chao1**, **Shannon**, **Gini-Simpson** and **Pielou evenness**;
   - total abundance;
   - each group's share of all records (community structure).

   Bins with too few records are flagged and left out of the tests.
4. **Test for trends.** Apply the **Mann-Kendall** test and **Sen's slope** to each metric, with an OLS slope for
   comparison.
5. **Measure turnover.** Between consecutive bins, and between the first and last bin, compute Jaccard, Sørensen
   split into **turnover and nestedness** (Baselga), and **Bray-Curtis**.
6. **Classify species.** List species gained and lost, and classify each species as a **winner, loser or stable**
   from the trend in its reporting rate (its share of its group's records).

## Outputs

- **Tables:**
  - `bin_metrics.csv`: metrics per group and time bin;
  - `trends.csv`: trend tests;
  - `species_trends.csv` and `species_by_bin.csv`: species status and reporting rates;
  - `turnover.csv`: compositional turnover;
  - `species_changes.csv`: species gained and lost;
  - `records.csv`: the filtered records.
- **Summaries:** `summary.json` and `summary.csv` with the run parameters, data sources, filtering counts, headline
  trends, the 10 strongest winners and losers, and the first-to-last turnover.
- **Plots:** `timeseries.png` and `species_trends.png`.

## Planned future updates

- A modified Mann-Kendall test that allows for autocorrelation (Hamed & Rao), and a multiple-testing correction for
  species trends.
- Coverage-based rarefaction (Chao & Jost) as an alternative to rarefying to a fixed number of records.
- Spatial stratification within the area (for example grid cells), to separate shifts in where sampling happens from
  real change.
- The GBIF download API for queries over the 100,000-record limit of the search API.
- A stand-alone Argo manifest and RO-Crate for BMD and NaaVRE workflows.

## Policy relevance

- **MSFD** (2008/56/EC; Decision (EU) 2017/848): status and trends of species groups under Descriptor 1, Art. 8
  assessments and Art. 11 monitoring.
- **Habitats and Birds Directives**: observed change in listed species, which can support Art. 17 reporting on
  species' future prospects.
- **Regional assessments**: OSPAR Quality Status Report and HELCOM HOLAS.
- **Natura 2000 and the Common Fisheries Policy**: following the effect of site measures, such as the Dogger Bank
  bottom-gear ban.

**Limitations.** Most of the data are presence-only records. Rarefaction and reporting rates reduce the effect of
changing sampling effort but do not remove it. Treat the results as screening evidence of change, not as stock or
population assessments.
