# BAT-temporal_trends: temporal trends in marine biodiversity

**Image** `bmd-bat-temporal-trends:1.0.0` · **Language** Python 3.12, Docker · **Licence** Apache 2.0 ·
Details: [README](README.md) · [REPORT](REPORT.md) · [VALIDATION](VALIDATION.md)

## Overview

BAT-temporal_trends tracks long-term change in marine biodiversity. For any area and period, it shows how species
composition, community structure and species occurrence or abundance have changed, both for each taxonomic group
and for the community as a whole. It works at any scale, from a single site to all of Europe. Its data come from
OBIS, GBIF or a monitoring dataset supplied in Darwin Core format.

## Current status

Version 1.0.0 was validated on 1 December 2026 and corrected on 9 December 2026. All 36 offline tests pass. Six real
runs covering every data source completed. An independent checker that recomputes the results without the tool's
code passed all 122 of its checks. The tool has since been run with OBIS data for 1990–2024 over all 476 EU marine
areas of interest: 474 runs completed and 2 areas had no data. It also feeds [BAT-Policy](../BAT-Policy/README.md),
whose area briefs set observed trends next to modelled future change. That chain is part of an Argo workflow that
has not yet been run on a BMD cluster.

## Features

All data sources are converted to one record table, so the analysis is the same whatever the source. The area can
be Europe, the globe, a bounding box, a WKT polygon or a GeoJSON file. For very large OBIS queries, such as the
4 million fish records for the North Sea, the tool downloads species counts per period instead of single records.
Results are corrected for sampling effort throughout, so that more sampling is not mistaken for more species.
EU-protected species can be flagged, or the analysis can be limited to them. Every parameter can be set as a
command-line option or an environment variable. Documented exit codes and a machine-readable `summary.json` let the
tool run in automated workflows.

## User inputs

The user chooses the data source (OBIS by default, GBIF, or a local Darwin Core file), the area of interest (Europe
by default) and, optionally, the taxa, given as WoRMS AphiaIDs, GBIF keys or scientific names. The default period is
1990–2019 in five-year bins, with species grouped by class. Diversity is weighted by records or by abundance.
Richness is rarefied to a common sample size unless the user switches this off. A bin needs 50 records to be used,
a trend test needs four usable bins and significance is judged at α = 0.05; all three can be changed.

## Methods

The tool first cleans the records. It removes absences, records not identified to species, records outside the
period or area, records without coordinates and duplicates, counting each removal. It then assigns records to time
bins and taxonomic groups, plus an `ALL` group for the whole community. For each group and bin it computes the
numbers of records, sampling events and datasets; observed richness and richness rarefied to a common number of
records (Hurlbert); the Chao1 estimate; Shannon and Gini-Simpson diversity; Pielou's evenness; total abundance; and
the group's share of all records, which describes community structure. Bins with too few records are excluded from
the tests. Each metric is tested for a monotonic trend with the Mann-Kendall test and Sen's slope. Turnover between
bins is measured with the Jaccard index, Sørensen split into turnover and nestedness (Baselga), and Bray-Curtis.
Finally, the tool lists species gained and lost. It classifies each species as a winner, loser or stable from the
trend in its reporting rate, its share of its group's records.

## Outputs

Each run writes tidy tables with the metrics per group and bin (`bin_metrics.csv`), the trend tests (`trends.csv`),
the status and reporting rates of each species (`species_trends.csv`, `species_by_bin.csv`), turnover
(`turnover.csv`), species gained and lost (`species_changes.csv`) and the filtered records (`records.csv`). A summary
in `summary.json` and `summary.csv` gives the parameters, data sources, filtering counts, headline trends and the
ten strongest winners and losers. Two figures, `timeseries.png` and `species_trends.png`, show the main results at a
glance.

## Planned future updates

A modified Mann-Kendall test (Hamed and Rao) will allow for autocorrelation between bins, and a multiple-testing
correction will make species results more robust. Coverage-based rarefaction (Chao and Jost) will be offered as an
alternative to a fixed sample size. Splitting the area into grid cells will separate real change from shifts in
where sampling takes place. The GBIF download service will lift the 100,000-record limit of GBIF searches. A
stand-alone Argo manifest and RO-Crate will let the tool run directly in BMD and NaaVRE workflows.

## Policy relevance

The tool gives evidence on the status and trends of species groups. The Marine Strategy Framework Directive
(2008/56/EC; Decision (EU) 2017/848) needs this evidence for Descriptor 1 (biodiversity), in its Article 8
assessments and Article 11 monitoring. Observed change in species listed under the Habitats and Birds Directives can
support Article 17 reporting. The results can also feed the OSPAR Quality Status Report and HELCOM HOLAS, and help
follow measures in Natura 2000 sites and under the Common Fisheries Policy, such as the Dogger Bank bottom-gear ban.
Because most data are presence-only records, changes in sampling effort are reduced but not removed. The results are
screening evidence of change, not stock or population assessments.
