# BAT-Viewer: species and habitats of a marine Natura 2000 site (prototype)

**Status: prototype (PLAN.md Phase P), version 0.1.0, for approval.** See [PROTOTYPE.md](PROTOTYPE.md) for what works,
what is planned and what needs a decision, [PLAN.md](PLAN.md) for the full design, [VALIDATION.md](VALIDATION.md)
for the test results and [REPORT.md](REPORT.md) for how it was built.

For one marine Natura 2000 site and a year range, BAT-Viewer:

- reports the species recorded in the site (OBIS and GBIF, cleaned, deduplicated and resolved to WoRMS);
- reports the EUNIS habitat types mapped by EUSeaMap 2025, with their area and their possible Annex I types;
- compares the species with EU and regional lists (Habitats and Birds Directives, OSPAR, HELCOM, Barcelona),
  the Union list of invasive alien species, and the marine non-indigenous species in WoRMS/WRiMS;
- compares the species with characteristic / key species of the mapped habitats;
- reports how complete and reliable the records are.

The results feed a policy brief (BAT-Policy) and an interactive dashboard with a brief PDF.

It has three parts:

| Part | What it does | Image |
|---|---|---|
| `site_viewer.py` | Analysis: tables, map layers, `dashboard.json`, `summary.json` | `bmd-bat-viewer:0.1.0` (Python) |
| BAT-Policy `policy_aggregator.py --viewer` | Writes the site's policy brief (`brief.json`, `brief.md`) | `bmd-bat-policy:1.0.0` |
| `ui/render_ui.R` | Renders the site dashboard (one self-contained HTML file), the brief PDF and the site picker (R, leaflet, Quarto) | `bmd-bat-viewer-ui:0.1.0` |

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

Checked on 2026-12-15.

| Source | Use | Access | Licence |
|---|---|---|---|
| EEA Natura 2000 (end-2023 release), marine sites | Site polygons and the site picker: 356 marine sites bundled in `data/sites/` (copied from BAT-SDM_MPAEU). Other codes are looked up in the EMODnet Human Activities WFS `emodnet:natura2000areas`. | Bundled; WFS `https://ows.emodnet-humanactivities.eu/wfs` | EEA standard re-use policy |
| OBIS API v3 | Occurrence records, keyed by WoRMS AphiaID | `https://api.obis.org/v3/occurrence` | Per dataset (CC0 / CC BY / CC BY-NC) |
| GBIF occurrence search API (download API with an account) | Occurrence records | `https://api.gbif.org/v1/occurrence/search` | Per dataset; cite the GBIF download DOI when the download API is used |
| WoRMS REST | Accepted names and AphiaIDs, environment flags (marine, brackish), WRiMS alien status per locality | `https://www.marinespecies.org/rest` | CC BY 4.0 |
| EMODnet Seabed Habitats EUSeaMap 2025 | EUNIS 2019 habitat polygons with biozone and substrate (layer `eusm2025_eunis2019_200` by default) | WFS `https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs` | CC BY 4.0 |
| EEA EUNIS 2022 marine ↔ Annex I crosswalk | Annex I candidates (the crosswalk has **no relationship types**) | Bundled copy from BAT-LIST (R package `eunis.habitats` 0.1.0) | CC0 |
| EU protected marine species | Habitats Directive, Birds Directive, OSPAR, HELCOM and Barcelona listings | Bundled copy of BAT-LIST `eu_protected_marine_species.csv` | see BAT-LIST |
| Union list of invasive alien species | IAS flag | INBO/TrIAS GBIF checklist `79d65658-526c-4c78-9d24-1870d67f8439`, matched to WoRMS (`data/ias_union_list.csv`) | CC0 |
| Characteristic / key species | Characteristic species match | Key species of protected habitat types in BAT-LIST, merged without duplicates (`data/characteristic_species.csv`) | see BAT-LIST |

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
| Modules | `--modules` | `VIEWER_MODULES` | list | `hd_bd,ias` | `hd_bd`, `ias`, `msfd`, `wfd`, `nrl`, `gbf` | Policy modules; `msfd`, `wfd`, `nrl`, `gbf` are planned and only give a warning |
| EUSeaMap level | `--eusm-level` | `VIEWER_EUSM_LEVEL` | str | `200` | `full`, `200`, `400`, `800` | EUSeaMap WFS generalisation level |
| Max uncertainty | `--max-uncertainty-m` | `VIEWER_MAX_UNCERTAINTY_M` | float | 100 | > 0, or `auto` (= 100 until PLAN.md Q5 is answered) | Records with a smaller coordinate uncertainty are linked to a habitat |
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
[.env.example](.env.example). `GBIF_USER`, `GBIF_PWD` and `GBIF_EMAIL` enable the GBIF download API for sites with
more than 100,000 GBIF records. Without them, such a site stops with exit 2 and a clear message. The values are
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
| `habitat_annex1.csv`, `annex1_types.csv` | Crosswalk per EUNIS class (single candidate / ambiguous / unresolved, parent code used); area per Annex I type (single and maximum) |
| `habitat_species.csv` | Species per EUNIS class (linked records) |
| `characteristic_species.csv`, `characteristic_summary.csv` | Characteristic / key species of the mapped classes: recorded in the site and in the class |
| `ias_species.csv`, `nis_species.csv` | Union-list species; marine non-indigenous species (alien in the site's region per WoRMS/WRiMS, or alien elsewhere), first/last year, new in the last 6 years |
| `coverage.csv`, `cleaning_log.csv` | Records and species per year and source; records removed per cleaning step |
| `occurrences.csv` | Cleaned records with the EUNIS class they are linked to |
| `layers/*.geojson` | Map layers: site, EUSeaMap habitats (simplified), records (aggregated per species and ~100 m cell above 20,000 records) |
| `overview.png` | Quick-look map |
| `dashboard.json` | Everything the UI shows |
| `summary.json`, `summary.csv` | Parameters, sources with queries and counts, KPIs, cleaning log, module status, warnings |
| `sources/` | With `--save-sources`: site, OBIS and GBIF records, EUSeaMap polygons, WoRMS answers |

## Build and run

From `src/BAT-Viewer`:

```powershell
docker build -t bmd-bat-viewer:0.1.0 .
```

```powershell
docker build -f ui/Dockerfile -t bmd-bat-viewer-ui:0.1.0 .
```

```powershell
docker build -t bmd-bat-policy:1.0.0 ../BAT-Policy
```

Online run for one site:

```powershell
docker run --rm --name bmd-bat-viewer -v ${PWD}/output:/output --env-file .env bmd-bat-viewer:0.1.0 --site NL2008001 --start-year 2000 --end-year 2025 --save-sources true --output-dir /output/NL2008001
```

Offline run on the bundled sample (saved inputs of a real run):

```powershell
docker run --rm --network none --name bmd-bat-viewer -v ${PWD}/output:/output bmd-bat-viewer:0.1.0 --site DE1123491 --start-year 2020 --end-year 2024 --sources-dir /app/data/sample/DE1123491 --output-dir /output/sample
```

Environment variables only (how Argo/NaaVRE run it):

```powershell
docker run --rm --name bmd-bat-viewer -e VIEWER_SITE=NL2008001 -e VIEWER_START_YEAR=2010 -v ${PWD}/output:/output bmd-bat-viewer:0.1.0
```

Policy brief, then the UI (dashboard, brief PDF, site picker):

```powershell
docker run --rm --network none --name bmd-bat-policy -v ${PWD}/output:/runs bmd-bat-policy:1.0.0 --viewer NL2008001=/runs/NL2008001 --output-dir /runs/policy
```

```powershell
docker run --rm --network none --name bmd-bat-viewer-ui -v ${PWD}/output:/runs bmd-bat-viewer-ui:0.1.0 --viewer=NL2008001=/runs/NL2008001 --briefs=/runs/policy --output=/runs/ui
```

## Tests

- `tests/test_unit.py`: 26 offline unit tests. Run them with:

  ```powershell
  docker run --rm --network none --entrypoint python bmd-bat-viewer:0.1.0 -m pytest -q /app/tests/test_unit.py
  ```

- `tests/validate_outputs.py`: independent checks. It recomputes the areas in another projection, recounts the
  species and years from `occurrences.csv`, checks the cleaning log, and checks the brief, the dashboard tabs, the
  embedded PDF and the site picker. With `--online` it also asks the services for their counts again.
- `run_validation.sh` (Git Bash): runs all of the above, plus the real runs and the error cases. Results are in
  [VALIDATION.md](VALIDATION.md).

## Files

| File | Role |
|---|---|
| `site_viewer.py` | The analysis tool (settings block at the top) |
| `build_reference_data.py` | Builds `data/` (site catalogue, regions, list copies, Annex I names, Union list, characteristic species) |
| `ui/render_ui.R`, `ui/site_dashboard.qmd`, `ui/brief.qmd`, `ui/site_picker.qmd`, `ui/site_map.R`, `ui/assets/` | The UI (R, leaflet, Quarto; modelled on BAT-Output; the map behaviour comes from `docs/DOCS-marine_natura2000_extents_summary.html`) |
| `Dockerfile`, `ui/Dockerfile`, `requirements.txt`, `.dockerignore` | Images |
| `site_viewer.drawio` (+ PNG per tab) | Run-flow diagram (tab 1) and simplified overview for reports (tab 3) |
| `PLAN.md`, `PROTOTYPE.md`, `REPORT.md`, `VALIDATION.md`, `DESCRIPTION.md` | Documentation |
| `tests/`, `run_validation.sh` | Tests and validation |
| `data/` | Bundled reference data and the offline sample ([data/SOURCE.md](data/SOURCE.md)) |
| `.env.example` | Credentials template (copy to the git-ignored `.env`) |

## Caveats

- **Presence-only data.** Absence from the records is not absence from the site. Sampling effort differs between
  years, areas and taxa; the Data quality tab shows it.
- **Annex I.** The EEA crosswalk has no relationship types (PLAN.md Q4). A "single candidate" is the only Annex I
  type listed for a EUNIS class, not a confirmed occurrence. Offshore classes (e.g. MD52) have no Annex I entry,
  although offshore sandbanks can be 1110. Landform-defined types (1130, 1150, 1160, 8330) cannot be inferred.
- **Non-indigenous species.** The regional status depends on how WoRMS names localities. The tool matches the
  IHO sea, the MSFD subregion's localities and the country's EEZ, not ocean-wide names. Some WRiMS "Alien" records
  are debated (PROTOTYPE.md finding 9). "First year" is the first record in the period, not the year of arrival.
- **Characteristic species.** The only machine-readable source available now is mostly Mediterranean. North Sea and
  Baltic sites get few or none until Phase 1 adds the EUNIS 2022 descriptions, HELCOM HUB and OSPAR.
- **Habitat linking** uses records with coordinate uncertainty below 100 m only. Many records have no uncertainty
  value, so the linked share is small.
- **Large sites.** A site with more than 100,000 GBIF records (e.g. the Wadden Sea, about 13 million) needs GBIF
  credentials. The download-API code path is written but untested (no account, PLAN.md Q7).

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
