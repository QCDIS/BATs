# BAT-marine_habitat_diversity: one-page description

**Marine habitat and seafloor diversity** · Python 3.12, Docker image `bmd-bat-marine-habitat-diversity:1.0.0` ·
Biodiversity Meets Data (BMD) · Code licence Apache 2.0 · Details: [README](README.md), [REPORT](REPORT.md), [VALIDATION](VALIDATION.md)

## Overview

This BAT maps the habitat and seafloor classes of a marine area of interest (AOI) and measures **how heterogeneous**
they are. For one AOI it combines four things on a single equal-area grid:
- **Seabed shape**, derived from EMODnet bathymetry.
- **Substrate, biological zone and EUNIS habitat**, from the EUSeaMap 2025 broad-scale habitat model.
- **Depth zones.**
- **Seafloor conditions** from Bio-ORACLE v3.

From these it builds class maps and computes habitat diversity indices, for the whole area and in a moving window.
Habitat heterogeneity is a widely used proxy for the variety of niches available to marine species.

## Current status

- **Version 1.0.0**, a single Python file (`habitat_diversity_analysis.py`). It reads all defaults from one
  configuration block at the top of the file.
- **Validated on 2026-12-01** ([VALIDATION.md](VALIDATION.md)) on six runs, from the Iroise Sea at 200 m to the whole
  MPA Europe extent at 5 km:
  - 36 offline and 38 online tests pass.
  - The 7 error cases exit with the expected codes.
  - An independent output checker gives 497 PASS and 0 FAIL.
  - An offline run from the bundled sample reproduces the online run.
- **Production batch, 2026-12-05:** all **476 AOIs** in the shared AOI library ran without failures. They are
  356 Natura 2000 sites, plus MSFD regions and subregions, EEZs, ICES ecoregions, IHO sea areas and the BAT-Policy
  pilot sites. The results are in `aoi_runs/diversity/`.
- **Policy outputs:** BAT-Policy uses the results for site briefs and MSFD support tables.

## Features

- **Areas of any size.** The tool downloads data in tiles, pages through large requests and retries when a service
  fails. Large AOIs need a coarser grid and wider BPI radii (see the README's "Large AOIs" table).
- **Seven habitat class schemes:**
  - landform (a simplified Benthic Terrain Model);
  - depth zone;
  - EUSeaMap substrate;
  - EUSeaMap biozone;
  - EUNIS 2019 habitat;
  - combined zone × substrate × landform;
  - unsupervised k-means classes.
- **Robust to slow or missing services.** If the EUSeaMap service times out, the run continues without the EUSeaMap
  schemes and records a warning, unless `--habitats-required true` is set.
- **Reproducible.** Runs are deterministic: the k-means is seeded and habitat polygons are drawn in a fixed order. The
  downloaded inputs can be saved and re-run offline.
- **Ready for BMD workflows.** Every parameter is a CLI flag or an `MHD_*` environment variable, which is how
  Argo/NaaVRE call the tool. The tool uses fixed exit codes (0, 1, 2, 3) and writes a machine-readable `summary.json`.
- **Linked to the protected-habitat list.** The EUNIS codes match those in
  [BAT-LIST-Species_Habitats](../BAT-LIST-Species_Habitats/README.md), so mapped habitats can be checked against
  protected habitat types.

## User inputs

| Input | Default | Notes |
|---|---|---|
| `--aoi` (required) | — | Bounding box `minx,miny,maxx,maxy` in EPSG:4326, or a GeoJSON polygon |
| Grid | EPSG:3035, 200 m | `--crs`, `--resolution`, `--max-cells` |
| Data sources | EMODnet WCS, EUSeaMap WFS, Bio-ORACLE ERDDAP | Each can be replaced by a local GeoTIFF, GeoJSON or folder of layers, or switched off (`none`) |
| Seafloor variables | `thetao,so,sws` | Temperature, salinity and current speed; 10 Bio-ORACLE variables are available |
| Analysis settings | — | Schemes and primary scheme, window size, depth breaks, BPI radii and threshold, slope threshold, k and features for k-means, seed |

## Methods

1. **Grid.** The AOI is projected onto an equal-area grid, so cell counts are areas. The grid gets a padding ring so
   that neighbourhood statistics at the AOI edge use real seabed values. Land is masked using elevation.
2. **Seabed morphology.**
   - Slope, using Horn (1981) gradients.
   - Vector ruggedness measure (VRM; Sappington et al. 2007).
   - Fine-scale and broad-scale bathymetric position index (BPI; Weiss 2001, Lundblad et al. 2006), standardised
     over the AOI.
3. **Habitat layers.**
   - EUSeaMap polygons are rasterised per attribute. Placeholder labels (`Na`, `Seabed`) count as "no information".
   - Bio-ORACLE seafloor layers are gap-filled at the coast and interpolated to the grid.
4. **Classification.**
   - Rule-based landforms (broad BPI, then fine BPI, then slope).
   - Depth bands.
   - EUSeaMap classes, and their combination.
   - k-means++ / Lloyd clustering on the z-scored terrain and environment stack, with clusters ordered by depth.
5. **Diversity.** For every scheme, over the whole AOI: richness *S*, Shannon *H′*, Gini-Simpson, inverse Simpson,
   Pielou evenness and the effective number of classes exp(*H′*). For the primary scheme, richness, Shannon, Simpson
   and evenness are also computed in a moving window around every cell.

## Outputs

| Output | Content |
|---|---|
| `terrain_cog.tif` | Depth, slope, VRM, and BPI (raw and standardised), as a Cloud-Optimised GeoTIFF |
| `environment_cog.tif` | Seafloor environmental layers on the analysis grid |
| `class_<scheme>_cog.tif` | One class map per scheme |
| `diversity_<primary>_cog.tif` | Moving-window richness, Shannon, Simpson and evenness |
| `classes.csv` | Area (km²) and share of every class |
| `summary.json`, `summary.csv` | Parameters, sources and licences, statistics, diversity per scheme, warnings |
| `quicklook.png` | Map overview |

## Planned future updates

- **Light-based zones** from Kd(PAR) for areas without an EUSeaMap biozone.
- **Continuous heterogeneity rasters** per window, for example SD of depth and mean VRM.
- **More AOI formats:** GeoPackage and Shapefile.
- **Workflow packaging:** an Argo workflow manifest and RO-Crate metadata for BMD/NaaVRE.
- **Confidence information:** EUSeaMap confidence layers, to flag low-confidence habitat classes.

## Policy relevance

- **Marine Strategy Framework Directive (MSFD)**
  - *Descriptor 1, biodiversity:* evidence on habitat extent and heterogeneity.
  - *Descriptor 6, seafloor integrity:* EUNIS classes map to MSFD broad habitat types (Commission Decision (EU)
    2017/848), giving extent per type; BAT-Policy builds these tables.
- **Habitats Directive and Natura 2000**
  - Candidate Annex I habitat types (e.g. 1110 sandbanks, 1170 reefs) are identified from the EUNIS classes.
  - This supports site descriptions and the habitat parameters of Article 17 reporting.
  - Habitat diversity has been computed for 356 Natura 2000 sites.
- **Nature Restoration Regulation and the EU Biodiversity Strategy 2030 (30 × 30)**
  - Comparable heterogeneity indices help choose and compare sites for protection or restoration, and to set a
    baseline.
  - Compare sites only at the same settings: same resolution, window, BPI radii and depth breaks.
- **Maritime spatial planning, OSPAR and HELCOM:** habitat diversity hotspots and rare habitat classes are a layer for
  assessing sensitivity to pressures such as bottom trawling, cables and offshore wind.

**Caveat.** Habitat diversity is a proxy, not species data. EUSeaMap is a broad-scale model, not a survey map.
Results support the assessments above; they do not replace them. Full policy mapping:
[DOCS-policy_eu_marine_biodiversity.md](../../docs/DOCS-policy_eu_marine_biodiversity.md).
