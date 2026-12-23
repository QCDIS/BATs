# BATs

Biodiversity Analysis Tools (BATs) for the marine realm, developed for the Biodiversity Meets Data (BMD) project.
The analysis BATs are self-contained Python tools packaged as Docker images, so they can run as a step in a workflow
engine (Argo in BMD, or NaaVRE).

## The BATs

| BAT | What it does | Based on |
|---|---|---|
| [BAT-eDNA_PEMA](./src/BAT-eDNA_PEMA/README.md) | eDNA metabarcoding: turns paired-end amplicon reads (16S/18S, COI, ITS, 12S) into an ASV/OTU abundance table with a taxonomy for each ASV/OTU. Re-implements PEMA's Nextflow pipeline as one Python file (`pema_edna.py`) and one Docker image. `edna_biodiversity.py` turns that table into community composition, alpha/beta diversity, species detections and Darwin Core occurrence records (for SDMs, OBIS/GBIF), flagging EU protected species. | [PEMA](https://github.com/hariszaf/pema) v3.0.0 |
| [BAT-SDM_MPAEU](./src/BAT-SDM_MPAEU/README.md) | Marine species distribution and habitat suitability: reads the published MPA Europe SDMs (12,039 species) from the public `s3://obis-maps/sdm/` bucket, clips them to an area of interest, and reports suitability statistics, suitable area in km², and gain/loss under future climate: SSP1-2.6, SSP2-4.5, SSP3-7.0, SSP4-6.0 and SSP5-8.5, each for 2030–2050 (`dec50`) and 2080–2100 (`dec100`). `data/aoi/` bundles 468 ready-to-use polygon AOIs for the EU marine realm (MPA Europe study area, EU member-state EEZs, MSFD regions and subregions, OSPAR/HELCOM/Barcelona/Bucharest convention areas, ICES ecoregions, IHO sea areas and 356 marine Natura 2000 sites), indexed in `data/aoi/aois.csv` and usable directly as `--aoi /app/data/aoi/<folder>/<file>.geojson`; `build_aois.py` rebuilds them from the source services. `mpa_sdm_ssp_analysis.py` runs `current` and all selected SSP × period layers in one go and writes `ssp_summary.csv`/`.json` and an `ssp_overview.png`. `build_species_list.py` lists every taxon with published outputs in the bucket in `data/mpaeu_sdm_species.csv` (12,039 taxa, with taxonomy, available methods and scenarios, and an EU-protected flag; 333 are EU-protected). `mpa_sdm_analysis.R` (own image, `Dockerfile.r`) **fits** an MPA Europe-style SDM for one species instead of reading the published one: a fork of the upstream `mpaeu_sdm` pipeline that calls the vendored `obissdm` package (maxent, random forest, xgboost and their ensemble, current and SSP layers), for refitting with today's OBIS/GBIF data, another extent or your own occurrences. `--fit-mode` chooses how the hyper-parameters are set: `tune` (grid search on this data, default), `pretrained` (the published model's values from its `log.json`) or `finetune` (a small grid around those values); `--esm auto` fits an ensemble of small models (ESM) for rare species with 10–29 fit points, as upstream does. Its outputs use the published file layout, so `mpa_sdm_analysis.py --base-url` reads them. | [MPA Europe](https://mpa-europe.eu/) SDMs by OBIS |
| [BAT-LIST-Species_Habitats](./src/BAT-LIST-Species_Habitats/README.md) | Input lists for BAT-SDM_MPAEU: 406 EU-protected marine species (one row per WoRMS AphiaID, with GBIF Backbone keys, OBIS taxon ids and Catalogue of Life ids) and 314 protected or threatened marine habitat types (with EUNIS 2022 codes and key species ids), merged from the Habitats and Birds Directives, OSPAR, the Barcelona Convention and the HELCOM Red List. `eu_directives.csv` lists all 1,445 taxa of the EU directives (HD Annexes II/IV/V, BD Annexes I/II/III, Reg. 2019/1241 Annex I; all groups, not only marine), with the listed names mapped to WoRMS, OBIS, GBIF, COL and EUNIS (`build_eu_directives.py`). `build_lists.py` rebuilds both marine CSVs from the official sources in `raw/`; `validate_lists.py` checks them. `mpaeu_s3_sdm_species.csv` is a copy of the SDM BAT's species list, for cross-referencing. `build_eu_directives.py` writes `eu_directives.csv`: all 1,445 taxa listed in the Habitats Directive (Annexes II, IV, V), the Birds Directive (Annexes I, II, III) and Reg. (EU) 2019/1241 Annex I, all groups not only marine, matched to WoRMS, OBIS, GBIF, Catalogue of Life and the EUNIS species checklist. | Official texts, WoRMS, GBIF, OBIS, Catalogue of Life, EUNIS 2022 |
| [BAT-marine_habitat_diversity](./src/BAT-marine_habitat_diversity/README.md) | Marine habitat and seafloor heterogeneity: for an area of interest, derives seabed morphology (slope, VRM rugosity, BPI, landform classes) from EMODnet bathymetry, adds EUSeaMap 2025 substrate / biozone / EUNIS habitats and Bio-ORACLE seafloor temperature, salinity and currents, builds habitat class maps (incl. combined and k-means classes) and computes habitat richness, Shannon and Simpson diversity for the whole area and in a moving window. Ships with a small Iroise Sea sample dataset for offline tests, and is validated on the same North Sea and European extents as the SDM BAT. | EMODnet Bathymetry, EMODnet Seabed Habitats, Bio-ORACLE v3 |
| [BAT-temporal_trends](./src/BAT-temporal_trends/README.md) | Temporal trends in marine biodiversity: per time bin and taxonomic group, effort-standardised species richness (rarefaction), Shannon/Simpson, community shares and abundance, Mann-Kendall/Sen trend tests, compositional turnover (Jaccard, Baselga, Bray-Curtis), species gained/lost and winners/losers, from OBIS, GBIF or your own Darwin Core data, optionally limited to EU-protected species. | OBIS and GBIF APIs, Darwin Core |
| [BAT-Policy](./src/BAT-Policy/README.md) | BAT outputs for policy makers: `policy_aggregator.py` joins the outputs of the other BATs for an area (a Natura 2000 site) on WoRMS AphiaID and EUNIS codes and writes indicators, a one-page area brief, Habitats Directive Art. 17 and MSFD support tables, GeoTIFF layers (protected-species richness, climate refugia) and a dashboard. `fetch_aois.py` builds the AOI library, `run_sdm_batch.py` runs the SDM BAT over the protected list, `argo/` chains everything as a BMD Argo workflow. Plan: [PLAN.md](./src/BAT-Policy/PLAN.md). | All BATs above, EEA Natura 2000 |
| [BAT-Output](./src/BAT-Output/README.md) | Natura2000 dashboard: an R script (`render_dashboard.R`) renders a Quarto dashboard (species lists, EUNIS and Annex I habitat maps and metrics, sampling and data quality) from one JSON file into a single self-contained HTML page with the data embedded. Ships an example JSON with synthetic map geometry. The navbar carries the BMD logo (left) and the LifeWatch ERIC logo (right). | Quarto, R (leaflet, DT, ggplot2) |
| [BAT-CAPTAIN](./src/BAT-CAPTAIN/README.md) | Conservation prioritisation under a budget: `captain_planning.py` decides which planning units to protect, and in what order, for one objective (protect a share of every protected species' habitat, reach an area target such as 30 %, maximise area, or in simulations minimise species/value loss) with the pretrained reinforcement-learning policies of CAPTAIN, and compares them at the same budget with random, greedy and greedy-complementarity baselines. Works on CAPTAIN-simulated systems, on a planning-unit grid built from BAT-SDM_MPAEU habitat-suitability rasters (existing Natura 2000 sites can be locked in), or on Marxan-style tables. Reference to the original code: [DOCS-CAPTAIN.md](./src/BAT-CAPTAIN/DOCS-CAPTAIN.md); plan: [PLAN.md](./src/BAT-CAPTAIN/PLAN.md). | [CAPTAIN](https://github.com/captain-project/captain-project) v0.1.15, BAT-SDM_MPAEU |
| [BAT-Viewer](./src/BAT-Viewer/README.md) | Species records and habitat types of one marine Natura 2000 site (version 0.2.0). `site_viewer.py` downloads OBIS and GBIF records for the site and a year range, cleans and deduplicates them, resolves them to WoRMS, maps EUSeaMap 2025 EUNIS habitats (plus EMODnet Annex I and survey maps) and runs six policy modules for the BMD milestones MS24–MS27: invasive and non-indigenous species, MSFD and WFD, Habitats and Birds Directives (incl. Standard Data Form and Art. 17 context), Nature Restoration Regulation habitat groups and species, and GBF / 30 % indicators. Its outputs feed a BAT-Policy site brief (`policy_aggregator.py --viewer`); `ui/render_ui.R` (R, leaflet, Quarto) renders a self-contained dashboard (BMD and LifeWatch ERIC logos in the navbar), the brief as a PDF and a site picker for 356 marine sites. Argo workflow in `argo/`. | OBIS, GBIF, WoRMS, EMODnet, EEA, JRC/EASIN; UI modelled on BAT-Output |

BAT-eDNA_PEMA, BAT-SDM_MPAEU, BAT-marine_habitat_diversity, BAT-temporal_trends, BAT-CAPTAIN and BAT-Viewer each contain a `Dockerfile` and a `run_validation.sh` that builds the image and runs
every test configuration in Docker. BAT-SDM_MPAEU has two tools, so its files carry a language suffix: `Dockerfile.py` and `run_validation_py.sh` for the Python tool, `Dockerfile.r` and `run_validation_r.sh` for the R refit. BAT-Policy has a `Dockerfile` and a `run_pilot.sh` that runs the other BATs
for 4 Natura 2000 pilot sites and aggregates the results. BAT-Viewer has a second image for its UI (`ui/Dockerfile`). All eight folders have a `VALIDATION.md` with the results.

Every BAT folder also has a `REPORT.md` (plan, design decisions and implementation notes) next to its `README.md`.
The analysis BATs also have a one-page `DESCRIPTION.md` (overview, current status, methods, inputs and outputs, policy relevance and planned updates) for readers who
want the tool in brief: [BAT-SDM_MPAEU](./src/BAT-SDM_MPAEU/DESCRIPTION.md), [BAT-eDNA_PEMA](./src/BAT-eDNA_PEMA/DESCRIPTION.md),
[BAT-marine_habitat_diversity](./src/BAT-marine_habitat_diversity/DESCRIPTION.md), [BAT-temporal_trends](./src/BAT-temporal_trends/DESCRIPTION.md),
[BAT-Policy](./src/BAT-Policy/DESCRIPTION.md), [BAT-CAPTAIN](./src/BAT-CAPTAIN/DESCRIPTION.md) and [BAT-Viewer](./src/BAT-Viewer/DESCRIPTION.md).
Tunable values (thresholds, defaults, file names, map styling) are named constants in a settings block near the
top of each script, so they can be changed in one place.

Planned marine BATs (see [BMD-Slack.md](./BMD-Slack.md)): a fifth marine BAT is still open.

## Repository layout

```
BATs/
├── src/
│   ├── BAT-eDNA_PEMA/                        # BAT: eDNA metabarcoding (Python + Docker)
│   ├── BAT-SDM_MPAEU/                        # BAT: marine SDM / habitat suitability (Python + Docker)
│   ├── BAT-LIST-Species_Habitats/            # BAT input: EU-protected marine species and habitat lists (CSV)
│   ├── BAT-marine_habitat_diversity/         # BAT: marine habitat / seafloor diversity (Python + Docker)
│   ├── BAT-Policy/                           # BAT outputs for policy makers: plan, aggregator, briefs (Python + Docker)
│   ├── BAT-CAPTAIN/                          # BAT: conservation prioritisation under a budget with CAPTAIN (Python + Docker)
│   ├── BAT-Output/                           # Natura2000 dashboard: JSON -> self-contained HTML (R + Quarto + Docker)
│   ├── BAT-Viewer/                           # BAT: species, habitats and MS24–MS27 policy modules of a marine Natura 2000 site; brief PDF, dashboard (Python + R/Quarto + Docker)
│   ├── BAT-temporal_trends/                  # BAT: temporal trends in marine biodiversity (Python + Docker)
│   ├── BIO-PEMA/                             # upstream: PEMA Nextflow pipeline (reference for BAT-eDNA_PEMA)
│   ├── BIO-MPA-mpaeu_sdm-main/               # upstream: MPA Europe SDM modelling code (R)
│   ├── BIO-MPA-mpaeu_msdm-main/              # upstream: obissdm R package (OBIS/GBIF data functions)
│   ├── BIO-MPA-mpaeu_maps-main/              # upstream: MPA Europe SDM products, access notes and notebooks
│   ├── BIO-MPA-mpaeu_map_platform-main/      # upstream: MPA Europe Shiny/Quarto maps platform
│   ├── BIO-MarineSDMs-main/                  # upstream: Marine SDM Quarto book (MarineBON)
│   ├── BIO-captain-project-main/             # upstream: CAPTAIN, AI-based conservation prioritisation
│   ├── BIO-captain-notebooks-main/           # upstream: CAPTAIN example Jupyter notebooks
│   ├── Example-BMD-SDMExample/               # BMD example: annotated SDM workflow in R
│   ├── Example-BMD-freshwater_sdm_IAS/       # BMD example: freshwater SDM workflow (Docker Compose)
│   └── Example-BMD-bat-workflow-manifests-main/  # BMD example: Argo workflow manifests + RO-Crate metadata
├── .claude/                                  # Claude Code skills for working on the BATs (README.md lists them; see below)
├── aoi_runs/                                 # local-only: SDM, temporal-trends and habitat-diversity results over all AOIs (README.md + runner/ in Git)
├── graphify-out/                             # graphify knowledge graph of the repository (graph.html, GRAPH_REPORT.md)
├── docs/                                     # policy framework, Natura 2000 map, research reports, plans, scan reports, background PDFs
├── archive/                                  # zipped upstream repos (not in Git) and two prototype scripts
├── DATASET.md                                # inventory of the datasets, endpoints and variables each BAT uses
├── AGENTS.md                                 # guidance for coding agents: conventions, validation, shared data
├── knowledge-graph.png                       # image of the knowledge graph shown in this README
├── BMD-Slack.md                              # list of freshwater and marine BATs (WP5 channel, 2026-10-30)
└── LICENSE                                   # Apache 2.0
```

Folder prefixes: `BAT-` = tools built here, `BIO-` = third-party upstream code kept for reference,
`Example-` = examples from the BMD project.

## Claude Code skills

Project skills in [.claude/skills/](./.claude/skills/) (also listed in [.claude/README.md](./.claude/README.md)) load
automatically when Claude Code runs in this repository. Coding agents should also read [AGENTS.md](./AGENTS.md)
for the repository's conventions, validation workflow and shared-data rules:

| Skill | Use it to |
|---|---|
| `biodiversity-indicators` | Choose, calculate, validate and interpret biodiversity indicators from occurrences, SDMs, stacked SDMs, traits, habitats and pressures (incl. MSFD evidence). |
| `sdm-mpaeu-run` | Run BAT-SDM_MPAEU for one or many species, one or all SSP scenarios and areas, including batch runs over the protected species list. |
| `edna-pema-run` | Run BAT-eDNA_PEMA on amplicon reads and analyse the results with `edna_biodiversity.py`, write its YAML config, or compare it with the PEMA Nextflow pipeline. |
| `viewer-run` | Run BAT-Viewer for a marine Natura 2000 site: records, habitats, listed and non-indigenous species, the site brief and the dashboard/PDF. |
| `habitat-diversity-run` | Run BAT-marine_habitat_diversity for an area of interest and compare habitat diversity between areas. |
| `temporal-trends-run` | Run BAT-temporal_trends on OBIS, GBIF or Darwin Core data and report trends, turnover and winners/losers. |
| `policy-brief` | Produce area briefs, indicators and Art. 17 / MSFD support tables for Natura 2000 sites with BAT-Policy, or add a site to the pilot. |
| `bundled-data-sync` | Check and refresh the copies of the protected lists and the SDM species list that other BATs bundle. |
| `protected-lists` | Query, subset, rebuild or extend the EU protected marine species and habitat lists. |
| `bat-validate` | Build a BAT in Docker, run its validation, and update its `VALIDATION.md` from the real results. |
| `new-bat` | Scaffold a new BAT under `src/BAT-<name>/` following the conventions of the existing ones. |
| `argo-manifest` | Write an Argo `workflow.yaml` and RO-Crate metadata so a BAT image runs as a BMD workflow, or plan a NaaVRE workflow. |

## Knowledge graph

![Repository knowledge graph](./knowledge-graph.png)

[graphify-out/](./graphify-out/) holds a graphify knowledge graph of the
repository (last rebuilt 2026-12-18): open `graph.html` in a browser to explore it, or read `GRAPH_REPORT.md` for the
summary and main communities. Rebuild it with `/graphify` in Claude Code.

## Docs

- [DATASET.md](./DATASET.md): every dataset, service endpoint, bundled data file and variable the BATs use, per BAT.
- [MPA Europe SDM scan report](./docs/Project-MPAEU/BIO-MPA_mpaeu_scan_report.html): review of the MPA Europe SDM code.
- [Freshwater SDM scan report](./docs/Project-BMD/BMD-freshwater_sdm_IAS_scan_report.html): review of the freshwater SDM example.
- [Marine SDM for NaaVRE plan](./docs/PLAN-Marine%20SDM%20for%20BMD%20in%20the%20NaaVRE-20261125.html): plan for running the marine SDM BAT in the NaaVRE.
- [Marine study areas and Natura 2000 extents](./docs/DOCS-marine_natura2000_extents_summary.html): interactive map of the study extents used by the BATs, with Natura 2000 site points and habitat polygons, the BATs' study areas (Iroise Sea, Dogger Bank, North Sea, Cap de Creus), a loading status for each layer, clustered site points, popups and feature highlighting. [DOCS-marine_natura2000_extents_summary-verify.mjs](./docs/DOCS-marine_natura2000_extents_summary-verify.mjs) is a Playwright script that checks the map against the live services (zoom transitions, layer loading).
- [BAT outputs for policy makers](./src/BAT-Policy/PLAN.md): plan for turning BAT outputs into indicators, maps and reporting templates for marine policy (MSFD, Habitats/Birds Directives, MPAs, MSP); implemented in [src/BAT-Policy](./src/BAT-Policy/README.md).
- [EU marine policy framework for the BATs](./docs/DOCS-policy_eu_marine_biodiversity.md) ([简体中文](./docs/DOCS-policy_eu_marine_biodiversity.zh.md); [single-page HTML](./docs/DOCS-policy_eu_marine_biodiversity.html) in English, Chinese or both, rebuilt with `python docs/DOCS-policy_eu_marine_biodiversity_html-build.py`): sourced overview (status Dec 2026) of the EU laws, strategies, reporting obligations and regional sea conventions the BAT outputs can support, with a findings table, gaps and unverified items.
- [Question 0 – EU policy and the BMD milestones MS24–MS27](./docs/Question_0-EU_policy.md) ([single-page HTML](./docs/Question_0-EU_policy.html): a shorter concept page for MS24–MS27 across terrestrial, freshwater and marine systems, with a VRE blueprint and roadmap): research report (16 Dec 2026) on the IAS Regulation, MSFD/WFD, Habitats and Birds Directives, Nature Restoration Regulation, EU Biodiversity Strategy and GBF; for each milestone it covers the reporting cycle, methods and data, current BAT coverage and the recommended next BAT features, aligned with the official BMD concept documents in [Project-BMD/](./docs/Project-BMD/).
- Research blueprints for three BMD question sets: [Question 1 – Biodiversity data](./docs/Question_1-biodiversity_data.html) (data sources, data architecture, standards and a roadmap for species, eDNA, habitat, citizen-science and pressure data across terrestrial, freshwater and marine realms), [Question 2 – Biodiversity analyses](./docs/Question_2-biodiversity_analyses.html) (methods, tools and a VRE architecture for population monitoring, species trends, sensors, marine genetics, restoration and land-use change), and [Question 3 – Biodiversity monitoring](./docs/Question_3-biodiversity_monitoring.html) (methods, data, indicators and decision workflows for species and habitat status, drivers and pressures, and conservation and management effectiveness).
- [Research/](./docs/Research/): research reports on essential variables for BMD (Dec 2026). Each topic was researched separately with Claude and with Gemini, so the two reports can be compared. Every report has a Markdown source and an HTML page in English, Dutch, 简体中文 or any two side by side.
  - Marine mammal abundance and the five prioritised EBVs: the Species Abundance EBV, seal abundance (OSPAR M-3) as a first target, what the BATs already supply, and gap maps and accuracy tiers that could feed BAT-CAPTAIN. Claude: [HTML](./docs/Research/RESEARCH-Marine_Mammel_EBV-Claude/RESEARCH-Marine_Mammel_EBV-Claude.html), [Markdown](./docs/Research/RESEARCH-Marine_Mammel_EBV-Claude/RESEARCH-Marine_Mammel_EBV-Claude.md); Gemini: [HTML](./docs/Research/RESEARCH-Marine_Mammel_EBV-Gemini.html), [Markdown](./docs/Research/RESEARCH-Marine_Mammel_EBV-Gemini.md).
  - Species abundance across EBVs, ECVs and EOVs: the GEO BON, GCOS and GOOS frameworks compared, European prioritisation, monitoring gaps and accuracy requirements, with datasets and APIs. The Claude report (English, Dutch, Chinese) has a catalogue of 174 species with their latest estimate, unit, area, year and source, linked to its map; the Gemini HTML has a filterable priority species matrix. Claude: [HTML](./docs/Research/RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude/RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude.html), [Markdown](./docs/Research/RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude/RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude.md); Gemini: [HTML](./docs/Research/RESEARCH-Species_Abundance_Prioritized_EBVs_ECVs_EOVs-Gemini.html), [Markdown](./docs/Research/RESEARCH-Species_Abundance_Prioritized_EBVs_ECVs_EOVs-Gemini.md).
  - The Claude folders also hold the Dutch and Chinese Markdown, the research notes and `build_html.py`, which rebuilds the HTML page.
- BMD BAT dashboard designs: [version 1 (IRP2)](./docs/BMD-BAT-Dashboard-v1_IRP2.png) and [version 2 (D5.2)](./docs/BMD-BAT-Dashboard-v2_D5.2.png).
- [LIST-Species_Habitats.xlsx](./docs/LIST-Species_Habitats.xlsx): the four species and habitat lists in one workbook (`eu_directives`, `mpaeu_s3_sdm_species`, `eu_protected_marine_species`, `eu_protected_marine_habitats`), for reading in Excel.
- [Biodiversity indicators guide](./docs/DOCS-biodiversity_indicators.html): how to select, calculate and interpret biodiversity indicators for SDM-based BMD work (companion to the `biodiversity-indicators` skill). Switch between English, 简体中文 or both (bilingual) with the buttons in the header or `?lang=en|zh|both`.
- [PlutoF DNA and eDNA research guide](./docs/DOCS-plutof_dna_edna_research_guide.html): the DNA and eDNA data types in PlutoF and how to use them for research, in English, 简体中文 or both (buttons in the header or `?lang=en|zh|both`).
- [How the MPA Europe SDMs are made](./src/BAT-SDM_MPAEU/DOCS-obissdm_mpaeu_sdm.md): guide to the `obissdm` R package and the `mpaeu_sdm` pipeline behind the published SDMs, the datasets they need, and what each file BAT-SDM_MPAEU reads means; with a data-flow diagram ([draw.io](./src/BAT-SDM_MPAEU/DOCS-obissdm_mpaeu_sdm_dataflow.drawio), [PNG](./src/BAT-SDM_MPAEU/DOCS-obissdm_mpaeu_sdm_dataflow.drawio.png)).
- [BAT-Viewer plan](./src/BAT-Viewer/PLAN.md) (implemented in [src/BAT-Viewer](./src/BAT-Viewer/README.md), version 0.2.0; prototype review in [PROTOTYPE.md](./src/BAT-Viewer/PROTOTYPE.md)): a site viewer for marine Natura 2000 sites, linked to the BMD policy milestones MS24–MS27 (IAS Regulation; MSFD and WFD; Habitats and Birds Directives; Nature Restoration Regulation, Biodiversity Strategy and GBF).
- [BAT-CAPTAIN plan](./src/BAT-CAPTAIN/PLAN.md) (implemented in [src/BAT-CAPTAIN](./src/BAT-CAPTAIN/README.md)): a BAT that wraps CAPTAIN (Conservation Area Prioritization Through Artificial INtelligence) to answer "with a budget B, which sea areas should be protected, and in what order, to meet one policy objective?". [DOCS-CAPTAIN.md](./src/BAT-CAPTAIN/DOCS-CAPTAIN.md) describes the original CAPTAIN v0.1.15 code in `src/BIO-captain-project-main`, with a diagram ([draw.io](./src/BAT-CAPTAIN/DOCS-CAPTAIN.drawio), [PNG](./src/BAT-CAPTAIN/DOCS-CAPTAIN.drawio.png)).
- [The original PEMA pipeline](./src/BAT-eDNA_PEMA/DOCS-PEMA.md): reference to the PEMA v3.0.0 Nextflow pipeline kept in `src/BIO-PEMA`, written from its source code (noting where PEMA's own documentation disagrees), with a mapping to `pema_edna.py` and a workflow diagram ([draw.io](./src/BAT-eDNA_PEMA/DOCS-PEMA.drawio), [PNG](./src/BAT-eDNA_PEMA/DOCS-PEMA.drawio.png)) in the same layout as the `pema_edna` diagram.
- How each BAT works: the READMEs of [BAT-temporal_trends](./src/BAT-temporal_trends/README.md#analysis-methods), [BAT-marine_habitat_diversity](./src/BAT-marine_habitat_diversity/README.md#analysis-methods) and [BAT-eDNA_PEMA](./src/BAT-eDNA_PEMA/README.md#analysis-methods) now have an "Analysis methods" section, and each tool has a draw.io data-flow diagram with a PNG export: [temporal_trends_analysis](./src/BAT-temporal_trends/temporal_trends_analysis.drawio-1.%20Run%20flow.png), [habitat_diversity_analysis](./src/BAT-marine_habitat_diversity/habitat_diversity_analysis.drawio-1.%20Run%20flow.png), [pema_edna](./src/BAT-eDNA_PEMA/pema_edna.drawio-1.%20Run%20flow.png), [edna_biodiversity](./src/BAT-eDNA_PEMA/edna_biodiversity.drawio.png), [mpa_sdm_analysis](./src/BAT-SDM_MPAEU/mpa_sdm_analysis.py.drawio-1.%20Run%20flow.png), [mpa_sdm_analysis.R](./src/BAT-SDM_MPAEU/mpa_sdm_analysis.R.drawio-1.%20Run%20flow.png), [policy_aggregator](./src/BAT-Policy/policy_aggregator.drawio-1.%20Run%20flow.png), [captain_planning](./src/BAT-CAPTAIN/captain_planning.drawio-1.%20Run%20flow.png) and [site_viewer](./src/BAT-Viewer/site_viewer.drawio-1.%20Run%20flow.png) (the `.drawio` source sits next to each PNG). The diagrams of `temporal_trends_analysis`, `habitat_diversity_analysis`, `pema_edna`, `mpa_sdm_analysis.R`, `policy_aggregator`, `captain_planning` and `site_viewer` also have a simplified *Overview (report)* tab for report documentation, exported as `<name>.drawio-3. Overview (report).png`. The overviews of `habitat_diversity_analysis` and `pema_edna` now use the same layout as the BAT-Viewer one: inputs, numbered analysis steps and outputs in three columns, in plain wording (`pema_edna` keeps its earlier version in a tab and PNG ending in `-Original`).
- [biomod2 workflow functions diagram](./docs/SCHEMA_BIOMOD2_WORKFLOW_functions.png): the biomod2 ensemble SDM workflow, from the [MarineSDMs book](https://marinebon.org/MarineSDMs/ensemble.html).
- [GBIF vs. OBIS](./docs/DOCS-GBIF-OBIS_WoRMS.md): how the two handle taxonomic names and identifiers (WoRMS).

Background documents (PDFs), grouped by source:

- [Project-BMD/](./docs/Project-BMD/): BMD co-design activity report (Spain 2026), the freshwater SDM scan report, and the BMD milestone concept documents MS24 (IAS Regulation), MS25 (MSFD and WFD), MS26 (Habitats and Birds Directives) and MS27 (Nature Restoration Regulation, EU Biodiversity Strategy and Kunming-Montreal GBF) that BAT-Viewer's policy modules follow.
- [Project-MPAEU/](./docs/Project-MPAEU/): the MPA Europe data paper the SDM BAT is based on, and the MPA Europe SDM scan report.
- [Project-MarcoBolo/](./docs/Project-MarcoBolo/): MARCO-BOLO deliverable D5.1.
- [Project-eDNAqua/](./docs/Project-eDNAqua/): eDNAqua-Plan deliverables on European aquatic eDNA monitoring workflows.
- [Organization-LWE_VLIZ/](./docs/Organization-LWE_VLIZ/) and [Organization-Naturalis/](./docs/Organization-Naturalis/): SDM papers from LWE/VLIZ and Naturalis.
- [References/](./docs/References/): SDM method papers (Maxent, open marine SDM frameworks, Natura 2000 habitat modelling) at the top level, and the papers behind the analysis methods of the other BATs in topic folders: `Biodiversity time series` (BioTIME and assemblage time series), `Compositional turnover` (Jaccard, Sørensen, Bray-Curtis, Baselga partitioning), `Diversity, richness and effort` (Shannon, Simpson, Chao1, rarefaction), `Trend tests` (Mann-Kendall, Sen's slope), `Data standards and sources` (Darwin Core) and `eDNA` (PEMA).

## Validation results and test data

The validation and scenario outputs are kept in Git, so the numbers in each `VALIDATION.md` can be checked
against the actual files:

| Folder | Content | Size |
|---|---|---|
| `src/BAT-eDNA_PEMA/validation_runs/`, `validation_runs_rerun_20261130-1151/`, `validation_runs_rerun_20261130-1631/`, `validation_runs_rerun_20261202-0935/` | Four full validation runs of every test configuration; the 2026-12-02 run checks the images after the crest4 fix (14/14 runs, 182/182 checks, result tables identical to `validation_runs/`) | ~385 MB each |
| `src/BAT-eDNA_PEMA/biodiversity_runs/` | `edna_biodiversity.py` validation (2026-12-01) on the PEMA outputs of `validation_runs/` and on the synthetic survey: the run behind the 188/188 checks cited in [VALIDATION.md](./src/BAT-eDNA_PEMA/VALIDATION.md) (9 runs, 5 error cases, `biodiversity_report.md`, `commands_and_results.txt`) | ~3 MB |
| `src/BAT-eDNA_PEMA/biodiversity_runs_rerun_20261202-0935/` | `edna_biodiversity.py` validation (2026-12-10) on the PEMA outputs of `validation_runs_rerun_20261202-0935` and on the synthetic survey: 9 runs, 36/36 unit tests, 188/188 independent checks, results identical to the 2026-12-01 validation (see [VALIDATION.md](./src/BAT-eDNA_PEMA/VALIDATION.md)) | ~4 MB |
| `src/BAT-SDM_MPAEU/validation_runs/`, `validation_runs_20261130T115116Z/` | SDM validation runs | ~2 MB each |
| `src/BAT-SDM_MPAEU/validation_runs_20261202_aoi/` | Validation of the bundled AOIs: 10 real S3 runs on bundled AOIs plus error cases (`run_aoi_validation_py.sh`) | ~2 MB |
| `src/BAT-SDM_MPAEU/validation_runs_r_20261211/` | `mpa_sdm_analysis.R` validation (`run_validation_r.sh`): *Sebastes norvegicus* (AphiaID 151324) refitted over the North Atlantic with today's OBIS/GBIF data and with the pipeline's own QC'd points, error cases, analyses of the refits with `mpa_sdm_analysis.py --base-url`, and a comparison with the published model (`tests/compare_r_published.py`) | ~28 MB |
| `src/BAT-SDM_MPAEU/scenario_runs_20261130_all_ssp/` | Europe and North Sea runs for every SSP and period, with `all_scenarios_summary.csv` | ~10 MB |
| `src/BAT-marine_habitat_diversity/validation_runs/` | Habitat diversity validation runs | ~8 MB |
| `src/BAT-marine_habitat_diversity/validation_runs_20261201T103238Z/` | Habitat diversity validation incl. the SDM North Sea and Europe extents | ~157 MB |
| `src/BAT-temporal_trends/validation_runs/` | Temporal trends validation runs (OBIS, GBIF, Darwin Core and CSV inputs) | ~13 MB |
| `src/BAT-CAPTAIN/validation_runs/` | BAT-CAPTAIN validation: simulated runs, the synthetic empirical sample, BAT-SDM_MPAEU rasters of 33 protected taxa around Doggersbank with CAPTAIN runs on them, error cases and the independent checks (`run_validation.sh`) | ~4 MB (the simulated-system pickles are re-created, not committed) |
| `src/BAT-Viewer/validation_runs/`, `src/BAT-Viewer/data/sample/` | BAT-Viewer 0.2.0 validation (`run_validation.sh`): real runs on DE1123491, NL2008001 and ES0000518 with their saved inputs (incl. `extras.json`), the offline sample run, error cases, BAT-Policy briefs, the rendered dashboards, brief PDFs and site picker; and the bundled offline sample (saved inputs of DE1123491, 2020–2024) | ~170 MB (+ 21 MB sample) |
| `src/BAT-Policy/pilot_runs/`, `src/BAT-Policy/policy_output/` | Policy pilot: BAT runs for 4 Natura 2000 sites (SDM `summary.json` only; rasters re-created by `run_pilot.sh`) and the aggregated briefs, tables and layers | see `src/BAT-Policy/VALIDATION.md` |

Test inputs are in Git too: the eDNA test reads (`src/BAT-eDNA_PEMA/data/16S_real/`, `COI_mock/`, and `markers/`
for 12S, 16S, 18S, COI and ITS), the synthetic survey with known truth for `edna_biodiversity.py` (`src/BAT-eDNA_PEMA/data/biodiversity_synthetic/`), the Iroise sample for the habitat diversity BAT, and the cached WoRMS, GBIF, OBIS
and Catalogue of Life API responses in `src/BAT-LIST-Species_Habitats/raw/{worms,gbif,obis,col}_cache/`
(~5,700 files), so `build_lists.py` rebuilds the lists offline with exactly the same taxonomy.

## Not in Git

Excluded by [.gitignore](./.gitignore):

- `src/BAT-eDNA_PEMA/data/dbs/`: reference databases (~8 GB, single files up to 3 GB, downloaded by `run_validation.sh`).
- `archive/*.zip`.
- `*.aux.xml`: GDAL statistics files that GIS tools write next to GeoTIFFs.
- `*.bkp`: backup files draw.io writes next to a diagram while it is open (`.$<name>.drawio.bkp`).
- `.session/` and `session-export-*`: AI session exports.
- `aoi_runs/` except its [README.md](./aoi_runs/README.md) and `runner/`: the SDM, temporal-trends and habitat-diversity runs over every AOI (468 library + 8 BAT-Policy), kept local through `.git/info/exclude`.
- `graphify-out/cache/` and graphify's machine-local state files.

## Abbreviations

| Abbreviation | Meaning |
|---|---|
| AOI | Area of interest |
| BAT | Biodiversity Analysis Tool |
| BMD | Biodiversity Meets Data (EU project hosting the BATs) |
| BPI | Bathymetric Position Index |
| CBI | Continuous Boyce Index (model evaluation metric) |
| CMIP6 | Coupled Model Intercomparison Project, Phase 6 |
| COG | Cloud-Optimised GeoTIFF |
| CSV | Comma-separated values |
| EEZ | Exclusive Economic Zone |
| EMODnet | European Marine Observation and Data Network |
| ESM | Ensemble of small models (MPA Europe model type for rare species with 10–29 fit points; read with `--model esm`, fitted by `mpa_sdm_analysis.R --esm auto`) |
| EU | European Union |
| EUNIS | European Nature Information System (habitat classification) |
| EUSeaMap | EMODnet Seabed Habitats broad-scale habitat map |
| HD | Habitats Directive (92/43/EEC) |
| HELCOM | Baltic Marine Environment Protection Commission (Helsinki Commission) |
| ICES | International Council for the Exploration of the Sea |
| IHO | International Hydrographic Organization |
| MPA | Marine protected area |
| MPA Europe | EU project that produced the species distribution models used here |
| MSFD | Marine Strategy Framework Directive (2008/56/EC) |
| MTP | Minimum training presence (threshold) |
| OBIS | Ocean Biodiversity Information System |
| OSPAR | Convention for the Protection of the Marine Environment of the North-East Atlantic (Oslo–Paris) |
| P10 | 10th-percentile training presence threshold |
| RF | Random forest |
| SD | Standard deviation |
| SDM | Species distribution model |
| SSP | Shared Socioeconomic Pathway (climate scenario) |
| VRM | Vector Ruggedness Measure |
| WoRMS / AphiaID | World Register of Marine Species / its taxon identifier |
| dec50 / dec100 | Future periods 2030–2050 / 2080–2100 |

## License

[Apache License 2.0](./LICENSE). Upstream code under `src/BIO-*` and `src/Example-*` keeps its own license.
