# Monitoring gaps, accuracy tiers and BAT mapping for the BMD priority EBVs

Scope: (a) methods to find monitoring gaps against EBV data requirements; (b) computing EBVs with an explicit accuracy or confidence level that depends on which data are available; (c) mapping both onto the existing BATs in `C:/DockerShare/BATs` for the five priority EBVs: connectivity of terrestrial ecosystem habitat types; ecosystem distribution of marine seagrass habitats; community composition of benthic invertebrates; distribution of freshwater habitats; species abundance of marine mammals, especially seal abundance linked to OSPAR M-3. Research date: 18 Dec 2026. 17 tool calls were used, and several primary PDFs could not be fetched (HTTP 403 or binary-only extraction); see the Gaps sections.

## Q1. Methods to identify monitoring gaps against EBV data requirements

### Takeaway
The most directly relevant work is EuropaBON's quantified gap analysis. It scored how far the data of transnational monitoring initiatives fall short of what 48 EBVs need for continent-wide monitoring, and found large differences between countries. For the operational parts of a gap analysis there are ready tools for spatial, temporal, taxonomic and environmental bias (occAssess, sampbias), and occurrence cubes with bootstrapped indicators (B-Cubed b3gbi). A BMD gap analysis could combine EuropaBON's EBV requirement view with these per-cell or per-unit bias and coverage metrics, computed from the OBIS and GBIF data that the BATs already pull.

### Cited Findings
- **EuropaBON gap paper.** Santana, Porto, Morán-Ordóñez, Brotons, Junker et al., "Large Biodiversity Monitoring Gaps Remain Across Europe", *Conservation Letters* 18(5): e13134 (2025), DOI 10.1111/conl.13134, open access. It quantified how far data from transnational monitoring initiatives fall short of what 48 EBVs need for continent-wide monitoring, and found that shortfalls varied widely between countries. The authors recommend sustained funding for new transnational initiatives, better alignment of national and supranational efforts, improved sampling designs, new technologies and more equitable open data sharing. — [Centaur record](https://centaur.reading.ac.uk/124503); [UvA PDF](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf)
- **EuropaBON deliverables on CORDIS** (project 101003553) include a "Report on gaps and important new areas for monitoring in Europe and guidelines/recommendations for filling these gaps" and a "Report on identification of current monitoring workflows and bottlenecks". A cost-effectiveness analysis (D3.4) is part of the gap-identification work. — [CORDIS results](https://cordis.europa.eu/project/id/101003553/results); [CORDIS reporting](https://cordis.europa.eu/project/id/101003553/reporting)
- **JRC/EuropaBON.** 84 EBVs were identified as key to supporting EU environmental policies. An evaluation of 17 coordinated European monitoring programmes found bottlenecks in biodiversity data flows, and some taxa remain underrepresented (freshwater zooplankton, lichens, terrestrial arthropods, crop pests). — [JRC147547](https://publications.jrc.ec.europa.eu/repository/handle/JRC147547)
- A 2026 roadmap in *Nature Reviews Biodiversity* proposes the 84 EBVs as the backbone of a harmonised European monitoring system. — [UvA news 2026](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system); [Crossref 10.1038/s44358-026-00140-6](https://api.crossref.org/works/10.1038/s44358-026-00140-6)
- **occAssess** (Boyd et al. 2021, *Ecology and Evolution*) is an R package with seven functions that assess potential bias in occurrence data in the spatial, temporal, taxonomic and environmental dimensions. It gives separate outputs per period, so it can check whether a dataset is fit for estimating temporal trends; one function tracks record numbers over time and another checks environmental-space coverage between periods. Its outputs are plots: it gives no formal "fit or not fit" verdict, and the authors stress that bias screening cannot be fully automatic. — [PMC8601935](https://pmc.ncbi.nlm.nih.gov/articles/PMC8601935)
- **sampbias** (Zizka et al. 2021) uses a Bayesian approach to estimate how sampling rates vary with distance to accessibility features (roads, cities, airports). It only covers geographic bias. — [AGRIS record](https://agris.fao.org/search/en/records/65df9c090f3e94b9e5da7a2f); [PMC8601935](https://pmc.ncbi.nlm.nih.gov/articles/PMC8601935)
- **B-Cubed b3gbi** (CRAN, v1.1.3) computes general biodiversity indicators from GBIF occurrence cubes. GBIF cubes contain at least an occurrence count per cell, and can optionally carry coordinate and temporal uncertainty. — [CRAN b3gbi](https://cran.r-project.org/web/packages/b3gbi/index.html); [GBIF occurrence cubes](https://www.gbif.org/occurrence-cubes)
- **GEO BON BON in a Box** is a community-contributed, open-source repository of "data to EBV" and "data to indicator" pipelines curated by GEO BON. Pipelines must be open and show their intermediate outputs for auditing. Peer reviewers check whether assumptions and limitations are stated and whether uncertainty measures are included. Pipelines that pass the more rigorous review must follow the EBV guidelines and/or the official GBF Monitoring Framework methodology. — [Pipeline engine](https://geo-bon.github.io/bon-in-a-box-pipeline-engine); [Quality requirements](https://geo-bon.github.io/bon-in-a-box-pipeline-engine/pipeline_standards.html); [Peer review](https://geo-bon.github.io/bon-in-a-box-pipeline-engine/peer_review.html)
- **Marine mammal gaps in OSPAR QSR 2023.** The status of seals and small toothed cetaceans is "not good", and the status of other marine mammals is unknown. Confidence is medium in the Greater North Sea because few species groups were assessed, and low in the Celtic Seas and Bay of Biscay/Iberian Coast because of limited or missing data. — [OSPAR QSR 2023, marine mammals state](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)
- **OSPAR M-3 monitoring.** Seals are counted on land at colonies and haul-out sites throughout OSPAR Regions I, II and III. Harbour seals are counted during the annual moult (August), and trends are assessed per assessment unit (AU). — [OSPAR IA2017 M3](https://oap.ospar.org/en/ospar-assessments/intermediate-assessment-2017/biodiversity-status/marine-mammals/seal-abundance-and-distribution/); [BB1 M3 version](https://oap.ospar.org/en/versions/1449-en-1-0-0-bb1-abundance-distribution-seals-m3/)
- **QSR 2023 seal results.** Grey seal abundance is largely increasing across the assessed area. In Arctic Waters, Icelandic grey and harbour seals are declining. An assessment can be "inconclusive" when the confidence intervals span the threshold value. — [OSPAR seal abundance and distribution](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/); [M3 QSR23 PDF](https://oap.ospar.org/media/filer_public/dd/59/dd59c79f-437e-44d6-b7a0-840fb38ff1f6/p00847_m3_seal_abundance_qsr23.pdf)
- **Earlier OSPAR seal target.** The QSR 2010 EcoQO was missed in several areas, where local harbour seal populations declined by more than 10% between 2001 and 2006. — [OSPAR IA2017 M3](https://oap.ospar.org/en/ospar-assessments/intermediate-assessment-2017/biodiversity-status/marine-mammals/seal-abundance-and-distribution/)

### Inferences
- **A gap matrix.** A gap analysis for BMD can be framed as one matrix: EBV × the dimension it needs (spatial grain and extent, revisit frequency, taxonomic scope, measurement type such as presence, presence-absence, count or cover) × the data actually available per reporting unit (MSFD subregion, OSPAR AU, Natura 2000 site). Each cell is scored, for example "met", "partly met (proxy only)" or "missing". This mirrors the EuropaBON idea of shortfall against requirements, applied at site and subregion level, and the BATs already have the units (`src/BAT-SDM_MPAEU/data/aoi/`, 468 AOIs).
- **Seal-specific gap questions.** For seals, the useful questions are:
  - which OSPAR AUs or countries lack recent moult or pupping counts;
  - whether at-sea distribution (telemetry or at-sea density maps) exists, or only haul-out counts;
  - whether OBIS and GBIF records are counts (`individualCount`) or only presences.

  The temporal_trends BAT already reads `individualCount`/`organismQuantity` as abundance (`C:/DockerShare/BATs/DATASET.md`, line ~310), so a per-AU "count records per year" table is a cheap first gap product.
- **Mapping the bias tools onto the BATs.**
  - occAssess-style screening (records per period, taxonomic and environmental coverage) can be ported in Python into BAT-temporal_trends, which already bins data by time and taxon.
  - B-Cubed cubes are a natural input format for the gap and uncertainty layer.

### Gaps
- I could not extract the per-EBV or per-country results of Santana et al. 2025 (the PDF came back as binary only). So I cannot say which of the five BMD priority EBVs are among its 48, or how big their gaps are.
- I did not verify the following, and no claims about them are made: OBIS's own gap-analysis products; MPA Europe's data-gap outputs; Map of Life data coverage; KnowBR; and iNEXT/Chao sample coverage. iNEXT is used inside b3gbi for the Hill numbers ([b3gbi uncertainty vignette](https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html)).
- No sources were retrieved on value-of-information or adaptive monitoring design.
- I could not confirm the exact numeric M-3 threshold (for example a decline of more than 25% against a baseline year, or a rate per year over six years); the OSPAR PDFs returned HTTP 403. Check the OSPAR CEMP guideline for M-3 (Agreement 2016-11) before quoting any threshold.

## Q2. Computing EBVs with explicit accuracy or confidence tiers depending on data availability

### Takeaway
Several operational systems already attach a confidence class to a product according to the data behind it:
- **EMODnet EUSeaMap** gives high, moderate or low confidence per input layer and per habitat class, and takes the minimum over the descriptors used.
- **OSPAR QSR** assessments give a confidence per region, and a result is "inconclusive" when the confidence interval spans the threshold.
- **Art. 17 reporting** records the quality of the estimate (type of estimate, quality of extrapolation).
- **B-Cubed** adds bootstrapped confidence intervals to cube indicators.
- **Integrated SDMs** (Isaac et al. 2020) combine presence-only, presence-absence and count data, each through its own observation submodel. This is the method route to an EBV whose accuracy grows as better data types are added.

BAT-Policy already has a simple data-dependent SDM confidence rule that could be generalised into an EBV tier scheme.

### Cited Findings
- **EUSeaMap confidence.**
  - EUSeaMap publishes confidence layers (high, moderate or low) for each input layer and each habitat classification.
  - The confidence of a habitat class is the minimum of the confidences of all descriptors used at that location.
  - Confidence depends on the hierarchy level: dropping a descriptor at a higher EUNIS level can raise the confidence.
  - Biozone confidence is lower near boundaries between classes.

  — [EMODnet Seabed Habitats final report 2019](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/201905_emodnetsh_finalreport_twoyearperiod.pdf); [EMODnet SH final report 2021](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf)
- **EMODnet seagrass product.** EMODnet produces seagrass extent as an Essential Ocean Variable product, alongside live hard coral and macroalgal canopy cover. — [EMODnet SH final report 2021](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf). BAT-Viewer already queries the EMODnet layers `seagrass_eov_poly_2025` and `macroalgae_eov_poly_2025` as Nature Restoration Regulation evidence layers (`C:/DockerShare/BATs/src/BAT-Viewer/policy_modules.py`, line 57).
- **Seagrass uncertainty from Sentinel-2.** A Greek study quantified the uncertainty of seagrass mapping with Shannon entropy, using the downscaled coastal aerosol band of Sentinel-2 in a Bayesian approach. I saw only a snippet of the method. — [Ifremer Archimer PDF](https://archimer.ifremer.fr/doc/00868/97984/107169.pdf); [DLR elib](https://elib.dlr.de/214642/1/1-s2.0-S1569843225003176-main.pdf). Which of the two URLs is the entropy study is not confirmed.
- **Bootstrapped confidence intervals in b3gbi.** `add_ci()` adds confidence intervals after an indicator time series has been computed.
  - The default and recommended method is cube-level bootstrap: occurrence records are resampled within the cube, using the `dubicube` package.
  - Indicator-level bootstrap is the alternative: it resamples the component values within each year.
  - The Hill numbers use iNEXT.
  - Turnover gets no confidence interval.

  — [b3gbi uncertainty vignette](https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html); [indicator-uncertainty repo](https://github.com/b-cubed-eu/indicator-uncertainty)
- **Integrated SDMs.** Isaac et al. 2020, "Data Integration for Large-Scale Models of Species Distributions", *Trends in Ecology & Evolution* 35(1): 56–67, DOI 10.1016/j.tree.2019.08.006. Point-process models translate between "ecological currencies", combining presence-only, presence-absence and count data with a separate observation submodel for each source, rather than degrading all data to the lowest common type. — [BRC record](https://www.brc.ac.uk/bibcite/reference/517); [NORA open-access copy](https://nora.nerc.ac.uk/id/eprint/526349/)
- **Art. 17 assessment.** The 2019–2024 Art. 17 methodology assesses each parameter of conservation status separately with an evaluation matrix, then combines them. — [Art. 17 assessment methodology 2026](https://nature-art17.eionet.europa.eu/article17/static/documents/Article_17_Assessment_tool_methodology_2026_without_consultation_results.pdf). The 2019–2024 format adds fields such as "Quality of extrapolation to reporting unit" and an optional "Type of estimate" for the short-term trend. — [CoE discussion paper on the reporting format](https://rm.coe.int/pa07e-2024-discussion-paper-on-reporting-format-v3-2779-6568-5769-1/1680af7526); [CDR Art. 17 help](https://cdr.eionet.europa.eu/help/habitats_art17)
- **OSPAR confidence.** Region-level confidence is medium or low, depending on the number of species groups assessed and on data availability, and an assessment is inconclusive when the confidence interval spans the threshold. — [OSPAR QSR 2023, marine mammals state](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/); [OSPAR seal abundance and distribution](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/)
- **ProtConn connectivity indicator.**
  - ProtConn (Saura et al. 2017, 2018) gives the percentage of a region covered by protected, connected land. It is computed with network analysis, using the Probability of Connectivity and the Equivalent Connected Area.
  - Globally, 9.3% was protected and connected at a 10 km dispersal distance, and about 30% of countries met the Aichi Target 11 connectivity element.
  - The CBD approved it as a component indicator for GBF Target 3. The JRC Digital Observatory for Protected Areas (DOPA) hosts it, with annual updates planned.

  — [PMC5825384](https://pmc.ncbi.nlm.nih.gov/articles/PMC5825384); [PubMed 28469529](https://pubmed.ncbi.nlm.nih.gov/28469529/); [EU Knowledge4Policy](https://knowledge4policy.ec.europa.eu/node/80833_et)
- **BAT-Policy SDM confidence rule** (repo):
  - *high*: an ensemble model, at least 100 fitting records, and all SSPs agree on the direction of change;
  - *low*: fewer than 30 fitting records, or no suitable habitat in the area today;
  - *medium*: otherwise.

  — `C:/DockerShare/BATs/src/BAT-Policy/README.md`, lines 137–138
- **BAT-CAPTAIN uncertainty.** BAT-CAPTAIN already propagates data uncertainty: with `--uncertainty`, each replicate randomly drops a species from a planning unit with probability uncertainty × cost/max(cost) × sensitivity. — `C:/DockerShare/BATs/src/BAT-CAPTAIN/README.md`, lines 65 and 185
- **BAT-eDNA_PEMA confidence.** Detections carry RDP bootstrap confidence and crest4 identity, and read numbers are explicitly not abundances. — `C:/DockerShare/BATs/src/BAT-eDNA_PEMA/README.md`, lines 60 and 77

### Inferences (proposed tier scheme for BMD EBVs; analogous to IPCC Tier 1/2/3, but not an established biodiversity standard)
- **Tier 1, proxy.** The EBV is derived from broad-scale modelled or remote products alone: EUSeaMap or EMODnet seagrass extent, MPA Europe SDM suitability, Bio-ORACLE. Confidence follows the product's own confidence layer, or the BAT-Policy rule (≤ medium).
- **Tier 2, opportunistic occurrences plus model.** OBIS/GBIF/eDNA occurrences are used with bias screening (occAssess-like metrics, sampbias), cube-level bootstrap confidence intervals (b3gbi approach) and ensemble spread of the SDMs. Confidence is medium, or high where coverage criteria are met.
- **Tier 3, structured survey data.** Standardised counts or presence-absence surveys (for example OSPAR M-3 moult counts, benthic grab surveys, seagrass transects) are integrated with Tier 1–2 data in an integrated SDM or state-space model (Isaac et al. 2020). Credible intervals and an explicit "inconclusive if the interval spans the threshold" rule are reported, as OSPAR does.
- **Rules that apply at every tier.**
  - Report the tier and the confidence interval together in `summary.json`.
  - Combine confidence across inputs with EUSeaMap's minimum-of-components rule, which is conservative.
  - Map uncertainty spatially (ensemble SD, bootstrap CV), so that the uncertainty map doubles as a monitoring-gap map: areas with high uncertainty and high policy value are where new monitoring is needed.
- **Choosing where to monitor next.** "Where should new monitoring go?" can be posed as a budget-constrained optimisation, the same machinery as BAT-CAPTAIN. Instead of choosing protected planning units, choose survey units so as to reduce EBV uncertainty the most per euro. This is an inference: I found no source that applies CAPTAIN to monitoring design.

### Gaps
- I did not retrieve sources for an explicit IPCC-style tier framework published for biodiversity or EBVs. The tier scheme above is a proposal, not a cited standard.
- Not confirmed: the MSFD Art. 8 guidance on confidence (for example GES assessment confidence levels); the exact Art. 17 "method used" categories (such as complete survey, partial-data estimate or expert opinion); and whether any EBV portal products (the GEO BON EBV Data Portal / ebvcube) publish uncertainty layers routinely.
- No source was found that explicitly defines "connectivity of terrestrial ecosystem habitat types" as an EBV with a prescribed metric. ProtConn and Probability of Connectivity / Equivalent Connected Area are the closest operational indicators.

## Q3. Mapping the existing BATs to the five priority EBVs, and the new components needed

### Takeaway
The BATs are marine and Natura-2000 oriented, so they cover the marine EBVs best:
- **Seagrass:** partial coverage through EMODnet/EUSeaMap layers, MPA Europe habitat links and SDMs of seagrass species.
- **Benthic invertebrate composition:** partial coverage through BAT-temporal_trends, BAT-eDNA_PEMA and the habitat diversity BAT.
- **Seal abundance:** weak coverage. No BAT models abundance, and OBIS/GBIF counts are opportunistic.
- **Terrestrial connectivity and freshwater habitat distribution:** essentially no coverage, apart from the freshwater SDM example (`src/Example-BMD-freshwater_sdm_IAS`) and BAT-CAPTAIN's planning-unit machinery, which could host a connectivity term.

### Cited Findings (repo)
- **BAT-SDM_MPAEU.**
  - Reads 12,039 MPA Europe SDMs from `s3://obis-maps/sdm/`, clips them to an AOI, and reports suitability, suitable area and gain or loss under SSP1-2.6 to SSP5-8.5 for 2050 and 2100.
  - Ships 468 AOIs, including MSFD subregions, OSPAR areas and 356 marine Natura 2000 sites.
  - `mpa_sdm_analysis.R` refits SDMs with today's OBIS/GBIF data (maxent, random forest, xgboost, ensemble; ESM for rare species).

  — `C:/DockerShare/BATs/README.md`, line 12
- **MPA Europe habitat products** (seagrass, kelp, corals, bivalve beds, maerl, polychaete reefs) are linked through `mpaeu_habitat_product` and the AphiaIDs of their key species, but "their rasters are not read". — `C:/DockerShare/BATs/DATASET.md`, lines 195–196
- **BAT-marine_habitat_diversity.**
  - Inputs: EMODnet bathymetry; EUSeaMap 2025 substrate, biozone and EUNIS classes; Bio-ORACLE.
  - Outputs: seabed morphology, habitat class maps, and habitat richness, Shannon and Simpson diversity, overall and in a moving window.
  - The README notes that EUSeaMap confidence varies and that EMODnet publishes confidence layers.

  — `C:/DockerShare/BATs/README.md`, line 14; `C:/DockerShare/BATs/src/BAT-marine_habitat_diversity/README.md`, line 418
- **BAT-temporal_trends.**
  - Computes, per time bin and taxonomic group: effort-standardised richness (rarefaction), Chao1, Shannon and Simpson, abundance, Mann-Kendall/Sen trends, turnover (Jaccard, Baselga, Bray-Curtis) and winners/losers.
  - Inputs: OBIS, GBIF or Darwin Core data.
  - Abundance comes from `individualCount`, else `organismQuantity`.

  — `C:/DockerShare/BATs/README.md`, line 15; `C:/DockerShare/BATs/DATASET.md`, line 310; `C:/DockerShare/BATs/src/BAT-temporal_trends/DESCRIPTION.md`, line 46
- **BAT-eDNA_PEMA.** Turns reads (16S/18S, COI, ITS, 12S) into an ASV/OTU table, then into composition, alpha/beta diversity, detections (flagging EU-protected species) and Darwin Core occurrences. Detections are presence/absence, not abundance. — `C:/DockerShare/BATs/README.md`, line 11; `C:/DockerShare/BATs/src/BAT-eDNA_PEMA/README.md`, line 77
- **BAT-Viewer 0.2.0.**
  - Per marine Natura 2000 site: OBIS/GBIF records (cleaned, deduplicated, resolved to WoRMS), EUSeaMap EUNIS habitats, Annex I candidates, and MS24–MS27 policy modules (IAS, MSFD/WFD, HD/BD, NRR, GBF).
  - The Nature Restoration Regulation module uses the EMODnet `seagrass_eov_poly_2025` layer and maps the OSPAR habitats "Zostera beds" and "Cymodocea meadows" to NRR group 1.
  - Records are linked to habitats only when their coordinate uncertainty is below 100 m.

  — `C:/DockerShare/BATs/README.md`, line 19; `C:/DockerShare/BATs/src/BAT-Viewer/policy_modules.py`, lines 57–61; `C:/DockerShare/BATs/src/BAT-Viewer/README.md`, lines 90 and 239
- **BAT-Policy.**
  - Joins the BAT outputs per site on AphiaID and EUNIS code.
  - Outputs: indicators, Art. 17 and MSFD support tables with a confidence column, protected-species richness and climate-refugia GeoTIFFs.
  - The planned update adds MPA Europe habitat products such as seagrass and kelp, and links the OSPAR and HELCOM habitat lists to EUNIS.

  — `C:/DockerShare/BATs/src/BAT-Policy/README.md`, lines 114–138; `C:/DockerShare/BATs/src/BAT-Policy/DESCRIPTION.md`, line 71
- **BAT-CAPTAIN.**
  - Prioritises planning units under a budget with pretrained reinforcement-learning policies, compared with random and greedy baselines.
  - Works on SDM-raster planning-unit grids or Marxan-style tables, with optional locking-in of Natura 2000 sites and an uncertainty draw.
  - The README contains no connectivity term (a grep found no "connectiv" in the BAT READMEs).

  — `C:/DockerShare/BATs/README.md`, line 18; `C:/DockerShare/BATs/src/BAT-CAPTAIN/README.md`
- **BAT-LIST-Species_Habitats.** 406 EU-protected marine species and 314 protected or threatened habitat types with EUNIS 2022 codes, from HD, BD, OSPAR, Barcelona and HELCOM. `eu_directives.csv` covers all 1,445 taxa of the directives, terrestrial and freshwater included. — `C:/DockerShare/BATs/README.md`, line 13
- **Other places EBVs come up in the repo.** The word "EBV" appears in `docs/Question_0-EU_policy.md`, in a table row on the GEO BON EBV portal and ebvcube (line 223), and SCANS-IV cetacean abundance is cited there (line 310). No BAT source code computes or labels an EBV. — repo Grep, 18 Dec 2026

### Inferences — mapping table

| Priority EBV | Existing BATs that can contribute (what) | Achievable tier now | New components needed |
|---|---|---|---|
| Connectivity of terrestrial ecosystem habitat types | BAT-CAPTAIN: planning-unit grid and budget optimisation, a host for connectivity-aware prioritisation. BAT-LIST: terrestrial HD Annex I/II taxa in `eu_directives.csv`. No terrestrial habitat-map input. | None, or Tier 1 only with new inputs | Terrestrial habitat maps (for example Copernicus land cover, the EEA ecosystem type map) as input. A graph-connectivity module (Probability of Connectivity, Equivalent Connected Area, ProtConn-style) with several dispersal distances; uncertainty by sensitivity to the dispersal distance. A connectivity term or constraint in BAT-CAPTAIN rewards. Marine analogue: MPA connectivity from SDM suitability rasters. |
| Ecosystem distribution of marine seagrass habitats | BAT-Viewer: EMODnet seagrass EOV polygons, NRR group 1, OSPAR Zostera and Cymodocea habitats. BAT-marine_habitat_diversity: EUSeaMap classes plus confidence. BAT-SDM_MPAEU: SDMs of *Zostera marina*, *Z. noltei*, *Posidonia oceanica* and *Cymodocea nodosa*, if published (check `mpaeu_sdm_species.csv`), and the MPA Europe seagrass habitat product (linked, not read). BAT-Policy: Art. 17 support tables for HD 1120 (*Posidonia* beds). | Tier 1, with Tier 2 for SDM-supported species | Read the MPA Europe habitat-product rasters. Fuse EMODnet polygons, SDM suitability and occurrence or eDNA points into one extent map with an ensemble or agreement-based confidence (minimum-of-components rule). Optionally a Sentinel-2 seagrass classifier with an entropy-based uncertainty layer. Extent-change time series. |
| Community composition of benthic invertebrates | BAT-temporal_trends: composition, turnover and winners/losers from OBIS/GBIF/Darwin Core, filtered by taxonomic group. BAT-eDNA_PEMA: COI/18S community composition and beta diversity. BAT-marine_habitat_diversity: a habitat stratification for sampling. BAT-SDM_MPAEU: stacked SDMs of benthic species to give an expected composition. | Tier 2 | Sampling-completeness and coverage metrics per unit (Chao coverage, records per period, environmental coverage; an occAssess-like screen). Bootstrapped confidence intervals on turnover and composition (b3gbi-style). A benthic-specific filter (for example by functional group or WoRMS environment flags). Link to MSFD D6 benthic indicators. A gap map: EUNIS habitat × years with standardised grab or dredge data. |
| Distribution of freshwater habitats | No maintained freshwater BAT. `src/Example-BMD-freshwater_sdm_IAS` is an example, not a BAT. BAT-Viewer's MSFD/WFD module covers WFD context only. | None | A new freshwater BAT, or a port of the freshwater SDM example: river network and lake habitat maps (for example EU-Hydro or HydroSHEDS, which I did not verify), freshwater Annex I types, and network connectivity (dendritic connectivity) shared with the terrestrial connectivity module. |
| Species abundance of marine mammals (seal abundance, OSPAR M-3) | BAT-temporal_trends: abundance from `individualCount` per time bin, with Mann-Kendall/Sen trends. Usable for seal count records in OBIS/GBIF, but they are opportunistic. BAT-SDM_MPAEU: habitat suitability for *Phoca vitulina* and *Halichoerus grypus*, if published (distribution, not abundance). BAT-Viewer and BAT-Policy: listing and site context. The 468 AOIs include OSPAR areas, but not OSPAR seal AUs. | Tier 1–2 for distribution; no proper abundance product | Ingest structured haul-out or moult counts (national survey data / ICES-OSPAR data; access not verified). Seal AU polygons. A state-space or log-linear trend model with confidence intervals and an OSPAR-style rule: "inconclusive if the interval spans the threshold". Optionally at-sea density from telemetry and an integrated SDM (Isaac et al. 2020) to spread counts at sea. A per-AU gap table: last survey year and survey frequency. |

- **Cross-cutting component: an EBV gap and accuracy layer.** One small new BAT (or a module in BAT-Policy) would:
  1. read each EBV's requirements (grain, frequency, taxa, measurement type);
  2. compute coverage and bias metrics per reporting unit from OBIS/GBIF cubes;
  3. assign a tier and a confidence class;
  4. write `ebv_gap_matrix.csv`, together with an uncertainty GeoTIFF.

  That GeoTIFF can feed BAT-CAPTAIN as a monitoring-design cost or benefit layer ("where to survey next under budget B").
- **Packaging.** Packaging the EBV products as EBV-cube NetCDF (ebvcube) and the workflows as BON in a Box pipelines, with intermediate outputs and stated uncertainty, would align them with GEO BON peer-review expectations.

### Gaps
- I did not check whether the seagrass species (*Zostera marina*, *Z. noltei*, *Posidonia oceanica*, *Cymodocea nodosa*) and the seal species (*Phoca vitulina*, *Halichoerus grypus*) have published MPA Europe SDMs. This can be checked in `C:/DockerShare/BATs/src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv`.
- I did not verify the availability and licensing of structured seal survey data (national counts submitted to OSPAR or ICES), or of terrestrial and freshwater habitat map inputs.
- The internal BMD definition of each priority EBV (its required spatial and temporal grain) was not available. Requirements should be taken from the EuropaBON EBV descriptions once they are retrieved.
