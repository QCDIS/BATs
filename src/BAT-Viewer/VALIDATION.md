# BAT-Viewer validation (version 0.2.0)

**Result: 153/153 independent checks passed, 38/38 BAT-Viewer unit tests, 21 BAT-Policy tests passed (4 skipped),
6/6 error cases gave the expected exit code. The briefs and the UI (three dashboards, three brief PDFs, site picker)
rendered without network, and the offline sample reproduced its online result tables.**

The prototype validation (0.1.0, 2026-12-15) is in Git history; this file covers version 0.2.0 (PLAN.md Phases 1–7).

## The run

| | |
|---|---|
| Date | 2026-12-16, 15:11–16:41 UTC, with two targeted re-runs (see below) |
| Host | Windows 11 Pro, Docker Desktop 28.5.1 (Git Bash) |
| Command | `bash run_validation.sh`. Full log: `validation_runs/commands_and_results.txt` |
| Images | `bmd-bat-viewer:0.2.0` 634 MB (python:3.12-slim-bookworm); `bmd-bat-viewer-ui:0.2.0` 6.98 GB (rocker/geospatial:4.5.1, Quarto 1.7.32, Typst 0.13.0); `bmd-bat-policy:1.0.0` 531 MB. All rebuilt during the run. |
| Credentials | none (`.env` with empty values), so only the GBIF search API was used |
| Services | OBIS, GBIF, WoRMS, EMODnet Seabed Habitats (EUSeaMap 2025, map library, Art. 17, habitat-specific and OSPAR layers), EMODnet Human Activities, UBA WRRL. **Every EEA data service returned HTTP 503 on this day** (see "Not covered"). |

### Re-runs, all in the log

1. **ES0000518, WoRMS error.** The first full run stopped at ES0000518: WoRMS returned HTTP 500 on all six retries
   for one taxon's distribution (AphiaID 127246). Such a failure is now a warning, with the species' NIS status
   "unknown" and no caching, and a unit test covers it. The fix changes nothing when WoRMS answers, so the DE1123491
   and NL2008001 runs of the full run stand.
2. **ES0000518, display layer.** The re-run then stopped while writing ES0000518's habitat display layer: rounding a
   simplified polygon raised "unable to assign free hole to a shell". Rounding now repairs the geometry first. This is
   display only; areas are computed before. A unit test covers it.

Both times, the second re-run repeated the image build, unit tests, ES0000518, the briefs for all three sites, the UI
and the checks; all passed.

3. **Survey-map agreement.** Afterwards, the agreement rule was corrected to also match EUSeaMap classes finer than a
   coarse survey code. An offline re-run of NL2008001 from its saved sources gave identical tables (only
   `summary.csv`'s run time differs). The final image was rebuilt and its 38 tests passed.

## Test sites (2000–2025)

| Site | Type | Area | MSFD | Run time |
|---|---|---|---|---|
| **DE1123491** Flensburger Förde | coastal, western Baltic, SPA | 123.2 km² | Baltic Sea (IHO: Kattegat) | 1,098 s |
| **NL2008001** Doggersbank | offshore North Sea, SCI | 4,739.2 km² | NE Atlantic / Greater North Sea | 1,816 s |
| **ES0000518** Espacio marino del sur de Mallorca y Cabrera | Mediterranean, *Posidonia* | 400.4 km² | Mediterranean / Western Mediterranean | 64 s (WoRMS answers cached from the first attempt) |
| DE1123491, offline sample | bundled saved inputs incl. `extras.json` | | | 2020–2024, 9.6 s |

GBIF rate limits (HTTP 429) and WoRMS HTTP 500 errors were frequent during the run, which explains the long run times.

## Results

### Core

| | DE1123491 | NL2008001 | ES0000518 |
|---|---|---|---|
| OBIS / GBIF records matched | 25,036 / 54,786 | 50,035 / 58,860 | 6,216 / 11,511 |
| Records kept / marine species | 10,503 / 224 | 27,232 / 774 | 5,639 / 439 |
| EUNIS classes / mapped share | 9 / 90.5 % | 9 / 99.8 % | 11 / 99.2 % |
| Species with a European Red List category / threatened (CR, EN, VU) | 92 / 10 | 104 / 12 | 150 / 8 |
| Characteristic species: class or parent (recorded) | 2 (0) | 4 (0) | 75 (19) |
| Characteristic species of sub-types (recorded) | 103 (28) | 16 (4) | 1 (0) |
| Survey habitat maps | none | 3 maps, 100 % of the site; 0 % agreement with EUSeaMap (survey: mixed/mud sediment; EUSeaMap: sand) | none |

### `hd_bd` (MS26)

| | DE1123491 | NL2008001 | ES0000518 |
|---|---|---|---|
| Listed species / recorded in the last 6 years | 52 / 38 | 43 / 21 | 51 / 20 |
| SDF species: reported and recorded / reported, not recorded / recorded, not reported | 9 / 12 / 26 | 2 / 1 / 9 | 9 / 5 / 11 |
| Annex I from EMODnet maps (main source, decision E) | 1110 5.4, 1140 0.9, 1150 0.8, 1160 98.8, 1170 26.1 km² | no map | no map |
| Annex I from the crosswalk only (max) | 1130 50.4, 1650 36.7 km² | 1110 2,561.8, 1130 198.3, 1150 161.9, 1160 2,575.5 km² | 1110 326.7, 1120 1.3, 1130 131.3, 1150 113.4, 1160 355.7, 1170 18.5 km² |
| Art. 17 habitat status, site's country (examples) | 1110 MBAL U1-, 1140 MBAL U1- | 1110 MATL U1+ (NL) | 1110 MMED U1+, 1120 MMED U1= |

### `ias` (MS24) and `msfd` / `wfd` (MS25)

| | DE1123491 | NL2008001 | ES0000518 |
|---|---|---|---|
| Union-list species | *Alopochen aegyptiaca* | none | none |
| NIS alien in region / alien elsewhere | 6 / 25 | 21 / 73 | 4 / 31 |
| NIS first recorded in the last cycle (2024–2029) | 1 | 0 | 0 |
| MSFD species groups with species / broad habitat types | 4 / 9 | 5 / 9 | 5 / 9 |
| Human activities in the site | dredge spoil 7, dredging 4, munition dumps 2 (23.1 % of the site) | aggregate extraction 1 (3.1 %), pipelines 7, platforms 5 | munition dumps 2 (32.4 %) |
| WFD water bodies (ecological / chemical status) | 4 coastal: poor ×3, moderate ×1 / not good ×4 (UBA) | pending (EEA) | pending (EEA) |

### `nrl` and `gbf` (MS27)

| | DE1123491 | NL2008001 | ES0000518 |
|---|---|---|---|
| NRR seagrass beds: EUNIS / possible / mapped (km²) | 0 / 53.8 / 33.1 | 0 / 161.9 / 0 | 1.3 / 114.7 / 1.4 |
| NRR soft sediments (EUNIS, km²) | 111.4 | 4,731.4 | 377.4 |
| Annex III species recorded | *Salmo trutta* (sea trout, last 2019) | *Cetorhinus maximus* (basking shark, 2020) | none |
| Site share of the national EEZ / of the national marine Natura 2000 network | 0.22 % / 0.48 % | 7.37 % / 29.92 % | 0.04 % / 0.27 % |
| National marine Natura 2000 network as share of the EEZ | DE 44.96 % | NL 24.63 % | ES 14.84 % |

The offline sample (2020–2024) has no Annex III record, because the sea trout record of DE1123491 is from 2019.

### Offline reproduction

- The sample run (`--network none`, `--sources-dir /app/data/sample/DE1123491` including `extras.json`) reproduced
  the online run's tables: 3,823 records, 107 species, 9 classes.
- During development, every result table of an offline re-run with all service URLs pointing to a closed port was
  identical to the online run, except the run time in `summary.csv`.

### Briefs and UI

| Output | DE1123491 | NL2008001 | ES0000518 |
|---|---|---|---|
| `brief.json`: MS24 / MS25 / MS26 / MS27 status | done / done / done / done | done / done / done / done | done / done / done / done |
| `<SITE>_dashboard.html` | rendered, PDF embedded | rendered | rendered |
| `site_picker.html` | 356 sites, the three rendered sites first | | |

### Independent checks (`tests/validate_outputs.py --online`, 153/153)

Per run, the checker:

- recomputes the site area and the mapped habitat area in another projection, as a plain polygon union;
- checks that the shares add up to 100 %;
- recounts the species, records and first and last years from `occurrences.csv`;
- checks that records lie within the period and the site, and the uncertainty rule for habitat links;
- checks that listed species and NIS are in the inventory, and that the cleaning log adds up;
- checks that the dashboard KPIs equal the summary;
- re-queries the OBIS and GBIF counts, which were unchanged.

New in 0.2.0, the checker also:

- confirms that the MSFD D1 groups add up to the inventory, the D2 cycles to the NIS in region, and the D6 broad
  habitat area to the mapped area;
- confirms that every NRR, Annex I-map, pressure, WFD and survey area lies between 0 and the site area, and that
  the "possible" NRR area is at least the EUNIS area;
- recomputes the GBF site share of the EEZ;
- checks that the SDF statuses are consistent with the inventory;
- checks that all four brief sections have results;
- checks the 10 dashboard tabs, the embedded PDF and that the pages are self-contained.

### Error cases (6/6)

| Case | Expected | Got |
|---|---|---|
| no `--site` | 2 | 2 |
| start year after end year | 2 | 2 |
| unknown module `foo` | 2 | 2 |
| `VIEWER_START_YEAR=abc` | 2 | 2 |
| `--sources-dir /nonexistent` | 3 | 3 |
| NL1000001 Wadden Sea, GBIF without credentials (13 million records) | 2 | 2 |

## Browser check (AGENTS.md)

Checked on 2026-12-16 at desktop width, with no console errors:

- the DE1123491 test dashboard: every policy tab, the Annex I maps layer and the map–table link;
- the final ES0000518 dashboard: overview and Restoration & targets.

The MSFD & WFD rows were re-balanced (35/35/30 %) after the check. The site picker's `.env` form and the zoom 7 → 8
behaviour were not re-checked in the browser for 0.2.0. Their code is unchanged since the prototype check, apart from
the form, which runs only in the browser and sends nothing.

## Not covered

- **EEA sources** (HTTP 503 all day): the Standard Data Form habitat table, the Art. 17 species and regional tables
  and the WISE WFD database are not bundled. The modules report them as pending, and WFD serves German sites only
  (UBA; licence not stated).
- **GBIF download API** (credentials): not run; no account.
- **ICES fishing abrasion:** not wired in (588 MB download only).
- **Argo workflow:** `argo lint --offline` reports no errors; not run on a cluster.
- **WFS fallback** for sites outside the bundled catalogue: not exercised.
