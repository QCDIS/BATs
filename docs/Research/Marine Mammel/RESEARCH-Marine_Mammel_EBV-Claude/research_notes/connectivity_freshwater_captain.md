# Connectivity of terrestrial habitats, distribution of freshwater habitats, and CAPTAIN (BMD EBV priorities)

Research date: 2026-12-18. Europe focus. Roughly 19 search/fetch calls. Several primary pages would not load: the EuropaBON per-EBV wiki pages (they redirect to the wiki index), the GCB journal page (403), PyPI (JS error), the JYX ProtConn paper (503) and the Nature Sustainability PDF (too large). Those gaps are listed under each question.

## 1. EBV "Connectivity of terrestrial ecosystem habitat types": definitions, metrics, tools, data, policy links, accuracy and gaps

### Takeaway
The BMD EBV name comes word for word from the EuropaBON EBV list (Terrestrial > Ecosystem structure). It sits beside "Ecosystem distribution of terrestrial EUNIS Habitats", so in practice it would be built on top of the habitat distribution EBV. The main policy hook is ProtConn: a graph metric based on PC and ECA that the CBD has approved as a component indicator for GBF Target 3, with results served by JRC DOPA. EEA's effective mesh size (Meff) is the established fragmentation indicator for the European landscape.

### Cited Findings
- EuropaBON lists four terrestrial "Ecosystem structure" EBVs: Vertical structure of vegetation; Ecosystem distribution of terrestrial EUNIS Habitats; **Connectivity of terrestrial ecosystem habitat types**; Standing and lying deadwood — [EuropaBON EBV-Descriptions wiki, Terrestrial Ecosystem structure](https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure)
- The EuropaBON wiki holds "all 84 EBV definitions" in a Master EBV List and uses an ID coding system. It was last edited 30 Apr 2024 — [EuropaBON EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki) ; [Master EBV List](https://github.com/EuropaBON/EBV-Descriptions/wiki/Master-EBV-List)
- GEO BON's six EBV classes are genetic composition, species populations, species traits, community composition, ecosystem structure and ecosystem function. The GEO BON ecosystem-structure EBVs are Live cover fraction, Ecosystem distribution (area or probability of occurrence of ecosystem types, either presence/absence or probabilistic model output) and Ecosystem vertical profile — [GEO BON, What are EBVs](https://geobon.org/ebvs/what-are-ebvs/) ; [GEO BON EBV classes](https://geobon.org/iframe/EBV-classes/index.html) ; [EuropaBON generic glossary](https://github-wiki-see.page/m/EuropaBON/EBV-Descriptions/wiki/generic-glossary)
- GEO BON's current list has no separate "connectivity" EBV. The older candidate EBV "Ecosystem extent and fragmentation" defined fragmentation as "the spatial pattern and connectivity of ecosystem occurrences on the landscape". The GlobDiversity project produced an RS-enabled fragmentation EBV — [USGS, Ecosystem extent and fragmentation](https://www.usgs.gov/publications/ecosystem-extent-and-fragmentation) ; [Wikipedia EBV page (secondary)](https://en.wikipedia.org/wiki/Essential_Biodiversity_Variables)
- **ProtConn** measures how well connected a country's or ecoregion's terrestrial protected-area system is. It is calculated by network analysis on Probability of Connectivity (PC) and Equivalent Connected Area (ECA), and published for a 10 km reference dispersal distance. Detailed results are on JRC DOPA — [EC Knowledge4Policy](https://knowledge4policy.ec.europa.eu/node/80833_et) ; [JRC publication JRC107478](https://publications.jrc.ec.europa.eu/repository/handle/JRC107478)
- The CBD approved ProtConn as a component indicator for GBF Target 3. Other Target 3 component indicators include PA coverage of KBAs and PAME. CBD SBSTTA-28 and COP-17 documents discuss the Protected Area Isolation Index and ProNet as further connectivity indicators — [CBD GBF Target 3](https://www.cbd.int/gbf/targets/3) ; [SBSTTA-28 rec 05](https://www.cbd.int/doc/recommendations/sbstta-28/sbstta-28-rec-05-en.pdf) ; [COP-17 L.30](https://www.cbd.int/doc/c/06a3/cec6/a5deec479302a9cc89525dfd/cop-17-l-30-en.pdf)
- According to the EU's biodiversity portal (BISE), the EU's protected areas are "particularly well connected (over 70% … well connected according to ProtConn)", and Europe has a special need for transboundary connectivity — [BISE, Protected areas: connectivity](https://biodiversity.europa.eu/europes-biodiversity/protected-areas/connectivity)
- In the older Saura et al./JRC assessment against the Aichi 17% target, only about one third of countries, globally and in Europe, met the Aichi Target 11 connectivity element. That baseline differs from the BISE figure, so the two are not directly comparable — [JRC107478](https://publications.jrc.ec.europa.eu/repository/handle/JRC107478)
- A newer paper, "Protected area connectivity shortfalls and country-level priorities: global and European insights", is in the University of Jyväskylä repository. I could not retrieve its details because the server returned 503 — [JYX record](https://jyx.jyu.fi/jyx/Record/jyx_123456789_61889)
- **Effective mesh size (Meff, Jaeger 2000)** is EEA's landscape fragmentation indicator. It is the area an animal can reach from a random point without meeting a physical barrier, and it is proportional to the probability that two random points are connected. Effective mesh density is seff = 1000 km²/Meff, i.e. meshes per 1000 km². The joint EEA/FOEN report is EEA Report 2/2011 — [EEA geospatial catalogue](https://sdi.eea.europa.eu/catalogue/srv/api/records/53bb9d36-0e28-4486-aa06-dc488671c84e) ; [EEA Report 2/2011 Landscape fragmentation in Europe](https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download) ; [EEA map](https://www.eea.europa.eu/en/analysis/maps-and-charts/illustration-of-the-level-of)
- GEO BON's BON in a Box includes a "Protected Connected Index" pipeline, which asks how much area is covered by well-connected protected areas — [BON in a Box](https://boninabox2.geobon.org/index)
- A JRC report (JRC141163) recommends satellite and aerial remote sensing for ecosystem-focused EBVs — [JRC141163](https://publications.jrc.ec.europa.eu/repository/handle/JRC141163)

### Inferences
- From background knowledge, not verified this session:
  - Tools: Conefor (Saura & Torné) computes PC/IIC/ECA. Makurhini (R) wraps ProtConn, ECA and dECA. Graphab builds landscape graphs. Circuitscape/Omniscape (Julia) give circuit-theory current density. Least-cost paths are available via `gdistance` or Linkage Mapper.
  - Input layers: CORINE/CLC+ Backbone, the Copernicus HRLs, and the EEA "Ecosystem types of Europe" map (EUNIS level 2).
  - Policy hooks beyond ProtConn: Habitats Directive Art. 10 (landscape features, coherence of Natura 2000), the Green Infrastructure strategy/TEN-G, and the Nature Restoration Regulation (Art. 4 and the national restoration plans, connectivity of habitats).
  - Check all of these against primary docs before the final report.
- A sensible BMD design keeps two layers separate:
  - (a) a **structural** layer: Meff/fragmentation per EUNIS ecosystem type, computed from CLC+/HRL, which is mostly ready to use;
  - (b) a **functional** layer: PC/ECA per habitat type for a few dispersal distances (e.g. 1, 10, 50 km), or per guild/focal species.
  
  Accuracy can then be reported as sensitivity across dispersal distances, plus propagation of the habitat map's thematic accuracy (user/producer accuracy of the EUNIS class). That gives the "EBV with accuracy levels depending on data availability" that the user asked for.
- ProtConn covers protected areas only. The EBV wording ("ecosystem habitat types") implies connectivity of **all** habitat patches of a type, not just protected ones. Computing ECA per EUNIS type for the whole landscape, and ProtConn as a derived policy indicator, would cover both needs.
- Monitoring gaps to flag:
  - Dispersal parameters for most species and guilds are poorly known.
  - Habitat maps have coarse thematic resolution (EUNIS level 2/3 vs Annex I types).
  - Small landscape features (hedgerows, stepping stones) are missing from 100 m products.
  - Few repeated time steps exist for change detection.
  - Functional connectivity is rarely validated with movement or genetic data.

### Gaps
- I could not open the EuropaBON per-EBV page (it redirected to the wiki index). The official EuropaBON definition, ID code, metric, resolution and listed data sources for "Connectivity of terrestrial ecosystem habitat types" are unconfirmed. Next step: read the Master EBV List table directly, e.g. raw GitHub wiki clone `git clone https://github.com/EuropaBON/EBV-Descriptions.wiki.git`.
- No source was found this session for: Makurhini/Conefor/Graphab/Circuitscape documentation; CLC+ Backbone accuracy; EEA ecosystem types map accuracy; INCA ecosystem accounting; Nature Restoration Regulation provisions on terrestrial connectivity; Natura 2000 Art. 10; the current ProtConn values for EU Member States on DOPA.
- I found no GBF Goal A component indicator for "ecosystem connectivity" beyond ProtConn and PA isolation/ProNet. The COP-17 documents may contain updates, but I did not read them in full.

## 2. EBV "Distribution of freshwater habitats": data, methods, accuracy and gaps

### Takeaway
In EuropaBON the matching EBV is "Ecosystem distribution of freshwater EUNIS Habitats". It sits beside a separate "River Connectivity/Free river flow" EBV, so freshwater connectivity is a distinct but adjacent EBV. The datasets for a European product exist: HRL Water & Wetness 10 m, EU-Hydro, JRC Global Surface Water, GLWD v2 (2025) and the AMBER barrier atlas. The main accuracy and gap problems are small and temporary water bodies, unrecorded barriers, and the mismatch between EUNIS, Annex I and WFD typologies.

### Cited Findings
- EuropaBON freshwater "Ecosystem structure" EBVs: **Ecosystem distribution of freshwater EUNIS Habitats**; **River Connectivity/Free river flow**; Structural complexity of riparian habitats. Related freshwater EBVs include community composition of benthic invertebrates, fishes, macrophytes, phytobenthos and others, and species abundances of dragonflies and wetland birds — [EuropaBON wiki, Freshwater Ecosystem structure](https://github.com/EuropaBON/EBV-Descriptions/wiki/Freshwater-Ecosystem-structure)
- **GLWD v2** (Lehner et al. 2025, ESSD 17:2277):
  - 33 non-overlapping wetland classes, given as cell fractions at 15 arc-sec (~500 m).
  - Maximum combined extent 18.2 million km² (13.4% of global land excluding Antarctica), representing 1984–2020.
  - Built by harmonising ground- and satellite-based products while avoiding double counting.
  - Data on Figshare (doi:10.6084/m9.figshare.28519994) and in the GEE community catalog. GLWD v1 (2004) had 12 classes at 1 km.
  
  — [ESSD article](https://essd.copernicus.org/articles/17/2277/2025/) ; [GEE community catalog](https://gee-community-catalog.org/projects/glwd/index.md) ; [CCLM portal](https://www.cclmportal.ca/node/6756)
- **Copernicus HRL Water & Wetness 2018**:
  - 10 m raster for EEA38 + UK, covering 2012–2018.
  - Classes: permanent water, temporary water, permanent wetness, temporary wetness, plus an expert Water & Wetness Probability Index.
  - Its metadata reports thematic accuracy. One EEA record marks the 2018 dataset as obsolete or no longer downloadable from CLMS, with access via the service desk.
  
  — [CLMS product page](https://land.copernicus.eu/api/en/products/high-resolution-layer-water-and-wetness) ; [EEA catalogue record](https://sdi.eea.europa.eu/catalogue/srv/api/records/0dbafef2-b481-4993-8d7e-63ad74934559) ; [HRL WaW 2018 user manual](https://land.copernicus.eu/en/technical-library/hrl-water-wetness-2018-user-manual/@@download/file)
- A CLMS comparative validation of surface-water products compared HRL WaW 2015 with EU-Hydro and JRC Global Surface Water. EU-Hydro gives the largest total water area, followed by HRL WaW or JRC GSW depending on the occurrence threshold. Products disagree materially on extent — [CLMS comparative validation of surface water products](https://land.copernicus.eu/en/technical-library/comparative-validation-of-surface-water-products/@@download/file)
- **Grill et al. 2019** (Nature, "Mapping the world's free-flowing rivers") assessed about 12 million km of rivers. Only 37% of rivers longer than 1,000 km remain free-flowing over their entire length, and 23% flow uninterrupted to the ocean. Dams and reservoirs, with their up- and downstream propagation, are the leading causes of lost connectivity. The paper introduced the Connectivity Status Index (CSI) — [Nature 2019](https://doi.org/10.1038/s41586-019-1111-9)
- **AMBER** (Belletti et al. 2020, Nature, "More than one million barriers fragment Europe's rivers"):
  - The atlas records about 630,000 barriers.
  - River walks suggest more than a third of barriers go unrecorded, so the true total is "well over 1 million".
  - More than 85% are small structures (weirs, ramps, fords, culverts), not dams.
  - Europe has the most fragmented river landscape in the world.
  
  — [Nature 2020](https://www.nature.com/articles/s41586-020-3005-2) ; [PubMed](https://pubmed.ncbi.nlm.nih.gov/33328667/) ; [Swansea Univ. press release](https://www.swansea.ac.uk/press-office/news-events/news/2020/06/call-to-reconnect-europes-rivers-as-one-million-barriers-found.php)
- EEA has a report "Tracking barriers and their impacts on European river ecosystems" — [EEA](https://www.eea.europa.eu/en/analysis/publications/tracking-barriers-and-their-impacts-on-european-river-ecosystems/)
- **Nature Restoration Regulation (EU) 2024/1991**, Art. 9:
  - Target of at least 25,000 km of rivers restored to free-flowing condition by 2030, mainly by removing obsolete barriers.
  - A free-flowing river is one whose longitudinal, lateral and vertical connectivity is not hindered by artificial structures.
  - In force since 18 Aug 2024, with 3-yearly and 6-yearly reporting.
  
  — [European Commission, NRR](https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en) ; [EEB Art. 9 report (NGO)](https://eeb.org/wp-content/uploads/2025/06/LRE_Article-9-report_web.pdf)
- At least 542 barriers were removed in Europe in 2024 (>2,900 km reconnected), according to Dam Removal Europe figures. National Geographic, citing Dam Removal Europe, reports more than 600 more in 2025. These are NGO figures, not official data — [Wetlands International Europe](https://europe.wetlands.org/going-with-the-flow-barrier-removal-for-healthier-rivers/) ; [National Geographic](https://www.nationalgeographic.com/environment/article/europe-dam-removal-rivers-hydropower)
- BOKU researchers argue that 25,000 km will not be enough to halt freshwater biodiversity decline, and they identify seven implementation challenges for rivers — [BOKU press release 05.02.2024](https://boku.ac.at/en/universitaetsleitung/rektorat/stabsstellen/oeffentlichkeitsarbeit/themen/presseaussendungen/presseaussendungen-2024/05022024-eu-nature-restoration-law-researchers-identify-seven-challenges-for-its-implementation-at-rivers)

### Inferences
- A tiered product fits the "accuracy depending on data availability" idea:
  - **Tier 1:** pan-European water and wetland extent from HRL WaW / GSW, with agreement across products as an uncertainty layer.
  - **Tier 2:** typology by crosswalking to freshwater EUNIS classes and Annex I 3xxx (standing/running water) and 7xxx (bogs, mires, fens) types using EU-Hydro, GLWD v2 classes and WFD water-body types from WISE.
  - **Tier 3:** a validated habitat map only where Art. 17 distribution grids or national mapping exist.
  
  Agreement between the CLMS product comparison results is a ready-made accuracy proxy.
- The freshwater connectivity EBV can be built from AMBER plus EU-Hydro/HydroRIVERS networks, using DCI or the Grill CSI. That links directly to NRR Art. 9 reporting, which gives BMD a strong policy hook alongside the terrestrial connectivity EBV.
- Gaps to flag:
  - Ponds and small water bodies below 10 m pixel scale, and intermittent or temporary rivers.
  - Unrecorded barriers (more than a third, per AMBER).
  - Wetland types that HRL confuses with wet grassland.
  - Typology mismatches between WFD, EUNIS and Annex I.
  - HRL WaW 2018 is marked obsolete, so the update cadence of CLMS water products needs checking.

### Gaps
- I did not retrieve the per-EBV EuropaBON page for "Ecosystem distribution of freshwater EUNIS Habitats" (definition, metrics, data).
- I did not retrieve:
  - accuracy figures for HRL WaW (overall, user's and producer's accuracy, small-water-body omission);
  - HydroLAKES/HydroRIVERS/HydroATLAS details;
  - EU-Hydro specs;
  - WISE WFD status data;
  - the Dendritic Connectivity Index (Cote et al. 2009) definition;
  - whether a newer HRL Water & Wetness or CLMS "Water Bodies" product has replaced the 2018 layer.

## 3. CAPTAIN: factual account, comparison, and ideas for linking with connectivity and EBVs

### Takeaway
CAPTAIN (Conservation Area Prioritization Through Artificial INtelligence; Silvestro et al. 2022, Nature Sustainability, doi:10.1038/s41893-022-00851-6) trains a neural-network policy by reinforcement learning inside a spatially explicit biodiversity simulation. It places protected areas under a fixed budget and can model different **monitoring** strategies explicitly. That makes it a natural fit for "where to monitor / what data accuracy is needed". Explicit connectivity is mostly absent from the 2022 tool. Later work (restoration 2025, RLHF 2026) mentions connectivity, but only through dispersal in the simulation or as a proposal, not as a connectivity metric.

### Cited Findings
- **Method:**
  - A spatially explicit grid of cells holding individuals of many species, with protection units of 5×5 cells.
  - Protection sharply reduces human disturbance, with an edge effect.
  - Climate change affects species regardless of protection.
  - Offspring dispersal is modelled, so the tool targets sessile organisms such as trees and corals.
  - 44 parameters, all with defaults.
  - A neural network maps the observed state to protection actions, and its parameters are optimised to maximise reward (RL that balances exploration and exploitation).
  
  — [bioRxiv preprint v2 (2021)](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full) ; [Nature Sustainability 2022 PDF](https://www.captain-project.net/papers/Silvestro_et_al_2022_NatSust.pdf)
- **Inputs and state features:** species presence and, under full monitoring, abundance; range; population size; disturbance tolerance; phylogenetic relationships; economic value; anthropogenic disturbance; climate; protection cost per cell (cost rises with disturbance). Tracked variables include richness, population density, economic value, phylogenetic diversity, disturbance, climate and rank-abundance — [bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)
- **Monitoring policies:**
  - Frequency: one-time ("initial") or recurrent.
  - Detail: full (presence and abundance) or simple/"citizen science" (presence only).
  - Accuracy: error-free or with identification errors. Up to 20% error had only a marginal effect.
  - Species protected relative to random protection: full recurrent about +35% (better than random in 99% of simulations); citizen-science recurrent about +32% (92%); simple initial about +22% (89%).
  
  — [bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)
- **Trade-offs:**
  - Maximising economic value cut value loss by about 70% but species loss by only about 2.5%.
  - Maximising protected area gave 54% more protected cells but about 20% more species loss than random. The authors argue area targets are a poor proxy for biodiversity outcomes.
  - Extinct species tended to have small ranges and small populations and occurred in costly, disturbed areas.
  
  — [bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)
- **Versus Marxan:**
  - With recurrent monitoring, Marxan's species loss was on average 24% higher (SD 18.9), with more extinctions than CAPTAIN in 92% of simulations.
  - With one-time monitoring, CAPTAIN outperformed Marxan in 96.8% of simulations, and Marxan's loss was 40% higher (SD 26.7).
  - Part of the gap comes from the objectives differing: Marxan seeks minimum-cost target attainment, while CAPTAIN maximises outcomes under a fixed budget.
  
  — [bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full) (search summaries of the published paper repeat "outperforms Marxan in 97% of cases, ~40% lower species loss": [search snippet of NatSust PDF](https://www.captain-project.net/papers/Silvestro_et_al_2022_NatSust.pdf))
- **Madagascar case:**
  - 22,394 units of 5×5 km and presence/absence data for 1,517 endemic tree species, the dataset of Carrasco et al. previously analysed with Marxan.
  - CAPTAIN was constrained to the same number of units.
  - High-priority areas overlapped in the north, northeast and centre. CAPTAIN also flagged areas Marxan ranked mid-range.
  
  — [bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full) ; [The Conversation (2024)](https://theconversation.com/we-built-an-ai-tool-to-help-set-priorities-for-conservation-in-madagascar-what-we-found-224882) ; [IUCN story (2023)](https://www.iucn.org/story/202307/computer-conservation)
- **Connectivity in the 2022 work:** the authors suggest connectivity between protected areas could ease climate-driven range shifts. The results do not model it explicitly beyond dispersal in the simulation — [bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)
- **Software:**
  - Python package `captain-project` on PyPI (v0.1.16 per search snippet; page did not render).
  - Project site captain-project.net.
  - A company, "Captain Technologies", appears among the 2025 author affiliations.
  - Silvestro and colleagues gave a SciPy 2025 talk on it.
  
  — [PyPI captain-project](https://pypi.org/project/captain-project) ; [captain-project.net](https://www.captain-project.net/) ; [SciPy 2025 talk](https://cfp.scipy.org/scipy2025/talk/KAPJYZ/)
- **Restoration extension** (Silvestro, Goria, Groom, Sterner, Antonelli; bioRxiv 2025, later in Global Change Biology, doi:10.1111/gcb.71165):
  - Multi-objective RL (parallel genetic strategies) on a simulated 128×128 grid with 500 species, plus carbon, costs and an unrestorable top 5% of cells.
  - Five policies run from carbon-focused to biodiversity-focused.
  - The carbon-only policy gave about 2.2× the carbon of the biodiversity-only policy. Biodiversity-inclusive policies moved 71–76% of species to lower risk, against about 30% under the carbon-only policy.
  - Costs differed by only 4–17% across policies.
  - Biodiversity credit value is estimated at about 1.2× a carbon credit (Policy 2) and 3.2–4.4× (Policies 3–5).
  - It states that solutions account for "the effects of connectivity among restored areas" via dispersal and recolonisation.
  - It is entirely simulation-based.
  
  — [bioRxiv 2025](https://www.biorxiv.org/content/10.1101/2025.01.31.635975v1.full) ; [GCB](https://onlinelibrary.wiley.com/doi/10.1111/gcb.71165)
- **RLHF perspective** (Silvestro, Goria, Rau, Sterner, Antonelli; Environ. Res. Lett. 21 (2026) 181002, published 25 Sep 2026):
  - Proposes adding reinforcement learning from human feedback to CAPTAIN, using stakeholder preferences, spatial annotations and text embeddings.
  - Feedback is aggregated with "MaxMin" (favouring the least-served group), and LLM agents simulate stakeholders for calibration.
  - It is a perspective with no empirical data.
  - It mentions extending the optimisation beyond the focal area to capture connectivity and complementarity, and migration corridors as a trade-off.
  
  — [ERL 2026](https://iopscience.iop.org/article/10.1088/1748-9326/aea2ab) ; [EcoEvoRxiv preprint](https://ecoevorxiv.org/repository/object/10866/download/25388/)
- **PPO variant (preprint):** Quintero Ossa, Silvestro, Rudd-Jones, Perez-Ortiz replace CAPTAIN's Evolution Strategies with PPO plus distributional critics. On a New Zealand marine dataset it matches or beats ES at a fraction of training cost — [arXiv](https://arxiv.org/pdf/2611.32948)
- **How connectivity is handled in prioritizr:**
  - `add_boundary_penalties()` favours clumped solutions; it is equivalent to Marxan's BLM.
  - `add_connectivity_penalties()` handles symmetric connectivity between planning units, with a penalty factor; negative values discourage connectivity.
  - `add_asym_connectivity_penalties()` handles directional connectivity, e.g. rivers and currents.
  - The connectivity vignette also covers constraint-based approaches.
  - Connectivity is always a weighted trade-off against the main objective.
  
  — [prioritizr add_connectivity_penalties](https://search.r-project.org/CRAN/refmans/prioritizr/html/add_connectivity_penalties.html) ; [add_boundary_penalties](https://search.r-project.org/CRAN/refmans/prioritizr/html/add_boundary_penalties.html) ; [connectivity tutorial](https://search.r-project.org/CRAN/packages/prioritizr/vignettes/connectivity_tutorial.html)
- **Zonation:**
  - Zonation 5 was released 18 May 2022.
  - The core algorithm iteratively removes the least valuable cells from the edge of the remaining landscape.
  - Zonation has several established connectivity treatments, reviewed by Lehtomäki & Moilanen, and a corridor-retention method was used to identify ecological corridors (Jalkanen, Toivonen & Moilanen 2019).
  
  — [SYKE Zonation page](https://syke.fi/en-US/Research__Development/Nature/Specialist_work/Zonation_in_Finland/Zonation_software) ; [Jalkanen et al. 2019, Landscape Ecology](https://link.springer.com/10.1007/s10980-019-00950-4) ; [Ecosystem services and connectivity in spatial conservation prioritization (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7154789/)

### Inferences
- **What CAPTAIN uniquely offers BMD** is the explicit *monitoring* dimension: the agent's performance depends on monitoring frequency, detail and error rate. That maps directly onto the user's "identify monitoring gaps" and "compute EBVs with accuracy levels depending on data availability" ideas. Concretely:
  - (a) Use EBV cubes as CAPTAIN's observed state: species-abundance cubes (e.g. the marine mammal or seal abundance EBV), habitat distribution (EUNIS/freshwater EBV) as suitability or carrying capacity, and connectivity (ECA/current density) as a dispersal kernel or an extra reward term.
  - (b) Run CAPTAIN with degraded inputs (presence-only vs abundance, sparse vs full coverage, with ID error) to quantify the *value of information* of each EBV's accuracy tier. This answers "which data gaps actually change conservation decisions", i.e. it gives the monitoring priorities.
  - (c) Reformulate the action space so the agent allocates *monitoring effort* rather than protection. This is a proposal and is not implemented in published CAPTAIN as far as found.
- **Connectivity gap:** published CAPTAIN treats connectivity only implicitly, through species dispersal in its simulator. prioritizr has explicit, well-documented penalty terms, including asymmetric ones for rivers, and Zonation has corridor and connectivity transforms.
  - Pragmatic hybrid: compute connectivity EBVs (ECA/PC, Circuitscape current, DCI for rivers) externally; feed them to CAPTAIN as per-cell features or as a reward bonus for configurations that raise ECA.
  - Benchmark against prioritizr with `add_connectivity_penalties()` on the same EBV inputs.
  - This is a concrete, publishable BMD demonstrator: "AI vs ILP prioritisation with/without connectivity EBVs, and the sensitivity to EBV accuracy".
- **Freshwater:** asymmetric connectivity (upstream/downstream) plus barrier removal under NRR Art. 9 fits a restoration-style CAPTAIN action space ("which barriers to remove under budget"). This would need a dendritic network simulator, which CAPTAIN's grid simulator does not natively provide. That is an inference from the grid-based design described above.
- **Caveats to state honestly:**
  - CAPTAIN's headline gains over Marxan come from simulations, and partly from differing objectives (budget-constrained maximisation vs minimum-cost targets).
  - The 2025–2026 extensions are simulation-only or perspective pieces.
  - The tool's simulator is designed for sessile organisms, so mobile taxa such as marine mammals and seals would need a different movement model.

### Gaps
- I could not confirm the GitHub repository URL, licence, latest version or documentation for the `captain-project` package; PyPI did not render. Check https://github.com/captain-project or captain-project.net.
- I found no evidence that CAPTAIN has been used in BMD, EuropaBON or any European EBV project. I found no published CAPTAIN application that optimises *monitoring* allocation, as opposed to protection.
- I found no primary source detailing Zonation 5's current connectivity options. The Zonation 5 manual was not retrieved.
- I could not open the full methods of the 2022 Nature Sustainability paper (the PDF was too large), so the reward function details, training algorithm name (evolution strategies per the PPO preprint) and code location are only partly confirmed.
