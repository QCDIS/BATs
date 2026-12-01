# Offline sample: Iroise Sea / Ouessant (Brittany, France)

Raw inputs for the AOI `-5.25,48.30,-4.95,48.50` (EPSG:4326), saved by the tool itself with
`--save-sources true` on 2026-12-01 (`bathymetry.tif` was re-written with DEFLATE compression; values unchanged).
Used by the offline tests and the offline validation run:

```
--aoi "-5.25,48.30,-4.95,48.50" --bathymetry /app/data/sample_iroise/bathymetry.tif \
--habitats /app/data/sample_iroise/habitats.geojson --env-source /app/data/sample_iroise
```

| File | Source | Licence |
|---|---|---|
| `bathymetry.tif` | EMODnet Bathymetry DTM, WCS coverage `emodnet__mean` (1/16 arc-minute, elevation in m, land > 0), bbox -5.4302,48.1760,-4.7719,48.6219 | CC-BY 4.0, EMODnet Bathymetry Consortium |
| `habitats.geojson` | EMODnet Seabed Habitats EUSeaMap 2025, WFS layer `emodnet_view:eusm2025_eunis2019_200` (667 polygons) | CC-BY 4.0, EMODnet Seabed Habitats |
| `thetao.tif`, `so.tif`, `sws.tif` | Bio-ORACLE v3, `{thetao,so,sws}_baseline_2000_2019_depthmax`, variable `*_mean`, last time step (2010-2019), 0.05° | CC-BY 4.0, Bio-ORACLE (Assis et al. 2024) |
