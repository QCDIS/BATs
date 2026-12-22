# EBV prioritisation and policy links: GEO BON, EuropaBON (70 → 84 EBVs), EBOCC, BMD, and EU/GBF policy instruments

Research date: 2026-12-21. About 35 tool calls.

Several primary PDFs could only be read by downloading them and converting them with `pdftotext`. These were:
- Santana et al. 2025
- CBD decision 16/31
- the GEO BON CBD submission
- EuropaBON D4.1

The EUR-Lex HTML pages (NRR 2024/1991, MSFD Decision 2017/848) returned empty content. The article-level details for those two instruments are therefore flagged as unverified in the Gaps sections.

Background notes from an earlier study are reused where noted: [ebv_framework_species_abundance.md](../../RESEARCH-Marine_Mammel_EBV-Claude/research_notes/ebv_framework_species_abundance.md). That folder is read-only.

## Q1. GEO BON: what are the current EBV classes and EBV names, and have any been renamed since 2013/2017?

### Takeaway
GEO BON currently lists **6 EBV classes and 21 EBV names**. The class is called **"Ecosystem functioning"**, not "Ecosystem function". The current list includes **Reproduction** under Species traits and **Ecosystem Vertical Profile** under Ecosystem structure. The page is undated (copyright 2014–2026) and names some EBVs inconsistently, for example "Genetic diversity" in the icon list versus "Intraspecific genetic diversity" in the table.

### Cited Findings
- The page has 6 classes and 21 EBV names. The page's own wording is given below. — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
  - **Genetic composition** (4 names):
    - **Intraspecific genetic diversity**: "The variation in DNA sequences among individuals of the same species." The icon list calls it "Genetic diversity (richness and heterozygosity)".
    - **Genetic differentiation** (number of genetic units and genetic distance).
    - **Effective population size**.
    - **Inbreeding**.
  - **Species populations** (2 names):
    - **Species distributions**: "The species occurrence probability over contiguous spatial and temporal units addressing the global extent of a species group."
    - **Species abundances**: "Predicted count of individuals over contiguous spatial and temporal units addressing the global extent of a species group."
  - **Species traits** (5 names):
    - Morphology.
    - Physiology.
    - Phenology.
    - Movement.
    - **Reproduction**: "Sexual or asexual production of new individual organisms…"
  - **Community composition** (4 names):
    - Community abundance.
    - Taxonomic/phylogenetic diversity.
    - Trait diversity.
    - Interaction diversity: "The diversity and structure of multi-trophic interactions…"
  - **Ecosystem functioning** (3 names):
    - Primary productivity.
    - Ecosystem phenology.
    - Ecosystem disturbances: "Abrupt deviances in the functioning of the ecosystem from its regular dynamics."
  - **Ecosystem structure** (3 names):
    - Live cover fraction: "horizontal (or projected) fraction of area covered by living organisms", for example vegetation, macroalgae and live hard coral.
    - Ecosystem distribution: "The horizontal distribution of discrete ecosystem units."
    - **Ecosystem Vertical Profile**: "vertical distribution of biomass in ecosystems, above and below the land surface."
- The page cites:
  - Pereira et al. 2013 (*Science* 339:277–278)
  - Navarro et al. 2017 (*COSUST* 29:158–169)
  - Schmeller et al. 2017 (*Biodivers Conserv* 26:2967–2972); the page's figure is "adapted from Schmeller et al. 2017"
  - Balvanera et al. 2022 (*COSUST* 54:101152)
  - Mace & Baillie 2007
  - Oliver et al. 2015

  — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- **Page quality issues**:
  - There is no version or revision date.
  - The description shown under the Genetic composition heading is copied from Species populations.
  - The names differ between the icon list and the table.

  — [GEO BON: What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- The species population EBVs (distribution, abundance) were formalised as a space-time-species "cube" whose resolution is "adjusted to represent available evidence and acceptable levels of uncertainty". — Jetz et al. 2019, *Nat. Ecol. Evol.* 3:539–551, [doi:10.1038/s41559-019-0826-1](https://doi.org/10.1038/s41559-019-0826-1) (see the background notes)
- GEO BON's standard data format for EBVs is the EBVCube netCDF, distributed through the [EBV Data Portal](https://portal.geobon.org/). The `ebvcube` metadata requires an `ebv_class`/`ebv_name` pair drawn from the allowed list. — [ebvcube refman](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html) (see the background notes)

### Inferences
- **Changes from the 2013 list (Pereira et al. 2013), as the current page shows them.** This is inferred from the current page plus general knowledge of the 2013 table, which was not re-fetched:
  - Ecosystem function and ecosystem structure EBVs have been consolidated into the generic names "Ecosystem distribution", "Live cover fraction" and "Ecosystem Vertical Profile". These replace the original, more specific names such as "Habitat structure" and "Ecosystem extent and fragmentation".
  - The class name is now "Ecosystem functioning".
  - Reproduction, Movement and Interaction diversity are part of the current list.
  - Treat the exact rename history as **unverified**. No GEO BON change-log was found.
- For EBVCube metadata, use the names exactly as the `ebvcube` allowed list gives them. The web page's naming is not fully consistent.

### Gaps
- No GEO BON change log or versioned "EBV descriptions" document was found. Pereira et al. 2013, Schmeller et al. 2017 and Balvanera et al. 2022 were not fetched to document renames.
- The task brief included "Ecosystem disturbances" and "Reproduction" as candidate names. Both are on the current page. The brief's question about Movement versus "Migration" could not be checked against older versions.

## Q2. EuropaBON: the stakeholder process, EBV list (70 → 84), selection criteria, the gap paper(s), the EBOCC roadmap and the 2026 status

### Takeaway
EuropaBON reached its EBV list through an 18-month stakeholder and expert process. The D4.1 deliverable (Junker et al., posted February 2023) lists **70 EBVs**: 32 terrestrial, 20 freshwater and 18 marine. Later EuropaBON outputs give **84 EBVs**:
- the GitHub EBV-Descriptions master list,
- Santana et al. 2025, *Conservation Letters*,
- Kissling et al. 2026, *Nature Reviews Biodiversity*.

The 2025 gap paper assessed 48 of these 84 EBVs (the in-situ, field-based ones). About 20% of them (11 of 48) have no transnational data integration. For 79% of them, integration covers fewer than 70% of countries.

The European Biodiversity Observation Coordination Centre (EBOCC) is proposed in the 2026 roadmap. It is now in a **2026–2028 EU Preparatory Action** (contract EC-ENV/2025/OP/0021). That action operationalises a limited set of EBVs: terrestrial habitats, freshwater benthic invertebrates, freshwater habitats, seagrass habitats, marine mammals and pollinators. These closely overlap the BMD priority EBVs.

### Cited Findings

**Stakeholder process and the 70-EBV list (D4.1).** All points below are from Junker J., Beja P., Brotons L., … Pereira H.M. (2023), *D4.1 List and specifications of EBVs and EESVs for a European wide biodiversity observation network*, ARPHA Preprints, posted 24/02/2023, submitted to RIO. [doi:10.3897/arphapreprints.e102530](https://doi.org/10.3897/arphapreprints.e102530); [landing page](https://preprints.arphahub.com/article/102530/). The text was extracted from the PDF.
- **Workshop and rapid survey**: the first open (virtual) stakeholder workshop, held in May 2021 as part of the User & Policy Needs Assessment, attracted 362 participants. A rapid survey run before it produced a list of 75 EBVs.
- **Review rounds**:
  - The first internal review covered 243 candidate variables.
  - The second internal review balanced realms and classes, matched the list to the EU Nature Directives, and addressed three EU policy missions: general trends, restoration, and ecosystem services. It produced **46 EBVs**.
  - The **EBV expert workshop on 29 April 2022** had 64 of 135 invited researchers attending. It expanded the list to more than 90 EBVs.
  - A third review produced **72 EBVs** (33 terrestrial, 22 freshwater, 17 marine). It removed EBVs that were redundant, insufficiently specified, derivable from others, or not feasible at European scale.
- **KCBD meeting**: the European Commission Knowledge Centre for Biodiversity (KCBD) biodiversity monitoring ad hoc group met on 7 October 2022 in Brussels. Attendees included DG ENV, DG MARE, DG AGRI, DG RTD, the EEA, REA, Biodiversa+, SYKE and GBIF. They rated the policy relevance and feasibility of each of the 72 EBVs.
- **Fourth review and final count**: from June to December 2022, fact sheets were written for each EBV, giving its definition, metrics, spatial and temporal resolution, and taxonomic scope. This produced "**70 unique, feasible, policy-relevant and sufficiently specified EBVs**".
  - By realm: **32 terrestrial, 20 freshwater, 18 marine**.
  - By focus: 37 species-focused and 33 ecosystem-focused.
  - 46% (n=32) are to be modelled at 10 km² or finer.
  - 54% (n=38) are to be modelled every five years or more often.
  - Birds are the most represented taxon (n=9), followed by mammals (n=6).
- **D4.1 rows relevant to BMD**:
  - **#26 Marine – Species distributions of marine mammals**: presence/absence or probability of occurrence, 10×10 to 50×50 km, every 3 or 6 years. The taxonomic scope is the marine mammals in the review of Member States' 2018 MSFD D1 reports.
  - **#28 Marine – Species distributions of benthic marine invertebrates**: 10×10 to 50×50 km, seasonal to annual. Linked to MSFD D6 (sea-floor integrity) and D1 (benthic habitats).
  - **#34 Marine – Ecosystem distribution of marine seagrass habitats**: 10×10 m to 300×300 m, every 3 or 6 years. The seagrass covers are those defined by EMODnet Seabed Habitats.
  - **#12 Freshwater – Ecological Quality Ratio (EQR) of benthic invertebrates**: river catchments, every 2–3 years.
  - **#16 Freshwater – Ecosystem distribution of freshwater EUNIS habitats**: 100 m to 1 km, annual.
  - **#67 Terrestrial – Connectivity of EUNIS habitats**: connectivity indices, annual.
- **Selection criteria**, in D4.1's own words: policy relevance, feasibility, and sufficient specification. The earlier workflow-templates document describes the 70 EBVs as "policy-relevant for the EU, and measurable with available and existing technologies and with a proven track record of feasibility in ongoing initiatives". — [EuropaBON EBV workflow templates, Zenodo 10.5281/zenodo.10680436](https://zenodo.org/records/10680436) (see the background notes)
- **User and policy needs paper**: Moersberger H. et al. (2024), "Biodiversity monitoring in Europe: User and policy needs", *Conservation Letters* 17(5): e13038, [doi:10.1111/conl.13038](https://doi.org/10.1111/conl.13038), CC BY.
  - It used a four-step stakeholder engagement process with more than 300 stakeholders.
  - It found taxonomic, spatial and temporal gaps and biases.
  - It recommended a European Biodiversity Observation Coordinating Centre.

  — [IIASA repository](https://pure.iiasa.ac.at/19849); [IIASA news Jul 2024](https://iiasa.ac.at/news/jul-2024/what-do-we-need-for-better-biodiversity-monitoring-in-europe)
- The 2022 user and policy needs assessment report is also available. — [EuropaBON User & Policy Needs Assessment, March 2022 (PDF)](https://knowledge4policy.ec.europa.eu/sites/default/files/EuropaBON_User-and-Policy-Needs-Assessment_Final-March2022.pdf)

**The 84-EBV list**
- The EuropaBON GitHub wiki "Master EBV List" holds "all 84 EBV definitions in one view". It is organised realm → six classes, with a coding system. It was last edited on 30 April 2024. — [EuropaBON/EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki)
- Wiki page titles relevant to BMD:
  - "Ecosystem distribution of marine seagrass habitats"
  - "Species distributions of marine mammals"
  - "Phenology of migration of highly migratory marine mammals"
  - "Species distributions of benthic marine invertebrates"
  - "Community abundance of functional groups of soft bottom benthic macroinvertebrate communities"
  - "Ecosystem distribution of freshwater EUNIS Habitats"
  - "River Connectivity – Free river flow"
  - "Connectivity of terrestrial ecosystem habitat types"

  — [EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki)
- Santana et al. 2025 state that gaps "were evaluated for 48 EBVs (Table S1), out of 84 previously identified in collaboration with stakeholders for Europe-wide monitoring (Junker et al. 2023; EuropaBON 2023)". — [Santana et al. 2025, UvA PDF](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf)

**The 2025 gap paper: Santana J., Porto M., Morán-Ordóñez A., Brotons L., Junker J., Kissling W.D., … Pereira H.M., Moreira F., Beja P. (2025), "Large Biodiversity Monitoring Gaps Remain Across Europe", *Conservation Letters* 18(5): e13134, [doi:10.1111/conl.13134](https://doi.org/10.1111/conl.13134), CC BY.** It was received in October 2024 and accepted on 29 July 2025. All points below are from the [UvA PDF](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf).
- **Scope**: 48 EBVs requiring in-situ, field-based data. Satellite-derived EBVs were excluded. The 48 span all six classes and all three realms.
  - Countries assessed: 27 EU Member States plus 20 non-EU countries (n=47).
  - Marine EBVs were assessed only for coastal countries. The text says n=32, but a figure caption says 22. This is an internal inconsistency in the paper.
- **Method**: six gap types (G1–G6), scored with ten criteria (C1–C10) adapted from Kissling et al. 2018.
  - G1 Integration (who?).
  - G2 Sampling protocols (how?).
  - G3 Entity (what?).
  - G4 Spatial sampling (where?): spatial coverage and minimum sampling unit.
  - G5 Temporal sampling (when?):
    - baseline before 2012;
    - ongoing in 2021;
    - time series of two years or more;
    - sampling frequency at or above the EBV's required resolution.
  - G6 Accessibility.
  - Within a gap type, scoring was one-out-all-out.
- **Results**:
  - Data for **11 of 48 EBVs** were not integrated transnationally:
    - 3 genetic composition EBVs;
    - 1 freshwater zooplankton EBV;
    - 3 on lichens, disease vectors and crop pests;
    - 3 on fungi and plant phenology;
    - 1 on aerial biomass of bats.
  - The remaining EBVs could draw on more than 25 transnational initiatives.
  - For **79%** of the analysed EBVs, integration covered fewer than 70% of countries.
  - The largest gaps were in spatial and temporal sampling design: site density too low, sampling units too coarse, sampling too infrequent, and few long time series.
  - Marine data are integrated mostly at regional-sea level (North Sea, Baltic, Northeast Atlantic, Black Sea, Mediterranean).
  - There were major gaps in data accessibility.
  - Gaps were smaller for EU Member States, and also for the UK and Norway.
  - Data were most complete for birds and butterflies, and for EBVs fed by WFD monitoring.
- The paper explicitly supports "the EU Biodiversity Observation Coordination Centre (Moersberger et al. 2024; Liquete et al. 2024)". It uses the EuropaBON and MarBioME (Jessop et al. 2022) databases.

**Related bottleneck paper (late 2026)**
- Morán-Ordóñez A., Blasi M., Santana J., Beja P., … Pereira H.M., Brotons L., "Europe's bottlenecks to the operationalisation of Essential Biodiversity Variables for Environmental Policy Support". The publisher is Springer Nature (ISSN 2731-4243), the DOI is [10.1038/s44185-026-00147-4](https://doi.org/10.1038/s44185-026-00147-4), and the JRC record is dated 2026-11-04.
  - It evaluated **17 coordinated European monitoring programmes** against the 84 EBVs.
  - It identified four bottlenecks: (1) misalignment between monitoring outputs and EBV definitions; (2) insufficient taxonomic, spatial and temporal coverage; (3) limited open access; (4) incomplete workflow automation.
  - Under-represented groups are freshwater zooplankton, lichens, terrestrial arthropods and crop pests.
  - Marine EBVs are constrained by fragmented monitoring and inconsistent protocols.

  — [JRC repository JRC147547](https://publications.jrc.ec.europa.eu/repository/handle/JRC147547)

**Roadmap and EBOCC**
- **Roadmap paper**: Kissling W.D. et al. (2026), "Building the backbone for Europe's biodiversity monitoring", *Nature Reviews Biodiversity*, [doi:10.1038/s44358-026-00140-6](https://doi.org/10.1038/s44358-026-00140-6). UvA news dated 23 February 2026. The lead author is Kissling (UvA) and the senior author Pereira (iDiv/MLU).
  - It identifies **84 EBVs** as the backbone. Examples are bird abundance, insect phenology, seagrass extent, genetic diversity and ecosystem productivity.
  - It proposes an **EBOCC** as an EU-level body. Its roles would be to coordinate workflows, harmonise methods, keep data governance transparent, align monitoring with policy, and act as a hub for national and EU data infrastructures.
  - The European Parliament has approved a **preparatory action** for it.
  - It aligns with the Biodiversity Strategy 2030, the NRR, the Birds, Habitats, Water Framework and Marine Strategy Framework Directives, the GBF, IPBES and GEO BON.
  - The UvA news item gives no timeline and no costs.

  — [UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system); [IIASA news](https://iiasa.ac.at/news/feb-2026/roadmap-for-europes-biodiversity-monitoring-system); [IIASA Pure 21350](https://pure.iiasa.ac.at/21350)
- **Publication date conflict**: Knowledge4Policy lists the roadmap as published on 24 February 2026, while a JRC repository record is dated 2026-05-06. — [Knowledge4Policy](https://knowledge4policy.ec.europa.eu/node/84746_ga); [JRC143533](https://publications.jrc.ec.europa.eu/repository/handle/JRC143533)
- **EuropaBON's EBOCC proposal**: EuropaBON ended in 2024. Under the project, stakeholders formulated the mission of the centre and terms of reference for a permanent EBOCC.
  - The vision is to help the EU coordinate observation, data, modelling, knowledge and capacity-building systems "by 2030".
  - "The EU Parliament and European Commission have already taken action to set up EBOCC."

  — [CORDIS Results-in-Brief, updated 1 Nov 2024](https://cordis.europa.eu/article/id/454278-improving-europe-s-biodiversity-monitoring)
- The EuropaBON proposal document is listed as an ARPHA preprint (128042). Its text was blocked by bot protection. — [IIASA Pure 19737 PDF](https://pure.iiasa.ac.at/19737/1/preprints_article_128042_en_1.pdf)
- **EBOCC Preparatory Action (2026–2028)**: contract **EC-ENV/2025/OP/0021**, running from **1 January 2026 to 31 December 2028**. Its objective is to "test and implement a European Biodiversity Observation Coordination Centre (EBOCC)" on the basis of the EuropaBON proposal. — [INBO project page](https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo)
  - **EBVs to be operationalised**: "a limited set of terrestrial, freshwater and marine EBVs proposed in EuropaBON", plus associated conservation-status variables. These are **terrestrial habitats, freshwater benthic invertebrates, freshwater habitats, seagrass habitats, marine mammals and pollinators**.
  - **Further aims**: reduce Member States' reporting burden, and support their statutory monitoring and reporting obligations.

  — [INBO project page](https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo)
- **Consortium**: adelphi leads. The Environment Agency Austria handles project management and leads the tasks on data mobilisation and integration and on analysis and visualisation. Named partners are OFB (France) and SYKE (Finland); INBO participates.
  - The consortium will map existing monitoring practices and data flows for six thematic areas. The page names five: terrestrial, freshwater benthic invertebrates, freshwater habitats, marine mammals and seagrass.
  - It will build capacity for NRR **Article 10 pollinator monitoring (EU-PoMS)**.
  - It is meant to reduce the reporting burden under the NRR, the Birds and Habitats Directives, the WFD and the MSFD.

  — [Umweltbundesamt news, 10 Feb 2026](https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center); [SYKE project page](https://www.syke.fi/en/projects/ebocc)
- EMODnet has published an expert contribution to the EBOCC. — [EMODnet](https://emodnet.ec.europa.eu/en/emodnet-expert-contribution-european-biodiversity-observation-coordination-centre-ebocc)
- **EBV workflow workshop**: 22–24 February 2023, with 520 registered participants. Its output is 297 pages of EBV workflow templates. — [Zenodo 10680436](https://zenodo.org/records/10680436) (see the background notes)

### Inferences
- **70 versus 84 EBVs.** D4.1 (February 2023) says 70. It also announced a webinar and a final public review of the GitHub list. The GitHub master list, Santana et al. 2025 (citing "Junker et al. 2023; EuropaBON 2023") and the 2026 roadmap all say 84.
  - The most plausible explanation is that the post-D4.1 public review and the specification work (fact sheets on GitHub, last edited April 2024) grew the list from 70 to 84. No source was found that states the reason explicitly. **Treat "70 → 84 via public review" as an inference.**
  - D4.1 row numbers run to 73 even though it states 70 EBVs, which suggests that renumbering and merging were still going on.
- The **EBOCC Preparatory Action EBV set** is: terrestrial habitats; freshwater benthic invertebrates; freshwater habitats; seagrass; marine mammals; pollinators. It overlaps almost one-to-one with the BMD priority EBVs in the brief (connectivity of terrestrial habitats, seagrass distribution, benthic invertebrates, freshwater habitats, marine mammal abundance). BMD outputs could therefore feed the EBOCC pilot directly. This is an inference; no source states the link.
- **Marine mammals in EuropaBON are specified only as a distribution EBV** (D4.1 #26; 10–50 km; every 3 or 6 years), not as an abundance EBV. A BMD "species abundance of marine mammals" product would therefore extend the EuropaBON specification.
- **"2026 milestones" that can be verified**:
  - The roadmap was published (February 2026).
  - The EBOCC Preparatory Action started (January 2026).
  - National restoration plans under the NRR are due by **1 September 2026** (see Q4).
  - The Art. 17 2019–2024 data were delivered (July 2025) and are being assessed in 2026.

### Gaps
- No public document found states when and why the EuropaBON list went from 70 to 84 EBVs. The full 84-name master list page was not fetched. Only the wiki index was.
- The EBOCC preparatory action's budget, full partner list and milestones were not found. The European Parliament budget line and amount are unknown. No Commission press release was found.
- The EuropaBON D2.3 EBOCC proposal (ARPHA preprint 128042) was blocked. Its governance and cost estimates are not captured.
- The brief's "Junker et al. 2023 'Towards an animal economics…'" could not be matched to any source. The relevant Junker et al. 2023 output is D4.1 (cited above). "Hirsch" was not found as a EuropaBON author in the sources consulted.
- No 2026 Biodiversa+ monitoring partnership details or Horizon Europe biodiversity-monitoring call IDs were researched within the budget.

## Q3. Biodiversity Meets Data (BMD): what are its priority EBVs, and what are its VRE and BAT concepts?

### Takeaway
BMD is a Horizon Europe project:
- Grant **101181294**, topic HORIZON-CL6-2024-BIODIV-01-2, "Digital for nature".
- Duration **1 March 2025 to 28 February 2029**.
- EU contribution €7.27 M.
- Coordinator: **Naturalis**.

It is building a Single Access Point, multi-dimensional data cubes, and realm-specific **Virtual Research Environments (VREs)** for terrestrial, freshwater and marine monitoring. **No public BMD source naming its priority EBVs was found.** CORDIS does not mention EBVs at all, and the project website returned no readable content. The five priorities in the brief match EuropaBON EBV names and the EBOCC pilot set, but they could not be verified from public BMD documents.

### Cited Findings
- **CORDIS project record**: grant 101181294, programme HORIZON.2.6, topic HORIZON-CL6-2024-BIODIV-01-2 "Digital for nature".
  - Dates: 1 March 2025 to 28 February 2029.
  - Total cost €7,358,060; EU contribution €7,265,660.
  - Coordinator: Stichting Naturalis Biodiversity Center (NL).
  - Objectives:
    - a single access point for managers and policymakers;
    - high-throughput monitoring tools and AI taxon identification;
    - mobilising legacy data into FAIR repositories;
    - a data catalogue;
    - VREs for the terrestrial, freshwater and marine realms, plus a web-GIS viewer;
    - harmonising data across space, time and taxonomy into multi-dimensional data cubes analysed by the VREs;
    - co-design with stakeholders.
  - The VRE tools cover monitoring, analysis of drivers of change, and projections of land-cover and climate effects on species and habitats.
  - It is linked to the EU Biodiversity Strategy 2030 and Nature Directives reporting.
  - **EBVs are not mentioned.**

  — [CORDIS 101181294](https://cordis.europa.eu/project/id/101181294)
- **LifeWatch description**: launched in March 2025, with 14 partners from 11 countries, co-funded by Swiss SERI. The VREs build on **eLTER** (terrestrial and freshwater) and **LifeWatch ERIC** (marine). They combine biological data with environmental, climatic and remotely sensed data. — [LifeWatch ERIC: BMD project](https://www.lifewatch.eu/?p=39485); [LifeWatch news](https://lifewatch.eu/?p=39479)
- BMD sits on the EMODnet Biology external expert advisory board. — [EMODnet Biology](https://emodnet.ec.europa.eu/biology)
- The project website [biodiversitymeetsdata.eu](https://biodiversitymeetsdata.eu/) returned only its title ("BMD – Biodiversity Meets Data") to the fetch tool. It is probably a JavaScript-rendered page.
- **Local repository context.** This is internal, not a public source: BMD milestone concept documents **MS24** (IAS Regulation), **MS25** (MSFD and WFD), **MS26** (Habitats and Birds Directives) and **MS27** (NRR, Biodiversity Strategy, GBF) define the "Biodiversity Analysis Tools" (BATs) per realm. — `C:/DockerShare/BATs/README.md`, `C:/DockerShare/BATs/docs/Question_0-EU_policy.md`
- **EuropaBON matches for the brief's BMD priorities**: — [EuropaBON EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki); [D4.1](https://doi.org/10.3897/arphapreprints.e102530)
  - Connectivity of terrestrial habitat types: "Connectivity of terrestrial ecosystem habitat types" (D4.1 #67).
  - Seagrass distribution: "Ecosystem distribution of marine seagrass habitats" (#34).
  - Benthic invertebrates: "Species distributions of benthic marine invertebrates" (#28), "Community abundance of functional groups of soft-bottom benthic macroinvertebrate communities", and freshwater "EQR of benthic invertebrates" (#12).
  - Freshwater habitat distribution: "Ecosystem distribution of freshwater EUNIS habitats" (#16).
  - Marine mammals: "Species distributions of marine mammals" (#26).

### Inferences
- BMD's priority EBVs line up closely with the EBOCC Preparatory Action set: terrestrial habitats, freshwater benthic invertebrates, freshwater habitats, seagrass, marine mammals. The INBO and Umweltbundesamt pages name both sets. The match suggests both were drawn from the same EuropaBON prioritisation and Commission (DG ENV) needs. This is an inference.
- BMD's "marine mammal species abundance" goes beyond EuropaBON's distribution-only specification. "Benthic invertebrate community composition" maps best onto the EuropaBON *community abundance of soft-bottom macroinvertebrate functional groups* EBV and onto the freshwater EQR EBV. It maps less well onto the species-distribution EBV.

### Gaps
- No public BMD deliverable, web page or paper lists the five priority EBVs or explains how they were chosen. The list in the brief is unverified externally and probably comes from internal project documents.
- The URL "bmd-project.eu" was not confirmed. CORDIS and LifeWatch point to biodiversitymeetsdata.eu.

## Q4. Policy links: GBF monitoring framework, EU Biodiversity Strategy, NRR, MSFD, Habitats and Birds Directives, WFD

### Takeaway
The GBF monitoring framework was adopted in decision 15/5 (December 2022). It was technically updated by **decision 16/31**, adopted on 27 February 2025 at the resumed COP16 in Rome and reissued on 3 June 2025. Its headline indicators include:
- A.1 Red List of Ecosystems
- A.2 Extent of natural ecosystems
- A.3 Red List Index
- A.4 Proportion of populations with Ne > 500
- B.1 Services provided by ecosystems
- 2.1 Area under restoration
- 3.1 PA/OECM coverage
- 5.1 fish stocks
- 6.1 rate of invasive alien species establishment
- 7.1 coastal eutrophication
- 7.2 pesticides
- 10.1 and 10.2
- 12.1
- 15.1
- 21.1 biodiversity information indicator

Several GEO BON EBV-based indicators sit at the component level: the Species Habitat Index (A.CT.3), the Biodiversity Habitat Index (A.CT.4) and the Protected Area Representativeness and Connectedness indices (A.CT.7).

On the EU side, the main instruments named by the EuropaBON roadmap and the EBOCC pilot are:
- the NRR (2024/1991; plans due 1 September 2026),
- the Habitats Directive Art. 17 (2019–2024 cycle delivered by 31 July 2025; State of Nature report planned for **2027**),
- the WFD and the MSFD.

### Cited Findings

**GBF (CBD)**
- Decision 16/31, "Monitoring framework for the Kunming-Montreal Global Biodiversity Framework", was adopted on 27 February 2025 at the second resumed session of COP16 in Rome (25–27 February 2025) and reissued for technical reasons on 3 June 2025. It recalls decision 15/5 of 19 December 2022 and the work of the Ad Hoc Technical Expert Group (AHTEG) on Indicators. Annex I contains the technical updates to headline and binary indicators, Annex II the optional disaggregations and the component and complementary indicators, and Annex III the binary indicator questions. — [CBD/COP/DEC/16/31 PDF](https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf); [decision page](https://www.cbd.int/decisions/cop/16/31)
- **Annex I headline indicators (verbatim names)**:
  - A.1 Red List of Ecosystems.
  - A.2 Extent of natural ecosystems.
  - A.3 Red List Index.
  - A.4 Proportion of populations within species with an effective population size greater than 500.
  - B.1 Services provided by ecosystems.
  - C.1 and C.2 (access and benefit-sharing benefits).
  - D.1, D.2 and D.3 (funding).
  - 1.1 Percentage of land and sea area covered by biodiversity-inclusive spatial plans.
  - 2.1 Area under restoration.
  - 3.1 Coverage of protected areas and other effective area-based conservation measures.
  - 5.1 Proportion of fish stocks within biologically sustainable levels.
  - 6.1 Rate of invasive alien species establishment.
  - 7.1 Index of coastal eutrophication.
  - 7.2 Pesticide environment concentration and/or aggregated total applied toxicity.
  - 9.1 Benefits from the sustainable use of wild species.
  - 9.2 Percentage of the population in traditional occupations.
  - 10.1 Proportion of agricultural area under productive and sustainable agriculture.
  - 10.2 Progress towards sustainable forest management.
  - 12.1 Average share of the built-up area of cities that is green/blue space.
  - 15.1 Number of companies disclosing biodiversity-related risks, dependencies and impacts.
  - 18.1 and 18.2 (incentives and subsidies).
  - 21.1 Indicator on biodiversity information for monitoring the framework.
  - Plus binary indicators (B.b, 1.b, 5.b, 6.b, 8.b, 9.b, 12.b–17.b, 20.b).

  — [CBD/COP/DEC/16/31](https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf)
- **Annex II, Goal A component indicators**:
  - A.CT.1 Ecosystem Intactness Index.
  - A.CT.2 Ecosystem Integrity Index.
  - **A.CT.3 Species Habitat Index**.
  - **A.CT.4 Biodiversity Habitat Index**.
  - A.CT.5 Biodiversity Intactness Index.
  - **A.CT.6 Protected Connected Index**.
  - **A.CT.7 Protected Area Representativeness and Connectedness Indices**.
  - A.CT.8 Number of extinctions averted.
  - A.CT.9 EDGE Index.
  - **A.CT.10 Living Planet Index**.
  - **A.CT.11 Wild Bird Index**.
- **Annex II, Goal A complementary indicators** include:
  - A.CY.6 Mangrove extent.
  - A.CY.7 Global salt marsh extent.
  - A.CY.14 Extent of physical damage to predominant seafloor habitats.
  - A.CY.15 River Fragmentation Index.
  - A.CY.16 Mean species abundance.
  - A.CY.17 Changes in plankton biomass and abundance.
  - 3.CT.2 Species Protection Index.
  - 8.CT.2 Bioclimatic Ecosystem Resilience Index.
- A.1, A.2 and A.3 may be disaggregated by realm, biome and ecosystem functional group (IUCN Global Ecosystem Typology levels 2 and 3) and by protected areas/OECMs. A.3 may also be disaggregated by migratory species.
- Target 5 complementary indicators include 5.CY.5 "Total catch of cetaceans…".

  — [CBD/COP/DEC/16/31](https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf)
- **Indicator counts**: the post-COP16 framework is reported as **28 headline, 54 component, 16 binary and 120 complementary** indicators. Decision 17/10 later noted that the methodological readiness of many headline indicators "remains low". This comes from a secondary slide deck and a search snippet, not the decision text. — [SEEA COP-16 outcomes deck](https://seea.un.org/sites/seea.un.org/files/seea_-_cop-16_outcomes_-_250625_rev.pdf); [CBD COP-17 decision 10](https://www.cbd.int/doc/decisions/cop-17/cop-17-dec-10-en.pdf) (seen via search only)
- **GEO BON's submission to the CBD**, "GEO BON indicators for the post-2020 global biodiversity framework", states that its proposed headline indicators "were developed based on the EBV framework":
  - Species Habitat Index.
  - Proportion of populations with Ne > 500.
  - Rate of invasive alien species spread.

  Its complementary indicators were the Biodiversity Habitat Index, the Bioclimatic Ecosystem Resilience Index, the PARC indices and the Forest Structural Integrity Index. The SHI is described as measuring "changes in the estimated connectivity, size, and quality of species habitats", built from Species Populations EBVs (Jetz et al. 2019), at 1 km resolution for about 32,000 terrestrial vertebrates. — [GEO BON headline indicators submission (CBD)](https://www.cbd.int/doc/c/815b/9afa/941a22fc6c8760acbf3ab6a3/geobon-headline-indicators-en.pdf)
- **EBV-to-GBF coverage paper**: a *Nature Ecology & Evolution* paper, "Assessing coverage of the monitoring framework of the Kunming-Montreal Global Biodiversity Framework and opportunities to fill gaps", with authors including Gonzalez, Pinto and Scholz, assesses headline-indicator coverage of goals and targets. Only the front matter was seen. — [UniMelb repository](https://minerva-access.unimelb.edu.au/server/api/core/bitstreams/4e23374a-100d-471f-82d4-8d852db9adf3/content)
- The GBF indicator metadata sheets are hosted at gbf-indicators.org. The current metadata are based on the AHTEG document CBD/SBSTTA/28/INF/4. — [gbf-indicators.org](https://www.gbf-indicators.org/)

**EU instruments**
- **Nature Restoration Regulation**: Regulation (EU) 2024/1991 of 24 June 2024 on nature restoration, amending Regulation (EU) 2022/869. It is in force. — [EUR-Lex ELI](https://eur-lex.europa.eu/eli/reg/2024/1991/oj)
  - Article structure, from secondary summaries: Art. 4 covers terrestrial, coastal and freshwater ecosystems; **Art. 5 marine ecosystems**; Art. 11 agricultural; Art. 12 forest; **Art. 20 Monitoring**; **Art. 21 Reporting**. — [OEIL summary](https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1787312); [Climate Council factsheet](https://www.climatecouncil.ie/councilpublications/secretariatfactsheets/Final%20EU%20Nature%20Restoration%20Regulation%20Factsheet%20web.pdf)
  - Implementing Regulation (EU) 2025/912 sets the uniform format for national restoration plans (Art. 15(7)). **Draft plans are due by 1 September 2026.** — [EUR-Lex 2025/912](https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng)
  - The EBOCC preparatory action includes capacity building for **NRR Art. 10 pollinator monitoring (EU-PoMS)**. — [Umweltbundesamt](https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center)
- **Habitats Directive Art. 17 (2019–2024 cycle)**:
  - Member State deliveries were due by **31 July 2025**.
  - The EEA's 2026 assessment methodology and public consultation guide cover the 27 Member States.
  - Member-State-level national summaries are available as PDFs.
  - The EEA's **next State of Nature report covering 2019–2024 is planned for 2027**.

  — [Eionet CDR help](https://cdr.eionet.europa.eu/help/habitats_art17); [Art. 17 assessment methodology 2026](https://nature-art17.eionet.europa.eu/article17/static/documents/Article_17_Assessment_tool_methodology_2026_without_consultation_results.pdf); [EEA BISE State of Nature](https://biodiversity.europa.eu/europes-biodiversity/state-of-nature) (from search snippets; the 2027 date should be re-checked)
- **EuropaBON's links to policy**: the D4.1 marine EBVs are explicitly tied to MSFD descriptors, namely D1 "Species biological diversity" for marine mammals and fish, and D6 "Sea-floor integrity" with D1 benthic habitats for benthic invertebrates and seagrass. Freshwater community EBVs are expressed as **WFD Ecological Quality Ratios** for phytoplankton, macrophytes, phytobenthos, benthic invertebrates, fish and lake zooplankton. — [D4.1](https://doi.org/10.3897/arphapreprints.e102530)
- **Policy instruments named in the roadmap**: the Biodiversity Strategy 2030, the NRR, the Birds, Habitats, Water Framework and Marine Strategy Framework Directives, and the GBF. — [UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)

### Inferences
- **Indicative EBV → policy-indicator mapping for the BMD priorities.** This is an inference that combines the D4.1 policy tags, decision 16/31 and the GEO BON submission. Apart from the D4.1 MSFD and WFD tags, it is not a published table.

| BMD / EuropaBON EBV (GEO BON class) | EU policy hook | GBF indicator |
|---|---|---|
| Connectivity of terrestrial habitat types (Ecosystem structure) | Biodiversity Strategy 2030 (ecological corridors/TEN-N); NRR Art. 4 | A.CT.3 SHI (connectivity component), A.CT.6 Protected Connected Index, A.CT.7 PARC; Target 3 (3.1 "well-connected") |
| Ecosystem distribution of seagrass (Ecosystem structure) | NRR Art. 5 (marine habitat groups); MSFD D1 benthic habitats/D6; HD Annex I 1110/1120 (Posidonia) | A.2 Extent of natural ecosystems; A.1 RLE; 2.1 Area under restoration |
| Benthic invertebrates: community composition/abundance (Community composition) | MSFD D6 (and D1); WFD BQE benthic invertebrates (EQR) | A.2/A.1 (condition), complementary A.CY.14 seafloor damage; 7.1 (eutrophication pressure context) |
| Ecosystem distribution of freshwater EUNIS habitats (Ecosystem structure) | WFD; HD Annex I; NRR Art. 4 | A.2; A.1; A.CY.8 Wetland Extent Trends; A.CY.15 River Fragmentation |
| Marine mammal species abundance (Species populations) | MSFD D1 (D1C2 population abundance); HD Art. 17 (population size, range) for Annex II/IV/V species; OSPAR M3, HELCOM seal indicators | A.3 Red List Index; A.CT.10 Living Planet Index; 5.CY.5 cetacean catch |

- The EBOCC set and the BMD set focus on EBVs that report directly against legal obligations: HD Art. 17 habitats, WFD EQRs, MSFD D1/D6, and NRR Art. 5/10. This suggests the EU is favouring "statutory-reporting EBVs" over the full 84 list for first operationalisation. This is an inference.

### Gaps
- **NRR article details were not verified this session** because the EUR-Lex HTML was empty. Treat the following as background knowledge to be checked against the EUR-Lex text:
  - The Art. 5 targets are 30% by 2030, 60% by 2040 and 90% by 2050 for marine habitat groups in Annex II, which include seagrass beds.
  - The Art. 11 indicators are the grassland butterfly index, the stock of organic carbon in cropland mineral soils, and the share of agricultural land with high-diversity landscape features. The common farmland bird index is in an annex (probably Annex IV; the background notes said V).
  - The Art. 12 forest indicators, including the common forest bird index, are in Annex VI.
  - Art. 20 sets monitoring frequencies and Art. 21 sets reporting dates.
- **MSFD Commission Decision (EU) 2017/848 criteria** were not retrieved (the EUR-Lex page was empty). The structure is usually given as:
  - D1C1 incidental bycatch mortality;
  - **D1C2 population abundance**;
  - D1C3 demographic characteristics;
  - D1C4 distribution;
  - D1C5 habitat for the species;
  - D4C1–D4C4 food-web criteria;
  - D6C1–D6C5 seabed physical loss, disturbance and benthic habitat condition.

  This is **unverified here**. Check it at [EUR-Lex 32017D0848](https://eur-lex.europa.eu/eli/dec/2017/848/oj).
- **WFD biological quality elements** (Annex V, 2000/60/EC: phytoplankton, other aquatic flora (macrophytes and phytobenthos), benthic invertebrate fauna, fish) and **Birds Directive Art. 12** (six-yearly reporting) were not fetched. D4.1's EQR EBVs indirectly confirm the WFD elements.
- No published, comprehensive EBV → GBF headline-indicator mapping table was found:
  - The GEO BON CBD submission covers only its own indicators.
  - Only the front matter of the *Nature Ecology & Evolution* coverage paper was seen.
  - Navarro et al. 2017 and Hansen et al. were not checked.
- The headline results of the Art. 17 2019–2024 assessment (shares of favourable conservation status) were not found. The EEA report is planned for 2027.

## Datasets

| Dataset | Content | Access / licence |
|---|---|---|
| EuropaBON EBV-Descriptions (GitHub wiki, Master EBV List) | 84 EBV definitions, realm × class, coding system, per-EBV fact sheets (metrics, resolution, taxonomic scope) | https://github.com/EuropaBON/EBV-Descriptions/wiki, public. The licence was not checked |
| EuropaBON D4.1 Table 3 | 70 EBVs with realm, class, source, definition, metrics, spatial and temporal resolution, taxonomic or ecosystem scope, policy tags | [doi:10.3897/arphapreprints.e102530](https://doi.org/10.3897/arphapreprints.e102530), open preprint |
| EuropaBON EBV workflow templates | 297 pages; per-EBV data collection, integration and modelling (current, emerging, future) | [Zenodo 10.5281/zenodo.10680436](https://zenodo.org/records/10680436) |
| Santana et al. 2025 Table S1 / Appendix II | 48 EBVs × transnational initiatives × gap scores per country | Supplement to [doi:10.1111/conl.13134](https://doi.org/10.1111/conl.13134), CC BY |
| Kissling et al. 2026 roadmap data | Supporting data for the 84-EBV roadmap | [Zenodo 15560114](https://zenodo.org/records/15560114); [UvA DARE](https://dare.uva.nl/id/f39f1875-5243-4069-b32e-77bd7cd7c2b3) (from the background notes; not re-checked) |
| MarBioME database (Jessop et al. 2022) | Inventory of European marine biodiversity monitoring | Cited in Santana et al. 2025. The URL was not checked |
| GBF indicator metadata | Metadata sheets per headline, component and complementary indicator | https://www.gbf-indicators.org/ |
| Habitats Directive Art. 17 2019–2024 national summaries | Member State conservation status, population, range and area | EEA BISE / Eionet (links below) |
| GEO BON EBV Data Portal datasets | EBVCube netCDFs (e.g. SHI and other EBV products) | https://portal.geobon.org/, licence per dataset |

## URLs / data portals

- GEO BON EBV definitions: https://geobon.org/ebvs/what-are-ebvs/
- GEO BON EBV Data Portal: https://portal.geobon.org/
- EuropaBON: https://europabon.org/ (D4.1 refers to it as www.europabon.org; the site was not fetched)
- EuropaBON EBV-Descriptions: https://github.com/EuropaBON/EBV-Descriptions
- EBOCC Preparatory Action pages:
  - INBO: https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo
  - SYKE: https://www.syke.fi/en/projects/ebocc
  - Umweltbundesamt: https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center
  - EMODnet contribution: https://emodnet.ec.europa.eu/en/emodnet-expert-contribution-european-biodiversity-observation-coordination-centre-ebocc
- BMD:
  - CORDIS: https://cordis.europa.eu/project/id/101181294
  - Project site: https://biodiversitymeetsdata.eu/
  - LifeWatch: https://www.lifewatch.eu/?p=39485
- CBD GBF:
  - Targets: https://www.cbd.int/gbf/targets/
  - Decision 16/31: https://www.cbd.int/decisions/cop/16/31
  - Indicators: https://www.gbf-indicators.org/
- EUR-Lex:
  - NRR: https://eur-lex.europa.eu/eli/reg/2024/1991/oj
  - NRR plan format: https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng
  - MSFD criteria decision: https://eur-lex.europa.eu/eli/dec/2017/848/oj
- EEA and Eionet Art. 17:
  - https://biodiversity.europa.eu/europes-biodiversity/state-of-nature
  - https://cdr.eionet.europa.eu/help/habitats_art17
  - https://nature-art17.eionet.europa.eu/article17/
  - https://www.eea.europa.eu/en/topics/at-a-glance/nature/state-of-nature-in-europe-a-health-check/habitats-and-species-latest-status-and-trends
- Bern Convention national dashboards 2019–2024: https://www.coe.int/en/web/bern-convention/national-dashboards-2019-2024

## APIs and web services

| Endpoint | Returns | Access / licence |
|---|---|---|
| GEO BON EBV Data Portal API, base https://portal.geobon.org/ (accessed through the R package `ebvcube`, e.g. `ebv_download()`; the REST path was not verified this session) | EBVCube netCDF datasets and metadata (class, name, metric, entity, spatial and temporal coverage) | Public; licence per dataset (often CC BY) |
| `ebvcube` R package (CRAN) | Functions to create, read, analyse and download EBV netCDFs | Open source (see the background notes) |
| GitHub API for EuropaBON/EBV-Descriptions, e.g. `https://api.github.com/repos/EuropaBON/EBV-Descriptions` (the wiki is cloneable via `https://github.com/EuropaBON/EBV-Descriptions.wiki.git`) | Machine-readable access to the EBV fact sheets | Public GitHub; the repository licence was not checked |
| GBF indicator metadata, https://www.gbf-indicators.org/ (static metadata pages; no API confirmed) | Indicator metadata sheets | Public |
| Eionet Art. 17 reporting/CDR, https://cdr.eionet.europa.eu/ and https://nature-art17.eionet.europa.eu/article17/ | Member State Art. 17 deliveries (XML/GML) and EU assessment tool outputs | Public reports; some consultation-stage content is restricted |
| Zenodo REST API, `https://zenodo.org/api/records/10680436` and `https://zenodo.org/api/records/15560114` | JSON record metadata and file links for the EuropaBON templates and roadmap data | Open; licence per record |

## References

- Balvanera P. et al. (2022). *Current Opinion in Environmental Sustainability* 54:101152. (Cited by GEO BON; the full citation is garbled on the GEO BON page.)
- CBD (2022). Decision 15/5, Monitoring framework for the Kunming-Montreal Global Biodiversity Framework. CBD/COP/DEC/15/5. https://www.cbd.int/decisions/cop/15/5
- CBD (2025). Decision 16/31, Monitoring framework for the Kunming-Montreal Global Biodiversity Framework. CBD/COP/DEC/16/31, adopted 27 Feb 2025, reissued 3 Jun 2025. https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf
- European Union (2024). Regulation (EU) 2024/1991 of 24 June 2024 on nature restoration and amending Regulation (EU) 2022/869. OJ L, 2024/1991. https://eur-lex.europa.eu/eli/reg/2024/1991/oj
- European Commission (2025). Implementing Regulation (EU) 2025/912 (format of national restoration plans). https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng
- European Commission (2017). Commission Decision (EU) 2017/848 (GES criteria and methodological standards, MSFD). https://eur-lex.europa.eu/eli/dec/2017/848/oj (not fetched)
- GEO BON (n.d., c. 2021–2022). GEO BON indicators for the post-2020 global biodiversity framework. CBD information document. https://www.cbd.int/doc/c/815b/9afa/941a22fc6c8760acbf3ab6a3/geobon-headline-indicators-en.pdf
- GEO BON (accessed 2026-12-21). What are EBVs? https://geobon.org/ebvs/what-are-ebvs/
- Jetz W. et al. (2019). Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3:539–551. https://doi.org/10.1038/s41559-019-0826-1
- Junker J., Beja P., Brotons L., Fernandez M., Fernández N., Kissling W.D., Lumbierres M., Lyche Solheim A., Maes J., Morán-Ordóñez A., Moreira F., Musche M., Santana J., Valdez J., Pereira H.M. (2023). D4.1 List and specifications of EBVs and EESVs for a European wide biodiversity observation network. ARPHA Preprints 4: e102530. https://doi.org/10.3897/arphapreprints.e102530
- Kissling W.D. et al. (2018). Building essential biodiversity variables (EBVs) of species distribution and abundance at a global scale. *Biological Reviews* 93(1):600–625. https://doi.org/10.1111/brv.12359
- Kissling W.D. et al. (2026). Building the backbone for Europe's biodiversity monitoring. *Nature Reviews Biodiversity*. https://doi.org/10.1038/s44358-026-00140-6
- Moersberger H. et al. (2024). Biodiversity monitoring in Europe: User and policy needs. *Conservation Letters* 17(5): e13038. https://doi.org/10.1111/conl.13038
- Morán-Ordóñez A., Blasi M., Santana J., Beja P., … Pereira H.M., Brotons L. (2026). Europe's bottlenecks to the operationalisation of Essential Biodiversity Variables for Environmental Policy Support. Springer Nature journal (ISSN 2731-4243). https://doi.org/10.1038/s44185-026-00147-4 (JRC147547)
- Navarro L.M. et al. (2017). Monitoring biodiversity change through effective global coordination. *Current Opinion in Environmental Sustainability* 29:158–169. https://doi.org/10.1016/j.cosust.2018.02.005 (DOI from memory; not verified)
- Pereira H.M. et al. (2013). Essential biodiversity variables. *Science* 339:277–278. https://doi.org/10.1126/science.1229931
- Santana J., Porto M., Morán-Ordóñez A., Brotons L., Junker J., Kissling W.D., Lumbierres M., Moe S.J., Lyche Solheim A., Villero D., Breeze T.D., Carvalho L., Fernández N., Herrando S., López-Baucells A., Shamoun-Baranes J., Silero N., Pereira H.M., Moreira F., Beja P. (2025). Large Biodiversity Monitoring Gaps Remain Across Europe. *Conservation Letters* 18(5): e13134. https://doi.org/10.1111/conl.13134
- Schmeller D.S. et al. (2017). An operational definition of essential biodiversity variables. *Biodiversity and Conservation* 26:2967–2972. https://doi.org/10.1007/s10531-017-1386-9
- EuropaBON (2024). EBV workflow templates (EBV workflow workshop, 22–24 Feb 2023). Zenodo. https://doi.org/10.5281/zenodo.10680436
- Biodiversity Meets Data (BMD), Horizon Europe grant 101181294 (2025–2029). CORDIS. https://cordis.europa.eu/project/id/101181294
- INBO (2026). Preparatory Action project for EU Biodiversity Observation Coordination Centre (EBOCC), EC-ENV/2025/OP/0021. https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo
- Umweltbundesamt (2026-02-10). EU Biodiversity Observation Coordination Center (EBOCC). https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center
- Gonzalez A., … Pinto, … Scholz, … (n.d.). Assessing coverage of the monitoring framework of the Kunming-Montreal Global Biodiversity Framework and opportunities to fill gaps. *Nature Ecology & Evolution*. (Full citation and DOI not verified.) https://minerva-access.unimelb.edu.au/server/api/core/bitstreams/4e23374a-100d-471f-82d4-8d852db9adf3/content
