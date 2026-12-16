# BAT-Viewer: report (prototype, Phase P)

## Task

Build a BAT that gives an overview of species records and mapped habitat types for one Natura 2000 site, for
site-level biodiversity assessments and the BMD policy milestones MS24–MS27 (IAS Regulation; MSFD and WFD;
Habitats and Birds Directives; Nature Restoration Regulation, Biodiversity Strategy and GBF). The plan is in
[PLAN.md](PLAN.md). Decisions D1–D10 (2026-12-15) set the scope:

- marine only;
- designed from scratch;
- a prototype first, for approval;
- characteristic species from a combination of sources, without duplicates;
- a `.env` template for credentials;
- the name BAT-Viewer;
- the viewer feeds the BAT-Policy briefs, with PDF download in the UI;
- the UI in R + leaflet + Quarto, modelled on BAT-Output.

## Design decisions

1. **Three steps, two new images plus BAT-Policy.**
   - The analysis is Python (`site_viewer.py`), like the other marine BATs.
   - The UI is R + Quarto (`ui/`), like BAT-Output: one self-contained HTML page per site, and a PDF via Quarto's
     Typst engine (in the rocker image, so no LaTeX).
   - The brief is written by BAT-Policy (new `--viewer SITE=FOLDER` mode), so policy text stays in one BAT (D9).
2. **Reused code, copied not imported.** Each BAT stays self-contained, so these parts were copied rather than
   imported:
   - OBIS cursor paging, GBIF per-year paging and the "never truncate" rule from BAT-temporal_trends;
   - the EUSeaMap WFS paging (1000-feature server limit, restart when paging is needed) from
     BAT-marine_habitat_diversity;
   - the 356 marine Natura 2000 polygons and the MSFD/IHO region polygons from BAT-SDM_MPAEU;
   - the dashboard structure and theme from BAT-Output;
   - the map behaviour from `docs/DOCS-marine_natura2000_extents_summary.html` (PLAN.md 8.2).
3. **Species identity = accepted WoRMS AphiaID.**
   - OBIS gives it directly.
   - GBIF species names are matched to WoRMS with **exact matches only**. A phonetic match turned the deer *Axis
     axis* into a "brackish" taxon in the first build of the Union list.
   - Taxa that WoRMS does not flag as marine or brackish (land birds, insects, land plants in coastal GBIF data)
     are set aside in `taxa_not_marine.csv`, not dropped silently.
4. **Duplicates between OBIS and GBIF** (many OBIS datasets are also in GBIF) are removed in two ways:
   - by occurrenceID;
   - by species + date + coordinates (4 decimals).

   The OBIS copy is kept, because it carries the AphiaID.
5. **Areas in EPSG:3035.**
   - EUSeaMap's generalised polygons overlap slightly. They are clipped largest first, and each adds only its
     uncovered part, so nothing is counted twice.
   - An `unmapped` row makes the shares add up to 100 %.
   - The independent checker recomputes the mapped area as a plain union in a site-centred LAEA projection.
6. **Annex I without relationship types (Q4 answered by the data).** The bundled EEA crosswalk (`eunis.habitats`) has
   only `from,to` pairs. The fallback classes of PLAN.md 6.5 are used:
   - *single candidate* (labelled "relationship not verified");
   - *ambiguous*;
   - *unresolved*.

   A code missing from the crosswalk takes its nearest listed parent.
7. **Non-indigenous species from WoRMS/WRiMS distributions.** A species is "alien in region" when a WoRMS
   distribution record with `establishmentMeans = Alien` names one of these localities:
   - the site's IHO sea;
   - its MSFD region or subregion;
   - its country's EEZ.

   Otherwise it is "alien elsewhere" (reported, not counted). The Union list comes from the INBO/TrIAS GBIF
   checklist, matched to WoRMS.
8. **Characteristic species** are merged into one row per (EUNIS code, accepted AphiaID, region):
   - synonyms and subspecies are folded into the accepted species;
   - a species is kept only at the most general code that lists it;
   - regional sources apply only in their region.

   The only machine-readable source available now is BAT-LIST's key species of protected habitats, which are
   almost all Mediterranean. The merge logic is complete and tested, so Phase 1 only needs to add sources.
9. **Credentials only from the environment.** `GBIF_USER`, `GBIF_PWD` and `GBIF_EMAIL` are read from the
   environment (`.env` → `--env-file`), never from CLI flags. They are not logged or written: `summary.json`
   records only `gbif_credentials: true/false`. `.env` is git-ignored and docker-ignored.
10. **Rate limits.** GBIF answered 4 parallel year requests with HTTP 429, so the tool fetches 2 in parallel, and on
    429 waits `Retry-After` or 15 s, doubled per retry. A WoRMS name batch (50 names) takes about 20 s, so 3 batches
    run in parallel; the answers are cached.
11. **Offline reproduction.** `--save-sources` stores every input: site, OBIS and GBIF records, EUSeaMap polygons
    and WoRMS answers. `--sources-dir` reads what is there and fetches the rest. The bundled sample
    (`data/sample/DE1123491`) is such a folder and runs with `--network none`.

## Steps carried out (2026-12-15)

1. **Checked the services and data**, and picked the sites:
   - OBIS and GBIF record fields;
   - EUSeaMap 2025 attributes (`eunis2019c`, `eunis2019d`, `biozone`, `substrate`);
   - WoRMS batch and distribution endpoints;
   - the Union-list checklist on GBIF;
   - record counts for the candidate sites.

   The Wadden Sea (NL1000001) has about 13 million GBIF records, far above the search API limit, so Flensburger Förde
   (DE1123491, Baltic, coastal) replaced it as the coastal prototype site. Doggersbank (NL2008001) is the offshore
   site.
2. **Wrote `build_reference_data.py`** and built `data/`:
   - 356 sites;
   - 41 region polygons;
   - list copies;
   - 23 Annex I types;
   - 113 Union-list species;
   - 214 merged characteristic-species rows.
3. **Wrote `site_viewer.py`.** It covers:
   - site loading;
   - OBIS/GBIF download;
   - step-wise cleaning with a log;
   - deduplication;
   - WoRMS resolution and the environment filter;
   - EUSeaMap clipping and areas;
   - the Annex I crosswalk;
   - habitat linking;
   - characteristic species;
   - the `hd_bd` and `ias` modules;
   - coverage;
   - outputs (CSV, GeoJSON layers, `dashboard.json`, `summary.json`/`.csv`, `overview.png`).
4. **Wrote 26 unit tests** (offline, synthetic data) and the independent checker `tests/validate_outputs.py`.
5. **Added `--viewer` to BAT-Policy `policy_aggregator.py`** (`brief.json`, `brief.md`). The SDM-based pilot path
   is unchanged.
6. **Wrote the UI:**
   - `site_dashboard.qmd`: 10 tabs;
   - `brief.qmd`: Typst PDF;
   - `site_picker.qmd`;
   - `site_map.R`: the leaflet helpers from PLAN.md 8.2;
   - `render_ui.R`.
7. **Wrote both Dockerfiles and `run_validation.sh`**, then ran the validation. The results are in
   [VALIDATION.md](VALIDATION.md).

## Phases 1–7 (version 0.2.0, 2026-12-16)

The prototype was approved on 2026-12-16 with decisions A–G (PROTOTYPE.md): go on with Phases 1–7, a static site
picker, a GBIF account form instead of a BMD account, all characteristic-species sources, EMODnet Annex I maps as the
main source where they exist, milestone dates from the concept documents in `docs/Project-BMD/`, and all WRiMS
records kept.

### Data situation

Three parallel investigations checked the data sources on 2026-12-16.

- **EEA.** Every EEA data service (discodata, SDI, natura2000, WISE, Art. 17 tools) returned HTTP 503 all day.
  Usable EEA files came from the Internet Archive's copies of the EEA's own downloads: the Standard Data Form
  species table (end 2023), the European Red Lists of species, and the EUNIS 2022 ↔ Red List of Habitats crosswalk.
  The Standard Data Form habitat table, the Art. 17 tables and the WISE WFD database could not be obtained. The code
  reads them as soon as the build can download them.
- **EUR-Lex** returned a bot challenge. The Nature Restoration Regulation text was taken from the Publications
  Office (XHTML), and its Annex II (231 rows) and Annex III (23 species) were transcribed cell by cell.
- **EMODnet.** The collated Annex I and survey layers time out, but a two-step route works: the map-library box
  index, queried with an EPSG:3857 bbox, then each map's own layer. Several layers have no primary key and refuse
  paged requests, so the tool requests them unpaged and pages only when needed. EUSeaMap 2025 was modelled on a
  0.00104° (~100 m) grid, which answers Q5.
- **WFD.** The only working water-body source was the German UBA service (status 2021, licence not stated), so the
  `wfd` module serves German sites until the EEA source is available.

### Design decisions

1. **`policy_modules.py`.** The new modules and layers live in a second file, as PLAN.md section 7.2 allows.
   `site_viewer.run()` hands it the core module, so there is no circular import or duplicate module state. Each
   module returns named tables and KPIs, which are written as CSVs, added to `dashboard.json` and summarised in
   `summary.json`.
2. **Offline reproduction covers every layer.** All extra requests go through one cache that `--save-sources`
   writes as `sources/extras.json` and `--sources-dir` reads back. An offline re-run of the sample reproduces every
   result table byte for byte.
3. **Annex I (decision E).** Where EMODnet Annex I maps overlap the site, their union per type (overlaps between maps
   counted once) is the main figure, with the high-confidence area next to it. The crosswalk stays as a second
   column.
4. **Restoration groups.** A EUSeaMap class counts fully for an Annex II group when it equals or is finer than a
   listed code. It counts only as "possible" when the listed code is finer than the map class (e.g. seagrass MB522
   inside infralittoral sand MB52). Habitat-specific EMODnet maps (seagrass, macroalgae, coralligenous, live coral,
   OSPAR habitats) give a separate "mapped" area.
5. **30 % context.** National marine Natura 2000 areas are the union of all 2,801 sites with a marine part, clipped
   to the Marine Regions EEZ (EU total 9.66 % of the EEZ area). Summing the sites' areas would double-count
   overlapping SPA/SCI sites.
6. **Red Lists.** The European Red List CSV leaves `scientificName` empty for every group except mammals. Names are
   built from genus and species, which raised the share of species with a category at Flensburger Förde from 3 of
   107 to 74 of 107.
7. **Characteristic species.** The merged list has 1,032 rows for 341 EUNIS codes and 380 species: Baltic 484 rows,
   Mediterranean 243, Atlantic 181, all regions 124. The 70 names WoRMS cannot match exactly are kept for review.

### Steps carried out

1. Recorded decisions A–G in PROTOTYPE.md and PLAN.md.
2. Extended `build_reference_data.py`:
   - NRR annexes;
   - Red Lists;
   - JRC/EASIN NIS baselines;
   - three-source characteristic species;
   - Standard Data Form species;
   - national marine areas.
3. Wrote `policy_modules.py`:
   - Annex I maps;
   - Art. 17 habitat context;
   - SDF comparison;
   - Red List and NIS columns;
   - pressures;
   - `wfd`, `nrl` and `gbf`;
   - survey maps with agreement.
4. Added the `msfd` module to `site_viewer.py`, wired all modules into `run()`, and set the version to 0.2.0.
5. UI:
   - module tables in every policy tab;
   - Annex I and survey map layers;
   - map–table links;
   - the GBIF `.env` form in the site picker.
6. BAT-Policy: the brief's MS25 and MS27 sections now report the module results, and MS26 adds the SDF comparison,
   the mapped Annex I area and the Art. 17 status.
7. Tests: 38 offline unit tests (7 for the modules), BAT-Policy brief tests for the module sections, and new
   independent checks in `validate_outputs.py`.
8. Argo `workflow.yaml` + RO-Crate (`argo lint --offline`: no errors).
9. Added the Mediterranean test site ES0000518 and ran `run_validation.sh` (VALIDATION.md): 153/153 checks.
   Three robustness fixes came out of the run:
   - a WoRMS distribution that fails on every retry is now a warning, and the species' NIS status is "unknown";
   - rounding a display polygon repairs it first;
   - survey-map agreement also counts finer EUSeaMap classes below a coarse survey code.
