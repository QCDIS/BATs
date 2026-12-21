# EBV framework, the Species Abundance EBV, and EBV prioritisation in European projects (GEO BON, EuropaBON, BMD, B-Cubed)

Research date: 2026-12-18. About 18 tool calls; several primary PDFs could not be retrieved (403 or paywall), see the Gaps sections.

## Q1. What exactly is the Species Abundance EBV definition, and what dimensions does it require (spatial grain, temporal resolution, taxonomic extent)?

### Takeaway
The wording "Predicted count of individuals over contiguous spatial and temporal units addressing the global extent of a species group" is the current GEO BON definition of the EBV name **Species abundances** in the class **Species populations**. It appears verbatim on GEO BON's "What are EBVs" page and comes from the Jetz et al. (2019) space-time-species "cube" concept. That concept sets no fixed grain. Resolution is "adjusted to represent available evidence and acceptable levels of uncertainty", so grain and accuracy depend on the data.

### Cited Findings
- GEO BON lists **6 EBV classes and 21 EBV names**. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- The verbatim GEO BON definitions are:
  - **Species abundances**: "Predicted count of individuals over contiguous spatial and temporal units addressing the global extent of a species group."
  - **Species distributions**: "The species occurrence probability over contiguous spatial and temporal units addressing the global extent of a species group."
  - The **Species populations** class: "The spatial and temporal variability in the distribution and abundance of species populations."
  — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- The full current GEO BON list of classes and names is below. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
  - **Genetic composition**: Intraspecific genetic diversity; Genetic differentiation; Effective population size; Inbreeding.
  - **Species populations**: Species distributions; Species abundances.
  - **Species traits**: Morphology; Physiology; Phenology; Movement; Reproduction.
  - **Community composition**: Community abundance ("The abundance of organisms in ecological assemblages"); Taxonomic/phylogenetic diversity; Trait diversity; Interaction diversity.
  - **Ecosystem functioning**: Primary productivity; Ecosystem phenology; Ecosystem disturbances.
  - **Ecosystem structure**: Live cover fraction; Ecosystem distribution ("The horizontal distribution of discrete ecosystem units"); Ecosystem Vertical Profile.
- The GEO BON page has no version or revision date. It cites Pereira et al. 2013, Navarro et al. 2017, Schmeller et al. 2017 and Balvanera et al. 2022, and its figure is adapted from Schmeller et al. 2017. The page is internally inconsistent: its Genetic composition dropdown reads "Genetic diversity (richness and heterozygosity)" while its table reads "Intraspecific genetic diversity". — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- **Source of the concept: Jetz et al. 2019**, *Nature Ecology & Evolution* 3:539–551, DOI 10.1038/s41559-019-0826-1. — [doi.org](https://www.doi.org/10.1038/S41559-019-0826-1); [Jetz lab](https://jetzlab.yale.edu/node/338)
  - The paper defines the species population EBVs as "a space-time-species-gram (cube) that simultaneously addresses the distribution or abundance of multiple species, with its resolution adjusted to represent available evidence and acceptable levels of uncertainty."
  - It states that raw-data heterogeneity and sparseness "are overcome by the use of models and remotely sensed covariates to inform predictions that are contiguous in space and time and global in extent". This is the origin of the "contiguous… global extent" wording.
  - It is the formal outcome of the GEO BON Species Populations Working Group process, 2015–2018.
- Jetz et al. note that species distributions (the SD EBV) are "much more readily addressed than abundances (SA EBV)". — [search snippet of Jetz et al. 2019 PDF](https://link.springer.com/content/pdf/10.1038/s41559-019-0826-1.pdf) (full text not retrieved: paywall redirect)
- **Kissling et al. 2018**, *Biological Reviews* 93(1):600–625, sets out the workflow for building species distribution and abundance EBVs at global scale. It identifies key workflow steps (reported as eleven in the secondary snippet) and notes that most abundance data are opportunistic population counts or standardised population time series. — cited in [EuropaBON EBV workflow templates (Zenodo 10.5281/zenodo.10680436)](https://zenodo.org/records/10680436); summary via [NERC repository search result](https://nora.nerc.ac.uk/id/eprint/517576/1/N517576JA.pdf)
- **Schmeller et al. 2017** gives the operational definition of EBVs. EBV workflows are the sequential tasks that turn raw data into EBVs through data integration and modelling. — cited in [EuropaBON EBV workflow templates](https://zenodo.org/records/10680436)

### Inferences
- The definition sets **no fixed spatial grain or time step**. "Contiguous units" means wall-to-wall predictions (a gridded or polygon raster time series), not point counts. A product built only from raw survey counts, such as OSPAR haul-out counts, is an *input* to the EBV and not the EBV itself, unless it is modelled to contiguous units.
- The taxonomic requirement is the **"global extent of a species group"**. For marine mammals, a "species group" could be pinnipeds (harbour seal *Phoca vitulina* and grey seal *Halichoerus grypus*) or small cetaceans. A Europe-only product is therefore a regional realisation of a global EBV. This should be stated in the EBV metadata (spatial scope = regional/continental).
- Because "Predicted count" implies a model output, each value should carry a prediction uncertainty such as SD or credible intervals. This supports the user's idea of computing EBVs with accuracy levels that depend on data availability: Jetz et al. explicitly tie resolution to evidence and acceptable uncertainty.

### Gaps
- No public "EBV descriptions" document with a revision date from 2024–2025 was found. The GEO BON page carries no revision date. An earlier search result showed a garbled GEO BON iframe ([geobon.org/iframe/EBV-classes](https://geobon.org/iframe/EBV-classes/index.html)) in which the pairing of descriptions looked swapped. The main page is unambiguous.
- No source was retrieved for Jetz et al.'s exact recommended grains (e.g. 1 km / 10 km / annual). The full text was paywalled.
- Pereira et al. 2013 (*Science* 339:277–278), the founding EBV paper, was not fetched. It is cited by the GEO BON page.

## Q2. Which EBVs are priorities for EuropaBON and BMD, and how were they chosen?

### Takeaway
All five EBVs the user named as BMD priorities match EuropaBON's European EBV list and workflow templates. Four match by exact or near-exact name. The fifth, "Community composition of benthic invertebrates", only matches via "Species distributions of benthic marine invertebrates" and the freshwater "EQR of benthic invertebrates" template. BMD has therefore selected a subset of the EuropaBON list. EuropaBON selected EBVs that were policy-relevant, measurable with existing technology and already proven feasible. For marine mammals, the EuropaBON template already points to OSPAR "Seal abundance and distribution" (Common Indicator M3) and HELCOM seal abundance as the data streams.

### Cited Findings
- **EuropaBON identified 70 EBVs** "that are policy-relevant for the EU, and measurable with available and existing technologies and with a proven track record of feasibility in ongoing initiatives". The source for this list is Junker et al. 2023, D4.1 *List and specifications of EBVs and EESVs for a European wide biodiversity observation network*, ARPHA Preprints 4:e102530. — [EuropaBON EBV workflow templates](https://zenodo.org/records/10680436); [ARPHA preprint landing page](https://preprints.arphahub.com/article/102530/)
- **EBV workflow workshop**: 22–24 February 2023, with 520 registered participants from 49 countries. — [EuropaBON EBV workflow templates](https://zenodo.org/records/10680436)
  - The templates are organised by workflow component (Data collection and sampling; Data integration; Modelling) against maturity level (Current initiatives; Emerging tools and projects; Future needs).
  - They were pre-filled from D3.2 (monitoring gaps, Santana et al. 2023) and D3.3 (workflows and bottlenecks, Morán-Ordóñez et al. 2023).
  - The document is 297 pages, DOI 10.5281/zenodo.10680436.
- **Templates matching the BMD priorities**: — [EuropaBON EBV workflow templates](https://zenodo.org/records/10680436)
  - "Connectivity of terrestrial ecosystem habitat types" (exact name, p. 277).
  - "Ecosystem distribution of marine seagrass habitats" (exact name, p. 147).
  - "Ecosystem distribution of freshwater EUNIS Habitats" (p. 73). This corresponds to BMD's "Distribution of freshwater habitats".
  - "Species distributions of benthic marine invertebrates" (p. 118) and "Ecological Quality Ratio (EQR) of benthic freshwater invertebrates" (p. 61). These are the nearest to BMD's "Community composition of benthic invertebrates".
  - "Species distributions of marine mammals" (p. 108) and "Phenology of migration of marine birds and mammals" (p. 131).
  - Abundance templates exist for wetland birds, marine commercial and long-distance migratory fishes, terrestrial birds, terrestrial migratory birds, selected terrestrial mammals, butterflies, disease vectors and crop pests. **There is no "Species abundances of marine mammals" template.** Marine mammals appear only as a distribution EBV.
- **Marine mammal template content**: — [EuropaBON EBV workflow templates, pp. 108–114](https://zenodo.org/records/10680436)
  - **Current initiatives**:
    - HELCOM EG MaMa: seal abundance, harbour porpoise abundance, health status.
    - OSPAR CEMP: "Seal abundance and distribution", the Common Indicator M3 guidelines ([OSPAR document](https://www.ospar.org/documents?v=38980)).
    - SCANS / SCANS-II / SCANS-III (Hammond et al. 2002, 2013, 2021), CODA, ACCOBAMS Survey Initiative 2019, ASCOBANS, FLT Med Net, the RAM citizen science network (Spain/Portugal), CETUS (Portugal) and LifeWatch Belgium CPOD data.
  - **Data integration**: "No EU-level initiative, regional/partial initiatives exist"; "Need for integration initiatives at the EU level". MSFD Article 8 assessment guidance, OBIS and DTO-Bioflow (passive acoustic standards) are listed.
  - **Modelling**: habitat models using AIS, bathymetry and satellite data; SDMs using EMODnet Biology; EwE/Atlantis; AquaMaps; NEAT (DEVOTES) and GES4SEAS for indicator integration. Emerging methods are ML for acoustic detection and close-kin mark-recapture (CKMR).
  - **Cited abundance modelling**: Garcia-Baron et al. 2019, "Modelling the spatial abundance of a migratory predator", *Diversity and Distributions* 25:346–360.
- **Seagrass template**: — [EuropaBON EBV workflow templates, p. 147](https://zenodo.org/records/10680436)
  - Data collection: German TMAP/WFD yearly aerial mapping of intertidal eelgrass in the Wadden Sea; Baltic depth-limit, density and biomass sampling; BiCOME (ocean colour remote sensing); CEAB-CSIC drone and satellite work; OBAMA-NEXT; SeaBee (Norwegian drones).
  - Integration: Habitats Directive reporting, OSPAR threatened/declining habitat maps, EMODnet EUSeaMap 2021, EUNIS alignment.
  - Future needs: hyperspectral satellites and better ground truth.
- **Terrestrial connectivity template**: — [EuropaBON EBV workflow templates, p. 277](https://zenodo.org/records/10680436)
  - The data collection and integration cells are sparse: only "future needs" for telemetry and non-invasive genetics, plus Movebank.
  - Modelling: a Latvian grassland connectivity model (Graphab 2.6.4, 15 functional connectivity indices such as betweenness centrality and interaction flux); LifeWatch Belgium structural connectivity indices on a 10 m raster; Conefor Sensinode; circuit-based methods; Mancini et al. 2022 English habitat connectivity index; Horizon project Nature-FIRST.
- **Freshwater EUNIS habitat template**: — [EuropaBON EBV workflow templates, p. 73](https://zenodo.org/records/10680436)
  - Sources: RIPARIANET (Biodiversa+, 2023–2026), Spain's MITECO EUNIS freshwater mapping, ETC-BE/EEA EUNIS mapping and JRC Global Surface Water.
  - Gaps: no systematic EUNIS mapping; satellites cannot detect water bodies smaller than 1 ha; wetlands, marshes and peatlands are under-mapped.
- **Benthic marine invertebrates template**: — [EuropaBON EBV workflow templates, p. 118](https://zenodo.org/records/10680436)
  - Sources: EMO BON (omics, macro- and meiofauna), ARMS-MBON, Reef Check Med, Hidden Deserts, OBAMA-NEXT, MARBEFES, ANERIS.
  - Gaps: the deep sea is "(near) totally absent from monitoring"; DNA methods need standardisation.
- **EuropaBON roadmap**: Kissling et al. 2026, "Building the backbone for Europe's biodiversity monitoring", *Nature Reviews Biodiversity*, 23 February 2026, DOI 10.1038/s44358-026-00140-6. It identifies **84 EBVs** as the backbone (examples: bird abundance, insect phenology, seagrass extent, genetic diversity, ecosystem productivity). It proposes a **European Biodiversity Observation Coordination Centre (EBOCC)**, for which the European Parliament approved a preparatory action. Supporting data are on [dare.uva.nl](https://dare.uva.nl/id/f39f1875-5243-4069-b32e-77bd7cd7c2b3) and [Zenodo 15560114](https://zenodo.org/records/15560114). — [UvA news, 2026](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)
- Biodiversity Meets Data is a member of the expert advisory board of EMODnet Biology. — [EMODnet Biology](https://emodnet.ec.europa.eu/biology)

### Inferences
- The count grew from 70 EBVs (D4.1, 2023) to 84 (2026 roadmap). BMD's five priorities should be cross-checked against the 84-EBV list, because names may have changed.
- **Marine mammal abundance is a monitoring gap at the EBV-template level.** EuropaBON only templated marine mammal *distributions*, and it states that no EU-level integration exists. A BMD "Change in seal abundance" EBV would fill a real gap. It can build on OSPAR M3 and HELCOM seal counts (haul-out and pup counts) and SCANS for cetaceans.
- Seal counts are structured surveys by Member State. Turning them into a "predicted count over contiguous units" requires a model: for example, a state-space or GAM model of haul-out counts with a haul-out correction factor, then spatial allocation using telemetry or at-sea usage maps. That model step is the place to compute uncertainty tiers.
- "Community composition of benthic invertebrates" would fall under the GEO BON **Community composition** class (Community abundance or Taxonomic diversity). EuropaBON framed benthic invertebrates as a *species distribution* EBV (marine) and an EQR EBV (freshwater). BMD's naming is therefore a reframing that would need its own specification.
- The connectivity template is the least mature: almost nothing on data collection or integration. That makes it a natural fit for a BMD modelling contribution (graph-based connectivity on Copernicus or EUNIS habitat maps).

### Gaps
- No BMD (biodiversitymeetsdata.eu) document listing the five priority EBVs or their selection rationale was found online. The user's list may come from internal milestones (the repository mentions BMD MS24–MS27 concept documents). The rationale should be taken from those.
- The D4.1 PDF content (selection criteria detail, the per-EBV metric and resolution specifications) could not be fetched: ResearchGate returned 403 and the ARPHA landing page has metadata only. The PDF link is https://preprints.arphahub.com/article/102530/download/pdf/814492.
- The full list of 84 EBVs and their selection method in the 2026 roadmap were not retrieved.
- No source links CAPTAIN (the reinforcement-learning conservation-prioritisation tool) to EBVs. It was not researched here.

## Q3. What standards and tools exist for producing EBV data cubes with uncertainty?

### Takeaway
The GEO BON standard is the **EBVCube netCDF** format: CF 1.8 + ACDD 1.3, HDF groups scenario → metric → entity, 4-D (lon, lat, time, entity). It is produced with the **ebvcube** R package and published on the **EBV Data Portal** (portal.geobon.org). The format has no dedicated uncertainty slot. Uncertainty is normally stored as an additional *metric* (e.g. mean and SD) inside the same cube. B-Cubed/GBIF **occurrence cubes** are the upstream input standard.

### Cited Findings
- **ebvcube** (CRAN) is "part of the overall EBV infrastructure and works together with the EBV Data Portal". EBV netCDFs are downloadable from portal.geobon.org. The paper describing it is Quoss et al. 2022, "Building Essential Biodiversity Variable netCDFs with the ebvcube R Package". — [CRAN ebvcube index](https://ftp.fau.de/cran/web/packages/ebvcube/index.html); [AGRIS record](https://agris.fao.org/search/fr/records/647478e379cbb2c2c1b5024a)
- **Versions and maintainer**: the refman shows version 0.6.0 dated 2026-12-15, while other mirrors list 0.5.2 or 0.5.3 (2026-05-30). The maintainer is listed as Emmanuel Oceguera Conchas. — [ebvcube refman (fau mirror)](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html); [Duke mirror](https://archive.linux.duke.edu/cran/web/packages/ebvcube/index.html)
- **Structure**: — [ebvcube refman](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)
  - Datacube paths take the form `scenario_1/metric_1/ebv_cube`.
  - With `force_4D = TRUE` (the default) each cube has the dimensions (lon, lat, time, entity); otherwise there is a 3-D cube per entity.
  - Conventions are CF 1.8 and ACDD 1.3.
  - Properties are held in the slots general, spatial, temporal, metric, scenario and ebv_cube.
- **Required metadata in `ebv_metadata`**: — [ebvcube refman](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)
  - Title, summary, source, creation date, creator and institution, licence.
  - **ebv_class and ebv_name**, which must match the allowed pairs.
  - Spatial scope and **domain** (Terrestrial / Marine / Freshwater).
  - Coverage content type, entity type and scope.
  - Time coverage, and temporal resolution as an ISO 8601 duration.
  - At least one **metric** with standard name, long name and units.
  - `ebv_create` sets the EPSG code (default 4326), extent and resolution.
- **Function list**: — [ebvcube refman](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)
  - Creation: `ebv_create`, `ebv_create_taxonomy`, `ebv_add_data`, `ebv_attribute`.
  - Access: `ebv_download`, `ebv_read`, `ebv_read_bb`, `ebv_read_shp`, `ebv_datacubepaths`, `ebv_properties`.
  - Analysis and output: `ebv_analyse`, `ebv_trend`, `ebv_map`, `ebv_resample`, `ebv_write`.
  - Uncertainty: no dedicated uncertainty field is documented. `ebv_analyse` computes SD on the fly.
- **B-Cubed / GBIF occurrence cubes** summarise occurrences along spatial, temporal and taxonomic dimensions. Under the specification, cells without occurrences are omitted, so absences must not be inferred. — [B3 cube spec (GBIF labs)](https://labs.gbif.org/~mblissett/b3-spec.html)
  - GBIF's SQL download service produces these cubes "to support EBV production" and B-Cubed indicator workflows. — [GBIF news](https://tools.gbif.org/news/5PapgYCsbHPe7UWmEQTc5a)
- **INBO (B-Cubed) work** proposes data-cube **robustness measures** and **bootstrapped confidence intervals** for indicators. — [INBO publication: Design of data and indicator robustness measures](https://www.vlaanderen.be/inbo/publicaties/design-of-data-and-indicator-robustness-measures)
- In the EuropaBON marine mammal template, the future-needs interoperability note asks to harmonise the IOC ODIS/OIH data flows with GEO BON systems (GBiOS, Bon in a Box) so that EOV and EBV data can be discovered together. — [EuropaBON EBV workflow templates](https://zenodo.org/records/10680436)

### Inferences
- For BMD, a practical pattern is one EBVCube per EBV. Each cube would hold metrics such as `abundance_mean`, `abundance_sd` (or lower and upper CI) and a categorical `confidence_tier` or data-support metric, and entities = species (e.g. *P. vitulina*, *H. grypus*). This stays within the standard, because metrics are free-form.
- An OSPAR/HELCOM seal product would use domain = Marine, spatial scope = regional (OSPAR Region II / Baltic), and temporal resolution P0001-00-00 (annual). The latter matches the counting cycle of annual harbour seal moult counts, though that cycle was not verified here.

### Gaps
- No EBVCube specification text on uncertainty conventions was retrieved. The refman points to an "EBVCube format specification repository", which was not fetched.
- The EBV Data Portal's current holdings, such as whether any species-abundance cube exists for marine mammals, were not checked.

## Q4. How have EBV workflows expressed accuracy or confidence tiers that depend on data availability?

### Takeaway
No formal GEO BON "tier" system for EBV accuracy was found. The conceptual basis is Jetz et al. (2019): resolution should match available evidence and acceptable uncertainty. Practical precedents are UK occupancy-model workflows that report annual estimates with uncertainty for thousands of species, and B-Cubed/INBO robustness metrics with bootstrapped CIs. A tiered "accuracy depending on data availability" scheme would therefore be a novel but well-grounded BMD contribution.

### Cited Findings
- Resolution should be "adjusted to represent available evidence and acceptable levels of uncertainty". — [Jetz et al. 2019](https://www.doi.org/10.1038/S41559-019-0826-1)
- A NERC-hosted paper describes a workflow that produces annual occupancy estimates, with uncertainty measures, for thousands of species. This is an EBV-style product from opportunistic data. — [NERC repository N541529](https://nora.nerc.ac.uk/id/eprint/541529/1/N541529JA.pdf) (seen only as a search snippet; details not verified)
- B-Cubed/INBO proposes robustness measures and bootstrapped confidence intervals for cube-based indicators. — [INBO](https://www.vlaanderen.be/inbo/publicaties/design-of-data-and-indicator-robustness-measures)
- **GBF monitoring framework indicator counts** were reported as 2 headline, 52 component and 110 complementary indicators. The secondary snippet was truncated, and the headline count in particular is not reliable: the Kunming-Montreal framework has many more headline indicators. — search result citing [BioScience 76(4):345](https://academic.oup.com/bioscience/article/76/4/345/8424339)
- EuropaBON templates record "Estimation & uncertainty" as an explicit row of the Modelling component for every EBV. For several priority EBVs (connectivity, freshwater habitats) that cell is empty. — [EuropaBON EBV workflow templates](https://zenodo.org/records/10680436)

### Inferences
- A defensible tier scheme for BMD could be the following:
  - **Tier 1**: a model-based EBV with full contiguous coverage and a quantified predictive SD, where structured survey data are dense (e.g. OSPAR/HELCOM seal counts plus telemetry).
  - **Tier 2**: a model-based EBV with wider intervals and coarser grain, where only partial or opportunistic data exist (OBIS/GBIF occurrence cubes with integrated SDMs).
  - **Tier 3**: presence or relative-index only, where data are too sparse. The EBV is flagged as a monitoring gap.
- Mapping per-cell data support and uncertainty directly yields the user's requested "identification of monitoring gaps", because high-SD or low-support cells are the gaps.
- **Policy hooks**:
  - Seal abundance → OSPAR M3, HELCOM seal indicators, MSFD D1 (mammals) and Habitats Directive Annex II/V Art. 17 reporting for *P. vitulina* and *H. grypus*.
  - Seagrass → the Nature Restoration Regulation (marine habitats) and MSFD D6.
  - Benthic invertebrates → MSFD D6 and WFD.
  - Freshwater habitats → WFD and Habitats Directive Annex I.
  - Connectivity → Biodiversity Strategy 2030 (TEN-N, ecological corridors) and the GBF.

  The roadmap names these policy instruments generally ([UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)). The specific EBV-to-indicator mappings above were not verified against a primary source.

### Gaps
- No primary source was found that formally defines EBV accuracy or confidence tiers.
- These were not researched in this pass: Living Planet Index/BioTIME as abundance inputs; joint SDMs (Hmsc) and integrated SDMs for abundance EBVs; specific GBF headline indicators (e.g. A.2, A.3, B.1); and the exact wording of the Nature Restoration Regulation articles.
- Verified OSPAR M3 assessment results (e.g. trends in harbour and grey seal numbers in the QSR 2023) were not retrieved. Only the guideline document link from the EuropaBON template is cited.
