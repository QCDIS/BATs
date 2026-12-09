# Temporal trends in marine biodiversity: task plan, implementation and detailed steps

This document records **what was asked**, **how it was planned**, **how it was implemented** and **each step that
was actually carried out** to build `BAT-temporal_trends` (2026-12-01). For parameters, outputs and references, see
[README.md](./README.md). For the check results, see [VALIDATION.md](./VALIDATION.md).

---

## 1. Task

Build a new Biodiversity Analysis Tool (BAT) for **temporal trends in marine biodiversity** (BMD WP5, item 2 of the
marine BATs in `BMD-Slack.md`):

> Monitor and evaluate long-term changes in marine biodiversity, including shifts in species composition, community
> structure, and species abundance across different taxonomic groups, drawing on monitoring programmes and
> biodiversity observations from local to European scales.

Requirements given with the task:

- Follow the repository's BAT conventions (project skill `new-bat`): one Python file, every parameter as CLI flag and
  environment variable, exit codes 0/1/2/3, Dockerfile, offline tests, `run_validation.sh`, `VALIDATION.md`, README.
- Data from OBIS, GBIF, EMODnet Biology or Darwin Core occurrence / sampling-event datasets supplied by the user.
- Filter by area, period and taxonomic group; time-binned metrics per group; trend tests; compositional turnover;
  species gained / lost and winners / losers; account for sampling effort; tidy CSVs, `summary.json` and plots.
- Optionally restrict trends to protected species using `src/BAT-LIST-Species_Habitats`.
- Build and validate in Docker and record real results; commit on the session branch (no push, no PR).

## 2. Plan

| # | Step | Output |
|---|---|---|
| 1 | Read the conventions (`new-bat` skill) and the existing BATs; look for upstream temporal-trend code in `src/BIO-*` / `src/Example-*` | Design that matches `BAT-SDM_MPAEU` (default template) |
| 2 | Check the real data access: OBIS v3 `/occurrence` paging and `/checklist`, GBIF `/occurrence/search`; record counts for candidate test areas | Data-access design, test queries |
| 3 | Write `temporal_trends_analysis.py`: ingest → normalise → filter → aggregate → metrics → trend tests → turnover → species changes → outputs | The tool |
| 4 | Dockerfile, pinned `requirements.txt`, `.dockerignore`, bundled protected-species list | Image `bmd-bat-temporal-trends:1.0.0` |
| 5 | Offline unit tests on a synthetic community with known answers, mocked APIs; an independent output checker; `run_validation.sh` | `tests/`, `run_validation.sh` |
| 6 | Build and validate in Docker; fix what the runs reveal; write `VALIDATION.md` from the actual output | `VALIDATION.md` |
| 7 | README (parameters, outputs, caveats, references), root README row and layout entry, this report; commit | Docs, commit |

## 3. Design decisions

### 3.1 Data access

- **No upstream code to port.** `src/BIO-*` and `src/Example-*` contain SDM code only; a search for Mann-Kendall,
  "temporal" and time-series code found nothing relevant. The tool is written from scratch.
- **One internal schema.** Every source is mapped to the same record table (`species, aphiaid, gbif_key, year,
  event_date, lat, lon, event_id, dataset, abundance, kingdom … genus`), and every analysis runs on an aggregated
  `group × bin × species` count table. That table can also come straight from OBIS's `/checklist` endpoint.
- **OBIS records vs checklist mode.** Records mode downloads records (paged with `after`, 5,000 per page) and allows
  de-duplication, event and dataset counts and abundances. It does not scale to European queries (e.g. 1.6 M
  ray-finned fish records in the North Sea, 1990–2019). Checklist mode asks OBIS for the species list with record
  counts **per time bin** (one call per bin), which works at any scale. `--obis-mode auto` picks records mode when the
  query total is ≤ `--max-records` (default 100,000), otherwise checklist mode.
- **GBIF** via the search API, capped at 100,000 records (`offset + limit`). Larger queries fail with exit 2 and a
  message pointing to GBIF downloads (`--source csv`), so results are never silently truncated.
- **Darwin Core files**: plain CSV/TSV occurrence tables, an optional event table joined on `eventID` (fields inherited
  from parent events), and DwC-A zips read via `meta.xml` (occurrence core, or event core + occurrence extension).
- **EMODnet Biology** is not called directly. Its data are in OBIS, and EMODnet downloads are Darwin Core files that
  work with `--source csv`.

### 3.2 Analysis

- **Groups and bins.** Groups are a taxonomic rank (`class` by default); an `ALL` group always holds the whole
  community. Bins are `--bin-years` wide from `--start-year`; a shorter last bin is flagged.
- **Effort.** Presence-only data are dominated by effort, so: rarefied richness (Hurlbert's formula, common `n` =
  smallest record count among a group's usable bins); species trends on **reporting rates** (records of the species ÷
  records of its group in the bin); Bray-Curtis on relative frequencies; bins below `--min-records-bin` excluded from
  every test; event and dataset counts reported per bin.
- **Metrics per bin:** records, events, datasets, observed and rarefied richness, Chao1 (bias-corrected), Shannon,
  Gini-Simpson, Pielou, total abundance, share of all records (community structure).
- **Trend test:** Mann-Kendall with tie-corrected variance and continuity correction, Sen's slope per year, OLS slope
  and p for comparison, percentage change per decade. Values are rounded to 9 significant digits before the test so
  floating-point noise cannot create a trend.
- **Turnover:** Jaccard, Sørensen with Baselga's turnover (βsim) / nestedness (βsne) partition, Bray-Curtis; for
  consecutive bins and first vs last bin.
- **Species:** gained / lost / persistent between the first and last usable bin; winner / loser / stable from
  Mann-Kendall + Sen's slope on the reporting rate (species in ≥ `--min-bins-species` bins).
- **Protected species:** the list from `BAT-LIST-Species_Habitats` is copied into `data/` (the Docker build
  context cannot reach a sibling folder). Matching order: AphiaID (including `mpaeu_taxonid`), GBIF key, binomial.
  Every species gets a `protection` label (e.g. `HD IV; OSPAR`); `--protected-only` keeps only listed species.

### 3.3 Conventions kept from BAT-SDM_MPAEU

`PARAMS` table driving argparse and `TT_*` environment variables (CLI > env > default), choice checks for
env-provided values, the `--aoi=-4,…` minus-sign fix, `InputError`/`NotFoundError` → exit 2/3, logs to stderr,
`summary.json` + flat `summary.csv`, `python:3.12-slim-bookworm`, non-root user `bat` (uid 1000), `ENTRYPOINT` = the
script, container name `bmd-bat-temporal-trends`, and a validator that recomputes results without importing the tool.

## 4. Implementation

| File | Content |
|---|---|
| `temporal_trends_analysis.py` | The tool (about 1,380 lines). Sections: parameters; AOI (bbox, WKT, GeoJSON with shapely); time bins; HTTP with retries and a hard per-request deadline; record normalisation; local Darwin Core input (CSV, event join, DwC-A); OBIS (records, checklist); GBIF; protected species; statistics (rarefaction, Chao1, diversity, Mann-Kendall, Sen, beta diversity); `analyse()` on the aggregated table; plots; `run()` and `main()` |
| `data/eu_protected_marine_species.csv` | Copy of the 406-species list |
| `Dockerfile`, `requirements.txt`, `.dockerignore`, `pytest.ini` | numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, matplotlib 3.10.3, shapely 2.1.1, pytest 8.4.1; image 750 MB |
| `tests/conftest.py` | Synthetic community: 6 species in 2 classes, six 3-year bins 2000–2017, with a designed winner (*Mullus surmuletus*), losers (*Gadus morhua*, *Raja clavata*), a species gained (*Sardina pilchardus*) and one lost (*Raja clavata*), stable species, and 5 noise rows (absence, genus-level, out of period, out of area, no coordinates) |
| `tests/test_unit.py` | 36 offline tests: parameters and env vars, AOIs, bins, rarefaction against full enumeration, Chao1/Shannon/Simpson, Mann-Kendall against hand-computed values (with ties), Sen's slope, Baselga partition, name parsing, normalisation, event joins, DwC-A, end-to-end runs (CSV, protected-only, group filter, abundance weights, taxon filter), mocked OBIS records and checklist modes, mocked GBIF, exit codes, bundled protected list, float-noise robustness, AOIs without any sufficient bin, and the independent validator on synthetic output |
| `tests/make_test_data.py` | Writes the synthetic community as a Darwin Core CSV and as an event-core DwC-A |
| `tests/validate_outputs.py` | Independent checker: pandas crosstabs, `scipy.stats.entropy`, Monte Carlo rarefaction, `scipy.stats.theilslopes`, `kendalltau`, `numpy.polyfit`, `scipy.spatial.distance.jaccard/braycurtis`, set differences |
| `run_validation.sh` | Build → offline pytest → test data → 6 real runs (CSV, DwC-A, OBIS records, GBIF, OBIS checklist, env-only) → 7 error cases → key results → independent validation |

Outputs per run: `records.csv`, `bin_metrics.csv`, `trends.csv`, `species_trends.csv`, `species_by_bin.csv`,
`turnover.csv`, `species_changes.csv`, `summary.json`, `summary.csv`, `timeseries.png`, `species_trends.png`.

## 5. Detailed steps as executed

### Step 1: Context

Read the `new-bat` skill, `BAT-SDM_MPAEU` (tool, Dockerfile, tests, `run_validation.sh`, README, VALIDATION),
the protected-species CSV header and the root README. Searched `src/BIO-*` and `src/Example-*` for temporal-trend code:
none. The local Python on the host is broken (NumPy 2 with NumPy-1 builds of pandas/matplotlib), so all
development and testing was done in Docker.

### Step 2: Data access checks (2026-12-01)

- OBIS `/occurrence` returns `total`, supports `fields`, `after` paging and `absence=false`. Totals for 1990–2019:
  North Sea bbox: Actinopteri 1.58 M, Arthropoda 0.51 M, Mollusca 0.44 M; Dutch coast (3–5°E, 51.5–53.5°N):
  Echinodermata 32,300, Arthropoda 142,644, Actinopteri 310,731.
- OBIS `/checklist` with `startdate`/`enddate` returns taxa of every rank with `records`; only `taxonRank = Species`
  is used.
- GBIF `/occurrence/search`: Echinodermata (key 50), Dutch coast, 2000–2019: 28,249 records.

### Step 3: Tool, Docker image, tests

Wrote the tool, Dockerfile and tests as in section 4. First test runs found:

1. A wrong expected value in my own Sen's slope test (the median of 6 pairwise slopes was 17.5, not 2); fixed the test.
2. The `ALL` group lost the `protection` column when it was summed over groups; fixed in `add_all_group`.
3. The synthetic design with four 5-year bins could never be significant (minimum Mann-Kendall p ≈ 0.09 for n = 4).
   Changed it to six 3-year bins and documented the limit in the README.
4. The validator first compared against `%.6g`-rounded CSV values; CSVs are now written with `%.10g`.

A first real OBIS run (Echinodermata, Dutch coast) gave 23,813 records, 20 species, 6 bins, and plots were checked
visually.

### Step 4: Validation runs and fixes

1. **DwC-A generator bug.** The first validation run failed on `dwca_synthetic` (exit 3, all records "not species
   level"). The generator had put a raw tab in `fieldsTerminatedBy`; XML normalises a tab in an attribute to a space,
   so the file was split on spaces. Fixed the generator (escaped `\t`) and made `read_dwca` fall back to tab when the
   attribute decodes to a space but the file header contains tabs.
2. **GBIF hang.** The GBIF run stopped after 9,000 records and never ended. Probing the API with `curl` showed that,
   for this geometry query, pages past offset ~10,000 arrive as a slow trickle (≈ 360 KB in 90 s, even with
   `limit=100`), repeatably, so the per-socket timeout never fired. Fixes: GBIF is now paged **one year at a time**
   (offsets stay small; the 28,249 records then took 34–79 s across runs), and every HTTP request has a hard total deadline of
   3 × timeout before it is retried. The GBIF mock in the unit tests was updated to filter by year.
3. **Float noise in trends.** The synthetic rarefied richness is 5 in five bins, but some of those came out as
   4.99999999… or 5.00000000…1, which gave Mann-Kendall signs that are not in the data (p = 0.41). Trend tests now round
   to 9 significant digits; a regression test was added and the validator uses the same rounding. After the fix,
   p = 0.24: the first bin's value of 4.99987 is real, not noise (the winner, with 5 of 140 records, can be missed in a
   115-record subsample), so it still counts as one lower value.
4. `share_records` is always 1 for `ALL`; its trend test is skipped for that group.

The final `bash run_validation.sh` results are in [VALIDATION.md](./VALIDATION.md).

### Step 5: Documentation and commit

README with parameter table, outputs, build and run commands, caveats, data sources and licences and a full reference
list; root README row and layout entry; this report; commit on branch `claude/bat-temporal-trends-6906d4`.

## 6. Results summary

See [VALIDATION.md](./VALIDATION.md) for all numbers. In short:

- The synthetic community is recovered exactly from both the CSV and the DwC-A input: *Mullus surmuletus* winner,
  *Gadus morhua* and *Raja clavata* losers, *Sardina pilchardus* gained, *Raja clavata* lost, the 5 noise rows dropped.
- OBIS and GBIF give consistent pictures for echinoderms on the Dutch coast: no trend in rarefied richness or
  Shannon, 20 vs 26 species, first–last Jaccard 0.39 vs 0.33.
- North Sea ray-finned fishes 1980–2019 (OBIS checklist, 4.07 M records, 276 species): rarefied richness increases
  (Sen ≈ +1.3 species per year at the common sample size, p = 0.009); winners include *Ammodytes marinus*,
  *Callionymus lyra*, *Buglossidium luteum*; losers include *Melanogrammus aeglefinus*, *Clupea harengus*,
  *Merlangius merlangus*. These are changes in OBIS reporting rates, not stock assessments (see README caveats).
- The independent validator passed every check on all six runs.

## 7. Open points and possible follow-ups

- Modified Mann-Kendall for autocorrelation (Hamed & Rao 1998) and a multiple-testing correction for species trends.
- Coverage-based rarefaction (Chao & Jost 2012) as an alternative to fixed-size rarefaction.
- Spatial stratification within the AOI (e.g. grid cells), so that shifts in where sampling happens are separated
  from change.
- GBIF downloads API (needs credentials) for queries over 100,000 records.
- An Argo manifest (`argo-manifest` skill) for BMD workflows.

References for the follow-ups (all other references are in the README):
Hamed, K. H., & Rao, A. R. (1998). *Journal of Hydrology*, 204, 182–196. https://doi.org/10.1016/S0022-1694(97)00125-X ·
Chao, A., & Jost, L. (2012). Coverage-based rarefaction and extrapolation: standardizing samples by completeness rather
than size. *Ecology*, 93(12), 2533–2547. https://doi.org/10.1890/11-1952.1

## 8. Reproduce

```powershell
cd C:\DockerShare\BATs\src\BAT-temporal_trends
docker build -t bmd-bat-temporal-trends:1.0.0 .
```

```powershell
docker run --rm --name bmd-bat-temporal-trends --network none --entrypoint python -w /app bmd-bat-temporal-trends:1.0.0 -m pytest -v
```

```powershell
bash run_validation.sh
```
