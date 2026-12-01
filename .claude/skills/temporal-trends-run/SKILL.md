---
name: temporal-trends-run
description: Run the temporal trends BAT (src/BAT-temporal_trends, temporal_trends_analysis.py) on OBIS, GBIF or Darwin Core data - effort-standardised richness, Shannon/Simpson, Mann-Kendall/Sen trends, turnover (Jaccard, Baselga, Bray-Curtis), species gained/lost and winners/losers, optionally only EU-protected species. Use for questions like "has fish diversity in the North Sea changed since 1990", "which protected species are declining here", or analysing a monitoring dataset over time.
---

# Run the temporal trends BAT

Full reference: `src/BAT-temporal_trends/README.md` (parameters, outputs, caveats, references); design notes in `REPORT.md`; results in `VALIDATION.md`.

## Choose the data source

| Situation | Settings |
|---|---|
| Marine taxa, small to medium area | `--source obis` (default), `--taxon` = WoRMS AphiaIDs or names. `--obis-mode auto` downloads records when there are ≤ `--max-records` (100,000) |
| Large area / many records | `--obis-mode checklist`: per-bin species counts at any scale, but no events, datasets, abundance or de-duplication |
| GBIF | `--source gbif`, `--taxon` = GBIF backbone keys or names. The search API is capped at 100,000 records (exit 2 above that), so use a GBIF download + `--source csv`. Paging is slow, and class names follow the GBIF backbone |
| Monitoring programme / own data | `--source csv --input file.csv\|dwca.zip` (+ `--event-file`), mounted read-only. Prefer this for real trend claims |

Ids for protected species: `aphiaid`/`obis_taxon_id` (OBIS) or `gbif_taxon_key` (GBIF) from the protected list (`protected-lists` skill). `--protected-only true` keeps only the 406 listed species, using the copy bundled in `data/`.

## Run (image `bmd-bat-temporal-trends:1.0.0`; build in `src/BAT-temporal_trends` if missing)

```powershell
docker run --rm --name bmd-bat-temporal-trends -v ${PWD}\output:/output bmd-bat-temporal-trends:1.0.0 --taxon 1806 --aoi 3,51.5,5,53.5 --start-year 1990 --end-year 2019 --bin-years 5
```

- Every parameter also works as a `TT_*` environment variable (env-only runs for Argo).
- AOI: `europe` (default, same extent as the SDM BAT), `global`, a bbox, WKT or a GeoJSON file. Bboxes starting with `-` need `--aoi=...`.
- Exit codes: 0 ok, 1 network/other, 2 invalid input or query too large, 3 not found (unknown taxon, no records left, no protected species).
- Use unique `--name` suffixes for parallel runs.

## Getting meaningful trends

- Mann-Kendall needs **≥ 5 sufficient bins** to reach p < 0.05; 4 bins can never reach it. Choose `--bin-years` and the period accordingly (e.g. 1990–2019 in 5-year bins gives 6 bins).
- Bins with fewer than `--min-records-bin` (50) species-level records are excluded from tests. Check `sufficient` in `bin_metrics.csv`.
- Read `n_events`, `n_datasets` and `share_records` across bins before believing a trend. Changes in effort or data mobilisation often explain it.

## Reporting results

From `summary.json`, `trends.csv` and `species_trends.csv`, report:

- the filtering counts, the bins used, and the significant group trends with Sen's slope and `pct_change_per_decade`;
- the first-to-last turnover, split into turnover and nestedness;
- the gained and lost species, and the top winners and losers (flagging protected ones).

State that these are presence-only occurrence data, so trends reflect sampling as well as biodiversity. Winners and losers are screening results with no multiple-testing correction. Cite OBIS/GBIF and the datasets in the `dataset` column of `records.csv`.
