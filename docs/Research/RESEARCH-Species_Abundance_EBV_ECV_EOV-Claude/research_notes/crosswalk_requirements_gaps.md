# Cross-walk of GEO BON EBVs, GCOS ECVs and GOOS EOVs: requirement specification, uncertainty, readiness and monitoring gaps

Research date: 21 Dec 2026. Researcher notes for the report writer. About 22 tool calls were used, plus Crossref checks of the DOIs. All DOIs listed under References were resolved against api.crossref.org on 21 Dec 2026, unless marked otherwise.

Primary PDFs that could not be read:
- GCOS-244 (2022 Implementation Plan) and GCOS-245 (2022 ECV Requirements): HTTP 503, or image-only.
- The Muller-Karger et al. 2018 full text: HAL returned "access denied"; the Frontiers text returned 404.

Specific requirement numbers therefore come from the GCOS ECV web pages, not from the GCOS-245 PDF. Where I rely on my own background knowledge and not on a source I fetched, the item is marked "(background, not re-verified)".

Background read: `docs/Research/RESEARCH-Marine_Mammel_EBV-Claude/research_notes/gaps_accuracy_bat_mapping.md`. It covers EuropaBON gaps, occAssess, sampbias, b3gbi, EUSeaMap confidence and a proposed Tier 1–3 scheme for EBVs. Those points are not repeated here, only referenced.

## Q1. Governance and history: who maintains each list, how variables are added, review cycles

### Takeaway
The three lists differ in how they are governed:
- **GCOS ECVs** are the most formalised list. GCOS is a programme co-sponsored by WMO, IOC-UNESCO, UNEP and ISC, set up in 1992 to serve the UNFCCC's systematic-observation agenda. Its list and its numeric requirements are revised in a roughly five-year cycle (Status Report, then Implementation Plan, then Requirements). An "ECV rationalisation" running from 2023 to 2028 is cutting the list from 55 ECVs and 177 products to 41 ECVs and 174 quantities.
- **GOOS EOVs** are maintained by the three GOOS expert panels (Physics/OOPC, Biogeochemistry, Biology & Ecosystems) under the 2012 Framework for Ocean Observing, with a concept, pilot, mature progression. There are 36 EOVs as of 2025/26.
- **GEO BON EBVs** are maintained by GEO BON working groups: 6 classes and 21 EBV names. Unlike the other two lists, EBVs have no numeric requirement tables or formal review cycle. They are operationalised through the EBV Data Portal, the EBV Cube netCDF standard and BON in a Box pipelines.

### Cited Findings

**GCOS**
- **Governance.** GCOS was "Established in 1992 to address the UNFCCC systematic observation agenda". It is a co-sponsored programme (WMO, IOC-UNESCO, UNEP, ISC), governed by a Steering Committee with a Chair and a Director, supported by a Secretariat, and guided by three expert panels (AOPC, OOPC, TOPC). — [van der Wel & Bombelli, GCOS/GCW slides, WGMS General Assembly, 18 June 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf)
- **Definition and criteria.** An ECV is "a physical, chemical or biological variable (or group of linked variables)". ECV observations must be feasible and cost-effective. GCOS "routinely maintain, review and revise the list of ECV requirements (e.g. spatial and temporal resolutions, uncertainty, stability, etc.)". — [same slides](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf)
- **Cycle.** GCOS Status Report (2021), then GCOS Implementation Plan (2022, GCOS-244), then GCOS ECV Requirements (2022, GCOS-245). The next Status Report was being prepared at a GCOS–WGClimate–iClimateAction joint meeting (ESA-ECSAT, Harwell, 9–13 Feb 2026) and is "to be published in 2027". It will identify gaps with a focus on "i) sustainability, ii) threats to the observing components, iii) single points of failure, iv) risk of inaction". — [same slides](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf)
- **Rationalisation.** The rationalisation goes from 55 ECVs / 177 products to 41 ECVs / 174 quantities: 22 unchanged, 19 new ECVs made by regrouping or moving existing ones, and 2 removed. It introduces cross-domain ECVs, "new governance and definitions" and removes redundancies. Timeline: start 2023, public review paper in 2025–2026, end in 2028 "with the new ECVs requirements". — [same slides](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf). **Status as of late 2026: in progress, not final.** Any cross-walk built on the current 55-ECV names, such as "Marine Habitat Properties", may need renaming after 2028.
- **ECV concept paper.** Bojinski et al. 2014, BAMS 95(9): 1431–1443, DOI 10.1175/BAMS-D-13-00047.1. — [Crossref](https://doi.org/10.1175/BAMS-D-13-00047.1)
- **Biology-related ECVs on the GCOS site.** The page was last updated 20 Dec 2024.
  - Land > Biology: Above-ground Biomass, Albedo, Fire, FAPAR, Land Cover, Land Surface Temperature, Leaf Area Index, Soil Carbon.
  - Ocean > Biogeochemical: Ocean Colour (plus Oxygen, Nutrients and others).
  - Ocean > Biological/Ecosystems: "Marine Habitats", "Plankton".

  — [GCOS ECV list](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables)

**GOOS**
- **Panels and selection criteria.** EOVs come from three panels and are chosen on two criteria:
  - impact: climate, operational services, ocean health;
  - feasibility: technical, political and economic, at global scale.

  "Most EOVs are also Essential Climate Variables". — [GOOS EOV page](https://goosocean.org/what-we-do/framework/essential-ocean-variables/)
- **Framework and readiness scale.** The Framework for Ocean Observing (FOO, UNESCO 2012) introduced a nine-level readiness scale nested in three phases: concept (levels 1–3), pilot (4–6) and mature (7–9). Readiness is assessed separately for Requirements, Observations and Data & Information. — [FOO 2012 PDF (JODC copy)](https://www.jodc.go.jp/jodcweb/info/ioc_doc/INF/211260e.pdf), as summarised in the search snippet. I did not re-read the full PDF.
- **2026 GOOS review.** Martín Míguez et al. 2026, *Front. Mar. Sci.* 13: 1737002.
  - There are 36 EOVs: 13 physics, 8 biogeochemistry, 12 biology & ecosystems, 3 cross-disciplinary. The paper gives the year of this count inconsistently, 2025 in one place and 2026 in another.
  - EOVs move through concept, pilot and mature phases, overseen by the panels.
  - Ocean bottom pressure became mature in 2022.
  - Four pilot EOVs were under consideration for maturity: microbes, marine debris, diapycnal turbulent fluxes, invertebrates.
  - The authors recommend a cyclic review of EOVs aligned with the five-year GCOS cycle.

  — [Frontiers 2026](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2026.1737002/xml)
- **Current BioEco EOVs (12)**: phytoplankton biomass & diversity; zooplankton biomass & diversity; fish abundance & distribution; sea turtles, seabirds and marine mammal abundance & distribution; coral, seagrass, macroalgal canopy and mangrove cover & composition; microbe biomass & diversity (pilot); benthic invertebrate abundance & distribution (pilot). The cross-disciplinary EOVs are ocean sound, ocean colour, and marine debris (pilot). — [GOOS EOV page](https://goosocean.org/what-we-do/framework/essential-ocean-variables/)
- **Initial BioEco EOV paper.** Miloslavich et al. 2018, *Global Change Biology* 24: 2416–2433, DOI 10.1111/gcb.14108. — [Crossref](https://doi.org/10.1111/gcb.14108). An earlier panel document (2016) said zooplankton and coral reef variables had the "highest level of readiness for implementation at a global scale". — [GOOS BioEco panel, CBD MCBOM-2016 INF-05](https://www.cbd.int/doc/meetings/mar/mcbom-2016-01/information/mcbom-2016-01-inf-05-en.pdf) (2016, old).

**GEO BON**
- **Classes and EBV names.** There are 6 classes and 21 EBV names:
  - Genetic composition: genetic diversity, genetic differentiation, effective population size, inbreeding.
  - Species populations: species distributions, species abundances.
  - Species traits: morphology, physiology, phenology, movement, reproduction.
  - Community composition: community abundance, taxonomic/phylogenetic diversity, trait diversity, interaction diversity.
  - Ecosystem functioning: primary productivity, ecosystem phenology, ecosystem disturbances.
  - Ecosystem structure: live cover fraction, ecosystem distribution, ecosystem vertical profile.

  — [GEO BON "What are EBVs"](https://geobon.org/ebvs/what-are-ebvs/)
- **Origin and maintenance.** EBVs were modelled on ECVs (Pereira et al. 2013, *Science* 339: 277–278, DOI 10.1126/science.1229931). GEO BON maintains them through working groups, one per class plus One Health and Invasion Monitoring. The portal API also lists an ecosystem-services class and a cross-cutting class, so its structure differs from the 6-class web page. — [GEO BON portal API](https://portal.geobon.org/api/v1/ebv); [USGS record of Pereira 2013](https://pubs.usgs.gov/publication/70046810)
- **GBiOS.** Gonzalez et al. 2023 propose a Global Biodiversity Observing System (GBiOS). It would complement IPBES in the way that the Global Observing System supports the IPCC, framed around the Kunming-Montreal GBF. — [Nat Ecol Evol 7: 1947–1952](https://www.nature.com/articles/s41559-023-02171-0.pdf)
- **Global coordination.** Navarro et al. 2017, "Monitoring biodiversity change through effective global coordination", *Curr. Opin. Environ. Sustain.* 29: 158–169, DOI 10.1016/j.cosust.2018.02.005. Verified via [Crossref](https://doi.org/10.1016/j.cosust.2018.02.005); full text not read.

### Inferences
- The governance asymmetry matters for any cross-walk:
  - ECV requirements are negotiated and numeric, and they feed UNFCCC reporting.
  - EOV specification sheets are community-negotiated, semi-quantitative and tied to readiness.
  - EBVs are conceptual classes that become concrete only through specific "EBV datasets" (portal cubes) and workflows.

  A one-to-one variable mapping therefore hides a mismatch in kind: a requirement-bearing variable on one side, a data-product family on the other.
- The GCOS 2028 rationalisation and the GOOS move to a "new template that meets GOOS and GCOS needs" (see Q3) make late 2026 a transition period. Any cross-walk table should carry a version date.

### Gaps
- I did not find a formal GEO BON procedure or cycle for adding or retiring EBVs, comparable to GCOS's five-year cycle or GOOS's adoption process (GOOS 2024, cited in Martín Míguez et al. 2026, not retrieved).
- The GEO post-2025 strategy and the GEO Work Programme 2026+ text on Essential Variables were not retrieved. Martín Míguez et al. cite "Lehmann et al. 2023", a GEO community activity report on mainstreaming EVs across GEO, but I did not retrieve it. Verify before citing.
- I could not get the final 41-ECV list or its names, in particular whether "Marine Habitats" and "Plankton" survive or are regrouped.

## Q2. Overlapping variables: cross-walk table

### Takeaway
The overlap is concentrated in five places:
- ocean colour and phytoplankton;
- the four marine habitat types (the GCOS Marine Habitats ECV is literally the union of four BioEco EOVs);
- plankton;
- terrestrial vegetation structure and function (Land Cover, LAI, FAPAR, Above-ground Biomass and Fire ECVs against the Ecosystem Structure and Function EBVs);
- marine animal abundance (BioEco EOVs against the Species Populations EBVs).

There are no ECVs for animal populations, and EOVs have no genetic or trait classes. EBVs are the only framework that covers genetic composition, species traits and community composition explicitly.

### Cited Findings
- **ECV and EOV equivalence.** Martín Míguez et al. 2026 state that:
  - of the 19 ocean ECVs, 11 correspond to physics EOVs and 5 to biogeochemistry EOVs;
  - Ocean Colour is a cross-disciplinary EOV;
  - the **Marine Habitats ECV combines the mangrove, seagrass, macroalgae and hard coral EOVs**;
  - the **Plankton ECV combines the phytoplankton and zooplankton EOVs**;
  - BioEco EOVs are "building blocks for the EBVs".

  — [Frontiers 2026](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2026.1737002/xml)
- **GCOS Marine Habitats products**: mangrove cover and composition; seagrass cover (areal extent); macroalgal canopy cover and composition; hard coral cover and composition. — [GCOS Marine Habitats](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables/marine-habitats)
- **EOV and EBV complementarity.** Muller-Karger et al. 2018 (*Front. Mar. Sci.* 5: 211, DOI 10.3389/fmars.2018.00211) argue that EOVs and EBVs must converge. MBON (GEO BON's marine network) works with GOOS, OBIS and IMBeR so that EBVs and EOVs are "alternative uses of a common set of scientific measurements". — [USGS record](https://www.usgs.gov/publications/advancing-marine-biological-observations-and-data-requirements-complementary-essential); [DOI](https://www.doi.org/10.3389/FMARS.2018.00211). I could not read the paper's own mapping table (the full text was blocked).
- **MBON agreement.** In 2016 the GOOS BioEco panel and OBIS signed an agreement with MBON, and the BioEco panel will keep working with MBON "to define the EOV/EBV connection". — [Frontiers 2026](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2026.1737002/xml)
- **Remote-sensing EBVs.** Skidmore et al. 2021 found by expert review that the Ecosystem Structure and Ecosystem Function EBV classes are "the most relevant, feasible, accurate and mature for direct observation" from space. Genetic composition is not directly observable from space. — [Nat Ecol Evol 5: 896–906](https://www.doi.org/10.1038/s41559-021-01451-x); [UT summary](https://research.utwente.nl/en/publications/priority-list-of-biodiversity-metrics-to-observe-from-space/)

### Cross-walk table
Sources: the GCOS ECV list, the GOOS EOV list and the GEO BON EBV list (cited above). Where the mapping comes from Martín Míguez et al. 2026 it is marked [MM26]; otherwise it is inferred.

| Theme | GCOS ECV (domain; products) | GOOS EOV (panel; status) | GEO BON EBV (class → EBV) | Nature of the overlap |
|---|---|---|---|---|
| Phytoplankton and ocean productivity | Ocean Colour (ocean BGC: chl-a, water-leaving radiance); Plankton (ocean bio) | Ocean colour (cross-disciplinary, mature); Phytoplankton biomass & diversity (BioEco) [MM26] | Ecosystem function → primary productivity; Community composition → taxonomic diversity; Ecosystem function → phenology (bloom timing) | Same satellite observation chain. ECV/EOV measure the state (chl-a); the EBV adds the productivity rate, diversity and phenology derivations. |
| Zooplankton | Plankton ECV (zooplankton part) [MM26] | Zooplankton biomass & diversity (BioEco; flagged highest readiness in 2016) | Community composition; Species populations → abundance | Continuous Plankton Recorder / net time series serve all three. |
| Coastal biogenic habitats | Marine Habitats ECV (mangrove, seagrass, macroalgal canopy, hard coral) [MM26] | Four separate EOVs: mangrove, seagrass, macroalgal canopy, hard coral cover & composition (BioEco, mature) | Ecosystem structure → ecosystem distribution, live cover fraction; Community composition (the "composition" sub-variable) | One-to-four EOV to ECV; EBVs split extent (distribution) from cover (live cover fraction). |
| Land cover and ecosystems | Land Cover (land bio) | (none) | Ecosystem structure → ecosystem distribution; live cover fraction | ECV land-cover classes are physiognomic, while EBV ecosystem types need an ecological typology (for example IUCN GET, EUNIS); the crosswalk needs a legend translation. Inferred. |
| Canopy structure and function | LAI; FAPAR; Above-ground Biomass; Albedo; Land Surface Temperature | (none) | Ecosystem structure → vertical profile, live cover fraction; Ecosystem function → primary productivity, phenology | Skidmore et al. 2021 rank these RS-EBVs as the most mature; ECV products are their direct inputs. |
| Disturbance | Fire (burned area, active fire, FRP) | (Marine debris and ocean sound are pressure-type EOVs; no marine disturbance EBV equivalent) | Ecosystem function → ecosystem disturbances | The ECV covers fire only; the EBV covers all disturbance types (storms, bleaching, clearing). |
| Fish | (none) | Fish abundance & distribution (BioEco) | Species populations → species distributions, species abundances | The EOV is a taxon-group bundle; the EBV is per species and must be disaggregated. |
| Marine mammals, seabirds, turtles | (none) | Marine mammal / seabird / sea turtle abundance & distribution (BioEco) | Species populations → distributions, abundances; Species traits → movement (telemetry) | Same as fish. Telemetry supports both the EOV and the movement EBV. |
| Benthic invertebrates | (none) | Benthic invertebrate abundance & distribution (BioEco, pilot) | Species populations; Community composition | The EOV is still pilot in 2026. |
| Microbes | (none) | Microbe biomass & diversity (BioEco, pilot) | Community composition; Genetic composition (eDNA, metagenomics) | Only the EBV framework has a genetic class. |
| Soil and carbon | Soil Carbon; Above-ground Biomass | (Inorganic carbon, DOC are BGC EOVs) | (no carbon-stock EBV; biomass falls under ecosystem structure, and ecosystem services in the portal) | Weak overlap. |
| Freshwater | Lakes; River Discharge; Groundwater | (none) | Ecosystem distribution (freshwater habitats) | Hydrological ECVs are drivers, not biodiversity state. |
| Genetic, traits, interactions | (none) | (none) | Genetic composition (4); Species traits (5); Community → interaction diversity | EBV only. |

### Inferences
- The correspondence is **many-to-many and asymmetric in granularity**:
  - ECVs bundle (Marine Habitats = 4 EOVs; Plankton = 2 EOVs);
  - EOVs bundle taxa (all "fish");
  - EBVs are defined per species or per ecosystem type.

  A cross-walk should therefore map at the level of measured sub-variables (for example seagrass percent cover, per-species counts), not at the level of named variables.
- **Animal abundance** (fish, mammals, seabirds, turtles, invertebrates) has no ECV. For species-abundance work, the EOV–EBV pair is the operative cross-walk, and GCOS requirements do not apply.

### Gaps
- I did not retrieve Muller-Karger et al. 2018's own mapping table (the full text was blocked), so I cannot confirm whether it matches the table above.
- I did not check how the GCOS rationalised list (2028) regroups Ocean Colour, Plankton or Marine Habitats.

## Q3. Alignment efforts and the policy chain (EVs → indicators → targets)

### Takeaway
There are three main alignment threads:
1. **Ocean (EOV–EBV):** MBON–GOOS–OBIS, Muller-Karger et al. 2018. GOOS and GCOS are co-designing EOV/ECV specification templates, and a five-year joint review was proposed in 2026.
2. **Cross-domain "EVs for sustainability"** (Reyers et al. 2017; ERA-PLANET GEOEssential, 2017–2020/21; Masó et al. 2020; Lehmann et al. 2020; Giuliani et al. 2020). These place EVs between raw observations and SDG/policy indicators.
3. **The biodiversity observing system** (GBiOS, Gonzalez et al. 2023; EuropaBON's 84 EBVs) linking EBVs to the GBF monitoring framework.

### Cited Findings
- **Reyers et al. 2017** (*Curr. Opin. Environ. Sustain.* 26–27: 97–105, DOI 10.1016/j.cosust.2017.05.003). SDG monitoring has led to a "proliferation of targets and indicators". The authors propose Essential SDG Variables, with four criteria: defining the system, linking to transformations, capturing areas that need coordination, and indispensability. — [ADS](https://ui.adsabs.harvard.edu/abs/2017COES...26...97R); [SRC](https://www.stockholmresilience.org/publications/publications/2017-06-20-essential-variables-help-to-focus-sustainable-development-goals-monitoring.html); [T&F citing paper](https://www.tandfonline.com/doi/full/10.1080/17538947.2023.2182375)
- **Masó et al. 2020** (*Int. J. Digit. Earth* 13(2): 217–235, DOI 10.1080/17538947.2019.1576787). "Earth observations for sustainable development goals monitoring based on essential variables and driver-pressure-state-impact-response indicators". It analyses gaps in EO variables caused by missing observational networks. — [DOAJ](https://doaj.org/article/baca115c15c740b2957b03753f5bf48f); verified on Crossref.
  - **Correction to the brief:** the title "Essential variables: describing the context, progress and opportunities…" belongs to **Patias et al.**, RSCy2019, *Proc. SPIE* 11174, 111740C. It is not by Masó. — [search snippet, reference list](https://pure.iiasa.ac.at/id/eprint/17884/1/1-s2.0-S1462901122000338-main%20(1).pdf). Not independently verified.
- **Lehmann et al. 2020**, "Towards integrated essential variables for sustainability", *IJDE* 13(2): 158–165, DOI 10.1080/17538947.2019.1636490. This is the editorial of the GEOEssential special issue. — verified on [Crossref](https://doi.org/10.1080/17538947.2019.1636490); full text not read.
- **Giuliani et al. 2020**, "Essential Variables for Environmental Monitoring: What Are the Possible Contributions of Earth Observation Data Cubes?", *Data* 5: 100. — [DOI](https://doi.org/10.3390/data5040100)
- **GEOEssential** (ERA-PLANET) aimed to supply "trusted sources of data and information to monitor the progresses made on environmental conditions towards policy targets". Its dates are given as 01/09/2017–31/08/2020 in one source and –31/08/2021 in another (they conflict). — [MfN](https://museumfuernaturkunde.berlin/en/science/geoessential); [ERA-LEARN](https://era-learn.eu/network-information/networks/era-planet/era-planet-joint-transnational-call/essential-variables-workflows-for-resource-efficiency-and-environmental-management); [CNR-IIA](https://en.iia.cnr.it/project/geo-essential/). The GEO Work Programme 2020–2022 had a "GEO EV" activity document. — [GEO-EV PDF](https://old.earthobservations.org/documents/gwp20_22/GEO-EV.pdf) (old; contents not read).
- **GOOS–GCOS template.** The GOOS panels are "updating the sheets with a new template that meets GOOS and GCOS needs", with updates expected in 2026, and a cyclic review aligned with the five-year GCOS cycle is recommended. Five of the seven WMO Global Climate Indicators are based directly on EOVs. — [Frontiers 2026](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2026.1737002/xml)
- **EuropaBON.**
  - It identified 84 EBVs "key to supporting EU environmental policies", with spatial, temporal and taxonomic specifications (D4.1). An earlier 2023 list had 72 EBVs plus essential ecosystem-service variables (EESVs).
  - A ranked list of the 15 highest-scoring variables showed that "most of these 15 variables are currently not monitored at all or not adequately monitored".
  - Lumbierres et al. 2025 review the workflows for the 84 EBVs.

  — [JRC147547](https://publications.jrc.ec.europa.eu/repository/handle/JRC147547); [CORDIS](https://cordis.europa.eu/project/id/101003553/reporting); [EurekAlert 2022](https://www.eurekalert.org/news-releases/948330); [Lumbierres et al. 2025 PDF](https://www.opendata.uni-halle.de/bitstream/1981185920/122190/1/1-s2.0-S2351989425003002-main.pdf)
- **EBV workflows paper.** Kissling et al. 2023 (preprint), "Essential Biodiversity Variable workflows: designing the freshwater, marine and terrestrial EBV workflows from data collection…". — [ARPHA preprint DOI 10.3897/arphapreprints.e101949](https://doi.org/10.3897/arphapreprints.e101949); title truncated in Crossref, publication status unverified.

### Inferences
- **The common policy chain** is observations → EV (ECV/EOV/EBV) → indicator → target:
  - ECV → Global Climate Indicators → UNFCCC Global Stocktake;
  - EOV → SDG 14 indicators and the GOOS report card;
  - EBV → GBF headline and component indicators (for example the Species Habitat Index and ProtConn, both derived from distribution and ecosystem EBVs).

  This structure is what the GEOEssential/Reyers line of work formalised.
- **Effect of GBiOS.** GBiOS, if implemented, would give EBVs a GCOS-like governance home. Until then EBVs have no intergovernmental sponsor equivalent to WMO/IOC.

### Gaps
- I did not find a joint GCOS–GOOS–GEO BON statement or a formal tri-partite cross-walk document. The only cross-walk documented in the sources I found is GOOS–GCOS (EOV ↔ ECV) [MM26] plus the GOOS BioEco–MBON (EOV ↔ EBV) agreement.
- I did not verify Guerra et al. 2019 (named in the brief). The title given there is actually Kissling et al. 2018, *Biol. Rev.* 93: 600–625, DOI 10.1111/brv.12359 (verified).
- IPBES and UNFCCC GST uses of EVs, and the GEO Work Programme 2026+, were not retrieved.

## Q4. How requirements, uncertainty and readiness are specified: comparison

### Takeaway
- **GCOS** gives numeric, technology-free requirements per product at three levels: Goal, Breakthrough and Threshold. The criteria are spatial and temporal resolution, timeliness, uncertainty (2σ) and stability (bias drift per decade).
- **GOOS** gives specification sheets: phenomena, sub-variables, supporting variables, derived products, observational requirements and data-quality metrics. These sit alongside a readiness level (concept, pilot, mature on the nine-level FOO scale) assessed for requirements, observations and data.
- **GEO BON** gives no numeric thresholds. Its "requirements" are structural: the EBV Cube netCDF standard (CF 1.8 plus ACDD, interoperable with EML), with metadata fields for spatial, temporal and taxonomic extent, resolution and uncertainty. Its readiness is assessed per dataset or workflow:
  - the Jetz et al. 2019 workflow and its metadata;
  - the BON in a Box peer review;
  - the Skidmore et al. 2021 relevance, feasibility, accuracy and maturity ranking for RS-EBVs;
  - EuropaBON's EBV specifications and its gap scoring.

### Cited Findings

**GCOS requirement levels**
- **Goal** is the "ideal requirement above which further improvements are not necessary". **Breakthrough** is the intermediate level, "which would enable additional uses within climate monitoring". **Threshold** is the "lowest level at which data remain useful". Uncertainty is expressed at **2 standard deviations** unless stated otherwise. **Stability** is the change in bias over time, quoted per decade. The requirements are "technology-free". — [GCOS-245 (OceanRep copy)](https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf), [WMO INFCOM-2 INF06](https://meetings.wmo.int/INFCOM-2/InformationDocuments/INFCOM-2-INF06-1(11-2)-2022-GCOS-ECVS-REQUIREMENTS_en.pdf), [GCOS SC-31 decision doc](https://gcos.wmo.int/sites/default/files/dec_7.9.1_sc-31_update-gcos245.pdf). Taken from search snippets; the PDFs themselves were not readable.
- **Criticism of the uncertainty requirements.** Contributors note that uncertainty "should be distinguished in random and systematic component", and that GCOS does not specify systematic errors. Compliance with uncertainty and stability "is not possible" to verify for some products. For greenhouse gases, the 2022 requirements "cannot be met" with existing sensors. — [Buchwitz, GCOS atmosphere breakout v3 (ESA CCI)](https://www.climate.esa.int/documents/1938/Buchwitz_GCOS-Atmos-breakout_v3.pdf)
- **Worked example, Marine Habitats ECV** (GCOS web table, 2022 requirements, document p. 163). The flattened table is partly ambiguous.
  - Horizontal resolution: mangrove goal 30×30 m², threshold 50×50 m²; seagrass goal 30 m, threshold 250 m.
  - Temporal resolution: mangrove goal 12 months; seagrass goal 1 week; macroalgae goal 1 month; coral goal 1 year, threshold 5–10 years.
  - Uncertainty goal 10% (areal extent) and 10% (percent cover); threshold values of 20%, 10%, 30% and 5% appear without a clear assignment to products.
  - Stability goal 10% cover per decade; threshold 50.

  — [GCOS Marine Habitats](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables/marine-habitats). **Check against the GCOS-245 PDF before quoting numbers.**
- **WMO OSCAR.** WMO OSCAR/Requirements hosts GCOS requirements, for example application area "2.5 Atmospheric Climate Monitoring (107)", which makes them machine-queryable. — [OSCAR](https://space.oscar.wmo.int/applicationareas/view/34)

**GOOS spec sheets and readiness**
- Each EOV has a specification sheet: phenomena, sub-variables, supporting variables, derived products, observational requirements, data quality metrics. The sheets are developed with the observing communities and are being moved to a GOOS–GCOS template. — [Frontiers 2026](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2026.1737002/xml); "currently under revision" — [GOOS EOV page](https://goosocean.org/what-we-do/framework/essential-ocean-variables/)
- The spec-sheet guide has one section for policy and decision makers and one for data managers. The sheets for all 12 BioEco EOVs were updated under the EU BioEcoOcean project, which frames maturation as concept (TRL 1–3) to pilot or mature (TRL 5–7).
  - Note: this is a TRL vocabulary, not the FOO scale.
  - A GOOS cross-panel workshop proposed renaming FOO level 6 "pilot" to "proven capability". **Whether this was adopted is unconfirmed.**

  — [CORDIS BioEcoOcean 101136748](https://cordis.europa.eu/project/id/101136748/reporting); [OceanExpert docs](https://oceanexpert.org/downloadFile/58891); [Palacz, Arctic Obs Summit 2022](https://zenodo.org/records/6445858/files/Arctic-Obs-Summit-2022-WG2_EOV-framework_Palacz.pdf)

**GEO BON data standard and readiness**
- **EBV Cube Standard.** The EBV Data Portal uses a "biodiversity-specific metadata standard called the EBV Cube Standard", built on ACDD and interoperable with EML. ebvcube (R; Quoss et al. 2021, CRAN) creates and reads EBV netCDFs with CF 1.8/ACDD metadata. — [ResearchGate: Langer et al. 2022 BISS 6: e93593, DOI 10.3897/biss.6.93593](https://www.researchgate.net/publication/362877269_Cataloging_Essential_Biodiversity_Variables_with_the_EBV_Data_Portal); [ebvcube manual](https://www.vps.fmvz.usp.br/CRAN/web/packages/ebvcube/ebvcube.pdf)
- **Uncertainty fields.** The EML-EBV profile (v0.5) defines uncertainty fields for the spatial, temporal and taxonomic dimensions. Spatial uncertainty covers "precision and accuracy of coordinates… wrongly recorded coordinates, imprecise sampling locations". — [GEO BON EML-EBV profile](https://geobon.org/terms/eml-ebv-profile.html)
  - Inference: this documents uncertainty in the input data. Unlike GCOS, it sets no target accuracy.
- **Species-population EBVs.** Jetz et al. 2019, "Essential biodiversity variables for mapping and monitoring species populations", *Nat Ecol Evol* 3: 539–551, DOI 10.1038/s41559-019-0826-1. It defines the workflow from raw data to species distribution and abundance EBVs, with metadata requirements. — Crossref-verified; full text not re-read, so the details of its tiers are not confirmed here.
- **Distribution and abundance EBVs.** Kissling et al. 2018, *Biol. Rev.* 93: 600–625, DOI 10.1111/brv.12359. It covers the building of species distribution and abundance EBVs at a global scale and argues that metadata needed to assess the fitness for purpose of datasets should be standardised. — [PDF copy](https://www.economy4humanity.org/commons/library/brv.12359.pdf) (search snippet)
- **RS-EBV ranking.** Skidmore et al. 2021 ranked RS-EBVs on relevance, feasibility, accuracy and maturity. This is effectively a readiness ranking for the remote-sensable EBVs. — [DOI](https://www.doi.org/10.1038/s41559-021-01451-x)
- **BON in a Box peer review.** Reviewers check whether assumptions and limitations are stated and whether uncertainty measures are included. — see the background notes, Q1 ([peer review](https://geo-bon.github.io/bon-in-a-box-pipeline-engine/peer_review.html))

### Comparison summary (inferred from the findings above)

| Dimension | GCOS ECV | GOOS EOV | GEO BON EBV |
|---|---|---|---|
| Unit of specification | ECV product (to become "quantities" after the rationalisation) | EOV, its sub-variables and derived products | EBV dataset (a cube per taxon or ecosystem, metric, scenario) |
| Numeric requirements | Yes: Goal, Breakthrough and Threshold for resolution, timeliness, uncertainty (2σ) and stability (per decade) | Partly: observational requirements and data-quality metrics on the spec sheets | No global numbers; extent, grain and uncertainty are documented in metadata. EuropaBON D4.1 adds spatial, temporal and taxonomic specifications for the 84 European EBVs. |
| Uncertainty concept | Target measurement uncertainty and stability (metrological) | Data-quality metrics and best practices (OBPS) | Descriptive uncertainty metadata; model-based uncertainty (SDM ensemble, bootstrap) left to each workflow |
| Readiness or maturity | Implicit; CDR/ECV Inventory coverage against the requirements | Explicit: FOO concept, pilot, mature (9 levels × requirements, observations, data); TRL in BioEcoOcean | Ad hoc: Skidmore 2021 RS-EBV maturity; BON in a Box review tiers; EuropaBON scoring |
| Review cycle | About 5 years (SR → IP → Requirements); next Status Report 2027; rationalisation ends 2028 | Panel-driven; 5-year review aligned with GCOS proposed in 2026 | No formal cycle found |

### Gaps
- I could not quote GOOS numeric requirements for the marine-mammal or fish EOVs (the spec sheets are under revision and were not fetched).
- I found no named GEO BON "EBV readiness level" scale. The brief's "EBV readiness assessments" appears to refer to the separate papers listed above, not to one standard.
- I could not verify the details of the Jetz et al. 2019 "workflow tiers".

## Q5. How monitoring gaps and accuracy are assessed in each framework

### Takeaway
- **GCOS** runs the most systematic gap process. Status reports (2021; next one 2027) are followed by Implementation Plan actions. The space-agency side has the CEOS/CGMS WGClimate ECV (now CDR) Inventory and its gap analyses against GCOS requirements.
- **GOOS** tracks the delivery of observing networks through OceanOPS and the GOOS Report Card, and tracks EOV readiness through the panels. It has no quantitative per-EOV gap percentages in the 2026 review.
- **Biodiversity** gaps are assessed bottom-up by research papers rather than by an operational agency:
  - data-source to EBV mapping (Proença et al. 2017);
  - the information basis for distributions (Meyer et al. 2015);
  - sampling bias (Hughes et al. 2021);
  - EuropaBON's quantified gaps (Santana et al. 2025).

### Cited Findings

**GCOS and CEOS**
- **Inventory.** The WGClimate ECV Inventory became the **CDR Inventory in Dec 2025**, with rolling updates. It held 917 CDRs at its 2017 launch and 1,304 in 2025.
- **Coverage.** The 2024 gap analysis found data records for 35 of 37 space-accessible ECVs. A 2026 CEOS/CGMS/GEO submission to the UNFCCC reports 40 of 42; the denominators differ, so the two are not comparable.
- **Older gaps.** Earlier inventories had no entries for above-ground biomass (older; may be outdated).
- **Upcoming work.** Further gap analyses (sea level, Earth radiation budget) are due by the end of 2028. A CEOS deliverable supporting the ECV rationalisation (CMRS-25-03) was reported as overdue.

— [WGClimate ECV-Inventory Gap Analysis Report 2024](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_ECV-Inventory_Gap_Analysis_Report_V1.0.pdf); [Space Agency Response to GCOS-IP v1.2, May 2026](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/Space_Agency_Response_GCOS-IP_2024_v1.2_May2026.pdf); [WGClimate CAP 2024](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_CoordinatedActionPlan_2024_v2.pdf); [CEOS deliverables](https://deliverables.ceos.org/task_manager/deliverables/872/); [CEOS/CGMS/GEO EID 2026](https://unfccc.int/sites/default/files/resource/CEOS_CGMS_GEO_EID%202026.pdf). These figures come from search snippets of these documents; I did not re-read the PDFs.

**GOOS**
- GOOS recognises 13 mature observing networks and 4 emerging ones. Network status is reported through the OceanOPS GOOS report (ocean-ops.org/goosreport). The 2026 review gives no quantitative gap assessment and no percentage of EOVs per readiness level. — [Frontiers 2026](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2026.1737002/xml)

**Biodiversity**
- **Data sources to EBVs.** Proença et al. 2017, "Global biodiversity monitoring: From data sources to Essential Biodiversity Variables", *Biol. Conserv.* 213: 256–263, DOI 10.1016/j.biocon.2016.07.014. — Crossref-verified; content not re-read.
- **Distribution data priorities.** Meyer et al. 2015, "Global priorities for an effective information basis of biodiversity distributions", *Nat. Commun.* 6: 8221, DOI 10.1038/ncomms9221. — Crossref-verified.
  - Background, not re-verified: it quantified gaps in the GBIF-mediated distribution data relative to expectations, and identified countries where extra data mobilisation would be most effective.
- **Sampling bias.** Hughes et al. 2021, "Sampling biases shape our view of the natural world", *Ecography* 44: 1259–1269, DOI 10.1111/ecog.05926. — Crossref-verified.
  - Background, not re-verified: it documents taxonomic and geographic biases in GBIF records, concentrated in high-income countries and charismatic taxa.
- **EuropaBON gaps.** Santana et al. 2025, *Conservation Letters* 18(5): e13134, DOI 10.1111/conl.13134. It quantifies shortfalls of transnational monitoring against what 48 EBVs need. Details are in the background notes, Q1.
- **EO gaps for SDGs.** Masó et al. 2020 analyse EO-variable gaps that arise from missing observational networks, with an SDG focus. — [DOAJ](https://doaj.org/article/baca115c15c740b2957b03753f5bf48f)
- **Tiered confidence systems (from the background notes, Q2).** Operational examples of confidence or tier systems include EUSeaMap confidence (minimum of the components), OSPAR QSR confidence with an "inconclusive" rule, Art. 17 estimate-quality fields, and b3gbi bootstrap confidence intervals. The IPCC-like Tier 1–3 scheme for EBVs proposed there is not a published standard.

### Inferences
- **How "accuracy" is stated differs:**
  - GCOS: a prospective target (the uncertainty an observing system must achieve);
  - GOOS: a data-quality metric with best practice per network;
  - EBVs: a retrospective description (the uncertainty that the data and model have).

  A combined gap analysis for species abundance therefore has to translate EBV uncertainty layers (for example ensemble SD or bootstrap CV) into GCOS-style thresholds, such as "a trend detectable at x% per decade with 2σ confidence". No such thresholds have been published for abundance EBVs or EOVs.
- **Tier analogues:**
  - IPCC inventory Tiers 1–3 (default factors, then country-specific factors, then models and direct measurement);
  - SEEA EA condition accounts, with their tiers of data quality;
  - the IUCN Red List of Ecosystems / Red List data-quality qualifiers;
  - GBIF data-quality flags.

  Together these give the vocabulary for an EBV accuracy tier. I did not retrieve sources on SEEA EA or the Red List of Ecosystems in this run.

### Gaps
- I did not retrieve the current GOOS report card figures, BioEco readiness percentages, or OBIS gap products.
- I found no published GCOS-style numeric requirements (Goal, Breakthrough, Threshold) for any EBV or BioEco EOV. This is an important absence in itself.
- I did not retrieve the SEEA EA tiering, the IUCN Red List of Ecosystems data-quality rules or the GBIF data-quality framework.

## Datasets
- **GCOS ECV Requirements 2022** (GCOS-245). Table of Goal, Breakthrough and Threshold per ECV product; republished in WMO OSCAR. A 2025 update is cited as "GCOS-245, 2025 update" in Martín Míguez et al. 2026 (not verified).
- **CEOS/CGMS CDR Inventory** (formerly the ECV Inventory), with 1,304 CDRs in 2025.
- **GEO BON EBV Data Portal datasets** (EBV Cube netCDF).
- **GOOS BioEco EOV specification sheets** (12) and the BioEco metadata portal.
- **OBIS and GBIF occurrence data and cubes** (input to the species-population EBVs and EOVs).
- **EuropaBON D4.1**: specifications of the 84 EBVs plus EESVs.
- **EMODnet Seabed Habitats EOV products** (seagrass, macroalgae, coral). See the background notes.

## URLs / data portals
- GCOS ECVs: https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables
- WMO OSCAR/Requirements: https://space.oscar.wmo.int/
- CEOS WGClimate (CDR Inventory): https://ceos.org/ourwork/workinggroups/climate/ (path not individually verified)
- GOOS EOVs: https://goosocean.org/what-we-do/framework/essential-ocean-variables/
- GOOS BioEco portal: https://bioeco.goosocean.org/
- OceanOPS GOOS report: https://www.ocean-ops.org/goosreport/
- GEO BON EBVs: https://geobon.org/ebvs/what-are-ebvs/
- GEO BON EBV Data Portal: https://portal.geobon.org/
- EML-EBV profile: https://geobon.org/terms/eml-ebv-profile.html
- BON in a Box: https://boninabox.geobon.org/
- EuropaBON on CORDIS: https://cordis.europa.eu/project/id/101003553
- BioEcoOcean on CORDIS: https://cordis.europa.eu/project/id/101136748

## APIs and web services
- **GEO BON EBV Portal REST API**: https://portal.geobon.org/api/v1/ebv (lists EBV classes and datasets as JSON).
- **ebvcube** R package (CRAN, DOI 10.32614/cran.package.ebvcube): reads and writes EBV netCDF.
- **WMO OSCAR**: a web interface to the requirement and capability databases (programmatic API not verified).
- **OBIS API** (https://api.obis.org) and **GBIF API** (https://api.gbif.org): occurrence inputs (background; not re-checked in this run).

## References
DOIs were verified on Crossref on 21 Dec 2026 unless marked otherwise.

- Bojinski, S. et al. (2014) The concept of essential climate variables in support of climate research, applications, and policy. *BAMS* 95(9): 1431–1443. https://doi.org/10.1175/BAMS-D-13-00047.1
- Pereira, H.M. et al. (2013) Essential biodiversity variables. *Science* 339: 277–278. https://doi.org/10.1126/science.1229931
- Lindstrom, E. et al. (2012) A Framework for Ocean Observing. UNESCO, IOC/INF-1284. https://www.jodc.go.jp/jodcweb/info/ioc_doc/INF/211260e.pdf (the DOI 10.5270/OceanObs09-FOO did not resolve on Crossref)
- Miloslavich, P. et al. (2018) Essential ocean variables for global sustained observations of biodiversity and ecosystem changes. *Glob. Change Biol.* 24: 2416–2433. https://doi.org/10.1111/gcb.14108
- Muller-Karger, F.E. et al. (2018) Advancing marine biological observations and data requirements of the complementary EOVs and EBVs frameworks. *Front. Mar. Sci.* 5: 211. https://doi.org/10.3389/fmars.2018.00211
- Martín Míguez, B., Heslop, E., Bax, N. et al. (2026) GOOS Essential Ocean Variables: the backbone of a sustained and evolving global ocean observing system. *Front. Mar. Sci.* 13: 1737002. https://doi.org/10.3389/fmars.2026.1737002
- Kissling, W.D. et al. (2018) Building essential biodiversity variables (EBVs) of species distribution and abundance at a global scale. *Biol. Rev.* 93: 600–625. https://doi.org/10.1111/brv.12359
- Jetz, W. et al. (2019) Essential biodiversity variables for mapping and monitoring species populations. *Nat. Ecol. Evol.* 3: 539–551. https://doi.org/10.1038/s41559-019-0826-1
- Navarro, L.M. et al. (2017) Monitoring biodiversity change through effective global coordination. *Curr. Opin. Environ. Sustain.* 29: 158–169. https://doi.org/10.1016/j.cosust.2018.02.005
- Proença, V. et al. (2017) Global biodiversity monitoring: From data sources to Essential Biodiversity Variables. *Biol. Conserv.* 213: 256–263. https://doi.org/10.1016/j.biocon.2016.07.014
- Skidmore, A.K. et al. (2021) Priority list of biodiversity metrics to observe from space. *Nat. Ecol. Evol.* 5: 896–906. https://doi.org/10.1038/s41559-021-01451-x (author corrections published in 2021)
- Gonzalez, A. et al. (2023) A global biodiversity observing system to unite monitoring and guide action. *Nat. Ecol. Evol.* 7: 1947–1952. https://doi.org/10.1038/s41559-023-02171-0
- Reyers, B. et al. (2017) Essential Variables help to focus Sustainable Development Goals monitoring. *Curr. Opin. Environ. Sustain.* 26–27: 97–105. https://doi.org/10.1016/j.cosust.2017.05.003
- Masó, J., Serral, I., Domingo-Marimon, C., Zabala, A. (2020) Earth observations for sustainable development goals monitoring based on essential variables and driver-pressure-state-impact-response indicators. *Int. J. Digit. Earth* 13(2): 217–235. https://doi.org/10.1080/17538947.2019.1576787
- Lehmann, A. et al. (2020) Towards integrated essential variables for sustainability. *Int. J. Digit. Earth* 13(2): 158–165. https://doi.org/10.1080/17538947.2019.1636490
- Giuliani, G. et al. (2020) Essential Variables for Environmental Monitoring: What Are the Possible Contributions of Earth Observation Data Cubes? *Data* 5(4): 100. https://doi.org/10.3390/data5040100
- Patias, P. et al. (2019) Essential variables: describing the context, progress, and opportunities for the remote sensing community. *Proc. SPIE* 11174: 111740C (seen only in a reference list; not verified)
- Meyer, C. et al. (2015) Global priorities for an effective information basis of biodiversity distributions. *Nat. Commun.* 6: 8221. https://doi.org/10.1038/ncomms9221
- Hughes, A.C. et al. (2021) Sampling biases shape our view of the natural world. *Ecography* 44: 1259–1269. https://doi.org/10.1111/ecog.05926
- Santana, J. et al. (2025) Large Biodiversity Monitoring Gaps Remain Across Europe. *Conserv. Lett.* 18(5): e13134. https://doi.org/10.1111/conl.13134
- Langer, C. et al. (2022) Cataloging Essential Biodiversity Variables with the EBV Data Portal. *Biodiv. Inf. Sci. Stand.* 6: e93593. https://doi.org/10.3897/biss.6.93593
- Quoss, L., Fernandez, N., Langer, C., Valdez, J., Pereira, H. (2021) ebvcube: Working with netCDF for Essential Biodiversity Variables. R package. https://doi.org/10.32614/cran.package.ebvcube (Crossref lists the first author of the CRAN record as Oceguera Conchas, 2022; the author lists conflict)
- Kissling, W.D. et al. (2023, preprint) Essential Biodiversity Variable workflows: designing the freshwater, marine and terrestrial EBV workflows… *ARPHA Preprints*. https://doi.org/10.3897/arphapreprints.e101949
- GCOS (2022) The 2022 GCOS Implementation Plan (GCOS-244) and The 2022 GCOS ECVs Requirements (GCOS-245). WMO. https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf (I did not read the content directly)
- CEOS WGClimate (2024) ECV-Inventory Gap Analysis Report V1.0. https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_ECV-Inventory_Gap_Analysis_Report_V1.0.pdf
- CEOS/CGMS (2026) Space Agencies' Response to the 2022 GCOS Implementation Plan, v1.2 (May 2026). https://ceos.org/document_management/Working_Groups/WGClimate/Documents/Space_Agency_Response_GCOS-IP_2024_v1.2_May2026.pdf
- van der Wel, N., Bombelli, A. (2026) The Global Climate Observing System (GCOS) and the Global Cryosphere Watch (GCW). WGMS General Assembly, Zurich, 18 June 2026 (slides). https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf
