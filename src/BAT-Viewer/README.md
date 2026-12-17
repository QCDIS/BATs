# BAT-Viewer: species and habitats of a marine Natura 2000 site

**Status: version 0.2.0 (PLAN.md Phases 1–7, after the prototype 0.1.0 was approved on 2026-12-16).** All six policy
modules run, with some data still pending (see Caveats). See [PLAN.md](PLAN.md) for the design and decisions,
[PROTOTYPE.md](PROTOTYPE.md) for the prototype review, [VALIDATION.md](VALIDATION.md) for the test results and
[REPORT.md](REPORT.md) for how it was built.

For one marine Natura 2000 site and a year range, BAT-Viewer:

- reports the species recorded in the site (OBIS and GBIF, cleaned, deduplicated and resolved to WoRMS);
- reports the EUNIS habitat types mapped by EUSeaMap 2025, with their area, their Annex I types (EMODnet Annex I maps
  where they exist, else the EEA crosswalk) and EMODnet survey maps as a second source;
- compares the species with EU and regional lists (Habitats and Birds Directives, OSPAR, HELCOM, Barcelona),
  the Union list of invasive alien species, and the marine non-indigenous species in WoRMS/WRiMS;
- compares the species with characteristic / key species of the mapped habitats;
- runs six policy modules for the BMD milestones MS24–MS27: `ias` (IAS Regulation), `msfd` and `wfd` (MSFD and WFD),
  `hd_bd` (Habitats and Birds Directives, incl. the Standard Data Form and Art. 17 context), `nrl` (Nature Restoration
  Regulation) and `gbf` (Kunming-Montreal GBF and the 30 % target);
- reports how complete and reliable the records are.

The results feed a policy brief (BAT-Policy) and an interactive dashboard with a brief PDF.

It has three parts:

| Part | What it does | Image |
|---|---|---|
| `site_viewer.py` | Analysis: tables, map layers, `dashboard.json`, `summary.json` | `bmd-bat-viewer:0.2.0` (Python) |
| BAT-Policy `policy_aggregator.py --viewer` | Writes the site's policy brief (`brief.json`, `brief.md`) | `bmd-bat-policy:1.0.0` |
| `ui/render_ui.R` | Renders the site dashboard (one self-contained HTML file), the brief PDF and the site picker (R, leaflet, Quarto) | `bmd-bat-viewer-ui:0.2.0` |

```
site code + years ─► site_viewer.py ─► tables, layers, dashboard.json ─┬─► policy_aggregator.py --viewer ─► brief.json
                                                                       └─► ui/render_ui.R ◄──────────────────┘
                                                                            ├─ <SITE>_dashboard.html
                                                                            ├─ <SITE>_brief.pdf
                                                                            └─ site_picker.html
```

![BAT-Viewer overview](site_viewer.drawio-3.%20Overview%20(report).png)

Diagrams: [site_viewer.drawio](site_viewer.drawio) (open it in draw.io / diagrams.net). It has two tabs:

- *1. Run flow*: the function-level data flow of all three steps (analysis, brief, UI)
  ([PNG](site_viewer.drawio-1.%20Run%20flow.png));
- *3. Overview (report)*: the simplified picture above, for reports.

## Data sources

Checked on 2026-12-15 and 2026-12-16. On 2026-12-16 every EEA data service returned HTTP 503; EEA files marked
"Internet Archive" were taken from the archive's copies of the EEA's own downloads.

| Source | Use | Access | Licence |
|---|---|---|---|
| EEA Natura 2000 (end-2024 release), marine sites | Site polygons and the site picker: 356 marine sites bundled in `data/sites/` (copied from BAT-SDM_MPAEU). Other codes are looked up in the EMODnet Human Activities WFS `emodnet:natura2000areas`. National marine networks (union of the 2,801 sites with a marine part) for the 30 % context. | Bundled; WFS `https://ows.emodnet-humanactivities.eu/wfs` | CC BY 4.0 (DG ENV / EEA) |
| EEA Natura 2000 Standard Data Forms (end-2023) | `hd_bd`: species reported for the site | Species table bundled (Internet Archive copy of the EEA download); habitat table pending | CC BY 4.0 |
| OBIS API v3 | Occurrence records, keyed by WoRMS AphiaID | `https://api.obis.org/v3/occurrence` | Per dataset (CC0 / CC BY / CC BY-NC) |
| GBIF occurrence search API (download API with an account) | Occurrence records | `https://api.gbif.org/v1/occurrence/search` | Per dataset; cite the GBIF download DOI when the download API is used |
| WoRMS REST | Accepted names and AphiaIDs, environment flags (marine, brackish), WRiMS alien status per locality | `https://www.marinespecies.org/rest` | CC BY 4.0 |
| EMODnet Seabed Habitats EUSeaMap 2025 | EUNIS 2019 habitat polygons with biozone and substrate (layer `eusm2025_eunis2019_200`); model grid 0.00104° (~100 m) | WFS `https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs` | CC BY 4.0 |
| EMODnet Seabed Habitats map library | Annex I habitat maps (index `habitat_boxes_n2000`) and survey habitat maps (index `habitat_boxes_eunis_2019`), read per map from `emodnet_view_maplibrary:<gui>` | WFS (index queried with an EPSG:3857 bbox) | Per map (owners keep ownership) |
| EMODnet Art. 17 habitat layers | `hd_bd`: Member-State conservation status of Annex I types (`art17_hab_<code>`, field `cs_ms`) | WFS | see EEA / EMODnet metadata |
| EMODnet habitat-specific layers | `nrl`: seagrass, macroalgae, coralligenous, live coral (`*_eov_poly_2025`, `coralligenous_platforms_poly_2025`), OSPAR habitats (`ospar2025_polygons`) | WFS | per layer |
| EMODnet Human Activities | `msfd`: wind farms, aggregates, dredging, dredge spoil, pipelines, platforms, munitions overlapping the site | WFS | per layer |
| Umweltbundesamt (UBA) WRRL service | `wfd`: German coastal and transitional water bodies with ecological and chemical status (2021 assessment) | ArcGIS REST `datahub.uba.de/.../Wa/WRRL/MapServer/5` | **not stated** (check before redistribution) |
| EEA EUNIS 2022 marine ↔ Annex I crosswalk | Annex I candidates (the crosswalk has **no relationship types**) | Bundled copy from BAT-LIST (R package `eunis.habitats` 0.1.0) | CC0 |
| EU protected marine species | Habitats Directive, Birds Directive, OSPAR, HELCOM and Barcelona listings | Bundled copy of BAT-LIST `eu_protected_marine_species.csv` | see BAT-LIST |
| Union list of invasive alien species | IAS flag | INBO/TrIAS GBIF checklist `79d65658-526c-4c78-9d24-1870d67f8439`, matched to WoRMS | CC0 |
| JRC MSFD-NIS lists, EASIN | `ias`: baseline status per MSFD subregion and EASIN status (columns, decision G) | JRC open data, EASIN API | CC BY 4.0 (JRC) |
| Nature Restoration Regulation (EU) 2024/1991 | `nrl`: Annex II marine habitat groups (EUNIS codes) and Annex III species | Transcribed from the Official Journal (Publications Office) | EUR-Lex reuse |
| European Red Lists (habitats, species) | Red List columns, `gbf` T4 | EEA (Internet Archive copies) | CC BY 4.0 |
| Characteristic / key species | Characteristic species match | EUNIS 2022 descriptions (incl. HELCOM HUB), OSPAR definitions, BAT-LIST key species, merged without duplicates | see `data/SOURCE.md` |
| Marine Regions EEZ v12 | `gbf`: national EEZ areas | Bundled in BAT-SDM_MPAEU | CC BY 4.0 |

[data/SOURCE.md](data/SOURCE.md) lists every bundled file. `build_reference_data.py` rebuilds them.

## Parameters

Every parameter of `site_viewer.py` is a CLI flag and an environment variable. CLI overrides env, env overrides the
default.

| Name | CLI flag | Env var | Type | Default | Allowed | Description |
|---|---|---|---|---|---|---|
| Site | `--site` | `VIEWER_SITE` | str | required | Natura 2000 code | Marine Natura 2000 site, e.g. `NL2008001` |
| Start year | `--start-year` | `VIEWER_START_YEAR` | int | 2000 | 1700–2100 | First year (inclusive) |
| End year | `--end-year` | `VIEWER_END_YEAR` | int | current year | ≥ start year | Last year (inclusive) |
| Sources | `--sources` | `VIEWER_SOURCES` | list | `obis,gbif` | `obis`, `gbif` | Occurrence sources |
| Modules | `--modules` | `VIEWER_MODULES` | list | all six | `hd_bd`, `ias`, `msfd`, `wfd`, `nrl`, `gbf` | Policy modules (PLAN.md section 2) |
| Habitat maps | `--habitat-maps` | `VIEWER_HABITAT_MAPS` | list | `euseamap,annex1,survey` | `euseamap`, `annex1`, `survey` | Habitat sources besides EUSeaMap: EMODnet Annex I maps and survey maps |
| EUSeaMap level | `--eusm-level` | `VIEWER_EUSM_LEVEL` | str | `200` | `full`, `200`, `400`, `800` | EUSeaMap WFS generalisation level |
| Max uncertainty | `--max-uncertainty-m` | `VIEWER_MAX_UNCERTAINTY_M` | float | 100 | > 0, or `auto` (= the EUSeaMap 2025 grid, ~100 m) | Records with a smaller coordinate uncertainty are linked to a habitat |
| Missing uncertainty | `--missing-uncertainty` | `VIEWER_MISSING_UNCERTAINTY` | str | `exclude` | `exclude`, `include` | Habitat linking of records without an uncertainty value |
| Depth check | `--depth-check` | `VIEWER_DEPTH_CHECK` | bool | true | | Flag records deeper than the sea at their position (OBIS bathymetry) |
| Max records | `--max-records` | `VIEWER_MAX_RECORDS` | int | 200000 | ≥ 1 | Per source; larger queries stop with exit 2 and are never truncated |
| Site geometry | `--site-geometry` | `VIEWER_SITE_GEOMETRY` | path | | GeoJSON | Local site polygon |
| Sources dir | `--sources-dir` | `VIEWER_SOURCES_DIR` | path | | folder | Inputs saved by `--save-sources`; missing ones are fetched. A complete folder gives a fully offline run. |
| Save sources | `--save-sources` | `VIEWER_SAVE_SOURCES` | bool | false | | Save the inputs to `<output-dir>/sources` |
| Cache dir | `--cache-dir` | `VIEWER_CACHE_DIR` | path | `<output-dir>/cache` | | WoRMS response cache |
| Timeout | `--timeout` | `VIEWER_TIMEOUT` | int | 120 | ≥ 1 | Seconds per request (retries with back-off; HTTP 429 waits longer) |
| Output dir | `--output-dir` | `VIEWER_OUTPUT_DIR` | path | `/output` | | Output folder |
| Service URLs | `--obis-url`, `--gbif-url`, `--worms-url`, `--wfs-url` | `VIEWER_OBIS_URL`, … | URL | see above | | Endpoints |
| Log level | `--log-level` | `VIEWER_LOG_LEVEL` | str | `INFO` | `DEBUG` … `ERROR` | |
| List sites | `--list-sites` | | flag | | | Print the site catalogue (CSV) and exit |

**Credentials** come only from the environment (`.env` → `docker run --env-file .env`); see
[.env.example](.env.example), or the "Run settings" card of the site picker, which builds a `.env` file in the browser
(decision C). `GBIF_USER`, `GBIF_PWD` and `GBIF_EMAIL` enable the GBIF download API for sites with more than 100,000
GBIF records. Without them, such a site stops with exit 2 and a clear message. The values are
never logged or written; `summary.json` only says `gbif_credentials: true/false`.

**Exit codes:**

- `0` ok;
- `1` other error;
- `2` invalid input (including more records than the APIs allow without credentials);
- `3` not found (unknown site, missing file).

`render_ui.R` uses the same codes, except that `3` means the Quarto render failed.

## Outputs (`site_viewer.py`)

| File | Content |
|---|---|
| `species_inventory.csv` | One row per accepted AphiaID: taxonomy, records (OBIS/GBIF), first and last year, records linked to a habitat |
| `species_conservation.csv` | Listed species with their listings, last year recorded and a `recent` flag (last 6 years) |
| `taxa_not_marine.csv` | Taxa set aside: not in WoRMS, or not marine/brackish there |
| `habitat_area.csv` | EUNIS class: area (km²), share of the site, biozone, substrate, species and records linked; an `unmapped` row makes the shares add up to 100 % |
| `habitat_annex1.csv`, `annex1_types.csv` | Crosswalk per EUNIS class (single candidate / ambiguous / unresolved, parent code used); per Annex I type: mapped area from EMODnet Annex I maps (and with high confidence), crosswalk single and maximum area, main source |
| `annex1_maps.csv`, `survey_habitats.csv` | EMODnet Annex I map areas per type; survey-map areas per EUNIS level-3 code with agreement with EUSeaMap |
| `art17_habitats.csv`, `sdf_species.csv` (`sdf_habitats.csv` when available) | `hd_bd`: Art. 17 status of the site's Annex I types; Standard Data Form comparison |
| `msfd_species_groups.csv`, `nis_per_cycle.csv`, `msfd_broad_habitats.csv`, `pressures.csv` | `msfd`: D1 groups, D2 NIS per assessment cycle, D6 broad habitat types, human activities in the site |
| `wfd_water_bodies.csv` | `wfd`: water bodies overlapping the site, ecological and chemical status, quality elements |
| `nrl_habitat_groups.csv`, `nrl_species.csv`, `ospar_habitats.csv` | `nrl`: area per NRR Annex II group (EUNIS, possible, mapped), Annex III species, OSPAR habitats |
| `gbf_indicators.csv` | `gbf`: site indicators for GBF Targets 2, 3, 4, 6 and 21 |
| `habitat_species.csv` | Species per EUNIS class (linked records) |
| `characteristic_species.csv`, `characteristic_summary.csv` | Characteristic / key species of the mapped classes: recorded in the site and in the class |
| `ias_species.csv`, `nis_species.csv` | Union-list species; marine non-indigenous species (alien in the site's region per WoRMS/WRiMS, or alien elsewhere), first/last year, new in the last 6 years |
| `coverage.csv`, `cleaning_log.csv` | Records and species per year and source; records removed per cleaning step |
| `occurrences.csv` | Cleaned records with the EUNIS class they are linked to |
| `layers/*.geojson` | Map layers: site, EUSeaMap habitats (simplified), Annex I maps, survey maps, records (aggregated per species and ~100 m cell above 20,000 records) |
| `overview.png` | Quick-look map |
| `dashboard.json` | Everything the UI shows |
| `summary.json`, `summary.csv` | Parameters, sources with queries and counts, KPIs, cleaning log, module status, warnings |
| `sources/` | With `--save-sources`: site, OBIS and GBIF records, EUSeaMap polygons, WoRMS answers, and `extras.json` with the responses of all extra layers (so `--sources-dir` re-runs everything offline) |

## Build and run

From `src/BAT-Viewer`:

```powershell
docker build -t bmd-bat-viewer:0.2.0 .
```

```powershell
docker build -f ui/Dockerfile -t bmd-bat-viewer-ui:0.2.0 .
```

```powershell
docker build -t bmd-bat-policy:1.0.0 ../BAT-Policy
```

Online run for one site:

```powershell
docker run --rm --name bmd-bat-viewer -v ${PWD}/output:/output --env-file .env bmd-bat-viewer:0.2.0 --site NL2008001 --start-year 2000 --end-year 2025 --save-sources true --output-dir /output/NL2008001
```

Offline run on the bundled sample (saved inputs of a real run):

```powershell
docker run --rm --network none --name bmd-bat-viewer -v ${PWD}/output:/output bmd-bat-viewer:0.2.0 --site DE1123491 --start-year 2020 --end-year 2024 --sources-dir /app/data/sample/DE1123491 --output-dir /output/sample
```

Environment variables only (how Argo/NaaVRE run it):

```powershell
docker run --rm --name bmd-bat-viewer -e VIEWER_SITE=NL2008001 -e VIEWER_START_YEAR=2010 -v ${PWD}/output:/output bmd-bat-viewer:0.2.0
```

Policy brief, then the UI (dashboard, brief PDF, site picker):

```powershell
docker run --rm --network none --name bmd-bat-policy -v ${PWD}/output:/runs bmd-bat-policy:1.0.0 --viewer NL2008001=/runs/NL2008001 --output-dir /runs/policy
```

```powershell
docker run --rm --network none --name bmd-bat-viewer-ui -v ${PWD}/output:/runs bmd-bat-viewer-ui:0.2.0 --viewer=NL2008001=/runs/NL2008001 --briefs=/runs/policy --output=/runs/ui
```

## Tests

- `tests/test_unit.py` and `tests/test_modules.py`: 38 offline unit tests. Run them with:

  ```powershell
  docker run --rm --network none --entrypoint python bmd-bat-viewer:0.2.0 -m pytest -q /app/tests
  ```

- `tests/validate_outputs.py`: independent checks. It recomputes the areas in another projection, recounts the
  species and years from `occurrences.csv`, checks the cleaning log, and checks the brief, the dashboard tabs, the
  embedded PDF and the site picker. With `--online` it also asks the services for their counts again.
- `run_validation.sh` (Git Bash): runs all of the above, plus the real runs and the error cases. Results are in
  [VALIDATION.md](VALIDATION.md).

## Files

| File | Role |
|---|---|
| `site_viewer.py` | The analysis tool: core and the `ias`/`msfd` modules (settings block at the top) |
| `policy_modules.py` | The other policy modules and the extra EMODnet / EEA / UBA layers (settings block at the top) |
| `build_reference_data.py` | Builds `data/` (site catalogue, regions, list copies, Annex I names, Union list, characteristic species, NRR annexes, Red Lists, NIS baselines, Standard Data Forms, national marine areas) |
| `argo/workflow.yaml`, `argo/ro-crate-metadata.json` | Argo workflow (viewer → brief → ui) and its Workflow RO-Crate |
| `ui/render_ui.R`, `ui/site_dashboard.qmd`, `ui/brief.qmd`, `ui/site_picker.qmd`, `ui/site_map.R`, `ui/assets/` | The UI (R, leaflet, Quarto; modelled on BAT-Output; the map behaviour comes from `docs/DOCS-marine_natura2000_extents_summary.html`). `assets/` holds the BMD logo (navbar left), the LifeWatch ERIC logo `LogoLW_ERIC_outline.svg` (navbar right, placed by `partner_logo.html`, hidden below 992 px), the theme and the map–table link script |
| `Dockerfile`, `ui/Dockerfile`, `requirements.txt`, `.dockerignore` | Images |
| `site_viewer.drawio` (+ PNG per tab) | Run-flow diagram (tab 1) and simplified overview for reports (tab 3) |
| `PLAN.md`, `PROTOTYPE.md`, `REPORT.md`, `VALIDATION.md`, `DESCRIPTION.md` | Documentation |
| `tests/`, `run_validation.sh` | Tests and validation |
| `data/` | Bundled reference data and the offline sample ([data/SOURCE.md](data/SOURCE.md)) |
| `.env.example` | Credentials template (copy to the git-ignored `.env`) |

## Caveats

- **Presence-only data.** Absence from the records is not absence from the site. Sampling effort differs between
  years, areas and taxa; the Data quality tab shows it. "Not recorded" in the Standard Data Form comparison is not
  "absent".
- **Annex I.** Where EMODnet holds an Annex I habitat map, its area is the main figure (decision E); maps differ in
  confidence. Elsewhere the EEA crosswalk gives candidates without relationship types; offshore classes (MD…) have no
  Annex I entry, and landform-defined types (1130, 1150, 1160, 8330) cannot be inferred.
- **Pending EEA data** (EEA services unavailable on 2026-12-16): Standard Data Form habitat table, Art. 17 species and
  regional tables, the WISE WFD database. The code reads them once `build_reference_data.py` can download them.
  Until then WFD covers German sites only (UBA service; licence not stated).
- **Non-indigenous species.** The regional status depends on how WoRMS names localities (IHO sea, MSFD subregion,
  national waters). All WRiMS "Alien" records are kept (decision G); the JRC baseline and EASIN status are shown
  next to them. "First year" is the first record in the period, not the year of arrival.
- **Restoration groups.** EUNIS-based areas are mapped extent, not condition. "Possible" areas include coarser
  classes that may contain a group; habitat-specific maps cover only some areas.
- **30 % context.** National figures use Natura 2000 only (other designations are not included) and Marine Regions
  EEZ polygons.
- **Characteristic species** come from three sources; 70 names that WoRMS could not match exactly are listed in
  `data/characteristic_unmatched.csv` for review.
- **Habitat linking** uses records with coordinate uncertainty below 100 m only; offshore survey records rarely give
  one, so the linked share is small.
- **Large sites.** A site with more than 100,000 GBIF records (e.g. the Wadden Sea, about 13 million) needs GBIF
  credentials. The download-API code path is written but untested (no account).
- **Fishing abrasion** (ICES swept-area ratio) is only available as a 588 MB download and is not wired in.

## Data licences and citation

Cite OBIS, GBIF (with the download DOI when the download API is used), WoRMS/WRiMS, EMODnet Seabed Habitats
(EUSeaMap 2025) and the EEA (Natura 2000, EUNIS) as listed in the dashboard's About tab and in `summary.json`
(`sources`). Individual OBIS and GBIF datasets carry their own licences; the Data quality tab lists the mix.

## References

- OBIS (2026). Ocean Biodiversity Information System. Intergovernmental Oceanographic Commission of UNESCO. https://obis.org
- GBIF.org (2026). GBIF Occurrence Data. https://www.gbif.org
- WoRMS Editorial Board (2026). World Register of Marine Species. https://doi.org/10.14284/170
- Costello, M. J. et al. World Register of Introduced Marine Species (WRiMS). https://doi.org/10.14284/347
- EMODnet Seabed Habitats. EUSeaMap 2025, broad-scale predictive habitat map. https://emodnet.ec.europa.eu/en/seabed-habitats
- EEA. EUNIS marine habitat classification 2022 and crosswalks; R package `eunis.habitats` 0.1.0 (CRAN, CC0).
- Regulation (EU) No 1143/2014 on invasive alien species; Union list via the INBO/TrIAS GBIF checklist
  https://www.gbif.org/dataset/79d65658-526c-4c78-9d24-1870d67f8439
- Council Directive 92/43/EEC (Habitats Directive); Directive 2009/147/EC (Birds Directive).
- Regulation (EU) 2024/1991 on nature restoration (Annexes II and III).
- Directive 2008/56/EC (MSFD) and Commission Decision (EU) 2017/848; Directive 2000/60/EC (WFD).
- Tsiamis, K. et al. (2019). Non-indigenous species refined national baseline inventories: a synthesis in the context
  of the European Union's Marine Strategy Framework Directive. *Marine Pollution Bulletin* 145: 429–435.
  https://doi.org/10.1016/j.marpolbul.2019.06.012
- Gubbay, S. et al. (2016). European Red List of Habitats. Part 1: Marine habitats. European Commission.
- OSPAR Commission (2008, revised 2021). Descriptions of habitats on the OSPAR List of threatened and/or declining
  species and habitats (Agreement 2008-07).
- ICES (2026). Fishing abrasion (swept-area ratio), ICES Advice sr.2026.12. https://doi.org/10.17895/ices.advice.34041483
