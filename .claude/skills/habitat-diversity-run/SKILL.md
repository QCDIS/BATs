---
name: habitat-diversity-run
description: Run the marine habitat diversity BAT (src/BAT-marine_habitat_diversity, habitat_diversity_analysis.py) for an area of interest - seabed morphology (slope, VRM, BPI, landforms) from EMODnet bathymetry, EUSeaMap substrate/biozone/EUNIS habitats, Bio-ORACLE seafloor conditions, habitat class maps and richness/Shannon/Simpson diversity. Use for questions like "how heterogeneous is the seafloor in area X", "which EUNIS habitats occur in this MPA", or comparing habitat diversity between areas.
---

# Run the marine habitat diversity BAT

Full reference: `src/BAT-marine_habitat_diversity/README.md` (parameters, class schemes, outputs, caveats, citations); design notes in `REPORT.md`; results in `VALIDATION.md`.

## Key facts

- Required input: `--aoi` (env `MHD_AOI`) = bbox `minx,miny,maxx,maxy` in EPSG:4326 or a **GeoJSON** polygon in EPSG:4326 (no GPKG/SHP).
- Defaults: EPSG:3035 grid at 200 m, all 7 schemes (`landform, depth_zone, substrate, biozone, eunis, combined, kmeans`), primary scheme `combined` for the moving-window rasters (window 9 cells), env vars `thetao,so,sws`.
- Data (all CC-BY 4.0, online): EMODnet Bathymetry WCS, EUSeaMap 2025 WFS (`_200` generalised layer), Bio-ORACLE v3 ERDDAP. Local replacements: `--bathymetry file.tif`, `--habitats file.geojson|none`, `--env-source folder|none`.
- Grid limit `--max-cells 4000000` (padding included): for big AOIs raise `--resolution` rather than the limit.
- Exit codes: 0 ok, 1 service failure/other, 2 invalid input (bad bbox, even window, grid too large, geographic CRS), 3 not found (no sea cells, missing file, WCS/ERDDAP 404).
- The EUSeaMap WFS is sometimes very slow. By default the tool warns and skips the EUSeaMap schemes (`warnings` in `summary.json`); pass `--habitats-required true` to fail instead. Always check `warnings` before reporting.

## Run (image `bmd-bat-marine-habitat-diversity:1.0.0`; build from the repo root with `docker build -t bmd-bat-marine-habitat-diversity:1.0.0 src/BAT-marine_habitat_diversity` if missing)

```powershell
docker run --rm --name bmd-bat-marine-habitat-diversity -v "${PWD}/out:/output" bmd-bat-marine-habitat-diversity:1.0.0 --aoi "-5.25,48.30,-4.95,48.50" --save-sources true
```

- Polygon AOI: put it in the mounted folder and pass `--aoi /output/aoi.geojson` (or mount it separately read-only).
- Offline/demo: the bundled Iroise sample (`/app/data/sample_iroise/` with `bathymetry.tif`, `habitats.geojson`, `thetao/so/sws.tif`) runs with `--network none`.
- `--save-sources true` keeps the downloaded inputs in `out/sources/`, so a rerun with other parameters can reuse them offline.
- Parallel runs need unique `--name` suffixes.

## Large areas

The BAT has been validated on the SDM BAT's extents: the North Sea box `-4,51,9,61` at `--resolution 1000`, and the Europe extent `-41,20,47,89` at `--resolution 5000`. The Europe run takes about 45 min, so run it in the background. EMODnet WCS 502 bursts are retried automatically; `request failed` lines in the log show them.

## Comparing areas

Compare only runs with the same `--resolution`, `--crs`, BPI radii, window, depth breaks and scheme. All metrics depend on scale. BAT-Policy's heterogeneity ratio (site vs context box) is computed only when these match (`policy-brief` skill). For several areas, run each into its own folder and concatenate the `summary.csv` files (one row per scheme).

## Reporting results

From `summary.json` / `summary.csv` for each scheme, report richness, Shannon H′, Gini-Simpson, evenness and effective number (exp H′). Add the sea area and depth range, the dominant classes from `classes.csv` (area_km2, proportion), and the `window_diversity` stats of the primary scheme. Name the data sources and add the CC-BY citations from the README. Mention the caveats that apply: EUSeaMap is a model, k-means classes are statistical rather than ecological, and habitat diversity is not species diversity.

## Linking to the protected habitat list

EUNIS class labels (`eunis` scheme, e.g. `MC12`) can be matched to the `eunis_codes` column of `src/BAT-eu_protected_marine_lists/eu_protected_marine_habitats.csv`, which says which protected/threatened habitat types may occur in the AOI. The list uses EUNIS 2022 and EUSeaMap uses EUNIS 2019; the marine codes are the same, but say so when you report a match. BAT-Policy's aggregator does this matching systematically. It produces candidate, possible-sub-type and not-inferable habitat types, plus MSFD broad habitat types (`policy-brief` skill), so prefer it over a hand-made match.
