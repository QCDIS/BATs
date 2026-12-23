# Species abundance remains biodiversity's missing essential variable

As of 21 December 2026, the GEO BON Species Abundance EBV is precisely defined but still empty: a live query of the EBV Data Portal returned **60 datasets, none of them filed as "Species abundances"** ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets)). Abundance itself is measured well for some taxa. EU farmland birds fell **42% between 1990 and 2023** ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe)), and SCANS-IV counted about **1.4 million cetaceans** in European Atlantic waters in 2022 ([TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik)). These figures exist as indicators and survey estimates, not as gridded, gap-filled EBV cubes. The three essential-variable frameworks do not match in what they are. GCOS sets numeric Goal, Breakthrough and Threshold requirements for **55 ECVs**, and none of them covers animal abundance. GOOS has **36 EOVs** and reissued its biology specification sheets in late 2026 with ideal, desirable and minimum tiers. GEO BON has **6 classes and 21 EBV names** but sets no numeric accuracy targets. Europe is turning prioritisation into practice. EuropaBON's list grew from **70 to 84 EBVs**. A 2025 gap paper found that **79% of 48 field-based EBVs** have transnational data covering fewer than 70% of countries ([Santana et al. 2025](https://doi.org/10.1111/conl.13134)). An EU Preparatory Action (2026–2028) is now operationalising a small set of EBVs on terrestrial habitats, freshwater benthic invertebrates, freshwater habitats, seagrass, marine mammals and pollinators ([INBO](https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo)). That set closely matches the priorities of Biodiversity Meets Data (BMD). The practical consequence is that a monitoring-gap analysis for species abundance must first translate between three ways of stating requirements. This report proposes how: a three-layer gap method, tiered accuracy depending on the data available, connectivity treated as a layered essential variable, and CAPTAIN-style simulation to put a value on monitoring.

## How to read this report

This report is based on six research notes compiled on 21 December 2026 and on an earlier marine-mammal EBV study. Statements with an inline citation are verified facts from the cited source. Paragraphs or sentences that begin with **Inference:** are the author's reasoning from those facts. Paragraphs that begin with **Proposal:** are new ideas, not published standards. Items marked **(unverified)** come from background knowledge or search snippets that the notes could not confirm against a primary source; check them before reuse. Where sources conflict, both values are given.

The species catalogue was added on 23 December 2026 from four further research notes, one each for marine mammals and turtles, birds, fish and marine invertebrates, and land and freshwater species. Some of its sources were read only as abstracts, agency pages or press releases; the notes say which.

## Key findings

- The Species Abundance EBV is defined as the "predicted count of individuals over contiguous spatial and temporal units addressing the global extent of a species group", and the definition was unchanged on 21 December 2026 ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)).
- No dataset on the EBV Data Portal carries the EBV name "Species abundances". The only abundance-type cube, nocturnal bird migration over western Europe, is filed under Community abundance ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets)).
- EuropaBON specified 70 EBVs in 2023 and 84 by 2024–2026. The 2026 roadmap names bird abundance as an example and proposes a European Biodiversity Observation Coordination Centre (EBOCC) ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530); [Kissling et al. 2026](https://doi.org/10.1038/s44358-026-00140-6)).
- EuropaBON specifies marine mammals only as a distribution EBV (10–50 km, every 3 or 6 years), so a marine mammal abundance product would extend the European specification ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530)).
- GCOS still uses 55 ECVs under GCOS-244/245 (2022). A rationalisation to 41 ECVs and 174 quantities takes effect only with the 2028 Implementation Plan ([GCOS ECV Rationalization](https://gcos.wmo.int/node/24967); [van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf)).
- GOOS lists 36 EOVs, 12 of them in Biology and Ecosystems. Eleven of the 12 BioEco specification sheets were published between October and December 2026; the marine mammal sheet is still a draft (v2.1, June 2026) ([OceanExpert doclist 168](https://oceanexpert.org/doclist/168)).
- The GCOS Marine Habitats ECV is the union of four BioEco EOVs, and the Plankton ECV combines two. Animal abundance has no ECV ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)).
- No framework publishes GCOS-style numeric requirements for any EBV or BioEco EOV abundance variable. This absence is itself the main monitoring-gap finding.
- A species catalogue covers 174 species in 14 tables, from cetaceans and fish stocks to bats and butterflies. Only a few, mainly European cetaceans and the Mediterranean loggerhead turtle, have modelled density with uncertainty; most others have national totals, stock biomass or index values ([SCANS-IV](https://www.tiho-hannover.de/fileadmin/57_79_terr_aqua_Wildtierforschung/79_Buesum/downloads/Berichte/20230928_SCANS-IV_Report_FINAL.pdf); [DiMatteo et al. 2022](https://doi.org/10.3389/fmars.2022.930412)).

## The Species Abundance EBV is defined but still an empty slot

### A predicted count over contiguous space and time

GEO BON places "Species abundances" in the class **Species populations**, together with only one sibling, "Species distributions" ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). The class is defined as "the spatial and temporal variability in the distribution and abundance of species populations". The distribution EBV is an occurrence probability, while the abundance EBV is a **predicted count of individuals**, both "over contiguous spatial and temporal units addressing the global extent of a species group" ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). The nearest related variable sits in another class: "Community abundance", defined as "the abundance of organisms in ecological assemblages" (Community composition). Older EBV netCDF documentation still uses the superseded name "Population abundance" ([EBV Portal how-to](https://portal.geobon.org/downloads/pdf/how_to_ebv-portal.pdf)).

The operational form comes from Jetz et al. (2019). They define species-population EBVs as a space-time-species cube "with its resolution adjusted to represent available evidence and acceptable levels of uncertainty", and they note that distributions are "much more readily addressed than abundances" ([Jetz et al. 2019](https://doi.org/10.1038/s41559-019-0826-1)). GEO BON's standard container is the EBVCube netCDF. It has four dimensions (longitude, latitude, time, entity) and a hierarchy of scenario, metric and cube, read and written by the R package ebvcube ([ebvcube manual](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)).

The portal query on 21 December 2026 makes the gap concrete. Of the 60 datasets, 11 are in class Species populations, and all of them are labelled "Species distributions" or "Other". Examples are habitat availability for mammals, Habitats and Birds Directive species distributions, EBBA farmland bird distributions, and two 10 km occurrence-metric prototypes built from GBIF occurrence cubes ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets)).

**Inference:** seven years after Jetz et al. (2019), every published species-population cube is based on distribution, habitat or occurrence. A modelled abundance cube with ebv_class "Species populations", ebv_name "Species abundances" and species as entities would be a first of its kind, for marine mammals or for any other group.

### A lineage from Pereira 2013 to the European backbone of 2026

The concept runs from Pereira et al. (2013), who proposed EBVs by analogy with climate variables ([Pereira et al. 2013](https://doi.org/10.1126/science.1229931)). Schmeller et al. (2017) gave EBVs an operational definition, and GEO BON's EBV figure is adapted from it ([Schmeller et al. 2017](https://doi.org/10.1007/s10531-017-1386-9)). Navarro et al. (2017) framed the global coordination ([Navarro et al. 2017](https://doi.org/10.1016/j.cosust.2018.02.005)). Kissling et al. (2018) set out the multi-step workflow from raw data to distribution and abundance EBVs. They noted that abundance data are mostly opportunistic counts or standardised population time series ([Kissling et al. 2018](https://doi.org/10.1111/brv.12359)). Fernández et al. (2020) described how modelling integrates in-situ and remote-sensing data into EBVs ([Fernández et al. 2020](https://doi.org/10.1007/978-3-030-33157-3_18)). Kissling et al. (2026) proposed 84 EBVs as the backbone of European monitoring, naming "bird abundance" as an example ([UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)).

**Inference:** in the sense of Schmeller et al. (2017), the abundance EBV is a modelled, gap-filled layer between raw observations and indicators. The Living Planet Index (LPI), the Common Bird Index and the Grassland Butterfly Index are derived from abundance EBVs or their precursors. They are not EBVs themselves.

### Data products: many abundance time series, few abundance surfaces

Several products already meet the "modelled over contiguous units" form, but none is packaged as an EBV cube. **eBird Status and Trends** estimates weekly relative abundance for birds worldwide. Data Version 2023 was released in 2025 (doi:10.2173/WZTW8903), while the Trends products remain at prediction year 2022, and Cornell discourages comparing Status products across versions ([eBird](https://science.ebird.org/es/status-and-trends/data-access/ebird-status-data-version-2023); [ebirdst vignette](https://search.r-project.org/CRAN/packages/ebirdst/vignettes/trends.html)). **EMODnet Biology** converted Continuous Plankton Recorder copepod abundance into gridded average-abundance layers ([EMODnet](https://emodnet.ec.europa.eu/en/use-case/operational-zooplankton-data-service-long-term-monitoring-programme)). **SCANS-IV** density surface models give spatial cetacean densities for the European Atlantic ([Gilles et al. 2025](https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022)).

Most other sources provide abundance **time series**, which are inputs to EBVs or indicators. The LPI reports an average **73% decline (1970–2020)** in monitored vertebrate populations ([WWF](https://www.worldwildlife.org/news/press-releases/wildlife-population-sizes-decline-73-on-average-but-tiger-elephant-turtle-and-tuna-recoveries-offer-hope/)). Our World in Data stresses that about half of the populations declined while half were stable or increasing ([OWID](https://ourworldindata.org/2024-living-planet-index)). An OWID page titled "2026 LPI update" also reports 73%, and whether a new Living Planet Report 2026 exists is **(unverified)** ([OWID 2026](https://ourworldindata.org/2026-lpi-update)). **BioTIME 2.0** holds 11,989,233 records from 708 studies covering 56,400 taxa ([Dornelas et al. 2025](https://researchonline.jcu.edu.au/94569/1/94569.pdf)). **RAM Legacy** v4.66 (November 2024, CC BY 4.0) compiles fish stock assessments ([Zenodo](https://zenodo.org/records/14043031)). B-Cubed **occurrence cubes** aggregate GBIF records by taxon, grid cell and time. They omit empty cells, so absences cannot be inferred ([B3 cube spec](https://labs.gbif.org/~mblissett/b3-spec.html)).

**Inference:** the evidence for abundance EBVs falls into three levels. Design-based absolute estimates (SCANS, seal counts, stock assessments) come first. Model-based relative abundance from structured or semi-structured citizen science (eBird, butterfly monitoring) comes second. Opportunistic occurrence cubes, which give only occupancy or relative intensity, come third. Only the first two levels can deliver a "predicted count" in the strict sense of the definition.

### Models must separate true abundance from the observation process

Abundance EBVs need models that separate the ecological state from detection and effort. For structured counts, these are N-mixture models ([Royle 2004](https://doi.org/10.1111/j.0006-341X.2004.00142.x), DOI not re-verified), distance sampling with density surface models ([Miller et al. 2013](https://doi.org/10.1111/2041-210X.12105), DOI not re-verified) and spatial capture-recapture. **Integrated SDMs** use point-process models as a unifying framework to combine structured and opportunistic data ([Isaac et al. 2020](https://doi.org/10.1016/j.tree.2019.08.006)). Joint SDMs such as HMSC can model counts for whole communities ([Ovaskainen et al. 2017](https://doi.org/10.1111/ele.12757), DOI not re-verified). European bird and butterfly indices use TRIM log-linear Poisson models and regional GAMs, combined into multi-species indicators by geometric means ([Gregory et al. 2005](https://doi.org/10.1098/rstb.2004.1602); [Schmucki et al. 2016](https://doi.org/10.1111/1365-2664.12561); both DOIs not re-verified).

The aggregate indicators are statistically contested. Leung et al. (2020) found that about 1% of populations with extreme declines drive the global LPI mean, while about 98.6% show no mean trend ([Leung et al. 2020](https://doi.org/10.1038/s41586-020-2920-6)). Buschke et al. (2021) showed that random fluctuations bias the LPI's gap-filling step. The authors' blog puts the exaggeration of decline at about 9.6% while still calling the LPI the accepted global standard ([Buschke et al. 2021](https://link.springer.com/article/10.1038/s41559-021-01494-0); [blog](https://communities.springernature.com/posts/accounting-for-random-population-fluctuations-in-the-living-planet-index)).

**Inference:** density surface models, spatial capture-recapture and spatial N-mixture models produce absolute density surfaces and fit the EBV definition directly. Integrated SDMs give intensity, which is absolute only if at least one dataset is calibrated to absolute counts. TRIM- and LPI-type indices give relative time series without a spatial surface, so they are indicator inputs rather than EBV cubes.

### Uncertainty lives in metrics, not in a dedicated field

EBVCube metadata has **no dedicated uncertainty slot**. Producers add uncertainty as further metrics, and ebvcube computes standard deviations on the fly ([ebvcube manual](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)). GEO BON's EML-EBV profile describes uncertainty in the input data along spatial, temporal and taxonomic dimensions, such as imprecise coordinates, but sets no target accuracy ([EML-EBV profile](https://geobon.org/terms/eml-ebv-profile.html)). Policy assessments use uncertainty more explicitly. OSPAR's seal indicator M-3 can be "inconclusive" when confidence intervals span the assessment threshold ([OSPAR M-3](https://oap.ospar.org/media/filer_public/dd/59/dd59c79f-437e-44d6-b7a0-840fb38ff1f6/p00847_m3_seal_abundance_qsr23.pdf)). B-Cubed and INBO propose robustness measures and bootstrapped confidence intervals for cube-based indicators ([INBO](https://www.vlaanderen.be/inbo/publicaties/design-of-data-and-indicator-robustness-measures)). Coverage gaps are a further source: SCANS-IV totals are minima because waters west of Scotland were not surveyed ([TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik)).

**Proposal:** an abundance EBV cube should carry the metrics abundance_mean, abundance_sd, abundance_q025 and abundance_q975. It can optionally add a detection_corrected flag and a data_support metric (surveys or effective sample size per cell), and use scenarios for alternative model structures. Uncertainty should be passed from EBV to indicator by resampling posterior draws or bootstrapping, not by plugging in means.

### Taxon-group examples: mature indicators, no cubes

| Taxon group | Main abundance products | Latest cited headline | Form | Distance from an EBV cube |
|---|---|---|---|---|
| Birds | PECBMS / EU Common Bird Index; eBird Status and Trends; radar migration cube | 168 common EU birds −15%, farmland −42%, forest −4.5% (1990–2023) ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe)) | Index time series; weekly relative-abundance rasters | eBird is close (gridded, modelled); indices are indicator-level |
| Butterflies | eBMS / EU Grassland Butterfly Index | −50% (1991–2023) and −47% (1991–2024), 22 countries, 17 species ([Zenodo 17174718](https://zenodo.org/records/17174718); [Zenodo 18414228](https://zenodo.org/records/18414228)) | Multi-species index | Indicator-level; site counts could feed a spatial model |
| Fish | RAM Legacy stock assessments; ICES DATRAS trawl surveys (unverified URL) | RAM Legacy v4.66, CC BY 4.0 ([Zenodo](https://zenodo.org/records/14043031)) | Stock-level biomass and abundance series | Stock units, not grids |
| Marine mammals (cetaceans) | SCANS-IV design-based surveys and density surface models | About 1.4 million cetaceans, about 409,000 harbour porpoises (2022) ([TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik)) | Absolute density surfaces | Closest to the definition |
| Seals | OSPAR Common Indicator M-3 | Grey seal largely increasing; harbour seal mixed in the Greater North Sea; both declining in Icelandic/Arctic Waters ([OSPAR QSR 2023](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)) | Haul-out counts and pup production per assessment unit | Assessment units, not grids |
| Plankton | Continuous Plankton Recorder via DASSH/OBIS; EMODnet gridded copepod layers | About 2.4 million occurrences, 299 taxa ([OBIS](https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca)) | Sample abundances and gridded averages | Gridded layers are close |

The bird and butterfly series also show how much headlines depend on baseline years: the farmland bird decline was reported as −36%, then −40%, then −42% across successive editions ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe)). **Inference:** EBV metadata must record baseline years explicitly. The marine examples (SCANS density surfaces, CPR gridded layers) are the natural candidates for the first marine Species Abundance EBV cubes.

This table summarises groups. The [species catalogue](#species-catalogue-which-important-species-are-counted-and-in) lists 174 single species with their latest estimates.

### Recent infrastructure still lacks an abundance pipeline

BON in a Box became a published platform in 2026. Its pipelines turn raw data into EBVs and indicators and must be open, API-driven and auditable ([Gonzalez et al. 2026](https://academic.oup.com/bioscience/article/76/4/345/8424339)). Its SDM pipeline feeds the Species Habitat Index, but the notes found no abundance pipeline. BioDT (2022–2025) built ten prototype digital twins, including real-time bird monitoring ([PMC12864969](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12864969/)). EuropaBON's workflow templates cover abundance for wetland, terrestrial and migratory birds, commercial and migratory fishes, selected mammals, butterflies, vectors and pests, but not marine mammals ([Zenodo 10680436](https://zenodo.org/records/10680436)).

## Species catalogue: which important species are counted, and in which unit

No single list defines "important species". This catalogue uses an explicit rule. A species is included if it is listed in EU nature, fisheries or invasive-species law, used in an OSPAR, HELCOM or EU indicator, assessed by a standing body such as ICES or NAMMCO, or widely used worldwide as a flagship for abundance monitoring. The result is 174 species: a broad selection, not a complete inventory. All sources were read on 23 December 2026; the full notes, with more populations, conflicts and unverified items, are in the `research_notes/species_*.md` files.

Three rules apply to every table below:

- **Units never mix.** Individuals, mature individuals, breeding pairs, nests, pups, tonnes and index values cannot be added or compared.
- **Different areas are not a trend.** Two numbers for one species usually describe different populations, seasons or survey areas.
- **A scientific name that is a link opens that species on the [map](#map-viewer).** The map shows reported records, not abundance.

| Group | Species listed | What is usually measured | Main programmes | Distance from an EBV cube |
|---|---|---|---|---|
| [Whales, dolphins and porpoises](#whales-dolphins-and-porpoises-close-to-the-ebv-definition-in) | 19 | Individuals with uncertainty | SCANS, ACCOBAMS survey, NASS | Close: density surfaces exist |
| [Seals and other marine mammals](#seals-and-other-marine-mammals-counts-pups-and-individuals-a) | 10 | Counts, pups or modelled individuals | SMRU, Wadden Sea, HELCOM, WGHARP | Medium: assessment units, not grids |
| [Sea turtles](#sea-turtles-mostly-nests-with-one-open-density-grid) | 5 | Nests or nesting females | National beach programmes | Medium: one open density grid |
| [Birds](#birds-the-best-documented-group) | 45 | Mature individuals, pairs or index | PECBMS, Art. 12, waterbird counts, seabird censuses | Medium in Europe; eBird is closer |
| [Fish](#fish-well-assessed-but-in-tonnes-per-stock) | 27 | Spawning biomass, recruitment or index | ICES, ICCAT | Far: stock units and tonnes |
| [Seabed animals, seagrasses and plankton](#seabed-animals-seagrasses-and-plankton-area-and-density-repl) | 15 | Density, area, cover or biomass | ICES, CPR, OSPAR, CCAMLR | Mixed: plankton close, reefs far |
| [Land and freshwater species](#land-and-freshwater-animals-numbers-for-large-mammals-indice) | 53 | Individuals for large mammals; index for the rest | Art. 17, LCIE, butterfly and bat schemes | Far, except where counts have a design |

### Whales, dolphins and porpoises: close to the EBV definition in Europe

SCANS-IV figures come from the [2022 survey report](https://www.tiho-hannover.de/fileadmin/57_79_terr_aqua_Wildtierforschung/79_Buesum/downloads/Berichte/20230928_SCANS-IV_Report_FINAL.pdf); it did not cover waters west of Scotland or west and south of Ireland. Mediterranean figures come from the 2018 ACCOBAMS survey ([Panigada et al. 2024](https://doi.org/10.3389/fmars.2023.1270513)) and are not corrected for missed animals unless stated. Iceland and Faroes figures come from the [NAMMCO workbook](https://nammco.no/wp-content/uploads/2021/03/best-abundance-estimate_all-species-_all-surveys_updated140321-gd.xlsx). All are individuals; brackets give the coefficient of variation (CV) or a 95% interval. Every cetacean is on Annex IV of the Habitats Directive.

| Species | European Atlantic, SCANS-IV 2022 | Other areas and populations | Trend | Extra policy hooks |
|---|---|---|---|---|
| Harbour porpoise (*Phocoena phocoena*) | 409,244 (298,194–578,505); North Sea 338,918 | Belt Sea 14,403 (9,555–21,769); Baltic Proper 491 (71–1,105) in 2011–2013 ([Amundin et al. 2022](https://doi.org/10.1002/ece3.8554)); Black Sea 93,808 or 114,637 by method ([Paiu et al. 2024](https://doi.org/10.3389/fmars.2024.1248950)) | North Sea: no change since 1994. Belt Sea: −2.7% per year, 90.5% probability of decline ([Owen et al. 2024](https://doi.org/10.3389/fmars.2024.1289808)) | Habitats Directive II; OSPAR List; HELCOM |
| Common bottlenose dolphin (*Tursiops truncatus*) | 126,489 (80,626–198,440) | Mediterranean 63,333 (45,331–88,484); Black Sea 22,720 or 28,583 by method | No clear trend; range edges may have shifted | Habitats Directive II; OSPAR M-4 |
| Common dolphin (*Delphinus delphis*) | 439,212 (309,153–623,987) | Mediterranean 65,359 or 66,359, printed differently in one paper; Black Sea 105,867 or 108,283 by method | Similar to 2005/07 and 2016 | OSPAR M-4 |
| Striped dolphin (*Stenella coeruleoalba*) | 186,825 (94,244–370,355) | Mediterranean 426,744 (327,944–555,310) | Varies strongly between surveys | OSPAR M-4 |
| White-beaked dolphin (*Lagenorhynchus albirostris*) | 67,138 (33,978–119,349) | Iceland and Faroes 159,000 (49,957–506,054) in 2015 | North Sea: no change since 1994 | OSPAR M-4 |
| White-sided dolphin (*Leucopleurus acutus*) | 3,504 (940–7,495) | Iceland and Faroes 131,022 (35,251–486,981) in 2015 | Not comparable with 2016 | ASCOBANS |
| Risso's dolphin (*Grampus griseus*) | 13,854 (4,887–27,867) | Mediterranean 26,006 (14,851–45,540) | Similar to 2016 | ASCOBANS |
| Long-finned pilot whale (*Globicephala melas*) | 3,314 (1,456–7,541) | Iceland and Faroes 262,387 (134,027–513,681) in 2024 ([NAMMCO 2026](https://nammco.no/wp-content/uploads/2026/03/14_nass-2024-updates_nammco33-2026.pdf)); Mediterranean 5,540 | Iceland and Faroes comparable to 2015 | NAMMCO |
| Killer whale (*Orcinus orca*) | No total | Iberian subpopulation 37 in 2023 ([Esteban et al. 2026](https://doi.org/10.1111/mms.70088)); Iceland, Faroes and Norway 22,100 (15,282–32,023) in 2015 | Iberian: stable at a very low number | ACCOBAMS |
| Sperm whale (*Physeter macrocephalus*) | 148 (102–786), Biscay and Iberia only | Mediterranean 2,673 (1,739–4,105) from towed hydrophones ([Boisseau et al. 2024](https://doi.org/10.3389/fmars.2024.1164026)); global 844,761 (CV 0.21) ([Whitehead and Shin 2022](https://doi.org/10.1038/s41598-022-24107-7)) | Slow global recovery | CITES I; ACCOBAMS |
| Cuvier's beaked whale (*Ziphius cavirostris*) | Only all beaked whales together: 4,809 (3,178–7,278) | Mediterranean 2,929 uncorrected; 5,799 corrected for 1990–2016 ([Cañadas et al. 2018](https://doi.org/10.1016/j.ecolind.2017.10.021)) | Not estimated | ACCOBAMS |
| Common minke whale (*Balaenoptera acutorostrata*) | 12,417 (7,038–26,943) | Northeast Atlantic 149,722 (CV 0.15) in 2014–2019 ([NAMMCO](https://nammco.no/common-minke-whale/)) | North Sea: no change since 1989 | CITES I; IWC |
| Fin whale (*Balaenoptera physalus*) | 12,764 (8,875–18,357) | Mediterranean 3,282, corrected; Iceland and Faroes 36,773 (25,811–52,392) in 2015 | Coverage differs between surveys | CITES I; IWC |
| Humpback whale (*Megaptera novaeangliae*) | No total | Iceland and Faroes 9,867 (4,854–20,058) in 2015; Norwegian and Barents Seas 10,708 (4,906–23,370) in 2014–2018 | Norway: more than double the 1996–2001 level | CITES I; IWC |
| Blue whale (*Balaenoptera musculus*) | No total | Iceland and Faroes 3,000 (1,377–6,534) in 2015; global 5,000–15,000 mature individuals ([NAMMCO](https://nammco.no/blue-whale/)) | Increasing | OSPAR List; CITES I |
| North Atlantic right whale (*Eubalaena glacialis*) | No total | Whole species 384 (375–394) at the start of 2024 ([NOAA 2025](https://repository.library.noaa.gov/view/noaa/72014)); 382 for 2025 according to [press](https://wbur.org/news/2026/11/16/engandered-north-atlantic-right-whale-population-drops) | Slow growth after 2020, then a small drop | OSPAR List; CITES I |
| Bowhead whale (*Balaena mysticetus*) | No total | East Greenland to Barents Sea 343 (136–862) in 2015; Western Arctic 15,229 in 2019 ([NOAA 2026](https://www.fisheries.noaa.gov/s3/2026-04/bowhead_whale_westernarctic_apr2026.pdf)) | Increasing | OSPAR List; CITES I |
| Beluga (*Delphinapterus leucas*) | No total | Svalbard 549 (436–723) in 2018; West Greenland 9,072 (4,895–16,815) in 2012 | West Greenland: signs of recovery | CITES II; NAMMCO |
| Narwhal (*Monodon monoceros*) | No total | Baffin Bay 141,909 in 2013 ([COSEWIC 2024](https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/cosewic-assessments-status-reports/narwhal-northern-hudson-bay-baffin-bay-subpop-2024.html)); three East Greenland areas 173, 138 and 3 in 2024 ([NAMMCO](https://nammco.no/narwhal/)) | East Greenland: severe decline | CITES II; NAMMCO |

The pilot whale row shows how coverage can mislead: 3,314 and 262,387 are both valid, for different waters and years. **Inference:** a cetacean EBV cube must mark unsurveyed cells as missing, never as zero.

### Seals and other marine mammals: counts, pups and individuals are different units

| Species | Area and year | Latest estimate and unit | Trend | Policy hooks |
|---|---|---|---|---|
| Harbour seal (*Phoca vitulina*) | United Kingdom, mostly 2019–2023; Wadden Sea, 2025 | 36,956 individuals (30,236–49,274) ([SCOS 2025](https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf)); 23,954 seals counted ([CWSS 2025](https://doi.org/10.5281/zenodo.17601011)) | Wadden Sea moult count about −4% per year since 2020 | Habitats Directive II and V; OSPAR M-3; HELCOM |
| Grey seal (*Halichoerus grypus*) | United Kingdom, mostly 2019–2023; Baltic Sea, 2021 | 160,012 individuals (138,435–187,613) ([SCOS 2025](https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf)); about 60,000 individuals from 42,000 counted ([HELCOM](https://indicators.helcom.fi/indicator/grey-seal-abundance/)) | Baltic +5.1% per year (2003–2021) | Habitats Directive II and V; OSPAR M-3 and M-5; HELCOM |
| Ringed seal (*Pusa hispida*) | Bothnian Bay, 2016–2021; Lake Saimaa, 2026 | 14,602 seals counted, more than 20,000 estimated ([HELCOM](https://indicators.helcom.fi/indicator/ringed-seal-abundance/)); about 545 individuals ([Metsähallitus](https://www.metsa.fi/en/nature-and-heritage/species/saimaa-ringed-seal/)) | Bothnian Bay not assessable after 2012; Saimaa increasing | Habitats Directive II and V; HELCOM: not good |
| Harp seal (*Pagophilus groenlandicus*) | Barents and White Sea, 2023; Northwest Atlantic, 2024 | 1,361,993 individuals (456,582–4,161,381) ([WGHARP 2023](https://nammco.no/wp-content/uploads/2023/10/wgharp2023.pdf)); 4.4 million (3.65–5.35 million) ([DFO 2025](https://publications.gc.ca/site/eng/9.956359/publication.html)) | Declining in both areas | Habitats Directive V; NAMMCO |
| Hooded seal (*Cystophora cristata*) | Greenland Sea, 2023 | 76,832 individuals (60,262–98,009) ([WGHARP 2023](https://nammco.no/wp-content/uploads/2023/10/wgharp2023.pdf)) | Below 85,790 in 2011 | Habitats Directive V; NAMMCO |
| Mediterranean monk seal (*Monachus monachus*) | Global, published 2024 | 815–997 individuals, from pup counts ([MMC](https://www.mmc.gov/priority-topics/species-of-concern/mediterranean-monk-seal/)) | Increasing; Endangered to Vulnerable in 2023 | Habitats Directive II (priority) and IV; Barcelona Convention |
| Walrus (*Odobenus rosmarus*) | Svalbard, 2018; Pacific, 2013–2017 | 5,503 individuals (5,031–6,036) ([NAMMCO](https://nammco.no/atlantic-walrus/)); 257,193 (171,138–366,366) ([Beatty et al. 2022](https://doi.org/10.3354/meps14131)) | Svalbard up from 3,886 in 2012 | CITES III |
| Polar bear (*Ursus maritimus*) | Global, 2016; East Greenland, 2023 | 26,000 individuals (22,000–31,000) ([PBSG 2024](https://iucn-pbsg.org/wp-content/uploads/2024/11/PBSG-Status-Criteria-and-Report_Final_2024Oct7.pdf)); 2,364 (1,400–3,991) ([Range States 2026](https://polarbearagreement.org/resources/meeting-documents/pbrs-mop/2025-2026-virtual-greenland/2025-2026-mop-presentations/07-country-research-reports)) | Varies by subpopulation; several lack data | CITES II |
| Sea otter (*Enhydra lutris*) | Southeast Alaska, 2022; California, 2019 | 22,359 individuals (19,595–25,290) ([USFWS 2023](https://www.fws.gov/sites/default/files/documents/Northern-Sea-Otter-Stock-Assessment-Report-Southeast-Alaska-2023.pdf)); 2,962 ([MMC](https://www.mmc.gov/priority-topics/species-of-concern/southern-sea-otter/)) | California declining since 2016 | CITES II |
| Dugong (*Dugong dugon*) | Australia only, 2025 assessment | About 166,000 individuals (SE 21,500) ([CMS 2025](https://researchonline.jcu.edu.au/86161/1/A%20Global%20Assessment%20of%20Dugong%20Executive%20Summary.pdf)) | Regional declines; no world total found | CMS |

### Sea turtles: mostly nests, with one open density grid

| Species | Area and year | Latest estimate and unit | Trend | Policy hooks |
|---|---|---|---|---|
| Loggerhead turtle (*Caretta caretta*) | Mediterranean, 2003–2018 | 1,201,845 individuals at sea (838,864–1,548,280) ([DiMatteo et al. 2022](https://doi.org/10.3389/fmars.2022.930412)); more than 8,000 nests per year ([IUCN 2022](https://iucn.org/sites/default/files/2022-06/conservation_of_mediterranean_turtles_in_the_mediterranean_sea_en.pdf)) | Nest counts increasing | Habitats Directive II (priority) and IV; OSPAR List |
| Green turtle (*Chelonia mydas*) | Akyatan beach, Türkiye, 2012–2021 | 387 nests per year on average (201–559) ([Yılmaz et al. 2022](https://doi.org/10.6620/zs.2022.61-53)) | Slight increase, not significant; no current Mediterranean total found | Habitats Directive II (priority) and IV |
| Leatherback turtle (*Dermochelys coriacea*) | Northwest Atlantic, 2013–2017 | About 23,000 nests per year ([COSEWIC 2022](https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/cosewic-assessments-status-reports/leatherback-sea-turtle-atlantic-2022.html)) | −4.21% per year (1990–2017) | Habitats Directive IV; OSPAR List |
| Hawksbill turtle (*Eretmochelys imbricata*) | 88 sites worldwide, 2013 review | 22,004–29,035 nesting females per year ([NMFS 2013](https://repository.library.noaa.gov/view/noaa/17041/noaa_17041_DS1.pdf)) | 28 of 41 sites declining | Habitats Directive IV |
| Kemp's ridley turtle (*Lepidochelys kempii*) | Mexico, 2022 | About 17,000 nests per year ([Hays et al. 2025](https://repository.library.noaa.gov/view/noaa/67176/noaa_67176_DS1.pdf)) | Up from 702 nests in 1985 | Habitats Directive IV |

The [Mediterranean loggerhead model](https://seamap.env.duke.edu/models/NUWC/Med/) offers 5 km grids of density and CV for download. It is the only open gridded abundance product with cell-level uncertainty found in the marine mammal and turtle search, although its licence is not stated.

### Fish: well assessed, but in tonnes per stock

Commercial stock values are spawning stock biomass (SSB) in 2025 from the [ICES Stock Assessment Database](https://sag.ices.dk/SAG_API/api/StockList?year=2026), with the interval in brackets; the 2026 values are often forecasts. Blim is the level below which reproduction is impaired. MSY Btrigger is the level below which advised catches are reduced. Biomass is not a count of individuals, so none of these values is a Species Abundance EBV as it stands.

#### Commercial marine fish

| Species | Stock | SSB or index, 2025 | Status in the latest advice | Policy hooks |
|---|---|---|---|---|
| Atlantic cod (*Gadus morhua*) | Northern Shelf, three substocks | 8,741 t; 26,779 t; 18,216 t | Two of three substocks below Blim; zero catch advised for 2027 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932018)) | CFP; MSFD D3; OSPAR List |
| Atlantic cod (*Gadus morhua*) | Western Baltic | 0.12 relative SSB (0.07–0.19) | Below Blim; zero catch advised ([ICES 2025](https://doi.org/10.17895/ices.advice.27202560)) | CFP; HELCOM Red List |
| Atlantic herring (*Clupea harengus*) | North Sea autumn spawners | 1,682,294 t (1,403,761–2,016,094) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.32133961)) | CFP; MSFD D3 |
| Atlantic herring (*Clupea harengus*) | Western Baltic spring spawners | 110,526 t (85,439–142,978) | Below Blim ([ICES 2026](https://doi.org/10.17895/ices.advice.32133847)) | CFP; MSFD D3 |
| European sprat (*Sprattus sprattus*) | Baltic Sea | 620,553 t (523,975–734,932) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932426)) | CFP; MSFD D3 |
| Haddock (*Melanogrammus aeglefinus*) | North Sea and west of Scotland | 751,318 t (642,260–878,896) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932057)) | CFP; MSFD D3 |
| Whiting (*Merlangius merlangus*) | North Sea | 341,967 t (274,264–426,381) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932456)) | CFP; MSFD D3 |
| European plaice (*Pleuronectes platessa*) | North Sea and Skagerrak | 1,043,184 t (869,436–1,251,654) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932264)) | CFP; MSFD D3 |
| Common sole (*Solea solea*) | North Sea | 69,198 t (61,614–76,782) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932402)) | CFP; MSFD D3 |
| Atlantic mackerel (*Scomber scombrus*) | Northeast Atlantic | 3,072,051 t (2,391,464–3,946,328) | Below MSY Btrigger; the peak was 13.4 million t in 2014 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932144)) | Coastal-state management; MSFD D3 |
| European hake (*Merluccius merluccius*) | Northern stock | 109,006 t (88,461–134,322) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932108)) | CFP; MSFD D3 |
| European anchovy (*Engraulis encrasicolus*) | Bay of Biscay | 122,047 t (69,722–174,372) | Above Bpa and Blim ([ICES 2026](https://doi.org/10.17895/ices.advice.30931934)) | CFP; MSFD D3 |
| European sardine (*Sardina pilchardus*) | Atlantic Iberia | 528,202 t aged one year or more (379,726–676,678) | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932258)) | CFP; MSFD D3 |
| Lesser sandeel (*Ammodytes marinus*) | North Sea area 3r | 91,332 t (55,901–149,219) | The 2026 value, 35,045 t, is below Blim and the lowest since 1987 ([ICES 2026](https://doi.org/10.17895/ices.advice.31430314)) | CFP; key prey of seabirds |
| European seabass (*Dicentrarchus labrax*) | North Sea to Celtic Sea | 25,743 t (20,671–31,418) | Above MSY Btrigger; the low was 14,648 t in 2017 ([ICES 2026](https://doi.org/10.17895/ices.advice.30931973)) | CFP; MSFD D3 |
| Atlantic bluefin tuna (*Thunnus thynnus*) | East Atlantic and Mediterranean | No absolute biomass in the text read | No overfishing; biomass status not determined ([ICCAT](https://www.iccat.int/Documents/SCRS/ExecSum/BFT_E_ENG.pdf)) | ICCAT; OSPAR List |

#### Sharks, rays and migratory fish

| Species | Area | Latest estimate and unit | Status or trend | Policy hooks |
|---|---|---|---|---|
| Spurdog (*Squalus acanthias*) | Northeast Atlantic, 2025 | 652,023 t total biomass (517,935–786,111) | Recovering from 193,963 t in 2004 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932039)) | CFP; OSPAR List |
| Thornback ray (*Raja clavata*) | North Sea, 2025 | 1.216 times the MSY biomass (0.775–1.909) | Above MSY Btrigger ([ICES 2025](https://doi.org/10.17895/ices.advice.27202827)) | CFP; OSPAR List |
| Blue shark (*Prionace glauca*) | North Atlantic, 2021 | 1.00 times the MSY biomass (0.75–1.31) | 50.1% probability of being overfished ([ICCAT](https://www.iccat.int/Documents/SCRS/ExecSum/BSH_ENG.pdf)) | ICCAT |
| Porbeagle (*Lamna nasus*) | Northeast Atlantic, 2026 | No usable estimate | ICES withdrew the model-based status in 2026 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932303)) | OSPAR List |
| Basking shark (*Cetorhinus maximus*) | Waters around Mull, Coll and Tiree | 985 individuals present in 2010 (494–1,683); 201 in 2011 | Short local gatherings, not a trend; no regional estimate ([Gore et al. 2016](https://doi.org/10.1371/journal.pone.0150160)) | OSPAR List; CITES II |
| Angelshark (*Squatina squatina*) | Corsica, 2025 paper | Effective population size 290 (209–453), a genetic measure and not a count | Gone from 90% of its historical range ([Faure et al. 2025](https://doi.org/10.1002/ece3.72275)) | OSPAR List |
| Flapper skate (*Dipturus intermedius*) | One Scottish protected area, 2019 | 848 and 524 residents in two parts | Up from 403 (2016) and 355 (2018) ([Marine Directorate 2024](https://blogs.gov.scot/marine-scotland/2024/05/02/targeted-protection-for-critically-endangered-flapper-skate-proves-effective/)) | OSPAR List |
| European eel (*Anguilla anguilla*) | Whole range, 2025 | Glass eel recruitment 1.4% (North Sea) and 12.1% (elsewhere) of the 1960–1979 mean | Critical; zero catch advised ([ICES 2026](https://doi.org/10.17895/ices.advice.30932042)) | EU Eel Regulation; CITES II |
| Atlantic salmon (*Salmo salar*) | Northern and southern Northeast Atlantic, 2025 | 311,000 and 468,000 spawners (medians, projected) | Down from 393,000 and 559,000 in 2019 ([ICES 2026](https://doi.org/10.17895/ices.advice.31026064)) | Habitats Directive II and V; NASCO |
| Sea trout (*Salmo trutta*) | Baltic Sea | No single number; young fish per 100 m² | Not good in the Bothnian Bay ([HELCOM](https://indicators.helcom.fi/indicator/trout-abundance/)) | HELCOM |
| European sturgeon (*Acipenser sturio*) | Gironde, Garonne and Dordogne | Fewer than 800 wild mature fish; no detailed estimate exists ([NOAA](https://www.fisheries.noaa.gov/species/european-sturgeon)) | Last natural spawning in 1994; restocked | Habitats Directive II and IV; CITES I |
| Allis shad (*Alosa alosa*) | Garonne and Dordogne, 2019 | Fishway counts only | Down by more than 99.5% since the 1980s ([Boussinet et al. 2024](https://doi.org/10.1111/jfb.15647)) | Habitats Directive II and V; OSPAR List |
| Sea lamprey (*Petromyzon marinus*) | Garonne and Dordogne, 2019 | Fishway counts only | From tens of thousands to nearly zero ([Boulêtreau et al. 2020](https://doi.org/10.1038/s41598-020-62916-w)) | Habitats Directive II; OSPAR List |

### Seabed animals, seagrasses and plankton: area and density replace counts

| Species | Area and year | Latest estimate and unit | Status or trend | Policy hooks |
|---|---|---|---|---|
| Norway lobster (*Nephrops norvegicus*) | Fladen Ground, 2025 | 4.83 billion individuals (4.03–5.63) from underwater video of burrows | Above MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932240)) | CFP; MSFD D3 |
| Northern shrimp (*Pandalus borealis*) | Skagerrak and Norwegian Deep, 2025 | 0.375 times the MSY biomass (0.289–0.485) | Below Blim ([ICES 2026](https://doi.org/10.17895/ices.advice.30932306)) | CFP; MSFD D3 |
| Brown shrimp (*Crangon crangon*) | North Sea, 2025 | No abundance estimate; landings 25,627 t | Catch per effort hit a low in 2023 ([ICES WGCRAN 2026](https://doi.org/10.17895/ices.pub.34981849)) | MSFD D3 |
| European flat oyster (*Ostrea edulis*) | Strangford Lough, 2005 | Fewer than 600,000 individuals ([Ulster Wildlife 2023](https://www.ulsterwildlife.org/sites/default/files/2023-03/Ulster%20Wildlife%20Strangford%20Lough%20Native%20Oyster%20Assessment%202021-22%20Final.pdf)) | From more than 1.2 million in 2003; no recent wide estimate | OSPAR List |
| Blue mussel (*Mytilus edulis*) | Dutch Wadden Sea, tidal flats, 2025 | About 7,000 ha of beds ([WUR](https://www.wur.nl/en/longread/counting-shellfish-fishermen-and-birds)) | Up from about 2,000 ha | OSPAR List |
| Noble pen shell (*Pinna nobilis*) | Thau Lagoon, 2024 | 1,931 live individuals recorded ([Foulquié et al. 2024](https://doi.org/10.3354/esr01357)) | Open-sea populations wiped out by disease | Habitats Directive IV; Barcelona Convention |
| Ocean quahog (*Arctica islandica*) | South-eastern North Sea, 2003 paper | 7 adults per 100 m² ([MarLIN](https://www.marlin.ac.uk/species/detail/1519)) | Range shrank in Dutch waters | OSPAR List |
| Cold-water coral (*Desmophyllum pertusum*) | Darwin Mounds, 2019 | Live coral cover 1.0% on western mounds and 0.1% on eastern mounds ([Bett et al. 2025](https://doi.org/10.1016/j.scitotenv.2025.180118)) | No recovery after 16 years without trawling | Habitats Directive Annex I (reefs); OSPAR List |
| Red coral (*Corallium rubrum*) | Scandola, Corsica, 2018 | 22 colonies per m² ([Gómez-Gras et al. 2021](https://doi.org/10.1098/rspb.2021.2384)) | 67 per m² in 2003, before repeated heatwaves | Habitats Directive V; Barcelona Convention |
| Common eelgrass (*Zostera marina*) | Europe, 66 sites, 1869–2016 | Net change −22,206 ha ([de los Santos et al. 2019](https://doi.org/10.1038/s41467-019-11340-4)) | 57% of the maximum compiled area lost | OSPAR List; WFD |
| Neptune grass (*Posidonia oceanica*) | Mediterranean, 2015 | 1,224,707 ha mapped ([Telesca et al. 2015](https://doi.org/10.1038/srep12505)) | Loss estimates differ between sources | Habitats Directive Annex I; WFD |
| *Calanus finmarchicus* (cold-water copepod) | Greater North Sea | Biomass index from the plankton recorder | −70% between the 1960s and 2010s ([ICES](https://www.ices.dk/advice/ESD/Pages/Greater-North-Sea-Pelagic-habitat.aspx)) | MSFD D1 and D4 |
| *Calanus helgolandicus* (warmer-water copepod) | Plymouth station L4, 25 years | Mean abundance varies four-fold between years ([Maud et al. 2015](https://plymsea.ac.uk/id/eprint/6779/)) | No long-term shift in timing | MSFD D1 and D4 |
| Sea sparkle (*Noctiluca scintillans*) | Helgoland, 1962–2020 | Yearly maxima 80–22,500 cells per litre | 1.65 times more abundant since the 1990s ([Kordubel et al. 2024](https://doi.org/10.1016/j.hal.2024.102699)) | MSFD D5 |
| Antarctic krill (*Euphausia superba*) | Southwest Atlantic sector, 2018–19 | 62.6 million t (sampling CV 13%) ([Krafft et al. 2021](https://doi.org/10.1093/jcbiol/ruab046)) | 60.3 million t in 2000, over a different area | CCAMLR |

Jellyfish are missing because no current series with a stated unit was found.

### Birds: the best-documented group

Unless another source is linked, European sizes are mature individuals from the [European Red List of Birds 2021](https://doi.org/10.2779/148326), based mainly on 2013–2018 data, with the range in brackets. Percentages marked PECBMS are changes in a [PECBMS](https://pecbms.info/trends-and-indicators/species-trends/) index up to 2025, not population sizes. Counts for Britain and Ireland come from the [Seabird Monitoring Programme report](https://www.bto.org/sites/default/files/bto-jncc-rspb-seabird-montoring-programme-annual-report-2024.pdf) and use apparently occupied nests, sites, burrows or territories. Flyway totals from the [Waterbird Populations Portal](https://wpp.wetlands.org/explore) carry no unit on the page and are read here as individuals.

#### Seabirds and sea ducks

| Species | European population (range) | Trend and recent counts | Policy hooks |
|---|---|---|---|
| Atlantic puffin (*Fratercula arctica*) | 7,820,000 (7,400,000–8,240,000), decreasing | −24% burrows at comparable British and Irish sites between 1998–2002 and 2015–2021 | OSPAR B1; AEWA |
| Black-legged kittiwake (*Rissa tridactyla*) | 3,330,000 (3,250,000–3,450,000), decreasing | 241,321 nests in Britain and Ireland (2015–2021), −42% since 1998–2002 | OSPAR B1: below threshold in all regions assessed; AEWA |
| Common guillemot (*Uria aalge*) | 3,660,000 (2,990,000–4,430,000), increasing | 1,449,589 individuals at British and Irish colonies (2015–2021), −8% since 1998–2002 | OSPAR B1 passed; HELCOM good |
| Razorbill (*Alca torda*) | 763,000 (519,000–1,070,000), increasing | 258,629 individuals at British and Irish colonies (2015–2021), +18% since 1998–2002 | OSPAR B1 passed; HELCOM good |
| Northern gannet (*Morus bassanus*) | 822,000 (821,000–823,000), increasing | 360,748 sites or nests in Britain and Ireland (2015–2021); −25% at 13 UK sites after avian influenza ([RSPB 2024](https://files.pca-cpa.org/pcadocs/2024-45/2.%20The%20United%20Kingdom%27s%20Written%20Submission%20-%20Exhibits/Exhibit%20R-0113.pdf)) | OSPAR B1 passed, on data to 2020 |
| Northern fulmar (*Fulmarus glacialis*) | 6,790,000 (6,350,000–7,660,000), decreasing | 352,995 sites in Britain and Ireland (2015–2021), −35% since 1998–2002 | OSPAR B1: below threshold in all regions assessed |
| Balearic shearwater (*Puffinus mauretanicus*) | 5,800 (5,800–5,900), decreasing | About 3,000 breeding pairs from colonies, or 7,200 or more from an alternative estimate; −14% per year in a demographic model ([OSPAR 2022](https://oap.ospar.org/en/versions/2212-en-1-0-0-balearic-shearwater/)) | Birds Directive Annex I; OSPAR |
| European storm petrel (*Hydrobates pelagicus*) | 825,000 (810,000–848,000), trend unknown | 147,578 sites in Britain and Ireland (2015–2021); methods changed between censuses | Birds Directive Annex I; OSPAR B1 |
| Great skua (*Stercorarius skua*) | 27,600 (25,800–30,000), increasing | 10,971 territories in Britain and Ireland (2015–2021); then −76% at 356 UK sites, from 9,088 to 2,160 territories by 2023 ([RSPB 2024](https://files.pca-cpa.org/pcadocs/2024-45/2.%20The%20United%20Kingdom%27s%20Written%20Submission%20-%20Exhibits/Exhibit%20R-0113.pdf)) | OSPAR B1 passed, on data to 2020 |
| Arctic tern (*Sterna paradisaea*) | 1,220,000 (1,060,000–1,510,000), stable | 33,215 nests in Britain and Ireland (2015–2021), −35% since 1998–2002 | Birds Directive Annex I; HELCOM good |
| Little tern (*Sternula albifrons*) | 81,600 (66,800–101,000), decreasing | 1,403 nests in the UK (2015–2021) | Birds Directive Annex I; OSPAR B1 passed; HELCOM good |
| Sandwich tern (*Thalasseus sandvicensis*) | 258,000 (160,000–320,000), increasing | 20,531 adults found dead in north-western Europe in 2022, more than 17% of the breeding population ([Knief et al. 2024](https://doi.org/10.1017/S0959270923000400)) | Birds Directive Annex I; OSPAR B1 passed; HELCOM good |
| European herring gull (*Larus argentatus*) | 1,130,000 (1,060,000–1,220,000), decreasing | 74,926 natural nests in Britain and Ireland (2015–2021), −41% since 1998–2002 | OSPAR B1; HELCOM good |
| Common eider (*Somateria mollissima*) | 1,410,000 (1,220,000–1,630,000), decreasing | Just under 185,000 in the Wadden Sea, against more than 282,000 in the 1990s ([Kleefstra et al. 2025](https://stats.sovon.nl/static/publicaties/2025_Migratory_bird_trends.pdf)) | OSPAR B1 failed; HELCOM index 0.196, not good |
| Velvet scoter (*Melanitta fusca*) | 57,100 (36,800–80,300), decreasing | Flyway 220,000–410,000, "increasing?" on the portal; the sources disagree | HELCOM index 0.499, not good |
| Long-tailed duck (*Clangula hyemalis*) | 1,120,000 wintering (865,000–1,610,000), decreasing | Flyway 1,600,000, stable on the portal | AEWA |
| Emperor penguin (*Aptenodytes forsteri*) | Global: 500,000 (450,000–520,000) in a [2026 draft assessment](https://forums.birdlife.org/wp-content/uploads/2026/02/Emperor-Penguin.pdf) | −22% in one Antarctic sector from 2009, counted from satellite images ([Fretwell et al. 2025](https://doi.org/10.1038/s43247-025-02345-7)); the interval includes zero | Outside EU law |
| Wandering albatross (*Diomedea exulans*) | Global: about 9,616 annual breeding pairs | 1,278 pairs on South Georgia in 2023/24 ([ESR 57](https://doi.org/10.3354/esr01427)) | ACAP |

The [OSPAR bird indicator](https://oap.ospar.org/en/versions/2361-en-1-0-0-marine-bird-abundance/) ends between 2016 and 2020, before the 2021–2022 avian influenza outbreak. Great skua, gannet and Sandwich tern therefore pass a threshold that 2023 counts at surveyed UK sites no longer support. **Inference:** time to publication is a quality attribute of an abundance EBV, just as uncertainty is.

#### Waders, geese and cranes

| Species | European population (range) | Trend and recent counts | Policy hooks |
|---|---|---|---|
| Black-tailed godwit (*Limosa limosa*) | 300,000 (272,000–334,000) | PECBMS −68% (1984–2025). The western European flyway (63,000–99,000) is decreasing and the Icelandic one (143,000–204,000) increasing | Birds Directive Annex II; AEWA; NRR farmland list |
| Eurasian curlew (*Numenius arquata*) | 470,000 (405,000–553,000), decreasing | PECBMS −33% (1980–2025); flyway 610,000–830,000 | Birds Directive Annex II; AEWA; NRR farmland list |
| Eurasian oystercatcher (*Haematopus ostralegus*) | 598,000 (526,000–692,000), decreasing | PECBMS −30% (1980–2025); Wadden Sea about 325,000 against 650,000 in 1987–1995 ([Kleefstra et al. 2025](https://stats.sovon.nl/static/publicaties/2025_Migratory_bird_trends.pdf)) | Birds Directive Annex II; AEWA; HELCOM good |
| Red knot (*Calidris canutus*) | 296,000 wintering (268,000–325,000), decreasing | Flyways: *islandica* 310,000–390,000 and *canutus* 250,000, both decreasing | Birds Directive Annex II; AEWA |
| Bar-tailed godwit (*Limosa lapponica*) | 108,000 wintering (98,600–119,000), stable | Flyways: *lapponica* 150,000–180,000, stable; *taymyrensis* 500,000, decreasing | Birds Directive Annex I; AEWA |
| Barnacle goose (*Branta leucopsis*) | 939,000 wintering (877,000–1,010,000), increasing | About 1.6 million in one management unit in July 2024; Svalbard population 65,516 (55,558–76,459) in March 2026 ([EGMP 2026](https://pure.au.dk/ws/portalfiles/portal/479524047/EGMP_Population_Status_Assessment_Report_2026.pdf)) | Birds Directive Annex I; AEWA goose platform |
| Greylag goose (*Anser anser*) | 866,000 wintering (797,000–975,000), increasing | 802,320 wintering in north-western Europe in January 2025 ([EGMP 2026](https://pure.au.dk/ws/portalfiles/portal/479524047/EGMP_Population_Status_Assessment_Report_2026.pdf)) | Birds Directive Annex II; AEWA goose platform |
| Greater white-fronted goose (*Anser albifrons*) | 1,420,000 wintering (1,180,000–1,970,000), stable | Baltic and North Sea flyway 1,000,000–1,400,000, stable; Greenland 15,000, decreasing | Birds Directive Annex II; AEWA |
| Lesser white-fronted goose (*Anser erythropus*) | 420 (340–530), decreasing | Fennoscandian population 105–120, increasing | Birds Directive Annex I; AEWA |
| Common crane (*Grus grus*) | 362,000 (309,000–423,000), increasing | PECBMS +581% (1984–2025) | Birds Directive Annex I; AEWA |

#### Farmland birds, forest birds and raptors

| Species | European population (range) | Trend and recent counts | Policy hooks |
|---|---|---|---|
| Eurasian skylark (*Alauda arvensis*) | 106 million (87.8–132 million), decreasing | PECBMS −60% (1980–2025) | NRR farmland list in 23 Member States |
| European turtle dove (*Streptopelia turtur*) | 6,900,000 (5,020,000–9,510,000), decreasing | PECBMS −87% (1980–2025). Western flyway 2.13 million pairs in 2024, +40.5% since 2021 after hunting was suspended ([TFRB 2025](https://operationturtledove.org/wp-content/uploads/2025/03/TFRB-25-03-02-Technical-recommendation-2025.pdf)); UK −98% (1995–2024) ([JNCC 2025](https://jncc.gov.uk/our-work/official-statistic-on-turtle-dove-population-trends)) | Birds Directive Annex II; NRR farmland list |
| Grey partridge (*Perdix perdix*) | 2,820,000 (2,290,000–3,750,000), decreasing | PECBMS −92% (1980–2025) | Birds Directive Annex II; NRR farmland list |
| Northern lapwing (*Vanellus vanellus*) | 3,820,000 (3,180,000–4,590,000), decreasing | PECBMS −72% (1980–2025) | Birds Directive Annex II; AEWA; NRR farmland list |
| Corn bunting (*Emberiza calandra*) | 52.1 million (42.2–67.8 million), decreasing | PECBMS −71% (1980–2025) | NRR farmland list |
| Ortolan bunting (*Emberiza hortulana*) | 8,940,000 (7,220,000–11,300,000), decreasing | PECBMS −96% (1980–2025) | Birds Directive Annex I; NRR farmland list |
| Yellowhammer (*Emberiza citrinella*) | 45.5 million (39–54 million), decreasing | PECBMS −57% (1980–2025) | NRR farmland list |
| House sparrow (*Passer domesticus*) | 316 million (270–378 million), decreasing | PECBMS −40% (1980–2025) | NRR farmland list |
| Barn swallow (*Hirundo rustica*) | 66.5 million (51.9–89.5 million), decreasing | PECBMS −19% (1980–2025) | NRR farmland list |
| Common swift (*Apus apus*) | 41.7 million (32.2–56.7 million), decreasing | PECBMS −36% (1980–2025) | Birds Directive Art. 12 only |
| Willow tit (*Poecile montanus*) | 18.8 million (14–25.4 million), decreasing | PECBMS −75% (1980–2025) | PECBMS forest species |
| Western capercaillie (*Tetrao urogallus*) | 2,110,000 (1,590,000–3,420,000), decreasing | No percentage found | Birds Directive Annex I |
| Little bustard (*Tetrax tetrax*) | 228,000 (194,000–280,000), decreasing | PECBMS −86% (1998–2025) | Birds Directive Annex I; NRR farmland list (Spain) |
| White stork (*Ciconia ciconia*) | 530,000 (502,000–563,000), increasing | PECBMS +92% (1980–2025) | Birds Directive Annex I; NRR farmland list |
| White-tailed eagle (*Haliaeetus albicilla*) | 24,500 (20,900–29,200), increasing | No percentage found | Birds Directive Annex I |
| Red kite (*Milvus milvus*) | 70,300 (65,100–76,600), increasing | No percentage found | Birds Directive Annex I |
| Griffon vulture (*Gyps fulvus*) | 75,700 (69,600–89,400), increasing | No percentage found | Birds Directive Annex I |

### Land and freshwater animals: numbers for large mammals, indices for the rest

Quantity codes: N is a population size, D a density, IDX a relative index, BAG a hunting or control bag, and OCC or DIST occupancy or distribution. OCC, DIST and BAG are not abundance, and are listed only where nothing better was found.

#### Large mammals

| Species | Area and year | Latest estimate | Type | Trend | Policy hooks |
|---|---|---|---|---|---|
| Grey wolf (*Canis lupus*) | Europe, 34 countries or regions, 2023; EU, 2023 | About 23,000 ([European Commission](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)); about 20,300 in the EU ([Commission analysis 2023](https://www.euromontana.org/wp-content/uploads/2024/01/2023-12-EC-situationofthewolf.pdf)) | N | +35% since 2016 | Habitats Directive Annex V, moved from Annex IV by [Directive (EU) 2025/1237](https://eur-lex.europa.eu/eli/dir/2025/1237/oj/eng) |
| Brown bear (*Ursus arctos*) | Europe, 2023 | 20,500 ([European Commission](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N | +17% since 2016 | Habitats Directive II and IV |
| Eurasian lynx (*Lynx lynx*) | Europe, 2023 | About 9,400 ([European Commission](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N | +12% since 2016, but also described as little changed | Habitats Directive II and IV |
| Iberian lynx (*Lynx pardinus*) | Spain and Portugal, 2025 | 2,663, of which 542 breeding or territorial females ([MITECO 2026](https://www.miteco.gob.es/content/dam/miteco/es/prensa/junio-2026/Informe%20censo%20lince%202025_para%20web.pdf)) | N | Increasing | Habitats Directive II and IV |
| Wolverine (*Gulo gulo*) | Norway, Sweden, Finland, 2023 | About 1,300 ([European Commission](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N | +16% since 2016, but also described as stable | Habitats Directive II |
| Golden jackal (*Canis aureus*) | Europe, 2023 | At least 150,000; the source says no reliable estimate is possible ([European Commission](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N, weak | Increasing | Habitats Directive V |
| European bison (*Bison bonasus*) | World, end of 2022 | 10,536, of which 8,225 wild ([Danila 2024](https://mail.technicalgeography.org/pdf/1_2024/10_danila.pdf)) | N | 9,554 a year earlier | Habitats Directive II and IV |
| Wild boar (*Sus scrofa*) | 19 study areas, mainly in eastern Europe | 0.35–15.25 per km² ([ENETWILD 2022](https://doi.org/10.2903/sp.efsa.2022.en-7214)) | D | None for density; more than 3.3 million shot per year in 30 countries ([FACE 2025](https://www.face.eu/wp-content/uploads/2025/07/FACE-ungulate-harvest-report-2025_687f7566.pdf)) | Animal health law, not nature law |
| Red deer (*Cervus elaphus*) | Europe, early 2000s | 1.7 million ([FACE 2025](https://www.face.eu/wp-content/uploads/2025/07/FACE-ungulate-harvest-report-2025_687f7566.pdf)) | N, old | 1.1 million in 1984 | Bern Convention III |
| European roe deer (*Capreolus capreolus*) | Europe, early 2000s | 9.5 million; the true number may be about 1.5 times that ([Burbaitė and Csányi 2009](https://doi.org/10.3176/eco.2009.3.02)) | N, old | 6.2 million in 1984 | Bern Convention III |
| Alpine ibex (*Capra ibex*) | Alps, 2015 | 55,297 (95% CrI 51,157–62,710) ([Brambilla et al. 2020](https://doi.org/10.1111/mam.12194)) | N | Slight increase over about ten years | Habitats Directive V |
| Northern chamois (*Rupicapra rupicapra*) | Alps and nearby ranges, about 2016 | About 440,000 ([Canton of Schwyz](https://www.sz.ch/public/upload/assets/60335/Die_Gaemse_in_der_Schweiz.pdf?fp=1)) | N, weak | Swiss bag fell from nearly 20,000 (1994) to 11,650 (2015) | Habitats Directive V |
| African savanna elephant (*Loxodonta africana*) | 18 countries, 2014–2015 | 352,271 (95% CI 334,464–370,078) ([Chase et al. 2016](https://doi.org/10.7717/peerj.2354)) | N | About −8% per year at the time | CITES I and II |
| Tiger (*Panthera tigris*) | India, 2022; world, 2026 | 3,682 (3,167–3,925) in India ([PIB 2023](https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1943922)); about 5,711 worldwide ([PIB 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jul/doc2026728934401.pdf)) | N | +6.1% per year in India | CITES I |
| Mountain gorilla (*Gorilla beringei beringei*) | Virunga 2015–16 and Bwindi 2018 | At least 1,063 ([Gorilla Fund](https://gorillafund.org/bwindi-census/)) | N | Increasing in both areas | CITES I |

#### Small mammals and bats

| Species | Area and year | Latest estimate | Type | Trend | Policy hooks |
|---|---|---|---|---|---|
| Eurasian otter (*Lutra lutra*) | Netherlands, winter 2019/20 | About 450 ([Wageningen](https://edepot.wur.nl/645860)) | N | Growing since reintroduction in 2002 | Habitats Directive II and IV |
| Eurasian beaver (*Castor fiber*) | Eurasia, 2020 | At least about 1.5 million ([Halley et al. 2021](https://doi.org/10.1111/mam.12216)) | N | More than three times the 1998 figure | Habitats Directive II and IV |
| European hamster (*Cricetus cricetus*) | Alsace, 2025 | 557 burrows ([Prefecture 2025](https://www.prefectures-regions.gouv.fr/irecontenu/telechargement/131694/967059/file/CP-ComptageHamsters-091025.pdf)) | IDX | 1,155 burrows in 2024 | Habitats Directive IV |
| Hazel dormouse (*Muscardinus avellanarius*) | Great Britain, 2022 | Index only ([PTES 2023](https://ptes.org/press-release-hazel-dormice-have-declined-by-70-since-2000-new-report-finds/)) | IDX | −70% (2000–2022) | Habitats Directive IV |
| Garden dormouse (*Eliomys quercinus*) | Europe | No population size ([review 2026](https://link.springer.com/article/10.1007/s10344-026-02063-1)) | DIST | May have left up to half of its range in 30 years | Bern Convention III |
| European hedgehog (*Erinaceus europaeus*) | Great Britain, 2019 | Index only ([Hedgehog report 2022](https://www.britishhedgehogs.org.uk/wp-content/uploads/2022/02/SoBH-2022-Final.pdf)) | IDX | Rural −50% (1981–2019); urban stable | Bern Convention III |
| European mink (*Mustela lutreola*) | France, 2014; Spain | Fewer than 250 in France; a few hundred in Spain ([EJWR 2023](https://link.springer.com/article/10.1007/s10344-023-01657-3)) | N, weak | Not quantified | Habitats Directive II and IV |
| Common pipistrelle (*Pipistrellus pipistrellus*) | Great Britain, 2024 | Index only ([JNCC 2026](https://jncc.gov.uk/our-work/bat-monitoring-official-statistics/)) | IDX | +78.2% (1999–2024) | Habitats Directive IV |
| Lesser horseshoe bat (*Rhinolophus hipposideros*) | Great Britain, 2024 | Index only ([JNCC 2026](https://jncc.gov.uk/our-work/bat-monitoring-official-statistics/)) | IDX | +130.7% (1999–2024) | Habitats Directive II and IV |
| Greater mouse-eared bat (*Myotis myotis*) | Europe, 1,748 winter roosts | Index only, pooled with a second species ([EEA 2013](https://www.eea.europa.eu/en/analysis/publications/european-bat-population-trends-2013)) | IDX | +2% per year (1993–2011) | Habitats Directive II and IV |
| Western barbastelle (*Barbastella barbastellus*) | Europe, 973 winter roosts | Index only ([EEA 2013](https://www.eea.europa.eu/en/analysis/publications/european-bat-population-trends-2013)) | IDX | +4% per year (1993–2011) | Habitats Directive II and IV |

#### Amphibians and reptiles

| Species | Area and year | Latest estimate | Type | Trend | Policy hooks |
|---|---|---|---|---|---|
| Great crested newt (*Triturus cristatus*) | United Kingdom, 1989–2018 | 22,280 occupied 1 km cells ([JNCC Art. 17](https://hub.jncc.gov.uk/jncc-assets/Art17/S1166-UK-Habitats-Directive-Art17-2019.pdf)) | DIST | Reported as stable | Habitats Directive II and IV |
| Common toad (*Bufo bufo*) | Netherlands, 2025 | Index only ([RAVON 2025](https://www.ivn.nl/app/uploads/sites/22/2025/12/Balans-2025-los.pdf)) | IDX | About −40% (2008–2025) | Bern Convention III |
| Natterjack toad (*Epidalea calamita*) | Ireland, 2018 | 8,250 adults (6,597–25,597 across all assumptions) ([Reyne et al. 2019](https://www.npws.ie/sites/default/files/publications/pdf/IWM107.pdf)) | N | 9,914 in 2016 and 4,458 in 2017; the authors advise against relying on totals | Habitats Directive IV |
| Fire salamander (*Salamandra salamandra*) | Netherlands | Index only ([EID 2016](https://doi.org/10.3201/eid2207.160109)) | IDX | −99.9% within seven years of the arrival of the *Bsal* fungus | Bern Convention III |
| European pond turtle (*Emys orbicularis*) | One wetland near Venice | 1,009 ± 365 ([capture-recapture 2021](https://doi.org/10.1080/03949370.2020.1870567)) | N, one site | None | Habitats Directive II and IV |
| Sand lizard (*Lacerta agilis*) | Netherlands, 2025 | Index 126 (117–136), 1994 = 100 ([CBS 2026](https://www.cbs.nl/nl-nl/nieuws/2026/45/5-van-de-7-reptielensoorten-gaan-achteruit-alleen-muurhagedis-neemt-toe)) | IDX | Above 1994, but half the 2014 peak of 256 | Habitats Directive IV |

#### Insects and freshwater invertebrates

UK butterfly trends run from 1976 (large blue 1983, marsh fritillary 1981) to 2025 ([JNCC 2026](https://jncc.gov.uk/our-work/official-statistic-on-abundance-of-uk-butterflies/)). EU rates are approximate because they were read from a figure in the [Grassland Butterfly Index report](https://doi.org/10.5281/zenodo.18414228).

| Species | Area and year | Latest estimate | Type | Trend | Policy hooks |
|---|---|---|---|---|---|
| Common blue (*Polyommatus icarus*) | EU, 2024; UK, 2025 | Index only | IDX | EU about −1.6% per year; UK −28%, not significant | NRR grassland butterfly index |
| Large blue (*Phengaris arion*) | EU, 2024; UK, 2025 | Index only | IDX | EU about −4% per year; UK +1,866% after reintroduction | Habitats Directive IV; NRR index |
| Marsh fritillary (*Euphydryas aurinia*) | EU, 2024; UK, 2025 | Index only | IDX | EU uncertain; UK +2%; England −55% | Habitats Directive II; NRR index |
| Wall brown (*Lasiommata megera*) | EU, 2024; UK, 2025 | Index only | IDX | EU about −4.5% per year; UK −83% | NRR index |
| Meadow brown (*Maniola jurtina*) | EU, 2024; UK, 2025 | Index only | IDX | EU stable; UK −1% | NRR index |
| Small tortoiseshell (*Aglais urticae*) | UK, 2025 | Index only | IDX | −87% (1976–2025) | None; not in the EU index |
| Monarch butterfly (*Danaus plexippus*) | Mexico, winter 2025–26 | 2.93 ha of occupied forest ([Monarch Watch 2026](https://monarchwatch.org/blog/2026/03/17/monarch-population-status-55/)) | IDX (area) | 1.79 ha a year earlier | Outside EU law |
| Buff-tailed bumblebee (*Bombus terrestris*) | Great Britain, 2025 | About 1.8 bees per km walked, read from a plot ([BeeWalk 2026](https://www.bumblebeeconservation.org/wp-content/uploads/2026/03/BeeWalk-Annual-Report-2026-02.26.pdf)) | IDX | No clear trend (2010–2025) | NRR pollinator target |
| Moss carder bee (*Bombus muscorum*) | Great Britain, 2025 | About 0.4 bees per km walked, read from a plot ([BeeWalk 2026](https://www.bumblebeeconservation.org/wp-content/uploads/2026/03/BeeWalk-Annual-Report-2026-02.26.pdf)) | IDX, weak | Below 2010–2013 levels; not tested | NRR pollinator target |
| Marmalade hoverfly (*Episyrphus balteatus*) | Southern Britain | Up to 4 billion migrants per year, two species pooled ([Exeter 2019](https://news-archive.exeter.ac.uk/2019/june/title_720384_en.html)) | N (flux) | Fairly stable over about ten years | NRR pollinator target |
| Stag beetle (*Lucanus cervus*) | 14 European countries | No estimate yet; 148 transects ([Insects 2021](https://doi.org/10.3390/insects12090813)) | Programme | None published | Habitats Directive II |
| Yellow-winged darter (*Sympetrum flaveolum*) | Germany, 1980–2016 | Occupied cells × 0.01 ([Bowler et al. 2021](https://doi.org/10.1111/ddi.13274)) | OCC | Largest fall among German dragonflies | None |
| Freshwater pearl mussel (*Margaritifera margaritifera*) | Sweden, 1990s | About 3 million or about 8 million ([Council of Europe](https://rm.coe.int/168074690e)) | N, old | Not quantified | Habitats Directive II and V |
| Thick-shelled river mussel (*Unio crassus*) | One German state, 2007 | About 1.5 million ([Zettler and Jueg 2007](https://www.io-warnemuende.de/files/bio/ag-benthische-organismen/pdf/zettler_und_jueg-2007-unio-crassus.pdf)) | N, old | About 90% of the German population lost | Habitats Directive II and IV |
| Noble crayfish (*Astacus astacus*) | Sweden, 2025 | No population size ([SLU 2025](https://www.slu.se/en/news/2025/07/the-noble-crayfish-in-danger/)) | Share of populations | 98% of populations lost since the early 1900s | Habitats Directive V |
| White-clawed crayfish (*Austropotamobius pallipes*) | United Kingdom, 1994–2018 | 933 occupied 1 km cells ([JNCC Art. 17](https://hub.jncc.gov.uk/jncc-assets/Art17/S1092-UK-Habitats-Directive-Art17-2019.pdf)) | DIST | Decreasing | Habitats Directive II and V |

#### Invasive species and plants

| Species | Area and year | Latest estimate | Type | Trend | Policy hooks |
|---|---|---|---|---|---|
| Muskrat (*Ondatra zibethicus*) | Netherlands, 2025 | 84,438 caught ([NL Times 2026](https://nltimes.nl/2026/01/30/dutch-water-boards-capture-84438-muskrats-2025-invasive-rodents-threaten-dikes)) | BAG | More than 28% above 2024 | EU invasive species list |
| Raccoon dog (*Nyctereutes procyonoides*) | Lower Saxony, 2023/24 | 4,193 shot or found dead ([Hunting report](https://www.ml.niedersachsen.de/download/211767/Landesjagdbericht_2023_2024.pdf)) | BAG | Maximum 4,715 in 2019 | EU invasive species list |
| Asian hornet (*Vespa velutina*) | United Kingdom, to September 2025 | 72 nests ([APHA 2025](https://aphascience.blog.gov.uk/2025/09/01/tracking-technology-taking-on-the-yellow-legged-hornet/)) | Detections | 24 nests in 2024 | EU invasive species list |
| Signal crayfish (*Pacifastacus leniusculus*) | One stream in northern England | 20.5–110.4 per m² ([Chadwick et al. 2020](https://doi.org/10.1111/1365-2664.13758)) | D, one site | None; only 2.3% were large enough for standard traps | EU invasive species list |
| Lady's slipper orchid (*Cypripedium calceolus*) | United Kingdom, 2018 | At least 2 native plants ([JNCC Art. 17](https://hub.jncc.gov.uk/jncc-assets/Art17/S1902-UK-Habitats-Directive-Art17-2019.pdf)) | N | Stable (2007–2018) | Habitats Directive II |

Listing on the EU invasive species list was read from the 2016 and 2017 regulations. Whether the July 2025 update changed it was not checked (unverified).

### What the catalogue means for the Species Abundance EBV

- **Few species come close to the definition.** European cetaceans and the Mediterranean loggerhead turtle have modelled density with uncertainty. For most other species the published product is a national total, a stock biomass or an index.
- **Uncertainty is uneven.** Cetacean, fish-stock and most bird sizes have intervals. The European totals for wolf, bear, lynx and wolverine have none on the page read.
- **Reporting units hide occupancy.** UK Article 17 "population" values for great crested newt and white-clawed crayfish are counts of occupied 1 km cells, which is distribution and not abundance.
- **One species-level trend can hide opposite populations.** The black-tailed godwit is decreasing on its western European flyway and increasing on its Icelandic one. The large blue is declining in the EU and recovering in the UK.
- **Shocks outrun reporting.** Avian influenza cut great skua by 76% at surveyed UK sites, while the indicator built on data to 2020 still passes.

**Proposal:** start species-level EBV cubes where counts, effort and a spatial model already meet: harbour porpoise and common dolphin (SCANS), loggerhead turtle (open 5 km grid), and common farmland birds and grassland butterflies (site counts under a standard protocol). Store fish biomass as a separate metric with its own unit rather than converting it to numbers. For wolf, lynx and otter, publish totals per reporting unit first, with intervals, and add grids only where capture-recapture data allow.

**Gaps in this catalogue:** Birds Directive Article 12 results for 2019–2024, Mediterranean fish stocks assessed by the GFCM, Irish cetacean surveys for 2021–2023 and a new Baltic Proper porpoise estimate were not available or could not be opened.

## EBV prioritisation narrows from 21 global names to six European pilots

### GEO BON keeps six classes and 21 names

The GEO BON page lists 6 classes and 21 EBV names. It is undated (copyright 2014–2026) and names some variables inconsistently, for example "Genetic diversity" in the icon list against "Intraspecific genetic diversity" in the table ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). The portal API also lists ecosystem-services and cross-cutting classes, so its structure differs from the web page ([portal API](https://portal.geobon.org/api/v1/ebv)).

| EBV class | EBV names (current page) |
|---|---|
| Genetic composition | Intraspecific genetic diversity; Genetic differentiation; Effective population size; Inbreeding |
| Species populations | Species distributions; Species abundances |
| Species traits | Morphology; Physiology; Phenology; Movement; Reproduction |
| Community composition | Community abundance; Taxonomic/phylogenetic diversity; Trait diversity; Interaction diversity |
| Ecosystem functioning | Primary productivity; Ecosystem phenology; Ecosystem disturbances |
| Ecosystem structure | Live cover fraction; Ecosystem distribution; Ecosystem Vertical Profile |

No GEO BON change log was found. **Inference (unverified):** compared with the 2013 list, the ecosystem EBVs have been consolidated into generic names such as "Ecosystem distribution" and "Live cover fraction", replacing names such as "Habitat structure" and "Ecosystem extent and fragmentation". For EBVCube metadata, use the names in the ebvcube allowed list rather than the web page.

### EuropaBON specified 70 EBVs, then 84

EuropaBON reached its list through an 18-month process ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530)). A May 2021 stakeholder workshop with 362 participants and a rapid survey produced 75 candidate EBVs. Internal reviews covered 243 candidate variables and narrowed them to 46. An expert workshop on 29 April 2022 expanded the list to more than 90, and a third review cut it to 72. On 7 October 2022 the Commission's Knowledge Centre for Biodiversity ad hoc group, including DG ENV, DG MARE, DG AGRI, the EEA and GBIF, rated policy relevance and feasibility. Fact sheets written from June to December 2022 then produced **"70 unique, feasible, policy-relevant and sufficiently specified EBVs"**: 32 terrestrial, 20 freshwater and 18 marine. Of these, 37 are species-focused and 33 ecosystem-focused; 46% are to be modelled at 10 km² or finer; and birds are the most represented taxon (n=9).

Later outputs give **84 EBVs**. These are the EuropaBON GitHub master list (last edited 30 April 2024), Santana et al. (2025) and the 2026 roadmap ([EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki); [Santana et al. 2025](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf)). **Inference:** the most plausible explanation is that the post-D4.1 public review and specification work grew the list from 70 to 84. No source states the reason, and D4.1's own row numbers run to 73.

The D4.1 rows most relevant to BMD are listed below ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530)).

| D4.1 row | EuropaBON EBV | Spatial resolution | Temporal resolution | Policy tag |
|---|---|---|---|---|
| 26 | Species distributions of marine mammals (presence/absence or occurrence probability) | 10×10 to 50×50 km | Every 3 or 6 years | MSFD D1 |
| 28 | Species distributions of benthic marine invertebrates | 10×10 to 50×50 km | Seasonal to annual | MSFD D6 and D1 |
| 34 | Ecosystem distribution of marine seagrass habitats | 10×10 m to 300×300 m | Every 3 or 6 years | MSFD D1 and D6 |
| 12 | Ecological Quality Ratio of freshwater benthic invertebrates | River catchments | Every 2–3 years | WFD |
| 16 | Ecosystem distribution of freshwater EUNIS habitats | 100 m to 1 km | Annual | WFD, Habitats Directive |
| 67 | Connectivity of EUNIS habitats (terrestrial) | Connectivity indices | Annual | Biodiversity Strategy |

The 84-EBV list also includes "Community abundance of functional groups of soft bottom benthic macroinvertebrate communities", "River Connectivity – Free river flow" and "Phenology of migration of highly migratory marine mammals" ([EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki)). A related user-needs paper drew on more than 300 stakeholders and recommended a European coordinating centre ([Moersberger et al. 2024](https://doi.org/10.1111/conl.13038)).

### The 2025 gap paper and the 2026 bottleneck paper

Santana et al. (2025) assessed **48 of the 84 EBVs** that need in-situ, field-based data, across 47 countries ([Santana et al. 2025](https://doi.org/10.1111/conl.13134)). Their six gap types are:

- G1 integration (who?)
- G2 sampling protocols (how?)
- G3 entity (what?)
- G4 spatial sampling (where?)
- G5 temporal sampling (when?), with a baseline before 2012, sampling ongoing in 2021, time series of two years or more, and frequency at or above the EBV's required resolution
- G6 accessibility

They scored the gaps with ten criteria adapted from Kissling et al. (2018), using a one-out-all-out rule. Data for **11 of the 48 EBVs** had no transnational integration. For **79%**, integration covered fewer than 70% of countries. The largest gaps were in spatial and temporal sampling design. Marine data are integrated mostly at regional-sea level. Data were most complete for birds, butterflies and EBVs fed by WFD monitoring ([Santana et al. 2025](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf)). The paper itself is inconsistent on the number of coastal countries (32 in the text, 22 in a figure caption).

A late-2026 follow-up by Morán-Ordóñez et al. evaluated 17 coordinated European monitoring programmes against the 84 EBVs ([JRC147547](https://publications.jrc.ec.europa.eu/repository/handle/JRC147547)). It found four bottlenecks:

- misalignment between monitoring outputs and EBV definitions
- insufficient taxonomic, spatial and temporal coverage
- limited open access
- incomplete workflow automation

It notes that fragmented monitoring and inconsistent protocols constrain marine EBVs.

### The 2026 roadmap and the EBOCC Preparatory Action

Kissling et al. (2026) propose an EBOCC to coordinate workflows, harmonise methods and align monitoring with the Biodiversity Strategy 2030, the Nature Restoration Regulation (NRR), the Birds, Habitats, Water Framework and Marine Strategy Framework Directives, and the GBF ([UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)). Sources disagree on the publication date: Knowledge4Policy gives 24 February 2026 and a JRC record 6 May 2026 ([Knowledge4Policy](https://knowledge4policy.ec.europa.eu/node/84746_ga); [JRC143533](https://publications.jrc.ec.europa.eu/repository/handle/JRC143533)). The **EBOCC Preparatory Action** (contract EC-ENV/2025/OP/0021) runs from 1 January 2026 to 31 December 2028. It is operationalising "a limited set of terrestrial, freshwater and marine EBVs proposed in EuropaBON": **terrestrial habitats, freshwater benthic invertebrates, freshwater habitats, seagrass habitats, marine mammals and pollinators** ([INBO](https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo)). adelphi leads the consortium, which includes the Environment Agency Austria, OFB, SYKE and INBO. It also builds capacity for NRR Article 10 pollinator monitoring (EU-PoMS) and aims to reduce Member States' reporting burden ([Umweltbundesamt](https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center)). The budget and milestones were not found.

### BMD priorities match the EBOCC pilot set but lack a public source

BMD is Horizon Europe grant 101181294 (1 March 2025 to 28 February 2029; EU contribution €7.27 million; coordinator Naturalis). It builds a single access point, multi-dimensional data cubes and realm-specific Virtual Research Environments, but its CORDIS record does not mention EBVs ([CORDIS](https://cordis.europa.eu/project/id/101181294)). The VREs build on eLTER for the terrestrial and freshwater realms and on LifeWatch ERIC for the marine realm ([LifeWatch ERIC](https://www.lifewatch.eu/?p=39485)). **No public BMD document naming its five priority EBVs was found**, so the list given for this study is unverified externally. Each priority does match a EuropaBON EBV name ([EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki)):

- connectivity of terrestrial habitat types: "Connectivity of terrestrial ecosystem habitat types"
- seagrass distribution: "Ecosystem distribution of marine seagrass habitats"
- benthic invertebrate community composition: the soft-bottom macroinvertebrate community-abundance EBV and the freshwater EQR EBV
- freshwater habitat distribution: "Ecosystem distribution of freshwater EUNIS habitats"
- marine mammal species abundance: only "Species distributions of marine mammals" exists in EuropaBON

**Inference:** the BMD and EBOCC sets overlap almost one-to-one, which suggests both draw on the same EuropaBON prioritisation and Commission needs. BMD outputs could therefore feed the EBOCC pilot directly. Both sets favour EBVs that report against legal obligations (Habitats Directive Art. 17, WFD Ecological Quality Ratios, MSFD D1 and D6, NRR Articles 5 and 10) over the full list of 84.

### Policy links run through GBF indicators and EU reporting

The GBF monitoring framework was adopted in decision 15/5 (December 2022) and technically updated by **decision 16/31**, adopted on 27 February 2025 and reissued on 3 June 2025 ([CBD/COP/DEC/16/31](https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf)). Its headline indicators include A.1 Red List of Ecosystems, A.2 Extent of natural ecosystems, A.3 Red List Index, A.4 Proportion of populations with effective population size above 500, 2.1 Area under restoration, 3.1 protected-area and OECM coverage, 5.1 fish stocks within sustainable levels, 6.1 invasive species establishment and 21.1 biodiversity information. Goal A component indicators include A.CT.3 **Species Habitat Index**, A.CT.4 Biodiversity Habitat Index, A.CT.6 Protected Connected Index, A.CT.7 Protected Area Representativeness and Connectedness Indices, A.CT.10 **Living Planet Index** and A.CT.11 **Wild Bird Index**. Complementary indicators include A.CY.14 seafloor physical damage, A.CY.15 River Fragmentation Index, A.CY.16 Mean species abundance and A.CY.17 changes in plankton biomass and abundance. A secondary slide deck reports 28 headline, 54 component, 16 binary and 120 complementary indicators **(unverified against the decision text)** ([SEEA deck](https://seea.un.org/sites/seea.un.org/files/seea_-_cop-16_outcomes_-_250625_rev.pdf)). GEO BON's submission to the CBD states that its proposed indicators "were developed based on the EBV framework". It describes the SHI as measuring "changes in the estimated connectivity, size, and quality of species habitats", built from Species populations EBVs ([GEO BON CBD submission](https://www.cbd.int/doc/c/815b/9afa/941a22fc6c8760acbf3ab6a3/geobon-headline-indicators-en.pdf)).

On the EU side, the NRR (Regulation (EU) 2024/1991) is in force, and draft national restoration plans are due by **1 September 2026** under Implementing Regulation (EU) 2025/912 ([EUR-Lex 2024/1991](https://eur-lex.europa.eu/eli/reg/2024/1991/oj); [EUR-Lex 2025/912](https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng)). Member States delivered Habitats Directive Art. 17 reports for 2019–2024 by 31 July 2025, and the EEA plans its next State of Nature report for 2027 **(date from search snippets)** ([Eionet CDR](https://cdr.eionet.europa.eu/help/habitats_art17); [EEA BISE](https://biodiversity.europa.eu/europes-biodiversity/state-of-nature)). EuropaBON ties its marine EBVs to MSFD descriptors D1 and D6 and its freshwater community EBVs to WFD Ecological Quality Ratios ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530)). The following article-level details are **(unverified)** because the EUR-Lex pages returned no text:

- NRR Article 5 restoration targets for marine habitats including seagrass (30% by 2030, 60% by 2040, 90% by 2050)
- NRR Article 11 agricultural indicators, including the grassland butterfly index and the common farmland bird index
- MSFD Decision (EU) 2017/848 criterion D1C2 "population abundance"

**Inference:** the following mapping combines D4.1 policy tags, decision 16/31 and the GEO BON submission. Apart from the D4.1 MSFD and WFD tags, it is not a published table.

| BMD / EuropaBON EBV (GEO BON class) | EU policy hook | GBF indicator |
|---|---|---|
| Connectivity of terrestrial habitat types (Ecosystem structure) | Biodiversity Strategy 2030 ecological corridors; NRR Art. 4 (unverified) | A.CT.3 SHI connectivity component; A.CT.6 Protected Connected Index; A.CT.7 PARC; Target 3 |
| Ecosystem distribution of seagrass (Ecosystem structure) | NRR Art. 5 (unverified); MSFD D1 and D6; Habitats Directive Annex I habitats | A.2 Extent of natural ecosystems; A.1 Red List of Ecosystems; 2.1 Area under restoration |
| Benthic invertebrate community composition (Community composition) | MSFD D6 and D1; WFD benthic invertebrate EQR | A.1 and A.2 (condition); A.CY.14 seafloor damage |
| Ecosystem distribution of freshwater EUNIS habitats (Ecosystem structure) | WFD; Habitats Directive Annex I; NRR Art. 4 (unverified) | A.2; A.1; A.CY.15 River Fragmentation Index |
| Marine mammal species abundance (Species populations) | MSFD D1 (D1C2 population abundance, unverified); Habitats Directive Art. 17 population size; OSPAR M-3 | A.3 Red List Index; A.CT.10 Living Planet Index; 5.CY.5 cetacean catch |

## GCOS ECVs: 55 variables with numeric targets, under rationalisation until 2028

### The list and its review cycle

GCOS recognises **55 ECVs**: 16 atmosphere, 20 land and 19 ocean ([GCOS ECVs](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables)). GCOS is co-sponsored by WMO, IOC-UNESCO, UNEP and ISC. It was established in 1992 for the UNFCCC systematic-observation agenda and is guided by three panels (AOPC, OOPC, TOPC) ([van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf)).

| Domain | Group | ECVs |
|---|---|---|
| Atmosphere | Surface | Precipitation; Surface Pressure; Surface Radiation Budget; Surface Temperature; Surface Water Vapour; Surface Wind Speed and Direction |
| Atmosphere | Upper-air | Earth Radiation Budget; Lightning; Upper-air Temperature; Upper-air Water Vapour; Upper-air Wind Speed and Direction |
| Atmosphere | Composition | Aerosols; Carbon Dioxide, Methane and other Greenhouse Gases; Clouds; Ozone; Precursors for Aerosols and Ozone |
| Land | Hydrosphere | Groundwater; Lakes; River Discharge; Terrestrial Water Storage; Evaporation from Land; Soil Moisture |
| Land | Cryosphere | Glaciers; Ice Sheets and Ice Shelves; Permafrost; Snow |
| Land | Biosphere | Above-ground Biomass; Albedo; Fire; FAPAR; Land Cover; Land Surface Temperature; Leaf Area Index; Soil Carbon |
| Land | Anthroposphere | Anthropogenic Greenhouse Gas Emissions; Anthropogenic Water Use |
| Ocean | Physics | Ocean Surface Heat Flux; Sea Ice; Sea Level; Sea State; Surface Currents; Sea Surface Salinity; Surface Stress; Sea Surface Temperature; Subsurface Currents; Subsurface Salinity; Subsurface Temperature |
| Ocean | Biogeochemistry | Inorganic Carbon; Nitrous Oxide; Nutrients; Ocean Colour; Oxygen; Transient Tracers |
| Ocean | Biology and ecosystems | Marine Habitats; Plankton |

The authoritative list and requirements are still GCOS-244 (Implementation Plan) and GCOS-245 (ECV Requirements), both from 2022. GCOS-245 calls the habitat ECV "Marine Habitat Properties" ([GCOS Marine Habitats](https://gcos.wmo.int/node/24907)). A task team on **ECV rationalisation** circulated list v2.0 for public review in Q2–Q3 2025 and evaluated the feedback in Q4 2025. The list "will take effect only when the new GCOS Implementation Plan is published in 2028" ([GCOS ECV Rationalization](https://gcos.wmo.int/node/24967)). GCOS slides from June 2026 describe the change as going from **55 ECVs and 177 products to 41 ECVs and 174 quantities**: 22 unchanged, 19 new by regrouping, 2 removed, plus cross-domain ECVs ([van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf)). Which biological ECVs survive or are regrouped could not be retrieved. A **2027 Status Report** with a High-Priority Action Plan is in preparation, and its draft was open for review until 27 November 2026 **(from a search summary)** ([UNFCCC EID 2026 slides](https://unfccc.int/sites/default/files/resource/GCOS_GOOS_EID%202026.pdf)). Martín Míguez et al. (2026) state that GCOS-245 was updated in 2025, and a Steering Committee decision titled "update GCOS-245" exists; the changed values were not checked ([GCOS SC-31 decision](https://gcos.wmo.int/sites/default/files/dec_7.9.1_sc-31_update-gcos245.pdf)).

### Requirements are numeric, technology-free and tiered

Each ECV is split into **products**, and each product has requirements at three levels ([GCOS Marine Habitats](https://gcos.wmo.int/node/24907)):

- **Goal**: "an ideal requirement above which further improvements are not necessary"
- **Breakthrough**: an intermediate level that "would result in a significant improvement for the targeted application"
- **Threshold**: "the minimum requirement to be met to ensure that data are useful"

The levels cover horizontal and vertical resolution, temporal resolution, timeliness, measurement uncertainty at 2σ, and stability per decade. The requirements are technology-free ([GCOS-245 copy](https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf), via search snippets). WMO OSCAR/Requirements makes them machine-queryable, although some GCOS uncertainty values "do not correspond to OSCAR units" and were left blank ([OSCAR requirement 1066](https://space.oscar.wmo.int/requirements/view/1066)). Critics note that GCOS does not separate random from systematic uncertainty, and that some 2022 requirements cannot be met with existing sensors ([Buchwitz, ESA CCI](https://www.climate.esa.int/documents/1938/Buchwitz_GCOS-Atmos-breakout_v3.pdf)). ECV selection rests on relevance, feasibility and cost-effectiveness ([Bojinski et al. 2014](https://doi.org/10.1175/BAMS-D-13-00047.1), content from background knowledge, unverified).

### Biodiversity-relevant ECVs and example requirements

The most biodiversity-relevant ECVs fall into three groups:

- the land biosphere: Land Cover, LAI, FAPAR, Above-ground Biomass, Fire, Albedo, Land Surface Temperature, Soil Carbon
- land hydrology and the cryosphere
- the ocean: SST, Ocean Colour, Oxygen, Nutrients, Sea Ice, and the two biological ECVs, **Plankton** and **Marine Habitats**

The values below come from extracts of GCOS web pages rather than the GCOS-245 PDF, so verify them before quoting.

| ECV product | Goal / Breakthrough / Threshold | Source |
|---|---|---|
| Above-ground Biomass | Resolution 10 m / 100 m / 1 km; uncertainty 10% / 20% / 30%; stability 5% / 10% / 20% per decade | [GCOS AGB](https://gcos.wmo.int/node/24876); goal confirmed by [CEOS LPV](https://lpvs.gsfc.nasa.gov/AGB/AGB_Collab.html) |
| Land Cover maps | Resolution 100–300 m / 300 m–1 km / over 1 km; high-resolution product under 10 m / 10–30 m / 30–100 m; accuracy 5% / 15% / 25% | [GCOS Land Cover](https://gcos.wmo.int/node/24881) |
| Ocean Colour chlorophyll-a | 4 km; 1 day (goal) to 7 days (threshold); uncertainty 30%; stability 3% per decade | [GCOS Ocean Colour](https://gcos.wmo.int/node/24904); [OSCAR 1066](https://space.oscar.wmo.int/requirements/view/1066) |
| Marine Habitats (mangrove, seagrass, macroalgal canopy, hard coral) | Mangrove 30 m goal, 50 m threshold; seagrass 30 m goal, 250 m threshold; coral 1 year goal, 5–10 years threshold; uncertainty goal 10% for extent and cover; values not clearly assigned to products | [GCOS Marine Habitats](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables/marine-habitats) |

The 2022 values changed substantially from 2016: the goal resolution for above-ground biomass went from 500 m–1 km to 10 m ([GCOS AGB](https://gcos.wmo.int/node/24876)). **Inference:** for species-abundance work, ECVs are mostly **covariates and drivers**, such as SST, chlorophyll, oxygen, land cover and fire. Plankton and Marine Habitats are the exceptions: they are biological state variables that overlap the EBV classes Species populations and Ecosystem structure.

### Inventories and the space architecture

The joint CEOS/CGMS Working Group on Climate maintains the **ECV Inventory**. Its first verified version dates from 2017, there have been six versions, and the CDR Inventory is built from v6.0 ([CEOS](https://ceos.org/?p=26431)). Search snippets report that it became the CDR Inventory in December 2025 with rolling updates, and that it grew from 917 climate data records at launch to 1,304 in 2025 ([Space Agency Response v1.2](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/Space_Agency_Response_GCOS-IP_2024_v1.2_May2026.pdf)). The 2024 gap analysis found data records for 35 of 37 space-accessible ECVs. A 2026 CEOS/CGMS/GEO submission reports 40 of 42, with a different denominator ([WGClimate gap analysis](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_ECV-Inventory_Gap_Analysis_Report_V1.0.pdf); [CEOS/CGMS/GEO EID 2026](https://unfccc.int/sites/default/files/resource/CEOS_CGMS_GEO_EID%202026.pdf)). The Coordinated Action Plan 2024 responds to GCOS-244 ([WGClimate CAP 2024](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_CoordinatedActionPlan_2024_v2.pdf)). The underlying *Architecture for Climate Monitoring from Space* (Dowell et al. 2013) defines a chain from sensing through fundamental and ECV climate data records to applications **(background knowledge, unverified)**.

### Copernicus and ESA CCI deliver the ECV products

ESA's Climate Change Initiative offers more than 100 datasets for roughly 27–28 ECVs (sources differ). Access is through OpenSearch and THREDDS, and the next programme phase (2026–2029) focuses on consistency between ECV records ([ESA CCI](https://climate.esa.int/en/data/); [EGU26-18690](https://meetingorganizer.copernicus.org/EGU26/EGU26-18690.html)). The Copernicus Climate Data Store (C3S) moved to new infrastructure on 26 September 2024, which invalidated old credentials ([ECMWF forum](https://forum.ecmwf.int/t/decommissioning-of-cds-and-ads-on-september-26-2024-final/4877)). cdsapi 0.7.7 followed on 30 September 2025 ([CEMS news](https://global-flood.emergency.copernicus.eu/news/219-new-cdsapi-v077-and-advanced-api-packages-for-ewds-users/)). The Copernicus Marine Service (CMEMS) Toolbox reached version 2.0.0 on 8 January 2025, built on xarray and dask ([Toolbox v2 guide](https://toolbox-docs.marine.copernicus.eu/en/v2.0.0/migration-guide/v2.html)). CMEMS ocean-colour and biogeochemistry products and the Copernicus Land Monitoring Service supply most European ECV covariates. Their resolutions and licences in the Datasets section are from background knowledge **(unverified)**.

## GOOS EOVs: 36 variables and freshly reissued BioEco specification sheets

### The list by panel

GOOS lists **36 EOVs**: 13 physics, 8 biogeochemistry, 12 biology and ecosystems (BioEco) and 3 cross-disciplinary ([GOOS EOVs](https://goosocean.org/what-we-do/framework/essential-ocean-variables/); [Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). EOVs are selected for impact (climate, operational services, ocean health) and feasibility, and GOOS notes that "most EOVs are also Essential Climate Variables".

| Panel | EOVs | Pilot EOVs |
|---|---|---|
| Physics (13) | Sea state; Ocean surface stress; Sea ice; Sea surface height; Sea surface temperature; Subsurface temperature; Surface currents; Subsurface currents; Sea surface salinity; Subsurface salinity; Ocean surface heat flux; Ocean bottom pressure; Turbulent diapycnal fluxes | Turbulent diapycnal fluxes |
| Biogeochemistry (8) | Oxygen; Nutrients; Inorganic carbon; Transient tracers; Particulate matter; Nitrous oxide; Stable carbon isotopes; Dissolved organic carbon | None |
| Biology and ecosystems (12) | Phytoplankton biomass and diversity; Zooplankton biomass and diversity; Fish abundance and distribution; Sea turtles abundance and distribution; Seabirds abundance and distribution; Marine mammal abundance and distribution; Coral cover and composition; Seagrass cover and composition; Macroalgal canopy cover and composition; Mangrove cover and composition; Microbe biomass and diversity; Benthic invertebrate abundance and distribution | Microbes; Benthic invertebrates |
| Cross-disciplinary (3) | Ocean sound; Ocean colour; Marine debris | Marine debris |

Ocean bottom pressure was accepted as mature in 2022 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). Benthic invertebrates and microbes were first identified as emerging EOVs in 2018 ([Miloslavich et al. 2018](https://pubmed.ncbi.nlm.nih.gov/29623683/)). The NERC Vocabulary Server collection EXV gives identifiers to each BioEco EOV, for example EXV062 for marine mammals and EXV068 for benthic invertebrates, but appears to lag the GOOS list ([NVS EXV](https://vocab.nerc.ac.uk/collection/EXV/current/)).

### Specification sheets moved to a GOOS–GCOS template in 2026

The new template is aligned with GOOS and GCOS needs ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). It covers:

- the phenomena supported
- sub-variables (core measurements), supporting variables (context) and derived products
- observational requirements and data-quality metrics
- observing networks, technologies and best practices
- data flows and products

The 2026 sheets also state each EOV's contributions to the CBD, the SDGs and EBVs, and how it integrates with ECVs and EBVs ([marine mammal draft v2.1](https://oceanexpert.org/downloadFile/63397)). GOOS consulted on the draft BioEco sheets until 10 August 2025, and the EU BioEcoOcean project helped update all 12 ([CORDIS BioEcoOcean](https://cordis.europa.eu/project/id/101136748/reporting), via search snippet).

| BioEco EOV sheet | Document | Published |
|---|---|---|
| Microbe biomass and diversity | GOOS-318 | 8 Oct 2026 |
| Seabirds | GOOS-319 | 8 Oct 2026 |
| Seagrass | GOOS-322 | 14 Oct 2026 |
| Mangrove | GOOS-323 | 8 Oct 2026 |
| Coral | GOOS-325 | 13 Oct 2026 |
| Sea turtles | GOOS-328 | 10 Nov 2026 |
| Macroalgal canopy | GOOS-329 | 11 Nov 2026 |
| Ocean sound | GOOS-330 | 8 Dec 2026 |
| Phytoplankton | GOOS-331 | 23 Nov 2026 |
| Benthic invertebrates | GOOS-332 | 8 Dec 2026 |
| Zooplankton | GOOS-333 | 16 Dec 2026 |
| Fish | GOOS-334 | 21 Dec 2026 |
| Marine mammals | Document 36266, draft v2.1 | Draft, last updated 29 Sep 2026 |

Source: [OceanExpert doclist 168](https://oceanexpert.org/doclist/168); [document 36266](https://oceanexpert.org/document/36266). By contrast, the biogeochemistry sheets are still v2.0 from August 2017 and the physics sheets are "v5.2 release – Draft".

### Readiness: concept, pilot, mature

Martín Míguez et al. (2026) define three readiness levels ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)):

- **Concept**: ideas are articulated, studied and peer reviewed.
- **Pilot**: system elements are tested and prepared for scale-up.
- **Mature**: elements are a sustained part of the global system.

The underlying Framework for Ocean Observing (2012) uses nine levels grouped as concept (1–3), pilot (4–6) and mature (7–9). It assesses readiness separately for requirements, observations, and data and information **(summarised from a search snippet of the FOO document)** ([FOO 2012](https://www.jodc.go.jp/jodcweb/info/ioc_doc/INF/211260e.pdf)). BioEcoOcean uses a technology-readiness vocabulary instead, aiming to move BioEco EOVs from concept (TRL 1–3) towards pilot and mature (TRL 5–7). A 2016 panel document rated zooplankton and coral reef variables as the most ready for global implementation ([GOOS BioEco 2016](https://www.cbd.int/doc/meetings/mar/mcbom-2016-01/information/mcbom-2016-01-inf-05-en.pdf)). Adopting an EOV takes four steps: a proposal, panel review, public review, and a decision by the GOOS Steering Committee (process approved in 2024). The 2026 review recommends reassessing EOVs every five years in step with GCOS ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). The 2026 marine mammal sheet does not state a readiness level, and per-EOV readiness scores in the new sheets were not found.

### The marine mammal sheet shows how abundance requirements are tiered

The draft marine mammal sheet defines the EOV as the "population size and spatial distribution of marine mammals … assessed at species level" ([draft v2.1](https://oceanexpert.org/downloadFile/63397)). Its sub-variables are presence/absence, **count data with effort**, and repeated individual presence (tracking or resights). Its derived products include population size and trends, density, habitat maps and mass-mortality events. The phenomenon to detect is a **decline of 50% or more over three generations**.

| Tier | Spatial sampling | Frequency (presence/absence) | Frequency (counts with effort) | Data delivery |
|---|---|---|---|---|
| Ideal | Multiple areas across the whole population range | Seasonal | Seasonal | Within a year (tracking: near real time) |
| Desirable | Two or more areas | Annual | Annual | Within a year |
| Minimum | One area | Every 5 years | Every 3 years | Within a year |

Recommended methods are line-transect and distance sampling, photo-ID mark-recapture, passive acoustics, biotelemetry, genetics and eDNA, drones and citizen observations. Mandatory metadata include survey method and effort, sampling units, targeted taxa and weather for visual surveys ([draft v2.1](https://oceanexpert.org/downloadFile/63397)). The requirement values in the fish, seabird, turtle, zooplankton and benthic invertebrate sheets were not read.

### OBIS is the data backbone

The 2026 sheets state that BioEco EOV data must reach **OBIS**, either directly or through GBIF or EMODnet, to count within GOOS. Monitoring programmes become discoverable through the **GOOS BioEco Portal**, populated via the EOV Metadata Application ([draft v2.1](https://oceanexpert.org/downloadFile/63397)). The data-management guide allows CC0, CC BY and CC BY-NC licences and notes that EMODnet Biology flows to OBIS via EurOBIS ([EOV data management](https://iobis.github.io/eov-data-management/)). Measurements use the Darwin Core extended MeasurementOrFact table with NERC vocabulary identifiers ([OBIS manual](https://manual.obis.org/format_emof.html)). The BioEco panel and OBIS have worked with GEO BON's marine network MBON since a 2016 agreement "to define the EOV/EBV connection" ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). The GOOS 2025 Status Report describes the observing system as "subcritical" **(via search snippet)** ([WMO](https://wmo.int/media/news/global-ocean-observing-system-2025-status-report-released)). No public BioEco Portal API was confirmed.

## Cross-walk: shared observations, mismatched units

### Five zones of overlap and one large hole

The three frameworks overlap in five places. These are ocean colour and phytoplankton, the four coastal biogenic habitats, plankton, terrestrial vegetation structure and function, and marine animal abundance. The overlap is many-to-many. The GCOS Marine Habitats ECV combines four BioEco EOVs and the Plankton ECV combines two ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). EOVs bundle whole taxon groups such as "fish", while EBVs are defined per species or per ecosystem type. Skidmore et al. (2021) ranked the Ecosystem structure and Ecosystem functioning EBV classes as the most relevant, feasible, accurate and mature for observation from space, and these are fed directly by land ECV products ([Skidmore et al. 2021](https://doi.org/10.1038/s41559-021-01451-x)). Muller-Karger et al. (2018) argue that EOVs and EBVs should be "alternative uses of a common set of scientific measurements" ([USGS record](https://www.usgs.gov/publications/advancing-marine-biological-observations-and-data-requirements-complementary-essential)). Their own mapping table could not be read.

The table records cited mappings from Martín Míguez et al. (2026) as [MM26]; all other cells are inferred.

| Theme | GEO BON EBV (class → name) | GCOS ECV | GOOS EOV (status) | Nature of the overlap |
|---|---|---|---|---|
| Marine mammal, seabird and turtle abundance | Species populations → Species abundances, Species distributions; Species traits → Movement | None | Marine mammal, seabird, sea turtle abundance and distribution (BioEco) | The EOV bundles a taxon group and the EBV is per species; telemetry serves both the EOV and the movement EBV |
| Fish abundance | Species populations → Species abundances, Species distributions | None | Fish abundance and distribution (BioEco; sheet GOOS-334) | Same as above; stock assessments add biomass |
| Benthic invertebrates | Species populations; Community composition → Community abundance | None | Benthic invertebrate abundance and distribution (BioEco, pilot) | The EOV is still pilot; EuropaBON adds the WFD EQR for freshwater |
| Zooplankton | Community composition; Species populations → Species abundances | Plankton (zooplankton part) [MM26] | Zooplankton biomass and diversity (BioEco) | The same CPR and net time series serve all three |
| Phytoplankton and productivity | Ecosystem functioning → Primary productivity, Ecosystem phenology; Community composition | Ocean Colour; Plankton [MM26] | Ocean colour (cross-disciplinary); Phytoplankton biomass and diversity [MM26] | Same satellite chain; the ECV and EOV measure chlorophyll, the EBV derives rates, diversity and bloom timing |
| Coastal biogenic habitats (seagrass, mangrove, macroalgae, coral) | Ecosystem structure → Ecosystem distribution, Live cover fraction | Marine Habitats [MM26] | Four separate cover-and-composition EOVs [MM26] | One ECV covers four EOVs; EBVs split extent from cover |
| Land cover and ecosystem types | Ecosystem structure → Ecosystem distribution | Land Cover | None | ECV classes are physiognomic; EBVs need ecological typologies such as EUNIS or IUCN GET |
| Canopy structure and function | Ecosystem structure → Ecosystem Vertical Profile, Live cover fraction; Ecosystem functioning → Primary productivity | LAI; FAPAR; Above-ground Biomass; Albedo; Land Surface Temperature | None | ECV products are direct inputs to remote-sensing EBVs |
| Disturbance | Ecosystem functioning → Ecosystem disturbances | Fire | Marine debris and ocean sound (pressure-type EOVs) | The ECV covers fire only; the EBV covers all disturbance types |
| Habitat connectivity | Ecosystem structure (EuropaBON connectivity EBVs) | None | None | No EV framework defines connectivity globally; GBF uses ProtConn-type indicators |
| Microbes | Community composition; Genetic composition | None | Microbe biomass and diversity (BioEco, pilot) | Only EBVs have a genetic class |
| Freshwater | Ecosystem structure → Ecosystem distribution (freshwater habitats) | Lakes; River Discharge; Groundwater | None | Hydrological ECVs are drivers, not biodiversity state |
| Genetics, traits, interactions | Genetic composition; Species traits; Interaction diversity | None | None | EBV only |

**Inference:** because the units differ in grain, a cross-walk should map **measured sub-variables**, such as seagrass percent cover or per-species counts with effort, rather than named variables. For species abundance, the operative pair is EOV and EBV, and GCOS requirements do not apply.

### Governance differs more than content

| Aspect | GCOS ECVs | GOOS EOVs | GEO BON EBVs |
|---|---|---|---|
| Sponsor | WMO, IOC-UNESCO, UNEP, ISC; serves the UNFCCC | IOC-UNESCO GOOS, three expert panels | GEO BON working groups; serves the CBD and IPBES |
| Selection criteria | Relevance, feasibility, cost-effectiveness | Impact and feasibility | Policy relevance and feasibility (EuropaBON adds "sufficient specification") |
| Adoption process | Status Report, then Implementation Plan, then Requirements, on a cycle of about five years | Proposal, panel review, public review, Steering Committee decision (2024 process) | No formal procedure found |
| Unit of specification | ECV product (to become "quantity" after 2028) | EOV with sub-variables and derived products | EBV dataset (cube per entity, metric and scenario) |
| State in December 2026 | 55 ECVs; rationalisation to 41 pending for 2028 | 36 EOVs; BioEco sheets reissued in 2026 | 6 classes, 21 names; 60 portal datasets |

Sources: [van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf); [GOOS EOVs](https://goosocean.org/what-we-do/framework/essential-ocean-variables/); [Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002); [GEO BON](https://geobon.org/ebvs/what-are-ebvs/).

**Inference:** a one-to-one mapping hides a mismatch in kind. On one side are requirement-bearing variables, negotiated intergovernmentally. On the other are conceptual classes that become concrete only through specific datasets and workflows. Late 2026 is a transition period for both GCOS and GOOS, so any cross-walk table should carry a version date.

### Alignment efforts and the essential-variable chain for policy

Three alignment threads exist. In the ocean, MBON, GOOS and OBIS coordinate EOVs and EBVs, and GOOS and GCOS now share a specification template ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). Across domains, Reyers et al. (2017) proposed Essential SDG Variables to counter the "proliferation of targets and indicators" ([Reyers et al. 2017](https://doi.org/10.1016/j.cosust.2017.05.003)). The ERA-PLANET GEOEssential project (2017–2020 or 2021; sources conflict) produced papers placing essential variables between observations and policy indicators ([Masó et al. 2020](https://doi.org/10.1080/17538947.2019.1576787); [Lehmann et al. 2020](https://doi.org/10.1080/17538947.2019.1636490); [Giuliani et al. 2020](https://doi.org/10.3390/data5040100); [MfN](https://museumfuernaturkunde.berlin/en/science/geoessential)). For biodiversity, Gonzalez et al. (2023) propose a **Global Biodiversity Observing System (GBiOS)** that would support IPBES as the Global Observing System supports the IPCC ([Gonzalez et al. 2023](https://doi.org/10.1038/s41559-023-02171-0)). The notes found no joint GCOS–GOOS–GEO BON statement or formal three-way cross-walk.

**Inference:** the common policy chain runs from observations to an essential variable, then to an indicator, then to a target. ECVs feed the WMO Global Climate Indicators and the UNFCCC Global Stocktake; five of the seven Global Climate Indicators rest on EOVs ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). EOVs feed SDG 14 reporting, and EBVs feed GBF indicators such as the SHI. Until GBiOS or the EBOCC exists, EBVs lack an intergovernmental sponsor equivalent to WMO or IOC, and that explains much of their weaker requirement specification.

## Monitoring gaps, requirements and accuracy

### Three ways of stating what "good enough" means

The frameworks state requirements and uncertainty in fundamentally different ways. GCOS sets a **prospective target**: the uncertainty an observing system must achieve. GOOS sets **semi-quantitative observing requirements** (ideal, desirable, minimum) with data-quality metrics and best practices. GEO BON gives a **retrospective description** of the uncertainty that a dataset and model actually have. EuropaBON sits between GOOS and GEO BON: its fact sheets set required grain, revisit and taxonomic scope per EBV, and Santana et al. (2025) scored the gaps against them.

| Dimension | GCOS ECV | GOOS EOV (BioEco) | GEO BON EBV | EuropaBON EBV |
|---|---|---|---|---|
| Requirement form | Goal, Breakthrough, Threshold per product ([GCOS](https://gcos.wmo.int/node/24907)) | Ideal, desirable, minimum per sub-variable and phenomenon ([draft v2.1](https://oceanexpert.org/downloadFile/63397)) | No global numbers; extent and grain chosen by "available evidence and acceptable levels of uncertainty" ([Jetz et al. 2019](https://doi.org/10.1038/s41559-019-0826-1)) | Spatial and temporal resolution and taxonomic scope per EBV ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530)) |
| Uncertainty concept | Measurement uncertainty at 2σ and stability per decade | Data-quality metrics, uncertainty and stability fields in the requirement table; best practices | Descriptive metadata (EML-EBV profile); model uncertainty left to each workflow ([EML-EBV](https://geobon.org/terms/eml-ebv-profile.html)) | Not numerically specified; gaps scored as pass or fail per criterion |
| Readiness or maturity | Implicit, via inventory coverage against requirements | Explicit: concept, pilot, mature (nine FOO levels); TRL in BioEcoOcean | Ad hoc: remote-sensing EBV ranking ([Skidmore et al. 2021](https://doi.org/10.1038/s41559-021-01451-x)); BON in a Box peer review | Feasibility rating by the KCBD ad hoc group; gap scores G1–G6 |
| Gap assessment | Status Reports; CEOS/CGMS inventory gap analyses | OceanOPS network status and the GOOS Report Card; no per-EOV gap percentages in 2026 | Research papers, not an agency | Santana et al. 2025; Morán-Ordóñez et al. 2026 |
| Review cycle | About five years; Status Report 2027; rationalisation 2028 | Five-year review proposed in 2026 | None found | Project-based; continued by the EBOCC Preparatory Action to 2028 |

### How gaps are assessed today

GCOS runs the most systematic gap process: Status Reports followed by Implementation Plan actions, and on the space side the inventory gap analyses described above. GOOS tracks 13 mature and 4 emerging observing networks through OceanOPS, but gives no quantitative gap figure per EOV ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002)). Biodiversity gap assessment is bottom-up. Proença et al. (2017) map data sources to EBVs ([Proença et al. 2017](https://doi.org/10.1016/j.biocon.2016.07.014)). Meyer et al. (2015) define completeness as the share of expected species richness documented by point records. They find that mobilising and sharing data limits completeness more than collecting it does ([Meyer et al. 2015](https://www.nature.com/articles/ncomms9221)). Hughes et al. (2021) document taxonomic and geographic sampling biases ([Hughes et al. 2021](https://doi.org/10.1111/ecog.05926); content from background knowledge, unverified). Map of Life's Species (Status) Information Index assesses the taxonomic, spatial and temporal coverage of occurrence records and is linked to GBF Target 21. Its pages use both the names "SII" and "SSII", and the exact name and formula need checking ([Map of Life](https://www.mol.org/press-media/blog/map-of-life-indicators-adopted-in-un-biodiversity-framework)).

**Inference:** the most important gap is conceptual. No framework has published GCOS-style numeric requirements for any EBV or BioEco EOV. A combined gap analysis for species abundance must therefore translate EBV uncertainty layers, such as ensemble standard deviation or bootstrap coefficients of variation, into thresholds stated in GCOS terms. An example is "a 50% decline over three generations detectable with 2σ confidence", which borrows the GOOS signal.

## Initial ideas for gap analysis, accuracy tiers, connectivity and valuing monitoring

The four ideas below are proposals built on the cited evidence. None is a published standard.

### Identify monitoring gaps against essential-variable requirements

**Proposal:** a three-layer gap method.

- **Requirement layer:** take the required grain, revisit, taxonomic scope and measurement type from the EuropaBON EBV descriptions, the 2026 GOOS sheets (for example the marine mammal minimum of one area every three years for counts with effort) and GCOS-245 for covariates.
- **Availability layer:** per cell and period, compute occurrence-cube counts with a target-group effort count (a higher-taxon count, as the GBIF cube specification recommends) ([GBIF techdocs](https://techdocs.gbif.org/en/data-use/data-cubes)), completeness in the sense of Meyer et al. (2015), the presence of structured surveys with counts and effort, and satellite revisit frequency.
- **Shortfall score:** requirement minus availability in each dimension, using the Santana et al. (2025) gap types G1–G6 as the scoring vocabulary.

The remaining gaps should then be ranked by **value of information**. A gap matters only if filling it could change a decision, such as a good-environmental-status or favourable-conservation-status assessment crossing a threshold. Maxwell et al. (2015) showed that new demographic information would do little to improve koala management, and that value of information is highest when it is unclear which action is most cost-efficient ([USGS record](https://pubs.usgs.gov/publication/70138833)). Bennett et al. (2018) frame value of information as the tool for choosing monitoring strategies under limited budgets ([Bennett et al. 2018 PDF](https://gilbert.eeb.utoronto.ca/files/2019/11/Bennett_et_al-2018-Journal_of_Applied_Ecology.pdf); title and DOI unverified). Bolam et al. (2019) note that its use in conservation is "at an early stage" ([USGS record](https://pubs.usgs.gov/publication/70202936)).

### Compute essential variables with accuracy tiers that follow data availability

No IPCC-style Tier 1–3 standard exists for EBVs. Operational indicators already behave like tiers. The Biodiversity Intactness Index is modelled from land-use pressures using about 2.38 million PREDICTS records, and its authors caution that it is not meaningful at scales much smaller than biomes ([Newbold et al. 2016](https://pubmed.ncbi.nlm.nih.gov/27418509/)). The SHI combines expert ranges, habitat preferences, environmental layers and occurrence points ([Map of Life SHI](https://mapoflife.ai/org/indicators/shi)). OSPAR's M-3 rule turns confidence intervals into an "inconclusive" status ([OSPAR M-3](https://oap.ospar.org/media/filer_public/dd/59/dd59c79f-437e-44d6-b7a0-840fb38ff1f6/p00847_m3_seal_abundance_qsr23.pdf)).

**Proposal:** define three accuracy tiers and record the tier per cell in the EBV cube as an extra metric.

| Tier | Data basis | Example methods | Uncertainty reported | Permitted use |
|---|---|---|---|---|
| 1, model or proxy | No local biodiversity observations; pressure or habitat models | BII-type, SHI-type, SDM suitability without recent points | Out-of-sample model error | Indicative mapping and screening only |
| 2, opportunistic data | Occurrence cubes with bias correction | Target-group effort, occupancy-detection, integrated SDMs ([Isaac et al. 2020](https://doi.org/10.1016/j.tree.2019.08.006)) | Bootstrap or ensemble intervals; completeness per cell | Distribution and relative trends |
| 3, structured monitoring | Designed surveys, counts with effort, telemetry, integrated with Tier 2 | Distance sampling with density surface models, N-mixture, spatial capture-recapture | Credible intervals that support threshold tests | Status and trend assessment against legal thresholds |

Fitness-for-purpose thresholds should be set per use rather than as one global accuracy number. Examples are a minimum detectable change at a given statistical power for trends, an interval that must not span the threshold for status (the OSPAR rule), and minimum user's and producer's accuracy per class for maps. **Inference:** the GOOS ideal, desirable and minimum tiers map naturally onto Tiers 3 and 2, which would let a single cube show both data-driven accuracy and conformity with GOOS requirements.

### Treat habitat connectivity as a layered essential variable

Connectivity has policy-grade benchmarks. Saura et al. (2018) found that 7.5% of land was protected and connected, against 14.7% protected, and introduced the ProtConn family of indices ([Saura et al. 2018](https://doi.org/10.1016/j.biocon.2017.12.020)). Ward et al. (2020) found that only **9.7%** of the terrestrial protected-area network is structurally connected via intact land ([Ward et al. 2020](https://doi.org/10.1038/s41467-020-18457-x)). Brennan et al. (2022) built a functional, mammal-movement Protected Area Isolation index and validated it with GPS-collar data ([CU Boulder VIVO](https://vivo.colorado.edu/display/pubid_327643)). ProtConn is a component indicator for GBF Target 3, and DOPA serves country values at a 10 km dispersal distance ([CBD Target 3](https://www.cbd.int/gbf/targets/3); [DOPA](https://dopa.jrc.ec.europa.eu/dopa/data-and-maps)). The EEA's effective mesh size is the established European fragmentation indicator ([EEA Report 2/2011](https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download)). Europe's rivers hold at least 1.2 million instream barriers, and existing records under-count them by about 61% ([Belletti et al. 2020](https://doi.org/10.1038/s41586-020-3005-2)). Open tools exist, for example Omniscape.jl for circuit-theory connectivity ([Landau et al. 2021](https://doi.org/10.21105/joss.02829)). EuropaBON places "Connectivity of terrestrial ecosystem habitat types" in Ecosystem structure, next to the terrestrial habitat-distribution EBV ([EuropaBON wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure)).

**Proposal:** compute connectivity in three layers, each with its own accuracy tier.

- **Structural layer:** equivalent connected area, probability of connectivity or effective mesh size per EUNIS ecosystem type, computed from habitat-distribution EBV maps for the whole landscape, not only protected areas (Tier 1).
- **Functional layer:** the same metrics for a few dispersal guilds at several dispersal distances, plus circuit-theory current density; the sensitivity across dispersal distances is the uncertainty band (Tier 2).
- **Validated layer:** checks against telemetry or landscape genetics, as Brennan et al. did (Tier 3).

ProtConn and protected-area isolation are then derived policy indicators. Marine and river counterparts are larval connectivity from Lagrangian simulations on CMEMS currents and dendritic river-connectivity indices using AMBER barriers. Those tools are named in the notes from background knowledge **(unverified)**.

### Use CAPTAIN to put a value on monitoring

CAPTAIN is a reinforcement-learning framework for spatial conservation prioritisation that "consistently outperforms available state-of-the-art software" ([Silvestro et al. 2022](https://doi.org/10.1038/s41893-022-00851-6)). It treats monitoring as an explicit policy choice: one-time or recurrent, full (presence and abundance) or simple "citizen science" (presence only), with or without identification errors. Compared with random protection, full recurrent monitoring protected about **35%** more species, recurrent citizen-science monitoring about **32%**, and simple one-time monitoring about **22%**. Identification errors of up to 20% had only a marginal effect ([bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)). With one-time monitoring CAPTAIN outperformed Marxan in 96.8% of simulations. Part of the difference comes from the two tools having different objectives. The original simulator models offspring dispersal, so it targets sessile organisms such as trees and corals. The code is active: the captain-project GitHub organisation holds captain2, example data updated in February 2026, and **captain3**, a preview of version 3 updated on 12 December 2026 ([GitHub](https://github.com/captain-project)). Follow-ups include a New Zealand marine spatial-planning proof of concept ([OOS2025-857](https://meetingorganizer.copernicus.org/OOS2025/OOS2025-857.html)) and a distributional-critic PPO variant listed at NeurIPS 2026, whose identifiers need verification ([NeurIPS 2026](https://neurips.cc/virtual/2026/173500)).

**Inference:** the 35%, 32% and 22% figures are a simulation-based value of information. Moving from presence-only to abundance monitoring added only about 3 percentage points, while moving from one-time to recurrent monitoring added about 10. In that setting, revisit frequency mattered more than measurement richness, which echoes the Santana et al. finding that temporal sampling is a main European gap.

**Proposal:** a value-of-monitoring experiment.

- Seed a CAPTAIN landscape with EV cubes for abundance, habitat extent and connectivity, where connectivity sets dispersal.
- Train and evaluate policies under monitoring scenarios that mirror the accuracy tiers: none or one-time Tier 1, recurrent presence-only Tier 2, and recurrent abundance Tier 3.
- Add spatial gaps by restricting monitoring to the cells that are currently well sampled according to the completeness maps.
- Compute the value of monitoring as the change in species loss avoided, or in an EV-derived indicator, divided by the change in monitoring cost.
- Compare the result with analytic value of information (Bennett et al. 2018) and with static prioritisers (Marxan, Zonation, prioritizr) re-run on data of different tiers.

A further step would make the allocation of monitoring itself the action space, so that the agent chooses where and when to survey. The caveats are that CAPTAIN's gains are mostly simulation-based, its simulator was built for sessile species, and the version 3 interface is still a preview.

## Equations and worked examples

This section writes down the core formulas behind the abundance models, indicators, gap scores, connectivity metrics and value-of-information ideas discussed above, each followed by a short example. The Python and R examples were run on 21 December 2026, and their printed output is quoted. They use only numpy, scipy and requests in Python, and the CRAN packages unmarked and ebvcube in R. The examples are illustrations with toy or small live inputs, not production workflows. Thresholds in the gap and tier formulas are **Proposal** values chosen for illustration.

### Notation for an abundance EBV cube

A Species Abundance EBV cube holds, for each spatial cell s, time step t and species j, a predicted count and its uncertainty. The cube value is the posterior or predictive mean given the observations y and covariates x, and the interval comes from the same predictive distribution:

$$\hat N_{s,t,j} = \mathbb{E}\left[N_{s,t,j} \mid \mathbf{y}, \mathbf{x}\right], \qquad \mathrm{CI}_{95}(N_{s,t,j}) = \left[q_{0.025},\ q_{0.975}\right]$$

The proposed metrics abundance_mean, abundance_sd, abundance_q025 and abundance_q975 store these four quantities as separate EBVCube metrics. The R package ebvcube reads any such metric in the same way, as the example below shows on the cube shipped with the package. Output: the class and name pair "Community composition / Taxonomic and phylogenetic diversity", units "Percentage points" and 7,650 cells.

```r
library(ebvcube)
# Example EBVCube shipped with the package (community composition, global 1-degree subset)
file <- system.file("extdata/martins_comcom_subset.nc", package = "ebvcube")
print(ebv_datacubepaths(file))                   # one cube per metric (and per scenario, if any)
props <- ebv_properties(filepath = file, datacubepath = "metric_1/ebv_cube", verbose = FALSE)
print(props@general[c("ebv_class", "ebv_name")])  # mandatory EBV class/name pair
print(props@ebv_cube$units)
cube <- ebv_read(filepath = file, datacubepath = "metric_1/ebv_cube",
                 entity = 1, timestep = 1, type = "a")
cat("cells:", length(cube), "| mean:", round(mean(cube, na.rm = TRUE), 2), "\n")
# An abundance EBV would store abundance_mean, abundance_sd, abundance_q025 and abundance_q975
# as separate metrics, so that ebv_read() returns each uncertainty layer like any other metric.
```

The live EBV Data Portal API gives the inventory behind the key finding that no "Species abundances" cube exists. Output on 21 December 2026: 17 Ecosystem distribution, 11 Taxonomic and phylogenetic diversity, 8 Species distributions and 1 Community abundance dataset among the 60, and "Species abundances datasets: none".

```python
import collections
import requests

r = requests.get("https://portal.geobon.org/api/v1/datasets", timeout=60)
r.raise_for_status()
datasets = r.json()["data"]
counts = collections.Counter((d["ebv"]["ebv_class"], d["ebv"]["ebv_name"]) for d in datasets)
for (ebv_class, ebv_name), n in counts.most_common():
    print(f"{n:3d}  {ebv_class} / {ebv_name}")
abundance = [d["title"] for d in datasets if d["ebv"]["ebv_name"] == "Species abundances"]
print("Species abundances datasets:", abundance or "none")
```

### Abundance models separate state from observation

The N-mixture model treats the true abundance N at site i as a latent Poisson variable and the repeated counts y as binomial draws with detection probability p ([Royle 2004](https://doi.org/10.1111/j.0006-341X.2004.00142.x)):

$$N_i \sim \mathrm{Poisson}(\lambda_i), \qquad \log \lambda_i = \beta_0 + \boldsymbol{\beta}^{\top}\mathbf{x}_i, \qquad y_{ik} \mid N_i \sim \mathrm{Binomial}(N_i,\ p_{ik})$$

The R example simulates 150 sites with three visits and fits the model with unmarked ([Fiske & Chandler 2011](https://doi.org/10.18637/jss.v043.i10)). Output: estimated detection p = 0.43 against a true 0.45, and total abundance 468 against a true 464.

```r
library(unmarked)
set.seed(42)
M <- 150; J <- 3                                # sites, repeat visits
habitat <- rnorm(M)                             # site covariate, e.g. seagrass cover
N <- rpois(M, exp(1 + 0.6 * habitat))           # true abundance per site
y <- matrix(rbinom(M * J, rep(N, J), 0.45), M)  # counts with detection p = 0.45

umf <- unmarkedFramePCount(y = y, siteCovs = data.frame(habitat))
fit <- pcount(~ 1 ~ habitat, data = umf, K = 60)
print(coef(fit))                                 # lam(Int), lam(habitat), p(Int) on link scales
cat("detection p =", round(plogis(coef(fit)["p(Int)"]), 2),
    "| total N: true", sum(N), "estimated", round(sum(bup(ranef(fit), stat = "mean"))), "\n")
```

Line-transect distance sampling estimates density D from n detections along transects of total length L, truncated at half-width w, with a half-normal detection function g ([Buckland et al. 2001](https://global.oup.com/academic/product/introduction-to-distance-sampling-9780198509271)):

$$g(x) = \exp\left(-\frac{x^{2}}{2\sigma^{2}}\right), \qquad \hat p = \frac{1}{w}\int_{0}^{w} g(x)\,dx, \qquad \hat D = \frac{n}{2\,w\,L\,\hat p}$$

Density surface models, used for SCANS-type cetacean maps, replace the single density with a smooth function of covariates z for each transect segment j of area a_j ([Hedley & Buckland 2004](https://doi.org/10.1198/1085711043578), DOI not re-verified; [Miller et al. 2013](https://doi.org/10.1111/2041-210X.12105)):

$$\mathbb{E}[n_j] = \hat p\; a_j \exp\Big(\beta_0 + \sum_{k} f_k(z_{jk})\Big)$$

The Python example simulates a 60 km transect with true density 2.0 per km² and fits the half-normal detection function by maximum likelihood. Output: n = 43 detections, sigma = 0.163 km, p = 0.41 and D = 1.75 per km².

```python
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import erf

rng = np.random.default_rng(1)
w, L, sigma_true = 0.5, 60.0, 0.15            # truncation half-width (km), transect length (km), true scale
D_true = 2.0                                  # animals per km2
n_pop = rng.poisson(D_true * 2 * w * L)
x = rng.uniform(0, w, n_pop)                  # perpendicular distances of all animals in the strip
seen = rng.uniform(size=n_pop) < np.exp(-x**2 / (2 * sigma_true**2))
x = x[seen]

# Half-normal detection g(x) = exp(-x^2 / 2 sigma^2); maximise the likelihood of the observed distances.
def nll(log_sigma):
    s = np.exp(log_sigma)
    mu = s * np.sqrt(np.pi / 2) * erf(w / (s * np.sqrt(2)))   # effective strip half-width
    return -np.sum(-x**2 / (2 * s**2) - np.log(mu))

s_hat = np.exp(minimize_scalar(nll, bounds=(-6, 1), method="bounded").x)
p_hat = s_hat * np.sqrt(np.pi / 2) * erf(w / (s_hat * np.sqrt(2))) / w
D_hat = len(x) / (2 * w * L * p_hat)
print(f"n = {len(x)}, sigma = {s_hat:.3f} km, p = {p_hat:.2f}, D = {D_hat:.2f} per km2 (true {D_true})")
```

For time series such as seal haul-out counts, a state-space model separates process noise from observation error. The haul-out fraction c scales counts y to abundance N:

$$\log N_t = \log N_{t-1} + r + \varepsilon_t,\ \ \varepsilon_t \sim \mathcal{N}(0, \sigma_p^{2}); \qquad \log y_t = \log N_t + \log c + \eta_t,\ \ \eta_t \sim \mathcal{N}(0, \sigma_o^{2})$$

Integrated SDMs link an intensity surface λ(s) to several data types. Counts in survey area A_i are Poisson with the integrated intensity, and presence-only records follow the intensity thinned by a sampling-bias surface b(s) ([Isaac et al. 2020](https://doi.org/10.1016/j.tree.2019.08.006)):

$$\lambda(\mathbf{s}) = \exp\big(\alpha + \boldsymbol{\beta}^{\top}\mathbf{x}(\mathbf{s})\big), \qquad y_i^{\mathrm{count}} \sim \mathrm{Poisson}\Big(\int_{A_i} \lambda(\mathbf{s})\,d\mathbf{s}\Big), \qquad \lambda_{\mathrm{PO}}(\mathbf{s}) = \lambda(\mathbf{s})\,b(\mathbf{s})$$

### Indicators aggregate abundance into trends

The Living Planet Index chains mean annual log-rates of change across populations i ([Collen et al. 2009](https://doi.org/10.1111/j.1523-1739.2008.01117.x), DOI not re-verified). Multi-species indicators such as the European bird and butterfly indices take the geometric mean of species indices ([Gregory et al. 2005](https://doi.org/10.1098/rstb.2004.1602)):

$$d_{it} = \log_{10}\frac{N_{it}}{N_{i,t-1}}, \qquad \bar d_t = \frac{1}{n_t}\sum_{i} d_{it}, \qquad I_t = I_{t-1}\,10^{\bar d_t},\ \ I_0 = 1$$

$$\mathrm{MSI}_t = \exp\Big(\frac{1}{S}\sum_{j=1}^{S} \ln \frac{I_{jt}}{I_{j0}}\Big)$$

The example gap-fills three toy series by log-linear interpolation and computes both indices. Output: both give 1.000, 0.992, 0.925, 0.891, 0.856 and 0.815. They coincide because, once all gaps are filled, chaining mean log-rates equals the geometric mean of the series. In practice they differ through gap-filling, weighting and series that start in different years, and those are the steps Leung et al. (2020) and Buschke et al. (2021) criticised.

```python
import numpy as np

# Toy population time series (rows = populations, columns = years); NaN = not surveyed.
N = np.array([[120, 118, np.nan, 100, 95, 90],
              [40, 42, 45, 47, 50, 52],
              [900, 850, 700, 650, np.nan, 500]], dtype=float)

# 1. Fill gaps by log-linear interpolation, 2. annual log10 rates, 3. mean rate, 4. chain the index.
logN = np.log10(N)
for row in logN:
    ok = ~np.isnan(row)
    row[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), row[ok])
d = np.diff(logN, axis=1)          # d_it = log10(N_it / N_i,t-1)
d_bar = d.mean(axis=0)             # mean over populations
index = np.concatenate([[1.0], 10 ** np.cumsum(d_bar)])
print("LPI-style index:", np.round(index, 3))

# Multi-species indicator (MSI): geometric mean of the gap-filled species indices (first year = 1).
msi = 10 ** (logN - logN[:, [0]]).mean(axis=0)
print("Geometric-mean MSI:", np.round(msi, 3))
```

### Requirements, gaps and accuracy tiers as formulas

A GCOS-style requirement check places an observed product uncertainty u (or resolution, or revisit) against the Goal, Breakthrough and Threshold values of one requirement dimension ([GCOS ECV requirements](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables)):

$$\mathrm{level}(u) = \begin{cases} \text{goal} & u \le u_G \\ \text{breakthrough} & u_G < u \le u_B \\ \text{threshold} & u_B < u \le u_T \\ \text{not met} & u > u_T \end{cases}$$

**Proposal:** the shortfall of cell c in dimension d compares the requirement R_d with the availability A_{c,d} on a log scale, and the cell takes its worst dimension. Completeness C uses the Chao1 richness estimator, where f_1 and f_2 are the numbers of species seen once and twice ([Chao 1984](https://www.jstor.org/stable/4615964)):

$$G_{c,d} = \max\Big(0,\ \frac{\log(R_d + 1) - \log(A_{c,d} + 1)}{\log(R_d + 1)}\Big), \qquad G_c = \max_d G_{c,d}, \qquad C = \frac{S_{\mathrm{obs}}}{S_{\mathrm{obs}} + f_1^{2}/(2 f_2)}$$

**Proposal:** an illustrative rule for the per-cell accuracy tier of the earlier tier table, with thresholds to be set per use:

$$\mathrm{Tier}(c) = \begin{cases} 3 & \text{structured counts with effort and } \mathrm{CV}(\hat N_c) \le 0.3 \\ 2 & C_c \ge 0.7 \text{ with bias-corrected opportunistic data} \\ 1 & \text{otherwise (model or proxy only)} \end{cases}$$

The live example scores the availability dimension of marine mammal records in OBIS since 2015 over the North-East Atlantic, against an illustrative requirement of 50 records per geohash-3 cell (about 150 km). Output on 21 December 2026: 257 cells with records, 117 of them below the requirement, and a mean shortfall of 0.19. Cells with no record do not appear in the API response and are full gaps.

```python
import math
import requests

# Record density per geohash-3 cell (~150 km) for marine mammals since 2015, North-East Atlantic.
params = {"scientificname": "Mammalia", "startdate": "2015-01-01",
          "geometry": "POLYGON((-15 43,13 43,13 62,-15 62,-15 43))"}
grid = requests.get("https://api.obis.org/v3/occurrence/grid/3", params=params, timeout=120).json()
counts = [f["properties"]["n"] for f in grid["features"]]

# Availability score A in [0, 1] on a log scale; requirement R = 50 records per cell (illustrative).
R = 50
shortfall = [max(0.0, (math.log10(R + 1) - math.log10(n + 1)) / math.log10(R + 1)) for n in counts]
print(f"{len(counts)} cells with records; "
      f"{sum(s > 0 for s in shortfall)} below the requirement; mean shortfall {sum(shortfall) / len(shortfall):.2f}")
# Cells with no record at all are absent from the response: they are full gaps (shortfall = 1).
```

ECVs enter abundance models as covariates. The example reads sea surface temperature, a GCOS ECV, from the MUR L4 analysis on NOAA CoastWatch ERDDAP without an account ([JPL MUR MEaSUREs Project 2015](https://doi.org/10.5067/GHGMR-4FJ04)). Output for 20 December 2026: 94 ocean cells in the southern North Sea, with SST from 6.9 to 10.5 °C.

```python
import csv
import io
import requests

# SST (a GCOS ECV) from the MUR L4 analysis on NOAA CoastWatch ERDDAP: a 0.5-degree sample over the
# southern North Sea for the latest day, e.g. as a covariate for an abundance model.
base = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/jplMURSST41.csv"
query = "analysed_sst[(last)][(52.0):50:(56.0)][(2.0):50:(8.0)]"   # every 50th 0.01-degree cell
rows = list(csv.DictReader(io.StringIO(requests.get(f"{base}?{query}", timeout=120).text)))[1:]  # skip units row
sst = [float(r["analysed_sst"]) for r in rows if r["analysed_sst"] not in ("", "NaN")]
print(f"{rows[0]['time']}: {len(sst)} ocean cells, SST {min(sst):.1f}-{max(sst):.1f} degC")
```

### Connectivity metrics

The probability of connectivity (PC) and equivalent connected area (ECA) sum the products of patch areas a_i and a_j weighted by the best-path dispersal probability p*_ij. Here p_ij decays with distance d_ij and equals 0.5 at the median dispersal distance d_50 ([Saura & Pascual-Hortal 2007](https://doi.org/10.1016/j.landurbplan.2007.03.005), DOI not re-verified):

$$p_{ij} = e^{-k d_{ij}},\ \ k = \frac{\ln 2}{d_{50}}, \qquad \mathrm{PC} = \frac{\sum_{i}\sum_{j} a_i a_j p^{*}_{ij}}{A_L^{2}}, \qquad \mathrm{ECA} = \sqrt{\sum_{i}\sum_{j} a_i a_j p^{*}_{ij}}$$

ProtConn applies ECA to protected areas within a country of area A_L ([Saura et al. 2018](https://doi.org/10.1016/j.biocon.2017.12.020)). Effective mesh size sums squared patch areas A_i over the total area A_t ([Jaeger 2000](https://doi.org/10.1023/A:1008129329289), DOI not re-verified). Patch importance dPC_k is the percentage loss of PC when patch k is removed:

$$\mathrm{ProtConn} = 100\,\frac{\mathrm{ECA}}{A_L}, \qquad m_{\mathrm{eff}} = \frac{1}{A_t}\sum_{i} A_i^{2}, \qquad \mathrm{dPC}_k = 100\,\frac{\mathrm{PC} - \mathrm{PC}_{-k}}{\mathrm{PC}}$$

The example computes these metrics for five habitat patches with a 10 km median dispersal distance. Output: ECA = 292.7 km² (66% of the habitat area), PC = 8.57e-04, a ProtConn-style value of 2.93%, m_eff = 6.17 km², and the largest, best-placed patch 4 with dPC = 56.3%.

```python
import numpy as np
from scipy.sparse.csgraph import shortest_path

# Habitat patches: areas a_i (km2), centroids (km); landscape area A_L (km2); median dispersal d50 (km).
a = np.array([120.0, 40.0, 75.0, 10.0, 200.0])
xy = np.array([[0, 0], [8, 3], [15, -2], [30, 10], [45, 0]], dtype=float)
A_L, d50 = 10_000.0, 10.0

d = np.linalg.norm(xy[:, None] - xy[None], axis=-1)
k = np.log(2) / d50                         # p_ij = 0.5 at the median dispersal distance
p = np.exp(-k * d)
# p*_ij: maximum-product probability over all paths = shortest path on -log(p).
p_star = np.exp(-shortest_path(-np.log(p), method="D"))

ECA = np.sqrt(a @ p_star @ a)               # equivalent connected area
PC = ECA**2 / A_L**2                        # probability of connectivity
m_eff = (a**2).sum() / A_L                  # effective mesh size (patches only)
print(f"ECA = {ECA:.1f} km2 ({100 * ECA / a.sum():.0f}% of habitat), PC = {PC:.2e}, "
      f"ProtConn-style = {100 * ECA / A_L:.2f}%, m_eff = {m_eff:.2f} km2")

# Importance of each patch: dPC_k = percentage loss of PC when patch k is removed.
for i in range(len(a)):
    keep = np.arange(len(a)) != i
    sub = np.exp(-shortest_path(-np.log(p[np.ix_(keep, keep)]), method="D"))
    print(f"patch {i}: dPC = {100 * (1 - (a[keep] @ sub @ a[keep]) / ECA**2):.1f}%")
```

### Value of information and the value of monitoring

The expected value of perfect information (EVPI) and of sample information (EVSI) measure how much better a decision a with utility U could be once the uncertain state θ is known, either exactly or through survey data y ([Bolam et al. 2019](https://pubs.usgs.gov/publication/70202936)):

$$\mathrm{EVPI} = \mathbb{E}_{\theta}\Big[\max_a U(a, \theta)\Big] - \max_a \mathbb{E}_{\theta}\big[U(a, \theta)\big], \qquad \mathrm{EVSI} = \mathbb{E}_{y}\Big[\max_a \mathbb{E}_{\theta \mid y}\, U(a, \theta)\Big] - \max_a \mathbb{E}_{\theta}\big[U(a, \theta)\big]$$

**Proposal:** in a CAPTAIN experiment, the value of a monitoring scheme m relative to a baseline m_0 is the extra loss avoided per unit of extra monitoring cost C. With the published simulations, full recurrent monitoring (35% more species protected than random) against simple one-time monitoring (22%) gives a numerator of 13 percentage points ([Silvestro et al. 2022](https://doi.org/10.1038/s41893-022-00851-6)):

$$\mathrm{VoM}_m = \frac{\mathbb{E}[\text{loss avoided} \mid m] - \mathbb{E}[\text{loss avoided} \mid m_0]}{C_m - C_{m_0}}$$

The example computes EVPI and EVSI for a toy choice between protecting site A or site B under three abundance states. Output: EVPI = 1.60, and EVSI = 0.36, 0.98 and 1.45 for surveys that report the true state with probability 0.60, 0.80 and 0.95. A cheap but unreliable survey is worth little, which is the same message as CAPTAIN's simulations.

```python
import numpy as np

# Two actions (protect site A or site B) and an unknown abundance state; monitoring reveals the state.
prior = np.array([0.5, 0.3, 0.2])                 # P(state): B-rich, balanced, A-rich
utility = np.array([[2.0, 5.0, 9.0],              # protect A: species-years saved in each state
                    [8.0, 5.0, 1.0]])             # protect B
best_now = (utility @ prior).max()               # act on current knowledge
perfect = (utility.max(axis=0) * prior).sum()    # act after learning the state
evpi = perfect - best_now
print(f"Expected utility now {best_now:.2f}, with perfect information {perfect:.2f}, EVPI = {evpi:.2f}")

# Imperfect monitoring: a survey reports the true state with probability q (else a random other state).
for q in (0.6, 0.8, 0.95):
    lik = np.full((3, 3), (1 - q) / 2) + np.eye(3) * (q - (1 - q) / 2)   # P(signal | state)
    p_signal = lik @ prior
    post = lik * prior / p_signal[:, None]                               # P(state | signal)
    evsi = (p_signal * (post @ utility.T).max(axis=1)).sum() - best_now
    print(f"survey accuracy {q:.2f}: EVSI = {evsi:.2f}")
```

## Conclusion and open questions

The three frameworks are converging on a shared vocabulary of tiers, but not on shared numbers. GCOS has numbers without biodiversity. GOOS now has biodiversity tiers that are only semi-quantitative. GEO BON has the biodiversity concepts but no tiers. Species abundance sits exactly where the frameworks fail to meet. It has no ECV, its EOVs are bundled by taxon group, and its EBV slot is empty. Yet it is the variable most directly tied to legal tests such as MSFD population abundance, Art. 17 population size and OSPAR seal status. Europe's choice to operationalise a handful of reporting-linked EBVs through the EBOCC Preparatory Action, which BMD's priorities closely mirror, makes this the moment to publish the first Species Abundance EBV cubes with explicit accuracy tiers. Marine mammals are a strong candidate, because design-based density surfaces and the new GOOS minimum requirements already exist.

Several questions remain open:

- Which ECVs survive the 2028 GCOS rationalisation, and will Plankton and Marine Habitats be regrouped?
- What requirement values do the 2026 GOOS sheets for fish, seabirds, turtles and benthic invertebrates set, and will the marine mammal sheet change before final publication?
- Will GEO BON or the EBOCC adopt numeric requirements or a readiness scale for EBVs?
- Which public BMD document, if any, defines its five priority EBVs?
- What are the verified NRR Article 5 and 11 provisions and MSFD D1C2 criteria that abundance EBVs must serve?
- Can CAPTAIN's simulator be adapted to mobile marine species, so that it can value marine abundance monitoring?

## Abbreviations

| Abbreviation | Meaning |
|---|---|
| ACCOBAMS | Agreement on cetaceans of the Black Sea, Mediterranean Sea and contiguous Atlantic area |
| AEWA | African-Eurasian Migratory Waterbird Agreement |
| AGB | Above-ground biomass |
| AOPC | Atmospheric Observation Panel for Climate |
| BII | Biodiversity Intactness Index |
| BioEco | GOOS Biology and Ecosystems panel |
| BMD | Biodiversity Meets Data (Horizon Europe project) |
| C3S | Copernicus Climate Change Service |
| CAPTAIN | Conservation Area Prioritization Through Artificial Intelligence |
| CBD | Convention on Biological Diversity |
| CCAMLR | Commission for the Conservation of Antarctic Marine Living Resources |
| CDR | Climate data record |
| CDS | Climate Data Store |
| CEOS | Committee on Earth Observation Satellites |
| CGMS | Coordination Group for Meteorological Satellites |
| CFP | EU Common Fisheries Policy |
| CITES | Convention on International Trade in Endangered Species of Wild Fauna and Flora |
| CLMS | Copernicus Land Monitoring Service |
| CMEMS | Copernicus Marine Environment Monitoring Service |
| CV | Coefficient of variation |
| CPR | Continuous Plankton Recorder |
| DOPA | Digital Observatory for Protected Areas (JRC) |
| EBOCC | European Biodiversity Observation Coordination Centre |
| EBV | Essential Biodiversity Variable |
| ECV | Essential Climate Variable |
| EEA | European Environment Agency |
| eMoF | Extended MeasurementOrFact (Darwin Core extension) |
| EMODnet | European Marine Observation and Data Network |
| EOV | Essential Ocean Variable |
| EQR | Ecological Quality Ratio |
| ESA CCI | European Space Agency Climate Change Initiative |
| EUNIS | European Nature Information System |
| FAPAR | Fraction of absorbed photosynthetically active radiation |
| FOO | Framework for Ocean Observing |
| GBF | Kunming-Montreal Global Biodiversity Framework |
| GBIF | Global Biodiversity Information Facility |
| GBiOS | Global Biodiversity Observing System |
| GCOS | Global Climate Observing System |
| GEO BON | Group on Earth Observations Biodiversity Observation Network |
| GOOS | Global Ocean Observing System |
| HELCOM | Baltic Marine Environment Protection Commission |
| HMSC | Hierarchical Modelling of Species Communities |
| ICCAT | International Commission for the Conservation of Atlantic Tunas |
| ICES | International Council for the Exploration of the Sea |
| IOC | Intergovernmental Oceanographic Commission (UNESCO) |
| ISC | International Science Council |
| KCBD | Knowledge Centre for Biodiversity |
| LAI | Leaf area index |
| LCIE | Large Carnivore Initiative for Europe |
| LPI | Living Planet Index |
| MBON | Marine Biodiversity Observation Network |
| MSFD | Marine Strategy Framework Directive |
| NAMMCO | North Atlantic Marine Mammal Commission |
| NASS | North Atlantic Sightings Surveys |
| NRR | Nature Restoration Regulation (EU) 2024/1991 |
| NVS | NERC Vocabulary Server |
| OBIS | Ocean Biodiversity Information System |
| OOPC | Ocean Observations Physics and Climate Panel |
| OSCAR | WMO Observing Systems Capability Analysis and Review tool |
| OSPAR | Convention for the Protection of the Marine Environment of the North-East Atlantic |
| PARC | Protected Area Representativeness and Connectedness indices |
| PECBMS | Pan-European Common Bird Monitoring Scheme |
| ProtConn | Protected Connected index |
| SCANS | Small Cetaceans in European Atlantic waters and the North Sea |
| SDM | Species distribution model |
| SHI | Species Habitat Index |
| SSB | Spawning stock biomass |
| SST | Sea surface temperature |
| TOPC | Terrestrial Observation Panel for Climate |
| TRL | Technology readiness level |
| UNEP | United Nations Environment Programme |
| UNFCCC | United Nations Framework Convention on Climate Change |
| VRE | Virtual Research Environment |
| WFD | Water Framework Directive |
| WMO | World Meteorological Organization |

## Datasets

| Dataset | Provider | Content and coverage | Access URL | Licence |
|---|---|---|---|---|
| EBV Data Portal datasets | GEO BON / iDiv | 60 EBVCube netCDF datasets on 21 Dec 2026; none filed as "Species abundances" | https://portal.geobon.org/datasets | Mostly CC BY 4.0; some CC BY-NC or CC BY-NC-SA |
| Nocturnal bird migration across western Europe (portal id 42) | GEO BON EBV Data Portal | Radar-derived bird migration, 2018; filed under Community abundance | https://portal.geobon.org/datasets | CC BY 4.0 |
| eBird Status and Trends, Data Version 2023 | Cornell Lab of Ornithology | Weekly relative abundance of birds, global, about 3 km; Trends still at 2022 | https://science.ebird.org/es/status-and-trends/data-access/ebird-status-data-version-2023 | Access key; non-commercial terms (unverified) |
| EU Common Bird Index | PECBMS / EEA | 168 common EU bird species, 1990–2023, with a 1990–2024 dataset (June 2026) | https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe | EEA reuse terms (unverified) |
| EU Grassland Butterfly Index | eBMS / Butterfly Conservation Europe | 17 grassland species, 22 countries, 1991–2024 | https://zenodo.org/records/18414228 | Not checked |
| Living Planet Index database | ZSL / WWF | Vertebrate population time series, 1970–2020 | https://www.livingplanetindex.org (unverified URL) | Non-commercial terms (unverified) |
| BioTIME 2.0 | University of St Andrews | About 12 million records, 708 studies, 56,400 taxa | https://biotime.st-andrews.ac.uk (unverified URL) | Paper CC BY; per-study data licences (unverified) |
| RAM Legacy Stock Assessment Database v4.66 | RAM Legacy | Global assessed fish stocks | https://zenodo.org/records/14043031 | CC BY 4.0 |
| ICES DATRAS | ICES | North-east Atlantic trawl surveys | https://datras.ices.dk (unverified URL) | ICES data policy (unverified) |
| SCANS-IV estimates and density models | SCANS-IV consortium / TiHo Hannover | Cetacean abundance and density, European Atlantic, summer 2022 | https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022 | Report; data on request (unverified) |
| OSPAR Common Indicator M-3 | OSPAR Commission | Grey and harbour seal abundance and distribution, QSR 2023 | https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/ | OSPAR terms (unverified) |
| CPR zooplankton (DASSH) | Marine Biological Association | About 2.4 million occurrences, 299 taxa, North Atlantic since 1958 | https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca | Atlantic licence not checked; Pacific CPR CC BY-NC 4.0 |
| EMODnet gridded copepod abundance | EMODnet Biology | Gridded CPR copepod abundance, north-east Atlantic | https://emodnet.ec.europa.eu/en/use-case/operational-zooplankton-data-service-long-term-monitoring-programme | EMODnet open terms (unverified) |
| GBIF and B-Cubed occurrence cubes | GBIF / B-Cubed | Taxon × grid × time counts with optional higher-taxon effort counts | https://www.gbif.org/occurrence-cubes | Record licences CC0, CC BY, CC BY-NC |
| OBIS occurrences with eMoF | OBIS (IOC-UNESCO IODE) | Marine occurrences and linked abundance, biomass and effort measurements | https://obis.org | CC0, CC BY, CC BY-NC per dataset |
| EuropaBON EBV descriptions | EuropaBON | 84 EBV definitions and fact sheets by realm and class | https://github.com/EuropaBON/EBV-Descriptions/wiki | Not checked |
| EuropaBON D4.1 table | EuropaBON | 70 EBVs with metrics, resolution, scope and policy tags | https://doi.org/10.3897/arphapreprints.e102530 | Open preprint |
| EuropaBON EBV workflow templates | EuropaBON | 297 pages of per-EBV data and modelling workflows | https://zenodo.org/records/10680436 | Per Zenodo record |
| Santana et al. 2025 supplement | Santana et al. | 48 EBVs × initiatives × gap scores per country | https://doi.org/10.1111/conl.13134 | CC BY |
| GCOS ECV Requirements 2022 (GCOS-245) | GCOS / WMO | Goal, Breakthrough, Threshold per ECV product | https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf | WMO publication terms |
| CEOS/CGMS CDR Inventory | CEOS/CGMS WGClimate | 1,304 climate data records (2025) and gap analyses | https://climatemonitoring.info/ecvinventory/ | Open |
| ESA CCI datasets (land cover, biomass, fire, ocean colour, SST, soil moisture) | ESA CCI / C3S | Global ECV climate data records | https://climate.esa.int/en/data/ | Mostly CC BY 4.0 (unverified) |
| Copernicus Marine ocean colour and biogeochemistry | CMEMS | Chlorophyll, oxygen, nutrients and plankton products, global and European | https://marine.copernicus.eu | Copernicus Marine licence, free (unverified) |
| GOOS EOV specification sheets 2026 | GOOS | Requirements per EOV (GOOS-318 to GOOS-334, marine mammal draft) | https://oceanexpert.org/doclist/168 | Not stated |
| GOOS BioEco Portal | GOOS / OBIS | Metadata on sustained biological monitoring programmes tagged by EOV | https://bioeco.goosocean.org/ | Open |
| Map of Life indicators | Map of Life | SHI, SPI and species information index per species and country | https://mapoflife.ai/org/indicators/shi | Map of Life terms |
| JRC DOPA ProtConn | JRC | Protected-area connectivity per country, 10 km dispersal | https://dopa.jrc.ec.europa.eu/dopa/data-and-maps | Open, DOPA terms |
| Ward et al. 2020 connectivity data | Ward et al. | Structural connectivity of protected areas via intact land | https://doi.org/10.1038/s41467-020-18457-x | CC BY 4.0 |
| Brennan et al. 2022 connectivity data | Brennan et al. | Functional connectivity of protected areas for mammals | https://zenodo.org/record/6473365 | Per Zenodo record |
| AMBER Barrier Atlas | AMBER consortium | At least 1.2 million instream barriers in 36 European countries | https://doi.org/10.1038/s41586-020-3005-2 | Portal URL and licence unverified |
| MUR SST L4 analysis (GHRSST) | NASA JPL | Daily global sea surface temperature at 0.01 degree, 2002 to present | https://doi.org/10.5067/GHGMR-4FJ04 | Open (NASA data policy) |
| EMODnet seagrass EOV composite | EMODnet Seabed Habitats | Pan-European seagrass polygons and points merged from surveys and UNEP-WCMC | https://emodnet.ec.europa.eu/en/seabed-habitats | Open (per-source terms) |
| JRC Global Surface Water | European Commission JRC | Surface-water occurrence 1984–2021 at 30 m | https://global-surface-water.appspot.com/ | Open, free use with attribution |
| ICES Stock Assessment Database | ICES | Stock size, fishing pressure and reference points per stock and year | https://sag.ices.dk/SAG_API/api/StockList?year=2026 | ICES data policy (unverified) |
| Mediterranean loggerhead density model | Duke University / NUWC | 5 km grids of turtle density and CV, 2003–2018 mean | https://seamap.env.duke.edu/models/NUWC/Med/ | Not stated |
| ICES Joint Cetacean Data Programme | ICES | Cetacean survey effort and sightings, including SCANS-II and SCANS-III | https://cetaceans.ices.dk/inventory | CC BY 4.0 for public records |
| CeNoBS Black Sea aerial survey 2019 | EMODnet Biology / VLIZ | Marine mammal sightings | https://doi.org/10.14284/475 | Not checked |
| HELCOM seal data 2016–2021 | HELCOM | Counts and haul-outs of three seal species, as shapefiles | https://metadata.helcom.fi/geonetwork/srv/api/records/6f3204c5-dd3f-497b-b16e-2b092daba924 | CC BY |
| NAMMCO abundance workbook | NAMMCO | Endorsed cetacean estimates per survey, 1987–2018 | https://nammco.no/wp-content/uploads/2021/03/best-abundance-estimate_all-species-_all-surveys_updated140321-gd.xlsx | Not stated |
| PECBMS indices and trends, version 9 | PECBMS | Yearly index and trend per species and country coverage | https://doi.org/10.5281/zenodo.18354395 | CC BY 4.0 |
| Seabirds Count, 2015–2021 | JNCC | About 22,000 colony records for Britain and Ireland | https://data.jncc.gov.uk/data/63f0ea40-485d-46dd-b967-150df90a7b2b/comparative-seabirds-count-dataset-revised-20240708.xlsx | See the resource page |
| Birds Directive Article 12, 2013–2018 | EEA | National bird population sizes and trends, 10 km distribution | https://www.eea.europa.eu/en/datahub/datahubitem-view/96e1b9b1-ee94-4547-ad61-8059df7240bf | See the datahub record |
| UK butterfly trends, 2026 release | JNCC / UKBMS | Species trends from 1976 to 2025 | https://jncc.gov.uk/media/3redsz0q/official-statistic-data-uk-butterfly-abundance-2026-release.xlsx | Not checked |
| Large carnivore distribution 2017–2022/23 | LCIE | 10 km presence of wolf, bear, lynx, wolverine and jackal; distribution, not abundance | https://doi.org/10.5061/dryad.3xsj3txrc | Login needed for download |
| KRILLBASE | British Antarctic Survey | Krill and salp net densities, 1926–2016 | https://doi.org/10.5285/8b00a915-94e3-4a04-a903-dd4956346439 | Not checked |

## URLs and data portals

| Portal | What it offers | URL |
|---|---|---|
| GEO BON EBVs | Official EBV classes, names and definitions | https://geobon.org/ebvs/what-are-ebvs/ |
| GEO BON EBV Data Portal | EBVCube datasets, search and download | https://portal.geobon.org/ |
| BON in a Box | Open pipelines from data to EBVs and indicators | https://boninabox.geobon.org/ |
| EuropaBON EBV Descriptions | Master list of 84 European EBVs | https://github.com/EuropaBON/EBV-Descriptions |
| EBOCC Preparatory Action (INBO) | Scope and EBVs of the 2026–2028 pilot | https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo |
| BMD on CORDIS | Project facts and objectives | https://cordis.europa.eu/project/id/101181294 |
| CBD GBF indicators | Metadata for headline, component and complementary indicators | https://www.gbf-indicators.org/ |
| EEA BISE State of Nature | Habitats Directive Art. 17 results | https://biodiversity.europa.eu/europes-biodiversity/state-of-nature |
| GCOS ECVs | ECV list and requirement pages | https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables |
| GCOS ECV Rationalization | Status of the 2028 list revision | https://gcos.wmo.int/node/24967 |
| WMO OSCAR | Observation requirements and satellite capabilities | https://space.oscar.wmo.int/ |
| CEOS/CGMS ECV and CDR Inventory | Climate data records and gap analyses | https://climatemonitoring.info/ecvinventory/ |
| ESA CCI Open Data Portal | Satellite ECV climate data records | https://climate.esa.int/en/data/ |
| Copernicus Climate Data Store | C3S ECV products | https://cds.climate.copernicus.eu |
| Copernicus Marine Data Store | CMEMS ocean products | https://data.marine.copernicus.eu |
| Copernicus Land Monitoring Service | Land cover, vegetation and water layers | https://land.copernicus.eu |
| GOOS EOVs | EOV list and panels | https://goosocean.org/what-we-do/framework/essential-ocean-variables/ |
| OceanExpert EOV sheets | GOOS specification sheets | https://oceanexpert.org/doclist/168 |
| GOOS BioEco Portal | Biological monitoring programme metadata | https://bioeco.goosocean.org/ |
| EOV Metadata Application | Submission of BioEco programme metadata | https://eovmetadata.obis.org/ |
| OBIS | Marine biodiversity data, mapper and manual | https://obis.org |
| EOV data-management guide | How to publish EOV data to OBIS | https://iobis.github.io/eov-data-management/ |
| OceanOPS GOOS report | Observing network status | https://www.ocean-ops.org/goosreport/ |
| Ocean Best Practices | Searchable methods, including by EOV | https://search.oceanbestpractices.org/ |
| EMODnet Biology | European marine biodiversity data and gridded products | https://emodnet.ec.europa.eu/en/biology |
| Map of Life | Biodiversity indicators, including SHI and SPI | https://mol.org/indicators |
| JRC DOPA | Protected-area indicators, including ProtConn | https://dopa.jrc.ec.europa.eu/dopa/data-and-maps |
| CAPTAIN project | Code, papers and tutorials | https://github.com/captain-project |
| Waterbird Populations Portal | Flyway population sizes, trends and 1% thresholds | https://wpp.wetlands.org/explore |
| PECBMS | Trends of common European birds | https://pecbms.info/trends-and-indicators/species-trends/ |
| HELCOM indicators | Baltic seals, porpoise, waterbirds, salmon and sea trout | https://indicators.helcom.fi |
| EU large carnivores | Population summary for wolf, bear, lynx, wolverine and jackal | https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en |
| ICCAT databases | Tuna and shark catch, effort and size data | https://www.iccat.int/en/accesingdb.html |
| ENETWILD | Harmonised wild mammal density and hunting data | https://enetwild.com/ |

## APIs and web services

| Service | Endpoint | Returns | Access and licence |
|---|---|---|---|
| GEO BON EBV Data Portal API | `https://portal.geobon.org/api/v1/datasets` | JSON list of EBV datasets with class, name, coverage and licence (60 on 21 Dec 2026) | Open, no key; verified |
| GEO BON EBV classes | `https://portal.geobon.org/api/v1/ebv` | JSON list of EBV classes and names | Open |
| ebvcube (R) | `ebv_download()`, `ebv_read()` | Downloads, reads and writes EBVCube netCDF | CRAN, open source |
| ebirdst (R) | `ebirdst_download_status()` | eBird relative-abundance rasters | Free access key |
| GBIF occurrence API | `https://api.gbif.org/v1/occurrence/search` | JSON occurrences and facet counts | Open; record licences apply (endpoint unverified) |
| GBIF occurrence-cube SQL download | `https://api.gbif.org/v1/occurrence/download/request/sql` | Taxon × grid × time cube CSV | Free GBIF account (path unverified) |
| OBIS API v3 | `https://api.obis.org/v3/occurrence` (also `/checklist`, `/dataset`, `/mof`) | JSON marine occurrences, optionally with eMoF | Open, no key (parameters unverified) |
| OBIS occurrence grid | `https://api.obis.org/v3/occurrence/grid/{precision}?scientificname=…&startdate=…&geometry=…` | GeoJSON geohash cells with record counts n | Open, no key; verified 21 Dec 2026 (used by the map and the gap example) |
| NOAA CoastWatch ERDDAP, MUR SST | `https://coastwatch.pfeg.noaa.gov/erddap/griddap/jplMURSST41.csv?analysed_sst[(last)][(52.0):50:(56.0)][(2.0):50:(8.0)]` | CSV (or netCDF, JSON) subsets of the daily 0.01-degree SST analysis | Open, no key; verified 21 Dec 2026 |
| NASA GIBS WMTS | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/{layer}/default/{time}/{tileMatrixSet}/{z}/{y}/{x}.png` | Map tiles of satellite ECV products (SST, chlorophyll, sea ice, land cover, LAI, NDVI) | Open, no key; verified 21 Dec 2026 (used by the map) |
| GBIF maps API | `https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@1x.png?taxonKey=…&style=…` | Occurrence-density map tiles per taxon | Open, no key; verified 21 Dec 2026 (used by the map) |
| EMODnet Seabed Habitats WMS | `https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms` | Seagrass EOV composite and EUSeaMap habitat layers | Open; verified 21 Dec 2026 (used by the map) |
| EMODnet Biology / VLIZ WMS | `https://geo.vliz.be/geoserver/wms` | Gridded benthos abundance product and Marine Regions boundaries | Open; verified 21 Dec 2026 (used by the map) |
| EEA Natura 2000 WMS | `https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer` | Natura 2000 site boundaries | Open; verified 21 Dec 2026 (used by the map) |
| NERC Vocabulary Server | `https://vocab.nerc.ac.uk/collection/EXV/current/` | SKOS terms for essential variables, including EOV identifiers | Open (licence unverified) |
| EMODnet Biology ERDDAP | `https://erddap.emodnet.eu/erddap/` | Gridded and tabular biology products | Open (unverified) |
| ICES DATRAS web service | `https://datras.ices.dk/WebServices/DATRASWebService.asmx` | Trawl haul, length and age records | Open, ICES data policy (unverified) |
| Copernicus Climate Data Store API | `https://cds.climate.copernicus.eu/api` via cdsapi 0.7.7 or later | GRIB, NetCDF or zip ECV products | ECMWF account and token; dataset licence acceptance (path unverified) |
| Copernicus Marine Toolbox | `copernicusmarine` v2 (`subset`, `open_dataset`, `get`, `describe`) | NetCDF or Zarr subsets of CMEMS products | Free registration |
| ESA CCI OpenSearch and THREDDS | `https://archive.opensearch.ceda.ac.uk/opensearch/`; `https://data.cci.ceda.ac.uk/thredds/` | Dataset search; WMS, WCS and OPeNDAP access | Open (endpoints unverified) |
| WMO OSCAR requirements | `https://space.oscar.wmo.int/requirements/view/{id}` | Goal, Breakthrough, Threshold tables per variable | Open web views; programmatic API unverified |
| JRC DOPA REST | `https://rest-services.jrc.ec.europa.eu/services/d6dopa/dopa_42/get_dopa_country_all_inds?format=json` | Country indicators including protconn | Open; version segment changes (unverified) |
| Zenodo REST | `https://zenodo.org/api/records/14043031` and `https://zenodo.org/api/records/10680436` | Record metadata and files (RAM Legacy, EuropaBON templates) | Open; per-record licence |
| GOOS BioEco Portal | None confirmed | Not applicable | No public API found |
| ICES Stock Assessment Database | `https://sag.ices.dk/SAG_API/api/SummaryTable?assessmentKey=22468` (keys from `/StockList?year=2026`) | JSON time series of stock size with interval, recruitment and fishing pressure | Open, no key; verified 23 Dec 2026 |
| ICES DATRAS survey index | `https://datras.ices.dk/WebServices/DATRASWebService.asmx/getIndices?survey=NS-IBTS&year=2025&quarter=1&species=126436` | XML abundance index per age (here North Sea cod) | Open, no key; verified 23 Dec 2026 |
| WoRMS REST | `https://www.marinespecies.org/rest/AphiaRecordsByName/Phocoena%20phocoena?like=false&marine_only=false` | JSON accepted name and AphiaID of marine species | Open; verified 23 Dec 2026 |
| GBIF species match | `https://api.gbif.org/v1/species/match?name=Canis%20lupus` | JSON accepted name and taxon key used by the map | Open, no key; verified 23 Dec 2026 |
| EEA Article 12 map service | `https://bio.discomap.eea.europa.eu/arcgis/rest/services/Article_12/BirdsDirective_ART_12_version_2020_08_public_VM/MapServer` | Reported bird distribution polygons | Open; verified 23 Dec 2026 |

## References

- Belletti, B. et al. (2020). More than one million barriers fragment Europe's rivers. *Nature* 588: 436–441. https://doi.org/10.1038/s41586-020-3005-2
- Bennett, J.R. et al. (2018). Value of information for monitoring decisions under limited budgets. *Journal of Applied Ecology*. https://gilbert.eeb.utoronto.ca/files/2019/11/Bennett_et_al-2018-Journal_of_Applied_Ecology.pdf (title and DOI 10.1111/1365-2664.13132 unverified)
- BirdLife International (2021). *European Red List of Birds*. Publications Office of the European Union. https://doi.org/10.2779/148326
- Bojinski, S., Verstraete, M., Peterson, T.C., Richter, C., Simmons, A., Zemp, M. (2014). The concept of Essential Climate Variables in support of climate research, applications, and policy. *Bulletin of the American Meteorological Society* 95(9): 1431–1443. https://doi.org/10.1175/BAMS-D-13-00047.1
- Bolam, F.C. et al. (2019). Using the value of information to improve conservation decision making. *Biological Reviews*. https://pubs.usgs.gov/publication/70202936
- Brennan, A., Naidoo, R., Greenstreet, L., Mehrabi, Z., Ramankutty, N., Kremen, C. (2022). Functional connectivity of the world's protected areas. *Science* 376(6597). https://vivo.colorado.edu/display/pubid_327643
- Buchwitz, M. (n.d.). GCOS atmosphere breakout v3 (presentation, ESA CCI). https://www.climate.esa.int/documents/1938/Buchwitz_GCOS-Atmos-breakout_v3.pdf
- Buckland, S.T., Anderson, D.R., Burnham, K.P., Laake, J.L., Borchers, D.L., Thomas, L. (2001). *Introduction to Distance Sampling: Estimating Abundance of Biological Populations*. Oxford University Press. https://global.oup.com/academic/product/introduction-to-distance-sampling-9780198509271
- Buschke, F.T., Hagan, J.G., Santini, L., Coetzee, B.W.T. (2021). Random population fluctuations bias the Living Planet Index. *Nature Ecology & Evolution* 5: 1145–1152. https://doi.org/10.1038/s41559-021-01494-0
- CBD (2025). Decision 16/31: Monitoring framework for the Kunming-Montreal Global Biodiversity Framework. CBD/COP/DEC/16/31, adopted 27 February 2025, reissued 3 June 2025. https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf
- CBD (n.d.). GBF Target 3. https://www.cbd.int/gbf/targets/3
- CEOS/CGMS (2026). Space Agencies' Response to the 2022 GCOS Implementation Plan, v1.2 (May 2026). https://ceos.org/document_management/Working_Groups/WGClimate/Documents/Space_Agency_Response_GCOS-IP_2024_v1.2_May2026.pdf
- CEOS/CGMS WGClimate (2024). Coordinated Action Plan 2024 v2. https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_CoordinatedActionPlan_2024_v2.pdf
- CEOS/CGMS WGClimate (2024). ECV-Inventory Gap Analysis Report V1.0. https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_ECV-Inventory_Gap_Analysis_Report_V1.0.pdf
- CEOS/CGMS/GEO (2026). Submission to UNFCCC Earth Information Day 2026. https://unfccc.int/sites/default/files/resource/CEOS_CGMS_GEO_EID%202026.pdf
- Chao, A. (1984). Nonparametric estimation of the number of classes in a population. *Scandinavian Journal of Statistics* 11(4): 265–270. https://www.jstor.org/stable/4615964
- Collen, B., Loh, J., Whitmee, S., McRae, L., Amin, R., Baillie, J.E.M. (2009). Monitoring change in vertebrate abundance: the Living Planet Index. *Conservation Biology* 23(2): 317–327. https://doi.org/10.1111/j.1523-1739.2008.01117.x (DOI not re-verified)
- Cornell Lab of Ornithology: Fink, D. et al. (2025). eBird Status and Trends, Data Version 2023. https://doi.org/10.2173/WZTW8903
- DiMatteo, A. et al. (2022). Mediterranean loggerhead turtle abundance. *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2022.930412
- European Commission (n.d.). Large carnivore populations across Europe. https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en
- Harris, S.J. et al. (2026). *Seabird Population Trends and Causes of Change: 1986–2024*. BTO Research Report 795. https://www.bto.org/sites/default/files/bto-jncc-rspb-seabird-montoring-programme-annual-report-2024.pdf
- ICES (2026). European eel throughout its natural range, advice for 2027. https://doi.org/10.17895/ices.advice.30932042
- ICES/NAFO/NAMMCO (2023). WGHARP report. *ICES Scientific Reports* 5:96. https://nammco.no/wp-content/uploads/2023/10/wgharp2023.pdf
- Kleefstra, R. et al. (2025). *Trends of migratory and wintering waterbirds in the Wadden Sea 1987/1988–2022/2023*. Common Wadden Sea Secretariat. https://stats.sovon.nl/static/publicaties/2025_Migratory_bird_trends.pdf
- NAMMCO (2026). NASS 2024 updates, NAMMCO/33/14. https://nammco.no/wp-content/uploads/2026/03/14_nass-2024-updates_nammco33-2026.pdf
- Owen, K. et al. (2024). A negative trend in abundance and an exceeded mortality limit call for conservation action for the Vulnerable Belt Sea harbour porpoise population. *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2024.1289808
- Paiu, R.-M. et al. (2024). Density and abundance estimates of cetaceans in the Black Sea through aerial surveys (ASI/CeNoBS). *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2024.1248950
- Panigada, S. et al. (2024). The ACCOBAMS survey initiative: the first synoptic assessment of cetacean abundance in the Mediterranean Sea through aerial surveys. *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2023.1270513
- PECBMS (2026). Species trends, 2026 update. https://pecbms.info/trends-and-indicators/species-trends/
- SCOS (2025). *Scientific advice on matters related to the management of seal populations*. Sea Mammal Research Unit. https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf
- Sørensen, I.H., Germain, R.R., Koffijberg, K., van Irsel, J., Madsen, J. (2026). *Population Status and Assessment Report 2026*. EGMP Technical Report 29. https://pure.au.dk/ws/portalfiles/portal/479524047/EGMP_Population_Status_Assessment_Report_2026.pdf
- Tremlett, C.J., Morley, N., Wilson, L.J. (2024). *UK seabird colony counts in 2023 following the 2021–22 outbreak of Highly Pathogenic Avian Influenza*. RSPB Research Report 76. https://files.pca-cpa.org/pcadocs/2024-45/2.%20The%20United%20Kingdom%27s%20Written%20Submission%20-%20Exhibits/Exhibit%20R-0113.pdf
- van der Wel, N., Bombelli, A. (2026). The Global Climate Observing System (GCOS) and the Global Cryosphere Watch (GCW). WGMS General Assembly, Zurich, 18 June 2026 (slides). https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf
- Dornelas, M. et al. (2025). BioTIME 2.0: expanding and improving a database of biodiversity time series. *Global Ecology and Biogeography* 34(5): e70003. https://doi.org/10.1111/geb.70003
- EEA (2026). Common bird index in Europe (indicator). https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe
- EEA and FOEN (2011). Landscape fragmentation in Europe. EEA Report 2/2011. https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download
- EuropaBON (2024). EBV workflow templates (EBV workflow workshop, 22–24 February 2023). Zenodo. https://doi.org/10.5281/zenodo.10680436
- EuropaBON (2024). EBV-Descriptions wiki, Master EBV List. https://github.com/EuropaBON/EBV-Descriptions/wiki
- European Commission (2017). Commission Decision (EU) 2017/848 on good environmental status criteria (not fetched). https://eur-lex.europa.eu/eli/dec/2017/848/oj
- European Commission (2025). Implementing Regulation (EU) 2025/912 on the format of national restoration plans. https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng
- European Union (2024). Regulation (EU) 2024/1991 of 24 June 2024 on nature restoration. https://eur-lex.europa.eu/eli/reg/2024/1991/oj
- Fernández, N., Ferrier, S. et al. (2020). Essential Biodiversity Variables: integrating in-situ observations and remote sensing through modeling. In Cavender-Bares, J., Gamon, J.A., Townsend, P.A. (eds), *Remote Sensing of Plant Biodiversity*. Springer, 485–501. https://doi.org/10.1007/978-3-030-33157-3_18
- Fink, D. et al. (2023). A double machine learning trend model for citizen science data. *Methods in Ecology and Evolution*. https://doi.org/10.1111/2041-210X.14186
- Fiske, I., Chandler, R. (2011). unmarked: an R package for fitting hierarchical models of wildlife occurrence and abundance. *Journal of Statistical Software* 43(10): 1–23. https://doi.org/10.18637/jss.v043.i10
- GCOS (2022). The 2022 GCOS ECVs Requirements (GCOS-245). WMO, Geneva. https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf
- GCOS (2022). The 2022 GCOS Implementation Plan (GCOS-244). WMO, Geneva. https://library.wmo.int/records/item/58104 (record ID unverified)
- GCOS (2025). Decision 7.9.1 of SC-31: update of GCOS-245. https://gcos.wmo.int/sites/default/files/dec_7.9.1_sc-31_update-gcos245.pdf
- GCOS (2026). ECV Rationalization (web page, updated 29 November 2026). https://gcos.wmo.int/node/24967
- GCOS (2026). Essential Climate Variables and ECV requirement pages. https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables
- GCOS and GOOS (2026). Earth Information Day 2026 presentation. https://unfccc.int/sites/default/files/resource/GCOS_GOOS_EID%202026.pdf
- GEO BON (accessed 21 December 2026). What are EBVs? https://geobon.org/ebvs/what-are-ebvs/
- GEO BON (n.d.). EML-EBV metadata profile. https://geobon.org/terms/eml-ebv-profile.html
- GEO BON (n.d., c. 2021–2022). GEO BON indicators for the post-2020 global biodiversity framework. CBD information document. https://www.cbd.int/doc/c/815b/9afa/941a22fc6c8760acbf3ab6a3/geobon-headline-indicators-en.pdf
- Gilles, A. et al. (2023). Estimates of cetacean abundance in European Atlantic waters in summer 2022 from the SCANS-IV aerial and shipboard surveys. Final report. https://tethys.pnnl.gov/publications/estimates-cetacean-abundance-european-atlantic-waters-summer-2022-scans-iv-aerial
- Gilles, A. et al. (2025). Spatial models of cetacean density in European Atlantic waters based on SCANS-IV, summer 2022. https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022
- Giuliani, G. et al. (2020). Essential Variables for Environmental Monitoring: What Are the Possible Contributions of Earth Observation Data Cubes? *Data* 5(4): 100. https://doi.org/10.3390/data5040100
- Gonzalez, A. et al. (2023). A global biodiversity observing system to unite monitoring and guide action. *Nature Ecology & Evolution* 7: 1947–1952. https://doi.org/10.1038/s41559-023-02171-0
- Gonzalez, A. et al. (2026). BON in a Box: an open and collaborative platform for biodiversity monitoring, indicator calculation, and reporting. *BioScience* 76(4): 345–358. https://academic.oup.com/bioscience/article/76/4/345/8424339
- GOOS (2016). GOOS Biology and Ecosystems panel information document for CBD MCBOM-2016. https://www.cbd.int/doc/meetings/mar/mcbom-2016-01/information/mcbom-2016-01-inf-05-en.pdf
- GOOS (2026). EOV Specification Sheet: Marine Mammal Abundance and Distribution, draft v2.1 (June 2026). Sutaria, D., Simmons, S. et al. (eds). https://oceanexpert.org/document/36266
- GOOS (2026). EOV Specification Sheets collection, GOOS-318 to GOOS-334. OceanExpert. https://oceanexpert.org/doclist/168
- GOOS (2026). Essential Ocean Variables (web page). https://goosocean.org/what-we-do/framework/essential-ocean-variables/
- Gregory, R.D. et al. (2005). Developing indicators for European birds. *Philosophical Transactions of the Royal Society B* 360: 269–288. https://doi.org/10.1098/rstb.2004.1602 (DOI not re-verified)
- Hedley, S.L., Buckland, S.T. (2004). Spatial models for line transect sampling. *Journal of Agricultural, Biological, and Environmental Statistics* 9(2): 181–199. https://doi.org/10.1198/1085711043578 (DOI not re-verified)
- Hughes, A.C. et al. (2021). Sampling biases shape our view of the natural world. *Ecography* 44: 1259–1269. https://doi.org/10.1111/ecog.05926
- INBO (2026). Preparatory Action project for an EU Biodiversity Observation Coordination Centre (EBOCC), EC-ENV/2025/OP/0021. https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo
- INBO (n.d.). Design of data and indicator robustness measures. https://www.vlaanderen.be/inbo/publicaties/design-of-data-and-indicator-robustness-measures
- Isaac, N.J.B. et al. (2020). Data integration for large-scale models of species distributions. *Trends in Ecology & Evolution* 35(1): 56–67. https://doi.org/10.1016/j.tree.2019.08.006
- Jaeger, J.A.G. (2000). Landscape division, splitting index, and effective mesh size: new measures of landscape fragmentation. *Landscape Ecology* 15: 115–130. https://doi.org/10.1023/A:1008129329289 (DOI not re-verified)
- Jetz, W., McGeoch, M.A., Guralnick, R. et al. (2019). Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3: 539–551. https://doi.org/10.1038/s41559-019-0826-1
- JPL MUR MEaSUREs Project (2015). GHRSST Level 4 MUR Global Foundation Sea Surface Temperature Analysis, version 4.1. PO.DAAC. https://doi.org/10.5067/GHGMR-4FJ04
- Junker, J., Beja, P., Brotons, L. et al. (2023). D4.1 List and specifications of EBVs and EESVs for a European wide biodiversity observation network. *ARPHA Preprints* 4: e102530. https://doi.org/10.3897/arphapreprints.e102530
- Kissling, W.D. et al. (2026). Building the backbone for Europe's biodiversity monitoring. *Nature Reviews Biodiversity*. https://doi.org/10.1038/s44358-026-00140-6
- Kissling, W.D., Ahumada, J.A., Bowser, A. et al. (2018). Building essential biodiversity variables (EBVs) of species distribution and abundance at a global scale. *Biological Reviews* 93(1): 600–625. https://doi.org/10.1111/brv.12359
- Landau, V.A., Shah, V.B., Anantharaman, R., Hall, K.R. (2021). Omniscape.jl: Software to compute omnidirectional landscape connectivity. *Journal of Open Source Software* 6(57): 2829. https://doi.org/10.21105/joss.02829
- Lehmann, A. et al. (2020). Towards integrated essential variables for sustainability. *International Journal of Digital Earth* 13(2): 158–165. https://doi.org/10.1080/17538947.2019.1636490
- Leung, B., Hargreaves, A.L., Greenberg, D.A. et al. (2020). Clustered versus catastrophic global vertebrate declines. *Nature* 588: 267–271. https://doi.org/10.1038/s41586-020-2920-6
- Lindstrom, E., Gunn, J., Fischer, A., McCurdy, A., Glover, L.K. (2012). A Framework for Ocean Observing. UNESCO, IOC/INF-1284. https://www.jodc.go.jp/jodcweb/info/ioc_doc/INF/211260e.pdf
- Map of Life (2022). Map of Life indicators adopted in UN biodiversity framework (blog). https://www.mol.org/press-media/blog/map-of-life-indicators-adopted-in-un-biodiversity-framework
- Martín Míguez, B., Heslop, E., Bax, N. et al. (2026). GOOS Essential Ocean Variables: the backbone of a sustained and evolving global ocean observing system. *Frontiers in Marine Science* 13: 1737002. https://doi.org/10.3389/fmars.2026.1737002
- Masó, J., Serral, I., Domingo-Marimon, C., Zabala, A. (2020). Earth observations for sustainable development goals monitoring based on essential variables and driver-pressure-state-impact-response indicators. *International Journal of Digital Earth* 13(2): 217–235. https://doi.org/10.1080/17538947.2019.1576787
- Maxwell, S.L. et al. (2015). How much is new information worth? Evaluating the financial benefit of resolving management uncertainty. *Journal of Applied Ecology* 52: 12–20. https://pubs.usgs.gov/publication/70138833
- Meyer, C., Kreft, H., Guralnick, R., Jetz, W. (2015). Global priorities for an effective information basis of biodiversity distributions. *Nature Communications* 6: 8221. https://doi.org/10.1038/ncomms9221
- Miller, D.L. et al. (2013). Spatial models for distance sampling data: recent developments and future directions. *Methods in Ecology and Evolution* 4: 1001–1010. https://doi.org/10.1111/2041-210X.12105 (DOI not re-verified)
- Miloslavich, P., Bax, N.J., Simmons, S.E. et al. (2018). Essential ocean variables for global sustained observations of biodiversity and ecosystem changes. *Global Change Biology* 24(6): 2416–2433. https://doi.org/10.1111/gcb.14108
- Moersberger, H. et al. (2024). Biodiversity monitoring in Europe: User and policy needs. *Conservation Letters* 17(5): e13038. https://doi.org/10.1111/conl.13038
- Morán-Ordóñez, A., Blasi, M., Santana, J., Beja, P. et al. (2026). Europe's bottlenecks to the operationalisation of Essential Biodiversity Variables for Environmental Policy Support. Springer Nature journal (ISSN 2731-4243). https://doi.org/10.1038/s44185-026-00147-4 (JRC147547: https://publications.jrc.ec.europa.eu/repository/handle/JRC147547)
- Muller-Karger, F.E., Miloslavich, P., Bax, N.J. et al. (2018). Advancing marine biological observations and data requirements of the complementary Essential Ocean Variables (EOVs) and Essential Biodiversity Variables (EBVs) frameworks. *Frontiers in Marine Science* 5: 211. https://doi.org/10.3389/fmars.2018.00211
- Navarro, L.M. et al. (2017). Monitoring biodiversity change through effective global coordination. *Current Opinion in Environmental Sustainability* 29: 158–169. https://doi.org/10.1016/j.cosust.2018.02.005
- Newbold, T. et al. (2016). Has land use pushed terrestrial biodiversity beyond the planetary boundary? A global assessment. *Science* 353: 288–291. https://doi.org/10.1126/science.aaf2201
- OSPAR Commission (2023). Seal abundance and distribution (Common Indicator M-3), Quality Status Report 2023. https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/
- Ovaskainen, O. et al. (2017). How to make more out of community data? A conceptual framework and its implementation as models and software. *Ecology Letters* 20: 561–576. https://doi.org/10.1111/ele.12757 (DOI not re-verified)
- Pereira, H.M., Ferrier, S., Walters, M. et al. (2013). Essential Biodiversity Variables. *Science* 339(6117): 277–278. https://doi.org/10.1126/science.1229931
- Proença, V. et al. (2017). Global biodiversity monitoring: From data sources to Essential Biodiversity Variables. *Biological Conservation* 213: 256–263. https://doi.org/10.1016/j.biocon.2016.07.014
- RAM Legacy Stock Assessment Database (2024). Version 4.66, assessment-only. Zenodo. https://doi.org/10.5281/zenodo.14043031
- Reyers, B. et al. (2017). Essential Variables help to focus Sustainable Development Goals monitoring. *Current Opinion in Environmental Sustainability* 26–27: 97–105. https://doi.org/10.1016/j.cosust.2017.05.003
- Royle, J.A. (2004). N-mixture models for estimating population size from spatially replicated counts. *Biometrics* 60: 108–115. https://doi.org/10.1111/j.0006-341X.2004.00142.x (DOI not re-verified)
- Santana, J., Porto, M., Morán-Ordóñez, A. et al. (2025). Large Biodiversity Monitoring Gaps Remain Across Europe. *Conservation Letters* 18(5): e13134. https://doi.org/10.1111/conl.13134
- Saura, S., Bertzky, B., Bastin, L., Battistella, L., Mandrici, A., Dubois, G. (2018). Protected area connectivity: Shortfalls in global targets and country-level priorities. *Biological Conservation* 219: 53–67. https://doi.org/10.1016/j.biocon.2017.12.020
- Saura, S., Pascual-Hortal, L. (2007). A new habitat availability index to integrate connectivity in landscape conservation planning: comparison with existing indices and application to a case study. *Landscape and Urban Planning* 83(2–3): 91–103. https://doi.org/10.1016/j.landurbplan.2007.03.005 (DOI not re-verified)
- Schmeller, D.S. et al. (2017). An operational definition of essential biodiversity variables. *Biodiversity and Conservation* 26: 2967–2972. https://doi.org/10.1007/s10531-017-1386-9
- Schmucki, R. et al. (2016). A regionally informed abundance index for supporting integrative analyses across butterfly monitoring schemes. *Journal of Applied Ecology* 53: 501–510. https://doi.org/10.1111/1365-2664.12561 (DOI not re-verified)
- Silvestro, D., Goria, S., Sterner, T., Antonelli, A. (2022). Improving biodiversity protection through artificial intelligence. *Nature Sustainability* 5: 415–424. https://doi.org/10.1038/s41893-022-00851-6 (preprint with monitoring results: https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)
- Skidmore, A.K. et al. (2021). Priority list of biodiversity metrics to observe from space. *Nature Ecology & Evolution* 5: 896–906. https://doi.org/10.1038/s41559-021-01451-x
- van Swaay, C. et al. (2025, 2026). EU Grassland Butterfly Index 1991–2023 and 1991–2024, technical reports. Zenodo. https://zenodo.org/records/17174718 and https://zenodo.org/records/18414228
- Umweltbundesamt (2026). EU Biodiversity Observation Coordination Center (EBOCC), news of 10 February 2026. https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center
- Ward, M. et al. (2020). Just ten percent of the global terrestrial protected area network is structurally connected via intact land. *Nature Communications* 11: 4563. https://doi.org/10.1038/s41467-020-18457-x
- WWF (2024). Living Planet Report 2024 press release: wildlife population sizes decline 73% on average. https://www.worldwildlife.org/news/press-releases/wildlife-population-sizes-decline-73-on-average-but-tiger-elephant-turtle-and-tuna-recoveries-offer-hope/
