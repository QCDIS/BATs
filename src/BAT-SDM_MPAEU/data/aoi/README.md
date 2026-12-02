# Bundled EU marine AOIs (polygon areas of interest)

Ready-to-use polygon AOIs for `mpa_sdm_analysis.py --aoi <file>` and `mpa_sdm_ssp_analysis.py --aoi <file>`,
covering the EU marine realm from the MPA Europe study area down to single Natura 2000 sites.
All 468 files are built by [`../../build_aois.py`](../../build_aois.py) and listed in [`aois.csv`](aois.csv).
They are in the image at `/app/data/aoi/`.

```powershell
docker run --rm --name bmd-bat-sdm-mpaeu -v ${PWD}\output:/output bmd-bat-sdm-mpaeu:1.0.0 --taxonid 151324 --aoi /app/data/aoi/msfd/msfd_ans_greater_north_sea.geojson
```

## Contents

| Folder | Type(s) in `aois.csv` | Files | AOIs | Source |
|---|---|---|---|---|
| `study_area/` | `study_area` | 1 | MPA Europe study area: the irregular polygon behind the `europe` rectangle | iobis/mpaeu_studyarea v3 |
| `msfd/` | `msfd_region`, `msfd_subregion` | 13 | All MSFD marine regions together; the 4 regions (North-east Atlantic, Mediterranean, Baltic, Black Sea); the 8 subregions (ANS, ACS, ABI, AMA, MWE, MAD, MIC, MAL) | EEA MSFD regions and subregions v2 |
| `regional_seas/` | `convention_area`, `convention_subregion` | 26 | OSPAR maritime area and Regions I–V; HELCOM marine area and its 17 sub-basins; Barcelona and Bucharest Convention areas | OSPAR ODIMS, HELCOM MADS, EMODnet |
| `ices_ecoregions/` | `ices_ecoregion` | 17 | All ICES ecoregions | ICES |
| `iho_sea_areas/` | `iho_sea_area` | 29 | IHO sea areas around Europe, North Sea to Sea of Azov, Greenland Sea to Eastern Mediterranean | Marine Regions IHO v3 |
| `eez/` | `eez` | 26 | EEZ of each of the 22 coastal EU member states (Portugal and Spain also split into Azores, Madeira and Canary Islands) and their union `eu_eez_europe` | Marine Regions EEZ v12 |
| `natura2000/` | `natura2000` | 356 | Every Natura 2000 site that is ≥ 50 % marine, ≥ 100 km² and covers ≥ 10 cells of the 0.05° SDM grid (file name = sitecode) | EEA Natura 2000 end 2024, via EMODnet |

`aois.csv` columns: `aoi_id`, `name`, `type`, `scale` (`europe`, `region`, `subregion`, `national`, `site`),
`file` (path relative to this folder), `area_km2` (geodesic, WGS84, of the simplified polygon), `grid_cells`
(0.05° SDM cells whose centre is inside, i.e. the cells the tool analyses before masking), `bbox`, `source`,
`source_id` (the selected codes/MRGIDs/names), `source_url`, `version`, `licence`, `attribution`, `retrieved`, `note`.
Each GeoJSON is one feature whose properties repeat these fields plus the processing steps.

## Processing

`build_aois.py`, for each AOI: download (WFS / ArcGIS REST as GeoJSON in EPSG:4326, or a file; cached in
`.aoi_cache/`) → select by attribute → reproject to EPSG:4326 → `make_valid`, keep polygon parts → dissolve →
Douglas-Peucker simplification (0.01° for Europe/regions/subregions, 0.005° for EEZs, 0.002° for sites; a fifth of
a grid cell or less) → drop parts and holes smaller than a quarter of a grid cell → round to 4 decimals → write.
The tool keeps a cell when its centre is inside the polygon, so the simplification only affects cells cut by a
boundary or the coast. Sources use different coastlines and generalisations (e.g. EEA vs. Marine Regions),
so their polygons do not line up exactly; land cells are removed by the SDM masks in any case.

Rebuild (about one hour, mostly dissolving the large region polygons; the download cache makes re-runs faster):

```powershell
docker run --rm --entrypoint python -v ${PWD}:/work -w /work bmd-bat-sdm-mpaeu:1.0.0 build_aois.py
```

Options: `--only ID,ID` (rebuild some AOIs, keep the other index rows), `--no-natura2000`, `--refresh`, `--list`,
`--out`, `--cache-dir`, `--timeout` (env `MPA_AOI_*`). Exit codes: 0 ok, 1 download/other error, 2 invalid input,
3 selection matched nothing.

## Sources, licences and attribution

Accessed and tested on 2026-12-02. All bundled data allow redistribution of derived (simplified) copies with
attribution. Each file's `attribution` property holds the text to cite.

| Source | Publisher | Version | Access used | Licence | Attribution |
|---|---|---|---|---|---|
| MPA Europe study area | OBIS / IOC-UNESCO, MPA Europe ([iobis/mpaeu_studyarea](https://github.com/iobis/mpaeu_studyarea)) | `mpa_europe_starea_v3.gpkg`, commit `723a9f6` (2025-03-24) | raw GitHub file pinned to the commit | MIT (built from Marine Regions EEZ–IHO, CC BY 4.0) | MPA Europe study area, OBIS/IOC-UNESCO; Flanders Marine Institute (Marine Regions) |
| MSFD regions and subregions | European Environment Agency ([datahub](https://www.eea.europa.eu/en/datahub/datahubitem-view/a60e171d-e2a8-4dc5-a765-c2bdabbdbce6)) | version 2, 2022-10-14 | EMODnet Human Activities WFS `emodnet:reportingunits` (the EEA servers returned HTTP 503 on 2026-12-02) | CC BY 4.0 | © EEA; "This data was downloaded from the EMODnet Portal". Working tool only: not Member States' marine waters or legal boundaries |
| OSPAR maritime area, Regions I–V | OSPAR Commission ([ODIMS](https://odims.ospar.org/)) | maritime area 2020-10 v001; regions 2017-01 v003 (2024-04-25) | ODIMS GeoServer WFS `odims:ospar_maritime_area_2020_10_001`, `odims:ospar_regions_2017_01_003` | CC0 1.0 | "Data Source: OSPAR Data and Information Management System" (suggested). Not legally binding |
| HELCOM marine area and sub-basins | HELCOM ([MADS](https://maps.helcom.fi/), [metadata](https://metadata.helcom.fi/)) | assessment units 2022, levels 1 and 2 | ArcGIS REST `MADS/Monitoring/MapServer/87` and `/107` | "Data can be used freely given that the source (HELCOM) is cited" | Source: HELCOM |
| Barcelona and Bucharest Convention areas | EMODnet Human Activities (originator CETMAR) | retrieved 2026-12-02 | WFS `emodnet:barcelona`, `emodnet:bucharest` | CC BY 4.0 | "This data was downloaded from the EMODnet Portal (https://emodnet.ec.europa.eu/en/). The data originator is CETMAR." The Bucharest polygon includes the Sea of Azov |
| ICES ecoregions | ICES Spatial Facility ([gis.ices.dk](https://gis.ices.dk/sf/)) | `ICES_ecoregions_20171207_erase_ESRI` | `https://gis.ices.dk/shapefiles/ICES_ecoregions.zip` | CC BY 4.0 (ICES Data Policy 2021) | "ICES Spatial Facility, ICES, Copenhagen." |
| IHO Sea Areas | Flanders Marine Institute (VLIZ), [Marine Regions](https://www.marineregions.org/) | v3 (2018), doi:[10.14284/323](https://doi.org/10.14284/323) | VLIZ WFS `MarineRegions:iho`, by IHO `id` | CC BY 4.0 | Flanders Marine Institute (2018). IHO Sea Areas, version 3 |
| EEZ (200 NM) | Flanders Marine Institute (VLIZ), Marine Regions | v12 (2023-10-25), doi:[10.14284/632](https://doi.org/10.14284/632) | VLIZ WFS `MarineRegions:eez`, by MRGID | CC BY 4.0 | Flanders Marine Institute (2023). Maritime Boundaries Geodatabase, version 12 |
| Natura 2000 sites | EEA / European Commission DG ENV, via EMODnet Human Activities (originator Cogea) | end 2024, doi:[10.2909/91357f39-7866-41ce-b447-43905c364ec8](https://doi.org/10.2909/91357f39-7866-41ce-b447-43905c364ec8) | WFS `emodnet:natura2000areas` (same service as `src/BAT-Policy/fetch_aois.py`) | CC BY 4.0 | Natura 2000, DG ENV / EEA; "This data was downloaded from the EMODnet Portal… The data originator is Cogea Srl." Only Member States' data are authentic |

Marine Regions asks users not to offer its products for download elsewhere. This is a request, not a licence condition (the
CC BY licence prevails). Only small simplified subsets are bundled here; use marineregions.org for authoritative data.
The boundaries have no legal value.

## Not bundled, and why

- **Protected Planet / WDPA (UNEP-WCMC):** the terms forbid redistributing the data. National MPAs outside Natura 2000
  can be fetched by each user under those terms and passed as a GeoJSON file.
- **GFCM geographical subareas (GSAs):** no licence statement found, so not redistributed.
- **Natura 2000 sites below 10 SDM grid cells** (148 of 504 candidates ≥ 50 % marine and ≥ 100 km²) and less marine
  sites: too small for a 0.05° grid. Build one with `src/BAT-Policy/fetch_aois.py --site CODE` if needed.
- **Non-EU waters** (Norway, UK, Iceland, Türkiye, …) as separate EEZ AOIs; they are inside the study area, MSFD/OSPAR/ICES/IHO
  polygons where those cover them.
- **OSPAR MPA network, EMODnet national MPAs:** largely overlap Natura 2000; can be added to `build_aois.py` later.
