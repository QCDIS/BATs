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
