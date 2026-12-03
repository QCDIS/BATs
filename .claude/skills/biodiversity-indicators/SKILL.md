---
name: biodiversity-indicators
description: Guidance for selecting, calculating, validating, and interpreting biodiversity indicators from species occurrence data, species distribution models (SDMs), stacked SDMs, ecological traits, phylogenies, conservation assessments, habitats, and human-pressure layers. Use for terrestrial, freshwater, and marine biodiversity assessments, including BMD BAT development and MSFD-related evidence.
---

# Biodiversity Indicators Skill

## Purpose

Use this skill to help design reproducible biodiversity-indicator workflows based on species occurrence records, species distribution models (SDMs), stacked SDMs, ecological attributes, habitat information, phylogenies, conservation status, and human-pressure data.

The framework covers the nine indicator categories used in the MarineSDMs *Indicators* chapter:

1. Diversity
2. Endemism
3. Extinction risk
4. Functional importance
5. Habitat forming
6. Phylogenetic uniqueness
7. Richness
8. Sensitivity
9. Trophic index

These are broad categories, not nine interchangeable or universally standardised metrics. Within each category, select a metric appropriate to the data, ecological question, spatial grain, temporal scope, and reporting framework. Clearly distinguish metrics explicitly presented by a source from additional methods proposed for an implementation.

## When to use this skill

Use it when the user asks to:

- identify or compare biodiversity indicators;
- explain Shannon, Simpson, richness, endemism, functional or phylogenetic diversity;
- design indicator calculations from GBIF, OBIS, other occurrence data, or SDM outputs;
- create spatial or temporal biodiversity indicator maps;
- develop terrestrial, freshwater, or marine Biodiversity Assessment Tools (BATs);
- assess indicator data requirements, uncertainty, bias, validation, or policy relevance.

## Core principles

### 1. Define the ecological quantity before choosing a formula

For every proposed indicator, state:

- the ecological concept being measured;
- the exact metric and its mathematical definition;
- the spatial and temporal unit;
- the input data and assumptions;
- whether the output is observed, modelled, predicted, or proxy-based;
- the interpretation and limitations.

Do not use the words *diversity*, *richness*, *abundance*, *habitat suitability*, *occupancy*, and *habitat condition* as if they were equivalent.

### 2. Distinguish occurrence from abundance

GBIF and OBIS occurrence records generally document observations or occurrences, not a random, standardised sample of individuals in a community. Record counts are not automatically species abundances.

Do not calculate abundance-based Shannon or Simpson indices from raw occurrence-record frequencies unless the sampling design justifies interpreting those frequencies as relative abundance. Otherwise describe the result accurately as, for example, *record-based diversity*, and discuss sampling effort, detectability, reporting bias, and spatial accessibility.

Presence-only data can support observed or modelled species lists and richness-like measures, but the inference must account for sampling bias, incomplete detection, taxonomic uncertainty, and spatial coverage.

### 3. Distinguish SDM outputs

Identify which of the following is available:

- continuous suitability score;
- calibrated occurrence probability;
- binary predicted presence/absence;
- occupancy estimate;
- abundance or biomass prediction.

These quantities are not interchangeable. A suitability score is not automatically a probability, and an occurrence probability is not abundance.

When stacking SDMs, explain the thresholding or probability aggregation method. For independent species models, summed probabilities can estimate expected richness under suitable assumptions, but do not imply that the stack models species interactions or a complete ecological community.

### 4. Standardise comparisons

Before comparing locations, realms, years, or scenarios, check consistency in:

- taxonomic backbone and synonym resolution;
- spatial grid, cell area, projection, and coastline treatment;
- temporal coverage and season;
- occurrence filters and coordinate uncertainty;
- sampling effort and detectability;
- predictor variables and their temporal alignment;
- SDM algorithms, evaluation, thresholds, and extrapolation;
- treatment of missing data and uncertainty.

For unequal sampling, consider effort-aware methods, rarefaction, coverage-based standardisation, target-group background, spatial thinning, or other justified approaches. State what was used and why.

### 5. Report uncertainty

Where possible, propagate uncertainty from occurrence data, taxonomic assignment, SDM fitting, predictions, traits, conservation categories, and pressure layers.

Do not present a single indicator raster as error-free. Consider ensemble variation, bootstrap or posterior distributions, sensitivity to thresholds, and alternative assumptions.

---

# Indicator catalogue

## 1. Diversity

**Meaning:** Community diversity, commonly reflecting both the number of species and the distribution of individuals among species.

### Shannon diversity

\[
H'=-\sum_{i=1}^{S}p_i\ln(p_i)
\]

Where `S` is the number of species and `p_i` is the proportion of individuals belonging to species `i`.

- Higher values generally indicate greater diversity.
- Reflects richness and evenness.
- Requires meaningful species proportions; normally abundance or appropriately standardised sample counts.

### Simpson diversity

\[
1-D=1-\sum_{i=1}^{S}p_i^2
\]

This form is the probability that two randomly selected individuals belong to different species. Check the convention used by the software: some sources report `D`, `1-D`, or `1/D`.

### Inverse Simpson diversity

\[
{}^2D=\frac{1}{\sum_{i=1}^{S}p_i^2}
\]

This is the effective number of common species.

### Related metrics

- Pielou's evenness: `J' = H' / ln(S)` for `S > 1`.
- Hill numbers: `q = 0` gives species richness; `q = 1` gives `exp(H')`; `q = 2` gives inverse Simpson.
- Rarefied or coverage-standardised diversity can help compare samples with unequal effort.

**Implementation caution:** Do not calculate abundance-based indices from unstandardised GBIF/OBIS record totals and interpret them as ecological community diversity.

## 2. Endemism

**Meaning:** Contribution of species with geographically restricted ranges to a location's biodiversity.

### Weighted endemism

\[
WE_j=\sum_i\frac{x_{ij}}{R_i}
\]

`x_ij` indicates whether species `i` occurs in cell `j`; `R_i` is the number of cells in its mapped range. Species with smaller ranges contribute more.

### Corrected weighted endemism

\[
CWE_j=\frac{WE_j}{S_j}
\]

`S_j` is species richness in cell `j`.

**Inputs:** Geographic ranges derived from validated SDMs, distribution maps, or occurrence data with appropriate range estimation.

**Cautions:** Results depend on range definition, grid size, study-area boundary, and completeness of global distributions. Do not define endemism relative to a clipped study area without stating that it is *regional endemism*.

## 3. Extinction risk

**Meaning:** Spatial representation of species assessed as being at risk of extinction.

Common source: IUCN Red List categories (including CR, EN, VU, NT, LC, DD, and NE). NatureServe ranks may be relevant in their geographic scope.

### Threatened-species richness

\[
TR_j=\sum_i I(c_i\in\{CR,EN,VU\})x_{ij}
\]

`c_i` is the conservation category and `x_ij` indicates occurrence or predicted presence.

Other possible outputs:

- richness of CR species;
- richness of EN species;
- richness of VU species;
- threatened-species proportion;
- range or suitable-habitat overlap with protected areas;
- scenario-based change in predicted suitable area.

A weighted risk score can be developed, but weights must be explicitly justified. Do not imply that an arbitrary numeric weighting is an official IUCN metric.

**Cautions:** Record assessment date, assessment geography, category, population trend, and whether the assessment is global or regional. DD and NE are not equivalent to low risk.

## 4. Functional importance

**Meaning:** Ecological roles and traits represented in a community, rather than only the number of taxonomic species.

Potential metrics:

- Functional richness (FRic): volume of occupied functional trait space.
- Functional evenness (FEve): regularity of abundance distribution in trait space.
- Functional divergence (FDiv): concentration of abundance towards the edges of trait space.
- Functional dispersion (FDis): mean distance of species to the abundance-weighted trait-space centroid.
- Rao's quadratic entropy (RaoQ): expected functional dissimilarity between two selected individuals.
- Functional redundancy: degree to which ecological roles are represented by multiple species.

**Inputs:** Species-level traits, such as body size, feeding mode, mobility, habitat use, reproductive strategy, and ecological role; abundance data improve abundance-weighted metrics.

**Cautions:** Document trait sources, missing-trait imputation, trait scaling, categorical-variable encoding, and the distance metric. Functional redundancy requires an explicit definition of functional groups or trait-space overlap.

## 5. Habitat forming

**Meaning:** Distribution and ecological contribution of organisms that create, maintain, or modify habitat for other species.

Examples include reef-building corals, seagrasses, kelp, mangroves, saltmarsh plants, shellfish beds, freshwater macrophytes, and habitat-forming terrestrial vegetation.

Potential indicators:

- habitat-former species richness;
- predicted distribution or occupancy;
- suitable habitat area;
- mapped habitat extent and cover;
- habitat condition or structural complexity;
- change in extent or condition over time;
- overlap with pressures and protected areas.

**Critical distinction:** SDM suitability is not actual habitat extent, cover, or condition. Combine SDMs with field surveys, remote sensing, habitat maps, or other observations when the target indicator requires those quantities.

## 6. Phylogenetic uniqueness

**Meaning:** Evolutionary diversity or distinctiveness represented by species in a community.

### Faith's phylogenetic diversity

\[
PD_j=\sum_{b\in T_j}L_b
\]

Sum the branch lengths in the phylogenetic subtree connecting the species in cell `j`.

### Mean pairwise distance

\[
MPD_j=\frac{2}{S_j(S_j-1)}\sum_{i<k}d_{ik}
\]

`d_ik` is the phylogenetic distance between species `i` and `k`.

### Mean nearest taxon distance

MNTD is the mean distance from each species to its nearest relative in the community.

Other metrics include species-level evolutionary distinctiveness and phylogenetic endemism.

**Inputs:** A defensible, dated or otherwise appropriate phylogenetic tree and harmonised taxonomic names/identifiers.

**Cautions:** Report tree coverage, unresolved taxa, branch-length units, tree uncertainty, and whether metrics are richness-dependent. MPD and MNTD require at least two species in a cell.

## 7. Richness

**Meaning:** Number of species represented in a defined location and period.

### Binary stacked-SDM richness

\[
SR_j=\sum_i x_{ij}
\]

`x_ij` is 1 when species `i` is classified as present in cell `j`, otherwise 0.

### Expected richness from occurrence probabilities

\[
E(SR_j)=\sum_i P_{ij}
\]

`P_ij` must be a meaningful occurrence probability or a clearly described model score. Summed suitability scores should not be labelled expected richness without calibration.

Useful variants:

- total species richness;
- native or non-native richness;
- endemic richness;
- threatened-species richness;
- taxonomic-group richness;
- functional-group richness;
- seasonal richness;
- rarefied or coverage-standardised richness.

**Cautions:** Binary richness depends on thresholds. Expected richness depends on probability calibration and model assumptions. Validate predicted richness against independent community data where possible.

## 8. Sensitivity

**Meaning:** Degree to which species, habitats, or communities respond to a specified pressure.

Keep these concepts separate:

- **Exposure:** intensity or presence of a pressure at a location.
- **Sensitivity:** magnitude of ecological response to that pressure.
- **Adaptive capacity / recovery:** ability to withstand or recover.
- **Vulnerability:** a defined combination of exposure, sensitivity, and adaptive capacity.

Potential pressures include fishing, bottom trawling, shipping, underwater noise, offshore energy construction and operation, pollution, habitat modification, warming, and ocean acidification.

A simple pressure-overlap score could be:

\[
O_j=\sum_i P_{ij}E_{ij}
\]

A sensitivity-weighted score could be:

\[
V_j=\sum_i P_{ij}E_{ij}S_i
\]

where `P_ij` is predicted occurrence, `E_ij` is exposure, and `S_i` is a species sensitivity score. These are proposed formulations, not universal standard metrics.

**Cautions:** Define pressure units, temporal scale, response evidence, weighting, normalisation, and treatment of correlated pressures. Do not call an overlap map a vulnerability map unless sensitivity and other relevant components are included.

## 9. Trophic index

**Meaning:** Feeding relationships and trophic structure in communities and food webs.

### Biomass-weighted mean trophic level

\[
MTL_j=\frac{\sum_i TL_iB_{ij}}{\sum_i B_{ij}}
\]

`TL_i` is the trophic level of species `i`; `B_ij` is its biomass in cell `j`.

Potential related measures:

- mean trophic level of the community;
- trophic-guild richness and biomass;
- predator biomass or proportion;
- food-web structure and trophic links;
- Marine Trophic Index or mean trophic level of catch, where the defined fisheries data and methodology apply.

**Inputs:** Trophic-level or diet information and, for biomass-weighted measures, biomass estimates. Occurrence-only SDMs cannot independently provide biomass-weighted trophic structure.

**Cautions:** State whether the metric describes a community, a catch, or a food web. Do not treat these as interchangeable.

---

# Recommended computational workflow

## Step 1 — Specify the assessment

Record:

- realm: terrestrial, freshwater, marine, or cross-realm;
- target taxa or ecological groups;
- area and spatial grid;
- time period, season, and temporal resolution;
- assessment question and intended decision;
- indicator category and exact metric;
- reporting or policy framework, if relevant.

## Step 2 — Prepare input data

Potential data sources include:

- GBIF and OBIS for occurrence records;
- WoRMS for marine taxonomy and AphiaIDs;
- Catalogue of Life or other suitable taxonomic backbones;
- IUCN Red List for conservation status and range information;
- species trait databases and primary literature;
- phylogenetic resources;
- habitat maps and remote-sensing products;
- environmental predictors;
- human-pressure datasets;
- standardised abundance, biomass, survey, and monitoring data.

Record source, version, retrieval date, licence, citation, taxonomic identifier, spatial and temporal coverage, and processing history.

## Step 3 — Quality-control occurrence records

Check:

- accepted names, synonyms, and stable taxon identifiers;
- coordinate validity and uncertainty;
- marine/terrestrial/freshwater realm consistency;
- basis of record and observation type;
- date and temporal range;
- duplicate records;
- out-of-range or implausible locations;
- sampling effort and spatial clustering.

Keep a reproducible record of all filters. Do not discard records solely because they are unusual without documenting the rationale.

## Step 4 — Fit and evaluate species-level SDMs

For each species:

1. define the response data and accessible area;
2. choose relevant environmental predictors;
3. account for sampling bias and spatial dependence;
4. fit justified algorithms;
5. evaluate with spatially and/or temporally appropriate validation;
6. assess calibration where probabilities will be used;
7. map predictions and uncertainty;
8. document extrapolation and novelty.

Do not use a single performance statistic as proof of ecological validity.

## Step 5 — Harmonise and stack predictions

Ensure common grid, extent, resolution, time, and scenario. Preserve the species dimension and metadata.

For every stack, retain:

- species identifier;
- model identifier and version;
- prediction type;
- threshold, if any;
- algorithm or ensemble;
- temporal period and scenario;
- uncertainty information.

## Step 6 — Calculate indicators

Choose only indicators whose data requirements are met. Record the exact formula, software implementation, parameters, missing-data policy, and assumptions.

Use an indicator registry with fields such as:

| Field | Description |
|---|---|
| `indicator_id` | Stable identifier |
| `category` | One of the nine categories |
| `metric_name` | Exact metric |
| `definition` | Ecological meaning |
| `formula` | Mathematical definition or method |
| `inputs` | Required datasets and variables |
| `units` | Output units |
| `spatial_unit` | Grid cell, site, region, etc. |
| `temporal_unit` | Year, season, period, etc. |
| `limitations` | Assumptions and known weaknesses |
| `validation` | Validation approach |
| `provenance` | Sources and processing lineage |

## Step 7 — Validate and quantify uncertainty

Use independent survey or monitoring data where available. Assess:

- agreement with observed patterns;
- sensitivity to occurrence filters;
- sensitivity to SDM algorithms and thresholds;
- sampling-effort effects;
- uncertainty in traits and conservation assessments;
- uncertainty in pressure layers;
- temporal comparability;
- sensitivity to grid size and study-area boundary.

## Step 8 — Produce outputs

Recommended outputs:

- indicator raster or vector layer;
- indicator metadata and units;
- uncertainty layer;
- temporal trend or scenario comparison;
- validation summary;
- data provenance and reproducible configuration;
- map and concise ecological interpretation.

Avoid ranking sites solely by one indicator. Use multiple complementary indicators and make trade-offs explicit.

---

# Cross-realm and BMD implementation guidance

A common computational architecture can support all three realms, but the ecological meaning and input requirements may differ.

| Indicator | Marine | Freshwater | Terrestrial |
|---|---|---|---|
| Diversity | Fish, benthos, plankton, eDNA communities | Fish, macroinvertebrates, eDNA | Plants, birds, insects, soil biota |
| Endemism | Regional and restricted-range marine taxa | Catchment and basin endemics | Regional and habitat endemics |
| Extinction risk | IUCN marine assessments | Freshwater threatened taxa | Terrestrial threatened taxa |
| Functional importance | Trophic roles, filtration, grazing, bioturbation | Feeding guilds, nutrient cycling, decomposition | Pollination, seed dispersal, soil functions |
| Habitat forming | Corals, seagrass, kelp, shellfish | Macrophytes, riparian and aquatic habitat formers | Forests, grasslands, vegetation structure |
| Phylogenetic uniqueness | Marine evolutionary lineages | Freshwater lineages | Terrestrial lineages |
| Richness | Marine species and communities | Freshwater species and communities | Terrestrial species and communities |
| Sensitivity | Fishing, shipping, noise, pollution | Flow alteration, barriers, nutrients, pollution | Land-use change, fragmentation, pollution |
| Trophic index | Marine food webs and fisheries | Aquatic food webs | Food webs where suitable data exist |

### Suggested BMD BAT grouping

A practical grouping for implementation is:

1. **Distribution and biodiversity patterns:** richness, diversity, endemism.
2. **Conservation value:** extinction risk, phylogenetic uniqueness.
3. **Habitat and ecosystem functioning:** habitat forming, functional importance, trophic index.
4. **Pressures and vulnerability:** sensitivity and pressure exposure.

This grouping is an implementation proposal, not an official classification.

### Policy alignment

For marine work, consider the Marine Strategy Framework Directive (MSFD), particularly biodiversity (Descriptor 1), non-indigenous species (D2), commercially exploited fish and shellfish (D3), food webs (D4), and seafloor integrity (D6).

For freshwater work, consider the Water Framework Directive (WFD), including ecological status, biological quality elements, hydromorphological and supporting physico-chemical conditions. A biodiversity metric is not automatically a WFD-compliant biological quality element or status-classification method.

For terrestrial work, consider the Habitats Directive and Birds Directive reporting needs. Map each proposed indicator to the relevant reporting parameter and assessment method rather than assuming that a general biodiversity index satisfies a legal reporting requirement.

Policy mapping must be checked against current legal texts, implementing decisions, regional methods, and national reporting guidance.

---

# Python implementation guidance

Useful Python libraries include:

- `pandas`, `geopandas`, `xarray`, `rioxarray`, `rasterio` for data handling;
- `numpy`, `scipy` for numerical calculations;
- `scikit-learn` for model evaluation and machine learning;
- `xgboost` or other justified SDM algorithms;
- `scikit-bio` for ecological diversity and distance-based analyses;
- `pysal` for spatial analysis;
- `shapely` and `pyproj` for geometry and coordinate operations;
- `matplotlib` for visualisation.

For functional and phylogenetic indicators, use specialist packages and verify their definitions and assumptions. Do not reimplement a named metric from memory when a tested package or authoritative method is available.

### Minimal examples

Shannon and Simpson calculations require a vector of defensible non-negative abundance or relative-abundance values:

```python
import numpy as np

def shannon_index(abundance):
    x = np.asarray(abundance, dtype=float)
    if np.any(x < 0):
        raise ValueError("Abundances must be non-negative.")
    x = x[x > 0]
    if x.size == 0:
        return np.nan
    p = x / x.sum()
    return float(-np.sum(p * np.log(p)))

def simpson_gini(abundance):
    x = np.asarray(abundance, dtype=float)
    if np.any(x < 0):
        raise ValueError("Abundances must be non-negative.")
    if x.sum() == 0:
        return np.nan
    p = x / x.sum()
    return float(1 - np.sum(p ** 2))

def inverse_simpson(abundance):
    x = np.asarray(abundance, dtype=float)
    if np.any(x < 0):
        raise ValueError("Abundances must be non-negative.")
    if x.sum() == 0:
        return np.nan
    p = x / x.sum()
    return float(1 / np.sum(p ** 2))
```

Expected richness from a collection of calibrated species occurrence probabilities:

```python
import numpy as np

def expected_richness(probabilities):
    p = np.asarray(probabilities, dtype=float)
    if np.any(~np.isfinite(p)) or np.any((p < 0) | (p > 1)):
        raise ValueError("Inputs must be finite probabilities in [0, 1].")
    return float(p.sum())
```

These are minimal mathematical examples, not a complete SDM workflow. Validate data semantics before using them. In particular, do not pass raw occurrence-record counts to the diversity functions and assume they represent abundance.

---

# Response behaviour

When answering a biodiversity-indicator question:

1. Start with a clear definition and distinguish the indicator category from a specific metric.
2. Give the formula when it is useful and define every symbol.
3. State the required data and whether occurrence-only data are sufficient.
4. Explain the ecological interpretation and main limitations.
5. For SDM applications, distinguish suitability, occurrence probability, binary presence, occupancy, abundance, and biomass.
6. For BMD, identify the relevant realm and possible BAT application.
7. For policy questions, distinguish scientific relevance from formal regulatory compliance.
8. Cite primary or authoritative sources for specific methodological or regulatory claims.
9. Do not invent indicator definitions, formulas, software functions, or source claims. Label proposed formulations as proposals.
10. Prefer reproducible workflows, transparent assumptions, and uncertainty reporting over unsupported single-value rankings.

## Core reference

Marine Biodiversity Observation Network (MarineBON), *Marine Species Distribution Models*, Chapter 16: Indicators:

https://marinebon.org/MarineSDMs/indicators.html

Use this chapter as the starting framework for the nine categories. Consult the original methodological references and current authoritative datasets before implementing a metric in a scientific assessment.
