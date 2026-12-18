# Marine EBVs prioritised in BMD: (1) Ecosystem distribution of marine seagrass habitats; (2) Community composition of benthic invertebrates

Scope: European seas, state as of late 2026. Research budget was limited (~16 web searches, no full-text fetches), so several items are flagged as needing verification. Items under "Inferences" that are not cited are background knowledge or reasoning, not verified in this session.

## Q1. Seagrass: which European datasets map seagrass extent and trends?

### Takeaway
The best pan-European extent layer is the EMODnet Seabed Habitats seagrass EOV composite (2023; points plus polygons; EMODnet survey maps merged with UNEP-WCMC v7.1), complemented by the Telesca et al. 2015 Posidonia oceanica Mediterranean map and the Sentinel-2 pan-Mediterranean P. oceanica map (Traganos et al. 2022). The main trend source is de los Santos et al. 2019 (737 sites, 1869-2016). None of these is a regularly updated, wall-to-wall time series, which is the core gap for an EBV.

### Cited Findings
- EMODnet Seabed Habitats publishes "Seagrass cover (Essential Ocean Variable) in European waters (2023)", point and polygon versions, explicitly framed as the GOOS EOV sub-variable "seagrass cover and composition - areal extent of meadows" — [EMODnet catalogue record](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5); [ICES mirror](https://gis.ices.dk/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5)
- 2023 update combined the EMODnet Seabed Habitats database (May 2023 extract) with UNEP-WCMC Global Distribution of Seagrasses v7.1 (March 2021); where polygons overlap, EMODnet survey maps take priority. Polygon layer labelled "work in progress"; original polygon file produced by the 2017-2019 consortium; maintenance frequency "irregular" — [EMODnet catalogue record](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5)
- Access: zip download and OGC WFS from the EMODnet Seabed Habitats GeoServer — [EMODnet catalogue record](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5); [Seabed habitats databox](https://emodnet.ec.europa.eu/en/seabed-habitats-databox)
- Construction of the three EOV products (seagrass, live hard coral, macroalgal canopy) is documented in a technical report (Lillis 2021); EMODnet states these products "will be improved" — [EMODnet EOV report d304](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/d304_eov-report.pdf); [Stakeholder needs for composite products](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/seabedhabitats_20200920_D3_07_reviewofstakeholderneeds_compositeproducts.pdf)
- Telesca et al. 2015 (Sci Rep 5:12505): mapped current P. oceanica extent at 1,224,707 ha; estimated 34% regression over the last 50 years attributed to cumulative local stressors; lack of data along 21,471 linear km of Mediterranean coastline — [Archimer](https://archimer.ifremer.fr/doc/00276/38678); [U. Malta OAR](https://um.edu.mt/library/oar/handle/123456789/25087)
- Traganos et al. 2022 (Front. Mar. Sci. 9:871799): first spatially explicit pan-Mediterranean P. oceanica extent from Sentinel-2 in Google Earth Engine, ~56,783 km2 down to 25 m depth, overall accuracy ~72% against 2,480 independent field points — [Frontiers](https://www.frontiersin.org/articles/10.3389/fmars.2022.871799); [DLR elib](https://elib.dlr.de/188092)
- de los Santos et al. 2019 (Nat Commun 10:3356): 737 sites, 25 countries, 1869-2016; metrics occurrence, area, depth limits, cover, shoot density, biomass; ~one third of European seagrass area lost (disease, water quality, coastal development), losses peaking in 1970s-80s; loss rate reversed in the 2000s for most species, but P. oceanica still declining — [PMC6659699](https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699); [RUA repository](https://rua.ua.es/dspace/handle/10045/94848?locale=en)
- OSPAR lists Zostera beds as threatened and/or declining (added 2008) in Regions I-IV — [OSPAR Zostera beds](https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds); [OSPAR status assessment 2022](https://oap.ospar.org/en/versions/2250-en-1-0-0-zostera-beds/)
- OSPAR QSR 2023: all but one of 18 threatened/declining benthic habitats show no sign of improvement; seagrass beds show decrease in distribution/extent in some Regions — [OSPAR QSR 2023 Benthic habitats thematic assessment](https://oap.ospar.org/en/versions/2587-en-1-0-0-benthic-habitats); [PDF](https://oap.ospar.org/media/filer_public/21/60/2160f3fd-931d-43d6-be35-ea75a851b3e0/p00957_benthic_habitats_thematic_assessment.pdf)
- UK Red List of Ecosystems 2025 rated UK seagrass beds Critically Endangered — [JNCC UKBDI 2025 RLE](https://data.jncc.gov.uk/data/7b922dfc-708b-4c8c-9e6a-e2040447fb39/ukbdi-2025-rle-assessment-m-1-1.pdf)
- EUNIS lists Zostera habitat red-list information (e.g. A5.53) — [EUNIS](https://eunis.eea.europa.eu/habitats_codeEUNIS/NEAA5.53/redlist)

### Inferences
- For a BMD seagrass EBV, the EMODnet 2023 composite is the natural baseline "presence/extent" layer, but it is a heterogeneous compilation of surveys of different dates and methods, so it represents "known extent" rather than a time-stamped state. Absence of polygons should not be read as true absence.
- An EBV time series is realistically obtainable only by (a) remote sensing for shallow clear-water meadows (P. oceanica, Mediterranean; some intertidal Zostera noltei), plus (b) SDM/habitat-suitability predictions for deeper/turbid areas (North Sea, Baltic) where optical RS fails.
- Background (unverified here): HELCOM does not run a dedicated seagrass core indicator in the open sea; Baltic Zostera marina data mostly sit in national coastal monitoring (WFD). Copernicus Marine provides predictors (turbidity, Kd490, SST) rather than a seagrass product.

### Gaps
- Did not verify whether EMODnet released a post-2023 seagrass EOV update in 2025-2026.
- Did not retrieve OSPAR 2022 region-by-region status ratings for Zostera beds.
- No HELCOM HOLAS 3 seagrass/submerged vegetation indicator found in searches.
- Did not check Copernicus Land/Marine or EEA for any operational seagrass extent product (none surfaced).
- Did not verify area statistics for Zostera marina/Z. noltei/Cymodocea nodosa at European scale.

## Q2. Seagrass: policy links

### Takeaway
Seagrass is directly named in the Nature Restoration Regulation (NRR, Reg. (EU) 2024/1991) marine Art. 5 / Annex II Group 1, making extent and condition mapping a legal need for National Restoration Plans (due ~2026); it also links to OSPAR threatened habitats, Habitats Directive Annex I, MSFD D1/D6 and WFD.

### Cited Findings
- NRR overall target: restoration measures on 20% of EU land and sea by 2030, all ecosystems in need by 2050; Commission lists seagrass beds among marine habitats to restore (with climate-mitigation benefits) — [EC NRR page](https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en)
- NRR marine Annex II Groups 1-6 cover seagrass beds, macroalgal forests, shellfish beds, maerl beds, coral and sponge habitats (Group 1 = seagrass) — [Seas At Risk/ClientEarth/Oceana guidance Dec 2025](https://seas-at-risk.org/wp-content/uploads/2025/12/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf); [2024 edition](https://seas-at-risk.org/wp-content/uploads/2024/09/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf)
- Targets as summarised by commentary: restore 30% of habitat area not in good condition by 2030, 60% by 2040, 90% by 2050; implementation planned nationally — [Stockholm University Baltic Sea Centre](https://www.su.se/english/divisions/stockholm-university-baltic-sea-centre/policy-analysis/consultation-replies/analysis-of-the-new-nature-restoration-regulation---from-a-marine-perspective) (not checked against legal text)
- Pre-adoption Council text: quantitative marine restoration requirements apply only where condition is known — [Council doc ST-9378-2023](https://data.consilium.europa.eu/doc/document/ST-9378-2023-INIT/en/pdf) (final wording may differ)
- OSPAR Zostera beds listing and QSR 2023 seagrass decline (see Q1) — [OSPAR](https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds)

### Inferences
- The "condition is known" logic makes the seagrass EBV directly useful: Member States need baseline extent maps plus condition to define the area "not in good condition" — a BMD product with explicit uncertainty could support NRR Art. 5 baseline and monitoring.
- Background, not re-verified in this session: Habitats Directive Annex I 1120* "Posidonia beds" (priority) and seagrass inside 1110/1130/1140/1160; MSFD D1/D6 (criteria D6C4 extent, D6C5 condition under Decision 2017/848); WFD "angiosperms" as a biological quality element in coastal/transitional waters; seagrass as blue carbon (relevant to EU climate/LULUCF debates, but seagrass is not counted in national GHG inventories in most MS).

### Gaps
- Exact legal wording of NRR Art. 5 percentages and the national restoration plan deadline (sources give September 2026 vs "two years after entry into force") not verified against the Official Journal.
- No source collected on Barcelona Convention / UNEP-MAP IMAP Common Indicator 1-2 for Posidonia.

## Q3. Seagrass: methods and accuracy

### Takeaway
Optical RS (Sentinel-2 + GEE, Random Forest) gives ~70-75% overall accuracy at regional-basin scale and up to ~90% locally to ~25 m depth; accuracy depends strongly on bathymetry and well-distributed ground truth. Deeper/turbid meadows need SDMs or acoustic/ROV/drop-camera survey.

### Cited Findings
- Pan-Mediterranean Sentinel-2/GEE P. oceanica: ~72% overall accuracy, 2,480 field points, down to 25 m; large-scale mapping requires consistent, well-distributed calibration/validation data — [Traganos et al. 2022](https://www.frontiersin.org/articles/10.3389/fmars.2022.871799)
- Mediterranean review (AI-driven RS): studies reporting 74-92% overall accuracy, best at 0-25 m — [PMC11006664](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11006664/)
- Cyprus (Makri et al. 2025): RF on Sentinel-2 composites in GEE, 73.5% OA, seagrass F1 69.4%; Balearics (Roca et al. 2025) multi-temporal 2016-2022 composites, high-res bathymetry improves accuracy — reported via [search summary of DLR/Frontiers results](https://elib.dlr.de/218395) (details not verified in full text)
- de los Santos et al. 2019 use depth limit, cover, shoot density and biomass alongside extent — i.e. condition metrics beyond area — [PMC6659699](https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699)

### Inferences
- Recommended BMD workflow: (1) baseline presence = EMODnet 2023 composite + national survey polygons; (2) training/validation points from EMODnet/OBIS/GBIF seagrass occurrences; (3) Sentinel-2 classification for <=20-25 m clear waters (with Sentinel-2-derived or EMODnet bathymetry); (4) SDM (e.g. MaxEnt/RF/BRT ensembles with Bio-ORACLE light-at-bottom, depth, substrate from EUSeaMap, wave exposure) for remaining areas; (5) report per-pixel probability and per-region confusion-matrix accuracy (OA, user's/producer's accuracy, F1) — accuracy tier labels by data availability.
- Depth-limit (lower edge) is both a WFD/HELCOM-style condition metric and the main source of RS omission error; a tiered accuracy flag by depth band is a natural EBV uncertainty layer.
- This maps directly onto existing BAT capabilities: BAT-SDM_MPAEU (obissdm, Bio-ORACLE, maxent/rf/xgboost) for habitat suitability of Posidonia oceanica / Zostera marina / Cymodocea nodosa, and BAT-marine_habitat_diversity (EUSeaMap substrate/biozone) for masking.

### Gaps
- No pan-European (Atlantic/North Sea/Baltic) RS seagrass product found; turbidity limits optical RS in those basins (not quantified here).
- Did not collect sources on drone/PlanetScope or SAR/LiDAR seagrass mapping or on published seagrass SDM ensembles for Europe.

## Q4. Benthic invertebrates: EBV definition and data sources

### Takeaway
"Community composition" is a GEO BON EBV class (community abundance, taxonomic/phylogenetic diversity, trait diversity, interaction diversity); operationally a space x time x taxon abundance cube or species x site matrix. Europe has rich but fragmented macrobenthos data: EMODnet Biology/OBIS (including a gridded North Sea-Baltic abundance product), regional convention indicator datasets (HELCOM BQI, OSPAR BH2), and an emerging genetic network (ARMS-MBON, now within EMO BON).

### Cited Findings
- GEO BON community composition class: community abundance, taxonomic/phylogenetic diversity, trait diversity, interaction diversity — [GEO BON EBV classes](https://geobon.org/iframe/EBV-classes/index.html); [What are EBVs](https://geobon.org/ebvs/what-are-ebvs/)
- EBVs as data cubes with time, space and taxonomy dimensions — [Kissling et al. 2018 Nat Ecol Evol](https://doi.org/10.1038/s41559-018-0667-3); species-population EBV as space-time-species cube in [Jetz et al. 2019 Nat Ecol Evol 3:539-551](https://link.springer.com/content/pdf/10.1038/s41559-019-0826-1.pdf)
- GOOS benthic invertebrate EOV draft spec (2025) lists phenomena such as significant change in abundance per taxon and species lost/gained (draft) — [OceanExpert GOOS spec sheet](https://oceanexpert.org/downloadFile/59350)
- EMODnet Biology "Data product numerical abundance of benthic macroinvertebrates in North Sea and Baltic Sea" (2021): gridded (~0.333 deg longitude), abundance used directly or computed from counts and sampled area; CC BY; WFS/WMS/ERDDAP; reproducible scripts (fixing earlier non-reproducible product) — [EMODnet catalogue 6648](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648); [ERDDAP](https://erddap.emodnet.eu/erddap/griddap/biology_6648_Benthos_NorthSea-BalticSea_7eb9_d3ea_6c8d.html)
- EMODnet Biology "Probability maps for benthos species in the North Sea" (DIVAnd interpolation with environmental variables) — [EMODnet catalogue 6640](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006640); archived DIVA gridded abundance maps from the 1986 North Sea Benthos Survey — [VLIZ IMIS 5452](https://www.vliz.be/nl/imis?dasid=5452)
- HELCOM HOLAS 3 "State of the soft-bottom macrofauna community" uses BQI (abundance-weighted share of sensitive vs tolerant taxa combined with diversity), open sea above the permanent halocline; coastal units use national methods; below-halocline uses oxygen-debt indicator; assessment period 2016-2021; status good in all assessed units; dataset CC BY — [HELCOM indicator page](https://indicators.helcom.fi/indicator/soft-bottom-macrofauna); [April 2023 report](https://indicators.helcom.fi/wp-content/uploads/2023/04/Soft-bottom-macrofauna-community_Final_April_2023-1.pdf); [HOLAS 3 dataset](https://metadata.helcom.fi/geonetwork/srv/api/records/ee6fb45a-35d2-451e-9a41-14910b81b509)
- HOLAS 3 integrated macrofauna and oxygen-debt results at 60 m (halocline), assigning macrofauna results only to suitable (non-hard) habitats — [HELCOM Thematic assessment of biodiversity annexes](https://helcom.fi/wp-content/uploads/2023/07/HELCOM-Thematic-assessment-of-biodiversity-2016-2021-Annexes.pdf)
- OSPAR QSR 2023 BH2 "Condition of benthic habitat communities": common conceptual approach; BH2a (coastal habitats vs nutrient/organic enrichment) and BH2b (Margalef diversity, Greater North Sea; diversity particularly poor in inshore habitats); some sub-indicators still under development; lack of agreed regional thresholds and limited coverage are challenges; results not comparable across Regions — [BH2 conceptual approach](https://oap.ospar.org/media/filer_public/0e/63/0e633cb5-3756-43e7-86a1-46b17efb72ff/p00945_bh2_conceptual_approach_qsr2023.pdf); [BH2a](https://oap.ospar.org/media/filer_public/a9/bb/a9bbf949-4ebc-4a78-b249-808ec5be4140/p00946_bh2a_qsr2023.pdf); [State of benthic habitats](https://oap.ospar.org/en/versions/2715-en-1-0-0-state/); [Conceptual approach page](https://oap.ospar.org/en/versions/2569-en-1-0-0-condition-benthic-habitat/)
- ARMS-MBON: launched 2018 (Obst et al. 2020) to monitor hard-bottom benthos with standardised Autonomous Reef Monitoring Structures + metabarcoding + imaging; pilot of 20 observatories, 134 ARMS; now part of EMO BON with ~25 observatories; first data release 56 ARMS units, 15 observatories, 12 countries (2018-2020); detects threatened and non-indigenous species — [Obst et al. 2020 Front Mar Sci](https://www.frontiersin.org/articles/10.3389/fmars.2020.572680/full); [Daraghmeh et al. 2025 data paper](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969632/); [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.09.26.614897.full.pdf)
- ARMS methods vary across studies, limiting interoperability; research concentrated on coral reefs and N. Hemisphere — [Jessop et al. 2025 Methods Ecol Evol review](https://nora.nerc.ac.uk/id/eprint/540452/1/Methods%20Ecol%20Evol%20-%202025%20-%20Jessop%20-%20A%20review%20of%20autonomous%20reef%20monitoring%20structures%20%20ARMS%20%20for%20monitoring%20hard%E2%80%90bottom.pdf)
- Species x station matrices are the standard format of benthic surveys (e.g. JNCC report) — [JNCC Report 493](https://data.jncc.gov.uk/data/194e9504-5a0f-4261-8007-4566bb5d98c3/JNCC-Report-493-FINAL-WEB.pdf)

### Inferences
- For BMD, a practical EBV definition: gridded (e.g. 0.25-0.5 deg or EUNIS-habitat-stratified) cube of standardised macrobenthos abundance (ind. m-2) or occurrence probability per WoRMS-accepted taxon x time window, plus derived layers (richness, Shannon, beta-diversity, AMBI/BQI-type sensitivity composition).
- EMODnet Biology 6648 is the most direct "ready" seed dataset for North Sea-Baltic; elsewhere one must harvest OBIS/EMODnet Biology sampling-event datasets with abundance and sampled area (Darwin Core Event + extended MeasurementOrFact).
- Background (unverified here): ICES DOME holds contaminant/biological-effects and some benthos data; trawl survey (DATRAS) epibenthos bycatch is inconsistently recorded; MSFD/WFD indices AMBI, M-AMBI, BENTIX, BQI, ITI are used nationally; LTER series (Wadden Sea, Helgoland, Norderney, Gulf of Riga, Ría de Vigo etc.) exist but were not checked.

### Gaps
- No direct source found for the BMD/GEO BON official wording "community composition of benthic invertebrates" EBV specification.
- Did not verify OSPAR BH3 methodology (physical disturbance) or BH1 (sensitive species).
- Did not check status of EMODnet Biology newer benthos products (2024-2026) or project outputs (B-USEFUL, MARCO-BOLO, OBAMA-NEXT, MPA Europe benthos layers).

## Q5. Benthic invertebrates: modelling approaches and eDNA integration

### Takeaway
Community-level modelling options (HMSC/JSDMs, GDM, gradient forest, species archetype models) are mature but published North Sea benthos work is still mainly single-species SDM or Bayesian spatiotemporal models; eDNA/metabarcoding (sediment COI + 18S, ARMS) reproduces AMBI-type indices reasonably well but misses many morphological species and water-column eDNA is a poor benthic proxy.

### Cited Findings
- HMSC: hierarchical Bayesian JSDM (Ovaskainen et al. 2017 Ecol Lett); Hmsc 3.0 R package workflow including prediction — [Ecol Lett 2017 (CORE)](https://core.ac.uk/download/84612398.pdf); [Tikhonov et al. 2020 MEE, PMC7074067](https://pmc.ncbi.nlm.nih.gov/articles/PMC7074067)
- Reiss et al. 2011: North Sea-wide benthic SDMs from 1,820 infaunal stations (2000-2004), comparing single-species methods; full-coverage predictions previously lacking — [Reiss et al. 2011](https://typeset.io/pdf/species-distribution-modelling-of-marine-benthos-a-north-sea-39sdk570ed.pdf)
- Dutch North Sea: Bayesian spatiotemporal SDM on 34 years (1989-2023) of monitoring data to predict benthic abundance — [WUR edepot 703492](https://edepot.wur.nl/703492)
- JSDM (GJAM) for NW Atlantic shelf fish/invertebrates; predicted richness accounting for species dependencies — [Sci Rep 2022 s41598-021-04110-0](https://link.springer.com/10.1038/s41598-021-04110-0); [PMC8742080](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8742080/)
- Variation partitioning of species-abundance matrices and beta diversity as variation in community composition among sampling units — [Ifremer/Brest paper](https://hal.univ-brest.fr/hal-04655346/document)
- eDNA vs morphology: Aylagas et al. 2016 — AMBI from COI metabarcoding comparable to morphology-based AMBI — [Front Mar Sci 2016](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2016.00096/full); gAMBI feasibility via reference-library gaps for 5,977 AMBI species (COI, 18S) — [Aylagas et al. 2014 PLOS ONE PMC3946187](https://pmc.ncbi.nlm.nih.gov/articles/PMC3946187); AMBI and ITI from eDNA/eRNA at salmon farms perform equally well — [Sci Rep 2015 PMC4564730](https://pmc.ncbi.nlm.nih.gov/articles/PMC4564730)
- COI and 18S give coherent taxonomic and beta-diversity results; COI resolves more to species — [Antich et al. (CSIC)](https://digital.csic.es/bitstream/10261/221005/3/Antich%20et%20al%20post-print.pdf)
- Caveat: metabarcoding failed to detect ~61% of morphologically recovered species in one benchmark; indices did not fully match though gradient responses were similar; water-column eDNA is a poor proxy for benthic structure — reported via search summary of [Front Mar Sci 2016](https://frontiersin.org/articles/10.3389/fmars.2016.00096/pdf) and [bioRxiv 2022.05.10.491303](https://www.biorxiv.org/content/10.1101/2022.05.10.491303v1.full.pdf) (attribution of the 61% figure not verified)

### Inferences
- Suggested BMD approach with "accuracy depending on data availability": tier 1 (dense, standardised grab data: North Sea, Baltic) — HMSC/JSDM or spatiotemporal models giving predicted community matrices with posterior uncertainty; tier 2 (sparse/opportunistic data: Med, Atlantic shelf) — GDM/gradient forest or species archetype models predicting turnover/bioregions rather than per-species abundance; tier 3 (data-poor: deep sea, Black Sea) — habitat-proxy (EUSeaMap EUNIS) only, flagged low confidence.
- eDNA (PEMA-processed COI/18S) can be integrated as presence-only/occupancy layers in JSDMs (detection submodel), not as abundance; BAT-eDNA_PEMA + edna_biodiversity.py already produce ASV tables and Darwin Core occurrences that could feed this.
- Taxonomic harmonisation via WoRMS AphiaIDs (already used in repo BATs) and aggregation to family/genus where identification effort differs is necessary before modelling.

### Gaps
- No HMSC application specifically to European macrobenthos found in searches (likely exists; not verified).
- No source collected on species archetype models or gradient forest for European benthos.

## Q6. Benthic invertebrates: accuracy, uncertainty and monitoring gaps

### Takeaway
Major uncertainties are gear/mesh/sample-area differences, taxonomic resolution, absent regional thresholds, and spatial/temporal coverage; Mediterranean offshore and Black Sea benthic assessments are largely qualitative or "not assessed" due to lack of data.

### Cited Findings
- EEA/WISE Marine: Mediterranean seabed habitat assessment is mainly qualitative due to insufficient data and standardised monitoring for most offshore habitats — [WISE Marine benthic habitats](https://water.europa.eu/marine/europe-seas/biodiversity/benthic-habitats)
- Italy 2018 Art. 8: monitoring data, literature and modelled maps insufficient to assess each broad benthic habitat type — [WISE Italy D6 Art8 2018](https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/it/mwe/d6/art8/@@view-report-data-2018)
- Black Sea: Romania cites lack of data for not using criteria (2018) and insufficient data to relate M-AMBI*(n) to SAR for physical disturbance (2024); some elements "Not assessed" — [RO Art9 2018](https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ro/blk/d6/art9/@@view-report-data-2018); [RO Art9 2024](https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ro/blk/d6/art9-2024/@@view-report-data-2024); [Black Sea Art8 2018](https://water.europa.eu/marine/assessment-module/regional-descriptors-assessments/blk/d6/art8/@@view-report-data-2018)
- OSPAR: limited habitat data and high-resolution pressure data are key challenges; data paucity lowers confidence; lack of agreed regional thresholds; results not comparable between Regions — [OSPAR State of benthic habitats](https://oap.ospar.org/en/versions/2715-en-1-0-0-state/); [OSPAR review of MSFD D6 reporting](https://www.ospar.org/site/assets/files/46684/annex_t_review_of_msfd_ges_national_reporting_for_d6_versus_ospar_indicators_and_relationships_with_d4_and_d5.pdf)
- HELCOM BQI only covers open sea above the halocline; coastal areas use heterogeneous national methods — [HELCOM indicator](https://indicators.helcom.fi/indicator/soft-bottom-macrofauna)
- ARMS protocols vary, limiting interoperability — [Jessop et al. 2025](https://nora.nerc.ac.uk/id/eprint/540452/1/Methods%20Ecol%20Evol%20-%202025%20-%20Jessop%20-%20A%20review%20of%20autonomous%20reef%20monitoring%20structures%20%20ARMS%20%20for%20monitoring%20hard%E2%80%90bottom.pdf)
- Earlier EMODnet North Sea benthos product lacked reproducible scripts (now fixed in 2021 product) — [EMODnet 6648](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648)

### Inferences
- Gap analysis for BMD could be quantified: overlay EMODnet Biology/OBIS benthic sampling events (with abundance) on EUSeaMap broad habitat types x MSFD subregions x decade; cells with no events = spatial gaps, habitats with <N stations = representativeness gaps, breaks in time series = temporal gaps. Same analysis for seagrass: EMODnet seagrass polygons vs modelled suitable habitat (SDM) = "potential unmapped seagrass".
- Expected gaps (to verify): deep sea/offshore Mediterranean, Black Sea, Macaronesia, hard-bottom and circalittoral rock communities (grab-unsampleable), Baltic coastal zone harmonisation, post-2020 data latency in EMODnet/OBIS.
- Uncertainty reporting: per-cell sampling effort, model posterior SD/CI, cross-validated AUC/TSS for occurrences, RMSE for abundance, taxonomic-resolution flag.

### Gaps
- No quantitative European-scale "unknown status" percentages for D6 were found; would require querying the WISE MSFD Art. 8 database.
- Gear-bias (grab type, mesh 0.5 vs 1 mm, sample area) quantitative effects not sourced in this session.
- CORDIS projects (MPA Europe, OBAMA-NEXT, MARCO-BOLO, B-USEFUL, MAREA) outputs on seagrass/benthos EBVs were not checked due to tool-call budget.
