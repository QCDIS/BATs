# BAT outputs for policy makers: plan

**Status:** draft plan, 2026-12-01. Follows up the WP5 monthly meeting note in [BMD-Slack.md](../../BMD-Slack.md)
("BATs output for policy (stakeholder), may come from WP1"). Nothing in this plan has been built yet. The policy
questions and instrument mapping should be checked with WP1 and with real users before Phase 2.

**Audience of this document:** BMD WP1/WP5 partners who decide what the marine BATs should deliver to stakeholders.
**Audience of the deliverables it describes:** EU and national marine managers: MSFD and Habitats/Birds Directive
reporting teams, MPA (Natura 2000 and national) designation and management authorities, maritime spatial planners,
and the regional sea conventions (OSPAR, HELCOM, Barcelona/UNEP-MAP).

## 1. Summary

The four marine BATs already produce numbers and maps that answer real management questions, but in a form made for
analysts: COG rasters, `summary.json`, CSV tables and a quick-look PNG per run. A policy maker needs something
different: a short answer for *their* area and *their* species or habitat list, with the uncertainty said in plain
words, in a format that drops into a reporting template.

The plan has three parts:

1. **Map each BAT output to the policy question it can answer, and to the limits of that answer** (section 3).
2. **Chain the BATs into a small number of "policy products"** for an area of interest (AOI): a protected-feature
   profile of an MPA, a climate-exposure screening of protected species, a habitat-heterogeneity assessment for
   designation, and an eDNA monitoring check (sections 4–5).
3. **Add a thin reporting layer** on top of the existing BATs, without changing them: an aggregator that turns
   many BAT runs into indicators, a one-page area brief, plain-language caveats, and delivery through BMD
   Argo/NaaVRE workflows and a dashboard (sections 6–8).

## 2. Policy instruments and the questions they ask

| Instrument | Questions where BAT outputs can help | Typical user |
|---|---|---|
| **Habitats Directive** 92/43/EEC, Art. 17 reporting (6-yearly) and Art. 4/Annex III site selection | Where do Annex II/IV species and Annex I habitats (1110, 1120*, 1170, 1180, 8330, …) occur? What are their range, area and **future prospects**? Is the Natura 2000 network sufficient for them? | National reporting teams, EEA/ETC-BE, site managers |
| **Birds Directive** 2009/147/EC, Art. 4 (SPAs) and Art. 12 reporting | Where is suitable marine habitat for Annex I seabirds? How will it shift? | National reporting teams |
| **MSFD** 2008/56/EC, D1 biodiversity, D6 seafloor integrity, Art. 8 assessment and Art. 11 monitoring | Status and trends of species groups and broad habitat types; seafloor habitat extent; which monitoring methods can cover which species | MSFD competent authorities, regional sea convention working groups |
| **MSP Directive** 2014/89/EU | Which areas hold protected features, high habitat heterogeneity or climate-stable habitat that should be avoided or prioritised in plans (wind farms, aquaculture, cables, aggregate extraction)? | Maritime spatial planners |
| **EU Biodiversity Strategy 2030** (30 % protected, 10 % strictly protected) and **Nature Restoration Regulation** (EU) 2024/1991, Art. 5 (marine ecosystems) | Which candidate areas add the most protected features or heterogeneity? Where are seagrass, kelp, maerl, reefs and other restoration habitat types, now and under future climate? | Commission, national MPA programmes |
| **Regional sea conventions**: OSPAR List / QSR, HELCOM Red List / HOLAS, Barcelona SPA/BD Protocol / IMAP | Same questions for the convention lists (OSPAR, HELCOM CR/EN/VU, Barcelona Annex II/III) | Convention secretariats and contracting parties |
| **Fisheries**: Regulation (EU) 2019/1241 Annex I (prohibited species) | Where do prohibited species have suitable habitat, overlapping with fishing areas? | Fisheries managers (only as context; no fishing-effort data in the BATs) |

## 3. Per-BAT output → policy use

### 3.1 BAT-eu_protected_marine_lists (the "which features matter" input)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `eu_protected_marine_species.csv` | 406 marine/brackish taxa merged from HD II/IV/V, BD Annex I, OSPAR, Barcelona II/III, HELCOM CR/EN/VU and EU 2019/1241; WoRMS, GBIF, OBIS and Catalogue of Life ids; `has_mpaeu_sdm` (333 taxa) | The **checklist of legally relevant species** for any AOI; filters per instrument (`hd_annex`, `ospar`, `helcom_category`, …) drive every chained product. | Official texts transcribed and validated (all checks pass). Populations and subspecies are credited to the species (e.g. OSPAR cod regions, *Salmo salar* qualifier): **read `notes` before any legal use**. Bern Convention not included. |
| `eu_protected_marine_habitats.csv` | 314 habitat types (HD Annex I 14, OSPAR 18, Barcelona 267, HELCOM 15); EUNIS 2022 codes for HD and Barcelona; link to 6 MPA Europe habitat products; key species ids | Links **protected habitat types to EUNIS codes**, so EUSeaMap-based class maps from the habitat diversity BAT can be read as "which protected habitat types are likely present"; links habitats to SDM key species. | EUNIS crosswalk is top-level only for HD Annex I and empty for OSPAR and HELCOM. Product mapping is partial for HD 1170 "Reefs" and OSPAR "Coral gardens". |
| Coverage tables (`VALIDATION.md`) | e.g. 77 of 98 HD species and 41 of 42 OSPAR species have an SDM; only 16 of 25 algae | **Gap statement** for policy: which protected species *cannot* be assessed with the SDM route (73 taxa, plus 2,647 taxa without an ensemble model), and so need other evidence (monitoring, eDNA, expert judgement). | — |

### 3.2 BAT-SDM_MPAEU (species distribution and climate change)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `statistics.suitable_area_km2`, `suitable_fraction` (current) | Per species and AOI; 0.05° grid (~5 km × 3.5 km at 50° N); exact WGS84 cell areas | **Range/area of suitable habitat** inside an MPA, a national EEZ or an MSFD sub-region; supports HD Art. 17 "range" and "habitat for the species" parameters and Natura 2000 sufficiency checks (share of suitable habitat inside vs. outside sites). | Suitability ≠ occurrence or abundance. Threshold choice matters (P10 for the *S. norvegicus* ensemble is 71/100). Models and masks are those of MPA Europe: follow their expert evaluations. |
| `change.gain/loss/stable_area_km2`, `pct_change`, `change_cog.tif` | 5 SSPs × 2 periods (2030–2050, 2080–2100) vs. 2000–2020 | **Climate exposure**: "future prospects" in Art. 17; climate-resilience of an MPA network ("will the species still find suitable habitat inside the site?"); identifying **climate refugia** (stable cells) and **areas of future gain** for MSP and designation. | Scenarios are not ordered by severity per species/area (e.g. ssp460 worse than ssp585 for *S. norvegicus* in the North Sea). Report a scenario range, not a single number. Environmental drivers only (no fishing, dispersal or biotic interactions). |
| `suitability_cog.tif`, `binary_cog.tif`, `quicklook.png` | Clipped COGs, EPSG:4326 | **Maps** for reports and planning GIS (binary = "suitable/unsuitable" map is the easiest to read). | Quick-look is not a publication map; a styled map template is needed (section 6). |
| Batch run over the protected list | 333 protected taxa × 11 scenario layers × N AOIs | **Multi-species indicators per area**: number of protected species with suitable habitat in the AOI; number projected to lose > 30 % / > 50 % of suitable area; list of "climate losers" and "climate winners". | Licence: all 333 linked SDMs are **CC-BY-NC**; keep `mpaeu_license` with every output and check commercial reuse (e.g. by consultancies). |

Example numbers already in the repo (`scenario_runs_20261130_all_ssp/`, *Sebastes norvegicus*, OSPAR-listed):
North Sea suitable area 147,756 km² today; −7 % (SSP1-2.6) to −99 % (SSP4-6.0) by 2080–2100. Across the whole
European extent, losses are partly offset by gains elsewhere (+9 % to −33 %). This is exactly the "local loss,
regional shift" message a manager needs, and shows why results must always be stated for the manager's own AOI.

### 3.3 BAT-marine_habitat_diversity (seafloor and habitat heterogeneity)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `class_eunis_cog.tif`, `class_substrate`, `class_biozone`, `classes.csv` (area per class) | Equal-area grid (default EPSG:3035, 200 m); EUSeaMap 2025, 1:200k generalised | **Extent of broad habitat types** in an AOI (MSFD D6 / D1 broad habitat types, EUNIS level 3–4); with the protected-habitat CSV, **which Annex I / OSPAR / Barcelona types are likely present** (e.g. EUNIS MB25 → HD 1120 *Posidonia* beds). | EUSeaMap is a **model**, not a survey; confidence varies (EMODnet publishes confidence layers, not yet used). ~0.2–3 % of coastal cells stay unclassified. |
| `diversity` per scheme in `summary.json` / `summary.csv`: richness, Shannon H′, Simpson, Pielou, effective number of classes | Whole-AOI values; validated on Iroise (combined H′ 2.61), Dogger Bank (1.65), Cap de Creus (3.05) | **Habitat heterogeneity as a designation or prioritisation criterion**: compare candidate MPAs, or an MPA with its surroundings ("does the site represent the range of habitats in the region?"). Supports representativity and the 30 % target. | **Scale-dependent**: compare areas only with identical parameters. Habitat diversity is a proxy for species diversity, not a substitute. |
| `diversity_<scheme>_cog.tif` (moving window, ~1.8 km) | Richness/Shannon/Simpson/evenness rasters | **Heterogeneity hotspots** for MSP zoning and site boundary drawing. | Window size changes the result; landform BPI exaggerates relief near the coast. |
| `terrain_cog.tif` (depth, slope, VRM, BPI) and landform classes | 200 m | **Seafloor features** (canyons, banks, reefs-like relief) relevant to D6 and to vulnerable marine ecosystem screening. | Simplified Benthic Terrain Model; VRM absolute values are tiny on shelf seabed. |
| `environment_cog.tif` | Bio-ORACLE v3, 0.05°, baseline 2000–2019 | Context on temperature, salinity, currents at the seabed. | Coarse relative to the terrain; baseline only (no future layers in this BAT yet). |

### 3.4 BAT-eDNA_PEMA (eDNA metabarcoding)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `crest_assignment/` or `rdp_assignment/tax_assigned_table.tsv` | One row per ASV/OTU: reads per sample + taxonomy; markers 12S (fish), COI (metazoa), 16S, 18S, ITS | **Presence evidence** of taxa at sampled sites; with WoRMS matching, **detections of protected species** (fish via 12S, invertebrates via COI); detections of species outside their modelled range (early warning, incl. non-indigenous species for MSFD D2). | Validation on mocks: 12/12 taxa recovered for all markers, but **species-level resolution varies** (12S MitoFish 9/12, 16S 2/12). Read counts are **not** abundance. Absence of detection ≠ absence. Reference database gaps cause misassignments (validated examples in `VALIDATION.md`). |
| `run_summary.json` (reads per step, consistency checks) | Per run | **Quality statement** for monitoring programmes (traceable, reproducible pipeline; same tools and parameters as PEMA). | One RDP genus/species call flipped between reruns near the 0.8 cut-off: report confidence with each assignment. |
| Community composition per sample | ASV/OTU richness and composition | MSFD D1 **community-level indicators** and a cost-effective complement to trawl/grab surveys, if sampled repeatedly. | Today the BAT outputs taxonomy strings; no WoRMS AphiaID, no sample coordinates/dates, no link to the protected list (see gaps). |

## 4. How the BATs chain together

```
                 ┌───────────────────────────────┐
 AOI (MPA,       │ 1. BAT-eu_protected_marine_    │  species & habitat
 EEZ, MSFD  ───► │    lists: filter by instrument │──► checklist (AphiaIDs,
 sub-region)     └───────────────────────────────┘    EUNIS codes)
        │                         │
        │                         ▼
        │        ┌───────────────────────────────┐
        ├──────► │ 2. BAT-SDM_MPAEU, batch over  │──► per-species current area,
        │        │    mpaeu_taxonid × scenarios   │    gain/loss/stable, maps
        │        └───────────────────────────────┘
        │        ┌───────────────────────────────┐
        ├──────► │ 3. BAT-marine_habitat_diversity│──► EUNIS class areas,
        │        │    (same AOI, EPSG:3035)       │    heterogeneity indices
        │        └───────────────────────────────┘
        │        ┌───────────────────────────────┐
        └──────► │ 4. BAT-eDNA_PEMA on samples    │──► detected taxa → matched
                 │    from the AOI (if any)       │    to the protected list
                 └───────────────────────────────┘
                                  │
                                  ▼
                 ┌───────────────────────────────┐
                 │ 5. Policy aggregator (NEW):    │──► indicators, area brief,
                 │    join on AphiaID / EUNIS     │    reporting tables, caveats
                 └───────────────────────────────┘
```

Join keys already exist: `aphiaid`/`mpaeu_taxonid` (lists ↔ SDM), EUNIS 2019/2022 codes (lists ↔ habitat
diversity), WoRMS names → AphiaID (eDNA ↔ lists, to be added). The AOI is the shared input of steps 2–4: one GeoJSON
polygon per MPA or planning zone.

## 5. Example use cases

### Use case A: "Protected-feature profile" of an existing MPA (site management, Art. 17, MSFD)

*Question:* Which protected species and habitat types does our MPA hold, and how secure are they under climate change?

1. Get the site polygon (Natura 2000 boundaries from the EEA, or the national MPA database) as GeoJSON.
2. Protected lists BAT: select all rows with `has_mpaeu_sdm`, optionally filtered to the instrument the site is
   designated under (e.g. `hd_annex` contains `II` for an SAC, `bd_annex_i` for an SPA).
3. SDM BAT batch: for each taxon, `current` + `ssp126`, `ssp245`, `ssp585` × `dec50`, `dec100`, on the site polygon
   **and** on a reference region (the MSFD sub-region), so the share of regional suitable habitat inside the site can
   be computed.
4. Habitat diversity BAT on the same polygon: EUNIS class areas, cross-walked to Annex I / OSPAR / Barcelona habitat
   types through `eunis_codes`; whole-site richness and Shannon.
5. Aggregator output: a table per feature with "suitable habitat in site (km²)", "% of regional suitable habitat in
   site", "change by 2050 / 2100 (range over SSPs)", plus habitat type areas and the site's heterogeneity compared
   with the sub-region.

*Validation status:* every step runs today; only the aggregator and the polygon download are new. The SDM polygon
AOI has been tested offline only, so one real polygon run should be validated first.

### Use case B: Climate screening of a candidate MPA network (30 % target, MSP)

*Question:* Which of three candidate areas best protects OSPAR/HELCOM-listed species now and in 2050, and which is most
heterogeneous?

1. Protected lists BAT: OSPAR (`ospar == True`) or HELCOM (`helcom_category` in CR/EN/VU) species with SDMs
   (41 and 83 taxa).
2. SDM BAT batch per candidate polygon: count of listed species with suitable habitat now; count still suitable
   under SSP2-4.5 and SSP5-8.5 by 2050; total "stable" area (refugia).
3. Habitat diversity BAT per polygon with **identical parameters**: combined-class Shannon and effective number of
   classes, EUNIS richness, and area of protected habitat types.
4. Aggregator: a ranking table (complementarity: how many listed species/habitat types each area adds to the existing
   network), and a short scenario-range statement.

### Use case C: eDNA as monitoring evidence, checked against the models

*Question:* Our 2026 eDNA survey (12S + COI) found species X; is it protected, and is it inside its modelled range?

1. eDNA BAT on the survey reads → `tax_assigned_table.tsv`.
2. New mapping step: taxonomy → WoRMS AphiaID → join with `eu_protected_marine_species.csv`.
3. For each protected detection, SDM BAT `current` at the sample location (small bbox) → is suitability above the
   threshold?
4. Aggregator: list of protected taxa detected, read support and assignment rank, "inside / outside modelled
   suitable habitat"; detections outside the modelled range are flagged for expert review (possible range shift,
   misidentification, or model gap).

This both validates the SDMs with independent data and gives MSFD Art. 11 monitoring a reproducible, documented
eDNA workflow.

## 6. What a policy maker actually receives

### 6.1 Indicators (computed by the aggregator from existing BAT outputs)

| Indicator | From | Unit |
|---|---|---|
| Protected species with suitable habitat in AOI (by instrument) | Lists + SDM `current` | count, list |
| Share of regional suitable habitat inside AOI, per species | SDM on AOI vs. reference region | % |
| Projected change in suitable area, per species, range over SSPs | SDM `change.pct_change` | % (min–max) |
| Species projected to lose > 50 % of suitable area in AOI by 2050 / 2100 | SDM batch | count, list |
| Climate-stable area (refugia) for listed species | SDM `change_cog.tif` = 2, stacked | km², map |
| Area of each protected habitat type (via EUNIS) | Habitat diversity `classes.csv` + lists | km², % of AOI |
| Habitat heterogeneity (effective number of classes, Shannon) vs. reference region | Habitat diversity | index, ratio |
| Protected taxa detected by eDNA; detections outside modelled range | eDNA + lists + SDM | count, list |
| Assessability gap: listed species with no SDM / no eDNA reference | Lists + SDM species list | count, list |

### 6.2 Maps

- Stacked "number of protected species with suitable habitat" per cell, now and per scenario.
- Gain / loss / stable map for a species or a species group (styled from `change_cog.tif`).
- EUNIS habitat map with protected habitat types highlighted, and the moving-window heterogeneity map.
- eDNA sample points coloured by protected detections.

All maps with a fixed legend, AOI outline, scale bar, data credits and licence line; exported as PNG/PDF for reports
and as COG/GeoPackage for planners' GIS.

### 6.3 Short reporting templates

1. **One-page area brief** (Markdown/HTML → PDF): key numbers, three maps, top 10 features most at risk, caveat box.
2. **Art. 17 support table**: per species, "suitable habitat area (current)" and "projected change" columns, in the
   order of the national reporting format, clearly labelled as *modelled supporting information*, not the assessment.
3. **MSFD D1/D6 table**: broad habitat type areas and heterogeneity for the assessment area.
4. **MSP constraint layer**: GeoPackage of protected-feature richness, refugia and heterogeneity hotspots.

### 6.4 Plain-language caveats (fixed text blocks, attached automatically)

- "Suitable habitat is where the environment fits the species according to a model. It does not show where the
  species lives today or how many there are."
- "Future maps are for five climate scenarios. They are not predictions. Use the range across scenarios; the
  scenarios do not always rank from mild to severe for a given species."
- "Habitat maps come from a European broad-scale model (EUSeaMap). Local survey maps take precedence."
- "Habitat diversity describes the variety of seafloor types, not the number of species."
- "eDNA shows that DNA of a species was in the water sample. It does not give abundance, and not finding a species
  does not prove it is absent."
- Licence and citation lines (CC-BY-NC for MPA Europe SDMs; CC-BY 4.0 for EMODnet and Bio-ORACLE).

### 6.5 Uncertainty, said simply

A three-level confidence label per number (high / medium / low), derived from the existing metadata:

| Source | High | Medium | Low |
|---|---|---|---|
| SDM | ensemble model, many fit points (`fit_n_points`), all SSPs agree in sign | single algorithm or SSPs disagree in sign | few fit points, ESM-only species (not readable today) |
| Habitat map | EUSeaMap confidence high (layer to add) | — | coastal gap cells, generalised polygons |
| eDNA | species-level assignment by both classifiers | genus level, or one classifier | above genus, or classifier disagreement |

## 7. Delivery

| Channel | What | Status |
|---|---|---|
| **BMD Argo workflows** | One `workflow.yaml` + RO-Crate per BAT (the `argo-manifest` skill and `src/Example-BMD-bat-workflow-manifests-main/` give the pattern), plus a **DAG workflow** for the chained products of section 4 (lists → fan-out SDM batch → habitat diversity → aggregator). All BATs already take environment variables, which is how Argo calls them. | Not written yet for any marine BAT |
| **NaaVRE** | The same chain as NaaVRE cells, following [the NaaVRE SDM plan](../../docs/PLAN-Marine%20SDM%20for%20BMD%20in%20the%20NaaVRE-20261125.html); good for analysts who adapt the AOI or species set. | Plan only |
| **Dashboard** | A read-only web page per AOI: indicator tiles, the maps, the species table with filters per instrument, download buttons for the brief and GIS layers. Fed by precomputed runs for standard AOIs (all Natura 2000 marine sites, MSFD sub-regions), on-demand runs for custom polygons. | Not started |
| **Precomputed products** | Batch runs for the 333 protected taxa × 11 scenario layers × standard AOIs, stored as Parquet + COGs with RO-Crate provenance. Each SDM run takes 5–12 s, so one AOI is ~1 hour single-threaded and parallelises well. | Not started |
| **Data portals** | Hand-over of indicator layers to EMODnet/EEA formats where WP1 sees demand. | To discuss with WP1 |

## 8. Gaps today

**Data and science**

1. No temporal-trend BAT yet (BAT 2 in [BMD-Slack.md](../../BMD-Slack.md)): "status and trends" questions in MSFD and
   Art. 17 need observed change, not only modelled change.
2. 73 protected taxa have no SDM, 2,647 MPA Europe taxa have no ensemble, and 1,284 rare taxa have only an ESM model
   that the SDM BAT cannot read. Rare and threatened species are over-represented among these.
3. The SDM BAT does not read the 6 MPA Europe **habitat products** (seagrass, kelp, corals, bivalve beds, maerl,
   polychaete reefs), the most direct link to Annex I habitats and the Nature Restoration Regulation.
4. Habitat diversity has no future-climate layers and does not use EUSeaMap confidence layers.
5. EUNIS crosswalk is missing for OSPAR and HELCOM habitats.
6. eDNA output has no AphiaIDs, no sample metadata (coordinates, date, depth, volume) and no link to the lists.

**Tooling**

7. No aggregator: every multi-species or multi-BAT answer needs custom scripting today.
8. No styled maps or report templates; quick-look PNGs are for analysts.
9. SDM polygon AOI not yet validated against S3; `europe` is a rectangle, not the study-area polygon.
10. No Argo manifests / RO-Crates for the marine BATs; no standard AOI library (Natura 2000, MSFD sub-regions, EEZs).
11. No uncertainty label computed anywhere.

**Users and governance**

12. Policy questions are inferred from instrument texts, not yet confirmed with users (WP1).
13. CC-BY-NC licence of the SDMs limits commercial reuse (consultancies doing MSP for developers).
14. No statement yet on how BAT outputs relate to official assessments (supporting evidence only).

## 9. Phased roadmap

### Phase 0: confirm needs (WP1, ~1 month)

- Validate the question list of section 2 with 3–5 users (one national Art. 17 team, one MSFD authority, one MPA
  manager, one MSP planner, one convention secretariat).
- Pick two **pilot areas** with existing data: e.g. a North Sea Natura 2000 site (Dogger Bank, already validated in
  the habitat diversity BAT) and a Mediterranean site (Cap de Creus, also validated).
- Agree the indicator list (section 6.1) and the one-page brief layout.

### Phase 1: aggregator and pilot briefs (~2–3 months), highest priority

1. Standard AOI library: GeoJSON for the pilot sites, their MSFD sub-regions and EEZs, with source and licence.
2. Validate the SDM BAT with a real polygon AOI against S3 (closes gap 9).
3. Write `policy_aggregator.py` as a **new, separate tool** (not a change to the BATs): reads many `summary.json`
   files + the two list CSVs, joins on AphiaID/EUNIS, computes the indicators of 6.1 and the confidence label of 6.5,
   writes Parquet/CSV.
4. Batch-run the 333 protected taxa on the two pilot sites and their reference regions (Use cases A and B).
5. Produce the one-page brief and the Art. 17 / MSFD support tables for both pilots; review with the Phase 0 users.

### Phase 2: workflows and maps (~3 months)

1. Argo `workflow.yaml` + RO-Crate per BAT, then the chained DAG (lists → SDM fan-out → habitat diversity →
   aggregator → brief).
2. Styled map templates (fixed legends, credits, licence) for the four map types of 6.2.
3. Read the 6 MPA Europe habitat products (a small extension of the SDM BAT or a sibling tool; closes gap 3).
4. eDNA → WoRMS AphiaID mapping and a sample-metadata sidecar file; Use case C on one real survey dataset
   (closes gap 6).
5. NaaVRE version of the chain for analysts.

### Phase 3: dashboard and scale-up (~3–4 months)

1. Precompute indicators for all marine Natura 2000 sites and MSFD sub-regions.
2. Read-only dashboard per AOI with downloads; on-demand runs for user polygons via Argo.
3. Add EUSeaMap confidence and OSPAR/HELCOM EUNIS crosswalks (gaps 4–5).
4. Integrate the temporal-trends BAT when it exists (gap 1), so briefs show observed trends next to modelled change.

### Phase 4: sustain

- Rebuild lists after each legal or taxonomic update (`build_lists.py` with fresh caches); re-run indicators when
  MPA Europe, EUSeaMap or Bio-ORACLE release new versions; version every brief with its RO-Crate.
- Align with the next Art. 17 / Art. 12 and MSFD reporting cycles so that support tables are ready before national
  deadlines.

## 10. Next steps (this month)

1. Share this plan with WP1 and agree on Phase 0 users and pilot areas.
2. Run one real polygon AOI through the SDM BAT and record it in its `VALIDATION.md`.
3. Draft the aggregator's input/output schema (indicator table columns) and the one-page brief mock-up.
4. Write the first Argo manifest (SDM BAT) with the `argo-manifest` skill, as the template for the others.
