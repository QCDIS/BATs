# Deep Research: Prioritized EBVs, Marine Mammal Species Abundance, and Initial Ideas for BMD / EBV Workflows

> [!NOTE]
> Prepared for strategic brainstorming on the five prioritized Essential Biodiversity Variables (EBVs), marine mammal abundance monitoring (OSPAR M3 and beyond), monitoring gap analysis, uncertainty-aware EBV computation, and coupling habitat connectivity with reinforcement-learning conservation prioritization (CAPTAIN). Contextualized against the current [BATs repository](../../../README.md) for the **Biodiversity Meets Data (BMD)** project.

---

## 1. Deep Dive: The "Species Abundance" EBV

### 1.1 Formal Definition and EBV Class
The phrase *"Predicted count of individuals over contiguous spatial and temporal units addressing the global extent of a species group"* is the formal **GEO BON** definition of the **Species Abundance (SA)** EBV (established by Jetz, McGeoch, Guralnick et al., 2019; Kissling et al., 2018):

- **EBV Class:** *Species Populations* (paired with *Species Distributions*, defined as the probability of occurrence over contiguous spatial and temporal units).
- **Operational Goal:** Transform fragmented, heterogeneous primary biodiversity observations (structured monitoring surveys, opportunistic citizen science, museum/archive records, sensor/eDNA streams) into harmonized, model-based, policy-ready spatiotemporal data products.

### 1.2 Why Species Abundance Is Much Harder Than Species Distribution
Moving from *occurrence* (presence/absence or habitat suitability, as produced by [BAT-SDM_MPAEU](../../../src/BAT-SDM_MPAEU/README.md)) to *predicted counts* introduces four fundamental methodological requirements:

1. **Effort standardization & observation process separation:** Raw counts cannot be compared across space or time without modeling sampling effort and detection probability ($p < 1$). A rise in citizen-science records often reflects more observers rather than more animals.
2. **Availability bias (critical for marine mammals):** Individuals may be present in a grid cell yet undetectable (e.g., diving cetaceans, or seals foraging at sea during a coastal haul-out survey).
3. **Zero-inflation & overdispersion:** Count data over contiguous grids contain many structural and sampling zeros, requiring Negative Binomial, Tweedie, or zero-inflated Poisson/point-process likelihoods rather than simple presence-background classifiers.
4. **Spatial-temporal autocorrelation & error propagation:** Predictions must propagate uncertainty from raw observations, taxonomic/effort corrections, and environmental covariates into spatially explicit confidence bounds.

### 1.3 Standard Data Format: The EBV Data Cube (`ebvcube`)
Under GEO BON and EuropaBON (Fernández, Kissling et al., iDiv), operational EBV data products are packaged as **NetCDF-4 EBV Data Cubes** compliant with CF-1.8 and ACDD-1.3 metadata conventions (managed via the `ebvcube` R package and distributed via the GEO BON EBV Data Portal):

$$\text{EBV Cube} = [\text{longitude},\ \text{latitude},\ \text{time},\ \text{entity}]$$

- Hierarchical NetCDF groups store **metrics** (e.g., predicted count, relative change, upper/lower 95% credible intervals, posterior SD, data-tier/confidence mask) and **scenarios** (historical baseline vs. climate/management SSPs).
- Including uncertainty and provenance as *first-class layers* inside the same cube is what enables transparent, accuracy-aware downstream policy reporting.

---

## 2. Deep Dive: Marine Mammal Species Abundance — Why "Change in Seal Abundance" (OSPAR M3) vs. Alternatives

### 2.1 Why "Change in Seal Abundance" Is the Strongest Anchor Proposition
Linking the Marine Mammal Species Abundance EBV to **OSPAR's Common Indicator M3 ("Seal Abundance and Distribution")** is scientifically and operationally well-founded:

| Dimension | Why OSPAR M3 ("Seal Abundance and Distribution") Works Well |
|---|---|
| **Policy Alignment** | Feeds directly into **OSPAR QSR 2023**, **EU MSFD Descriptor 1 Criterion D1C2** (population abundance) and **D1C4** (distributional range), and **Habitats Directive Annex II** (*Halichoerus grypus*, *Phoca vitulina*). |
| **Structured Time Series** | Long-running, repeatable aerial, land, and boat **haul-out counts** during moult and pupping seasons, coordinated internationally through **ICES WGMME** (Working Group on Marine Mammal Ecology) and the ICES Seal Database. |
| **Clear Ecological Signal (QSR 2023)** | Covers OSPAR Regions I (Arctic), II (Greater North Sea), and III (Celtic Seas): **Grey seals** are largely increasing across the Greater North Sea and parts of the Celtic Seas; **Harbour seals** show mixed trends with local declines in parts of the Greater North Sea; both species declined in **Icelandic Arctic waters (Region I)**; overall spatial distribution remained broadly stable. |
| **Complementary Pressure Links** | Paired with OSPAR **M5** (Grey Seal Pup Production) and **M6** (Marine Mammal By-catch), enabling attribution to pressures (disease such as PDV, pollutants, prey shifts, disturbance, by-catch). |

### 2.2 The Key Scientific Gap to Watch Out For
> [!IMPORTANT]
> **Haul-out counts are point/colony time series, not contiguous 2D at-sea abundance cubes.**
> OSPAR M3 tracks counts at coastal haul-out sites (sandbanks, rocky shores). To strictly satisfy the GEO BON EBV definition (*"predicted count of individuals over contiguous spatial and temporal units"*), an operational workflow must bridge coastal counts to at-sea density by combining:
> 1. **Haul-out counts** (ICES/OSPAR/HELCOM),
> 2. **Haul-out correction factors** (fraction of the population hauled out vs. at sea during survey windows),
> 3. **Telemetry / GPS tagging usage maps** (e.g., SMRU/ICES foraging density surfaces), and
> 4. **Dynamic oceanographic covariates** (bathymetry, substrate, SST, prey proxies).

### 2.3 Which Marine Mammals to Focus On? (Pan-European Comparison)
Because OSPAR only covers the **North-East Atlantic**, relying exclusively on OSPAR M3 leaves the **Baltic**, **Mediterranean**, and **Black Sea** unrepresented. A phased species-group selection solves this cleanly:

| Priority Tier | Species | Geographic Coverage | Primary Data Streams | Policy Hooks | Trade-offs |
|---|---|---|---|---|---|
| **Tier 1 (Flagship Anchor)** | **Grey seal** (*Halichoerus grypus*) & **Harbour seal** (*Phoca vitulina*) | NE Atlantic (OSPAR I–III) + Baltic (HELCOM) | ICES WGMME seal database, OSPAR M3/M5, HELCOM core indicators, telemetry | MSFD D1C2/D1C4, HD Annex II, OSPAR, HELCOM | Highest temporal resolution & best abundance baselines; coastal haul-out bias needs telemetry scaling. |
| **Tier 1b (Pan-EU Seal Completeness)** | **Ringed seal** (*Pusa hispida*) & **Mediterranean monk seal** (*Monachus monachus*) | Baltic/Arctic (HELCOM) & Mediterranean | HELCOM ice-haul-out surveys; Mediterranean monk seal monitoring networks | HD Annex II/IV (priority), HELCOM, Barcelona Convention | Closes regional sea gaps; *M. monachus* is very data-sparse (small population, requires specialized/expert integration). |
| **Tier 2 (Best Cetacean Companion)** | **Harbour porpoise** (*Phocoena phocoena*) | NE Atlantic, North Sea, Baltic, Black Sea | **SCANS-I–IV** (1994, 2005, 2016, 2022), **SAMBAH** (Baltic PAM), OSPAR M4, OBIS/GBIF | MSFD D1C2, HD Annex II/IV, ASCOBANS, OSPAR M4 | Best-monitored European cetacean with true line-transect absolute abundance, but SCANS occurs only every ~6–10 years (huge temporal gaps between surveys). |
| **Tier 3 (Broader Species Group)** | **Bottlenose dolphin** (*Tursiops truncatus*), **Common dolphin** (*Delphinus delphis*), **Minke whale** (*Balaenoptera acutorostrata*) | Atlantic + Mediterranean (**ACCOBAMS Survey Initiative, ASI**) | SCANS-IV, ASI, MARCO-BOLO predictive models, opportunistic OBIS/GBIF | MSFD D1C2, HD Annex II (*T. truncatus*) / IV | Extends from "seals" to true "marine mammals" species group, but lower precision and higher detection/availability uncertainty. |

**Recommendation:** Adopt **Seals (*H. grypus* + *P. vitulina*, extended to *P. hispida* and *M. monachus* where data allow)** as the **Phase 1 high-accuracy reference workflow**, while designing the data model and statistical pipeline so **Harbour porpoise** (SCANS-IV + PAM) can plug into the exact same EBV cube schema as Phase 2.

---

## 3. Deep Dive: The Five Prioritized EBVs & Alignment with BMD BATs

The five prioritized EBVs reflect a deliberate **cross-realm** (terrestrial, freshwater, marine) and **multi-class** (Ecosystem Structure, Community Composition, Species Populations) portfolio aligned with EuropaBON's European monitoring roadmap and EU policy reporting:

| # | Prioritized EBV | GEO BON EBV Class | Realm | Key Policy Drivers | Key Data Sources | Alignment with Existing [BATs](../../../README.md) |
|---|---|---|---|---|---|---|
| 1 | **Connectivity of terrestrial ecosystem habitat types** | Ecosystem Structure | Terrestrial | EU Biodiversity Strategy 2030 (30×30 + corridors), Nature Restoration Regulation (NRR), Habitats Directive | EUNIS / CLC, Copernicus HRL, Natura 2000, JRC ProtConn | Strong synergy with [BAT-CAPTAIN](../../../src/BAT-CAPTAIN/DESCRIPTION.md) (spatial prioritization) if extended with connectivity metrics. |
| 2 | **Ecosystem distribution of marine seagrass habitats** | Ecosystem Structure | Marine | NRR (Annex II marine habitats), MSFD D6, WFD, Habitats Directive Annex I (*1110/1120*), Blue Carbon | EMODnet Seabed Habitats / EUSeaMap, Sentinel-2 EO, national seagrass surveys (*Posidonia oceanica*, *Zostera* spp., *Cymodocea nodosa*) | Partial overlap with [BAT-marine_habitat_diversity](../../../src/BAT-marine_habitat_diversity/README.md) & [BAT-SDM_MPAEU](../../../src/BAT-SDM_MPAEU/README.md) (habitat & species distribution). |
| 3 | **Community composition of benthic invertebrates** | Community Composition | Marine & Freshwater | MSFD D6 (seafloor integrity), WFD (AMBI / M-AMBI / BQI ecological quality ratios) | EMODnet Biology, OBIS, national WFD/MSFD grab surveys, **eDNA metabarcoding** | **Direct match** with [BAT-eDNA_PEMA](../../../src/BAT-eDNA_PEMA/README.md) (`edna_biodiversity.py`) and [BAT-temporal_trends](../../../src/BAT-temporal_trends/README.md) (turnover, Shannon/Simpson, effort-standardized richness). |
| 4 | **Distribution of Freshwater habitats** | Ecosystem Structure | Freshwater | WFD, Habitats Directive Annex I, NRR (free-flowing rivers & wetlands) | EU-Hydro, HydroATLAS, Copernicus Water & Wetness / Riparian Zones | Matches BMD Freshwater BATs noted in [BMD-Slack.md](../../../BMD-Slack.md) (freshwater habitat diversity & river network characteristics). |
| 5 | **Species Abundance of Marine Mammals** | Species Populations | Marine | MSFD D1C2/D1C4, OSPAR M3/M4/M5, HELCOM, Habitats Directive Annex II/IV | ICES WGMME seal database, SCANS-IV, ACCOBAMS ASI, PAM, telemetry, OBIS/GBIF | **Major opportunity** — current BATs model *suitability* (`BAT-SDM_MPAEU`) and *occurrence/community trends* (`BAT-temporal_trends`), not yet true spatiotemporal *abundance cubes*. |

---

## 4. Initial Thoughts & Actionable Ideas

### Idea A: Systematic Identification of Monitoring Gaps to Complete EBV Data Requirements
Rather than treating monitoring gaps as a narrative disclaimer, BMD can compute **quantitative, spatially explicit Monitoring Gap Maps** as a standard companion output to every EBV workflow.

**Four diagnostic gap layers to compute per EBV:**
1. **Spatial & Jurisdictional Coverage Gap:** Grid cells / assessment units (e.g., OSPAR subregions, MSFD subdivisions, Natura 2000 sites) with zero or below-threshold observations in the target time window.
2. **Environmental-Space Extrapolation Gap (MESS / Mahalanobis Distance):** Identifies cells where the model is extrapolating beyond sampled environmental conditions (e.g., deeper bathymetry, warmer SST, untested salinity/substrate combinations).
3. **Temporal & Effort Continuity Gap:** Detects multi-year survey hiatuses (e.g., 6-year gaps between SCANS cycles), shifting sampling effort (which mimics population trends), and low inventory completeness (Chao1 / Good's coverage — already partially available in `BAT-temporal_trends`).
4. **Data-Type / Resolution Gap:** Flags where only presence-only records exist (sufficient for *Distribution* EBV, insufficient for *Species Abundance* EBV without structured calibration data).

**High-impact operational product — "Monitoring Priority / Value of Information (VoI) Map":**
$$\text{Monitoring Priority}(x) = \text{Predictive Uncertainty}(x) \times \text{Policy/Ecological Weight}(x) \times \bigl(1 - \text{Sampling Coverage}(x)\bigr)$$
This turns gap analysis into an actionable **optimal survey design** recommendation: *"Deploying 3 passive acoustic moorings or 1 aerial transect in these specific cells yields the largest reduction in European EBV uncertainty per euro."*

---

### Idea B: Computing EBVs with Explicit Levels of Accuracy Depending on Data Availability
A recurring bottleneck in European EBV workflows is that data availability varies dramatically across regions and taxa (e.g., dense North Sea seal counts vs. sparse Mediterranean or offshore cetacean records). Waiting for "perfect" data stalls policy reporting; silently mixing low- and high-quality predictions misleads policymakers.

**Proposed 4-Tier Accuracy-Aware EBV Engine:**

| Tier | Available Input Data | Modeling Method | Output Metric | Accuracy / Confidence Grade |
|---|---|---|---|---|
| **Tier 1: Presence-Only (Opportunistic)** | OBIS / GBIF occurrences + environmental rasters | Bias-corrected SDM / Maxent / Ensemble (e.g., `BAT-SDM_MPAEU`) | Relative habitat suitability / occurrence probability (abundance proxy only) | **Low (Grade D)** for abundance; Moderate for distribution |
| **Tier 2: Effort-Aware / Index** | Standardised transects, eDNA read shares, effort-logged citizen science | Effort-standardized occupancy / relative abundance index (`BAT-temporal_trends`, occupancy models) | Relative abundance or occupancy trend | **Moderate (Grade C)** |
| **Tier 3: Structured Abundance** | OSPAR M3 haul-out counts, SCANS-IV distance sampling, WFD benthic grabs | Distance sampling, N-mixture, or state-space trend models with detection/availability correction | Absolute abundance / density in surveyed strata | **High (Grade B)** locally; uncertain outside surveyed strata |
| **Tier 4: Integrated Multi-Source (iSDM)** | Joint fusion of structured counts + telemetry/haul-out scaling + opportunistic records + EO/eDNA | **Integrated SDM** (shared latent spatial-temporal field via INLA / `sdmTMB` / `PointedSDMs`) | Contiguous spatiotemporal EBV cube (`[lon, lat, time, entity]`) with posterior SD & 95% CrI | **Highest (Grade A)** with spatially explicit uncertainty |

```mermaid
flowchart LR
    D1["Tier 1: OBIS/GBIF Presence-Only"] --> M1["Bias-Corrected SDM"]
    D2["Tier 2: Effort-Logged / eDNA"] --> M2["Occupancy / Effort-Adjusted Index"]
    D3["Tier 3: OSPAR M3 / SCANS / Grabs"] --> M3["Detection-Corrected Abundance"]
    D1 & D2 & D3 --> M4["Tier 4: Integrated SDM (iSDM)"]
    M1 & M2 & M3 & M4 --> CUBE["EBV NetCDF Cube + Uncertainty + Data-Tier Mask"]
    CUBE --> GAP["Monitoring Gap & VoI Priority Map"]
    CUBE --> POL["Policy Decision Matrix (Act vs. Verify)"]
```

**Why policymakers love this:** Every pixel in the EBV cube carries both its **value** and its **confidence tier** (`A–D`). Combined with trend direction, this creates a simple **Decision-Readiness Matrix**:
- *High accuracy + Declining trend* $\rightarrow$ **Immediate conservation/policy action**
- *Low accuracy + Apparent decline* $\rightarrow$ **Targeted monitoring investment** (feeds directly into Idea A!)
- *High accuracy + Stable/Increasing* $\rightarrow$ **Maintain baseline monitoring**

---

### Idea C: Habitat Connectivity + CAPTAIN — A High-Value Research & Tooling Opportunity
Combining **Habitat Connectivity** with **CAPTAIN** is genuinely exciting — and our own validation of [BAT-CAPTAIN](../../../src/BAT-CAPTAIN/DESCRIPTION.md) reveals *exactly* why this combination is the right direction:

1. **What we learned from `BAT-CAPTAIN` v1.0.0 validation:**
   - On static habitat-suitability grids (fixed maps, no connectivity/dispersal dynamics), simple **greedy-complementarity** rules actually met species targets for *more* species than CAPTAIN's pretrained RL policies (22.6 vs. 16.1 of 30 species on the synthetic sample).
   - **Why?** Static area/representation targets are well-solved by greedy or linear optimization (like `prioritizr`). Reinforcement Learning (RL) only shows its true advantage when the planning problem is **sequential, non-linear, and dynamic**.
2. **Why Habitat Connectivity is the ideal problem for RL / CAPTAIN:**
   - Graph- and circuit-based connectivity indices (**ProtConn**, **Integral Index of Connectivity `IIC`**, **Probability of Connectivity `PC`**, **Circuitscape / Omniscape** current flow) are inherently **non-linear and combinatorial**: protecting a single bottleneck or stepping-stone cell can suddenly connect two large protected patches and multiply network value—something greedy rules frequently miss.
   - Under climate change (shifting suitability from `current` $\rightarrow$ `dec50` $\rightarrow$ `dec100` in `BAT-SDM_MPAEU`), the *order* in which corridors and climate refugia are protected matters—exactly what sequential RL agents are built for.

**Three concrete implementation paths (from quick win to research frontier):**
- **Path 1 — Loose Coupling (Immediate / Low Risk):** Compute connectivity layers upstream using **Omniscape** / **Circuitscape** (permeability & pinch-points) or **Makurhini** (`ProtConn`, patch importance `dPC`) on terrestrial EUNIS maps (EBV #1) or marine seagrass/habitat maps (EBV #2). Feed these connectivity surfaces as weighted conservation features into `BAT-CAPTAIN` (locking in existing Natura 2000 sites), and run across `current` + `dec50` + `dec100` SSP layers to design **climate-smart connected MPA/PA networks**.
- **Path 2 — Connectivity-Aware RL Reward (Medium-Term Research):** Retrain a CAPTAIN-style RL policy in a domain-specific simulator (marine or terrestrial) where the reward explicitly includes **$\Delta\text{ProtConn}$ / landscape connectivity** and **dispersal-mediated species persistence** under climate velocity, then benchmark against `prioritizr` (with connectivity penalties) and greedy baselines.
- **Path 3 — Cross-Realm Demonstration:** Show that the *same* Connectivity + CAPTAIN workflow serves three of the five prioritized EBVs simultaneously:
  - Terrestrial habitat connectivity (EBV #1),
  - Marine seagrass meadow stepping-stone networks (EBV #2), and
  - Marine mammal haul-out-to-foraging corridors (EBV #5).

> [!WARNING]
> **Licensing note on CAPTAIN:** Upstream CAPTAIN v0.1.15 carries a **CC BY-NC-ND** (Non-Commercial, No-Derivatives) license (documented in [BAT-CAPTAIN/DESCRIPTION.md](../../../src/BAT-CAPTAIN/DESCRIPTION.md)). For operational public/EU deployment or derivative RL retraining with connectivity rewards, either coordinate licensing with the CAPTAIN authors (Silvestro et al.) or benchmark alongside open-licensed alternatives such as `prioritizr` (MIT) or a clean-room RL/GNN implementation.

---

### Idea D: Additional Strategic Ideas Worth Pitching
1. **Positioning the "Open 5th Marine BAT" (from [BMD-Slack.md](../../../BMD-Slack.md)):**
   - Marine BATs 1–4 already cover SDM suitability, temporal trends, habitat diversity, and eDNA. The open **5th Marine BAT** could be either:
     - **Option 1:** *Accuracy-Tiered Marine EBV Abundance & Monitoring Gap BAT* (piloted on OSPAR M3 seals + SCANS-IV harbour porpoise, outputting CF-compliant `ebvcube` NetCDF + uncertainty + VoI gap maps), **or**
     - **Option 2:** *Connected Climate-Smart Conservation Prioritization BAT* (extending `BAT-CAPTAIN` with Omniscape/ProtConn connectivity and SSP climate corridors).
2. **Multi-Modal Sensor Fusion for Data-Deficient Cells:**
   - Combine traditional surveys with **eDNA** (`BAT-eDNA_PEMA` for benthic invertebrates & elusive marine mammals), **Passive Acoustic Monitoring (PAM)** (continuous cetacean presence/click-rate density between SCANS years), and **Earth Observation** (Sentinel-2 for coastal seagrass extent; VHR satellite/drone imagery for seal haul-outs).
3. **Standardized "EBV Cube $\rightarrow$ Policy Indicator" Bridge:**
   - Extend [BAT-Policy](../../../src/BAT-Policy/README.md) so it ingests standardized `ebvcube` NetCDF files and automatically produces MSFD D1C2/D6 status, OSPAR M3 trends, Habitats Directive Art. 17 summaries, Nature Restoration Regulation targets, and GBF Target 3 (30% area + ProtConn connectivity) — closing the loop from raw data to policy brief.

---

## 5. Suggested Discussion Questions for Your Next Meeting
1. **Geographic scope for Marine Mammal Abundance:** Is the initial pilot restricted to the **OSPAR North-East Atlantic** (Grey & Harbour seals via M3), or should we design from day one for **pan-European seas** (adding Baltic Ringed seal via HELCOM, Mediterranean Monk seal, and Harbour porpoise via SCANS-IV/SAMBAH)?
2. **Spatialization of OSPAR M3:** Do we report **colony/assessment-unit abundance trends** (directly matching OSPAR M3) or invest in **at-sea density surfaces** (coupling haul-out counts with telemetry/foraging models to strictly match the contiguous-grid EBV definition)?
3. **Accuracy tiers as a cross-cutting BMD standard:** Should all 5 prioritized EBVs adopt a shared **4-tier confidence & monitoring-gap schema** inside their output cubes/summaries?
4. **Connectivity + CAPTAIN scope:** Should we start with **loose coupling** (Omniscape/ProtConn layers feeding into `BAT-CAPTAIN` / `prioritizr`) as a fast, explainable demonstrator before investing in custom RL retraining?

---

## 6. References, Datasets & Useful Resource Links

### 6.1 Key Scientific References
1. **Pereira, H. M., Ferrier, S., Walters, M., et al. (2013).** Essential Biodiversity Variables. *Science*, 339(6117), 277–278. DOI: [10.1126/science.1229931](https://doi.org/10.1126/science.1229931)
2. **Kissling, W. D., Ahumada, J. A., Bowser, A., Fernandez, M., Fernández, N., García, E. A., Guralnick, R. P., Isaac, N. J. B., Kelling, S., Los, W., McRae, L., Mihoub, J.-B., Obst, M., Santamaria, M., Skidmore, A. K., Williams, K. J., Agosti, D., Amariles, D., Arvanitidis, C., … Hardisty, A. R. (2018).** Building essential biodiversity variables (EBVs) of species distribution and abundance at a global scale. *Biological Reviews*, 93(1), 600–625. DOI: [10.1111/brv.12359](https://doi.org/10.1111/brv.12359)
3. **Jetz, W., McGeoch, M. A., Guralnick, R., Ferrier, S., Beck, J., Costello, M. J., Fernandez, M., Geller, G. N., Keil, P., Merow, C., Meyer, C., Muller-Karger, F. E., Pereira, H. M., Regan, E. C., Schmeller, D. S., & Turak, E. (2019).** Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution*, 3, 539–551. DOI: [10.1038/s41559-019-0826-1](https://doi.org/10.1038/s41559-019-0826-1)
4. **Isaac, N. J. B., Jarzyna, M. A., Keil, P., Dambly, L. I., Boersch-Supan, P. H., Browning, E., Freeman, S. N., Golding, N., Guillera-Arroita, G., Henrys, P. A., Jarvis, S., Lahoz-Monfort, J., Pagel, J., Pescott, O. L., Schmucki, R., Simmonds, E. G., & O'Hara, R. B. (2020).** Data integration for large-scale models of species distributions. *Trends in Ecology & Evolution*, 35(1), 56–67. DOI: [10.1016/j.tree.2019.08.006](https://doi.org/10.1016/j.tree.2019.08.006)
5. **Saura, S., Bertzky, B., Bastin, L., Battistella, L., Mandrici, A., & Dubois, G. (2018).** Protected area connectivity: Shortfalls in global targets and country-level priorities (*ProtConn*). *Biological Conservation*, 219, 53–67. DOI: [10.1016/j.biocon.2017.12.020](https://doi.org/10.1016/j.biocon.2017.12.020)
6. **Silvestro, D., Goria, S., Sterner, T., & Antonelli, A. (2022).** Improving biodiversity protection through artificial intelligence (*CAPTAIN*). *Nature Sustainability*, 5, 415–424. DOI: [10.1038/s41893-022-00851-6](https://doi.org/10.1038/s41893-022-00851-6)
7. **Principe, S. C., et al. (2025).** *MPA Europe species range maps* (12,039 marine taxa SDMs across current and CMIP6 SSP scenarios). Zenodo. DOI: [10.5281/zenodo.23018410](https://doi.org/10.5281/zenodo.23018410)

### 6.2 Marine Mammal & EU Policy Assessments
- **OSPAR QSR 2023 — Seal Abundance and Distribution (M3 Common Indicator):** https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/indicator-assessments/seal-abundance-and-distribution/
- **OSPAR QSR 2023 — Grey Seal Pup Production (M5):** https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/indicator-assessments/grey-seal-pup-production/
- **OSPAR QSR 2023 — Marine Mammal By-catch (M6):** https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/indicator-assessments/marine-mammal-bycatch/
- **ICES Working Group on Marine Mammal Ecology (WGMME) Reports & Seal Database:** https://www.ices.dk/community/groups/Pages/WGMME.aspx | https://iceslibrary.figshare.com/
- **SCANS-IV (Small Cetaceans in European Atlantic Waters, Summer 2022) Portal & Final Report:** https://www.tiho-hannover.de/en/clinics-institutes/institutes/institute-for-terrestrial-and-aquatic-wildlife-research-itaw/scans-iv-survey | [SCANS-IV Final Report PDF](https://dce.au.dk/fileadmin/dce.au.dk/Udgivelser/Eksterne_udgivelser/20230928_SCANS-IV_Report_FINAL.pdf)
- **HELCOM Baltic Marine Mammal Indicators (Grey, Harbour & Ringed Seals):** https://indicators.helcom.fi/
- **ACCOBAMS Survey Initiative (Mediterranean & Black Sea Cetaceans):** https://accobams.org/asi-results/
- **EU Marine Strategy Framework Directive (MSFD) & Descriptor 1:** https://environment.ec.europa.eu/topics/marine-environment_en
- **EU Nature Restoration Regulation (EU 2024/1991):** https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en

### 6.3 Core Datasets & Live OGC / API Services (by Prioritized EBV)

| Dataset / Service | Relevant EBV(s) | Access / Endpoint |
|---|---|---|
| **GEO BON EBV Data Portal** | All 5 EBVs (CF-1.8 NetCDF cubes) | https://portal.geobon.org/ |
| **OBIS (Ocean Biodiversity Information System)** | Marine mammals, seagrass, benthic invertebrates | https://obis.org/ · API v3: `https://api.obis.org/v3/` |
| **GBIF (Global Biodiversity Information Facility)** | All 5 EBVs (terrestrial, freshwater, marine) | https://www.gbif.org/ · API v1: `https://api.gbif.org/v1/` |
| **MPA Europe SDM Predictions (OBIS S3)** | Marine species suitability & SSP shifts | `https://obis-maps.s3.amazonaws.com/sdm/species` |
| **EMODnet Seabed Habitats (EUSeaMap 2025)** | Marine seagrass & seabed habitat distribution | https://emodnet.ec.europa.eu/en/seabed-habitats · WMS: `https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms` |
| **EMODnet Bathymetry DTM** | Marine habitat covariates & seafloor morphology | https://emodnet.ec.europa.eu/en/bathymetry · WMS: `https://ows.emodnet-bathymetry.eu/wms` |
| **EMODnet Biology** | Marine benthic invertebrates & marine mammals | https://emodnet.ec.europa.eu/en/biology |
| **Bio-ORACLE v3 (CMIP6 Marine Layers)** | Marine SDM & abundance covariates | https://www.bio-oracle.org/ |
| **EEA Natura 2000 & EUNIS Habitats** | Terrestrial connectivity, freshwater & marine PA baselines | https://www.eea.europa.eu/en/datahub · https://eunis.eea.europa.eu/ |
| **Copernicus Land Monitoring Service (CLC, HRL, Water & Wetness, Riparian Zones)** | Terrestrial habitat connectivity & freshwater habitat distribution | https://land.copernicus.eu/ |
| **EU-Hydro & HydroATLAS** | Freshwater habitat distribution & river network connectivity | https://land.copernicus.eu/en/products/eu-hydro · https://www.hydrosheds.org/hydroatlas |
| **JRC DOPA / ProtConn Indicator** | Protected area connectivity (Target 3 / 30×30) | https://dopa.jrc.ec.europa.eu/ |
| **BMD Repository Dataset Inventory** | All BAT endpoints, bundled AOIs & protected lists | [DATASET.md](../../../DATASET.md) |

### 6.4 Useful Tools, R/Python Packages & European Initiatives
- **EBV Data Cubes (`ebvcube` R package & spec):** https://github.com/EBVcube/ebvcube
- **Integrated SDMs & Spatiotemporal Abundance:** [`sdmTMB`](https://pbs-assess.github.io/sdmTMB/) · [`PointedSDMs`](https://github.com/PhilipMostert/PointedSDMs) · [`R-INLA`](https://www.r-inla.org/) · [`obissdm`](https://github.com/iobis/mpaeu_msdm)
- **Habitat Connectivity Modeling:** [`Circuitscape`](https://circuitscape.org/) · [`Omniscape.jl`](https://docs.circuitscape.org/Omniscape.jl/latest/) · [`Makurhini`](https://connectscape.github.io/Makurhini/) (ProtConn, IIC, PC) · [`Graphab`](https://sourcesup.renater.fr/www/graphab/en/home.html)
- **Conservation Prioritization:** [`CAPTAIN`](https://github.com/captain-project/captain-project) (see [BAT-CAPTAIN](../../../src/BAT-CAPTAIN/DESCRIPTION.md)) · [`prioritizr`](https://prioritizr.net/) (open-source MILP alternative with boundary/connectivity penalties)
- **European Biodiversity Monitoring & Research Projects:**
  - **EuropaBON** (84 prioritized European EBVs & EBOCC design): https://europabon.org/
  - **MARCO-BOLO** (Marine coastal biodiversity observations & megafauna predictors): https://marcobolo-project.eu/
  - **B-Cubed (Biodiversity Building Blocks for Policy)** (EBV data cubes): https://b-cubed.eu/
  - **MPA Europe** (Marine SDMs & conservation planning): https://mpa-europe.eu/
  - **MarineSDMs Book (MarineBON):** https://marinebon.org/MarineSDMs/
