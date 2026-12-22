# Research directions for essential-variable (EBV/EOV/ECV) work: monitoring gaps, data-dependent accuracy tiers, connectivity as an EV, and CAPTAIN for valuing monitoring

Status: compiled 2026-12-21. This file extends two earlier note files and does not repeat them. Where a point is already covered there, it gives a pointer.
- `docs/Research/RESEARCH-Marine_Mammel_EBV-Claude/research_notes/connectivity_freshwater_captain.md` covers EuropaBON's connectivity EBV, ProtConn/DOPA, Meff, CAPTAIN 2022 methods and numbers, the restoration (GCB) and RLHF (ERL 2026) extensions, and prioritizr/Zonation connectivity.
- `.../gaps_accuracy_bat_mapping.md` covers Santana et al. 2025 *Conserv. Lett.* gap paper, occAssess, sampbias, b3gbi bootstrap CIs, BON in a Box, EUSeaMap confidence, Isaac et al. 2020 integrated SDMs, and a proposed Tier 1/2/3 scheme.

Marking conventions:
- **[verified]**: confirmed this session from a primary or repository page.
- **[background, unverified]**: from model knowledge. Check before citing.
- "older" marks pre-2020 work that is still foundational.

---

## Q1. Identifying monitoring gaps against EV requirements

### Takeaway
"Monitoring gap" methods come in three families:
1. **Coverage/completeness indices.** These compare what has been documented with what is expected: Meyer et al. 2015/2016 inventory completeness; Map of Life's Species (Status) Information Index, a GBF component indicator; occurrence cubes with higher-taxon "effort" counts.
2. **Bias diagnostics.** Spatial, temporal, taxonomic and environmental bias (occAssess, sampbias), covered in the earlier notes.
3. **Decision-theoretic methods.** Value of information (VoI) and optimal or adaptive design. These ask whether a gap actually matters for a decision.

For a framework report, the cleanest structure is a requirement matrix: EV × required grain, revisit, taxonomic scope and measurement type, compared with available data. Score it with completeness/coverage indices, then rank the gaps that remain by VoI.

### Cited Findings
- **Meyer, Kreft, Guralnick & Jetz (2015)**, "Global priorities for an effective information basis of biodiversity distributions", *Nature Communications* 6:8221, doi:10.1038/ncomms9221 (older).
  - Defines **completeness** as the percentage of expected species richness, from expert range maps, that is documented by point records per grid cell/country.
  - Finds large gaps and biases in global vertebrate point records, especially in emerging economies.
  - Completeness is limited mainly by distance to researchers, local research funding and participation in data-sharing networks (GBIF), and less by infrastructure.
  - The strongest limiting factor is digitisation/mobilisation rather than collection.

  — [Nature Comms](https://www.nature.com/articles/ncomms9221); [PMC4569846](https://pmc.ncbi.nlm.nih.gov/articles/PMC4569846); [GBIF data-use summary](https://www.gbif.org/data-use/82948/prioritizing-gaps-and-biases-in-biodiversity-data)
- **Map of Life information indicator.** It "assesses the taxonomic, spatial, and temporal coverage of publicly available species occurrence records", combining data availability with data needs, and was developed under GEO BON.
  - Map of Life states that the Species Habitat Index (SHI), Species Protection Index (SPI) and Species (Status) Information Index were formally adopted as GBF component indicators at COP15. MoL links the information index to **Target 21** (knowledge).
  - The 2019 BIP factsheet states coverage of >35,000 terrestrial species, validated with >350 million records.
  - **Naming inconsistency:** MoL pages use both "Species Information Index (SII)" and "Species Status Information Index (SSII)". Check the exact name and number in the current GBF monitoring framework annex.

  — [MoL blog: indicators adopted in GBF](https://www.mol.org/press-media/blog/map-of-life-indicators-adopted-in-un-biodiversity-framework); [MoL COP15 blog](https://www.mol.org/press-media/blog/map-of-life-indicators-adopted-gbf); [SSII BIP factsheet 2019 (PDF)](https://cdn.mol.org/static/files/indicators/coverage/SSII_BIP_Factsheet_2019.pdf); [Species Information Index storymap](https://storymaps.arcgis.com/stories/4f2c6be8c9fd45d08ce4279574524bc4); [GBIF data-use: indicators on trends in biodiversity information](https://www.gbif.org/data-use/fXHHIep795FQT3YHijmJJ/indicators-to-support-assessment-and-decision-making-around-trends-in-biodiversity-information)
- **Occurrence cubes (B-Cubed/GBIF)** aggregate records to taxon × grid cell × time.
  - **Gridcells without occurrences must not be included**, so the cube is never read as an absence statement.
  - Sampling effort and bias are handled by **adding an occurrence count for a higher taxon (e.g. family)** as a target-group effort proxy.
  - Spec: Desmet, Oldoni, Blissett & Robertson (2023), *BISS* doi:10.3897/biss.7.110734. Concept: Oldoni et al. 2020 bioRxiv doi:10.1101/2020.03.23.983601.

  — [GBIF techdocs: data cubes](https://techdocs.gbif.org/en/data-use/data-cubes); [B-Cubed cube specification](https://b-cubed-eu.github.io/astro-docs/specs/occurrence-cube); [GBIF occurrence cubes](https://www.gbif.org/occurrence-cubes)
- **Value of information (VoI) for monitoring.**
  - **Maxwell et al. (2015)**, J. Appl. Ecol., "How much is new information worth? Evaluating the financial benefit of resolving management uncertainty". In the koala case, new information on survival, fecundity and habitat-mortality effects "will do little to improve koala management". VoI is highest when it is unclear which action is most cost-efficient. — [USGS record](https://pubs.usgs.gov/publication/70138833)
  - **Bennett et al. (2018)**, J. Appl. Ecol. Frames VoI as the tool for choosing monitoring strategies when money and time are limited. — [PDF](https://gilbert.eeb.utoronto.ca/files/2019/11/Bennett_et_al-2018-Journal_of_Applied_Ecology.pdf)
  - **Bolam et al. (2019)**, "Using the value of information to improve conservation decision making". Review, with Runge as co-author; notes VoI use in conservation is "at an early stage". — [USGS record](https://pubs.usgs.gov/publication/70202936)
- **EuropaBON's quantified gap analysis** (Santana et al. 2025, *Conserv. Lett.* doi:10.1111/conl.13134) is summarised in the earlier notes. It is the most direct precedent for "gaps against EV requirements" in Europe.

### Inferences
- **A three-layer gap method (proposal).**
  1. **Requirement layer.** From EV specification sheets (EuropaBON EBV descriptions, GOOS EOV specification sheets, GCOS ECV requirements tables), take the required spatial resolution, temporal revisit, taxonomic scope and measurement type.
  2. **Availability layer.** Per cell/unit and period:
     - occurrence cube counts plus a target-group effort count;
     - Meyer-type completeness (observed ÷ expected richness from range maps or SDM stacks);
     - Chao/iNEXT sample coverage;
     - presence of structured surveys (counts, presence-absence);
     - remote-sensing revisit and cloud-free frequency.
  3. **Shortfall score.** Requirement minus availability, in each dimension.
- **Prioritising which gaps to fill.** Rank gaps by VoI. A gap matters only if filling it could change a management or reporting decision, for example GES/FCS status crossing a threshold. CAPTAIN-style simulation (Q4) is one way to estimate this.
- **Marine.** OBIS supports the same cube logic (taxon × H3 or grid × year), but I did not verify an OBIS-native "gap analysis" product this session.

### Gaps
- I could not extract the exact SSII formula from the PDF (binary only); grid resolution and stewardship weighting are unverified. **[background, unverified]:** SSII is computed per species as the share of the expected range (from MoL range/habitat maps) with recent occurrence records at a set grid, aggregated to country with national stewardship weighting.
- **[background, unverified]** Further sources I did not check:
  - Meyer et al. 2016, *Ecology Letters* 19:992–1006, "Multidimensional biases, gaps and uncertainties in global plant occurrence information", doi:10.1111/ele.12624.
  - KnowBR (Lobo et al. 2018, *Ecol. Indic.*): inventory completeness from accumulation curves.
  - iNEXT (Hsieh, Ma & Chao 2016, *MEE* doi:10.1111/2041-210X.12613).
- **[background, unverified]** Runge, Converse & Lyons (2011), "Which uncertainty? Using expert elicitation and expected value of information to design an adaptive program", *Biol. Conserv.* 144:1214–1223, doi:10.1016/j.biocon.2010.12.020. Only its citation appeared in search results.
- **[background, unverified]** Bennett et al. 2018 full title and DOI: "When to monitor and when to act: value of information theory for multiple management units and limited budgets", doi:10.1111/1365-2664.13132. I saw only the PDF; check the title and DOI. Maxwell et al. 2015 DOI believed to be 10.1111/1365-2664.12373 (unverified).
- **Not researched this session:**
  - Bayesian experimental and adaptive sampling design for EVs (e.g. spatially balanced designs, GRTS, expected-information-gain site selection);
  - Map of Life's current SII values for EU countries.

---

## Q2. Computing EVs with accuracy levels that depend on data availability

### Takeaway
No IPCC-style Tier 1/2/3 standard for EBVs was found (as in the earlier notes). Operational biodiversity indicators already behave as de facto tiers:
- **Tier 1, model-only proxy:** BII from PREDICTS land-use models; SHI from range × habitat models.
- **Tier 2, models refined with occurrences:** SHI/SPI habitat-suitable ranges validated with points.
- **Tier 3, structured monitoring:** integrated models and survey-based trends.

The data-availability tiers can be made explicit by:
- (a) recording which data classes went into each cell's estimate;
- (b) propagating uncertainty (bootstrap, ensemble, posterior) into the EV cube as an extra layer or band;
- (c) setting fit-for-purpose thresholds on that uncertainty, e.g. "status assessable only if the CI does not span the threshold", OSPAR-style.

### Cited Findings
- **Biodiversity Intactness Index (BII).** Newbold et al. (2016), "Has land use pushed terrestrial biodiversity beyond the planetary boundary? A global assessment", *Science* 353:288–291, doi:10.1126/science.aaf2201 (older).
  - BII is modelled from the PREDICTS database: about 2.38 million records in the supplement.
  - Fixed effects are land use, land-use intensity, human population density and distance to road.
  - BII is estimated beyond the proposed boundary across 58.1% of land, which holds 71.4% of the human population.
  - The authors caution that the boundary may not be meaningful at scales much smaller than biomes. This is an example of a scale-dependent fitness-for-purpose limit.

  — [PubMed 27418509](https://pubmed.ncbi.nlm.nih.gov/27418509/); [UCL accepted version](https://discovery-pp.ucl.ac.uk/id/eprint/1503860)
- **Species Habitat Index (SHI)** tracks change in the "size, connectivity and quality" of species habitats, annually across tens of thousands of terrestrial vertebrates.
  - Inputs are expert ranges, habitat preferences, environmental layers and occurrence points, combined into habitat-suitable range maps.
  - **Species Protection Index (SPI)** is built from species-level Species Protection Scores: protected share of the habitat-suitable range compared with the share needed. The cited WDPA version is January 2024.

  — [MoL SHI](https://mapoflife.ai/org/indicators/shi); [MoL SPI](https://mapoflife.ai/resources/indicators/species-protection-index); [MoL SPI background](https://mol.org/indicators/protection/background); [SPI BIP factsheet 2021](https://cdn.mol.org/static/files/indicators/protection/SPI_BIP_Factsheet_2021.pdf)
- **Jetz et al. (2022)**, "Include biodiversity representation indicators in area-based conservation targets", *Nat. Ecol. Evol.* 6:123–126, doi:10.1038/s41559-021-01620-y. GEO BON cites it as the rationale for SPI-type representation indicators. I did not read the full text. — [GEO BON](https://geobon.org/?p=11817)
- **Ways to raise accuracy with data, covered in the earlier notes:**
  - integrated SDMs (Isaac et al. 2020, *TREE* doi:10.1016/j.tree.2019.08.006);
  - b3gbi cube-level bootstrap CIs;
  - EUSeaMap minimum-of-components confidence;
  - OSPAR "inconclusive if CI spans threshold";
  - Art. 17 "type of estimate" and "quality of extrapolation" fields.

### Inferences
- **A proposed tier definition for a framework report** (not a published standard).
  - **Tier 1 (model/proxy).** The EV is inferred from pressure or habitat models with no local biodiversity observations, e.g. BII-type, SHI-type, or SDM suitability without recent points. Report the model's out-of-sample error and treat the result as indicative only.
  - **Tier 2 (opportunistic data).** Occurrence cubes plus bias correction (target-group effort, occupancy-detection or iSDM), with bootstrap or ensemble CIs. Report completeness/coverage per cell, from Q1.
  - **Tier 3 (structured monitoring).** Designed surveys, abundance counts, or telemetry integrated with Tier 2 data. Credible intervals support status and trend assessment against thresholds.
- **Encoding tiers in EBV cubes.** The netCDF EBV cube standard (ebvcube; EBV Data Portal) has a metric dimension. Uncertainty and tier could be stored either as additional metrics (e.g. "SD", "tier code", "n records") or as separate cubes. I did not confirm how routinely portal datasets do this (see Gaps).
- **Fit-for-purpose thresholds** are best defined per use:
  - trend detection: minimum detectable change at a given power;
  - status: CI must not span the threshold;
  - mapping: user's/producer's accuracy of at least X% per class.

  They should not be a single global accuracy number.

### Gaps
- Not verified: whether the GEO BON EBV Data Portal or ebvcube formally defines uncertainty metrics or layers.
- Not verified: PREDICTS-based BII uncertainty products, e.g. the NHM Biodiversity Trends Explorer with CIs.
- Not verified: SHI/SPI uncertainty reporting.
- No published "IPCC-tier for biodiversity" source was found. Treat the tier scheme as a proposal.

---

## Q3. Habitat connectivity as an EV

### Takeaway
Connectivity has two policy-grade global benchmarks:
- **Structural:** Ward et al. 2020. 9.7% of the PA network is connected via intact land.
- **Graph/probabilistic:** Saura et al. 2018, ProtConn. 7.5% of land is protected and connected, against 14.7% protected.

There is also a functional, movement-based one: Brennan et al. 2022, the Protected Area Isolation (PAI) index. CBD documents cite PAI and ProNet as further Target 3 connectivity indicators (see the earlier notes).

The tool stack is mature:
- graph metrics: Conefor PC/IIC/ECA, Makurhini, graph4lg, Graphab;
- landscape structure: landscapemetrics;
- circuit theory: Circuitscape.jl, Omniscape.jl;
- least-cost methods: Linkage Mapper, gdistance;
- marine Lagrangian dispersal: OceanParcels;
- river dendritic indices: DCI; barrier data from the AMBER atlas; free-flowing rivers (Grill et al. 2019, in the earlier notes).

The open framework question is which of structural, functional (species-guild) and potential connectivity the EV should be. The EuropaBON candidate EBV "Connectivity of terrestrial ecosystem habitat types" sits in the Ecosystem structure class.

### Cited Findings
- **Saura et al. (2018)**, "Protected area connectivity: Shortfalls in global targets and country-level priorities", *Biological Conservation* 219:53–67, doi:10.1016/j.biocon.2017.12.020.
  - First global assessment of the connectivity element of Aichi Target 11: 7.5% of land is protected and connected, against 14.7% protected; about one third of countries meet the target.
  - Introduces **ProtConnBound**, which excludes isolation caused by sea or foreign land.
  - Classifies each country's priority into one of five types: more coverage; strategic designation; keeping unprotected land permeable; coordinated management of neighbouring PAs; transnational coordination.

  — [PubMed 29503460](https://pubmed.ncbi.nlm.nih.gov/29503460/); [PMC5825384](https://pmc.ncbi.nlm.nih.gov/articles/PMC5825384); [Aston PDF](https://publications.aston.ac.uk/id/eprint/42277/1/1_s2.0_S0006320717312284_main.pdf)
- **Saura et al. (2019)**, *Biological Conservation* 238. Trends suggested the global PA connectivity targets would not be met by 2020. — referenced in the same search results ([JRC/PubMed cluster](https://pubmed.ncbi.nlm.nih.gov/29503460/)). Exact title and DOI are in Gaps.
- **Ward et al. (2020)**, "Just ten percent of the global terrestrial protected area network is structurally connected via intact land", *Nature Communications* 11:4563, doi:10.1038/s41467-020-18457-x, CC BY 4.0.
  - About 40% of land is intact, but only **9.7%** of the terrestrial PA network is structurally connected; the average per country is 11%.
  - Only nine countries have both more than 17% protected and more than 50% connectivity.
  - Uses a high-resolution human pressure map; data on Dryad.

  — [PMC7486388](https://pmc.ncbi.nlm.nih.gov/articles/PMC7486388); [UvA news](https://www.uva.nl/en/shared-content/faculteiten/en/faculteit-der-natuurwetenschappen-wiskunde-en-informatica/news/2020/09/only-10-percent-of-worlds-protected-nature-areas-are-connected-threatening-biodiversity.html)
- **Brennan, Naidoo, Greenstreet, Mehrabi, Ramankutty & Kremen (2022)**, "Functional connectivity of the world's protected areas", *Science* 376(6597), published 2 June 2022.
  - Uses mammal-movement-based circuit/flow modelling and introduces the **Protected Area Isolation (PAI) index**.
  - 71% of key unprotected movement areas overlap global biodiversity priority areas; a UBC summary says about 70%.
  - Halving the human footprint raises potential movement between PAs by about 28%, or about 43% combined with larger PAs.
  - Validated with independent GPS-collar data.
  - One press page cites *Science* 377:1101–1104. The indexed record gives volume 376, which is preferred.

  — [CU Boulder VIVO](https://vivo.colorado.edu/display/pubid_327643); [bioRxiv preprint](https://www.biorxiv.org/content/10.1101/2021.08.16.456503.full.pdf); [Zenodo data](https://zenodo.org/record/6473365); [CU news](https://www.colorado.edu/today/2022/06/06/preserving-corridors-between-protected-lands-key-protecting-wildlife-study-shows)
- **Omniscape.jl.** Landau, Shah, Anantharaman & Hall (2021), *JOSS* 6(57):2829, doi:10.21105/joss.02829.
  - Implements the omnidirectional (coreless) Omniscape algorithm of McRae et al. 2016, built on **Circuitscape.jl**.
  - Circuitscape.jl is described in Anantharaman et al. 2020 (JuliaCon Proc.) and Hall et al. 2021 (*Land*).

  — [JOSS](https://joss.theoj.org/papers/10.21105/joss.02829); [Omniscape docs](https://docs.circuitscape.org/Omniscape.jl/stable); [NAU record, Circuitscape in Julia](https://experts.nau.edu/en/publications/circuitscape-in-julia-empowering-dynamic-approaches-to-connectivi/)
- **Belletti et al. (2020)**, "More than one million barriers fragment Europe's rivers", *Nature* 588:436–441, doi:10.1038/s41586-020-3005-2. This is the AMBER Barrier Atlas.
  - At least 1.2 million instream barriers in 36 countries; mean density 0.74 per km.
  - About 68% are lower than 2 m.
  - Field surveys of 147 rivers show existing records under-count barriers by about 61%.
  - Unfragmented rivers remain in the Balkans, the Baltics, parts of Scandinavia and southern Europe.
  - **Note:** a JRC repository version gives 72%, 0.75/km and roughly 100% under-count. Use the *Nature* figures.

  — [PubMed 33328667](https://pubmed.ncbi.nlm.nih.gov/33328667/); [Nature](https://www.nature.com/articles/s41586-020-3005-2); [JRC121139](https://publications.jrc.ec.europa.eu/repository/handle/JRC121139)
- **ProtConn via DOPA REST.**
  - Country-level ProtConn is available through the DOPA REST service `get_dopa_country_all_inds`, which returns all indicators in JSON. An optional `country_code` parameter narrows it to one country; field `protconn`; 10 km median dispersal distance.
  - The service version path (e.g. `dopa_42`) changes between DOPA releases.
  - The rdopa R wrapper warns that the API is in flux.

  — [DOPA data and maps](https://dopa.jrc.ec.europa.eu/dopa/data-and-maps); [DOPA services terms](https://dopa-services.jrc.ec.europa.eu/services/terms); [JRC DOPA download services](https://data.jrc.ec.europa.eu/dataset/jrc-dopa-download-services); [rdopa source](https://rdrr.io/github/ropensci/rdopa/src/R/country.R); [BIOPAMA ProtConn page](https://testdelta.biopama.org/fr/node/23517)
- **SHI explicitly includes habitat "connectivity"** alongside size and quality, so connectivity already enters a GBF species-level indicator — [MoL SHI](https://mapoflife.ai/org/indicators/shi)

### Inferences
- **Recommended framing of a connectivity EV.**
  - (a) **Structural connectivity** per ecosystem type: ECA, PC or Meff from habitat or ecosystem-extent EBV maps. It is cheap, repeatable and RS-based (CLC+ Backbone, Copernicus HRLs).
  - (b) **Functional connectivity** for a few dispersal guilds: PC/ECA at several dispersal distances, and/or Omniscape current density from resistance surfaces. Sensitivity across dispersal distance is the uncertainty band.
  - (c) **Policy derivatives**: ProtConn and PAI for Target 3.
  - Marine:
    - (d) larval or propagule **potential connectivity matrices** from Lagrangian simulations (OceanParcels on CMEMS currents), summarised as graph metrics per MPA network;
    - (e) **river connectivity**: DCI and CSI using AMBER barriers. Barrier records under-count by about 61%, which is a known accuracy issue that links to Q2.
- **Validation tiers for connectivity** mirror Q2:
  - Tier 1: structural metric only.
  - Tier 2: functional metric with literature dispersal parameters.
  - Tier 3: validated with telemetry (as Brennan et al. did with GPS collars) or landscape genetics.

### Gaps
- **[background, unverified]** Source details not checked this session:
  - Saura & Pascual-Hortal 2007 (PC index), *Landsc. Urban Plan.* 83:91–103, doi:10.1016/j.landurbplan.2007.03.005.
  - Saura & Torné 2009 (Conefor Sensinode 2.2), *Environ. Model. Softw.* 24:135–139, doi:10.1016/j.envsoft.2008.05.005.
  - Pascual-Hortal & Saura 2006 (IIC), *Landsc. Ecol.* 21:959–967.
  - McRae et al. 2008, "Using circuit theory to model connectivity in ecology, evolution, and conservation", *Ecology* 89:2712–2724, doi:10.1890/07-1861.1.
  - Cote et al. 2009 (DCI), *Landsc. Ecol.* 24:101–113, doi:10.1007/s10980-008-9283-y.
  - Savary et al. 2021 (graph4lg), *Methods Ecol. Evol.* doi:10.1111/2041-210X.13530.
  - Hesselbarth et al. 2019 (landscapemetrics), *Ecography* 42:1648–1657, doi:10.1111/ecog.04617.
  - Delandmeter & van Sebille 2019 (Parcels v2), *Geosci. Model Dev.* 12:3571, doi:10.5194/gmd-12-3571-2019.
  - Makurhini (Godínez-Gómez & Correa Ayram, R package on GitHub).
  - Saura et al. 2019, "Global trends in protected area connectivity from 2010 to 2018", *Biol. Conserv.* 238:108183, doi:10.1016/j.biocon.2019.07.028.
- My DCI/AMBER search returned irrelevant results; only Belletti 2020 was verified.
- Not verified: the official GBF headline or component indicator status of "ecosystem connectivity" under Goal A/Target 2 beyond ProtConn and the PAI/ProNet mentions in the earlier notes.

---

## Q4. CAPTAIN as a tool to value monitoring

### Takeaway
CAPTAIN is a useful vehicle for the value of monitoring because it embeds monitoring as an explicit policy choice: one-time vs recurrent, full abundance vs presence-only "citizen science", with error rates. It then measures the difference in biodiversity outcomes. That difference is an empirical, simulation-based VoI.

The 2022 results, detailed in the earlier notes, are:
- full recurrent monitoring: about +35% species protected vs random;
- citizen-science recurrent: about +32%;
- one-time simple: about +22%.

Code is active in 2026. The GitHub organisation `captain-project` holds `captain3`, a v3 preview updated in December 2026, plus `captain2`, example data and notebooks.

Proposed analysis: run CAPTAIN while systematically degrading EV inputs by tier (Q2) and by monitoring gaps (Q1). The marginal outcome gain per unit monitoring cost is the value of monitoring. Compare with classic VoI (Maxwell 2015; Bennett 2018) and with static prioritisers (Marxan, Zonation 5, prioritizr), which cannot value monitoring dynamically.

### Cited Findings
- **Silvestro, Goria, Sterner & Antonelli (2022)**, "Improving biodiversity protection through artificial intelligence", *Nature Sustainability* 5:415–424, doi:10.1038/s41893-022-00851-6.
  - Reinforcement-learning spatial prioritisation that "consistently outperforms available state-of-the-art software" on simulated and empirical data.
  - Quantifies cost–benefit trade-offs of area vs biodiversity protection.

  — [Nature Sustainability](https://www.nature.com/articles/s41893-022-00851-6); [RePEc](https://ideas.repec.org/a/nat/natsus/v5y2022i5d10.1038_s41893-022-00851-6.html)
- **Code**, GitHub org `captain-project`, as of December 2026:
  - `captain-project`: original Python package; last updated December 2023; README links a LICENSE.md.
  - `captain2`: v2, in development; updated September 2025.
  - `example_data_captain2`: updated February 2026.
  - `captain3`: "preview of the upcoming v3 release"; updated 12 December 2026.
  - `notebooks`: Jupyter tutorials.
  - `captain-app`: desktop GUI, MIT.
  - `captain-project.github.io`: website.
  - The org page itself does not describe monitoring policies; they are documented in the papers.

  — [github.com/captain-project](https://github.com/captain-project)
- **Madagascar application.** The empirical case used endemic-tree data. The application was led by H. Ralimanana (RBG Kew / Kew Madagascar Conservation Centre).
  - Related review: Ralimanana et al. (2022), "Madagascar's extraordinary biodiversity: Threats and opportunities", *Science* doi:10.1126/science.adf1466. The PA network covers 10.4% of the land, at least part of the range of most native vertebrates and 67.7% of plants; 97.7% of threatened vertebrates and 79.6% of threatened plants occur in at least one PA.
  - The search snippets did not confirm that the *Science* review itself reports CAPTAIN results.

  — [AIhub article by Silvestro](https://aihub.org/?p=14767); [NORA accepted MS](https://nora.nerc.ac.uk/id/eprint/536855/); [Bangor record](https://research.bangor.ac.uk/en/publications/madagascars-extraordinary-biodiversity-threats-and-opportunities/)
- **Follow-ups, 2025–2026.**
  - *New Zealand marine spatial planning proof-of-concept* (Guevara, Rowden & Silvestro): One Ocean Science Congress 2025 abstract. CAPTAIN placement can "change drastically" compared with current MPAs. Conference abstract only. — [OOS2025-857](https://meetingorganizer.copernicus.org/OOS2025/OOS2025-857.html)
  - *"Beyond Expected Value: PPO with Distributional Critics for Systematic Conservation Planning"*: replaces Evolution Strategies with PPO; tested on New Zealand marine data; comparable or better outcomes at a fraction of the training cost. Listed at NeurIPS 2026. **Verify:** the arXiv ID looks unusual and there are two NeurIPS listings. — [NeurIPS 2026](https://neurips.cc/virtual/2026/173500); [arXiv 2611.32948](https://arxiv.org/pdf/2611.32948)
  - Restoration (GCB, doi:10.1111/gcb.71165) and RLHF (ERL 2026) extensions are in the earlier notes. — [EcoEvoRxiv RLHF preprint](https://ecoevorxiv.org/repository/object/10866/download/25388/)
- **Related RL-for-conservation work** (Boettiger lab):
  - "Deep Reinforcement Learning for Conservation Decisions" (arXiv 2106.08272);
  - conservation-gym environments;
  - the rl4greencrab monitoring and removal allocation repo.

  These are alternative open RL environments for monitoring and action trade-offs. — [arXiv 2106.08272](https://arxiv.org/abs/2106.08272); [conservation-gym](https://boettiger-lab.github.io/conservation-gym); [rl4greencrab](https://www.github.com/boettiger-lab/rl4greencrab)
- **VoI literature to anchor "value of monitoring"**: Maxwell et al. 2015, Bennett et al. 2018 and Bolam et al. 2019, cited in Q1.

### Inferences
- **"Value of monitoring" experiment design** (proposal; no published CAPTAIN study optimises monitoring allocation itself).
  1. Fix a budget and simulator, or an empirical landscape seeded with EV cubes: abundance, habitat extent, connectivity as dispersal.
  2. Run policies trained and evaluated under monitoring scenarios that mirror EV tiers:
     - none or one-time Tier 1 (model proxy);
     - recurrent presence-only Tier 2 (citizen science / occurrence cubes);
     - recurrent abundance Tier 3 (structured surveys);
     - plus spatial gaps, with monitoring only in currently well-sampled cells per Q1 completeness maps.
  3. **Value of monitoring** = Δ(species loss avoided, or PD, or the EV-derived indicator) ÷ Δ(monitoring cost).

  This gives a simulation-based expected VoI that can be compared with analytic VoI (Bennett et al. 2018).
- **Extension.** Make *monitoring allocation* the action space: the agent chooses where and when to survey, with protection fixed or co-optimised. This links directly to optimal monitoring design.
- **Comparators.** Marxan, Zonation 5 (Moilanen et al. 2022) and prioritizr give static solutions. They can be re-run on data of different tiers to estimate a "static VoI": how much the solution and its outcome change when better data are used.
- **Caveats.**
  - CAPTAIN gains are mostly simulation-based.
  - The original simulator targets sessile organisms.
  - v3 is a preview, so its API may change.

### Gaps
- I could not confirm the licence type of `captain-project`/`captain3`, or whether v3 adds monitoring-allocation or connectivity features. The repo READMEs were not opened individually.
- No 2023–2024 peer-reviewed CAPTAIN application paper was found beyond the 2022 paper, the Madagascar work and the 2025–2026 items above.
- **[background, unverified]** Comparator references:
  - Moilanen et al. 2022, "Novel methods for spatial prioritization with applications in conservation, land use planning and ecological impact avoidance", *Methods Ecol. Evol.* 13:1062–1072, doi:10.1111/2041-210X.13819 (Zonation 5).
  - Ball, Possingham & Watts 2009, Marxan chapter, in *Spatial Conservation Prioritisation* (OUP).
  - Hanson et al., prioritizr, CRAN; a 2025 *Conservation Biology* paper. Check the citation.

---

## Datasets
- **GBIF occurrence data and species occurrence cubes** (taxon × grid × time; CC0/CC BY/CC BY-NC per record) — https://www.gbif.org/occurrence-cubes ; spec https://b-cubed-eu.github.io/astro-docs/specs/occurrence-cube
- **OBIS occurrence data** (marine; CC0/CC BY/CC BY-NC) — https://obis.org [background]
- **Map of Life indicators** (SHI, SPI, SII/SSII per species and country) — https://mol.org/indicators ; https://mapoflife.ai/org/indicators/shi
- **PREDICTS database** (local biodiversity × land use; NHM data portal) and BII layers [background; NHM Data Portal]
- **WDPA / Protected Planet** (PA boundaries; used by ProtConn and SPI; non-commercial terms) [background]
- **JRC DOPA ProtConn** per country, ecoregion and year — https://dopa.jrc.ec.europa.eu/dopa/data-and-maps
- **Ward et al. 2020 connectivity data** (Dryad; CC BY 4.0) — via https://pmc.ncbi.nlm.nih.gov/articles/PMC7486388
- **Brennan et al. 2022 PA functional connectivity data** (Zenodo) — https://zenodo.org/record/6473365
- **AMBER Barrier Atlas** (European instream barriers) — via https://www.nature.com/articles/s41586-020-3005-2 [AMBER portal URL not verified]
- **Free-flowing rivers (Grill et al. 2019)** — see earlier notes; doi:10.1038/s41586-019-1111-9
- **Copernicus Land HRLs / CLC+ Backbone** (habitat and resistance inputs for structural connectivity) — https://land.copernicus.eu [background]
- **Madagascar endemic trees dataset** (CAPTAIN empirical case) — see Silvestro et al. 2022 supplementary material [not opened]

## URLs / data portals / software
- CAPTAIN: https://github.com/captain-project (repos captain3, captain2, example_data_captain2, notebooks, captain-app); https://www.captain-project.net ; PyPI `captain-project`
- Circuitscape.jl / Omniscape.jl docs: https://docs.circuitscape.org/Omniscape.jl/stable
- Conefor: http://www.conefor.org [background]. Makurhini (R, GitHub, connectscape) [background]. graph4lg (CRAN) [background]. landscapemetrics (CRAN) [background]. Linkage Mapper: https://linkagemapper.org [background]. Graphab: https://sourcesup.renater.fr/www/graphab [background]
- OceanParcels: https://oceanparcels.org [background]
- prioritizr: https://prioritizr.net ; Zonation 5: https://zonationteam.github.io/Zonation5 [background]; Marxan: https://marxansolutions.org [background]
- B-Cubed b3gbi / dubicube (R), occAssess, sampbias — see earlier notes
- iNEXT (R) [background]
- RL-for-conservation environments: https://boettiger-lab.github.io/conservation-gym
- GEO BON BON in a Box: https://boninabox2.geobon.org (ProtConn pipeline; see earlier notes)

## APIs and web services
| Service | Endpoint | Returns | Access / licence |
|---|---|---|---|
| GBIF Occurrence API | `https://api.gbif.org/v1/occurrence/search` [background] | JSON occurrence records and facets (counts by year/country/taxon, used for completeness and effort) | Open, no key needed for search; downloads need a free account. Data CC0/CC BY/CC BY-NC per dataset |
| GBIF cube SQL download | GBIF SQL download API (`/v1/occurrence/download/request/sql`) per [GBIF techdocs](https://techdocs.gbif.org/en/data-use/data-cubes) | Occurrence cube CSV (taxon × grid × time, with optional uncertainty and higher-taxon counts) | Free GBIF account. Exact endpoint path not verified |
| OBIS API | `https://api.obis.org/v3/occurrence` [background] | JSON marine occurrences and stats | Open |
| JRC DOPA REST | `rest-services.jrc.ec.europa.eu/services/d6dopa/dopa_42/get_dopa_country_all_inds?format=json&country_code=…` (version segment changes; per search snippets) | JSON country indicators incl. `protconn` (10 km) | Open; terms at https://dopa-services.jrc.ec.europa.eu/services/terms . Confirm the path in the live directory |
| BIOPAMA API | `https://api.biopama.org/` (e.g. `api_protconn_ts`) | ProtConn time series for ACP countries | Open; per BIOPAMA pages |
| Map of Life | No public documented REST API found; dashboards at https://mol.org/dashboard/documentation | Indicator values via web dashboards / downloads | Terms per MoL; API not verified |

## References
- Belletti B, et al. (2020) More than one million barriers fragment Europe's rivers. *Nature* 588:436–441. https://doi.org/10.1038/s41586-020-3005-2
- Bennett JR, et al. (2018) [VoI for monitoring decisions]. *J. Appl. Ecol.* PDF: https://gilbert.eeb.utoronto.ca/files/2019/11/Bennett_et_al-2018-Journal_of_Applied_Ecology.pdf (title and DOI 10.1111/1365-2664.13132 unverified)
- Bolam FC, et al. (2019) Using the value of information to improve conservation decision making. *Biol. Rev.* (journal per background). https://pubs.usgs.gov/publication/70202936
- Brennan A, Naidoo R, Greenstreet L, Mehrabi Z, Ramankutty N, Kremen C (2022) Functional connectivity of the world's protected areas. *Science* 376(6597). https://vivo.colorado.edu/display/pubid_327643 (DOI likely 10.1126/science.abl8974, unverified)
- Desmet P, Oldoni D, Blissett M, Robertson T (2023) Specification for species occurrence cubes and their production. *BISS* 7:e110734. https://doi.org/10.3897/biss.7.110734
- Isaac NJB, et al. (2020) Data integration for large-scale models of species distributions. *TREE* 35:56–67. https://doi.org/10.1016/j.tree.2019.08.006
- Jetz W, et al. (2022) Include biodiversity representation indicators in area-based conservation targets. *Nat. Ecol. Evol.* 6:123–126. https://doi.org/10.1038/s41559-021-01620-y
- Landau VA, Shah VB, Anantharaman R, Hall KR (2021) Omniscape.jl: Software to compute omnidirectional landscape connectivity. *JOSS* 6(57):2829. https://doi.org/10.21105/joss.02829
- Maxwell SL, et al. (2015) How much is new information worth? Evaluating the financial benefit of resolving management uncertainty. *J. Appl. Ecol.* 52:12–20. https://pubs.usgs.gov/publication/70138833 (DOI 10.1111/1365-2664.12373 unverified)
- McRae BH, et al. (2008) Using circuit theory to model connectivity in ecology, evolution, and conservation. *Ecology* 89:2712–2724. https://doi.org/10.1890/07-1861.1 [background]
- Meyer C, Kreft H, Guralnick R, Jetz W (2015) Global priorities for an effective information basis of biodiversity distributions. *Nat. Commun.* 6:8221. https://doi.org/10.1038/ncomms9221
- Meyer C, Weigelt P, Kreft H (2016) Multidimensional biases, gaps and uncertainties in global plant occurrence information. *Ecol. Lett.* 19:992–1006. https://doi.org/10.1111/ele.12624 [background]
- Moilanen A, et al. (2022) Novel methods for spatial prioritization with applications in conservation, land use planning and ecological impact avoidance. *Methods Ecol. Evol.* 13:1062–1072. https://doi.org/10.1111/2041-210X.13819 [background]
- Newbold T, et al. (2016) Has land use pushed terrestrial biodiversity beyond the planetary boundary? A global assessment. *Science* 353:288–291. https://doi.org/10.1126/science.aaf2201
- Oldoni D, et al. (2020) Occurrence cubes: a new paradigm for aggregating species occurrence data. bioRxiv. https://doi.org/10.1101/2020.03.23.983601
- Quintero Ossa, Silvestro, Rudd-Jones, Perez-Ortiz (2026) Beyond Expected Value: PPO with Distributional Critics for Systematic Conservation Planning. arXiv/NeurIPS 2026. https://arxiv.org/pdf/2611.32948 (verify)
- Ralimanana H, et al. (2022) Madagascar's extraordinary biodiversity: Threats and opportunities. *Science* 378:eadf1466. https://doi.org/10.1126/science.adf1466
- Runge MC, Converse SJ, Lyons JE (2011) Which uncertainty? Using expert elicitation and expected value of information to design an adaptive program. *Biol. Conserv.* 144:1214–1223. https://doi.org/10.1016/j.biocon.2010.12.020 [background]
- Santana J, et al. (2025) Large biodiversity monitoring gaps remain across Europe. *Conserv. Lett.* 18:e13134. https://doi.org/10.1111/conl.13134
- Saura S, Bertzky B, Bastin L, Battistella L, Mandrici A, Dubois G (2018) Protected area connectivity: Shortfalls in global targets and country-level priorities. *Biol. Conserv.* 219:53–67. https://doi.org/10.1016/j.biocon.2017.12.020
- Saura S, et al. (2019) Global trends in protected area connectivity from 2010 to 2018. *Biol. Conserv.* 238:108183. https://doi.org/10.1016/j.biocon.2019.07.028 [title and DOI background]
- Saura S, Torné J (2009) Conefor Sensinode 2.2. *Environ. Model. Softw.* 24:135–139. https://doi.org/10.1016/j.envsoft.2008.05.005 [background]
- Silvestro D, Goria S, Sterner T, Antonelli A (2022) Improving biodiversity protection through artificial intelligence. *Nat. Sustain.* 5:415–424. https://doi.org/10.1038/s41893-022-00851-6
- Ward M, et al. (2020) Just ten percent of the global terrestrial protected area network is structurally connected via intact land. *Nat. Commun.* 11:4563. https://doi.org/10.1038/s41467-020-18457-x
