# Validation record

**Date:** 2026-12-01 (final run finished 07:02 UTC)
**Host:** Windows 11, Docker Desktop 28.5.1, Git Bash
**Image:** `bmd-bat-temporal-trends:1.0.0` (750 MB)
**Test inputs:** a synthetic community with known answers (Darwin Core CSV and event-core DwC-A), live OBIS (records
and checklist modes) and live GBIF queries.
**Result: all checks passed.** Build exit 0; pytest 35 passed (offline, `--network none`; 36 after fix 4 below, 2026-12-09); 6 real runs exit 0;
7 error cases exit with the expected codes; `tests/validate_outputs.py`: 122 PASS, 0 FAIL ("ALL PASS");
no leftover containers.

Every `docker run` uses `--rm --name bmd-bat-temporal-trends`. All commands are in `run_validation.sh` (run as
`bash run_validation.sh`). Its full output is in `validation_runs/commands_and_results.txt`; per-run logs and outputs
are in `validation_runs/` (not in Git). OBIS and GBIF are live databases, so record counts of the real runs will drift
as data are added.

## Runs

| Run | Source / mode | Query | Exit | Time | Records | Species | Groups |
|---|---|---|---|---|---|---|---|
| `csv_synthetic` | CSV | synthetic, 2000–2017, 3-year bins, AOI 0,50,10,56 | 0 | 4 s | 760 | 6 | 2 classes |
| `dwca_synthetic` | DwC-A (event core) | same records as an archive | 0 | 4 s | 760 | 6 | 2 classes |
| `obis_echinodermata` | OBIS records | Echinodermata (AphiaID 1806), Dutch coast 3,51.5,5,53.5, 1990–2019, 5-year bins | 0 | 15 s | 23,813 | 20 | 4 classes |
| `gbif_echinodermata` | GBIF | Echinodermata (key 50), same box, 2000–2019, 4-year bins | 0 | 36 s | 24,791 | 26 | 3 classes |
| `obis_fish_checklist` | OBIS checklist | Actinopteri (10194), North Sea −4,51,9,61, 1980–2019, by order | 0 | 9 s | 4,066,604 | 276 | 36 orders |
| `env_only_mammals_protected` | OBIS checklist (auto), env vars only | Mammalia (1837), European extent, 1990–2019, by family, `TT_PROTECTED_ONLY=true` | 0 | 7 s | 1,063,040 | 46 | 11 families |

## Synthetic community (known answers)

Designed: *Mullus surmuletus* rises, *Gadus morhua* and *Raja clavata* fall, *Sardina pilchardus* appears only in the
last bin, *Raja clavata* is absent from the last bin, *Clupea harengus* and *Scyliorhinus canicula* are constant;
5 noise rows must be removed.

| Check | CSV | DwC-A |
|---|---|---|
| Filtered out | 1 absence, 1 genus-level, 1 out of period, 1 no coordinates, 1 out of area | identical |
| Records / species | 760 / 6 | 760 / 6 |
| Records per bin (ALL) | 140, 130, 125, 120, 115, 130 (= design) | identical |
| Winners | *Mullus surmuletus* | identical |
| Losers | *Gadus morhua*, *Raja clavata* | identical |
| Stable | *Clupea harengus*, *Scyliorhinus canicula* | identical |
| Gained / lost (first vs last bin) | *Sardina pilchardus* / *Raja clavata*; 4 persistent | identical |
| First–last turnover (ALL) | shared 4, only-first 1, only-last 1; Jaccard 0.333, Sørensen 0.200, βsim 0.200, βsne 0, Bray-Curtis 0.530 | identical |
| Rarefied richness (n = 115) | 4.99987, then 5 in every bin; no trend (p = 0.24) | identical |
| Protected species (bundled list) | 2 | 2 |

## Real data

**Echinodermata, Dutch coast — OBIS vs GBIF.** The two sources agree that there is no trend in diversity:

| | OBIS 1990–2019 | GBIF 2000–2019 |
|---|---|---|
| Raw records → species-level, deduplicated | 32,300 → 23,813 (3,695 not species level, 4,792 duplicates) | 28,249 → 24,791 (2,592 not species level, 866 duplicates) |
| Datasets / events | 37 / 15,071 | 39 / 14,873 |
| Records per bin (ALL) | 1,921 · 1,772 · 3,132 · 5,362 · 6,510 · 5,116 | 2,246 · 5,295 · 5,713 · 6,453 · 5,084 |
| Rarefied richness per bin | 15.8 · 11.0 · 13.3 · 11.1 · 11.4 · 12.3 (n = 1,772) | 14.0 · 13.2 · 11.4 · 15.2 · 13.3 (n = 2,246) |
| Trend, rarefied richness | no trend (p = 1.0) | no trend (p = 1.0) |
| Trend, Shannon | no trend (p = 0.71) | no trend (p = 0.81) |
| First–last Jaccard / Bray-Curtis | 0.389 / 0.376 | 0.333 / 0.232 |
| Winners / losers | *Ophiura ophiura* / *Echinocardium cordatum*, *Acrocnida brachiata* | none (5 bins, no species significant) |
| Significant group trends | Ophiuroidea total abundance increasing | none |
| Protected species | *Amphipholis squamata* (HELCOM VU), stable | same |

The record count rises roughly threefold between the first and last bins in both sources, while rarefied richness is
flat: an example of why the tool tests rarefied rather than observed richness.

**Ray-finned fishes, North Sea 1980–2019 (OBIS checklist mode, 8 bins).** Rarefied richness at n = 209,621 rises from
135.0 to 171.0 (Mann-Kendall p = 0.009, Sen +1.31 species per year); observed richness 135 → 188 (p = 0.009);
Shannon no trend (p = 0.063). Species: 53 winners, 12 losers, 112 stable, 99 with too few bins; 71 gained and 18 lost
between 1980–84 and 2015–19 (first–last Jaccard 0.432, βsim 0.133, βsne 0.142, Bray-Curtis 0.578). Strongest
winners: *Ammodytes marinus*, *Callionymus lyra*, *Buglossidium luteum*; strongest losers: *Melanogrammus
aeglefinus*, *Clupea harengus*, *Merlangius merlangus*. 24 species are EU-protected (e.g. *Alosa fallax*, HD II/V,
loser; *Anarhichas lupus*, HELCOM EN, loser). 46 group × metric trends are significant across the 36 orders. These are
changes in OBIS reporting rates, not stock assessments.

**EU-protected marine mammals, European extent 1990–2019 (environment variables only).** 46 species, all flagged as
protected. Observed richness increases (34 → 43, p = 0.013); rarefied richness does not (p = 0.13). 6 winners
(including *Physeter macrocephalus*, *Lutra lutra*, *Balaenoptera musculus*), no losers; 9 species gained, none lost
(βsim = 0: the change is purely nestedness, i.e. species added, none replaced).

## Error handling

| Case | Command | Exit | Message |
|---|---|---|---|
| missing input file | `--source csv --input /data/nope.csv` | 3 | `not found: input file not found: /data/nope.csv` |
| csv without input | `--source csv` | 2 | `source=csv needs --input (or TT_INPUT)` |
| bad bbox | `--aoi 10,50,5,60` | 2 | `bbox must satisfy minx<maxx and miny<maxy` |
| reversed years | `--start-year 2010 --end-year 2000` | 2 | `start-year 2010 is after end-year 2000` |
| unknown taxon | `--taxon "Notarealus speciesus"` | 3 | `taxon 'Notarealus speciesus' not found in OBIS` |
| GBIF query too large | `--source gbif --taxon 50 --aoi -4,51,9,61 --max-records 1000` | 2 | `GBIF query matches 293409 records > limit 1000 …` |
| bad env value | `-e TT_BIN_YEARS=abc` | 2 | `bad value for TT_BIN_YEARS='abc'` |

## Independent checks (`tests/validate_outputs.py`, 122 PASS)

For each of the 6 runs, without importing the tool:

- all listed outputs exist; `summary.json` has no NaN/inf;
- records runs: `records.csv` row count and species count equal `summary.json`; all records inside the period and AOI;
- per group × bin: records, species, Shannon (`scipy.stats.entropy`), Gini-Simpson and Chao1 recomputed from
  `records.csv` (or `species_by_bin.csv` in checklist runs) match; rarefied richness matches Monte Carlo subsampling
  (1,000 draws) within 0.15 species or 2 % for 12 group-bins per run;
- reporting rates sum to 1 in every group-bin (18 / 18 / 24 / 20 / 187 / 47);
- Sen's slope (`scipy.stats.theilslopes`), OLS slope (`numpy.polyfit`), Mann-Kendall direction (`kendalltau`) and
  the trend label agree for 27 / 27 / 36 / 36 / 180 / 54 group × metric tests;
- Jaccard and Bray-Curtis (`scipy.spatial.distance`) agree for 18 / 18 / 24 / 20 / 184 / 45 bin pairs;
- species gained / lost equal the set differences between first and last bin in every group, and the summary counts
  match `species_changes.csv`.

## Problems found during validation and fixed

1. The synthetic DwC-A had a raw tab in `meta.xml`, which XML turns into a space → generator fixed and `read_dwca`
   made tolerant.
2. GBIF pages past offset ~10,000 arrived as a slow trickle (> 90 s per page, repeatable with `curl`), so the run
   hung → GBIF is paged one year at a time and every request has a hard deadline. The GBIF run went from hanging to
   36 s.
3. Floating-point noise in rarefied richness created spurious Mann-Kendall signs → values rounded to 9 significant
   digits before testing (regression test added).
4. 2026-12-09, found by the all-AOI batch (`aoi_runs/runner/run_trends.sh`): an AOI where no bin reaches
   `--min-records-bin` (e.g. Natura 2000 site FR9402021, 26 OBIS records 1990–2024) crashed with `KeyError: 'trend'`
   (exit 1). The empty trends table had no columns, and the summary's winners/losers `nlargest` then failed on the
   empty species table → `trends.csv` always has its columns (`TREND_COLUMNS`), winners/losers use a stable sort.
   Such runs now exit 0 with "insufficient data" everywhere (the quick-look plot is skipped with a warning).
   Regression test `test_no_sufficient_bin` added; image rebuilt, pytest **36 passed** (`--network none`). The fixed
   image gives identical `summary.json`, `trends.csv`, `species_trends.csv`, `turnover.csv` and `bin_metrics.csv`
   for an AOI with sufficient bins (DE1123491, live OBIS), so earlier results are unchanged.
