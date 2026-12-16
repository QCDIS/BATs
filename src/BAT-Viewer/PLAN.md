# BAT-Viewer: plan (marine Natura 2000 sites)

**Status:** plan, revised 2026-12-15. It now includes the decisions on the open questions (section 12).
**Phase P (the prototype, 0.1.0) was approved on 2026-12-16, and Phases 1–7 are implemented in version 0.2.0**
(implementation status in section 10). See [PROTOTYPE.md](PROTOTYPE.md) for the review decisions and
[VALIDATION.md](VALIDATION.md) for the results.

- There is **no earlier version**: BAT-Viewer is designed from scratch here (decision D1).
- The **first version is marine only** (D2).
- A **prototype is built first, for approval**, before the full build (D6, section 10).

The plan follows this repository's conventions ([new-bat skill](../../.claude/skills/new-bat/SKILL.md),
[AGENTS.md](../../AGENTS.md)). The name `BAT-Viewer` deliberately leaves out the usual `_<Source>` suffix. The
goal is a general site viewer: other realms, such as terrestrial maps, and other area types come later through the
same interfaces (D8, section 7.1).

## 1. Summary

BAT-Viewer gives an overview of the species records and mapped habitat types in **one marine Natura 2000 site**.
It combines four kinds of data:

- **Occurrence records**: OBIS and GBIF, merged and deduplicated, with species identified by WoRMS AphiaID.
- **Marine EUNIS habitat maps**: EMODnet Seabed Habitats **EUSeaMap 2025**, which covers the whole site. Survey
  maps and habitat-specific composite maps are added where they exist.
- **EU and regional reference lists**: the Habitats and Birds Directive annexes, the Union list of invasive alien
  species, the non-indigenous species lists used for MSFD Descriptor 2, the OSPAR, HELCOM and Barcelona lists, the
  Nature Restoration Regulation Annex II habitat groups and Annex III species, and the European Red Lists.
- **Crosswalks**: from EUNIS 2022 marine codes to Annex I, MSFD broad habitat types, Nature Restoration Regulation
  habitat groups and European Red List habitat types.

The results answer questions from five policy frameworks, each tied to a BMD milestone (section 2):

| Milestone | Policy framework |
|---|---|
| MS24 | IAS Regulation |
| MS25 | MSFD and WFD |
| MS26 | Habitats and Birds Directives |
| MS27 | Nature Restoration Regulation, EU Biodiversity Strategy and Kunming-Montreal GBF |

### 1.1 Architecture

BAT-Viewer has three components. The first two live in this folder; the third is an existing BAT that reads
BAT-Viewer's outputs.

1. **`site_viewer.py`** (Python, image `bmd-bat-viewer`) does all the analysis. It writes tables, GeoJSON layers,
   `summary.json`, and one `dashboard.json` that holds everything the UI shows.
2. **BAT-Policy `policy_aggregator.py`** (existing) reads the BAT-Viewer outputs and writes the **policy brief**
   for the site, as BAT-Viewer *feeds* the policy briefs (D9).
3. **The BAT-Viewer UI** (R + Quarto + leaflet, image `bmd-bat-viewer-ui`, in `ui/`) renders three things (D10):
   - the **site dashboard**: one self-contained HTML page;
   - the **site picker**;
   - the **policy brief**, both as an HTML tab and as a **PDF download** (Quarto → Typst → PDF).

   The UI is modelled on [BAT-Output](../BAT-Output/README.md): the Quarto dashboard, `render_dashboard.R` and the
   `rocker/geospatial` image. BAT-Output stays as it is, as the generic example.

```
site code + years ─► site_viewer.py ─► tables, layers, dashboard.json
                                        │
                                        ├─► BAT-Policy policy_aggregator.py ─► brief.json / brief.md
                                        │                                         │
                                        └──────────────► ui/render_ui.R ◄─────────┘
                                                         ├─ site_dashboard.html (self-contained)
                                                         ├─ brief.pdf (also embedded as a download in the dashboard)
                                                         └─ site_picker.html
```

In Argo this is a three-step workflow: `site_viewer` → `policy_aggregator` → `render_ui`.

## 2. Policy use cases and BMD milestones

Each milestone asks for a *concept to integrate use cases* for one group of policies. BAT-Viewer is the site-level
building block for all four. The table maps each milestone to the questions a site manager or reporting team asks,
the BAT outputs that answer them, and the limits of those answers. The **policy module** column names the switch
that turns that part on (`--modules`, section 4.1), so the concept for each milestone can be shown with a working
run.

### 2.1 Overview

| Milestone (month) | Policy | Use-case questions at site level | BAT-Viewer outputs | Policy module |
|---|---|---|---|---|
| **MS24** (M09) | **Regulation (EU) 1143/2014 on Invasive Alien Species** (Union list; Art. 14 surveillance, Art. 16 early detection, Art. 24 reporting) | Which Union-list IAS are recorded in the site, where and since when? Are there *new* detections in the period (early-detection signal)? Which other marine non-indigenous species occur there? | `ias_species.csv` (Union-list flag, first and last year in the site, records, locations); map layer of IAS records; first-detection timeline | `ias` |
| **MS25** (M11) | **MSFD 2008/56/EC** (D1 biodiversity, D2 non-indigenous species, D6 seafloor integrity; Commission Decision (EU) 2017/848 criteria) and **WFD 2000/60/EC** (coastal and transitional water bodies) | Which MSFD species groups (birds, mammals, reptiles, fish, cephalopods) and broad habitat types are in the site? How many NIS, and how many new ones per 6-year cycle (D2C1)? What extent of each broad habitat type is there, and how much of it is physically disturbed (D6C1–C5 context)? Which WFD water bodies overlap the site, and what is their ecological status and the status of their biological quality elements? | `msfd_species_groups.csv`, `msfd_broad_habitats.csv` (extent per broad habitat type), `nis_species.csv` (D2 trend per 6-year cycle), `wfd_water_bodies.csv` (overlap and status) | `msfd`, `wfd` |
| **MS26** (M13) | **Habitats Directive 92/43/EEC** (Annex I/II/IV/V; Art. 17 reporting) and **Birds Directive 2009/147/EC** (Annex I; Art. 4 SPAs; Art. 12 reporting) | Which Annex II/IV/V species and Annex I birds are recorded, and when were they last recorded? Which Annex I habitat types does the mapped EUNIS imply (definite, ambiguous or unresolved)? Do the records agree with the site's **Standard Data Form**, i.e. the species and habitats the Member State reported for the site? | `species_conservation.csv`, `habitat_annex1.csv`, `sdf_comparison.csv` (reported and recorded / reported, not recorded / recorded, not reported) | `hd_bd` (on by default) |
| **MS27** (M18) | **Nature Restoration Regulation (EU) 2024/1991** (Art. 5 marine ecosystems, Annex II habitat groups, Annex III species), **EU Biodiversity Strategy 2030** (30 % protected, 10 % strictly protected) and **Kunming-Montreal GBF** (Targets 2, 3, 4, 6, 21) | What area of each Annex II habitat group (seagrass beds, macroalgal forests, shellfish beds, maerl beds, sponge/coral/coralligenous beds, vents and seeps, soft sediments) does the site hold? Which Annex III species are recorded? How much does the site add to the national 30 % / 10 % targets? Which GBF headline and component indicators can be computed at site level? | `nrl_habitat_groups.csv`, `nrl_species.csv`, `targets_contribution.csv`, `gbf_indicators.csv` | `nrl`, `gbf` |

### 2.2 Indicators per framework

Every indicator below carries a **confidence note** in the output. Occurrence data are presence-only, and the
habitat maps are modelled, so most indicators are "evidence of presence" or "mapped extent", not status
assessments. The dashboard and the brief state this next to each number.

**IAS Regulation (MS24)**

- Number of Union-list species recorded in the period.
- First year each was recorded in the site.
- New detections in the last 6 years.
- Records within each EUNIS habitat type.
- The Union list holds only a few marine and brackish species. The `ias` module therefore always reports the
  **wider marine NIS list** (section 3.5) alongside it, labelled separately.

**MSFD (MS25)**

- *D1*: species per MSFD species group, and Annex/convention-listed species per group.
- *D2*: number of NIS, and NIS first recorded per assessment cycle (2012–2017, 2018–2023, 2024–2029). This is the
  site analogue of criterion D2C1. It depends on sampling effort, which the output reports beside it.
- *D6*: extent (km², %) per MSFD broad habitat type, from the EUSeaMap MSFD broad habitat type attribute. As
  context, the share of each broad habitat type under fishing abrasion (ICES swept-area ratio), if the optional
  pressure layer is enabled.

**WFD (MS25)**

- Coastal and transitional water bodies overlapping the site, with their ecological and chemical status.
- Status of the biological quality elements: phytoplankton, macroalgae, angiosperms, benthic invertebrates, and
  fish in transitional waters.
- Records of species used in those quality elements, e.g. *Zostera*, *Posidonia* and fucoids for angiosperms and
  macroalgae.

**Habitats and Birds Directives (MS26)**

- Annex species recorded, with the last year recorded and "recent" (within one 6-year reporting cycle).
- Annex I area: definite and maximum.
- Standard Data Form agreement.
- Art. 17 context: the conservation status of each recorded species and habitat in the marine biogeographic region
  (latest EEA Art. 17 dataset).

**Nature Restoration Regulation, Biodiversity Strategy and GBF (MS27)**

- Area per Annex II habitat group.
- Annex III species recorded.
- Site area as a share of the Member State's marine area and of its marine Natura 2000 network, plus strict
  protection status where available (CDDA/WDPA IUCN category).
- GBF indicators at site level:
  - Target 3 (protected-area coverage, context);
  - Target 4 / headline A.3 (species threatened on the European Red List, and Red List-category mix);
  - Target 6 (NIS establishment per period);
  - Target 2 (extent of the Nature Restoration Regulation habitat groups that can be restored);
  - Target 21 (data coverage and gaps).

### 2.3 Delivery per milestone

**The prototype comes first** (section 10, Phase P). It shows the core and one complete policy module (`ias`, the
earliest milestone, MS24) end to end: dashboard, brief and PDF. The other modules appear as tabs that describe
their planned content. After approval, each milestone gets its module.

| Milestone | Concept deliverable from this BAT |
|---|---|
| MS24 | Prototype with the `ias` module, on 2 sites; use-case description |
| MS25 | The `msfd` and `wfd` modules; mapping of BAT outputs to Decision 2017/848 criteria and to WFD quality elements |
| MS26 | The `hd_bd` module, comparison with the Standard Data Form, and Art. 17 context |
| MS27 | The `nrl` and `gbf` modules; the crosswalk to the Nature Restoration Regulation habitat groups; site contribution to the 30/10 targets |

## 3. Data sources (marine)

Every endpoint must be verified before coding, and the check date recorded in the README (new-bat step 3). Sources
marked **reused** are already in use and verified in this repository. Sources that need an account or a token are
marked 🔑 (section 4.2).

### 3.1 Site

| Source | Use | Access | Licence | Notes |
|---|---|---|---|---|
| EEA Natura 2000 end-of-year dataset, marine sites via the EMODnet Human Activities WFS `emodnet:natura2000areas` | Site polygon, name, type (SPA/SCI/SAC), release date | WFS, **reused** from [BAT-Policy `fetch_aois.py`](../BAT-Policy/fetch_aois.py) | EEA standard re-use policy | Marine sites only. That fits the first version. |
| 356 marine Natura 2000 AOIs bundled in [BAT-SDM_MPAEU `data/aoi/`](../BAT-SDM_MPAEU/data/aoi/aois.csv) | Offline site polygons, and the **site picker** list | Local GeoJSON, **reused** | as above | Rebuild with `build_aois.py` when the Natura 2000 release changes |
| EEA Natura 2000 tabular database (Standard Data Forms: `SPECIES`, `OTHERSPECIES`, `HABITATS` tables) | Species and habitats the Member State reported for the site (MS26) | EEA download (CSV/MS Access/GPKG) | EEA re-use policy | New. Bundle a marine-site extract. |
| CDDA / WDPA (Protected Planet) | Overlapping national designations and IUCN management category, for strict protection (MS27) | EEA CDDA download (no account); WDPA API 🔑 (token) | CDDA: EEA; WDPA: non-commercial terms | Optional, after the prototype. The CDDA download alone may be enough; the WDPA token is only needed if it isn't. |

### 3.2 Occurrences

| Source | Use | Access | Licence | Notes |
|---|---|---|---|---|
| **OBIS** API v3 (`/occurrence`, `geometry`, `startdate`/`enddate`) | Primary marine occurrences, already keyed by AphiaID. Includes EMODnet Biology, ESAS seabirds-at-sea, ICES surveys and many monitoring datasets. | **Reused** from [BAT-temporal_trends](../BAT-temporal_trends/README.md) (paging, time limits, `--max-records`); no account | Per dataset: CC0 / CC BY / CC BY-NC | Has `depth`, `minimumDepthInMeters`, quality flags (`flags`, `dropped`) |
| **GBIF** search API (no account, ≤ 100,000 records per query); download API 🔑 (GBIF account, for larger sites and a citable DOI) | Additional records (citizen science, national portals, seabird and mammal data) | **Reused** from BAT-temporal_trends | Per dataset; cite the download DOI | Map GBIF keys to AphiaID through the WoRMS name match, or the bundled lookup |
| User Darwin Core file | Monitoring data not published to OBIS or GBIF (national MSFD/WFD monitoring) | `--occurrences` | User's | Same cleaning steps |

**Deduplication:** many OBIS datasets are also published to GBIF. Records are deduplicated:

1. by `occurrenceID` + dataset (DOI or IPT resource);
2. then by AphiaID + event date + coordinates rounded to 4 decimals.

Both counts, before and after, are reported.

### 3.3 Habitats

| Source | Use | Access | Licence | Notes |
|---|---|---|---|---|
| **EMODnet Seabed Habitats EUSeaMap 2025** (`emodnet_view:eusm2025_eunis2019_{full,200,400,800}`) | Habitat classes covering the whole site: EUNIS 2019 marine codes, MSFD broad habitat types, biological zone, substrate, energy; per-polygon confidence | WFS, **reused** from [BAT-marine_habitat_diversity](../BAT-marine_habitat_diversity/README.md) | CC BY 4.0 (EMODnet) | Modelled broad-scale map. Its native resolution sets the threshold for linking records (open question Q5). |
| EMODnet Seabed Habitats **survey maps** (EUNIS-classified habitat maps from surveys) | More detailed habitat polygons where surveyed; a second opinion next to EUSeaMap | EMODnet WFS/download (verify layer names) | Per dataset (mostly CC BY) | Partial coverage. Report the share of the site covered. |
| EMODnet Seabed Habitats **composite and habitat-specific maps**: Annex I types (e.g. 1110, 1170, 1180), OSPAR threatened habitats, seagrass, *Posidonia*, kelp and macroalgal forests, maerl, coralligenous, sea pens and burrowing megafauna | Direct evidence for Annex I, Nature Restoration Regulation habitat groups and OSPAR habitats, independent of the EUNIS crosswalk | EMODnet WFS/download (verify) | CC BY 4.0 / per dataset | Key source for MS26 and MS27. Kept apart from crosswalk-derived areas. |
| EMODnet Bathymetry DTM | Depth per record; depth check against the biological zone; marine base layer (WMS) in the UI | WCS/WMS, **reused** from BAT-marine_habitat_diversity | CC BY 4.0 | |
| ICES fishing abrasion (swept-area ratio, c-squares) | D6 physical disturbance context | ICES spatial data service (verify) | ICES data policy | Optional pressure layer. Context only, not an assessment. |

The Si-Moussi et al. (2025) and GeoPl@ntNet terrestrial EUNIS maps are **not part of the first version** (D2).
The habitat-source interface (section 7.1) leaves room for them (section 11).

### 3.4 Water bodies (WFD)

| Source | Use | Access | Licence | Notes |
|---|---|---|---|---|
| EEA WISE WFD reference spatial datasets (coastal and transitional water bodies, latest RBMP reporting cycle) | Water bodies overlapping the site | EEA download / Discomap service (verify) | EEA re-use policy | Coastal waters reach 1 nautical mile (12 nm for chemical status). Offshore sites have no WFD overlap, and the output says so. |
| EEA WISE WFD database (status per water body and quality element) | Ecological and chemical status, biological quality element status | EEA download (verify table names) | EEA re-use policy | Bundle the extract for the water bodies of the marine Natura 2000 sites |

### 3.5 Reference lists

| List | Source | Status in repository | Notes |
|---|---|---|---|
| EU-protected marine species (HD II/IV/V, BD I, OSPAR, Barcelona II/III, HELCOM Red List, Reg. 2019/1241) | [BAT-LIST `eu_protected_marine_species.csv`](../BAT-LIST-Species_Habitats/README.md) (406 taxa, AphiaID/GBIF/OBIS/COL ids) | **Exists.** Bundle and sync via `bundled-data-sync`. | Seabirds also come from `eu_directives.csv` (BD Annex I/II/III, all realms) |
| Protected marine habitat types with EUNIS 2022 codes | BAT-LIST `eu_protected_marine_habitats.csv` (314 types) | **Exists** | The HD Annex I ↔ EUNIS crosswalk covers top-level codes only (section 6.5) |
| EUNIS 2022 marine ↔ Annex I crosswalk (EEA) | BAT-LIST `raw/eunis/` (R package `eunis.habitats`) | **Exists** | Relationship types are unknown (Q4, checked in Phase 1) |
| **Union list of IAS** (Reg. 1143/2014 and its implementing regulations, latest update) | EUR-Lex; EASIN Union-list service | **New.** Add the `ias_union_list` column to BAT-LIST `build_eu_directives.py`. | Few marine and brackish species. Record the implementing regulation and date. |
| **Marine NIS list** (MSFD D2) | EASIN catalogue (marine flag); **WRiMS** (World Register of Introduced Marine Species, AphiaID-keyed, per region); AquaNIS; JRC MSFD D2 baseline list (Tsiamis et al. 2019/2020) | **New.** Build in BAT-LIST with WoRMS/WRiMS ids. | WRiMS gives an introduced/native status per marine region. Use it so that a species is only flagged as non-native in the region where it is introduced. |
| **Nature Restoration Regulation Annex II** habitat groups (marine, with EUNIS codes) and **Annex III** marine species | EUR-Lex, Reg. (EU) 2024/1991 | **New.** Transcribe into BAT-LIST with a validation script, like the directive annexes. | Annex II lists the EUNIS codes per habitat group, so the area can be derived directly from the EUNIS map |
| **European Red List of Habitats**, marine (Gubbay et al. 2016) | EEA/EC; EUNIS-coded | New | Flag threatened marine habitat types in the site |
| **European Red List of species** (marine fishes, Nieto et al. 2015; other groups) and HELCOM Red List | IUCN / EC European Red List; HELCOM | Partly in BAT-LIST (HELCOM) | Fills the dashboard's `iucn_category` field |
| **Characteristic species per marine EUNIS habitat**: a combination of sources, without duplicate species (D3) | See below | New: `build_reference_data.py` → `data/characteristic_species.csv` | Section 3.5.1 |
| MSFD species groups (D1: birds, mammals, reptiles, fish, cephalopods) | Commission Decision 2017/848 Annex, mapped from WoRMS taxonomy | New, derived from the taxonomy | |

#### 3.5.1 Characteristic species: combined list without duplicates

Marine EUNIS has no statistically derived diagnostic, constant and dominant species lists like the terrestrial
ones (Chytrý et al. 2020). BAT-Viewer therefore **combines** the available sources into one list, with **one row
per EUNIS code and species**.

**Sources**

| Source | Where it applies | Role label |
|---|---|---|
| EUNIS 2022 marine habitat descriptions (EEA): characteristic species named in the habitat factsheets | All EU seas | `characteristic` |
| BAT-LIST key species of protected habitat types, attached to their EUNIS codes | Through the HD / Barcelona EUNIS codes | `key` |
| HELCOM HUB biotope descriptions (characteristic taxa), through a HUB → EUNIS crosswalk | Baltic Sea sites only | `characteristic` |
| Barcelona Convention reference list of marine habitat types (characteristic species) | Mediterranean sites only | `characteristic` |
| OSPAR threatened and declining habitat definitions (typical species) | OSPAR area sites only | `typical` |

**Merge rules**

1. Resolve every name to the **accepted WoRMS AphiaID**. Infraspecific taxa are folded into their species. Names
   that do not resolve are listed in a `unmatched` report, not dropped silently.
2. Merge on **(EUNIS code, AphiaID)**. A species named by several sources becomes **one row**, with:
   - `sources`: all source names, `;`-separated;
   - `roles`: all role labels;
   - `n_sources`: the number of sources.
3. **No duplicates across EUNIS levels.** A species is stored once, at the most general EUNIS level where a source
   lists it (`listed_at`). When a site has, say, MB232, the species of MB2, MB23 and MB232 all apply, and each is
   counted once.
4. Genus-level entries stay at genus level (`rank = genus`). They count as matched by any species of that genus,
   but they are not counted again when the same genus also has a species-level entry.
5. Regional sources only apply to sites in their region (`region` column), so a Baltic HUB species is never
   "expected" in a Mediterranean site.

**Output:** the match table reports `n_expected` (unique species after merging), `n_recorded` and the share
recorded, per EUNIS class and per site. A source column lets users filter to one source.

### 3.6 Optional: expected species (after the prototype)

Published MPA Europe SDMs, through [BAT-SDM_MPAEU](../BAT-SDM_MPAEU/README.md). The output lists protected species
with suitable habitat in the site but no record in the period. That separates **data gaps** from likely absence.

## 4. Inputs

### 4.1 Parameters

Every parameter is a CLI flag and an environment variable with the prefix `VIEWER_`. CLI overrides env, env overrides
the default.

| Name | CLI flag | Env var | Type | Default | Description |
|---|---|---|---|---|---|
| Site | `--site` | `VIEWER_SITE` | str | required | Marine Natura 2000 site code, e.g. `NL2008001` |
| Start year | `--start-year` | `VIEWER_START_YEAR` | int | `2000` | First year of records (inclusive) |
| End year | `--end-year` | `VIEWER_END_YEAR` | int | current year | Last year (inclusive) |
| Occurrence sources | `--sources` | `VIEWER_SOURCES` | list | `obis,gbif` | `obis`, `gbif`, or a path to a Darwin Core file |
| Policy modules | `--modules` | `VIEWER_MODULES` | list | `hd_bd,ias,msfd,wfd,nrl,gbf` | Turns the parts in section 2 on or off. Prototype: `hd_bd,ias`. |
| Habitat maps | `--habitat-maps` | `VIEWER_HABITAT_MAPS` | list | `euseamap,survey,composite` | Marine habitat sources (section 3.3) |
| Max uncertainty for habitat linking | `--max-uncertainty-m` | `VIEWER_MAX_UNCERTAINTY_M` | float/`auto` | `100` until Q5 is answered, then `auto` | Records with a lower coordinate uncertainty are linked to a habitat |
| Missing uncertainty | `--missing-uncertainty` | `VIEWER_MISSING_UNCERTAINTY` | `exclude`/`include` | `exclude` | How to treat records without an uncertainty value |
| Depth check | `--depth-check` | `VIEWER_DEPTH_CHECK` | bool | `true` | Flag records whose depth conflicts with the bathymetry or the biological zone |
| Pressure layer | `--pressures` | `VIEWER_PRESSURES` | bool | `false` | Add ICES fishing abrasion as D6 context |
| Max records | `--max-records` | `VIEWER_MAX_RECORDS` | int | `200000` | Hard limit, never truncated silently |
| Occurrence file | `--occurrences` | `VIEWER_OCCURRENCES` | path | — | Local Darwin Core Archive or CSV |
| Site polygon file | `--site-geometry` | `VIEWER_SITE_GEOMETRY` | path | — | Local GeoJSON. Default: the bundled marine AOI, then the WFS. |
| Timeout | `--timeout` | `VIEWER_TIMEOUT` | int (s) | `120` | Per-request timeout; retries with back-off |
| Save sources | `--save-sources` | `VIEWER_SAVE_SOURCES` | bool | `false` | Save downloaded inputs so the run can be repeated offline |
| List sites | `--list-sites` | — | flag | — | Print the marine site catalogue and exit (feeds the site picker) |

### 4.2 Credentials (`.env`)

It is not yet known whether the BMD runs need accounts (Q7). Only two sources can need one, and neither is needed
for the prototype sites:

| Variable | Used for | Needed when | How to get it |
|---|---|---|---|
| `GBIF_USER`, `GBIF_PWD`, `GBIF_EMAIL` | GBIF **download API** | A site has more than 100,000 GBIF records, or a citable GBIF download DOI is wanted. Without them, the search API is used, and larger sites stop with exit 2 and a clear message. | Free account at gbif.org |
| `WDPA_API_TOKEN` | Protected Planet (WDPA) API, for strict-protection status (MS27) | Only if the EEA CDDA download is not enough | Token request at api.protectedplanet.net |

**Template.** [`.env.example`](.env.example) is committed and lists the variables with empty values. Copy it to
`.env`, which the root `.gitignore` already ignores, and fill in what you have.

- **Docker:** pass the file with `docker run --env-file .env …`.
- **Argo:** use a Kubernetes Secret.

**Handling rules**

- The variable names follow the GBIF client convention (`pygbif`), so other tools read them too.
- `site_viewer.py` never logs or writes the values. `summary.json` only records `gbif_credentials: true/false`
  and the download DOI.

## 5. Outputs

All files go to `--output-dir`.

### 5.1 Analysis outputs (`site_viewer.py`)

| File | Content |
|---|---|
| `species_inventory.csv` | One row per accepted AphiaID, with:<ul><li>GBIF key, name, WoRMS taxonomy, MSFD species group, `isMarine`/`isBrackish`;</li><li>records per source (OBIS/GBIF);</li><li>first and last year, records linked to a habitat.</li></ul> |
| `species_conservation.csv` | Species with any listing flag (HD, BD, OSPAR, HELCOM, Barcelona, Nature Restoration Regulation Annex III, Red List), with the last year recorded and a "recent" flag |
| `habitat_area.csv` | Per EUNIS class and per map: area in km², share of the site, mean EUSeaMap confidence, MSFD broad habitat type, biological zone |
| `habitat_annex1.csv` | EUNIS → Annex I with the match class (section 6.5), the definite and the maximum area, and the area from the composite Annex I maps where they exist |
| `habitat_species.csv` | Linked records per EUNIS class and species |
| `characteristic_species.csv` | The merged list (section 3.5.1) per mapped class, with recorded yes/no, records and last year |
| `coverage.csv` | Records and species per year and per source; the cleaning log; uncertainty and depth-check results; share of cells with a record; top datasets; licence mix |
| `layers/*.geojson` | Display layers, simplified for the web map (section 8.2): site boundary, habitat polygons per source, occurrence points |
| `occurrences.csv` | Cleaned records |
| `dashboard.json` | Everything the UI shows (section 8.3) |
| `summary.json` / `summary.csv` | Parameters, sources, versions, licences, OBIS/GBIF query URLs and download DOIs, KPIs per module, warnings |

### 5.2 Outputs per policy module

| Module | Files |
|---|---|
| `ias` | `ias_species.csv` (Union list), `nis_species.csv` (wider marine NIS, with WRiMS regional status), first-detection timeline |
| `msfd` | `msfd_species_groups.csv`, `msfd_broad_habitats.csv`, `nis_per_cycle.csv`, optional `d6_pressure.csv` |
| `wfd` | `wfd_water_bodies.csv`: overlap area and share, ecological and chemical status, biological quality element status, and records of quality-element taxa |
| `hd_bd` | `sdf_comparison.csv`, `art17_context.csv` |
| `nrl` | `nrl_habitat_groups.csv` (area per Annex II group, from the crosswalk and from habitat-specific maps), `nrl_species.csv` |
| `gbf` | `gbf_indicators.csv`, `targets_contribution.csv` |

### 5.3 Policy brief (BAT-Policy) and UI outputs

| File | Written by | Content |
|---|---|---|
| `brief.json`, `brief.md` | BAT-Policy `policy_aggregator.py`, with a new input `--viewer-dir` | One-page site brief: key findings per policy framework, indicators with confidence notes, data gaps, sources |
| `site_dashboard.html` | `ui/render_ui.R` | Self-contained dashboard (section 8) with a **Policy brief** tab and a **Download PDF** button |
| `brief.pdf` | `ui/render_ui.R` (Quarto, `format: typst`) | The brief as a print-ready PDF (2–4 pages: summary, maps, tables, sources). It is also embedded in the dashboard, so the download works offline. |
| `site_picker.html` | `ui/render_ui.R` | Map and searchable table of the marine sites (section 8.1) |

**Exit codes**

- `site_viewer.py`:
  - `0` ok;
  - `1` other error;
  - `2` invalid input (including too many records without GBIF credentials);
  - `3` not found: unknown site code, or a site with no marine part.

  Zero records, or no WFD overlap, gives a warning, not an error.
- `render_ui.R` uses BAT-Output's codes:
  - `0` ok;
  - `1` usage error;
  - `2` invalid JSON;
  - `3` render failed.

## 6. Method

### 6.1 Site

1. Load the bundled marine AOI, or the WFS polygon, or a user file.
2. Repair the geometry and compute the area in EPSG:3035.
3. Report the share of the site that EUSeaMap covers; land parts of coastal sites are outside the first version.

### 6.2 Occurrences

1. Query OBIS and GBIF for the site polygon (simplified for the query, then clipped exactly) and the year range.
   Never truncate: above `--max-records` or 100,000 GBIF records, use the GBIF download API when credentials are
   set (section 4.2), otherwise stop with exit 2.
2. Clean the records:
   - OBIS quality flags and GBIF issue flags;
   - zero, centroid and institution coordinates;
   - fossil and living-specimen basis of record;
   - records without a species-level taxon;
   - **WoRMS environment**: keep marine and brackish taxa; report terrestrial and freshwater taxa (e.g. land birds on
     islands) separately, not silently dropped;
   - **depth check**: record depth against EMODnet bathymetry and the biological zone, flagged not dropped.
3. Deduplicate OBIS and GBIF records (section 3.2).
4. Keep a per-step cleaning log.

### 6.3 Reference list matching

- Match on **WoRMS AphiaID** (accepted). The GBIF key is the fallback, then the accepted name.
- Listings at higher ranks and listings with population qualifiers are matched at the listed rank and flagged.
- NIS status is regional: a species counts as non-indigenous only if WRiMS or EASIN lists it as introduced in the
  MSFD region or subregion of the site.

### 6.4 Habitat extraction and area

1. Clip the EUSeaMap polygons (WFS layer chosen by the site size, as in BAT-marine_habitat_diversity), the survey
   maps and the composite maps to the site.
2. Compute the area per class in EPSG:3035, with the share of the site and the share of the mapped area. Unmapped
   area is its own row.
3. Report each map separately. Survey maps are not merged into EUSeaMap; the agreement between the maps is a
   separate output (section 11).

### 6.5 EUNIS → Annex I, the Nature Restoration Regulation, MSFD and the Red List

- **Annex I.** The classes depend on whether the crosswalk carries relationship types (Q4, checked in Phase 1).
  - **With relationship types:**
    - *definite* = exactly one Annex I type, and the relationship type "=" or "<";
    - *ambiguous* = several Annex I types, or the relationship type ">" or "#";
    - *unresolved* = no Annex I type.
  - **Without relationship types** (the fallback, used by the prototype until Q4 is answered):
    - *single candidate* = one Annex I type, labelled "relationship not verified";
    - *ambiguous* = several Annex I types;
    - *unresolved* = no Annex I type.

  Some Annex I types are defined by landform (1130 estuaries, 1150* coastal lagoons, 1160 large shallow inlets and
  bays, 8330 sea caves). They can't be inferred from EUNIS, and the output flags them as such. Where a composite
  Annex I map exists, its area is shown next to the crosswalk area, never mixed with it.
- **Nature Restoration Regulation:** Annex II gives the EUNIS codes per habitat group. Area per group = the sum of
  matching classes. Soft sediments are restricted to ≤ 1000 m depth, as in the Regulation.
- **MSFD broad habitat types:** taken from the EUSeaMap attribute.
- **Red List of Habitats:** joined on EUNIS code.

### 6.6 Linking records to habitats

A record is linked to the habitat polygon that contains it, but only when its coordinate uncertainty is below the
threshold. The threshold is 100 m until Q5 is answered; then the default becomes `auto` (the map's resolution).
Records without an uncertainty value are excluded by default. The share excluded is reported.

### 6.7 Characteristic species

Match the recorded species against the merged list (section 3.5.1). Report:

- the site-level match (recorded anywhere in the site);
- the habitat-level match (linked records only).

This is a coverage indicator, not a habitat-condition score.

### 6.8 Module calculations

Each module (section 2) is a function over the core tables and its own reference data. A module that is off, or
whose source is missing, gives a warning in `summary.json` and a tab that explains what is missing, never a failed
run.

## 7. Repository conventions applied

### 7.1 Toward a general viewer (D8)

These interfaces keep the first version marine-only but leave room to extend it:

- **Habitat sources.** Each source is a small class with `fetch(site) → polygons with a EUNIS code` and metadata
  (resolution, licence, realm). EUSeaMap, survey and composite maps come first; terrestrial maps (Si-Moussi,
  GeoPl@ntNet) can be added later without changing the core.
- **Occurrence sources.** OBIS, GBIF and Darwin Core files go through one interface.
- **Areas.** The "site" is any polygon with an id. Natura 2000 is the first catalogue; MPAs, MSFD subregions or
  user polygons can follow.
- **Reference lists.** Each list is a CSV keyed by AphiaID or EUNIS code, with a `realm` column.

### 7.2 Folder layout and conventions

| Convention | In BAT-Viewer |
|---|---|
| Files | <ul><li>`site_viewer.py` (core and modules, settings block at the top);</li><li>`build_reference_data.py` (site catalogue, SDF, WFD, crosswalks, merged characteristic species);</li><li>`ui/`: `site_dashboard.qmd`, `brief.qmd`, `site_picker.qmd`, `render_ui.R`, `assets/` (theme, logo), modelled on BAT-Output.</li></ul> |
| Code reuse | Copy, with attribution, and don't import across BATs: the OBIS/GBIF paging from BAT-temporal_trends, the EUSeaMap/EMODnet WFS and WCS readers from BAT-marine_habitat_diversity, the AOI loading from BAT-SDM_MPAEU, and the Quarto/R structure from BAT-Output. Each BAT stays self-contained. |
| Images | <ul><li>`bmd-bat-viewer:1.0.0`: `python:3.12-slim-bookworm` with GDAL wheels;</li><li>`bmd-bat-viewer-ui:1.0.0`: `rocker/geospatial:4.5.1` with Quarto (as BAT-Output) + DT + crosstalk; Typst is bundled with Quarto, so no LaTeX.</li></ul> Both run as non-root uid 1000 with `--rm --name …`. |
| Bundled data | Under `data/`:<ul><li>protected lists, IAS/NIS lists, Nature Restoration Regulation annexes and Red Lists (sync via `bundled-data-sync`);</li><li>the marine site catalogue, SDF extract, WFD extract, crosswalks and the merged characteristic species;</li><li>a `SOURCE.md` for each.</li></ul> |
| Offline sample | One small marine site under `data/sample/` (polygon, EUSeaMap clip, OBIS/GBIF records), so `--network none` runs work |
| Keys | AphiaID for species and EUNIS codes for habitats, so BAT-Policy can join BAT-Viewer outputs with the other BATs' |
| Credentials | `.env.example` (committed), `.env` (git-ignored); see section 4.2 |

## 8. UI: R, leaflet and Quarto (D10)

The UI follows BAT-Output:

- R chunks in a Quarto dashboard read `dashboard.json`;
- maps are built with R `leaflet`, tables with `DT`, charts with `ggplot2`;
- `embed-resources: true` gives a single HTML file that needs no data connection when opened. Only the basemap
  tiles load from the web.

### 8.1 Pages

**Site picker (`site_picker.html`).** A map of all marine Natura 2000 sites (clustered points, and the site
outline when zoomed in) and a searchable table (code, name, country, type, marine area). A static page cannot start
a run, so what it does depends on the deployment (Q11):

- **Prototype:** sites that have a rendered dashboard link to it. For any other site, the picker shows the site
  code and the ready-to-copy run command.
- **Later:** a Quarto/Shiny page (`server: shiny`) or the Argo/NaaVRE form starts the run. That needs a server;
  the decision is part of the prototype review.

**Site dashboard (`site_dashboard.html`) tabs:**

1. **Site overview**: KPIs, site map, and data coverage at a glance.
2. **Habitats**: EUNIS maps (EUSeaMap, survey and composite maps, each switchable), area tables, Annex I and
   Nature Restoration Regulation habitat groups.
3. **Species**: inventory; conservation-relevant species with the last year recorded; characteristic species.
4. **Invasive & non-indigenous species** (MS24).
5. **MSFD & WFD** (MS25).
6. **Habitats & Birds Directives** (MS26): Standard Data Form comparison and Art. 17 context.
7. **Restoration & global targets** (MS27): Nature Restoration Regulation habitat groups and species, and GBF
   indicators.
8. **Policy brief** (D9): the brief from BAT-Policy shown as HTML, with a **Download PDF** button. The PDF is
   embedded as a data URI, so the download works offline.
9. **Data quality**.
10. **About**: methods, sources, licences, citations and caveats.

Each table has CSV and Excel download buttons. In the prototype, tabs 5–7 show their planned content and outputs
instead of results.

### 8.2 Map display: reuse from `docs/DOCS-marine_natura2000_extents_summary.html` in R leaflet

[DOCS-marine_natura2000_extents_summary.html](../../docs/DOCS-marine_natura2000_extents_summary.html) has a
working Leaflet map with:

- clustered Natura 2000 **site points**;
- **site and habitat polygons** that appear when the user zooms in;
- the repository's study areas (Dogger Bank NL2008001/DE1003301, Cap de Creus ESZZ16001, the Iroise AOI, the
  North Sea box).

Its behaviour is rebuilt in **R leaflet**, using R's own functions wherever they exist. The small remainder goes
into `htmlwidgets::onRender()` JavaScript, taken from the HTML file.

#### What to reuse

The line numbers refer to the HTML file's inline `<script>`, as of 2026-12-02.

| Pattern in the HTML file | Lines | R leaflet / Quarto equivalent |
|---|---|---|
| Leaflet 1.9.4 + Leaflet.markercluster 1.5.3 | 135–137 | The R `leaflet` package ships Leaflet 1.9 and markercluster. Quarto inlines them (`embed-resources`), so no CDN is needed. |
| **Two-level display by zoom**: clustered points below `detailZoom = 8`, real polygons from zoom 8 | 163, 246, 271, 418–434 | `addCircleMarkers(clusterOptions = markerClusterOptions(disableClusteringAtZoom = 8, maxClusterRadius = 45, showCoverageOnHover = FALSE, spiderfyOnMaxZoom = TRUE, chunkedLoading = TRUE))`, plus `groupOptions("Site outlines", zoomLevels = 8:20)` for zoom-dependent polygons. Site picker: points → outlines. Site map: clustered occurrences → single records. EUNIS polygons are always shown for one site. |
| Simplified display polygons (`maxAllowableOffset 0.02`, `geometryPrecision 3`) | 419 | `site_viewer.py` writes `layers/*.geojson` already simplified (within half a map cell, 5 decimals). The full geometries are kept for the areas. |
| **Map panes** for drawing order (350 / 400 / 450 / 600) | 235–237, 289–291 | `addMapPane()` + `options = pathOptions(pane = …)`. Order: site boundary (non-interactive) → EUNIS polygons → Annex I / Nature Restoration Regulation outlines → occurrences → IAS/NIS points on top. |
| Stable colour per code (`habitatColor` hash → HSL) | 195–199 | `colorFactor()` with the EUNIS palette from `dashboard.json`; the same hash, written in R, as fallback for codes without a colour |
| Highlight the selected feature, restore its style afterwards | 211–234 | `highlightOptions(weight = 4, color = "#ffd43b", bringToFront = TRUE)` for polygons. The map ↔ table link uses `crosstalk::SharedData` with DT where leaflet supports it, otherwise `onRender`. |
| Point radius scaled with zoom | 247–254 | `onRender` (`zoomend` handler), ported from `sitePointRadius()` |
| Popups built with `escapeHtml` | 192–194, 240–268 | `htmltools::htmlEscape()` on every external string (species, dataset, site names) |
| Zoom indicator and per-layer status in the legend | 74–81, 158–181, 439–442 | Zoom indicator via `onRender`; the layer status is only needed in the picker's optional live mode |
| Paged live queries with timeout, retry and cancel (`AbortController`, request version) | 335–413 | Only for an optional **live mode** of the site picker, via `onRender`. Dashboards use embedded data. |
| Layer control, "show on map" + `fitBounds`, initial view from the URL | 142–150, 325–334 | `addLayersControl(baseGroups, overlayGroups)`; "show on map" from table rows via crosstalk or `onRender`; URL view via `onRender` |
| Basemap fallback (`tile.openstreetmap.de` → `.fr`) | 151–157, 182–190 | `addTiles()` / `addProviderTiles()`, with the fallback in `onRender`; plus Esri Ocean (as BAT-Output) and EMODnet Bathymetry (`addWMSTiles`) as marine base layers |
| Study-area layer with labels and source popups | 139–140, 287–319 | Context layer in the site picker |
| External links open in a new tab | 443–450 | `onRender` |

#### What to change

1. **Data source.**
   - The HTML file queries a **2009 historical copy** of the Natura 2000 layer (ArcGIS FeatureServer
     `European_protected_sites_2009`). BAT-Viewer uses the current EEA release: the bundled marine AOIs, or the
     EMODnet WFS.
   - The 2009 layer stores longitude with the opposite sign, which `makePointFeature` negates (line 201). This
     quirk must **not** be copied.
2. **The page's "habitat polygons" are site geometries.** In the 2009 layer, each site–habitat row carries the
   geometry of its parent site. BAT-Viewer's habitat layer is the real EUSeaMap, survey and composite polygons
   clipped to the site. The site–habitat list from the Standard Data Form is shown as a table (MS26).
3. **Embedded data.** Dashboards read their layers from `dashboard.json`, not from live queries.
4. **Large occurrence layers.** R leaflet embeds all points in the HTML. Above 20,000 records, the map embeds one
   point per species per 100 m cell, with the record count in the popup, and says so in the legend. The tables
   keep every record.

#### Browser checks

These checks are required by AGENTS.md for map changes.

- Check at desktop and mobile widths.
- Check the change at zoom 7 → 8:
  - clusters dissolve into single points;
  - the site outlines appear.
- Check that a point inside a polygon stays clickable.
- Check that the highlight is restored when another feature is selected.
- Check that layer switching works.
- Check that the PDF download works offline (`--network none` render, file opened from disk).

### 8.3 `dashboard.json`

The schema is BAT-Output's, with these additions:

- `annex1.table.match` and `area_definite_km2`;
- `species.last_year`, `aphiaid`, `msfd_group` and listing flags;
- blocks `characteristic_species`, `ias`, `msfd`, `wfd`, `sdf`, `nrl`, `gbf` and `brief` (the brief text and the
  PDF path);
- `sampling.cleaning_log`;
- a `layers` array (one entry per map layer: name, group, GeoJSON, style, zoom levels).

A missing block hides or explains its tab.

## 9. Tests and validation

- **`tests/test_unit.py`** (offline, synthetic):
  - clip and area sums;
  - OBIS/GBIF deduplication;
  - WoRMS environment filter;
  - depth check;
  - Annex I classes with and without relationship types;
  - **characteristic species merge** (synonyms, subspecies, parent/child EUNIS levels, genus entries, regional
    filtering: no duplicate rows);
  - regional NIS status;
  - area per Nature Restoration Regulation group with the 1000 m depth cut;
  - Standard Data Form comparison sets;
  - `--max-records` never truncates;
  - missing credentials give exit 2 with a clear message, and are never logged;
  - exit codes 2 and 3;
  - zero-record and no-WFD-overlap sites.
- **`tests/test_integration.py`** (`VIEWER_RUN_INTEGRATION=1`): live runs on three sites:
  - **NL2008001 Doggersbank** (offshore; no WFD overlap; the BAT-Policy pilot site);
  - a **Wadden Sea** site (coastal; WFD overlap; known NIS such as *Magallana gigas* and *Ensis leei*);
  - a **Mediterranean *Posidonia*** site (Nature Restoration Regulation seagrass group, Annex I 1120*, composite
    map).
- **`tests/validate_outputs.py`** (independent checks):
  - recount the areas from the GeoJSON with shapely in a different CRS route;
  - recount species, first and last years, and NIS per cycle from `occurrences.csv`;
  - check that every listed species is also in the inventory;
  - check that the shares add up to 100 %;
  - check that there are no duplicate (EUNIS, AphiaID) rows in the characteristic list;
  - compare the OBIS and GBIF counts with fresh count-only queries (online).
- **UI checks:**
  - `render_ui.R` renders offline;
  - the HTML contains every tab;
  - the PDF exists, opens, has the expected number of pages, and its text (`pdftotext`) contains the KPI values from
    `dashboard.json`.
- **`run_validation.sh`** (Git Bash): build both images → pytest offline (`--network none`) → pytest online →
  three real runs → error cases → `validate_outputs.py` → policy_aggregator → render the UI. All output is `tee`d
  to `validation_runs/commands_and_results.txt`.
- **`VALIDATION.md`** holds only real results.
- **Browser checks:** section 8.2.

## 10. Work plan: prototype first (D6)

### Implementation status (2026-12-16, version 0.2.0)

| Phase | Status |
|---|---|
| P. Prototype | Done (0.1.0), approved 2026-12-16 |
| 1. Reference data | Done: Union list, JRC MSFD-NIS and EASIN, NRR Annex II/III, European Red Lists (habitats, species), merged characteristic species (EUNIS 2022, HELCOM HUB via EUNIS, OSPAR, BAT-LIST), Standard Data Form species, national marine areas. **Pending (EEA services unavailable on 2026-12-16):** SDF habitat table, Art. 17 species/regional tables, WISE WFD. Q4 answered (no relationship types); Q5 answered (EUSeaMap 2025 grid ~100 m) |
| 2. Core | Done: EMODnet Annex I maps (decision E), survey maps with agreement, Mediterranean test site (ES0000518), offline extras cache. GBIF download API written, not run (no account) |
| 3. UI | Done: map–table links, Annex I and survey layers, GBIF `.env` form in the site picker (decision C), static picker (decision B) |
| 4. msfd + wfd | Done: D1, D2, D6, pressures (EMODnet Human Activities); WFD for German sites (UBA), others pending the EEA source. ICES abrasion not wired in (588 MB download only) |
| 5. hd_bd | Done: SDF species comparison, Art. 17 habitat context (EMODnet layers), Annex I maps; SDF habitats and Art. 17 species pending |
| 6. nrl + gbf | Done: Annex II groups (EUNIS, possible, mapped), Annex III species, OSPAR habitats; GBF T2, T3 (30 % context), T4, T6, T21. Strict protection (CDDA) not linked |
| 7. Validation and docs | Done: `run_validation.sh` on three sites, VALIDATION.md, README, REPORT, DESCRIPTION, skill, Argo workflow + RO-Crate (`argo lint` clean, not run on a cluster) |


| Phase | Steps | Milestone | Done when |
|---|---|---|---|
| **P. Prototype (for approval)** | <ul><li>Two sites: NL2008001 Doggersbank (offshore) and one Wadden Sea site (coastal, with NIS).</li><li>Core: OBIS + GBIF search API, cleaning, deduplication, EUSeaMap, protected lists, Annex I crosswalk (fallback classes until Q4), the merged characteristic species from the sources available in Phase P, coverage.</li><li>Modules `hd_bd` and `ias` (IAS Union list + WRiMS NIS).</li><li>UI: site picker (static), dashboard with all tabs (tabs 5–7 as planned-content pages), map behaviour of section 8.2, brief tab and PDF.</li><li>Brief: a first `--viewer-dir` reader in `policy_aggregator.py`.</li><li>Both Docker images; offline unit tests; one recorded run per site.</li></ul> | MS24 concept | Rendered HTML + PDF for both sites and a short `PROTOTYPE.md` (what works, what is mocked, what needs a decision) handed over for **approval** |
| 1. Reference data | Verify all endpoints. Answer Q4 (crosswalk relationship types) and Q5 (EUSeaMap resolution). In BAT-LIST, add the IAS Union list, the marine NIS list, the Nature Restoration Regulation Annex II/III and the Red Lists, with validation. Sync the bundled copies. Build the SDF and WFD extracts and the full merged characteristic species. | supports all | BAT-LIST validation passes; `data/` has a `SOURCE.md` for each file |
| 2. Core, complete | Survey and composite maps, depth check, the GBIF download API (if credentials are available), the Mediterranean test site | — | Unit and integration tests pass |
| 3. UI, complete | Map ↔ table links, live mode of the site picker (optional), and the run mechanism from Q11 | — | Browser checks pass |
| 4. `msfd` + `wfd` modules | D1 groups, D2 per cycle, D6 broad habitat types (+ optional pressure), WFD overlap and status | **MS25 (M11)** | Output-to-criteria mapping table written |
| 5. `hd_bd` module, complete | Standard Data Form comparison, Art. 17 context, composite Annex I maps | **MS26 (M13)** | Comparison on the three test sites |
| 6. `nrl` + `gbf` modules | Annex II/III, 30/10 contribution, GBF indicators | **MS27 (M18)** | Indicator table with confidence notes |
| 7. Validation and docs | `run_validation.sh` and `VALIDATION.md`; README, REPORT; a `viewer-run` skill; root README rows; `bat-validate` and `bundled-data-sync` entries; Argo three-step `workflow.yaml` and RO-Crate | — | new-bat checklist (steps 13–15) complete |

## 11. Planned extensions

- **Second habitat map and consensus.** EUSeaMap against the EMODnet survey and composite maps, giving:
  - per-polygon agreement;
  - a consensus map (agree / disagree / one source only);
  - per-class area ranges;
  - confusion tables.
- **Terrestrial and coastal land parts (general viewer).** The Si-Moussi et al. (2025) and GeoPl@ntNet EUNIS L3
  maps, through the habitat-source interface (section 7.1), with the terrestrial characteristic species of Chytrý
  et al. (2020). This includes their consensus map.
- **European Red List** for all assessed marine groups, plus the HELCOM, OSPAR and Barcelona threat categories.
- **Expected species** from MPA Europe SDMs (section 3.6), to separate data gaps from absence.
- **Pressures**: more EMODnet Human Activities layers (wind farms, aggregates, cables) as context for MSFD D6 and
  for maritime spatial planning.
- **Comparison across sites**, through BAT-Policy (several site runs side by side in one brief).

## 12. Decisions and open questions

### 12.1 Decisions (2026-12-15)

| # | Question | Decision |
|---|---|---|
| D1 | Earlier (terrestrial) version? | None exists. BAT-Viewer is designed from scratch in this plan. |
| D2 | Marine only, or marine plus coastal land? | **Marine only** for the first version. Terrestrial maps are a later extension (section 11). |
| D3 | Source of characteristic species | **A combination of the sources, without duplicate species** (section 3.5.1) |
| D6 | Milestone deliverables | **Prototype first, for approval** (section 10, Phase P) |
| D7 | Accounts and tokens | Not yet known whether they are needed. A `.env.example` is prepared (section 4.2); the prototype works without credentials. |
| D8 | Name | **`BAT-Viewer`**, aiming at a general site viewer (section 7.1) |
| D9 | Relation with BAT-Policy | **BAT-Viewer feeds the policy briefs.** The brief is reviewed in the BAT-Viewer UI and can be downloaded as a PDF. |
| D10 | Map implementation | **R + leaflet in Quarto**, following BAT-Output (section 8) |

**Prototype review, 2026-12-16** (PROTOTYPE.md): the prototype is approved and Phases 1–7 go ahead (A). The site
picker stays static (B, answers Q11). There is no GBIF account, so the picker gets a form that builds a `.env`
file in the browser (C, answers Q7). All three characteristic-species sources are added (D). EMODnet composite
Annex I maps are the main source where they exist (E). The milestone dates come from the concept documents in
`docs/Project-BMD/`; all four milestones are submitted (F, answers Q12). All WRiMS "Alien" records are kept (G).

### 12.2 Open questions

| # | Question | Why it matters | Plan until answered |
|---|---|---|---|
| Q4 | ~~Does the crosswalk in `eunis.habitats` carry relationship types?~~ **Answered by the prototype: no** (only `from,to` pairs), and offshore codes (MD…) have no Annex I entry. Open: is there an EEA source with relationship types for marine codes? | The definite/ambiguous rule | Fallback classes (section 6.5) are used; PROTOTYPE.md finding 1 and decision E |
| Q5 | ~~The native resolution of EUSeaMap 2025~~ **Answered:** the model used rasters of 0.00104° (~100 m) (EMODnet layer abstract and ICES catalogue record cec07b5e-3a9c-4492-b115-126a17c08697). The 100 m threshold is kept. | | |
| Q7 | ~~Do the BMD/Argo runs get a GBIF account?~~ **No** (decision C): users enter their own account in the site picker's `.env` form. Open: is a WDPA token needed at all? | Large sites; strict-protection data | `.env.example` and the picker form |
| Q11 | ~~How does a user start a run from the site picker?~~ **Static picker for now** (decision B). | | |
| Q12 | ~~Calendar dates of the milestones~~ **Answered** (decision F): MS24 M9 (24 Nov 2025), MS25 M12 (5 Feb 2026), MS26 M13 (31 Mar 2026), MS27 M16 (26 Jun 2026); all submitted. | | |

## 13. References

References marked *(verify)* must be checked, with DOIs, before the README is written.

**Legislation and policy**

- Council Directive 92/43/EEC (Habitats Directive); Directive 2009/147/EC (Birds Directive).
- Regulation (EU) No 1143/2014 on invasive alien species, and its implementing regulations adopting and updating the
  Union list.
- Directive 2008/56/EC (MSFD); Commission Decision (EU) 2017/848 (criteria and methodological standards).
- Directive 2000/60/EC (WFD).
- Regulation (EU) 2024/1991 on nature restoration.
- EU Biodiversity Strategy for 2030, COM(2020) 380.
- Kunming-Montreal Global Biodiversity Framework, CBD/COP/DEC/15/4 (2022), and its monitoring framework
  CBD/COP/DEC/15/5.

**Data**

- EMODnet Seabed Habitats. EUSeaMap 2025, broad-scale predictive habitat map. *(verify DOI)*
- EMODnet Seabed Habitats. Habitat maps from surveys, and composite habitat maps. *(verify DOIs)*
- EEA. Natura 2000 data: the European network of protected sites. *(verify release)*
- EEA. WISE Water Framework Directive database and reference spatial datasets. *(verify release)*
- OBIS (2026). Ocean Biodiversity Information System. Intergovernmental Oceanographic Commission of UNESCO.
  https://obis.org
- GBIF.org. Occurrence data (cite the download DOI of each run).
- WoRMS Editorial Board. World Register of Marine Species. https://doi.org/10.14284/170
- Costello, M. J. et al. World Register of Introduced Marine Species (WRiMS). https://doi.org/10.14284/347
- European Commission JRC. European Alien Species Information Network (EASIN). https://easin.jrc.ec.europa.eu
- Tsiamis, K. et al. (2019). Non-indigenous species refined national baseline inventories: a synthesis in the
  context of the European Union's Marine Strategy Framework Directive. *Marine Pollution Bulletin* 145: 429–435.
  https://doi.org/10.1016/j.marpolbul.2019.06.012
- HELCOM. HELCOM Underwater biotope and habitat classification (HUB). *(verify citation)*
- UNEP/MAP SPA/RAC. Reference list of marine and coastal habitat types in the Mediterranean (2019). *(verify)*
- Gubbay, S. et al. (2016). European Red List of Habitats. Part 1: Marine habitats. European Commission.
  *(verify DOI)*
- Nieto, A. et al. (2015). European Red List of marine fishes. European Commission. *(verify DOI)*

**For later extensions**

- Si-Moussi, S. et al. (2025). EUNIS habitat type maps for Europe. *(verify title, journal, DOI and data DOI)*
- Chytrý, M. et al. (2020). EUNIS Habitat Classification: expert system, characteristic species combinations and
  distribution maps of European habitats. *Applied Vegetation Science* 23: 648–675. https://doi.org/10.1111/avsc.12519
