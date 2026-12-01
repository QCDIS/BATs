# BAT outputs for policy makers: plan

**Status:** plan updated 2026-12-01 for all five marine BATs. Phase 1 and parts of Phases 2–3 are implemented in
this folder (section 10); results are in [VALIDATION.md](VALIDATION.md). This plan follows up the WP5 monthly
meeting note in [BMD-Slack.md](../../BMD-Slack.md) ("BATs output for policy (stakeholder), may come from WP1").
The policy questions and instrument mapping still have to be checked with WP1 and with real users (Phase 0).

**Audience of this document:** BMD WP1/WP5 partners who decide what the marine BATs should deliver to stakeholders.
**Audience of the deliverables it describes:** EU and national marine managers: MSFD and Habitats/Birds Directive
reporting teams, MPA (Natura 2000 and national) designation and management authorities, maritime spatial planners,
and the regional sea conventions (OSPAR, HELCOM, Barcelona/UNEP-MAP).

## 1. Summary

The five marine BATs produce numbers and maps that answer real management questions, but in a form made for
analysts: COG rasters, `summary.json`, CSV/TSV tables and quick-look PNGs per run. A policy maker needs something
different: a short answer for *their* area and *their* species or habitat list, with the uncertainty said in plain
words, in a format that drops into a reporting template.

The plan has three parts:

1. **Map every BAT output to the policy question it can answer, and to the limits of that answer** (section 3 and
   the full inventory in Appendix A).
2. **Chain the BATs into "policy products"** for an area of interest (AOI): a protected-feature profile of an MPA,
   a climate-exposure screening of candidate sites, an eDNA monitoring check, and observed trends next to
   modelled change (sections 4–5).
3. **Add a thin reporting layer** on top of the BATs, without changing them: an aggregator that turns many BAT runs
   into indicators, a one-page area brief, reporting tables, plain-language caveats, and delivery through BMD
   Argo/NaaVRE workflows and a dashboard (sections 6–8). This layer is `policy_aggregator.py` in this folder.

## 2. Policy instruments and the questions they ask

| Instrument | Questions where BAT outputs can help | Typical user |
|---|---|---|
| **Habitats Directive** 92/43/EEC, Art. 17 reporting (6-yearly) and Art. 4/Annex III site selection | Where do Annex II/IV species and Annex I habitats (1110, 1120*, 1170, 1180, …) occur? What are their range, area and **future prospects**? Is the Natura 2000 network sufficient for them? | National reporting teams, EEA/ETC-BE, site managers |
| **Birds Directive** 2009/147/EC, Art. 4 (SPAs) and Art. 12 reporting | Where is suitable marine habitat for Annex I seabirds? How will it shift? | National reporting teams |
| **MSFD** 2008/56/EC, D1 biodiversity, D2 non-indigenous species, D6 seafloor integrity, Art. 8 assessment and Art. 11 monitoring | Status and trends of species groups and broad habitat types; seafloor habitat extent; which monitoring methods (eDNA, surveys) cover which species | MSFD competent authorities, regional sea convention working groups |
| **MSP Directive** 2014/89/EU | Which areas hold protected features, high habitat heterogeneity or climate-stable habitat that should be avoided or prioritised (wind farms, aquaculture, cables, aggregates)? | Maritime spatial planners |
| **EU Biodiversity Strategy 2030** (30 % protected, 10 % strictly protected) and **Nature Restoration Regulation** (EU) 2024/1991, Art. 5 | Which candidate areas add the most protected features or heterogeneity? Where are seagrass, kelp, maerl, reefs and other restoration habitat types, now and under future climate? | Commission, national MPA programmes |
| **Regional sea conventions**: OSPAR List / QSR, HELCOM Red List / HOLAS, Barcelona SPA/BD Protocol / IMAP | The same questions for the convention lists | Convention secretariats and contracting parties |
| **Fisheries**: Regulation (EU) 2019/1241 Annex I (prohibited species) | Where do prohibited species have suitable habitat or were they detected? | Fisheries managers (context only; no fishing-effort data in the BATs) |

## 3. Per-BAT output → policy use

Appendix A lists **every output file** of every BAT with its exact content. This section groups them by policy use.

### 3.1 BAT-eu_protected_marine_lists (which features matter)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `eu_protected_marine_species.csv` | 406 marine/brackish taxa from HD II/IV/V, BD Annex I, OSPAR, Barcelona II/III, HELCOM CR/EN/VU, EU 2019/1241; WoRMS AphiaID, GBIF, OBIS, Catalogue of Life ids; `has_mpaeu_sdm` (333), `mpaeu_taxonid` | The **checklist of legally relevant species** for any AOI. The instrument columns filter every chained product; the ids join it to the SDM, eDNA and trends BATs. | Official texts transcribed and validated. Populations and subspecies are credited to the species: **read `notes` before any legal use**. Bern Convention not included. |
| `eu_protected_marine_habitats.csv` | 314 habitat types (HD Annex I 14, OSPAR 18, Barcelona 267, HELCOM 15); EUNIS 2022 codes (HD, Barcelona); 6 MPA Europe habitat products; key species ids | Links protected habitat types to **EUNIS codes**, so the EUSeaMap class maps of the habitat diversity BAT can be read as "candidate protected habitat types". | EUNIS crosswalk is top-level only for HD and derived from the code for Barcelona; **none for OSPAR and HELCOM**. HD types defined by coastal landform (1130, 1140, 1150, 1160) and sea caves (8330) cannot be inferred from EUNIS. |
| `mpaeu_s3_sdm_species.csv`, `raw/eunis/*` crosswalks and code list, `build_log.json`, `VALIDATION.md` coverage tables | e.g. 77 of 98 HD species and 41 of 42 OSPAR species have an SDM; only 16 of 25 algae | **Assessability statement**: which protected species cannot be assessed with SDMs and need other evidence. | — |

### 3.2 BAT-SDM_MPAEU (species distribution and climate change)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `summary.json` `statistics` (current): `suitable_area_km2`, `suitable_fraction`, mean/median suitability | Per species and AOI; 0.05° grid; exact WGS84 cell areas | **Habitat for the species** inside an MPA, EEZ or MSFD sub-region; share of regional suitable habitat inside a site (Natura 2000 sufficiency). | Suitability ≠ occurrence or abundance. Threshold choice matters. Models and masks are those of MPA Europe. |
| `summary.json` `change`: `gain/loss/stable_area_km2`, `net_change_km2`, `pct_change`, `mean_suitability_change`; `change_cog.tif` | 5 SSPs × 2 periods (2030–2050, 2080–2100) vs. 2000–2020 | **Future prospects** (Art. 17); climate resilience of a site or network; **climate refugia** (stable cells) and areas of future gain for MSP and designation. | Scenarios are not ordered by severity per species; report the range. Environmental drivers only. |
| `suitability_cog.tif`, `binary_cog.tif`, `quicklook.png` | Clipped COGs, EPSG:4326 | **Maps**; stacked binary maps give **protected-species richness** now and per scenario. | Quick-look is not a publication map. |
| `mpa_sdm_ssp_analysis.py`: `ssp_summary.csv/json` (one row per scenario with area, gain/loss, % change, status), `ssp_overview.png` | All 11 scenario layers for one species and AOI in one call | **One-species scenario table** for a fact sheet; the overview PNG is a ready figure for a species brief. | Same as above; one species per call. |
| `data/mpaeu_sdm_species.csv` | 12,039 taxa with methods, `has_ensemble`, `fit_n_points`, EU-protected flag | **Confidence label** (ensemble vs. single algorithm, number of fitting records); list of ESM-only taxa the BAT cannot read. | 2,647 taxa have no ensemble; 1,284 only ESM. |

### 3.3 BAT-marine_habitat_diversity (seafloor and habitat heterogeneity)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `class_eunis_cog.tif`, `class_substrate/biozone/depth_zone/landform/combined/kmeans_cog.tif`, `classes.csv` | Equal-area grid (EPSG:3035, 200 m default); EUSeaMap 2025 (EUNIS **2019** codes), 1:200k | **Extent of broad habitat types** (MSFD D1/D6 broad habitat types, derived from EUNIS zone + substrate); **candidate protected habitat types** through the EUNIS codes of the protected list. | EUSeaMap is a model; EMODnet confidence layers not used yet. EUNIS 2019 (map) vs. 2022 (lists): the marine codes used here are the same, but this is not checked automatically. Coastal gaps stay unclassified. |
| `summary.json` `diversity` per scheme: richness, Shannon, Gini-Simpson, inverse Simpson, Pielou, effective number; `summary.csv` | Whole AOI | **Heterogeneity as a designation and representativity criterion**: site vs. surrounding context, candidate vs. candidate. | Scale-dependent: compare only with identical parameters. A proxy, not species diversity. |
| `diversity_<primary>_cog.tif` (moving window: richness, Shannon, Simpson, evenness), `window_diversity` stats | ~1.8 km window | **Heterogeneity hotspots** for MSP zoning and boundary drawing. | Window size changes the result. |
| `terrain_cog.tif` (depth, slope, VRM, BPI), landform classes, `terrain` stats | 200 m | **Seafloor features** (banks, canyons, relief) for D6 and VME screening. | Simplified Benthic Terrain Model. |
| `environment_cog.tif`, `environment` stats; `kmeans` centres | Bio-ORACLE v3, 0.05°, 2000–2019 | Context: seabed temperature, salinity, currents. | Coarse; baseline only. |

### 3.4 BAT-eDNA_PEMA (eDNA metabarcoding and its biodiversity analysis)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `pema_edna.py`: `<crest|rdp>_assignment/tax_assigned_table.tsv`, ASV/OTU tables, `run_summary.json` | Reads per ASV/OTU and sample; taxonomy; markers 12S, COI, 16S, 18S, ITS; consistency checks | Raw **presence evidence** and a **quality record** for monitoring programmes. | Species-level resolution varies by marker and database. Read counts are not abundance. |
| `edna_biodiversity.py`: `detection/protected_species_detected.tsv`, `detection/<rank>_detections.tsv` (AphiaID, identity, confidence, protection lists, `has_mpaeu_sdm`) | Per taxon: samples detected, reads | **Protected taxa detected** (HD, OSPAR, HELCOM, …) and detections to check against SDMs. | Absence of detection ≠ absence. |
| `occurrence/occurrences_dwc.csv` + `dna_derived_data.csv` (Darwin Core + DNA-derived extension), `occurrence/sdm_presence_points.csv` | One record per taxon × sample, with coordinates and date | **Reportable monitoring records** for OBIS/EMODnet Biology; point-level **check of detections against modelled suitable habitat**. | Not yet tested on publishing to OBIS/GBIF. |
| `diversity/alpha_diversity.tsv`, `beta_*`, `pcoa_*`, rarefaction; `composition/*`; `summary.json`, `summary.csv` | Per sample | **MSFD D1 community indicators** (richness, Shannon) and comparison between sites/years. | Needs repeated, standardised sampling to become a trend. |

### 3.5 BAT-temporal_trends (observed change in occurrence records)

| Output | Scale / content | Policy use | Confidence and limits |
|---|---|---|---|
| `trends.csv`, `summary.json` `trends_all_groups`, `significant_group_trends` | Per group (class by default) and metric: Mann-Kendall p and tau, Sen's slope, OLS, % change per decade | **Observed status and trends** of species groups in an area (MSFD Art. 8, OSPAR QSR, HELCOM HOLAS). | Presence-only OBIS/GBIF records; sampling effort changes look like biodiversity change (rarefaction mitigates). No correction for multiple tests. |
| `species_trends.csv` (winner/loser/stable per species, with `protection`), `species_changes.csv` (gained/lost/persistent) | Per species | **Protected species with significant observed increase or decrease** next to their modelled future change. | Reporting rate, not abundance. |
| `bin_metrics.csv`, `turnover.csv`, `species_by_bin.csv`, `records.csv`, `timeseries.png`, `species_trends.png` | Per time bin (5 years by default) | Time series figures and turnover (Jaccard, Sørensen, Bray-Curtis) for reports. | Needs at least 4–5 sufficient bins for a trend. |

## 4. How the BATs chain together

```
                 ┌───────────────────────────────┐
 AOI (MPA,       │ 1. eu_protected_marine_lists:  │  species & habitat
 EEZ, MSFD  ───► │    filter by instrument        │──► checklist (AphiaIDs, EUNIS codes)
 sub-region)     └───────────────────────────────┘
        │        ┌───────────────────────────────┐
        ├──────► │ 2. SDM_MPAEU batch over        │──► current area, gain/loss/stable,
        │        │    mpaeu_taxonid × scenarios   │    binary/change rasters
        │        └───────────────────────────────┘
        │        ┌───────────────────────────────┐
        ├──────► │ 3. marine_habitat_diversity    │──► EUNIS class areas, heterogeneity
        │        │    (site + context box)        │
        │        └───────────────────────────────┘
        │        ┌───────────────────────────────┐
        ├──────► │ 4. eDNA_PEMA + edna_biodiversity│──► protected detections, DwC records,
        │        │    on samples from the area    │    presence points
        │        └───────────────────────────────┘
        │        ┌───────────────────────────────┐
        └──────► │ 5. temporal_trends (OBIS/GBIF, │──► observed trends, winners/losers
                 │    protected taxa)             │
                 └───────────────────────────────┘
                                  │
                                  ▼
                 ┌───────────────────────────────┐
                 │ 6. policy_aggregator.py        │──► indicators, area brief, Art. 17 / MSFD
                 │    join on AphiaID / EUNIS     │    tables, GIS layers, dashboard
                 └───────────────────────────────┘
```

Join keys: `aphiaid`/`mpaeu_taxonid` (lists ↔ SDM ↔ eDNA ↔ trends), EUNIS codes (lists ↔ habitat diversity), the AOI
id and polygon (all BATs). The AOI library (`aoi/`) holds one GeoJSON per site, its reference region and its context
box.

## 5. Use cases

### Use case A: protected-feature profile of an existing MPA (site management, Art. 17, MSFD)

*Question:* Which protected species and habitat types does our MPA hold, and how secure are they under climate change?

1. Site polygon from the EEA Natura 2000 dataset (`fetch_aois.py`).
2. Protected lists: all rows with `has_mpaeu_sdm`, optionally one instrument.
3. SDM batch (`run_sdm_batch.py`): current + 5 SSPs × 2 periods on the site, current on the reference region.
4. Habitat diversity on the site and on a context box with identical parameters.
5. Aggregator: per-feature table (suitable area in site, % of regional habitat, change range by 2050/2100,
   future-prospects reading, confidence), candidate protected habitat types, MSFD broad habitat types,
   heterogeneity relative to the context.

*Implemented* for Doggersbank (NL2008001) and the Gulf of Lion canyons (ESZZ16001).

### Use case B: comparing sites for a network (30 % target, MSP)

*Question:* Which of several areas protects the most listed species and habitat types now and in 2050, and which is
most heterogeneous?

Steps as in A with the `compare` scenario set (current, SSP2-4.5 and SSP5-8.5 2050) and identical habitat
parameters; the aggregator writes `network_comparison.csv` with unique (complementary) taxa and habitat types per
area. *Implemented* for the two pilots and two North Sea comparison sites (DE1003301, NL2008002).

### Use case C: eDNA as monitoring evidence, checked against the models

*Question:* Our eDNA survey found species X; is it protected, is the sample in the site, and is it inside the modelled
suitable habitat?

1. `pema_edna.py` → `edna_biodiversity.py` with sample metadata and the protected list.
2. Aggregator: protected taxa detected, samples inside the site polygon, and per sample point whether the SDM
   current binary map is suitable (site grid, else the reference region). Detections outside modelled habitat are
   flagged for expert review (misidentification, model gap or range shift).

*Implemented* and demonstrated with the eDNA BAT's synthetic 12S North Sea survey (6 samples, coordinates assumed;
labelled as synthetic everywhere).

### Use case D: observed trends next to modelled change

*Question:* Are protected species already increasing or decreasing in the area, and do the models expect further
change?

1. `temporal_trends_analysis.py --source obis --aoi <site> --protected-only true`.
2. Aggregator: group trends in plain words, protected winners/losers, joined to the SDM table by AphiaID.

*Implemented* for the four pilot/comparison sites.

## 6. What a policy maker receives

### 6.1 Indicators (`indicators.json` / `indicators.csv` per area)

| Indicator | From | Unit |
|---|---|---|
| Protected taxa with suitable habitat in the area, total and per instrument | Lists + SDM current | count |
| Share of regional suitable habitat inside the area (median over taxa) | SDM on area vs. reference region | % |
| Median projected change per SSP and period | SDM `change.pct_change` | % |
| Taxa losing > 30 % / > 50 % of suitable habitat by 2050 / 2100, under any / all SSPs | SDM batch | count |
| Area where protected-species richness declines / increases per scenario | stacked binary maps | km² |
| Climate refugia: number of taxa whose habitat stays suitable, per cell | stacked change maps (= 2) | map |
| Candidate protected habitat types, per framework; HD Annex I types; types not inferable from EUNIS | Habitat diversity + lists | count, list |
| Habitat heterogeneity (effective number of classes, Shannon) and ratio to the context box; EUNIS representativity | Habitat diversity | index, ratio, % |
| eDNA: samples inside area, protected taxa detected, detections outside modelled habitat | eDNA + lists + SDM | count, list |
| Observed trends (richness, records), protected winners/losers | Temporal trends | text, count |
| Protected taxa not assessable with SDMs | Lists + SDM species list | count, list |
| Confidence counts (high/medium/low) of the species results | rules in 6.5 | count |

### 6.2 Maps (PNG for reports, COG for GIS)

Protected-species richness now; change in richness and refugia for key scenarios (default SSP2-4.5 2050 and SSP5-8.5
2100); EUNIS habitats with candidate protected types highlighted; habitat-heterogeneity hotspots; eDNA sample points.
All with the area outline and a "modelled data" note; data credits and licences in the brief.

### 6.3 Reporting tables

1. **One-page area brief** (`brief.html`, self-contained): key numbers, maps, top 10 taxa most exposed, candidate
   habitat types, MSFD broad habitat types, eDNA and trend sections, caveat box, licences.
2. **Art. 17 support table** (`art17_support.csv`): habitat for the species in the area, share of regional habitat,
   projected change ranges, a future-prospects reading, confidence, labelled *modelled supporting information*.
3. **MSFD support table** (`msfd_support.csv`): broad habitat type extent and heterogeneity.
4. **MSP layers**: `richness_*_cog.tif`, `refugia_*_cog.tif`, plus the habitat diversity rasters.
5. **Network comparison** (`network_comparison.csv`, `index.html` dashboard).

### 6.4 Plain-language caveats (fixed text blocks, attached automatically)

Modelled suitability is not occurrence; scenarios are not predictions and do not always rank by severity; EUSeaMap is
a broad-scale model; habitat diversity is not species diversity; eDNA does not give abundance and non-detection is not
absence; occurrence-record trends are affected by sampling effort; protected status must be read with the list
notes; everything is supporting information, not an official assessment. Licence lines for MPA Europe (CC BY-NC),
EMODnet and Bio-ORACLE (CC BY), EEA Natura 2000 data.

### 6.5 Confidence labels

| Source | High | Medium | Low |
|---|---|---|---|
| SDM (per taxon and area) | ensemble model, ≥ 100 fitting records, all SSPs agree on the direction of change | single algorithm, 30–99 records, or SSPs disagree | < 30 records, or no suitable habitat in the area today |
| Habitat type | — | candidate (seabed type mapped) | possible sub-type; not inferable from EUNIS |
| eDNA detection | best-hit identity ≥ 99 % | 97–99 % | < 97 % or above species rank |
| Trend | Mann-Kendall p < alpha with ≥ 5 bins (winner/loser) | stable | insufficient data |

## 7. Delivery

| Channel | What | Status |
|---|---|---|
| **Docker image** `bmd-bat-policy:1.0.0` | `policy_aggregator.py` with CLI + `POL_*` environment variables, like the other BATs | Implemented |
| **BMD Argo workflow** | `argo/workflow.yaml`: AOI → SDM batch, habitat diversity (site + context), temporal trends in parallel → aggregator; `argo/ro-crate-metadata.json` | Implemented (not yet run on a BMD cluster) |
| **NaaVRE** | The same chain as NaaVRE cells, following [the NaaVRE SDM plan](../../docs/PLAN-Marine%20SDM%20for%20BMD%20in%20the%20NaaVRE-20261125.html) | Plan only |
| **Dashboard** | `index.html`: comparison table and links to every area brief; static, so it can be hosted anywhere | Implemented (static) |
| **Precomputed products** | Batch runs for the 333 protected taxa × scenarios × standard AOIs (`run_sdm_batch.py`, resumable, parallel) | Implemented for 4 sites + 2 reference regions |
| **Data portals** | eDNA records as Darwin Core (from `edna_biodiversity.py`); indicator layers to EMODnet/EEA formats | eDNA DwC available; portals to discuss with WP1 |

## 8. Gaps

Status as of this update (✔ closed in this folder or by another BAT, ◐ partly, ✘ open).

**Data and science**

1. ✔ Observed trends: BAT-temporal_trends exists and is chained (use case D). Its trends are from opportunistic
   records only.
2. ✘ 73 protected taxa have no SDM; 1,284 MPA Europe taxa are ESM-only and not readable. Listed per area in
   `assessability_gaps.csv`.
3. ✘ The 6 MPA Europe **habitat products** (seagrass, kelp, corals, bivalve beds, maerl, polychaete reefs) are not
   read yet.
4. ✘ Habitat diversity has no future-climate layers and does not use EUSeaMap confidence layers.
5. ✘ No EUNIS crosswalk for OSPAR and HELCOM habitats; HD landform-defined types cannot come from EUNIS at all.
6. ✔ eDNA output now has AphiaIDs, sample metadata, protected-list matching and Darwin Core (`edna_biodiversity.py`).
7. ✘ No real eDNA survey from a pilot site yet (the demonstration uses synthetic data).

**Tooling**

8. ✔ Aggregator (`policy_aggregator.py`).
9. ◐ Styled maps and a brief template exist; no basemap/coastline layer yet (offline images only).
10. ✔ SDM polygon AOI used against S3 for real Natura 2000 polygons (pilot batch).
11. ◐ Argo manifest and RO-Crate written; not run on the BMD cluster. NaaVRE not started.
12. ◐ AOI library for 4 sites; reference regions are rectangles, not official MSFD sub-region polygons.
13. ✔ Confidence labels computed.

**Users and governance**

14. ✘ Policy questions not yet confirmed with users (WP1).
15. ✘ CC BY-NC licence of the SDMs limits commercial reuse.
16. ◐ Every output states it is supporting information; a formal statement with WP1 is still needed.

## 9. Phased roadmap

### Phase 0: confirm needs (WP1, ~1 month) — open

- Validate the questions of section 2 with 3–5 users (one Art. 17 team, one MSFD authority, one MPA manager, one MSP
  planner, one convention secretariat), using the pilot briefs as the discussion material.
- Agree the indicator list (6.1) and the brief layout.

### Phase 1: aggregator and pilot briefs — done

1. ✔ AOI library (`fetch_aois.py`, `aoi/`).
2. ✔ SDM BAT with real polygon AOIs against S3 (`run_sdm_batch.py`, `pilot_runs/sdm/`).
3. ✔ `policy_aggregator.py` (indicators, confidence, tables, maps, briefs).
4. ✔ Batch runs of the protected taxa on the pilots and reference regions; habitat runs on sites and context boxes.
5. ✔ Briefs and Art. 17 / MSFD support tables for the pilots (`policy_output/`). Review with users is Phase 0.

### Phase 2: workflows, eDNA and trends (~3 months) — mostly done

1. ✔ Argo workflow + RO-Crate for the chain. ✘ Run on the BMD cluster.
2. ◐ Map templates (no basemap yet).
3. ✘ Read the 6 MPA Europe habitat products.
4. ✔ eDNA → AphiaID → protected list → SDM check (use case C), demonstrated on synthetic data. ✘ A real survey.
5. ✔ Temporal trends chained (use case D).
6. ✘ NaaVRE version.

### Phase 3: dashboard and scale-up (~3–4 months)

1. ✘ Precompute indicators for all marine Natura 2000 sites and MSFD sub-regions (official polygons).
2. ◐ Static dashboard done; ✘ on-demand runs for user polygons via Argo.
3. ✘ EUSeaMap confidence; OSPAR/HELCOM EUNIS crosswalks.

### Phase 4: sustain

Rebuild lists after legal or taxonomic updates; re-run when MPA Europe, EUSeaMap, Bio-ORACLE or OBIS release new
versions; version every brief with its RO-Crate; align with the next Art. 17 / Art. 12 and MSFD cycles.

## 10. Implementation in this folder

| File | What it does |
|---|---|
| `fetch_aois.py` | Builds the AOI library: Natura 2000 polygons from the EMODnet Human Activities WFS (EEA data), reference regions and context boxes; writes `aoi/aois.csv` and GeoJSON |
| `run_sdm_batch.py` | Runs BAT-SDM_MPAEU inside its image over the protected list for several AOIs and scenario sets; parallel, resumable, writes `runs.csv` and `not_modelled.csv` |
| `policy_aggregator.py` | Reads all BAT outputs and writes, per area, indicators, tables, GeoTIFFs, PNG maps and `brief.html`; plus `network_comparison.csv`, `index.html`, `run_manifest.json` |
| `run_pilot.sh` | Reproduces the pilot: AOIs → SDM batch → habitat, trends, eDNA runs → aggregator → validation |
| `tests/test_unit.py`, `tests/validate_outputs.py` | Offline unit tests on synthetic BAT outputs; independent checks of the pilot outputs |
| `argo/workflow.yaml`, `argo/ro-crate-metadata.json` | BMD Argo workflow for the chain and its RO-Crate description |
| `Dockerfile`, `requirements.txt` | Image `bmd-bat-policy:1.0.0` |
| `README.md`, `VALIDATION.md` | Usage, outputs, rules; pilot results and checks |

## Appendix A. Every BAT output and its policy use

| BAT / file | Content | Used by the aggregator for | Policy use |
|---|---|---|---|
| **Protected lists** `eu_protected_marine_species.csv` | 406 taxa, instruments, ids | taxon selection, instrument columns, name/AphiaID matching | checklist per instrument |
| `eu_protected_marine_habitats.csv` | 314 habitat types, EUNIS codes | candidate habitat types | Annex I / convention habitat screening |
| `mpaeu_s3_sdm_species.csv` | copy of the SDM species list | — (the SDM BAT's own copy is used) | cross-reference |
| `raw/eunis/crosswalk_*`, `eunis_marine_2022_codes.csv` | EUNIS 2022 ↔ Annex I | (via the habitat CSV) | crosswalk audit |
| `build_log.json`, `VALIDATION.md` | unresolved names, exclusions, coverage | — | assessability and transparency |
| **SDM** `summary.json` / `summary.csv` | statistics, change, threshold, species, licence | species table, indicators, Art. 17 table | habitat for species, future prospects |
| `suitability_cog.tif` | 0–100 suitability | — (available for maps) | detailed maps |
| `binary_cog.tif` | suitable / not | richness stacks, eDNA point check | richness maps, MSP layers |
| `change_cog.tif` | loss / stable / gain | refugia stacks | climate refugia |
| `quicklook.png` | map | — | analyst check |
| `ssp_summary.csv/json`, `ssp_overview.png` (SSP runner) | 11 scenarios for one taxon | — (batch uses single runs; same numbers) | species fact sheet |
| `data/mpaeu_sdm_species.csv` | methods, fit points | model choice, confidence, assessability | confidence statement |
| **Habitat diversity** `summary.json` | area, diversity per scheme with class tables, window stats, terrain, environment, warnings | heterogeneity, EUNIS classes, MSFD BHT, representativity | designation, MSFD D1/D6 |
| `classes.csv`, `summary.csv` | class areas; one row per scheme | (same content as summary.json) | tables |
| `class_eunis_cog.tif` | EUNIS classes | protected-habitat map | habitat maps |
| `diversity_<primary>_cog.tif` | moving-window diversity | heterogeneity hotspot map | MSP |
| `class_<other schemes>_cog.tif`, `terrain_cog.tif`, `environment_cog.tif`, `quicklook.png` | classes, morphology, environment | — (GIS layers passed through) | seafloor features, context |
| **eDNA** `pema_edna.py` outputs (`tax_assigned_table.tsv`, ASV/OTU tables, `run_summary.json`) | ASVs, taxonomy, QC | via `edna_biodiversity.py` | monitoring evidence, QA |
| `detection/protected_species_detected.tsv` | protected detections | eDNA table, indicators | protected taxa detected |
| `detection/species_detections.tsv` | identity, confidence, AphiaID | eDNA confidence label | quality of identification |
| `occurrence/sdm_presence_points.csv` | detection × sample points | point check against SDM | model validation, range shifts |
| `occurrence/occurrences_dwc.csv`, `dna_derived_data.csv` | Darwin Core records | — | reporting to OBIS/EMODnet Biology |
| `summary.json` (samples metadata) | coordinates, dates, sites | samples inside area, sample map | survey description |
| `diversity/*`, `composition/*`, `summary.csv` | alpha/beta diversity, composition | — (listed for D1 use) | MSFD D1 community indicators |
| **Temporal trends** `summary.json` | trends_all_groups, species status, totals | trend headline | MSFD Art. 8, QSR, HOLAS |
| `species_trends.csv` | winner/loser per species with protection | protected trend table | observed change of listed species |
| `trends.csv`, `bin_metrics.csv`, `turnover.csv`, `species_changes.csv`, `species_by_bin.csv`, `records.csv`, PNGs | metrics per group and bin, turnover, raw records | — (linked from the brief folder) | time-series figures, turnover |
