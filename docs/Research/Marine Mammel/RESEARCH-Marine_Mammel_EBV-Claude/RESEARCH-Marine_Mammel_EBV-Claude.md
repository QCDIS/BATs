# Turn five BMD EBVs into tiered products

The prioritised EBVs can be delivered, but each EBV can be built to a different standard, and the clearest contribution BMD can make is to state that standard openly. The Species Abundance EBV is defined by GEO BON as a **"predicted count of individuals over contiguous spatial and temporal units"** ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). That makes it a model output with uncertainty attached, not a table of survey counts. Its resolution is meant to match the available evidence and an acceptable level of uncertainty ([Jetz et al. 2019](https://www.doi.org/10.1038/S41559-019-0826-1)), which is the colleague's "accuracy depending on data availability" idea in its original form. For marine mammals, **harbour and grey seals are the right first target**. OSPAR M-3, HELCOM's quantitative seal indicators, annual national counts and new 5 km at-sea density maps already exist for the Northwest European Shelf. EuropaBON, by contrast, templated marine mammals only as a *distribution* EBV and reported no EU-level integration of the data ([EuropaBON templates](https://zenodo.org/records/10680436)). The existing BATs match the marine EBVs (seagrass, benthic invertebrates) well, are weak on abundance, and do not cover terrestrial connectivity or freshwater habitats at all. One cross-cutting "gap and accuracy layer" would connect them. It would give every EBV a data tier and an uncertainty map, and that map can feed BAT-CAPTAIN to ask where new monitoring would change decisions most. This report separates verified facts (cited), repo facts (checked in `C:/DockerShare/BATs` on 18 Dec 2026), and proposals (labelled as such).

## Species Abundance demands modelled, wall-to-wall counts with uncertainty

**Verified.** GEO BON lists **6 EBV classes and 21 EBV names**. "Species abundances" sits in the Species populations class alongside "Species distributions", which is defined as occurrence *probability* over the same contiguous units ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). The wording comes from Jetz et al. (2019). That paper describes a space–time–species "cube" whose resolution is "adjusted to represent available evidence and acceptable levels of uncertainty". It says sparse raw data are overcome by models and remotely sensed covariates that give predictions "contiguous in space and time and global in extent" ([Jetz et al. 2019](https://www.doi.org/10.1038/S41559-019-0826-1)). It also notes that abundance is much harder to deliver than distribution. The definition sets **no fixed grain or time step**. GEO BON's exchange format is the EBVCube netCDF (CF 1.8/ACDD 1.3, dimensions lon × lat × time × entity), built with the `ebvcube` R package and published on the EBV Data Portal. Its metadata require a valid `ebv_class`/`ebv_name` pair, a domain and an ISO 8601 temporal resolution. **It has no dedicated uncertainty slot**, so uncertainty is normally stored as an extra metric ([ebvcube refman](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)).

At European level, EuropaBON first identified **70 policy-relevant EBVs** and ran a 297-page workflow-template exercise ([EuropaBON templates](https://zenodo.org/records/10680436)). Its 2026 roadmap expands the backbone to **84 EBVs** and proposes a European Biodiversity Observation Coordination Centre ([UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)). Four of BMD's five priorities match EuropaBON template names exactly or nearly: connectivity of terrestrial ecosystem habitat types, ecosystem distribution of marine seagrass habitats, and ecosystem distribution of freshwater EUNIS habitats. "Community composition of benthic invertebrates" corresponds only loosely to EuropaBON's "Species distributions of benthic marine invertebrates" and the freshwater "EQR of benthic invertebrates". EuropaBON has abundance templates for birds, fishes, butterflies and selected terrestrial mammals, but **no "Species abundances of marine mammals" template** ([EuropaBON templates](https://zenodo.org/records/10680436)).

**Inference.** Two consequences follow. First, OSPAR haul-out counts are *inputs* to the EBV. The EBV is the modelled, gridded or unit-wide predicted count, and every value should carry an SD or credible interval. Second, a BMD marine mammal abundance EBV fills a gap EuropaBON left open, and it is a *regional realisation* of a global EBV, which should be declared in the cube metadata (spatial scope = regional). A practical encoding is one EBVCube per EBV, with metrics `abundance_mean`, `abundance_sd` (or lower and upper CI) and a categorical `data_tier`, and with entities = species. This stays inside the standard because metrics are free-form.

## Seals are the tractable first marine mammal abundance EBV

**Verified, OSPAR.** M-3 "Seal Abundance and Distribution" covers harbour seal (*Phoca vitulina*) and grey seal (*Halichoerus grypus*). It is based on haul-out counts, with harbour seals counted in the August moult, assessed by coastal Assessment Units (AUs) against a **1992 baseline** ([OSPAR IA2017 M3](https://oap.ospar.org/en/ospar-assessments/intermediate-assessment-2017/biodiversity-status/marine-mammals/seal-abundance-and-distribution/)). The QSR 2023 version extended coverage to Region II and the whole of Region III ([OSPAR M3 QSR 2023](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/)). The QSR 2023 verdict is that **"the status of seals and small toothed cetaceans is not good"**. Confidence is medium in the Greater North Sea and low in the Celtic Seas and Bay of Biscay/Iberian Coast because data are limited ([OSPAR QSR 2023 state](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)). Grey seals were largely increasing and harbour seals mixed, with declines in some AUs. M-5 grey seal pup production is a secondary proxy, and its Arctic Waters coverage is Iceland only, where pup production is falling ([OSPAR M5](https://oap.ospar.org/en/versions/2336-en-1-0-0-grey-seal-pup-production/)). The UK used M-3 for its 2024 MSFD GES assessment ([Cefas MOAT](https://moat.cefas.co.uk/biodiversity-food-webs-and-marine-protected-areas/seals/abundance-and-distribution/)).

**Verified, HELCOM and national series.** HELCOM HOLAS 3 is more quantitative than OSPAR, and it is a ready template for an EBV with explicit accuracy. Grey seals had about **42,000 counted, giving about 60,000 at a 70% haul-out fraction**. The Limit Reference Level is 10,000. Growth of 5.1%/yr was tested against a 7%/yr threshold with Bayesian 80% support, so the trend fails GES ([HELCOM grey seal](https://indicators.helcom.fi/indicator/grey-seal-abundance)). All harbour seal units fail GES ([HELCOM harbour seal](https://indicators.helcom.fi/indicator/harbour-seal-abundance/)). Yet Estonia's 2024 MSFD report states that grey seals achieve GES ([WISE Marine EE](https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ee/bal/d1.2/art8-2024/@@view-report-data-2024)), a national/regional inconsistency that a transparent EBV would expose. In the UK, SCOS 2025 estimates **36,956 harbour seals (95% CI 30,236–49,274)**, about 16% below the previous composite, using a haul-out proportion of 0.72 (CI 0.54–0.88). All SMUs with more than 250 harbour seals are declining or depleted, while grey seal pup production reached a record 79,122. SCOS also warns that reduced funding may cut survey frequency ([SCOS 2025](https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf)). The Wadden Sea moult count was stable at about 23,954 in 2025 ([CWSS](https://waddensea-worldheritage.org/news/high-numbers-harbour-seal-pup-wadden-sea-despite-long-term-population-decline)). Irish harbour seals rose about 37% since 2003 ([NPWS IWM 158](https://www.npws.ie/sites/default/files/publications/pdf/IWM158.pdf)). Crucially, Carter et al. (2026) model **at-sea density at 5 km for the whole Northwest European Shelf** from 842 tagged seals, scaled to ICES haul-out counts, excluding Norway ([Carter et al. 2026](https://doi.org/10.1111/1365-2664.70236)).

**Verified, alternatives.** Cetaceans have DSM density surfaces that already match the "contiguous units" wording. The latest are SCANS-IV 2022 ([Gilles et al. 2025](https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022)) and the ACCOBAMS 2018 survey ([ASI](https://accobams.org/main-activites/accobams-survey-initiative-2/asi-preliminary-results/)), but they are repeated only about once a decade. The Mediterranean monk seal is small and fragmented, with published estimates ranging from about 450–600 mature individuals to about 800–1,000 animals ([IUCN](https://iucn.org/node/45893?language=fr)).

**Proposal.** Focus on *P. vitulina* and *H. grypus* as the "species group", with harbour porpoise as the second entity once a decadal time step is accepted. Treat the monk seal as a site-level population-size product rather than a gridded EBV. Build the production chain in five steps:

1. Collect per-AU, per-year counts (moult counts; pup production plus August counts for grey seals) from ICES WGMME, the HELCOM Seal Expert Group, TSEG/CWSS, SCOS, NPWS and IMR.
2. Correct the counts with telemetry-derived haul-out fractions.
3. Fit a Bayesian state-space trend model per AU, which fills in years without surveys.
4. Spread the abundance at sea with the Carter et al. usage maps.
5. Propagate all three sources of uncertainty into per-cell and per-AU intervals.

Each AU result should then be reported OSPAR-style: decline, stable, increase, or "inconclusive" when the interval spans the threshold. The 10 km ETRS89 Art. 17 grid ([data.gov.ie](https://data.gov.ie/dataset/seal-distribution)) is a natural output grid because Member States reuse it for Habitats Directive reporting. **Unverified:** the exact M-3 numeric threshold. Recollection and truncated excerpts point to a decline of more than 25% since baseline, possibly with an annual-rate clause, but OSPAR pages returned HTTP 403. Check the CEMP guideline ([OSPAR doc 38980](https://www.ospar.org/documents?v=38980)) before quoting it. Also unverified: whether the Carter et al. grids are openly deposited, and whether a harmonised open per-site count dataset exists. None was found, and this is the main data-access risk.

## Four habitat and community EBVs sit at very different maturity levels

**Seagrass (verified).** The best pan-European baseline is EMODnet's **2023 seagrass EOV composite**. It merges EMODnet survey maps with UNEP-WCMC v7.1, is updated irregularly, and its polygon layer is labelled "work in progress" ([EMODnet record](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5)). Sentinel-2 mapping of *Posidonia oceanica* reaches **~72% overall accuracy against 2,480 field points down to 25 m** ([Traganos et al. 2022](https://www.frontiersin.org/articles/10.3389/fmars.2022.871799)). About a third of Europe's seagrass area has been lost ([de los Santos et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699)), and OSPAR lists Zostera beds as threatened and/or declining ([OSPAR](https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds)). Seagrass is Group 1 of the Nature Restoration Regulation's marine Annex II ([Seas At Risk guidance](https://seas-at-risk.org/wp-content/uploads/2025/12/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf)), so Member States need baseline extent and condition. None of the existing products is a wall-to-wall time series, and optical remote sensing fails in turbid North Sea and Baltic waters.

**Benthic invertebrates (verified).** "Community composition" is a GEO BON class covering community abundance and taxonomic, trait and interaction diversity ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). Several ready sources exist. EMODnet Biology publishes a reproducible gridded **North Sea–Baltic macrobenthos abundance product** ([EMODnet 6648](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648)). HELCOM's BQI covers the open sea above the halocline ([HELCOM](https://indicators.helcom.fi/indicator/soft-bottom-macrofauna)). OSPAR BH2 lacks agreed regional thresholds, and its results are not comparable across Regions ([OSPAR BH2](https://oap.ospar.org/en/versions/2569-en-1-0-0-condition-benthic-habitat/)). ARMS-MBON, now part of EMO BON, adds standardised hard-bottom metabarcoding ([Daraghmeh et al. 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969632/)). COI-based AMBI tracks morphology-based AMBI reasonably well ([Aylagas et al. 2016](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2016.00096/full)). By contrast, Mediterranean offshore and Black Sea benthic assessments remain largely qualitative or "not assessed" because data are lacking ([WISE Marine](https://water.europa.eu/marine/europe-seas/biodiversity/benthic-habitats)).

**Freshwater habitats (verified).** EuropaBON's matching EBV is "Ecosystem distribution of freshwater EUNIS Habitats". It sits beside a separate "River connectivity/free river flow" EBV ([EuropaBON wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Freshwater-Ecosystem-structure)). Inputs exist: the Copernicus HRL Water & Wetness at 10 m (the 2018 edition is flagged obsolete), EU-Hydro, JRC Global Surface Water, and **GLWD v2 with 33 wetland classes at ~500 m** ([Lehner et al. 2025](https://essd.copernicus.org/articles/17/2277/2025/)). A CLMS comparison shows these products **disagree materially on water extent** ([CLMS validation](https://land.copernicus.eu/en/technical-library/comparative-validation-of-surface-water-products/@@download/file)), and that disagreement is itself a usable uncertainty layer. AMBER records about 630,000 river barriers, more than a third of barriers go unrecorded, and the true total is over 1 million ([Belletti et al. 2020](https://www.nature.com/articles/s41586-020-3005-2)). The NRR targets **25,000 km of free-flowing rivers by 2030** ([EC NRR](https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en)).

**Terrestrial connectivity (verified).** The BMD name matches the EuropaBON list word for word ([EuropaBON wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure)), but GEO BON has no separate connectivity EBV. The policy-grade indicator is **ProtConn**, which is based on Probability of Connectivity and Equivalent Connected Area at a 10 km dispersal distance, hosted by JRC DOPA, and approved as a component indicator for GBF Target 3 ([CBD Target 3](https://www.cbd.int/gbf/targets/3); [JRC107478](https://publications.jrc.ec.europa.eu/repository/handle/JRC107478)). EEA's effective mesh size is the standard fragmentation indicator ([EEA Report 2/2011](https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download)). EuropaBON's connectivity template has **almost empty data-collection and "estimation and uncertainty" cells** ([EuropaBON templates](https://zenodo.org/records/10680436)), which makes it the least mature priority and the most open to a methodological contribution. **Unverified:** the official EuropaBON per-EBV definition, metric and grain for connectivity and for freshwater habitats. The wiki pages redirected, and they should be read from the cloned wiki before any specification is fixed.

## What the BATs already supply, and what must be built

**Repo facts (checked 18 Dec 2026).**

*BAT-SDM_MPAEU*
- Published MPA Europe SDMs with ensembles exist for every focal species: *Zostera marina* (931 fitting points), *Z. noltei* (738), *Posidonia oceanica* (1,129) and *Cymodocea nodosa* (439); *Phoca vitulina* (624), *Halichoerus grypus* (523) and *Monachus monachus* (125); *Phocoena phocoena* (594) and *Tursiops truncatus* (6,144). Each covers all 11 scenarios (`src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv`).
- The AOI set includes the OSPAR maritime area and Regions I–V, but **no OSPAR seal Assessment Units** (`src/BAT-SDM_MPAEU/data/aoi/aois.csv`).

*BAT-Viewer*
- It already queries EMODnet `seagrass_eov_poly_2025` as NRR Group 1 evidence and maps OSPAR "Zostera beds" and "Cymodocea meadows" to that group (`src/BAT-Viewer/policy_modules.py`).

*BAT-Policy*
- It has a data-dependent confidence rule. **High** means an ensemble, at least 100 fitting records and all SSPs agreeing on the direction of change. **Low** means fewer than 30 records, or no suitable habitat today. **Medium** is everything else (`src/BAT-Policy/README.md`).

*BAT-CAPTAIN*
- It applies pretrained CAPTAIN policies to SDM-derived planning units, with random, greedy and complementarity baselines.
- It has an `--uncertainty` draw that thins presences in each replicate.
- It has **no connectivity term**. The upstream simulator in `src/BIO-captain-project-main` models dispersal only inside its simulated environment (`src/BAT-CAPTAIN/README.md`).

*BAT-temporal_trends*
- It reads abundance from `individualCount`/`organismQuantity`.
- It gives Mann-Kendall/Sen trends and turnover.

*BAT-eDNA_PEMA*
- Its detections are presence/absence with classifier confidence, not abundance.

*Freshwater*
- No maintained freshwater or terrestrial BAT exists. `src/Example-BMD-freshwater_sdm_IAS` is an example only.

**Proposal: mapping table.** Tier numbering used throughout (a BMD proposal, not an established standard):

- **Tier 1:** structured survey data integrated in a model with quantified intervals.
- **Tier 2:** opportunistic occurrences or remote sensing plus a model, with bootstrap or ensemble spread.
- **Tier 3:** proxy only (habitat map or suitability), flagged as a monitoring gap.

| EBV | Definition source | Key data | Policy hook | Feasible accuracy tier now | BAT support (existing) | Gaps / new components |
|---|---|---|---|---|---|---|
| Species abundance of marine mammals (seals) | GEO BON "Species abundances" ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)); no EuropaBON abundance template | OSPAR M-3/M-5, HELCOM SEG database, SCOS, CWSS, NPWS, IMR counts; Carter et al. 2026 5 km at-sea maps; SCANS-IV DSMs for porpoise | OSPAR M-3, HELCOM seal indicators, MSFD D1C2, HD Art. 17 (Annex II/V) | Tier 1 for UK, Wadden Sea and Baltic; Tier 2 for Norway, Ireland and France; Tier 3 for Iberia and the Mediterranean (monk seal) | SDM_MPAEU: distribution for both seals, porpoise and bottlenose dolphin (distribution, not abundance). temporal_trends: count trends from opportunistic OBIS/GBIF records. Viewer/Policy: site context | Count ingestion, seal AU polygons, a state-space trend model with haul-out correction, at-sea allocation, an OSPAR "inconclusive" rule, EBVCube output. M-3 threshold unverified; open count data not found |
| Ecosystem distribution of marine seagrass habitats | EuropaBON template (exact name) | EMODnet 2023 EOV composite, Telesca 2015 and Traganos 2022 Posidonia maps, OBIS/GBIF points | NRR Annex II Group 1, OSPAR Zostera beds, HD 1120*, MSFD D6 | Tier 2 (composite + SDM ensemble); Tier 1 locally in clear Mediterranean water via Sentinel-2 | SDM_MPAEU: four seagrass species with ensembles. Viewer: EMODnet seagrass layer. habitat_diversity: EUSeaMap substrate/biozone mask and confidence. Policy: Art. 17 tables | Fuse polygons, SDM and points into one extent map using EUSeaMap's minimum-of-components confidence; read the MPA Europe habitat rasters (linked but not read today); optional Sentinel-2 classifier; extent-change series |
| Community composition of benthic invertebrates | GEO BON Community composition class; EuropaBON frames it as marine distribution and freshwater EQR, so BMD needs its own specification | EMODnet 6648 grid, HELCOM BQI, OSPAR BH2, ARMS-MBON/EMO BON, OBIS event data | MSFD D1/D6, WFD | Tier 1 North Sea–Baltic; Tier 2 Atlantic shelf/Med; Tier 3 deep sea and Black Sea | temporal_trends: richness, turnover, winners/losers by group. eDNA_PEMA: COI/18S composition and beta diversity. habitat_diversity: EUNIS stratification. SDM_MPAEU: stacked SDMs | Sample-coverage and bias screening, bootstrapped CIs on composition and turnover, benthic filter, JSDM or spatiotemporal model, AMBI/BQI-type outputs |
| Distribution of freshwater habitats | EuropaBON "Ecosystem distribution of freshwater EUNIS Habitats" | HRL Water & Wetness, EU-Hydro, JRC GSW, GLWD v2, AMBER barriers, WISE WFD | WFD, HD Annex I 3xxx/7xxx, NRR Art. 9 (rivers) | Tier 2 for extent (product agreement as uncertainty); Tier 3 for EUNIS typology | None maintained; freshwater SDM example; LIST `eu_directives.csv` holds terrestrial and freshwater taxa | New freshwater BAT: extent fusion, EUNIS/Annex I crosswalk, river-network connectivity (shared with the connectivity module) |
| Connectivity of terrestrial ecosystem habitat types | EuropaBON template (exact name); no GEO BON equivalent | CLC+/HRLs, EEA ecosystem-type map, protected-area layers | GBF Target 3 (ProtConn), Biodiversity Strategy corridors, NRR | Structural (effective mesh) ready to compute; functional (PC/ECA) as Tier 2 with dispersal-distance sensitivity | CAPTAIN: planning-unit and budget machinery only | Graph-connectivity module (PC/ECA/ProtConn at several dispersal distances); uncertainty from dispersal sensitivity and habitat-map thematic accuracy; connectivity term in CAPTAIN |

## Gap maps, accuracy tiers and CAPTAIN form one workflow

**Verified foundations.** EuropaBON already quantified, for 48 EBVs, how far transnational monitoring falls short of continent-wide needs, and found wide variation between countries ([Santana et al. 2025](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf)). Several operational systems already grade confidence by data:

- EUSeaMap assigns each habitat cell the **minimum** confidence of its input descriptors ([EMODnet SH 2021](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf)).
- OSPAR calls a result "inconclusive" when the interval spans the threshold ([OSPAR M3](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/)).
- b3gbi adds cube-level bootstrap CIs to indicators ([b3gbi vignette](https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html)).
- Integrated SDMs combine presence-only, presence–absence and count data, each through its own observation submodel ([Isaac et al. 2020](https://nora.nerc.ac.uk/id/eprint/526349/)). This is the method route by which an EBV's accuracy rises as better data arrive.

CAPTAIN models monitoring explicitly. Against random protection, full recurrent monitoring protected about **35% more species**, presence-only "citizen-science" monitoring about 32% more, and identification errors up to 20% had only a marginal effect ([Silvestro et al. preprint](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)). Two caveats apply. Those gains come from simulations, and the simulator targets sessile organisms. No published CAPTAIN application optimises *monitoring* allocation, and its connectivity handling is implicit, through dispersal only. prioritizr, by contrast, has explicit symmetric and asymmetric connectivity penalties ([prioritizr](https://search.r-project.org/CRAN/refmans/prioritizr/html/add_connectivity_penalties.html)).

**Proposal.** One small cross-cutting module, either a new BAT or part of BAT-Policy, would do four things:

1. Encode each EBV's requirements: grain, revisit interval, taxa and measurement type.
2. Compute per-unit coverage and bias metrics from OBIS/GBIF cubes and structured series. Units are MSFD subregions, OSPAR AUs and Natura 2000 sites.
3. Assign a tier by generalising the BAT-Policy confidence rule.
4. Write `ebv_gap_matrix.csv` and an uncertainty GeoTIFF.

The uncertainty map *is* the monitoring-gap map: high-SD, high-policy-value cells are where monitoring is missing. CAPTAIN then answers two questions. Run it with degraded inputs (presence-only instead of abundance, sparse instead of full) and the difference shows the **value of information** of each tier, that is, which gaps actually change conservation decisions. Feed connectivity layers (ECA, or circuit current density) to it as features or as a reward bonus, then benchmark against prioritizr with connectivity penalties on the same inputs. For seals, at-sea usage maps can weight planning units, which links the abundance EBV to spatial prioritisation. For rivers, "which barriers to remove under a budget" fits NRR Art. 9, but it needs a dendritic network simulator that CAPTAIN's grid does not provide.

## Initial thoughts for the reply to the BMD colleague

*(Proposals, ready to paste with light editing.)*

1. **Seals first, as "Change in seal abundance".** Use harbour and grey seal as the species group and OSPAR AUs as reporting units. Correct counts with haul-out fractions, fit a Bayesian trend per AU, and spread abundance at sea with the 2026 NWES 5 km maps. Report OSPAR-style (declining / stable / increasing / inconclusive) with intervals. Add harbour porpoise from SCANS later, and handle the monk seal at site level. The main risk is access to harmonised per-site counts; we should ask ICES WGMME and the HELCOM Seal Expert Group early.
2. **Yes to "EBVs with accuracy depending on data availability".** This is exactly what the GEO BON definition intends. Propose three tiers (structured survey + model; opportunistic + model; proxy only), carried as a `data_tier` metric next to mean and SD in each EBVCube, with EUSeaMap's conservative minimum-of-inputs rule when combining sources.
3. **Gap identification falls out of step 2.** Per-unit uncertainty and data-support maps, plus an EBV × requirement × reporting-unit matrix, give the monitoring gaps directly. EuropaBON's 2025 gap paper is the framing to cite.
4. **Seagrass and benthos are the quick wins.** Existing BATs already provide SDM ensembles for all four seagrass species, the EMODnet seagrass layer and benthic composition/turnover tools. New work is fusion and an uncertainty layer, not new modelling.
5. **Connectivity plus CAPTAIN is a good research demonstrator, but needs new inputs.** We have no terrestrial or freshwater habitat module yet. Proposed demonstrator: compute PC/ECA (ProtConn-style) at several dispersal distances, feed it to CAPTAIN, compare with prioritizr, and use CAPTAIN's monitoring settings to estimate the value of each EBV tier. This would be novel: no published CAPTAIN work optimises monitoring or uses explicit connectivity.
6. **Freshwater habitats need a new BAT.** It could reuse the river-network connectivity code with NRR Art. 9 (25,000 km free-flowing rivers) as the policy hook.
7. **Packaging.** Publish outputs as EBVCube netCDF, and as BON in a Box-style pipelines with intermediate outputs, to align with GEO BON review expectations.

**Open checks before committing:** the exact M-3 threshold (CEMP guideline); the EuropaBON per-EBV specifications for connectivity, freshwater and benthic composition; whether BMD's own MS documents fix grains or time steps; and the licensing of the Carter et al. grids and the national seal counts.

## Conclusion

The five priorities are not one kind of task. Seals need a new *abundance model* on top of mature counts. Seagrass and benthos need *fusion and uncertainty* on top of data and BAT capability that already exist. Connectivity and freshwater need *new inputs and a new module* before any EBV can be computed. Making the data tier an explicit, per-cell metric turns all five into one deliverable family, and it makes gap identification a by-product rather than a separate study.

The most distinctive idea is to use CAPTAIN not to choose protected areas but to price information: to ask which tier upgrade, in which unit, changes decisions most. That links EBV production, monitoring design and policy targets (OSPAR M-3, NRR, GBF Target 3) in a way no source reviewed here has yet done. It should be presented as a research proposal, not a validated method.

## Abbreviations

Abbreviations used in this report and in the interactive map, in alphabetical order.

| Abbreviation | Meaning |
|---|---|
| ACCOBAMS | Agreement on the Conservation of Cetaceans of the Black Sea, Mediterranean Sea and contiguous Atlantic area |
| ACDD | Attribute Convention for Data Discovery |
| AMBER | Adaptive Management of Barriers in European Rivers (barrier atlas) |
| AMBI | AZTI Marine Biotic Index |
| AOI | Area of interest |
| API | Application programming interface |
| ARMS-MBON | Autonomous Reef Monitoring Structures – Marine Biodiversity Observation Network |
| AU | Assessment Unit (OSPAR seal assessment area) |
| BAT | Biodiversity Analysis Tool (BMD) |
| BH2 | OSPAR benthic habitat indicator: condition of benthic habitat communities |
| BMD | Biodiversity Meets Data (Horizon Europe project) |
| BQI | Benthic Quality Index |
| CAPTAIN | Conservation Area Prioritization Through Artificial INtelligence |
| CBD | Convention on Biological Diversity |
| CEMP | Coordinated Environmental Monitoring Programme (OSPAR) |
| CF | Climate and Forecast metadata conventions (netCDF) |
| CI | Confidence or credible interval |
| CLC | CORINE Land Cover |
| CLMS | Copernicus Land Monitoring Service |
| COI | Cytochrome c oxidase subunit I (DNA barcode gene) |
| CORINE | Coordination of Information on the Environment |
| CWSS | Common Wadden Sea Secretariat |
| D1C2 | MSFD Descriptor 1, criterion 2: population abundance |
| DOPA | Digital Observatory for Protected Areas (JRC) |
| DSM | Density surface model |
| EBV | Essential Biodiversity Variable |
| ECA | Equivalent Connected Area |
| EEA | European Environment Agency |
| EEZ | Exclusive economic zone |
| EMODnet | European Marine Observation and Data Network |
| EOV | Essential Ocean Variable |
| EQR | Ecological Quality Ratio (WFD) |
| EU | European Union |
| EUNIS | European Nature Information System (habitat classification) |
| EuropaBON | Europa Biodiversity Observation Network |
| GBF | Kunming-Montreal Global Biodiversity Framework |
| GBIF | Global Biodiversity Information Facility |
| GEBCO | General Bathymetric Chart of the Oceans |
| GEO BON | Group on Earth Observations Biodiversity Observation Network |
| GES | Good Environmental Status (MSFD) |
| GLWD | Global Lakes and Wetlands Database |
| GSW | Global Surface Water (JRC) |
| HD | Habitats Directive (92/43/EEC) |
| HELCOM | Baltic Marine Environment Protection Commission (Helsinki Commission) |
| HRL | High Resolution Layer (Copernicus) |
| ICES | International Council for the Exploration of the Sea |
| IMR | Institute of Marine Research (Norway) |
| IUCN | International Union for Conservation of Nature |
| JRC | Joint Research Centre (European Commission) |
| JSDM | Joint species distribution model |
| MMU | Minimum mapping unit |
| MPA | Marine protected area |
| MSFD | Marine Strategy Framework Directive (2008/56/EC) |
| NM | Nautical mile |
| NPWS | National Parks and Wildlife Service (Ireland) |
| NRR | Nature Restoration Regulation (EU 2024/1991) |
| NWES | North-West European Shelf |
| OBIS | Ocean Biodiversity Information System |
| OGC | Open Geospatial Consortium |
| OSPAR | Convention for the Protection of the Marine Environment of the North-East Atlantic (Oslo–Paris) |
| PC | Probability of Connectivity |
| ProtConn | Protected Connected land indicator |
| QSR | Quality Status Report (OSPAR) |
| SCANS | Small Cetaceans in European Atlantic waters and the North Sea (survey) |
| SCOS | Special Committee on Seals (UK) |
| SD | Standard deviation |
| SDM | Species distribution model |
| SEG | Seal Expert Group (HELCOM) |
| SMU | Seal Management Unit (UK) |
| SSP | Shared Socioeconomic Pathway (climate scenario) |
| TSEG | Trilateral Seal Expert Group (Wadden Sea) |
| UK | United Kingdom |
| VLIZ | Flanders Marine Institute (Vlaams Instituut voor de Zee) |
| WFD | Water Framework Directive (2000/60/EC) |
| WGMME | ICES Working Group on Marine Mammal Ecology |
| WISE | Water Information System for Europe |
| WMS | Web Map Service (OGC standard) |

## References, datasets and resources

All links were collected during the research on 18 Dec 2026; the full per-topic source lists are in [research_notes/](research_notes/). Items marked † could not be opened during the research (HTTP 403 or paywall) and were used only through excerpts.

### EBV framework and standards

- GEO BON — What are EBVs (classes and definitions): <https://geobon.org/ebvs/what-are-ebvs/>
- Jetz, W. et al. (2019) Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3:539–551. <https://doi.org/10.1038/s41559-019-0826-1> †
- EuropaBON EBV workflow templates (297 pp., 2023): <https://zenodo.org/records/10680436>
- EuropaBON EBV descriptions wiki (Master EBV list; terrestrial and freshwater ecosystem structure): <https://github.com/EuropaBON/EBV-Descriptions/wiki/Master-EBV-List>, <https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure>, <https://github.com/EuropaBON/EBV-Descriptions/wiki/Freshwater-Ecosystem-structure>
- Kissling, W.D. et al. (2026) roadmap for Europe's biodiversity monitoring system, *Nature Reviews Biodiversity*: <https://doi.org/10.1038/s44358-026-00140-6>; news: <https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system>
- Santana, J. et al. (2025) Large biodiversity monitoring gaps remain across Europe. *Conservation Letters* e13134: <https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf>
- ebvcube R package (EBVCube netCDF): <https://ftp.fau.de/cran/web/packages/ebvcube/index.html>; EBV Data Portal: <https://portal.geobon.org>
- BON in a Box pipeline engine, standards and peer review: <https://geo-bon.github.io/bon-in-a-box-pipeline-engine>, <https://geo-bon.github.io/bon-in-a-box-pipeline-engine/pipeline_standards.html>
- GBIF occurrence cubes / B-Cubed: <https://www.gbif.org/occurrence-cubes>; b3gbi uncertainty vignette: <https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html>; indicator-uncertainty: <https://github.com/b-cubed-eu/indicator-uncertainty>
- Isaac, N.J.B. et al. (2020) Data integration for large-scale models of species distributions. *TREE*: <https://nora.nerc.ac.uk/id/eprint/526349/>

### Marine mammals and seals

- OSPAR M-3 Seal abundance and distribution, QSR 2023 †: <https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/>
- OSPAR M-5 Grey seal pup production †: <https://oap.ospar.org/en/versions/2336-en-1-0-0-grey-seal-pup-production/>
- OSPAR QSR 2023 marine mammals thematic assessment (state) †: <https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/>
- OSPAR CEMP guideline (M-3 threshold, to check): <https://www.ospar.org/documents?v=38980>
- OSPAR ODIMS grey seal pup data submissions: <https://odims.ospar.org/en/submissions/ospar_grey_seal_pup_msfd_2021_06_001/>
- HELCOM indicators — grey seal, harbour seal, ringed seal abundance: <https://indicators.helcom.fi/indicator/grey-seal-abundance>, <https://indicators.helcom.fi/indicator/harbour-seal-abundance/>, <https://indicators.helcom.fi/indicator/ringed-seal-abundance/>
- SCOS (2025) Scientific advice on matters related to the management of seal populations: <https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf>
- NatureScot Research Report 1421 — aerial surveys of seals in Scotland 2021–2025: <https://www.nature.scot/doc/naturescot-research-report-1421-aerial-surveys-seals-scotland-during-harbour-seal-moult-2021-2025>
- Cefas MOAT — seals abundance and distribution (UK MSFD 2024): <https://moat.cefas.co.uk/biodiversity-food-webs-and-marine-protected-areas/seals/abundance-and-distribution/>
- Trilateral Wadden Sea seal reports (CWSS/TSEG): <https://www.waddensea-worldheritage.org/sites/default/files/Harbour_Seal_Report_2024.pdf>, <https://waddensea-worldheritage.org/2024-2025-grey-seal-report>
- NPWS Irish Wildlife Manual 158 (harbour seal survey): <https://www.npws.ie/sites/default/files/publications/pdf/IWM158.pdf>; Seal distribution, 10 km Art. 17 grid: <https://data.gov.ie/dataset/seal-distribution>
- IMR Norway — harbour and grey seal: <https://www.hi.no/en/hi/temasider/species/harbour-seals>, <https://hi.no/en/hi/temasider/species/grey-seal>
- Carter, M.I.D. et al. (2026) at-sea distribution of grey and harbour seals across the Northwest European Shelf. *J. Appl. Ecol.*: <https://doi.org/10.1111/1365-2664.70236>
- ICES WGMME reports: <https://ices-library.figshare.com/articles/report/Working_Group_on_Marine_Mammal_Ecology_WGMME_/24131736>
- SCANS-IV abundance and density models (Gilles et al. 2023, 2025): <https://tethys.pnnl.gov/sites/default/files/publications/Gilles_etal_2023.pdf>, <https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022>
- ACCOBAMS Survey Initiative (Mediterranean, 2018): <https://accobams.org/main-activites/accobams-survey-initiative-2/asi-preliminary-results/>
- Mediterranean monk seal status (IUCN 2023): <https://iucn.org/node/45893?language=fr>
- WISE Marine MSFD Art. 8 (2024) reports, e.g. Estonia D1.2: <https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ee/bal/d1.2/art8-2024/@@view-report-data-2024>
- Habitats Directive Art. 17 reporting: <https://cdr.eionet.europa.eu/help/habitats_art17>

### Seagrass

- EMODnet Seabed Habitats — seagrass EOV composite (metadata): <https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5>; data box: <https://emodnet.ec.europa.eu/en/seabed-habitats-databox>
- EMODnet EOV report: <https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/d304_eov-report.pdf>
- Traganos, D. et al. (2022) Sentinel-2 Posidonia mapping of the Mediterranean. *Front. Mar. Sci.*: <https://www.frontiersin.org/articles/10.3389/fmars.2022.871799>
- de los Santos, C.B. et al. (2019) Recent trend reversal for declining European seagrass meadows. *Nat. Commun.*: <https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699>
- OSPAR threatened/declining habitat — Zostera beds: <https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds>
- Seas At Risk (2025) Implementing the EU Nature Restoration Regulation at sea: <https://seas-at-risk.org/wp-content/uploads/2025/12/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf>
- EU Nature Restoration Regulation: <https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en>

### Benthic invertebrates

- EMODnet Biology product 6648 — North Sea–Baltic macrobenthos (metadata, ERDDAP): <https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648>, <https://erddap.emodnet.eu/erddap/griddap/biology_6648_Benthos_NorthSea-BalticSea_7eb9_d3ea_6c8d.html>
- EMODnet Biology portal: <https://emodnet.ec.europa.eu/biology>
- HELCOM soft-bottom macrofauna (BQI): <https://indicators.helcom.fi/indicator/soft-bottom-macrofauna>
- OSPAR BH2 condition of benthic habitat communities †: <https://oap.ospar.org/en/versions/2569-en-1-0-0-condition-benthic-habitat/>
- WISE Marine — benthic habitats: <https://water.europa.eu/marine/europe-seas/biodiversity/benthic-habitats>
- Daraghmeh, N. et al. (2025) ARMS-MBON data release: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969632/>
- Aylagas, E. et al. (2016) COI metabarcoding AMBI. *Front. Mar. Sci.*: <https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2016.00096/full>
- EMODnet Seabed Habitats 2021 final report (EUSeaMap confidence): <https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf>

### Freshwater habitats

- Lehner, B. et al. (2025) Global Lakes and Wetlands Database v2. *ESSD* 17:2277: <https://essd.copernicus.org/articles/17/2277/2025/>
- Copernicus HRL Water & Wetness: <https://land.copernicus.eu/api/en/products/high-resolution-layer-water-and-wetness>
- CLMS comparative validation of surface water products: <https://land.copernicus.eu/en/technical-library/comparative-validation-of-surface-water-products/@@download/file>
- JRC Global Surface Water Explorer: <https://global-surface-water.appspot.com/>
- Belletti, B. et al. (2020) More than one million barriers fragment Europe's rivers. *Nature* 588:436–441: <https://www.nature.com/articles/s41586-020-3005-2>
- Grill, G. et al. (2019) Mapping the world's free-flowing rivers. *Nature* 569:215–221: <https://doi.org/10.1038/s41586-019-1111-9>
- EEA — tracking barriers and their impacts on European river ecosystems: <https://www.eea.europa.eu/en/analysis/publications/tracking-barriers-and-their-impacts-on-european-river-ecosystems/>

### Terrestrial connectivity

- CBD GBF Target 3 (ProtConn component indicator): <https://www.cbd.int/gbf/targets/3>
- Saura, S. et al. (2017) Protected area connectivity (ProtConn), JRC107478: <https://publications.jrc.ec.europa.eu/repository/handle/JRC107478>
- BISE — protected area connectivity in Europe: <https://biodiversity.europa.eu/europes-biodiversity/protected-areas/connectivity>
- JRC DOPA (Digital Observatory for Protected Areas): <https://dopa.jrc.ec.europa.eu/>
- EEA Report 2/2011 Landscape fragmentation in Europe (effective mesh size): <https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download>
- USGS — ecosystem extent and fragmentation EBV: <https://www.usgs.gov/publications/ecosystem-extent-and-fragmentation>

### CAPTAIN and spatial prioritisation

- CAPTAIN project site and code: <https://www.captain-project.net/>, <https://github.com/captain-project>, <https://pypi.org/project/captain-project>
- Silvestro, D. et al. (2022) Improving biodiversity protection through artificial intelligence. *Nature Sustainability*: <https://www.captain-project.net/papers/Silvestro_et_al_2022_NatSust.pdf>; preprint with monitoring experiments: <https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full>
- CAPTAIN restoration extension (2025), *Global Change Biology*: <https://onlinelibrary.wiley.com/doi/10.1111/gcb.71165>
- CAPTAIN perspective (2026), *Environmental Research Letters*: <https://iopscience.iop.org/article/10.1088/1748-9326/aea2ab>
- prioritizr connectivity penalties and tutorial: <https://search.r-project.org/CRAN/refmans/prioritizr/html/add_connectivity_penalties.html>, <https://search.r-project.org/CRAN/packages/prioritizr/vignettes/connectivity_tutorial.html>
- Zonation 5: <https://syke.fi/en-US/Research__Development/Nature/Specialist_work/Zonation_in_Finland/Zonation_software>

### Web services used in the interactive map

- EMODnet Seabed Habitats WMS (seagrass, EUSeaMap): <https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms>
- EEA Natura 2000 sites WMS: <https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer>
- OBIS API (gridded occurrence records): <https://api.obis.org/>
- JRC Global Surface Water tiles: <https://global-surface-water.appspot.com/>
- EEA CORINE Land Cover 2018 WMS: <https://image.discomap.eea.europa.eu/arcgis/services/Corine/CLC2018_WM/MapServer/WMSServer>

### Repository components referenced

- [BAT-SDM_MPAEU](../../../../src/BAT-SDM_MPAEU/README.md), [BAT-Viewer](../../../../src/BAT-Viewer/README.md), [BAT-Policy](../../../../src/BAT-Policy/README.md), [BAT-CAPTAIN](../../../../src/BAT-CAPTAIN/README.md), [BAT-temporal_trends](../../../../src/BAT-temporal_trends/README.md), [BAT-eDNA_PEMA](../../../../src/BAT-eDNA_PEMA/README.md), [BAT-marine_habitat_diversity](../../../../src/BAT-marine_habitat_diversity/README.md), [BAT-LIST-Species_Habitats](../../../../src/BAT-LIST-Species_Habitats/README.md)
