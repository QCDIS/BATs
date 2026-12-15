# BAT-Viewer validation (prototype 0.1.0)

**Result: 76/76 independent checks passed, 26/26 unit tests, 20 BAT-Policy tests passed (4 skipped), 6/6 error cases
gave the expected exit code, and the offline sample reproduced the online run.**

## The run

| | |
|---|---|
| Date | 2026-12-15, 19:11–19:38 UTC |
| Host | Windows 11 Pro, Docker Desktop 28.5.1 (Git Bash) |
| Command | `bash run_validation.sh` → `validation_runs/` (full log: `validation_runs/commands_and_results.txt`) |
| Images | `bmd-bat-viewer:0.1.0` 618 MB (python:3.12-slim-bookworm); `bmd-bat-viewer-ui:0.1.0` 6.98 GB (rocker/geospatial:4.5.1, Quarto 1.7.32, Typst 0.13.0); `bmd-bat-policy:1.0.0` 531 MB. All three were rebuilt at the start of the run. |
| Credentials | none (`.env` with empty values): GBIF search API only |
| Services | OBIS API v3, GBIF search API, WoRMS REST, EMODnet Seabed Habitats WFS (EUSeaMap 2025, layer `eusm2025_eunis2019_200`), all on 2026-12-15 |

Steps:

1. build the three images;
2. unit tests offline (`--network none`);
3. offline sample run (`--network none`);
4. two real runs;
5. six error cases;
6. BAT-Policy briefs (`--viewer`, `--network none`);
7. UI render (`--network none`);
8. `tests/validate_outputs.py --online`.

The log contains a re-run note for step 8 from an earlier pass; the run reported here passed all steps in one go.

## Test sites

| Site | Type | Area | MSFD | Period |
|---|---|---|---|---|
| **NL2008001** Doggersbank (NL) | offshore, North Sea | 4,739.2 km² | North-east Atlantic Ocean / Greater North Sea | 2000–2025 |
| **DE1123491** Flensburger Förde (DE) | coastal, western Baltic | 123.2 km² | Baltic Sea (IHO: Kattegat) | 2000–2025 |
| DE1123491, offline sample | the bundled saved inputs (`data/sample/DE1123491`) | 123.2 km² | | 2020–2024 |

The Wadden Sea (NL1000001), the first choice for the coastal site in PLAN.md, has 13,083,837 GBIF records (convex-hull
query, 2000–2025). That is above the 100,000-record limit of the GBIF search API, so it serves as the "too many records
without credentials" error case.

## Results

### Records and cleaning

| | NL2008001 | DE1123491 |
|---|---|---|
| OBIS records downloaded (= matched) | 50,035 | 25,036 |
| GBIF records downloaded (= matched) | 58,860 | 54,786 |
| Removed: outside the site (exact clip of the buffered query) | 157 | 43,390 |
| Removed: not identified to species | 27,253 | 1,039 |
| Removed: duplicates within a source | 30,304 | 4,778 |
| Removed: GBIF duplicates of OBIS records | 23,790 | 2,297 |
| Removed: fossil / living specimens | 2 | 0 |
| Set aside: not marine / not in WoRMS (`taxa_not_marine.csv`) | 157 (17 taxa) | 17,815 (976 taxa) |
| **Records kept** | **27,232** | **10,503** |
| **Marine species (accepted AphiaIDs)** | **774** | **224** |
| Records with a coordinate uncertainty / with < 100 m | 1.7 % / 1.0 % | 50.6 % / 10.0 % |
| Records linked to a habitat polygon | 0.9 % | 3.0 % |
| 1 km cells of the site with ≥ 1 record (approx.) | 23.4 % | 100 % |
| Datasets / years with records | 61 / 26 | 29 / 26 |
| Run time | 675.5 s | 709.5 s |

In both runs, WoRMS returned HTTP 500 for some requests. The retries recovered all of them; a request that still
failed would have stopped the run.

### Habitats (EUSeaMap 2025)

| | NL2008001 | DE1123491 |
|---|---|---|
| EUSeaMap polygons received | 764 | 372 |
| EUNIS classes in the site | 9 | 9 (+ 0.10 km² unclassified) |
| Mapped share of the site | 99.83 % | 90.53 % (11.67 km² not covered) |
| Largest classes | MD52 Atlantic offshore circalittoral sand 1,984.2 km² (41.9 %); MC52 Atlantic circalittoral sand 1,627.5 km² (34.3 %); MC32 Atlantic circalittoral coarse sediment 735.9 km² (15.5 %) | MB53 Baltic infralittoral sand 44.9 km² (36.5 %); MC63 Baltic circalittoral mud 31.2 km² (25.3 %); MC53 Baltic circalittoral sand 21.1 km² (17.1 %) |
| Annex I candidates (crosswalk) | 1110 (max 2,561.8 km², all ambiguous), 1130, 1150, 1160 (single candidate 13.7 km² via MC62) | 1110 (max 73.6 km²), 1130, 1150, 1160, 1650; all ambiguous |
| Unresolved classes | MD52, MD32, MD62 (offshore: `MD5 → NA` in the crosswalk) | MD63, MD53, MD33 |
| Characteristic species expected / recorded | 0 / 0 (no source data for the North-east Atlantic) | 0 / 0 (no source data for the Baltic) |

### Policy modules

| | NL2008001 | DE1123491 |
|---|---|---|
| `hd_bd`: listed species (HD / BD I / OSPAR / HELCOM) | 43 (4 / 8 / 11 / 26) | 52 (6 / 29 / 6 / 21) |
| `hd_bd`: recorded in the last 6 years | 21 | 38 |
| `ias`: Union-list species | none | *Alopochen aegyptiaca* (83 records, 2004–2025) |
| `ias`: NIS alien in the region (WoRMS/WRiMS) | 21 (e.g. *Karenia mikimotoi*, *Coscinodiscus wailesii*, *Ensis leei*, *Caprella mutica*) | 6 (*Mya arenaria*, *Hemigrapsus takanoi*, *Amphibalanus improvisus*, *Mnemiopsis leidyi*, *Hemigrapsus sanguineus*, *Teredo navalis*) |
| `ias`: first record of the period in the last 6 years | 2 (*Caprella mutica*, *Caprella equilibra*) | 4 |

An earlier validation pass (same day) found a locality-matching error: the North-east Atlantic region words included
"North Atlantic". That pass classed 29 species as NIS at Doggersbank, including native species via "Brazilian part
of the North Atlantic Ocean". The error was fixed, and `test_region_words_exclude_ocean_wide_localities` was added,
before the run reported here.

### Offline reproduction

- The offline run (`--network none`, `--sources-dir /app/data/sample/DE1123491`) gave 3,823 records, 107 species and 9
  EUNIS classes in 5.4 s, the same as the online run that saved the sample.
- During development, the 10 result tables of an offline re-run were byte-identical to those of the online run
  (`cmp`, all service URLs pointing to a closed port).

### Policy brief and UI

| Output | NL2008001 | DE1123491 |
|---|---|---|
| `policy/viewer/<SITE>/brief.json`, `brief.md` | written; sections MS24, MS25 (planned), MS26, MS27 (planned) | same |
| `<SITE>_brief.pdf` (Typst) | 126 KB | 138 KB |
| `<SITE>_dashboard.html` (self-contained, PDF embedded) | 5.6 MB | 5.3 MB |
| `site_picker.html` | 4.1 MB, 356 sites | |

### Independent checks (`tests/validate_outputs.py`, 76/76)

Per run:

- site area in a site-centred LAEA projection: NL2008001 4,736.8 vs 4,739.2 km²; DE1123491 123.198 vs 123.197 km²;
- habitat shares add up to 100 %;
- mapped area as a plain polygon union: NL2008001 4,727.5 vs 4,731.4 km²; DE1123491 111.505 vs 111.528 km²;
- species = unique AphiaIDs, and records = the inventory total;
- first/last year and record counts per species, recounted from `occurrences.csv`;
- all records inside the period and inside the site;
- only records with uncertainty < 100 m are linked;
- the listed species and the NIS are in the inventory;
- every inventory species with a listed AphiaID is in the conservation table;
- the cleaning log adds up;
- the dashboard KPIs equal the summary;
- the OBIS and GBIF counts were asked again: unchanged (50,035 / 58,860 and 25,036 / 54,786).

Global and UI:

- the characteristic list has no duplicate (EUNIS, AphiaID, region) rows, and no species repeated below a parent
  code;
- the briefs have the four milestone sections;
- each dashboard has all 10 tabs and the embedded PDF;
- the dashboards are self-contained (no external script or stylesheet);
- the PDFs are valid;
- the site picker was rendered.

### Error cases (6/6)

| Case | Expected | Got |
|---|---|---|
| no `--site` | 2 | 2 |
| start year after end year | 2 | 2 |
| unknown module `foo` | 2 | 2 |
| `VIEWER_START_YEAR=abc` | 2 | 2 |
| `--sources-dir /nonexistent` | 3 | 3 |
| NL1000001 Wadden Sea, 2000–2025, GBIF without credentials | 2 | 2 (message names GBIF_USER/GBIF_PWD/GBIF_EMAIL) |

## Browser check (AGENTS.md)

On 2026-12-15, the DE1123491 dashboard (2020–2024 sample) and the site picker were opened through a local web server
in the desktop app's browser. Results:

- No console errors.
- **Zoom 7 → 8:** at zoom 7 the records form a cluster; at zoom 8 there are no clusters and the records are single
  points (3,833 interactive paths). The zoom indicator follows.
- **Clicking:** a record inside a habitat polygon opens its popup. The panes stack in the planned order (350 boundary,
  400 habitats, 420 Annex I, 450 records, 460 IAS/NIS).
- **Highlight:** the polygon highlight sets the weight 0.4 → 4 and restores it to 0.4.
- **Layer switching:** turning the EUSeaMap layer off removes its 10 class polygons, and turning it on restores them.
- **Mobile (375 × 812):** the navigation collapses into a menu and the value boxes stack. The visible map is
  305 × 406 px; the map on the Habitats page sizes itself when the page opens.
- **Policy brief tab:** shows the brief and the "Download PDF" link (an embedded data URI).
- **Site picker:** 356 sites. No site outlines at zoom 7, all 356 at zoom 9. The rendered site is listed first, with
  an "Open dashboard" link.

Problems found, fixed, and checked again in the browser:

- **Basemap tiles.** The Esri ocean basemap has no tiles beyond about zoom 10 offshore ("Map data not yet
  available"). It is now limited to `maxNativeZoom = 10` and scaled up beyond that; this fix is in the run above.
- **Overlapping card content.** In the final dashboards, the content of a card overlapped when it had several parts
  ("Site at a glance"; a note above a table, whose text ran into the CSV/Excel buttons). Quarto splits a card's
  height between its top-level elements, so each card now holds one scrolling block.
- **Small charts.** Charts now have explicit sizes.
- **Value box.** The site area in the value box no longer fits at narrow widths, so areas ≥ 100 km² are shown
  without decimals.

These three layout fixes change only the UI. Step 7 (UI) and step 8 (checks) were re-run on the same analysis
outputs (76/76 again, appended to the log). The re-rendered pages showed no overlap and no console errors.

## Not covered

- The GBIF download API path (credentials) has not been run (no account; PLAN.md Q7). Only the "no credentials →
  exit 2" path is tested.
- The planned modules (`msfd`, `wfd`, `nrl`, `gbf`) and the SDF comparison are not implemented.
- The WFS fallback for sites outside the bundled catalogue was not exercised in this run.
