# BAT-marine_habitat_diversity: one-page description

**Marine habitat and seafloor diversity** · Python 3.12, Docker image `bmd-bat-marine-habitat-diversity:1.0.0` ·
Biodiversity Meets Data (BMD) · Code licence Apache 2.0 · Details: [README](README.md), [REPORT](REPORT.md), [VALIDATION](VALIDATION.md)

## Overview

The marine habitat diversity BAT maps the habitat and seafloor classes of a marine area of interest and measures how
heterogeneous they are. It brings four kinds of information onto one equal-area grid: the shape of the seabed derived
from EMODnet bathymetry, the substrate, biological zone and EUNIS habitat type from the EUSeaMap 2025 broad-scale
habitat model, depth zones, and seafloor conditions such as temperature, salinity and current speed from Bio-ORACLE
v3. From this stack the tool builds habitat class maps and computes diversity indices for the area as a whole and
within a moving window. Because habitat heterogeneity reflects the variety of niches available to marine species, the
results give a spatially explicit, repeatable proxy for the structural diversity of marine ecosystems.

## Current status

The tool is at version 1.0.0 and consists of a single Python script, `habitat_diversity_analysis.py`, whose defaults
are all gathered in one configuration block at the top of the file. It was validated on 1 December 2026 on six areas,
ranging from the Iroise Sea at 200 m resolution to the full MPA Europe extent at 5 km ([VALIDATION.md](VALIDATION.md)).
In that validation all 36 offline and 38 online tests passed, the seven error cases returned their expected exit
codes, an independent output checker recorded 497 passes and no failures, and an offline run from the bundled sample
reproduced the online run exactly. On 5 December 2026 the tool was run in production over the full library of 476
areas, comprising 356 Natura 2000 sites together with MSFD regions and subregions, exclusive economic zones, ICES
ecoregions, IHO sea areas and the BAT-Policy pilot sites; every run completed, and the results are stored in
`aoi_runs/diversity/`. BAT-Policy already uses these results in its site briefs and MSFD support tables.

## Features

The tool is designed to work at any spatial scale. It downloads bathymetry in tiles, pages through large habitat
requests and retries when a data service fails, so that runs can range from a single reef to the whole European
seas, provided that the grid and the BPI radii are coarsened for very large areas. It offers seven habitat class
schemes: seabed landforms based on a simplified Benthic Terrain Model, depth zones, EUSeaMap substrate, EUSeaMap
biozone, EUNIS 2019 habitat type, a combined zone × substrate × landform scheme, and unsupervised k-means classes.
The tool tolerates slow or unavailable services: if the EUSeaMap service times out, the run continues without the
EUSeaMap schemes and records a warning, unless the user requires these habitats. Results are reproducible, because
the k-means clustering is seeded, habitat polygons are drawn in a fixed order and downloaded inputs can be saved for
offline re-runs. Every parameter can be set either as a command-line flag or as an `MHD_*` environment variable,
which is how the BMD Argo and NaaVRE workflows call the tool, and the tool reports its outcome through fixed exit
codes and a machine-readable `summary.json`. Finally, its EUNIS codes match those of
[BAT-LIST-Species_Habitats](../BAT-LIST-Species_Habitats/README.md), so mapped habitats can be checked directly
against the lists of protected habitat types.

## User inputs

The only required input is the area of interest, given either as a bounding box in longitude and latitude
(EPSG:4326) or as a GeoJSON polygon. By default the analysis grid uses the ETRS89-LAEA equal-area projection
(EPSG:3035) with 200 m cells, and users can change the projection, the cell size and the maximum grid size. Each of
the three data sources, the EMODnet bathymetry service, the EUSeaMap habitat service and the Bio-ORACLE server, can
be replaced by local files or switched off. Three seafloor variables are used by default (temperature, salinity and
current speed), chosen from ten Bio-ORACLE variables. Further settings control the class schemes and the primary
scheme used for moving-window maps, the window size, the depth-zone breaks, the BPI radii and threshold, the slope
threshold, and the number of classes, input features and random seed of the k-means clustering.

## Methods

The area of interest is first projected onto an equal-area grid, so that counts of cells are directly proportional
to areas. A padding ring is added around the area so that neighbourhood statistics at its edge are based on real
seabed values, and land is removed using the bathymetric elevation. The tool then derives the shape of the seabed:
slope from Horn (1981) gradients, rugosity as the vector ruggedness measure of Sappington et al. (2007), and a
fine-scale and a broad-scale bathymetric position index (BPI; Weiss 2001, Lundblad et al. 2006), both standardised
over the area. EUSeaMap polygons are converted to rasters attribute by attribute, with placeholder labels such as
`Na` and `Seabed` treated as missing information, and the Bio-ORACLE layers are gap-filled along the coast and
interpolated onto the grid. Cells are then classified into landforms by a rule sequence (broad BPI, then fine BPI,
then slope), into depth bands, into the EUSeaMap classes and their combination, and into k-means++ clusters computed
on the standardised terrain and environmental layers and ordered by depth. For every scheme the tool calculates the
habitat richness, the Shannon index, the Gini-Simpson and inverse Simpson indices, Pielou's evenness and the
effective number of classes over the whole area. For the primary scheme it also maps richness, Shannon, Simpson and
evenness within a moving window centred on every cell.

## Outputs

The tool writes its maps as Cloud-Optimised GeoTIFFs. The terrain file holds depth, slope, rugosity and the raw and
standardised BPI layers, the environment file holds the seafloor variables on the analysis grid, each class scheme
has its own class map, and a separate file holds the moving-window richness, Shannon, Simpson and evenness maps for
the primary scheme. Alongside the maps, `classes.csv` gives the area in square kilometres and the share of every
class. `summary.json` and `summary.csv` record the parameters, data sources and licences, the summary statistics,
the diversity of each scheme and any warnings. A quick-look image, `quicklook.png`, gives a visual overview of the
results.

## Planned future updates

Several extensions are planned. Light-based zones derived from the diffuse attenuation of light (Kd(PAR)) would
provide a zonation in areas where EUSeaMap has no biozone. Continuous heterogeneity maps, such as the standard
deviation of depth and the mean rugosity within each window, would complement the class-based indices. Support for
GeoPackage and Shapefile inputs would make it easier to supply areas of interest. Packaging the tool with an Argo
workflow manifest and RO-Crate metadata would make it a ready-to-use step in BMD and NaaVRE workflows. Adding the
EUSeaMap confidence layers would allow habitat classes of low confidence to be flagged in the results.

## Policy relevance

The tool's outputs support several areas of EU marine policy. Under the Marine Strategy Framework Directive they
provide evidence on habitat extent and heterogeneity for Descriptor 1 (biodiversity) and on seafloor integrity for
Descriptor 6, because the EUNIS classes can be translated into the MSFD broad habitat types of Commission Decision
(EU) 2017/848; BAT-Policy already compiles these extent tables. For the Habitats Directive and the Natura 2000
network, the EUNIS classes identify candidate Annex I habitat types, such as sandbanks (1110) and reefs (1170), which
supports site descriptions and the habitat parameters reported under Article 17; habitat diversity has already been
computed for 356 Natura 2000 sites. For the Nature Restoration Regulation and the EU Biodiversity Strategy 2030 target
of protecting 30 % of the seas, comparable heterogeneity indices can help select, compare and set baselines for sites
to be protected or restored, provided that the sites are analysed with the same resolution, window size, BPI radii
and depth breaks. In maritime spatial planning and in the OSPAR and HELCOM regional assessments, diversity hotspots
and rare habitat classes offer a layer for judging sensitivity to pressures such as bottom trawling, cables and
offshore wind farms. These uses come with an important caveat: habitat diversity is a proxy rather than a measure of
species diversity, and EUSeaMap is a broad-scale model rather than a survey map, so the results support these
assessments but do not replace them. The full mapping to EU policy instruments is given in
[DOCS-policy_eu_marine_biodiversity.md](../../docs/DOCS-policy_eu_marine_biodiversity.md).
