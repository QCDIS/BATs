# GEO BON Species Abundance EBV: definition, origins, data products, models, uncertainty, taxon examples (state as of December 2026)

Research date: 2026-12-21. About 16 tool calls: web search, WebFetch, and one live query of the EBV Data Portal REST API. This note extends the earlier note `RESEARCH-Marine_Mammel_EBV-Claude/research_notes/ebv_framework_species_abundance.md` (dated 2026-12-18) and does not repeat its EuropaBON template detail.

**Verification legend**
- **[verified]**: checked this session against the cited page or record.
- **[bibliographic, not re-verified]**: a citation or DOI given from standard bibliographic knowledge that was not re-checked online this session. The report writer should treat these as needing a final DOI check.
- **[URL not re-verified]**: a well-known portal URL that was not fetched this session.

## Q1. What is the current GEO BON definition, which EBV class does it belong to, and what are its sibling EBVs?

### Takeaway
"Species abundances" is one of only two EBV names in the GEO BON class "Species populations". The other is "Species distributions". GEO BON's wording is "Predicted count of individuals over contiguous spatial and temporal units addressing the global extent of a species group", and it was unchanged on 2026-12-21. No renamed or additional sibling EBV names exist in that class. The nearest related EBV sits in another class: "Community abundance" in Community composition.

### Cited Findings
- **Verbatim definitions** on the GEO BON page, re-fetched 2026-12-21 [verified]. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
  - Class **Species populations**: "The spatial and temporal variability in the distribution and abundance of species populations."
  - **Species distributions**: "The species occurrence probability over contiguous spatial and temporal units addressing the global extent of a species group."
  - **Species abundances**: "Predicted count of individuals over contiguous spatial and temporal units addressing the global extent of a species group."
  - **Community abundance** (class Community composition): "The abundance of organisms in ecological assemblages."
- The page lists **6 EBV classes and 21 EBV names**. It has no revision date; only "Copyright © 2014 – 2026 GEO BON" and image upload dates from 2022–2023 [verified]. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- The full class and name table, including the four other Community composition names (Community abundance, Taxonomic/phylogenetic diversity, Trait diversity, Interaction diversity), is recorded in the earlier note. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- **The EBV Data Portal holds no Species abundances dataset.** A live query of `https://portal.geobon.org/api/v1/datasets` on 2026-12-21 returned **60 datasets** [verified]. — [EBV Data Portal API](https://portal.geobon.org/api/v1/datasets); [EBV Data Portal: Discover](https://portal.geobon.org/datasets)
  - 11 datasets are in class "Species populations". All carry ebv_name "Species distributions" or "Other". **None carries ebv_name "Species abundances".**
  - The only abundance-type dataset is id 42, "Nocturnal bird migration across western Europe" (2018-02-13 to 2019-01-01, CC BY 4.0). It is filed under **Community composition / Community abundance**.
- The Species populations datasets on the portal as of 2026-12-21 are below. All are CC BY 4.0 unless noted [verified]. — [EBV Data Portal API](https://portal.geobon.org/api/v1/datasets)

  | Portal id | Title | EBV name | Period | Notes |
  |---|---|---|---|---|
  | 5 | Global habitat availability for mammals | Species distributions | 2015–2055 | |
  | 7 | Habitat availability for African great apes | Species distributions | 1990–2000 | |
  | 76 | Distribution of European species of the Habitats Directive (2018) | Species distributions | | |
  | 77 | Distribution of European bird species of the Birds Directive (2018) | Species distributions | | |
  | 79 | Breeding distribution of farmland birds (EBBA LIVE) | Species distributions | 2013–2022 | CC BY-NC-SA |
  | 80 | Distribution of European protected species, Habitats and Birds Directives, EU28 | Species distributions | | CC BY-NC |
  | 82 | Birds Directive Annex I occurrence metrics, 10 km, from GBIF occurrence cubes | Other | | B-Cubed-style |
  | 83 | IAS of Union concern occurrence metrics, 10 km, from GBIF occurrence cubes | Other | | B-Cubed-style |
  | 84 | Habitat suitability of European terrestrial vertebrates | Species distributions | 2020 | |
  | 91 | Distribution of invasive alien species, Reg. (EU) 2022/1203 | Species distributions | | |
  | 93 | Pan-European functional connectivity for terrestrial vertebrates | Other | | |

- **Origin of the "cube" wording**: Jetz et al. 2019 define species-population EBVs as a space-time-species cube addressing distribution or abundance of multiple species, "with its resolution adjusted to represent available evidence and acceptable levels of uncertainty". — [Jetz et al. 2019, doi:10.1038/s41559-019-0826-1](https://www.doi.org/10.1038/S41559-019-0826-1) (quoted in the earlier note)
- **Earlier, superseded name**: "Population abundance" appears in EBV netCDF documentation and in the ebvcube teaching examples. — [EBV Portal how-to PDF](https://portal.geobon.org/downloads/pdf/how_to_ebv-portal.pdf) (search snippet)
  - The current GEO BON list uses "Species abundances".
  - The older name derives from the original Pereira et al. 2013 class "Species populations", which listed "Population abundance". That historical attribution is [bibliographic, not re-verified].

### Inferences
- Seven years after Jetz et al. 2019, the Species Abundance EBV is a **defined but empty slot** in the official EBV infrastructure. Every published species-population cube is distribution, habitat or occurrence based. That makes a modelled abundance cube, for example for seals or other marine mammals, a genuine first-of-kind contribution.
- Abundance products for assemblages, such as radar-derived bird migration, currently go under Community abundance. A per-species abundance cube should use ebv_class "Species populations" with ebv_name "Species abundances", with entities = species.

### Gaps
- No 2024–2026 GEO BON document formally revising the EBV list was found.
- Whether ebvcube's controlled vocabulary still accepts the older string "Population abundance" was not checked.

## Q2. Where does the EBV concept come from? Full citations

### Takeaway
The lineage runs from Pereira et al. 2013, which proposed the EBV concept and classes, through operational definitions (Schmeller et al. 2017, 2018) and coordination (Navarro et al. 2017). It continues with the data-to-EBV workflow of Kissling et al. 2018, the species-population cube of Jetz et al. 2019, and the in-situ plus remote-sensing modelling chapter of Fernández et al. 2020. It ends with the European backbone of Kissling et al. 2026.

### Cited Findings
- **Pereira, H.M. et al. 2013.** Essential Biodiversity Variables. *Science* 339(6117):277–278. doi:10.1126/science.1229931. Cited as the founding reference on the GEO BON EBV page. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/); [doi](https://doi.org/10.1126/science.1229931) [DOI bibliographic, not re-verified]
- **Jetz, W., McGeoch, M.A., Guralnick, R. et al. 2019.** Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3:539–551. doi:10.1038/s41559-019-0826-1. — [doi.org](https://www.doi.org/10.1038/S41559-019-0826-1) [verified in earlier note]
  - It is the output of the GEO BON Species Populations Working Group (2015–2018).
  - It states that distributions are "much more readily addressed than abundances".
- **Kissling, W.D., Ahumada, J.A., Bowser, A. et al. 2018.** Building essential biodiversity variables (EBVs) of species distribution and abundance at a global scale. *Biological Reviews* 93(1):600–625. doi:10.1111/brv.12359. — [NERC repository PDF](https://nora.nerc.ac.uk/id/eprint/517576/1/N517576JA.pdf) [citation verified in earlier note; DOI bibliographic]
  - It sets out the multi-step workflow from raw data to EBVs.
  - It notes that abundance data are mostly opportunistic counts or standardised population time series.
- **Schmeller, D.S. et al. 2017.** An operational definition of essential biodiversity variables. *Biodiversity and Conservation* 26:2967–2972. doi:10.1007/s10531-017-1386-9. Cited on the GEO BON page, whose EBV figure is adapted from it. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/) [DOI bibliographic, not re-verified]
- **Schmeller, D.S. et al. 2018.** A suite of essential biodiversity variables for detecting critical biodiversity change. *Biological Reviews* 93(1):55–71. doi:10.1111/brv.12332. [bibliographic, not re-verified]
- **Navarro, L.M. et al. 2017.** Monitoring biodiversity change through effective global coordination. *Current Opinion in Environmental Sustainability* 29:158–169. doi:10.1016/j.cosust.2018.02.005. Cited on the GEO BON page. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/) [DOI bibliographic, not re-verified]
- **Fernández, N., Ferrier, S. et al. 2020.** Essential Biodiversity Variables: Integrating In-Situ Observations and Remote Sensing Through Modeling. In Cavender-Bares, J., Gamon, J.A., Townsend, P.A. (eds) *Remote Sensing of Plant Biodiversity*, Springer, pp. 485–501. doi:10.1007/978-3-030-33157-3_18. — [Crossref](https://api.crossref.org/works/10.1007/978-3-030-33157-3_18); [Springer](https://link.springer.com/10.1007/978-3-030-33157-3_18) [verified]
  - The abstract says EBVs support detecting and quantifying biodiversity change and defining monitoring priorities.
- **Kissling, W.D. et al. 2026.** Building the backbone for Europe's biodiversity monitoring. *Nature Reviews Biodiversity*. doi:10.1038/s44358-026-00140-6. — [UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system) [verified in earlier note]
  - It sets out 84 EBVs as the European backbone, with "bird abundance" named as an example.
  - It proposes a European Biodiversity Observation Coordination Centre (EBOCC).

### Inferences
- In the operational sense of Schmeller et al. 2017, the Species Abundance EBV is a modelled, gap-filled intermediate layer between raw observations and indicators. Indicators such as the LPI, the Common Bird Index and the Grassland Butterfly Index are *derived from* abundance EBVs or their precursors (population time series). They are not EBVs themselves.

### Gaps
- The full texts of Pereira 2013 and Jetz 2019 were not retrieved this session because of paywalls. Recommended grains (e.g. 1 km or 1 year) are therefore not quoted.
- Balvanera et al. 2022, also cited on the GEO BON page, was not looked up.

## Q3. Which data products and source databases feed Species Abundance EBVs?

### Takeaway
No official Species Abundance EBV cube exists. Several abundance products are EBV-like, meaning they are modelled and gap-filled over contiguous space and time:
- eBird Status & Trends relative abundance (birds, global, about 3 km weekly);
- EMODnet/CPR gridded copepod abundance;
- SCANS-IV density surface models for cetaceans.

Many more sources provide **abundance time series** that are inputs to EBVs or to indicators: LPI, BioTIME 2.0, PECBMS, eBMS, RAM Legacy, OSPAR M-3 seal counts and DATRAS.

### Cited Findings
**EBV infrastructure**
- **EBV netCDF / EBVCube** [verified]. — [EBV Portal how-to](https://portal.geobon.org/downloads/pdf/how_to_ebv-portal.pdf); [ebvcube CRAN PDF](https://erised.las.iastate.edu/CRAN/web/packages/ebvcube/ebvcube.pdf)
  - Each cube has 4 dimensions: lon, lat, time and entity (species, groups or ecosystem types).
  - The hierarchy is scenario (optional) → metric (at least 1) → cube.
  - The portal offers an open REST JSON API, and ebvcube reads and downloads the files.
  - Further detail (CF 1.8, ACDD 1.3, ISO 8601 resolution, function list) is in the earlier note.

**Birds**
- **eBird Status & Trends** [verified]. — [eBird Status Data Version 2023](https://science.ebird.org/es/status-and-trends/data-access/ebird-status-data-version-2023); [ebirdst trends vignette](https://search.r-project.org/CRAN/packages/ebirdst/vignettes/trends.html); [ebirdst GitHub](https://github.com/ebird/ebirdst)
  - It estimates relative abundance and other variables for one prediction year. The year identifies the product version.
  - **Data Version 2023 was released in 2025**, doi:10.2173/WZTW8903 (Fink et al.).
  - The 2025 update refreshed only the Status products. **Trends products remain at prediction year 2022.**
  - Cornell discourages comparing Status products across versions.
  - Trend method: Fink et al. 2023, "A double machine learning trend model for citizen science data", *Methods in Ecology and Evolution*, doi:10.1111/2041-210X.14186.
- **PECBMS / EU Common Bird Index (EEA indicator)** [verified]. — [EEA: Common bird index in Europe](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe); [EEA 8th EAP indicator 11](https://eea.europa.eu/publications/european-union-8th-environment-action-programme/indicators/11-common-bird-index-in)
  - From 1990 to 2023, the index of **168 common birds fell 15%** in the EU, **farmland birds fell 42%** and **forest birds fell 4.5%**.
  - Earlier editions reported −40% (1990–2022) and −36% (1990–2021) for farmland birds.
  - EEA lists a 1990–2024 dataset published 30 June 2026. Its headline values were not retrieved.
  - EEA's main stated driver is agricultural intensification (pesticides, fertilisers). It judges a reversal by 2030 unlikely.

**Butterflies**
- **eBMS / EU Grassland Butterfly Index** [verified]. — [Zenodo 17174718](https://zenodo.org/records/17174718); [EBD-CSIC news](https://www.ebd.csic.es/en/outreach/news/half-europes-grassland-butterfly-populations-have-disappeared-1991); [Zenodo 18414228](https://zenodo.org/records/18414228); [Phys.org 2023](https://phys.org/news/2023-05-butterflies-eu-decline.pdf)
  - The **1991–2023 technical report** (22 countries, 17 grassland species) reports a **50% decline** between 1991 and 2023.
  - The **1991–2024 update** (January 2026) reports a **47% decline**.
  - The 2023 release reported −32% (EU) and −36% (Europe) over the preceding 10 years.
  - Named drivers are intensification and nitrogen deposition in the north-west, and abandonment and scrub encroachment elsewhere.

**Multi-taxon time-series databases**
- **Living Planet Index (LPI) 2024** [verified]. — [WWF press release](https://www.worldwildlife.org/news/press-releases/wildlife-population-sizes-decline-73-on-average-but-tiger-elephant-turtle-and-tuna-recoveries-offer-hope/); [Our World in Data](https://ourworldindata.org/2024-living-planet-index); [NHM](https://nhm.ac.uk/discover/news/2024/october/wildlife-populations-have-plummeted-by-73-percent-in-half-century.html)
  - It reports an **average 73% decline (1970–2020)** in monitored vertebrate populations, up from 69% in LPR 2022.
  - Our World in Data stresses that about half of the studied populations declined while half were stable or increasing.
  - An OWID page titled "2026 LPI update" also reports 73%. Whether that is a new LPR 2026 or a re-headline of 2024 was not confirmed. — [OWID 2026 LPI update](https://ourworldindata.org/2026-lpi-update)
- **BioTIME 2.0**: Dornelas et al. 2025, *Global Ecology and Biogeography* 34(5):e70003, doi:10.1111/geb.70003 [verified]. — [Andrews Forest record](https://andrewsforest.oregonstate.edu/publications/5394); [JCU repository PDF](https://researchonline.jcu.edu.au/94569/1/94569.pdf)
  - It holds **11,989,233 records** in 1,603,067 sample events at 553,253 locations from **708 studies**, covering 56,400 taxa. That is double the studies of v1.0.
  - It is distributed as CSV and SQL. The paper is CC BY.
  - The task brief's "2023 update" is in fact the 2025 publication.

**Fish**
- **RAM Legacy Stock Assessment Database v4.66** ("assessment-only"), released 2024-11-06, CC BY 4.0 [verified]. — [Zenodo 14043031](https://zenodo.org/records/14043031); [ramlegacy.org](https://ramlegacy.org)
  - DOI 10.5281/zenodo.14043031, a zip of about 112 MB.
  - No later version was found, but that is not proven.

**Cetaceans and seals**
- **SCANS-IV**: aerial and ship surveys in summer 2022 covering 1.7 million km² from Gibraltar to southern Norway [verified]. — [Gilles et al. 2023 (Tethys)](https://tethys.pnnl.gov/publications/estimates-cetacean-abundance-european-atlantic-waters-summer-2022-scans-iv-aerial); [TiHo press release](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik); [Gilles et al. 2025 density models](https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022)
  - About **1.4 million cetaceans** in total, including about **409,000 harbour porpoises** (press figure).
  - Waters west of Scotland were not surveyed, so totals are minima.
  - North Sea porpoise numbers show no significant change over 28 years, but the Belt Seas / western Baltic / southern Kattegat population shows signs of decline.
  - The spatial density models are reported in Gilles et al. 2025.
- **OSPAR QSR 2023, Common Indicator M-3 "Seal abundance and distribution"** [verified]. — [OSPAR M-3 PDF](https://oap.ospar.org/media/filer_public/dd/59/dd59c79f-437e-44d6-b7a0-840fb38ff1f6/p00847_m3_seal_abundance_qsr23.pdf); [OSPAR QSR 2023 marine mammals state](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/); [M-3 assessment page](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/); [Grey seal pup production](https://oap.ospar.org/media/filer_public/a5/7f/a57ff8ca-70c4-42f0-8647-5251434a996d/p00848_grey_seal_pup_production_qsr2023.pdf)
  - **Grey seal** abundance is largely increasing. Pup production is a secondary proxy, assessed as one unit across Regions I–III.
  - **Harbour seal** trends are mixed in the Greater North Sea, and both species are declining in Icelandic/Arctic Waters.
  - The QSR headline states that seals and small toothed cetaceans are **not in good status**.
  - An assessment can be "inconclusive" when its confidence intervals span the threshold.

**Plankton**
- **CPR (Continuous Plankton Recorder)** [verified]. — [OBIS dataset (CPR zooplankton)](https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca); [EMODnet use case](https://emodnet.ec.europa.eu/en/use-case/operational-zooplankton-data-service-long-term-monitoring-programme); [Frontiers Mar Sci 2019 review](https://www.frontiersin.org/articles/10.3389/fmars.2019.00321/full)
  - The UK CPR zooplankton dataset is served via DASSH/OBIS: about 2.4 million occurrences, 299 taxa, cited as Johns 2011, v4.1.
  - A Pacific CPR dataset (v1.6, 2024) is under CC BY-NC 4.0.
  - EMODnet Biology converted CPR copepod abundance into **gridded average-abundance map layers** (OOPS).
  - Plankton abundance and diversity are GOOS Biology EOVs (Miloslavich et al. 2018).

**Occurrence cubes**
- **B-Cubed / GBIF occurrence cubes** [verified in earlier note]. — [B3 cube spec](https://labs.gbif.org/~mblissett/b3-spec.html); [GBIF news](https://tools.gbif.org/news/5PapgYCsbHPe7UWmEQTc5a); [EBV Portal API](https://portal.geobon.org/api/v1/datasets)
  - They aggregate occurrences by space, time and taxon, and omit empty cells, so absences cannot be inferred.
  - Two 10 km EU prototypes built from these cubes (ids 82 and 83) are now on the EBV Portal as "Species populations / Other".

### Inferences
- **Hierarchy of evidence for abundance EBVs:**
  1. Design-based absolute estimates: SCANS, seal counts, stock assessments.
  2. Model-based relative abundance from structured or semi-structured citizen science: eBird S&T, eBMS indices.
  3. Opportunistic occurrence cubes, which give occupancy or relative intensity only.

  Only levels 1 and 2 can deliver a "predicted count" in the strict sense of the definition.
- Each indicator moves headlines with its baseline, so EBV metadata must record baseline years explicitly. The Grassland Butterfly Index (−50% for 1991–2023 vs −47% for 1991–2024) and the farmland bird index (−36% → −40% → −42% across editions) show this.

### Gaps
- PECBMS's own 2024–2026 release (pecbms.info) was not fetched. Only EEA reuse is cited.
- The exact harbour seal counts and per-assessment-unit status in OSPAR M-3 were not extracted from the 64-page PDF.
- These were not researched this session: NAMMCO and HELCOM seal indicators, ICES DATRAS details, FishGlob, the Global Population Dynamics Database, NOAA stock assessments, COPEPOD, and the US Breeding Bird Survey. Their URLs appear in the dataset table below as [URL not re-verified].
- Whether LPR 2026 has been published was not confirmed.

## Q4. Which modelling approaches produce abundance EBVs, and how are the main indicators criticised?

### Takeaway
Abundance EBVs require models that separate the ecological state (true abundance) from the observation process:
- N-mixture, distance sampling, density surface models and spatial capture-recapture for structured counts;
- integrated SDMs and point-process models to combine structured and opportunistic data;
- joint SDMs (HMSC) for communities;
- state-space and population models for time series.

Aggregate indicators built from time series (LPI, TRIM-based multi-species indices) are well established but statistically contested.

### Cited Findings
- **Integrated SDMs**: Isaac, N.J.B. et al. 2020. Data integration for large-scale models of species distributions. *Trends in Ecology & Evolution* 35(1):56–67. doi:10.1016/j.tree.2019.08.006. Open access, CC BY [verified]. — [BRC record](https://www.brc.ac.uk/biblio/data-integration-large-scale-models-species-distributions); [NORA](https://nora.nerc.ac.uk/id/eprint/526349/)
  - It proposes point-process models as the unifying framework for combining data types to estimate distributions in space and time.
- **Companion integration reviews** [bibliographic, not re-verified]:
  - Fletcher, R.J. et al. 2019. A practical guide for combining data to model species distributions. *Ecology* 100(6):e02710. doi:10.1002/ecy.2710.
  - Miller, D.A.W. et al. 2019. The recent past and promising future for data integration methods to estimate species' distributions. *Methods in Ecology and Evolution* 10(1):22–37. doi:10.1111/2041-210X.13110.
- **Living Planet Index method** [bibliographic, not re-verified]:
  - Collen, B. et al. 2009. Monitoring change in vertebrate abundance: the Living Planet Index. *Conservation Biology* 23(2):317–327. doi:10.1111/j.1523-1739.2008.01117.x.
  - McRae, L., Deinet, S., Freeman, R. 2017. The diversity-weighted Living Planet Index. *PLoS ONE* 12(1):e0169156. doi:10.1371/journal.pone.0169156.
  - The method fits a GAM to each population series, chains log-ratios and takes geometric means, weighted by species richness in each realm.
- **Criticism 1, Leung et al. 2020** [verified]. — [UCL Discovery](https://discovery.ucl.ac.uk/cgi/export/eprint/10116420/HTML/discovery-eprint-10116420.html); [x-mol](https://www.x-mol.com/paper/1329152171062763520); [St Andrews repository](https://hdl.handle.net/10023%2F23213)
  - Leung, B., Hargreaves, A.L., Greenberg, D.A. et al. 2020. Clustered versus catastrophic global vertebrate declines. *Nature* 588:267–271. doi:10.1038/s41586-020-2920-6.
  - It found that about 1% of populations with extreme declines (and about 0.4% with extreme increases) drive the global mean, while about 98.6% show no mean trend.
- **Criticism 2, Buschke et al. 2021** [verified]. — [Springer](https://link.springer.com/article/10.1038/s41559-021-01494-0); [UP repository](https://repository.up.ac.za/items/9d816039-3ecd-4d86-b79a-45c131511abf); [Behind the Paper blog](https://communities.springernature.com/posts/accounting-for-random-population-fluctuations-in-the-living-planet-index)
  - Buschke, F.T., Hagan, J.G., Santini, L., Coetzee, B.W.T. 2021. Random population fluctuations bias the Living Planet Index. *Nature Ecology & Evolution* 5:1145–1152. doi:10.1038/s41559-021-01494-0.
  - Random fluctuations bias the gap-filling GAM step.
  - The authors' blog puts the exaggeration of decline at about 9.6%, while saying the LPI remains the accepted global standard.
  - Talis & Lynch commented in 2023 and the authors replied. Code and outputs are at doi:10.5281/zenodo.4744533.
- **BioTIME**: Dornelas, M. et al. 2018. BioTIME: a database of biodiversity time series for the Anthropocene. *Global Ecology and Biogeography* 27(7):760–786. doi:10.1111/geb.12729 [bibliographic]. Updated by BioTIME 2.0 (2025) [verified, see Q3].
- **Multi-species indicators (TRIM / rtrim)** [bibliographic]:
  - PECBMS and eBMS indices use log-linear Poisson models with imputation for missing site-years (TRIM, now the R package rtrim). The indices are combined into multi-species indicators as geometric means of species indices, using MSI tools (Statistics Netherlands/CBS).
  - Gregory, R.D. et al. 2005. Developing indicators for European birds. *Philosophical Transactions of the Royal Society B* 360:269–288. doi:10.1098/rstb.2004.1602.
- **Butterfly abundance indices** [bibliographic]:
  - The regional GAM / "regionally informed abundance index" approach is Schmucki, R. et al. 2016, *Journal of Applied Ecology* 53:501–510, doi:10.1111/1365-2664.12561, implemented in the R package rbms.
- **Occupancy-detection for insects (BRC)** [bibliographic]:
  - Isaac, N.J.B. et al. 2014. Statistics for citizen science: extracting signals of change from noisy ecological data. *Methods in Ecology and Evolution* 5:1052–1060. doi:10.1111/2041-210X.12254.
  - Outhwaite, C.L. et al. 2019. Annual estimates of occupancy for bryophytes, lichens and invertebrates in the UK, 1970–2015. *Scientific Data* 6:259. doi:10.1038/s41597-019-0269-1.
  - The earlier note cites a NERC-hosted workflow producing annual occupancy with uncertainty for thousands of species. — [NORA N541529](https://nora.nerc.ac.uk/id/eprint/541529/1/N541529JA.pdf)
- **Joint SDMs (HMSC)** [bibliographic]:
  - Ovaskainen, O. et al. 2017. How to make more out of community data? A conceptual framework and its implementation as models and software. *Ecology Letters* 20:561–576. doi:10.1111/ele.12757.
  - Ovaskainen & Abrego 2020, *Joint Species Distribution Modelling* (Cambridge University Press). HMSC supports count (Poisson / lognormal-Poisson) responses, so it can produce abundance.
- **N-mixture models** [bibliographic]:
  - Royle, J.A. 2004. N-mixture models for estimating population size from spatially replicated counts. *Biometrics* 60:108–115. doi:10.1111/j.0006-341X.2004.00142.x.
- **Distance sampling and density surface models** [bibliographic]:
  - Miller, D.L. et al. 2013. Spatial models for distance sampling data: recent developments and future directions. *Methods in Ecology and Evolution* 4:1001–1010. doi:10.1111/2041-210X.12105. This is the dsm R package approach.
  - SCANS-IV density maps are DSM-type products (Gilles et al. 2025, see Q3).
- **Spatial capture-recapture** [bibliographic]: Royle, J.A., Chandler, R.B., Sollmann, R., Gardner, B. 2014. *Spatial Capture-Recapture*. Academic Press.
- **State-space population models** [bibliographic]:
  - These are used for seal haul-out and pup-production series, for example the SCOS grey seal model, and in fisheries stock assessment (RAM Legacy compiles their outputs).

### Inferences
- Model families can be mapped to the "predicted count over contiguous units" requirement:
  - **DSM, SCR and spatial N-mixture models** give absolute density surfaces and fit the definition directly.
  - **Integrated SDMs / point-process models** give intensity, which is absolute only if at least one dataset is calibrated to absolute counts.
  - **TRIM and LPI** give relative index time series with no spatial surface. They are indicator inputs, not EBV cubes.
- Because of the Leung and Buschke critiques, EBV-based abundance indicators should report the distribution of population trends (and outliers) and should propagate GAM or imputation uncertainty, not only a mean.

### Gaps
- The specific BRC "occupancy-detection for butterflies" papers (e.g. Dennis et al.) were not looked up.
- No 2024–2026 methods review specific to abundance EBVs was located.

## Q5. How is uncertainty represented and handled?

### Takeaway
EBVCube has **no dedicated uncertainty field**. Producers add uncertainty as further *metrics*, such as mean, SD and credible-interval bounds. The deeper biases come from the data rather than the format:
- detection probability below 1;
- opportunistic effort and preferential sampling;
- absence of absences in occurrence cubes.

These must be handled in the model through observation sub-models, effort covariates and integrated designs.

### Cited Findings
- **Format**: the EBVCube format is scenario → metric → 4-D cube. Its metadata has no uncertainty slot, and ebvcube's `ebv_analyse` computes SD on the fly. — [ebvcube refman](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html); [EBV Portal how-to](https://portal.geobon.org/downloads/pdf/how_to_ebv-portal.pdf)
- **Resolution should follow evidence**: Jetz et al. 2019 tie cube resolution to "available evidence and acceptable levels of uncertainty". — [doi.org](https://www.doi.org/10.1038/S41559-019-0826-1)
- **Occurrence cubes** omit empty cells, so absences cannot be inferred. — [B3 cube spec](https://labs.gbif.org/~mblissett/b3-spec.html)
- **B-Cubed / INBO** propose robustness measures and bootstrapped CIs for cube-based indicators. — [INBO](https://www.vlaanderen.be/inbo/publicaties/design-of-data-and-indicator-robustness-measures)
- **eBird S&T** asks users not to compare products across versions because methods differ, which is a form of structural (model) uncertainty. — [ebirdst trends vignette](https://search.r-project.org/CRAN/packages/ebirdst/vignettes/trends.html)
- **OSPAR M-3** can be "inconclusive" when confidence intervals span the assessment threshold. This is an explicit use of uncertainty in policy assessment. — [OSPAR M-3 PDF](https://oap.ospar.org/media/filer_public/dd/59/dd59c79f-437e-44d6-b7a0-840fb38ff1f6/p00847_m3_seal_abundance_qsr23.pdf)
- **LPI gap-filling** is a source of bias under random fluctuations. — [Buschke et al. 2021](https://link.springer.com/article/10.1038/s41559-021-01494-0)
- **SCANS-IV** totals are minima because of unsurveyed strata, an example of coverage uncertainty. — [TiHo press release](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik)
- **Integrated models** are the main proposed remedy for opportunistic-data bias. — [Isaac et al. 2020](https://www.brc.ac.uk/biblio/data-integration-large-scale-models-species-distributions)
- **Preferential sampling** [bibliographic, not re-verified]: Diggle, P.J., Menezes, R., Su, T. 2010. Geostatistical inference under preferential sampling. *Journal of the Royal Statistical Society C* 59:191–232. doi:10.1111/j.1467-9876.2009.00701.x.

### Inferences
- A recommended EBVCube layout for an abundance EBV:
  - metrics `abundance_mean`, `abundance_sd`, `abundance_q025` and `abundance_q975`;
  - optionally `detection_corrected` (a flag) and `data_support` (effective sample size or number of surveys per cell);
  - scenarios used for alternative model structures (structural uncertainty).
- Propagation from the EBV to an indicator should resample posterior draws or use a bootstrap (the INBO approach), not plug in means.

### Gaps
- No GEO BON or EBVCube specification text prescribing uncertainty metric names was found. The EBVCube specification repository was not fetched.

## Q6. Concrete taxon-group examples (Europe emphasised)

### Takeaway
Birds and butterflies have mature, recurrent European abundance indicators: PECBMS/EEA and eBMS. Fish have stock-assessment and trawl-survey abundance (RAM Legacy, DATRAS). Marine mammals have design-based absolute abundance (SCANS-IV, OSPAR M-3). Plankton have CPR abundance with EMODnet gridded products. None is yet packaged as a GEO BON Species Abundance EBV cube.

### Cited Findings
- **Birds**:
  - EU Common Bird Index 1990–2023: all common birds −15%, farmland −42%, forest −4.5%. — [EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe)
  - eBird S&T 2023 version. — [eBird](https://science.ebird.org/es/status-and-trends/data-access/ebird-status-data-version-2023)
  - Radar nocturnal migration is the only abundance-type cube on the EBV Portal (id 42, Community abundance). — [EBV Portal API](https://portal.geobon.org/api/v1/datasets)
- **Butterflies**: EU Grassland Butterfly Index −50% (1991–2023) and −47% (1991–2024). — [Zenodo 17174718](https://zenodo.org/records/17174718); [Zenodo 18414228](https://zenodo.org/records/18414228)
- **Fish**: RAM Legacy v4.66 (CC BY 4.0). — [Zenodo](https://zenodo.org/records/14043031)
- **Marine mammals**:
  - SCANS-IV 2022: about 1.4 million cetaceans, about 409,000 harbour porpoise. — [TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik)
  - OSPAR M-3: grey seal increasing; harbour seal mixed (North Sea) or declining (Iceland). — [OSPAR](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)
- **Plankton**: CPR via DASSH/OBIS; EMODnet gridded copepod abundance. — [OBIS](https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca); [EMODnet](https://emodnet.ec.europa.eu/en/use-case/operational-zooplankton-data-service-long-term-monitoring-programme)

### Inferences
- **Marine examples** (SCANS DSMs, CPR gridded layers) are already closest to the "contiguous predicted count" form. They are natural candidates for the first marine Species Abundance EBV cubes.

### Gaps
- No values were retrieved for the following; their URLs are listed below as not re-verified:
  - NAMMCO;
  - HELCOM seal indicators (abundance, distribution, nutritional status);
  - FishGlob (Maureaud et al. 2024, *Scientific Data*);
  - US Breeding Bird Survey;
  - COPEPOD.

## Q7. Recent developments, 2022–2026

### Takeaway
The main recent infrastructure developments are listed below. None yet delivers an official Species Abundance EBV cube.
- BON in a Box became a published pipeline platform (*BioScience* 2026).
- B-Cubed occurrence cubes entered the EBV Portal as prototypes.
- EuropaBON's roadmap (*Nature Reviews Biodiversity* 2026) names bird abundance among 84 backbone EBVs.
- BioDT (2022–2025) built prototype digital twins.
- BioTIME 2.0 (2025) and eBird S&T version 2023 (released 2025) refreshed key inputs.

### Cited Findings
- **BON in a Box**: Gonzalez, A. et al. 2026. BON in a Box: an open and collaborative platform for biodiversity monitoring, indicator calculation, and reporting. *BioScience* 76(4):345–358. — [OUP](https://academic.oup.com/bioscience/article/76/4/345/8424339); [pipeline standards](https://geo-bon.github.io/bon-in-a-box-pipeline-engine/pipeline_standards.html)
  - Pipelines turn raw data into EBVs and indicators.
  - They must be generalizable across areas, taxa and scales, open, and API-driven, with auditable intermediate outputs.
  - The SDM pipeline feeds the Species Habitat Index and Species Richness pipelines.
  - No abundance pipeline was identified.
- **BioDT** (2022–2025) produced ten prototype digital twins, including real-time bird monitoring, grassland and forest dynamics. A 2026 paper uses RO-Crate to link the datasets, models and workflows. — [PMC12864969](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12864969/)
- **B-Cubed occurrence cubes** now produce 10 km EU EBV Portal prototypes (ids 82, 83). — [EBV Portal API](https://portal.geobon.org/api/v1/datasets); [GBIF news](https://tools.gbif.org/news/5PapgYCsbHPe7UWmEQTc5a)
- **EuropaBON**: 70 EBVs in D4.1 (2023), growing to 84 in the 2026 roadmap. Abundance workflow templates exist for wetland, terrestrial and migratory birds, commercial and migratory fishes, selected mammals, butterflies, vectors and pests, but not for marine mammals. — [Zenodo 10680436](https://zenodo.org/records/10680436); [UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system) (from the earlier note)
- **eBird S&T** v2023 was released in 2025, with Trends still at 2022. — [ebirdst vignette](https://search.r-project.org/CRAN/packages/ebirdst/vignettes/trends.html)
- **BioTIME 2.0** was published in 2025. — [JCU PDF](https://researchonline.jcu.edu.au/94569/1/94569.pdf)

### Inferences
- An open opportunity exists: a **BON in a Box abundance pipeline** that writes EBVCube "Species abundances" output, for example a DSM or N-mixture pipeline for marine mammals.

### Gaps
- No specific EuropaBON "species abundance proposal" document beyond the templates and roadmap was found.
- BioDT species-abundance prototypes were not identified individually.

---

### Datasets
Licences are given as confirmed this session where marked; others are not verified.

| Name | Provider | Coverage | URL | Licence |
|---|---|---|---|---|
| EBV Data Portal datasets (60; none "Species abundances") | GEO BON / iDiv | Global and EU | https://portal.geobon.org/datasets | Mostly CC BY 4.0; some CC BY-NC(-SA) [verified] |
| Nocturnal bird migration across western Europe (id 42) | EBV Portal | W Europe, 2018 | https://portal.geobon.org/datasets | CC BY 4.0 [verified] |
| eBird Status & Trends v2023 | Cornell Lab of Ornithology | Global birds, weekly relative abundance | https://science.ebird.org/en/status-and-trends | Access key; non-commercial terms [licence not re-verified] |
| EU Common Bird Index (PECBMS) | PECBMS / EEA | EU, 1990–2023 (2024 dataset) | https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe ; https://pecbms.info [URL not re-verified] | EEA reuse terms [not verified] |
| EU Grassland Butterfly Index | eBMS / Butterfly Conservation Europe | 22 countries, 1991–2024 | https://zenodo.org/records/18414228 ; https://butterfly-monitoring.net [URL not re-verified] | Zenodo record licence not checked |
| Living Planet Index database | ZSL / WWF | Global vertebrates, 1970–2020 | https://www.livingplanetindex.org [URL not re-verified] | Non-commercial terms [not verified] |
| BioTIME 2.0 | Univ. St Andrews (Dornelas lab) | Global, 708 studies, about 12 M records | https://biotime.st-andrews.ac.uk [URL not re-verified] | Paper CC BY; data per-study licences [not verified] |
| RAM Legacy SADB v4.66 | RAM Legacy | Global assessed stocks | https://zenodo.org/records/14043031 | CC BY 4.0 [verified] |
| ICES DATRAS | ICES | NE Atlantic trawl surveys | https://datras.ices.dk [URL not re-verified] | ICES data policy (CC BY 4.0) [not verified] |
| FishGlob | Maureaud et al. | Global bottom-trawl surveys | https://github.com/AquaAuma/FishGlob_data [URL not re-verified] | [not verified] |
| SCANS-IV | TiHo Hannover / SCANS-IV consortium | European Atlantic, summer 2022 | https://www.tiho-hannover.de/itaw/scans-iv-survey [URL not re-verified]; https://tethys.pnnl.gov/publications/estimates-cetacean-abundance-european-atlantic-waters-summer-2022-scans-iv-aerial | Report; data on request [not verified] |
| OSPAR M-3 seal abundance (QSR 2023) | OSPAR | OSPAR Regions I–IV | https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/ | OSPAR terms [not verified] |
| HELCOM seal indicators | HELCOM | Baltic Sea | https://indicators.helcom.fi [URL not re-verified] | [not verified] |
| NAMMCO abundance estimates | NAMMCO | North Atlantic | https://nammco.no [URL not re-verified] | [not verified] |
| CPR zooplankton (DASSH) | Marine Biological Association (formerly SAHFOS) | N Atlantic and North Sea, since 1958 | https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca | Pacific CPR CC BY-NC 4.0 [verified]; Atlantic licence not checked |
| EMODnet gridded CPR copepod abundance | EMODnet Biology | NE Atlantic | https://emodnet.ec.europa.eu/en/use-case/operational-zooplankton-data-service-long-term-monitoring-programme | EMODnet open [not verified] |
| COPEPOD | NOAA NMFS | Global plankton | https://www.st.nmfs.noaa.gov/copepod/ [URL not re-verified] | US public domain [not verified] |
| Global Population Dynamics Database | NERC CPB (Imperial College) | Global animal/plant time series | https://knb.ecoinformatics.org (GPDD) [URL not re-verified] | [not verified] |
| GBIF / B-Cubed occurrence cubes | GBIF / B-Cubed | Global | https://labs.gbif.org/~mblissett/b3-spec.html | Underlying CC0/CC BY/CC BY-NC records |

### URLs / data portals
- GEO BON EBV definitions: https://geobon.org/ebvs/what-are-ebvs/
- EBV Data Portal: https://portal.geobon.org/home ; how-to PDF: https://portal.geobon.org/downloads/pdf/how_to_ebv-portal.pdf
- ebvcube (CRAN): https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html
- BON in a Box pipeline engine: https://geo-bon.github.io/bon-in-a-box-pipeline-engine
- eBird S&T data access: https://science.ebird.org/es/status-and-trends/data-access/ebird-status-data-version-2023 ; ebirdst: https://github.com/ebird/ebirdst
- EEA Common bird index: https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe
- OSPAR QSR 2023 marine mammals: https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/
- RAM Legacy: https://ramlegacy.org
- EuropaBON EBV workflow templates: https://zenodo.org/records/10680436

### APIs and web services
| Endpoint | Returns | Access / licence |
|---|---|---|
| `https://portal.geobon.org/api/v1/datasets` | JSON list of all EBV datasets with ebv_class, ebv_name, time coverage, domain and licence. It returned 60 on 2026-12-21. Swagger UI: `https://portal.geobon.org/api/swagger-ui/` | Open, no key [verified] |
| ebvcube R `ebv_download()` / `ebv_read()` | Downloads and reads EBVCube netCDFs from the portal | CRAN, open [verified via refman] |
| ebirdst R package (`ebirdst_download_status`) | eBird S&T GeoTIFF/parquet relative abundance rasters | Requires a free access key [verified via GitHub/vignette] |
| GBIF occurrence-cube SQL download (`https://api.gbif.org/v1/occurrence/download/request/sql`) | Aggregated species × grid × time cubes | GBIF account; record licences apply [endpoint path not re-verified; service verified via GBIF news] |
| OBIS API `https://api.obis.org/v3/occurrence` | Marine occurrences incl. CPR | Open [URL not re-verified] |
| ICES DATRAS web service `https://datras.ices.dk/WebServices/DATRASWebService.asmx`; R `icesDatras` | Haul, length and age (HH/HL/CA) trawl-survey records | Open, ICES data policy [URL not re-verified] |
| Zenodo REST `https://zenodo.org/api/records/14043031` | RAM Legacy v4.66 metadata and files | CC BY 4.0 [record verified] |

### References
Each entry is marked [V] (verified this session or in the 2026-12-18 note) or [B] (bibliographic, DOI not re-verified).

- Buschke, F.T., Hagan, J.G., Santini, L., Coetzee, B.W.T. (2021) Random population fluctuations bias the Living Planet Index. *Nature Ecology & Evolution* 5:1145–1152. https://doi.org/10.1038/s41559-021-01494-0 [V]
- Collen, B. et al. (2009) Monitoring change in vertebrate abundance: the Living Planet Index. *Conservation Biology* 23:317–327. https://doi.org/10.1111/j.1523-1739.2008.01117.x [B]
- Diggle, P.J., Menezes, R., Su, T. (2010) Geostatistical inference under preferential sampling. *JRSS C* 59:191–232. https://doi.org/10.1111/j.1467-9876.2009.00701.x [B]
- Dornelas, M. et al. (2018) BioTIME: a database of biodiversity time series for the Anthropocene. *Global Ecology and Biogeography* 27:760–786. https://doi.org/10.1111/geb.12729 [B]
- Dornelas, M. et al. (2025) BioTIME 2.0: expanding and improving a database of biodiversity time series. *Global Ecology and Biogeography* 34(5):e70003. https://doi.org/10.1111/geb.70003 [V]
- Fernández, N., Ferrier, S. et al. (2020) Essential Biodiversity Variables: integrating in-situ observations and remote sensing through modeling. In *Remote Sensing of Plant Biodiversity*, Springer, 485–501. https://doi.org/10.1007/978-3-030-33157-3_18 [V]
- Fink, D. et al. (2023) A double machine learning trend model for citizen science data. *Methods in Ecology and Evolution*. https://doi.org/10.1111/2041-210X.14186 [V]
- Fink, D. et al. (2025) eBird Status and Trends, Data Version 2023. Cornell Lab of Ornithology. https://doi.org/10.2173/WZTW8903 [V]
- Fletcher, R.J. et al. (2019) A practical guide for combining data to model species distributions. *Ecology* 100:e02710. https://doi.org/10.1002/ecy.2710 [B]
- Gilles, A. et al. (2023) Estimates of cetacean abundance in European Atlantic waters in summer 2022 from the SCANS-IV aerial and shipboard surveys. Final report. https://tethys.pnnl.gov/publications/estimates-cetacean-abundance-european-atlantic-waters-summer-2022-scans-iv-aerial [V]
- Gonzalez, A. et al. (2026) BON in a Box: an open and collaborative platform for biodiversity monitoring, indicator calculation, and reporting. *BioScience* 76(4):345–358. https://academic.oup.com/bioscience/article/76/4/345/8424339 [V]
- Gregory, R.D. et al. (2005) Developing indicators for European birds. *Phil. Trans. R. Soc. B* 360:269–288. https://doi.org/10.1098/rstb.2004.1602 [B]
- Isaac, N.J.B. et al. (2014) Statistics for citizen science: extracting signals of change from noisy ecological data. *Methods in Ecology and Evolution* 5:1052–1060. https://doi.org/10.1111/2041-210X.12254 [B]
- Isaac, N.J.B. et al. (2020) Data integration for large-scale models of species distributions. *Trends in Ecology & Evolution* 35:56–67. https://doi.org/10.1016/j.tree.2019.08.006 [V]
- Jetz, W. et al. (2019) Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3:539–551. https://doi.org/10.1038/s41559-019-0826-1 [V]
- Kissling, W.D. et al. (2018) Building essential biodiversity variables (EBVs) of species distribution and abundance at a global scale. *Biological Reviews* 93:600–625. https://doi.org/10.1111/brv.12359 [V citation / B DOI]
- Kissling, W.D. et al. (2026) Building the backbone for Europe's biodiversity monitoring. *Nature Reviews Biodiversity*. https://doi.org/10.1038/s44358-026-00140-6 [V]
- Leung, B. et al. (2020) Clustered versus catastrophic global vertebrate declines. *Nature* 588:267–271. https://doi.org/10.1038/s41586-020-2920-6 [V]
- McRae, L., Deinet, S., Freeman, R. (2017) The diversity-weighted Living Planet Index. *PLoS ONE* 12:e0169156. https://doi.org/10.1371/journal.pone.0169156 [B]
- Miller, D.A.W. et al. (2019) The recent past and promising future for data integration methods to estimate species' distributions. *Methods in Ecology and Evolution* 10:22–37. https://doi.org/10.1111/2041-210X.13110 [B]
- Miller, D.L. et al. (2013) Spatial models for distance sampling data. *Methods in Ecology and Evolution* 4:1001–1010. https://doi.org/10.1111/2041-210X.12105 [B]
- Navarro, L.M. et al. (2017) Monitoring biodiversity change through effective global coordination. *Current Opinion in Environmental Sustainability* 29:158–169. https://doi.org/10.1016/j.cosust.2018.02.005 [B]
- OSPAR Commission (2023) Seal abundance and distribution (Common Indicator M-3), QSR 2023. https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/ [V]
- Outhwaite, C.L. et al. (2019) Annual estimates of occupancy for bryophytes, lichens and invertebrates in the UK, 1970–2015. *Scientific Data* 6:259. https://doi.org/10.1038/s41597-019-0269-1 [B]
- Ovaskainen, O. et al. (2017) How to make more out of community data? *Ecology Letters* 20:561–576. https://doi.org/10.1111/ele.12757 [B]
- Pereira, H.M. et al. (2013) Essential Biodiversity Variables. *Science* 339:277–278. https://doi.org/10.1126/science.1229931 [B]
- RAM Legacy Stock Assessment Database (2024) v4.66-assessment-only. Zenodo. https://doi.org/10.5281/zenodo.14043031 [V]
- Royle, J.A. (2004) N-mixture models for estimating population size from spatially replicated counts. *Biometrics* 60:108–115. https://doi.org/10.1111/j.0006-341X.2004.00142.x [B]
- Royle, J.A., Chandler, R.B., Sollmann, R., Gardner, B. (2014) *Spatial Capture-Recapture*. Academic Press. [B]
- Schmeller, D.S. et al. (2017) An operational definition of essential biodiversity variables. *Biodiversity and Conservation* 26:2967–2972. https://doi.org/10.1007/s10531-017-1386-9 [B]
- Schmeller, D.S. et al. (2018) A suite of essential biodiversity variables for detecting critical biodiversity change. *Biological Reviews* 93:55–71. https://doi.org/10.1111/brv.12332 [B]
- Schmucki, R. et al. (2016) A regionally informed abundance index for supporting integrative analyses across butterfly monitoring schemes. *Journal of Applied Ecology* 53:501–510. https://doi.org/10.1111/1365-2664.12561 [B]
- van Swaay, C. et al. (2025/2026) EU Grassland Butterfly Index 1991–2023 / 1991–2024 technical reports. Zenodo. https://zenodo.org/records/17174718 ; https://zenodo.org/records/18414228 [V]
