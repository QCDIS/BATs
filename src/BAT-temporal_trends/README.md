# BAT-temporal_trends — temporal trends in marine biodiversity (Python, Docker)

A single-file Python BAT (`temporal_trends_analysis.py`) that **monitors long-term change in marine
biodiversity**: shifts in species composition, community structure and species occurrence or abundance,
per taxonomic group, from a local site up to European scale. It reads occurrence or sampling-event data
from **OBIS**, **GBIF** or a **Darwin Core file you supply** (CSV/TSV, or a DwC-A zip with an occurrence
or event core), so it works with monitoring programmes as well as with aggregated biodiversity
observations.

For an area, a period and optionally a set of taxa, the tool:

1. **Fetches and filters** the records: absences, records not identified to species, records without a year or
   coordinates, and records outside the area or period are removed; duplicates (same species, date,
   coordinates, dataset and count) are dropped. Every drop is counted in `summary.json → filtering`.
2. **Bins time** into blocks of `--bin-years` years and **groups taxa** by a rank (`class` by default). An `ALL`
   group always holds the whole community.
3. Computes **per-bin metrics** for each group: records, sampling events, datasets, observed species,
   **rarefied richness** (Hurlbert's expected number of species in a common number of records), Chao1,
   Shannon H′, Gini-Simpson, Pielou evenness, total abundance (when counts are present) and the group's
   **share of all records** (community structure).
4. Tests each metric for a **monotonic trend** across bins: **Mann-Kendall** (tie-corrected variance,
   continuity correction), **Sen's slope** per year and an OLS slope for comparison.
5. Measures **compositional turnover** between consecutive bins and between the first and last bin:
   Jaccard, Sørensen with **Baselga's turnover / nestedness** partition, and **Bray-Curtis** on
   effort-normalised relative frequencies.
6. Lists species **gained and lost** between the first and last bin, and classifies every species as
   **winner / loser / stable** from Mann-Kendall + Sen's slope on its **reporting rate** (records of the
   species ÷ all records of its group in that bin, an effort-standardised occurrence frequency).
7. Optionally **flags or keeps only EU-protected species** using the list from
   [BAT-LIST-Species_Habitats](../BAT-LIST-Species_Habitats/README.md) (Habitats and Birds Directives,
   OSPAR, Barcelona Convention, HELCOM Red List), bundled in `data/`.
8. Writes tidy CSVs, `summary.json`, `summary.csv` and two quick-look PNGs.

### Accounting for sampling effort

Opportunistic data are dominated by changes in effort, so the tool never compares raw counts alone:

- **Richness** is rarefied to the smallest record count among a group's usable bins (`--effort rarefy`,
  or a fixed `--rarefy-n`).
- **Species trends** use reporting rates (share of the group's records), not record counts.
- **Bray-Curtis** is computed on relative frequencies per bin.
- Bins with fewer than `--min-records-bin` species-level records are marked `sufficient = False` and left
  out of all tests, turnover and gained/lost lists (they stay in `bin_metrics.csv` for inspection).
- `n_events` and `n_datasets` per bin are reported so changes in the monitoring set-up are visible.

Observed richness, Chao1 and Jaccard are still sensitive to effort; read them together with the rarefied
richness and the effort columns.

## Analysis methods

This section summarises the methods as implemented in `temporal_trends_analysis.py` (function names are given so
each step can be checked in the code). Defaults are the values in the script's `SETTINGS` block; every one can be
changed per run (see [Input parameters](#input-parameters)).

### 1. Workflow

![Overview of temporal_trends_analysis.py](temporal_trends_analysis.drawio-3.%20Overview%20(report).png)

[temporal_trends_analysis.drawio](temporal_trends_analysis.drawio) opens in draw.io / diagrams.net and has two tabs. Tab *3. Overview (report)* (shown above) is a simplified version for reports: inputs, the seven analysis steps and their output files. Tab *1. Run flow* (exported as [temporal_trends_analysis.drawio-1. Run flow.png](temporal_trends_analysis.drawio-1.%20Run%20flow.png)) is the full data flow with the function behind every step. In short:

```
OBIS / GBIF / Darwin Core file
   │  normalise_records()   one common record table: species, AphiaID, GBIF key, year, date, lat/lon,
   │                        event, dataset, abundance, kingdom … genus
   ▼
filter_records()            absences, not-species-level, no year, outside period, no coordinates,
   │                        outside AOI, other taxa (local files), duplicates  → counts in summary.json
   ▼
aggregate_records()         counts per (group, time bin, species) + effort per (group, bin)
   │  (or OBIS /checklist → checklist_to_counts() for queries larger than --max-records)
   ▼
analyse()                   ① per-bin metrics  ② trend tests  ③ species reporting rates and status
                            ④ turnover between bins  ⑤ species gained / lost
   ▼
run()                       CSV tables, summary.json / summary.csv, quick-look PNGs
```

### 2. Units of analysis

| Term | Definition in the code |
|---|---|
| **Record** | One presence of one species at a date and place. Absence records are removed; names are reduced to the binomial `Genus species` (`binomial()`), so subspecies are merged and records identified only to genus or higher are dropped. |
| **Time bin** | Consecutive blocks of `--bin-years` years from `--start-year` (`make_bins()`); default 5 years. A shorter last bin is kept and flagged `bin_complete = False`. The bin mid-year (`bin_mid`) is the time axis of all trend tests. |
| **Group** | Species sharing a value at `--group-rank` (default `class`); records without that rank go to `unassigned`. The extra group **`ALL`** pools all species (`add_all_group()`) and gives the whole-community results. |
| **Sampling event** | `dataset + eventID`, or, when `eventID` is missing, `dataset + date + coordinates (4 decimals)`; counted per bin as `n_events`. |
| **Sufficient bin** | A bin with ≥ `--min-records-bin` (default 50) species-level records *in that group*. Only sufficient bins enter trend tests, rarefaction size, turnover and gained/lost lists. |
| **Duplicates** | Records equal in species, date, coordinates, dataset and count (`--dedupe`, default on); the same observation is often published by two networks. |

### 3. Per-bin community metrics (`bin_metrics.csv`)

For one group and bin, let *S* be the number of species, *Nᵢ* the records of species *i*, *N* = Σ *Nᵢ*, and
*pᵢ* the share of species *i* in the weights (records by default, or summed `individualCount` /
`organismQuantity` with `--weight abundance`).

| Metric | Formula | Meaning | Function |
|---|---|---|---|
| `n_records` | *N* | Species-level records: a proxy for sampling effort | `analyse()` |
| `n_species` | *S* | Observed richness (effort-sensitive) | `analyse()` |
| `richness_rarefied` | E[*Sₙ*] = Σᵢ [1 − C(*N* − *Nᵢ*, *n*) / C(*N*, *n*)] | **Hurlbert (1971) rarefaction**: species expected in a random subsample of *n* records. *n* = the smallest record count among the group's sufficient bins (or `--rarefy-n`), so every bin is compared at the same effort (bins with fewer than *n* records get no value). Computed with log-gamma to avoid overflow. | `rarefied_richness()` |
| `chao1` | *S* + *f₁*(*f₁* − 1) / (2(*f₂* + 1)) | **Bias-corrected Chao1**: estimated total richness incl. unseen species; *f₁*, *f₂* = species with exactly 1 and 2 records | `chao1()` |
| `shannon` | *H′* = −Σ *pᵢ* ln *pᵢ* | Diversity (richness and evenness), natural log | `diversity()` |
| `simpson` | 1 − Σ *pᵢ*² | Gini-Simpson: probability that two random records belong to different species | `diversity()` |
| `pielou` | *J* = *H′* / ln *S* | Evenness, 0–1 (undefined for *S* = 1) | `diversity()` |
| `abundance_total` | Σ counts | Total individuals, when counts are present (`abundance_coverage` = share of records with a count) | `analyse()` |
| `share_records` | *N*(group) / *N*(ALL) | **Community structure**: the group's share of all records in the bin | `analyse()` |
| `n_events`, `n_datasets` | distinct values | Effort and monitoring set-up per bin (records modes only) | `aggregate_records()` |

### 4. Trend tests (`trends.csv`)

Each metric of each group is tested across its sufficient bins (at least `--min-bins-trend`, default 4;
`trend_test()`). The series is first rounded to 9 significant digits so floating-point noise cannot create
spurious signs or ties.

- **Mann-Kendall test** (Mann 1945; Kendall 1975; `mann_kendall()`): a non-parametric test for a monotonic trend.
  *S* = Σ over all pairs *i* < *j* of sign(*yⱼ* − *yᵢ*);
  Var(*S*) = [*n*(*n* − 1)(2*n* + 5) − Σ *t*(*t* − 1)(2*t* + 5)] / 18, with *t* the sizes of tied groups;
  *Z* = (*S* − sign(*S*)) / √Var(*S*) (continuity correction); two-sided *p* from the normal distribution;
  Kendall's τ = *S* / [*n*(*n* − 1)/2].
  It needs no normality and is robust to outliers. With 4 bins the smallest possible *p* is ≈ 0.09, so at least
  5–6 bins are needed for a significant result at α = 0.05.
- **Sen's slope** (Theil 1950; Sen 1968; `sens_slope()`): the median of the slopes between all pairs of bins, per
  year (x = bin mid-years); intercept = median(*y* − slope·*x*). Robust magnitude of change.
- **OLS slope and p** (`scipy.stats.linregress`): reported for comparison only.
- **`pct_change_per_decade`** = 100 × 10 × Sen slope / |fitted value in the first bin|.
- **Decision**: `increasing` / `decreasing` if the Mann-Kendall *p* < `--alpha` (default 0.05), else `no trend`;
  `insufficient data` if fewer bins than required. `share_records` is not tested for `ALL` (always 1).

### 5. Species trends: winners, losers and stable species (`species_trends.csv`, `species_by_bin.csv`)

- **Reporting rate** of species *i* in a bin = records of *i* ÷ all species-level records of its group in that
  bin (0 when the species was not recorded in a sufficient bin). Because it is a share, it is not inflated when
  overall sampling effort rises; it measures how often a species is reported relative to its group.
- Species recorded in ≥ `--min-bins-species` (default 3) sufficient bins get a Mann-Kendall test and Sen's slope
  on their reporting rate across all of the group's sufficient bins (which must number ≥ `--min-bins-trend`); status = **winner** (significant increase), **loser** (significant decrease) or
  **stable** (no significant trend). Species in fewer bins are `insufficient data`.
- `sen_slope_per_decade` is in reporting-rate units (multiply by 100 for percentage points per decade, as in
  `species_trends.png`). `summary.json` lists the 10 strongest winners and losers of the `ALL` group.

### 6. Compositional turnover (`turnover.csv`)

For every pair of consecutive sufficient bins, and (with 3 or more sufficient bins) for the first versus the last
sufficient bin (`beta_pair()`),
with *a* = species in both, *b* = only in the first, *c* = only in the second:

| Index | Formula | Meaning |
|---|---|---|
| Jaccard dissimilarity | (*b* + *c*) / (*a* + *b* + *c*) | Share of species not shared (Jaccard 1912) |
| Sørensen dissimilarity, β_sor | (*b* + *c*) / (2*a* + *b* + *c*) | Total presence/absence turnover (Sørensen 1948) |
| β_sim (turnover) | min(*b*, *c*) / (*a* + min(*b*, *c*)) | **Replacement** of species by other species (Baselga 2010) |
| β_sne (nestedness) | β_sor − β_sim | Change from species being **added or lost** without replacement |
| Bray-Curtis | Σ \|*p₁ᵢ* − *p₂ᵢ*\| / Σ (*p₁ᵢ* + *p₂ᵢ*) | Change in **relative frequencies** (Bray & Curtis 1957), computed on per-bin shares of the weights (records or abundance) so it is not driven by effort |

All indices are 0 for identical communities and 1 for communities with nothing in common.

### 7. Species gained and lost (`species_changes.csv`)

Between the first and the last sufficient bin of each group, every species is `gained` (only in the last bin),
`lost` (only in the first) or `persistent` (in both), with its records and reporting rates in both bins. The
counts are the *b* and *c* of the first-last turnover row.

### 8. Protected species

Each species gets a `protection` label from the bundled EU list (`load_protected()`, `protection_of()`), matched
by WoRMS AphiaID (including the MPA Europe taxon id), then GBIF backbone key, then binomial name; the label names
the instruments (e.g. `HD II;IV; OSPAR; HELCOM EN`). With `--protected-only` all metrics, tests and turnover are
computed on the protected species alone.

### 9. Data access modes and their consequences

| Mode | When | What changes |
|---|---|---|
| Records (OBIS, GBIF, local files) | OBIS query ≤ `--max-records` (default 100,000), GBIF ≤ 100,000, any local file | Full record-level cleaning, de-duplication, event and dataset counts, abundances |
| OBIS checklist | OBIS query > `--max-records` (`--obis-mode auto`), or `--obis-mode checklist` | Per-bin species record counts from OBIS `/checklist`; works at any scale, but no de-duplication, no `n_events`/`n_datasets`, no abundance weights |

### 10. How to read the results

- A change in `n_species` with no change in `richness_rarefied` usually reflects **more sampling**, not more
  species.
- A significant trend in `share_records` of a group shows a **shift in community structure** (or in which groups
  are reported).
- A high first-last β_sim means species were **replaced**; a high β_sne with low β_sim means the community
  **gained or lost** species while the rest stayed.
- Winners and losers are **relative** (reporting rates) and screened without multiple-testing correction; check the
  numbers in `species_by_bin.csv` and the caveats below before drawing conclusions.

## Data sources (APIs checked 2026-12-01)

| Source | Access | Notes |
|---|---|---|
| OBIS | `https://api.obis.org/v3/occurrence` (records, paged with `after`) and `/checklist` (species × record counts) | `--taxon` takes WoRMS AphiaIDs or names. **Records mode** downloads the records (≤ `--max-records`, default 100,000); **checklist mode** asks OBIS for per-bin species counts instead, so it works at any spatial scale but has no event/dataset counts, no abundance and no de-duplication. `--obis-mode auto` (default) picks records when the query has ≤ `--max-records` records, otherwise checklist. |
| GBIF | `https://api.gbif.org/v1/occurrence/search` (300 records per page, paged one year at a time) | `--taxon` takes GBIF backbone keys or names (resolved with `/species/match`). Paging is done per year because GBIF answers very slowly at deep offsets (pages past offset ~10,000 of a geometry query took > 90 s on 2026-12-01); every request also has a hard time limit of 6 min with 4 retries. The search API stops at 100,000 records; larger queries fail with exit 2. For more, make a GBIF download (needs an account) and pass it as `--source csv`. GBIF class names follow the GBIF backbone (e.g. Actinopterygii), not WoRMS (Teleostei). |
| Darwin Core file | `--input` CSV/TSV or DwC-A zip, optional `--event-file` | Occurrence tables, event-core archives (occurrence extension joined on `eventID`, missing dates/coordinates inherited from parent events up to 3 levels) and OBIS/GBIF downloads. Columns used (case-insensitive): `scientificName`/`species`, `taxonRank`, `scientificNameID`/`aphiaID`, `eventDate`/`year`, `decimalLatitude`, `decimalLongitude`, `eventID`, `datasetID`/`datasetName`, `individualCount`/`organismQuantity`, `occurrenceStatus`, and the rank columns `kingdom … genus`. |

Species names are reduced to the binomial (`Genus species`); subspecies are merged into their species.

## Input parameters

Every parameter can be given as a CLI flag **or** an environment variable. The CLI flag wins over the
environment variable, and the environment variable wins over the default. Boolean values accept
`true/false/1/0/yes/no/on/off`.

| Name | CLI flag | Environment variable | Type | Default | Allowed values | Description |
|---|---|---|---|---|---|---|
| source | `--source` | `TT_SOURCE` | str | `obis` | `obis`, `gbif`, `csv` | Data source |
| input | `--input` | `TT_INPUT` | path | — | CSV/TSV/DwC-A zip | Local Darwin Core data (**required** for `csv`) |
| event_file | `--event-file` | `TT_EVENT_FILE` | path | — | CSV/TSV | Event table joined on `eventID` (dates/coordinates) |
| aoi | `--aoi` | `TT_AOI` | str | `europe` | `europe` (−41,20,47,89, as BAT-SDM_MPAEU), `global`, bbox `minx,miny,maxx,maxy`, WKT polygon, GeoJSON file | Area of interest (EPSG:4326). Records are filtered exactly to the polygon; the API query uses a simplified, buffered copy when the WKT is long |
| taxon | `--taxon` | `TT_TAXON` | str | all taxa | comma-separated AphiaIDs (obis/csv), GBIF keys (gbif) or scientific names | Taxa to analyse. For `csv`, names also match any rank column |
| start_year | `--start-year` | `TT_START_YEAR` | int | `1990` | 1600–2100 | First year (inclusive) |
| end_year | `--end-year` | `TT_END_YEAR` | int | `2019` | 1600–2100, ≥ start | Last year (inclusive) |
| bin_years | `--bin-years` | `TT_BIN_YEARS` | int | `5` | ≥ 1, period must give ≥ 2 bins | Width of the time bins. A shorter last bin is flagged `bin_complete = False` |
| group_rank | `--group-rank` | `TT_GROUP_RANK` | str | `class` | `none`, `kingdom`, `phylum`, `class`, `order`, `family`, `genus` | Rank defining the taxonomic groups |
| groups | `--groups` | `TT_GROUPS` | str | all | comma-separated group names | Keep only these groups (e.g. `Teleostei,Elasmobranchii`) |
| weight | `--weight` | `TT_WEIGHT` | str | `records` | `records`, `abundance` | Weights for Shannon, Simpson and Bray-Curtis: record counts or summed `individualCount`/`organismQuantity`. Not available in OBIS checklist mode |
| effort | `--effort` | `TT_EFFORT` | str | `rarefy` | `rarefy`, `none` | Rarefy richness to a common number of records |
| rarefy_n | `--rarefy-n` | `TT_RAREFY_N` | int | `0` | ≥ 0 | Records to rarefy to; 0 = smallest record count among the group's sufficient bins |
| min_records_bin | `--min-records-bin` | `TT_MIN_RECORDS_BIN` | int | `50` | ≥ 0 | Minimum species-level records for a bin to be used in tests |
| min_bins_species | `--min-bins-species` | `TT_MIN_BINS_SPECIES` | int | `3` | ≥ 2 | Bins a species must occur in to get a winner/loser test |
| min_bins_trend | `--min-bins-trend` | `TT_MIN_BINS_TREND` | int | `4` | ≥ 3 | Minimum sufficient bins for any trend test. With Mann-Kendall, 4 bins can never reach p < 0.05; use ≥ 5–6 bins for meaningful tests |
| alpha | `--alpha` | `TT_ALPHA` | float | `0.05` | (0, 1) | Significance level |
| dedupe | `--dedupe` | `TT_DEDUPE` | bool | `true` | true/false | Drop duplicate records |
| protected_only | `--protected-only` | `TT_PROTECTED_ONLY` | bool | `false` | true/false | Keep only EU-protected marine species |
| protected_csv | `--protected-csv` | `TT_PROTECTED_CSV` | path | `/app/data/eu_protected_marine_species.csv` (406 species) | path or `none` | List used for the `protection` column; matched on AphiaID (incl. `mpaeu_taxonid`), then GBIF key, then binomial name |
| obis_mode | `--obis-mode` | `TT_OBIS_MODE` | str | `auto` | `auto`, `records`, `checklist` | How OBIS data are fetched (see above) |
| max_records | `--max-records` | `TT_MAX_RECORDS` | int | `100000` | ≥ 0 | Download limit for OBIS records mode and GBIF; never silently truncated |
| obis_url | `--obis-url` | `TT_OBIS_URL` | str | `https://api.obis.org/v3` | URL | OBIS API base |
| gbif_url | `--gbif-url` | `TT_GBIF_URL` | str | `https://api.gbif.org/v1` | URL | GBIF API base |
| write_records | `--write-records` | `TT_WRITE_RECORDS` | bool | `true` | true/false | Write the filtered records to `records.csv` |
| png | `--png` | `TT_PNG` | bool | `true` | true/false | Write the quick-look PNGs |
| output_dir | `--output-dir` | `TT_OUTPUT_DIR` | path | `./output` (`/output` in the image) | writable directory | Output directory (created if missing) |
| log_level | `--log-level` | `TT_LOG_LEVEL` | str | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` | Logging verbosity (logs go to stderr) |

Exit codes: `0` success · `2` invalid input (bad choice, bbox, years, query larger than `max-records`,
missing `--input`) · `3` not found (input/AOI file missing, taxon unknown to OBIS/GBIF, no records left
after filtering, no protected species) · `1` other error (network failure after 4 retries, …).

## Outputs (in `--output-dir`)

| File | Content |
|---|---|
| `records.csv` | Filtered records (records modes): species, AphiaID, GBIF key, year, date, coordinates, event, dataset, abundance, ranks, bin, protection |
| `bin_metrics.csv` | One row per group × bin: `n_records`, `n_species`, `rarefy_n`, `richness_rarefied`, `chao1`, `shannon`, `simpson`, `pielou`, `abundance_total`, `share_records`, `sufficient`, `n_events`, `n_datasets`, `abundance_coverage` (share of records with a count) |
| `trends.csv` | One row per group × metric: `n_bins`, first/last value, `mk_s`, `mk_var`, `mk_z`, `mk_p`, `mk_tau`, `sen_slope_per_year`, `sen_intercept`, `ols_slope_per_year`, `ols_p`, `pct_change_per_decade` (Sen slope × 10 relative to the fitted first-bin value), `trend` (`increasing` / `decreasing` / `no trend` / `insufficient data`) |
| `species_trends.csv` | One row per group × species: records, bins present, first/last bin present, reporting rate in the first and last bin and mean, `mk_tau`, `mk_p`, `sen_slope_per_decade` (reporting-rate units), `status` (`winner` / `loser` / `stable` / `insufficient data`), `protection` |
| `species_by_bin.csv` | Long species × bin table (sufficient bins): records, abundance, reporting rate |
| `turnover.csv` | One row per group × bin pair (`consecutive`, `first_last`): shared / only-first / only-second species, `jaccard`, `sorensen`, `beta_sim_turnover`, `beta_sne_nestedness`, `bray_curtis` |
| `species_changes.csv` | Species present in the first and/or last sufficient bin: `gained`, `lost` or `persistent`, with records and reporting rates |
| `summary.json` | Parameters, sources (API query, totals), licence note, filtering counts, bins, totals, all-groups trends per metric, significant group trends, species status counts, top 10 winners and losers, gained/lost counts, first-last turnover, outputs, runtime |
| `summary.csv` | `summary.json` flattened to one row |
| `timeseries.png` | Records, observed species, rarefied richness and Shannon per bin for the 6 largest groups and `ALL` |
| `species_trends.png` | Sen's slope of the reporting rate for the strongest significant winners and losers (`ALL` group) |

## Build and run

```powershell
cd C:\DockerShare\BATs\src\BAT-temporal_trends
docker build -t bmd-bat-temporal-trends:1.0.0 .
```

```powershell
# OBIS, echinoderms on the Dutch coast, 1990-2019 in 5-year bins
docker run --rm --name bmd-bat-temporal-trends -v ${PWD}\output:/output bmd-bat-temporal-trends:1.0.0 --taxon 1806 --aoi 3,51.5,5,53.5
```

```powershell
# OBIS checklist mode: ray-finned fishes in the North Sea, grouped by order, 1980-2019
docker run --rm --name bmd-bat-temporal-trends -v ${PWD}\output:/output bmd-bat-temporal-trends:1.0.0 --taxon 10194 --aoi=-4,51,9,61 --start-year 1980 --obis-mode checklist --group-rank order
```

```powershell
# your own Darwin Core archive (event core + occurrence extension), mounted read-only
docker run --rm --name bmd-bat-temporal-trends -v ${PWD}\data:/data:ro -v ${PWD}\output:/output bmd-bat-temporal-trends:1.0.0 --source csv --input /data/dwca-monitoring.zip --start-year 2000 --end-year 2023 --bin-years 3 --weight abundance
```

```powershell
# environment-only (Argo / BAT workflow step style): EU-protected marine mammals, European extent
docker run --rm --name bmd-bat-temporal-trends -e TT_TAXON=1837 -e TT_GROUP_RANK=family -e TT_PROTECTED_ONLY=true -v ${PWD}\output:/output bmd-bat-temporal-trends:1.0.0
```

The container is named after the image and `--rm` removes it when the run ends. To run several analyses in
parallel, give each a suffix, e.g. `--name bmd-bat-temporal-trends-echino`. A bbox that starts with a minus
sign works both as `--aoi=-4,51,9,61` and as `--aoi -4,51,9,61`. The container runs as the non-root user
`bat` (uid 1000); on Linux hosts make the output directory writable for that uid.

Running without Docker needs Python ≥ 3.10 and `pip install -r requirements.txt`:
`python temporal_trends_analysis.py --taxon 1806 --aoi 3,51.5,5,53.5 --output-dir out`.

### Tests

```powershell
# offline unit tests (synthetic community with a known winner, loser, gained and lost species; mocked OBIS/GBIF)
docker run --rm --name bmd-bat-temporal-trends --network none --entrypoint python -w /app bmd-bat-temporal-trends:1.0.0 -m pytest -v
```

```powershell
# full validation: build, tests, real OBIS/GBIF/Darwin Core runs, error cases, independent checks (Git Bash)
bash run_validation.sh
```

`tests/validate_outputs.py` re-computes the results without importing the tool: record and species counts with
pandas, Shannon with `scipy.stats.entropy`, rarefied richness by Monte Carlo subsampling, Sen's slope with
`scipy.stats.theilslopes`, the Mann-Kendall direction with `scipy.stats.kendalltau`, OLS with `numpy.polyfit`,
and Jaccard / Bray-Curtis with `scipy.spatial.distance`. Results are in [VALIDATION.md](./VALIDATION.md).

## Files

| File | Purpose |
|---|---|
| `DESCRIPTION.md` | One-page description: overview, status, features, inputs, methods, outputs, planned updates, policy relevance |
| `temporal_trends_analysis.py` | The tool |
| `temporal_trends_analysis.drawio` | Diagram of the tool (draw.io): tab 1 *Run flow* (full data flow with function names), tab 2 *Overview (report)* (simplified, for reports) |
| `temporal_trends_analysis.drawio-1. Run flow.png`, `temporal_trends_analysis.drawio-3. Overview (report).png` | PNG exports of the two tabs |
| `data/eu_protected_marine_species.csv` | Copy of `src/BAT-LIST-Species_Habitats/eu_protected_marine_species.csv` (406 species, with WoRMS, GBIF, OBIS and Catalogue of Life ids; copied 2026-12-01); copy it again after rebuilding that list |
| `Dockerfile`, `requirements.txt`, `.dockerignore` | Image `bmd-bat-temporal-trends:1.0.0` (python:3.12-slim-bookworm, pinned packages) |
| `tests/test_unit.py`, `tests/conftest.py` | Offline unit tests and the synthetic community |
| `tests/make_test_data.py` | Writes the synthetic Darwin Core CSV and event-core DwC-A used by `run_validation.sh` |
| `tests/validate_outputs.py` | Independent output checker |
| `run_validation.sh` | Full validation in Docker |
| `VALIDATION.md` | Validation results |
| `REPORT.md` | Task, plan, design decisions, implementation and the steps as executed |

## Caveats

- **Presence-only data.** Most OBIS/GBIF records are occurrences without effort information. Reporting rates and
  rarefaction reduce, but do not remove, effects of changing methods, taxonomic expertise, data mobilisation and
  spatial coverage within the area. Compare `n_events`, `n_datasets` and the spatial spread of `records.csv` across
  bins before interpreting a trend, and prefer standardised monitoring datasets (`--source csv`) where possible.
- **Composition effects.** Reporting rates are relative: when one species becomes very common, others can show a
  falling rate without declining in absolute terms. Read winners/losers together with the abundance columns when
  counts exist.
- **Few bins.** Mann-Kendall needs ≥ 5 bins to reach p < 0.05 (4 bins: minimum p ≈ 0.09). No correction for
  multiple testing is applied across species; treat individual winners/losers as screening results.
- **Temporal autocorrelation** is not modelled (no pre-whitening); with coarse bins this matters little.
- **OBIS checklist mode** counts records per taxon as OBIS aggregates them (no de-duplication, no event or dataset
  counts, no abundances). Group totals come from species-level records only.
- **Taxonomy** follows the source: WoRMS for OBIS, the GBIF backbone for GBIF, as given for local files. Group names
  therefore differ between sources.
- The GBIF search API is capped at 100,000 records per query.

## Data sources and licence

- OBIS (Ocean Biodiversity Information System), IOC-UNESCO, https://obis.org — data from many datasets under
  CC0, CC-BY or CC-BY-NC.
- GBIF (Global Biodiversity Information Facility), https://www.gbif.org — CC0, CC-BY or CC-BY-NC per dataset.
- The `dataset` column in `records.csv` holds the OBIS dataset id / GBIF dataset key: cite the datasets you use
  (for GBIF, create a derived dataset with a DOI from the dataset keys).
- EU protected species list: see [BAT-LIST-Species_Habitats](../BAT-LIST-Species_Habitats/README.md).
- The tool itself is under the repository's Apache 2.0 licence.

## Citation

When publishing results, cite OBIS and/or GBIF and the underlying datasets (the `dataset` column), the methods
below, and this repository.

## References

**Trend tests**

- Mann, H. B. (1945). Nonparametric tests against trend. *Econometrica*, 13(3), 245–259. https://doi.org/10.2307/1907187
- Kendall, M. G. (1975). *Rank Correlation Methods* (4th ed.). Charles Griffin, London.
- Theil, H. (1950). A rank-invariant method of linear and polynomial regression analysis, I–III. *Proceedings of the
  Koninklijke Nederlandse Akademie van Wetenschappen*, 53, 386–392, 521–525, 1397–1412.
- Sen, P. K. (1968). Estimates of the regression coefficient based on Kendall's tau. *Journal of the American
  Statistical Association*, 63(324), 1379–1389. https://doi.org/10.1080/01621459.1968.10480934
- Hamed, K. H., & Rao, A. R. (1998). A modified Mann-Kendall trend test for autocorrelated data. *Journal of
  Hydrology*, 204(1–4), 182–196. https://doi.org/10.1016/S0022-1694(97)00125-X (not applied; see Caveats)

**Diversity, richness and effort**

- Shannon, C. E. (1948). A mathematical theory of communication. *Bell System Technical Journal*, 27(3), 379–423.
  https://doi.org/10.1002/j.1538-7305.1948.tb01338.x
- Simpson, E. H. (1949). Measurement of diversity. *Nature*, 163, 688. https://doi.org/10.1038/163688a0
- Pielou, E. C. (1966). The measurement of diversity in different types of biological collections. *Journal of
  Theoretical Biology*, 13, 131–144. https://doi.org/10.1016/0022-5193(66)90013-0
- Hurlbert, S. H. (1971). The nonconcept of species diversity: a critique and alternative parameters. *Ecology*,
  52(4), 577–586. https://doi.org/10.2307/1934145
- Chao, A. (1984). Nonparametric estimation of the number of classes in a population. *Scandinavian Journal of
  Statistics*, 11(4), 265–270.
- Chao, A. (1987). Estimating the population size for capture-recapture data with unequal catchability.
  *Biometrics*, 43(4), 783–791. https://doi.org/10.2307/2531532
- Gotelli, N. J., & Colwell, R. K. (2001). Quantifying biodiversity: procedures and pitfalls in the measurement and
  comparison of species richness. *Ecology Letters*, 4(4), 379–391. https://doi.org/10.1046/j.1461-0248.2001.00230.x
- Isaac, N. J. B., van Strien, A. J., August, T. A., de Zeeuw, M. P., & Roy, D. B. (2014). Statistics for citizen
  science: extracting signals of change from noisy ecological data. *Methods in Ecology and Evolution*, 5(10),
  1052–1060. https://doi.org/10.1111/2041-210X.12254

**Compositional turnover**

- Jaccard, P. (1912). The distribution of the flora in the alpine zone. *New Phytologist*, 11(2), 37–50.
  https://doi.org/10.1111/j.1469-8137.1912.tb05611.x
- Sørensen, T. (1948). A method of establishing groups of equal amplitude in plant sociology based on similarity of
  species content. *Kongelige Danske Videnskabernes Selskab, Biologiske Skrifter*, 5(4), 1–34.
- Bray, J. R., & Curtis, J. T. (1957). An ordination of the upland forest communities of southern Wisconsin.
  *Ecological Monographs*, 27(4), 325–349. https://doi.org/10.2307/1942268
- Baselga, A. (2010). Partitioning the turnover and nestedness components of beta diversity. *Global Ecology and
  Biogeography*, 19(1), 134–143. https://doi.org/10.1111/j.1466-8238.2009.00490.x

**Biodiversity time series**

- Magurran, A. E., Baillie, S. R., Buckland, S. T., Dick, J. McP., Elston, D. A., Scott, E. M., Smith, R. I.,
  Somerfield, P. J., & Watt, A. D. (2010). Long-term datasets in biodiversity research and monitoring: assessing
  change in ecological communities through time. *Trends in Ecology & Evolution*, 25(10), 574–582.
  https://doi.org/10.1016/j.tree.2010.06.016
- Dornelas, M., Gotelli, N. J., McGill, B., Shimadzu, H., Moyes, F., Sievers, C., & Magurran, A. E. (2014).
  Assemblage time series reveal biodiversity change but not systematic loss. *Science*, 344(6181), 296–299.
  https://doi.org/10.1126/science.1248484
- Dornelas, M., Antão, L. H., Moyes, F., Bates, A. E., Magurran, A. E., et al. (2018). BioTIME: A database of
  biodiversity time series for the Anthropocene. *Global Ecology and Biogeography*, 27(7), 760–786.
  https://doi.org/10.1111/geb.12729

**Data standards and sources**

- Wieczorek, J., Bloom, D., Guralnick, R., Blum, S., Döring, M., Giovanni, R., Robertson, T., & Vieglais, D. (2012).
  Darwin Core: an evolving community-developed biodiversity data standard. *PLoS ONE*, 7(1), e29715.
  https://doi.org/10.1371/journal.pone.0029715
- OBIS. Ocean Biodiversity Information System. Intergovernmental Oceanographic Commission of UNESCO.
  https://obis.org — API v3: https://api.obis.org
- GBIF.org. GBIF Home Page. https://www.gbif.org — API v1: https://techdocs.gbif.org/en/openapi/
- WoRMS Editorial Board. World Register of Marine Species. https://www.marinespecies.org
- EU protected species: Council Directive 92/43/EEC (Habitats Directive); Directive 2009/147/EC (Birds Directive);
  OSPAR Agreement 2008-06; Barcelona Convention SPA/BD Protocol Annex II; HELCOM Red List (2024) — see
  [BAT-LIST-Species_Habitats](../BAT-LIST-Species_Habitats/README.md).

**Software**

- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: fundamental algorithms for scientific
  computing in Python. *Nature Methods*, 17, 261–272. https://doi.org/10.1038/s41592-019-0686-2
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature*, 585,
  357–362. https://doi.org/10.1038/s41586-020-2649-2
- The pandas development team. pandas. https://doi.org/10.5281/zenodo.3509134
- Hunter, J. D. (2007). Matplotlib: a 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95.
  https://doi.org/10.1109/MCSE.2007.55
