# BAT-marine_habitat_diversity — marine habitat and seafloor diversity (Python, Docker)

A single-file Python BAT (`habitat_diversity_analysis.py`) that **maps the habitat and seafloor classes of an area of
interest and measures how heterogeneous they are**. It combines seabed morphology from bathymetry, seabed substrate
and biological zone from the EMODnet broad-scale habitat model (EUSeaMap), and seafloor environmental conditions
(temperature, salinity, current speed) from Bio-ORACLE.

For one AOI (bbox or GeoJSON polygon), the tool:

1. Fetches **bathymetry** (EMODnet Bathymetry DTM, WCS, ~115 m) or reads a local GeoTIFF, and projects it onto an
   **equal-area grid** (default EPSG:3035 ETRS89-LAEA, 200 m cells). Land (elevation ≥ 0) is masked.
2. Derives **seabed morphology**: slope (Horn 1981), vector ruggedness measure VRM (Sappington et al. 2007),
   fine- and broad-scale **bathymetric position index** (BPI; Weiss 2001, Lundblad et al. 2006) and a
   **benthic terrain landform** class (broad depression, broad crest, slope, local depression, local crest, flat).
3. Fetches the **EUSeaMap 2025** polygons (EMODnet Seabed Habitats WFS) and rasterises **substrate**,
   **biological zone** and **EUNIS 2019 habitat**.
4. Fetches **seafloor environmental layers** from **Bio-ORACLE v3** (ERDDAP, `depthmax` = at the seabed; default
   `thetao` temperature, `so` salinity, `sws` current speed), or reads a folder of GeoTIFFs.
5. Builds habitat **class maps** for up to seven schemes (see below), including a **combined** zone × substrate ×
   landform class and **unsupervised k-means classes** on the terrain + environment stack.
6. Computes **habitat diversity** per scheme for the whole AOI (richness, Shannon H′, Gini-Simpson, inverse Simpson,
   Pielou evenness, effective number of classes = exp H′) and **moving-window diversity rasters** (richness, Shannon,
   Simpson, evenness) for one primary scheme.
7. Writes COGs, `classes.csv`, `summary.json`, `summary.csv` and a quick-look PNG.

![quick-look of the Iroise Sea validation run](docs/quicklook_iroise.png)

## Class schemes

| Scheme | Classes | Built from |
|---|---|---|
| `landform` | 1 Broad depression, 2 Broad crest / high, 3 Slope, 4 Local depression, 5 Local crest, 6 Flat | Standardised broad BPI (± `--bpi-threshold` SD) first, then standardised fine BPI, then slope ≥ `--slope-threshold`; the rest is Flat. A simplified Benthic Terrain Model (Lundblad et al. 2006; Walbridge et al. 2018) |
| `depth_zone` | `0-30 m`, `30-80 m`, … (from `--depth-breaks`) | Bathymetry |
| `substrate` | e.g. Rock or other hard substrata, Coarse substrate, Mixed sediment, Sand, Muddy sand, Fine mud … | EUSeaMap attribute `substrate` |
| `biozone` | Infralittoral, Shallow circalittoral, Deep circalittoral, Upper bathyal, … | EUSeaMap attribute `biozone` (light, depth and energy based) |
| `eunis` | EUNIS 2019 codes, e.g. `MC12: Atlantic circalittoral rock` | EUSeaMap attribute `eunis2019d` |
| `combined` | `biozone \| substrate \| landform` (falls back to `depth_zone \| landform` without EUSeaMap) | Cross-product of the above; only combinations present in the AOI get a code |
| `kmeans` | `K1` … `Kk`, ordered by mean depth | k-means++ / Lloyd (numpy, seeded) on standardised `--kmeans-features` (default depth, slope, VRM, broad BPI and all environmental layers) |

The EUNIS habitat codes match those in [BAT-eu_protected_marine_lists](../BAT-eu_protected_marine_lists/README.md)
(`eu_protected_marine_habitats.csv`, EUNIS 2022 column), so a habitat class map can be cross-checked against the
protected habitat list.

## Data sources (endpoints verified 2026-12-01)

| Input | Default source | Access | Resolution | Licence |
|---|---|---|---|---|
| Bathymetry | EMODnet Bathymetry DTM, coverage `emodnet__mean` (latest DTM) | WCS 2.0.1 `https://ows.emodnet-bathymetry.eu/wcs`, `GetCoverage … subset=Lat(…)&subset=Long(…)&format=image/tiff`. Values are elevation in m (negative = below sea level); land has positive values, no nodata | 1/16 arc-minute (~115 m N–S) | CC-BY 4.0 |
| Seabed habitats | EMODnet Seabed Habitats **EUSeaMap 2025**, layer `emodnet_view:eusm2025_eunis2019_{200,400,800}` (generalised; chosen by resolution, see below; `_full` also exists) | WFS 2.0.0 `https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs`, GeoJSON, bbox in EPSG:4326 (lon,lat order). Attributes `substrate`, `biozone`, `energy`, `eunis2019c`, `eunis2019d`, `all2019d`, … | polygons | CC-BY 4.0 |
| Seafloor environment | **Bio-ORACLE v3** `{var}_baseline_2000_2019_depthmax` (2000–2018 for biogeochemistry), variable `{var}_mean`, last decade (2010–2019) | ERDDAP griddap CSV `https://erddap.bio-oracle.org/erddap/griddap/<dataset>.csv?<var>[(last)][lat][lon]` | 0.05° | CC-BY 4.0 |

Copernicus Marine products need a login, so they are not fetched directly. Bio-ORACLE v3 is itself built from
Copernicus Marine reanalyses. To use your own layers (Copernicus Marine, model output, survey grids), put
`<var>.tif` files in a folder and pass `--env-source <folder>`.

Service limits (checked 2026-12-01) and how the tool handles them:
- **WCS size limit.** The bathymetry WCS answers HTTP 500 for boxes larger than about 3 × 3° (a 3 × 3° box at full
  resolution, 37 MB, works; 4 × 4° fails, also with `SCALEFACTOR`). Larger AOIs are fetched in **tiles of ≤ 2°**
  (with a 0.02° overlap) and mosaicked. When the grid is coarse, the WCS `SCALEFACTOR` is set so the source is
  about one third of the target cell (e.g. 0.348 at 1 km, ~190 m source cells); then the cells are averaged locally.
- **WFS feature limit.** The WFS returns **at most 1,000 features** per request. When `numberMatched` is larger, the
  tool pages from `startIndex=0` with `count=1000` and de-duplicates by feature id; a warning is written if features
  are still missing.
- **EUSeaMap layer size.** The full-resolution layer (`_full`) returned 29 MB for 5 features in a 0.3° box (whole
  dissolved polygons). `--eusm-layer auto` therefore picks the generalised layer for the grid: `_200` below 400 m,
  `_400` below 800 m, `_800` from 800 m. For the North Sea bbox `-4,51,9,61` the `_800` layer has about 36,000
  features (`_200`: about 102,000).

- **Fetch box.** All requests cover only the AOI plus the padding distance. They do not cover the whole lon/lat
  envelope of the projected grid, which for the MPA Europe extent in EPSG:3035 would be -92…108 °E.

**Large AOIs**: scale the cell size and the BPI radii together, so that `--max-cells` (4 million, padding included)
is not exceeded and the landforms keep the same meaning in cells:

| AOI (as in BAT-SDM_MPAEU) | Suggested settings | Data requests |
|---|---|---|
| North Sea `-4,51,9,61` | `--resolution 1000 --bpi-fine 1000,5000 --bpi-broad 5000,25000` | ~70 WCS tiles, ~36 WFS pages (`_800`) |
| MPA Europe study area `-41,20,47,89` (SDM default `europe`) | `--resolution 5000 --bpi-fine 5000,25000 --bpi-broad 25000,125000 --timeout 300` | ~1,500 WCS tiles, ~190 WFS pages (`_800`, 192,371 features) |

At 200 m the North Sea would be about 27 million cells and the Europe extent about 1.7 billion.

Coastal Bio-ORACLE cells that are missing are filled with the nearest valid value on the 0.05° grid before
bilinear resampling, so every sea cell gets a value.

## Input parameters

Every parameter can be given as a CLI flag **or** an environment variable. The CLI flag wins over the environment
variable, and the environment variable wins over the default. Boolean values accept `true/false/1/0/yes/no/on/off`.
Runs that use only environment variables work (that is how Argo/NaaVRE call the tool).

| Name | CLI flag | Env var | Type | Default | Allowed | Description |
|---|---|---|---|---|---|---|
| aoi | `--aoi` | `MHD_AOI` | str | — (**required**) | bbox `minx,miny,maxx,maxy` (EPSG:4326) or path to a GeoJSON Polygon/MultiPolygon (EPSG:4326) | Area of interest. Cells are kept when their centre is inside |
| crs | `--crs` | `MHD_CRS` | str | `EPSG:3035` | any projected CRS in metres | Analysis grid. Equal-area recommended (class areas = n cells × res²) |
| resolution | `--resolution` | `MHD_RESOLUTION` | float | `200` | > 0 (m) | Cell size. Bathymetry is averaged when the cell is ≥ 1.5× the source cell, else bilinear |
| bathymetry | `--bathymetry` | `MHD_BATHYMETRY` | str | `emodnet` | `emodnet` or GeoTIFF path | Elevation in m (negative below sea level), any CRS |
| habitats | `--habitats` | `MHD_HABITATS` | str | `emodnet` | `emodnet`, GeoJSON path (EPSG:4326, EUSeaMap attribute names), `none` | Source of substrate / biozone / EUNIS |
| habitats_required | `--habitats-required` | `MHD_HABITATS_REQUIRED` | bool | `false` | true/false | If the EUSeaMap WFS times out: `false` = warn and skip the EUSeaMap schemes, `true` = fail |
| env_source | `--env-source` | `MHD_ENV_SOURCE` | str | `biooracle` | `biooracle`, folder with `<var>.tif`, `none` | Seafloor environmental layers |
| env_vars | `--env-vars` | `MHD_ENV_VARS` | list | `thetao,so,sws` | `thetao, so, sws, o2, ph, no3, po4, si, chl, phyc` (any names for a folder) | Environmental variables |
| schemes | `--schemes` | `MHD_SCHEMES` | list | all 7 | `landform, depth_zone, substrate, biozone, eunis, combined, kmeans` | Class schemes to compute |
| primary_scheme | `--primary-scheme` | `MHD_PRIMARY_SCHEME` | str | `combined` | one of the schemes | Scheme for the moving-window diversity rasters (added to `schemes` if missing) |
| window | `--window` | `MHD_WINDOW` | int | `9` | odd ≥ 3 (cells) | Moving-window size (9 × 200 m = 1.8 km) |
| window_min_valid | `--window-min-valid` | `MHD_WINDOW_MIN_VALID` | float | `0.5` | (0, 1] | Minimum fraction of classified cells in a window; otherwise nodata |
| depth_breaks | `--depth-breaks` | `MHD_DEPTH_BREAKS` | list | `30,80,200,1000` | positive, increasing (m) | Depth-zone breaks |
| bpi_fine | `--bpi-fine` | `MHD_BPI_FINE` | list | `200,1000` | `inner,outer` m | Fine BPI annulus radii |
| bpi_broad | `--bpi-broad` | `MHD_BPI_BROAD` | list | `1000,5000` | `inner,outer` m | Broad BPI annulus radii |
| bpi_threshold | `--bpi-threshold` | `MHD_BPI_THRESHOLD` | float | `1.0` | > 0 (SD units) | Standardised BPI cut-off for crests / depressions |
| slope_threshold | `--slope-threshold` | `MHD_SLOPE_THRESHOLD` | float | `2.0` | > 0 (°) | Slope above which a broad-neutral, fine-neutral cell is `Slope` |
| vrm_window | `--vrm-window` | `MHD_VRM_WINDOW` | int | `3` | odd ≥ 3 | VRM neighbourhood |
| n_clusters | `--n-clusters` | `MHD_N_CLUSTERS` | int | `6` | ≥ 2 | k-means classes |
| kmeans_features | `--kmeans-features` | `MHD_KMEANS_FEATURES` | list | `depth,slope,vrm,bpi_broad,env` | `depth, slope, vrm, bpi_fine, bpi_broad, env` or env var names | k-means features (z-scored) |
| seed | `--seed` | `MHD_SEED` | int | `42` | int | k-means seed (runs are deterministic) |
| min_depth | `--min-depth` | `MHD_MIN_DEPTH` | float | `0` | m | Cells shallower than this are treated as land |
| max_cells | `--max-cells` | `MHD_MAX_CELLS` | int | `4000000` | > 0 | Refuse larger grids (padding included) |
| save_sources | `--save-sources` | `MHD_SAVE_SOURCES` | bool | `false` | true/false | Save the downloaded raw inputs in `OUTPUT_DIR/sources/` (reusable with `--bathymetry/--habitats/--env-source`) |
| png | `--png` | `MHD_PNG` | bool | `true` | true/false | Write `quicklook.png` |
| output_dir | `--output-dir` | `MHD_OUTPUT_DIR` | path | `./output` (`/output` in the image) | writable dir | Output directory |
| wcs_url, bathy_coverage | `--wcs-url`, `--bathy-coverage` | `MHD_WCS_URL`, `MHD_BATHY_COVERAGE` | str | see Data sources | | EMODnet Bathymetry endpoint and coverage (e.g. `emodnet__mean_2022`) |
| wfs_url | `--wfs-url` | `MHD_WFS_URL` | str | see Data sources | | EUSeaMap WFS endpoint |
| eusm_layer | `--eusm-layer` | `MHD_EUSM_LAYER` | str | `auto` | `auto` or a type name such as `emodnet_view:eusm2025_eunis2019_200` | EUSeaMap layer; `auto` = `_200` below 400 m, `_400` below 800 m, else `_800` |
| erddap_url | `--erddap-url` | `MHD_ERDDAP_URL` | str | `https://erddap.bio-oracle.org/erddap/griddap` | | Bio-ORACLE ERDDAP |
| timeout | `--timeout` | `MHD_TIMEOUT` | int | `180` | s | Hard limit on the total time of one HTTP attempt (3 attempts; 2 for the WFS) |
| log_level | `--log-level` | `MHD_LOG_LEVEL` | str | `INFO` | `DEBUG, INFO, WARNING, ERROR` | Logs go to stderr |

The analysis grid is padded by the broad BPI outer radius plus one window, so BPI and window values at the AOI
edge are not truncated by the grid edge. Padding cells are not written to the outputs.

**Where the values live in the code.** All fixed values are named constants in one `CONFIGURATION` block at the
top of `habitat_diversity_analysis.py`, grouped by topic, each with a comment giving its unit and what it controls:

1. data sources (URLs, layers, protocol versions, Bio-ORACLE datasets);
2. service limits, HTTP retries and download margins;
3. analysis defaults (the `DEFAULT_*` constants behind every default in the table above);
4. class schemes and algorithm settings (landform codes, k-means, Shannon log base);
5. geography;
6. output file names and quick-look styling;
7. exit codes.

To change a default for every run (for example a Docker image for one region), edit the `DEFAULT_*` constant;
per run, use the flag or environment variable. The other constants have no flag. They hold service limits
(e.g. `WCS_TILE_DEG`, `WFS_PAGE`, `HTTP_5XX_MIN_ATTEMPTS`) and fixed algorithm settings (e.g. `KMEANS_MAX_ITER`,
`AVERAGE_RESAMPLING_FACTOR`, `SHANNON_LOG_BASE` = e, so Shannon is in nats). Changing them changes the results
or how the services are used, so re-run the validation afterwards.

## Exit codes

| Code | Meaning | Examples |
|---|---|---|
| 0 | success | |
| 1 | other error | unexpected exception, a service failing after all retries |
| 2 | invalid input | missing/bad `--aoi`, even `--window`, unknown scheme or env variable, grid > `--max-cells`, geographic `--crs` |
| 3 | not found | local file missing, WCS/ERDDAP 400/404, no sea cells in the AOI (land or outside coverage), primary scheme impossible without EUSeaMap |

Errors are logged with a clear `ERROR` line on stderr.

## Outputs (in `--output-dir`)

| File | Content |
|---|---|
| `terrain_cog.tif` | float32, 7 bands: `depth_m`, `slope_deg`, `vrm`, `bpi_fine_m`, `bpi_broad_m`, `bpi_fine_z`, `bpi_broad_z`; nodata −9999 |
| `environment_cog.tif` | float32, one band per environmental variable (on the analysis grid) |
| `class_<scheme>_cog.tif` | uint16 class codes, 0 = nodata / land / outside AOI; legend in `classes.csv` |
| `diversity_<primary>_cog.tif` | float32, 4 bands: `richness`, `shannon`, `simpson`, `evenness` in the moving window |
| `classes.csv` | `scheme, code, label, n_cells, area_km2, proportion` |
| `summary.json` | parameters, sources (URLs + licences), grid, area, terrain and environment statistics (mean, sd, min, p10, median, p90, max), `diversity` per scheme with the class table, `window_diversity` statistics, k-means centres, warnings, outputs, runtime |
| `summary.csv` | one row per scheme: AOI, resolution, sea area, depth mean/sd, slope mean, VRM mean, richness, Shannon, Simpson, inverse Simpson, evenness, effective number, classified area/fraction |
| `quicklook.png` | bathymetry, landform, primary classes and moving-window Shannon |
| `sources/` | only with `--save-sources true`: `bathymetry.tif`, `habitats.geojson`, `<var>.tif` |

Diversity formulas, with p_i the share of class i among classified cells of the AOI or window:
richness S = number of classes present; Shannon H′ = −Σ p_i ln p_i; Gini-Simpson D = 1 − Σ p_i²;
inverse Simpson = 1 / Σ p_i²; Pielou J = H′ / ln S (S > 1); effective number = exp H′ (Hill number of order 1; Jost 2006).

## Build and run

```powershell
docker build -t bmd-bat-marine-habitat-diversity:1.0.0 src/BAT-marine_habitat_diversity
```

Online run (Iroise Sea, Brittany):

```powershell
docker run --rm --name bmd-bat-marine-habitat-diversity -v "${PWD}/out:/output" bmd-bat-marine-habitat-diversity:1.0.0 --aoi "-5.25,48.30,-4.95,48.50"
```

Whole North Sea (same AOI as BAT-SDM_MPAEU) at 1 km:

```powershell
docker run --rm --name bmd-bat-marine-habitat-diversity -v "${PWD}/out_ns:/output" bmd-bat-marine-habitat-diversity:1.0.0 --aoi "-4,51,9,61" --resolution 1000 --bpi-fine 1000,5000 --bpi-broad 5000,25000
```

MPA Europe study-area extent at 5 km (takes tens of minutes, mostly for the EUSeaMap WFS pages):

```powershell
docker run --rm --name bmd-bat-marine-habitat-diversity -v "${PWD}/out_eu:/output" bmd-bat-marine-habitat-diversity:1.0.0 --aoi "-41,20,47,89" --resolution 5000 --bpi-fine 5000,25000 --bpi-broad 25000,125000 --timeout 300
```

Offline run from the bundled sample (no network):

```powershell
docker run --rm --name bmd-bat-marine-habitat-diversity --network none -v "${PWD}/out:/output" bmd-bat-marine-habitat-diversity:1.0.0 --aoi "-5.25,48.30,-4.95,48.50" --bathymetry /app/data/sample_iroise/bathymetry.tif --habitats /app/data/sample_iroise/habitats.geojson --env-source /app/data/sample_iroise
```

Environment variables only (Argo/NaaVRE style), with a polygon AOI and EUNIS as the primary scheme:

```powershell
docker run --rm --name bmd-bat-marine-habitat-diversity -e MHD_AOI=/output/aoi.geojson -e MHD_RESOLUTION=250 -e MHD_PRIMARY_SCHEME=eunis -v "${PWD}/out:/output" bmd-bat-marine-habitat-diversity:1.0.0
```

Without Docker: `pip install -r requirements.txt`, then `python habitat_diversity_analysis.py --aoi … --output-dir out`.

## Tests

```powershell
docker run --rm --name bmd-bat-marine-habitat-diversity --network none --entrypoint python -w /app bmd-bat-marine-habitat-diversity:1.0.0 -m pytest -q
```

- `tests/test_unit.py` (offline): parameter handling (CLI > env > default, invalid values), terrain derivatives on
  analytic surfaces (slope of a plane incl. along a coastline, BPI of a hill/pit/plane, VRM flat vs rough), landform
  rules, depth zones, diversity formulas, moving-window diversity against a brute-force loop, k-means on separated
  blobs, end-to-end runs on a synthetic seascape (bbox, polygon, land, env-only, error codes) and on the bundled real
  Iroise sample.
- `tests/test_integration_online.py`: live EMODnet / Bio-ORACLE run; skipped unless `MHD_RUN_INTEGRATION=1`.
- `tests/validate_outputs.py RUN_DIR …`: independent checker. It recounts diversity from the class rasters in plain
  Python, brute-forces the window rasters at random cells, recomputes slope with `numpy.gradient`, compares the output
  depth with the raw source bathymetry, and checks `classes.csv`, the k-means ordering and the environment layers.
- `run_validation.sh [OUT_DIR]` (Git Bash): build → pytest online/offline → real runs → offline reproduction →
  env-only run → error cases → `validate_outputs.py`, all logged to `OUT_DIR/commands_and_results.txt`.
  Results: [VALIDATION.md](VALIDATION.md).

## Files

| File | Purpose |
|---|---|
| `habitat_diversity_analysis.py` | the tool |
| `Dockerfile`, `requirements.txt`, `.dockerignore` | image `bmd-bat-marine-habitat-diversity:1.0.0` (python:3.12-slim-bookworm, non-root uid 1000) |
| `data/sample_iroise/` | offline sample (EMODnet bathymetry, EUSeaMap polygons, Bio-ORACLE layers) for the Iroise Sea; provenance in `SOURCE.md` |
| `tests/` | unit, integration and independent output checks |
| `run_validation.sh` | full in-Docker validation |
| `VALIDATION.md` | validation results |
| `REPORT.md` | task, plan, design decisions and implementation steps |
| `docs/quicklook_{iroise,capdecreus,northsea,europe}.png` | quick-looks from the validation runs |
| `validation_runs_20261201T103238Z/` | latest validation output (all 6 areas incl. the BAT-SDM_MPAEU North Sea and Europe extents) |

## Caveats

- **Scale dependence.** All metrics depend on the cell size, the BPI radii, the window size and the class scheme.
  Compare areas only with the same parameters. The defaults suit shelf seas at 100–500 m.
- **EUSeaMap is a model**, not a survey map. It is broad-scale (1:200k generalised layer by default), and its
  confidence varies (EMODnet publishes confidence layers). About 3 % of the Iroise sea cells fall in coastal gaps
  between the generalised polygons and the DTM coastline; they stay unclassified for the EUSeaMap schemes and are
  reported in `warnings`.
- **EUSeaMap placeholders.** In the deep sea EUSeaMap often has a biozone but no substrate or EUNIS class. There
  it stores `Seabed` (substrate) and `Na` (EUNIS); in the MPA Europe extent these cover 44 % of the sea. They are
  treated as unclassified, not as habitat classes, so `classified_fraction` of the substrate and EUNIS schemes is
  much lower than 1 for continental AOIs. Labels that differ only in case (`SAND` / `Sand`) are merged.
- The generalised EUSeaMap polygons overlap slightly. They are rasterised largest first (then by feature id), so
  results do not depend on the order the WFS returns them in.
- **Landform** is a simplified BTM (six classes, SD-standardised BPI instead of BTM's ×100 integer scaling). It is
  near-coast biased: the BPI annulus only uses sea cells, so shallow cells next to land often come out as local
  depressions or crests.
- **VRM** values on smooth shelf seabed at 200 m are tiny (10⁻⁵–10⁻³); relative differences matter, not the absolute value.
- **k-means classes** are statistical, not ecological units; they change with the features, `k` and the AOI. They
  are seeded and therefore reproducible for the same inputs.
- **Environment** at 0.05° (~4–5 km) is much coarser than the terrain; it separates habitats only at large scales.
- **Diversity of classes ≠ species diversity.** Habitat heterogeneity is a proxy that often correlates with species
  diversity (Tews et al. 2004), but it is not a substitute for biological data.
- The EMODnet Seabed Habitats WFS can be slow under load (on 2026-12-01 the same bbox query took 2.6 s, 23 s and >200 s
  at different times). The tool enforces `--timeout` on the total download and, unless `--habitats-required true`,
  continues without EUSeaMap and says so in `warnings`.
- AOI polygons and habitat files must be GeoJSON in EPSG:4326 (no GeoPackage/Shapefile, to keep the image small).

## Data source licences and citation

All default inputs are CC-BY 4.0; cite them when you publish results:

- EMODnet Bathymetry Consortium (2022). *EMODnet Digital Bathymetry (DTM 2022).* EMODnet Bathymetry.
  https://doi.org/10.12770/ff3aff8a-cff1-44a3-a2c8-1910bf109f85 (WCS coverage `emodnet__mean` = latest DTM).
- EMODnet Seabed Habitats: Vasquez M. et al. *EUSeaMap — a European broad-scale seabed habitat map* (2025 release,
  EUNIS 2019 layer). https://emodnet.ec.europa.eu/en/seabed-habitats. Earlier release: Vasquez M. et al. (2021),
  EUSeaMap 2021, https://doi.org/10.13155/83528.
- Assis J., Fernández Bejarano S.J., Salazar V.W., Schepers L., Gouvêa L., Fragkopoulou E., Leclercq F.,
  Vanhoorne B., Tyberghein L., Serrão E.A., Verbruggen H., De Clerck O. (2024). Bio-ORACLE v3.0. Pushing marine data
  layers to the CMIP6 Earth System Models of climate change research. *Global Ecology and Biogeography* 33: e13813.
  https://doi.org/10.1111/geb.13813

Cite this tool as: *BMD BAT-marine_habitat_diversity v1.0.0 (2026), Biodiversity Meets Data project.* Code licence:
Apache 2.0 (repository [LICENSE](../../LICENSE)).

## References

Methods used in the tool:

- Arthur D., Vassilvitskii S. (2007). k-means++: the advantages of careful seeding. *Proceedings of the 18th Annual
  ACM-SIAM Symposium on Discrete Algorithms (SODA '07)*, 1027–1035.
- Horn B.K.P. (1981). Hill shading and the reflectance map. *Proceedings of the IEEE* 69(1): 14–47.
  https://doi.org/10.1109/PROC.1981.11918
- Jost L. (2006). Entropy and diversity. *Oikos* 113(2): 363–375. https://doi.org/10.1111/j.2006.0030-1299.14714.x
- Lundblad E.R., Wright D.J., Miller J., Larkin E.M., Rinehart R., Naar D.F., Donahue B.T., Anderson S.M.,
  Battista T. (2006). A benthic terrain classification scheme for American Samoa. *Marine Geodesy* 29(2): 89–111.
  https://doi.org/10.1080/01490410600738021
- Pielou E.C. (1966). The measurement of diversity in different types of biological collections. *Journal of
  Theoretical Biology* 13: 131–144. https://doi.org/10.1016/0022-5193(66)90013-0
- Sappington J.M., Longshore K.M., Thompson D.B. (2007). Quantifying landscape ruggedness for animal habitat
  analysis: a case study using bighorn sheep in the Mojave Desert. *Journal of Wildlife Management* 71(5): 1419–1426.
  https://doi.org/10.2193/2005-723
- Shannon C.E. (1948). A mathematical theory of communication. *Bell System Technical Journal* 27(3): 379–423.
  https://doi.org/10.1002/j.1538-7305.1948.tb01338.x
- Simpson E.H. (1949). Measurement of diversity. *Nature* 163: 688. https://doi.org/10.1038/163688a0
- Walbridge S., Slocum N., Pobuda M., Wright D.J. (2018). Unified geomorphological analysis workflows with Benthic
  Terrain Modeler. *Geosciences* 8(3): 94. https://doi.org/10.3390/geosciences8030094
- Weiss A. (2001). Topographic position and landforms analysis. Poster, ESRI User Conference, San Diego, CA.

Background on seafloor heterogeneity and habitat mapping:

- Brown C.J., Smith S.J., Lawton P., Anderson J.T. (2011). Benthic habitat mapping: a review of progress towards
  improved understanding of the spatial ecology of the seafloor using acoustic techniques. *Estuarine, Coastal and
  Shelf Science* 92(3): 502–520. https://doi.org/10.1016/j.ecss.2011.02.007
- Lecours V., Dolan M.F.J., Micallef A., Lucieer V.L. (2016). A review of marine geomorphometry, the quantitative
  study of the seafloor. *Hydrology and Earth System Sciences* 20: 3207–3244. https://doi.org/10.5194/hess-20-3207-2016
- McGarigal K., Cushman S.A., Ene E. (2012). FRAGSTATS v4: Spatial pattern analysis program for categorical and
  continuous maps. University of Massachusetts, Amherst. (Landscape Shannon/Simpson diversity indices, SHDI/SIDI.)
- Tews J., Brose U., Grimm V., Tielbörger K., Wichmann M.C., Schwager M., Jeltsch F. (2004). Animal species diversity
  driven by habitat heterogeneity/diversity: the importance of keystone structures. *Journal of Biogeography* 31(1):
  79–92. https://doi.org/10.1046/j.0305-0270.2003.00994.x
- Wilson M.F.J., O'Connell B., Brown C., Guinan J.C., Grehan A.J. (2007). Multiscale terrain analysis of multibeam
  bathymetry data for habitat mapping on the continental slope. *Marine Geodesy* 30(1–2): 3–35.
  https://doi.org/10.1080/01490410701295962

Classification and data portals:

- European Environment Agency. EUNIS marine habitat classification 2022 (revised 2019 marine section).
  https://eunis.eea.europa.eu/habitats.jsp
- EMODnet Bathymetry portal: https://emodnet.ec.europa.eu/en/bathymetry
- EMODnet Seabed Habitats portal: https://emodnet.ec.europa.eu/en/seabed-habitats
- Bio-ORACLE: https://www.bio-oracle.org
