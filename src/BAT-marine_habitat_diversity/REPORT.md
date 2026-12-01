# Marine habitat diversity BAT: task plan, implementation and detailed steps

This document records **what was asked**, **how it was planned**, **how it was implemented** and **each step that was
actually carried out** to build `BAT-marine_habitat_diversity` (2026-12-01). For parameters, data sources and
references, see [README.md](README.md). For the check results, see [VALIDATION.md](VALIDATION.md).

---

## 1. Task

Create a new Biodiversity Analysis Tool for **marine habitat diversity analysis** in `src/BAT-marine_habitat_diversity/`.

Goal: map and characterise the spatial diversity of marine habitats and seafloor features. Integrate:
- seabed morphology from bathymetry (slope, rugosity, BPI, landform classes),
- substrate composition,
- bathymetry and depth / light zone,
- environmental conditions (temperature, salinity, currents),

to assess how heterogeneous a marine ecosystem is.

Requested outputs: habitat / seafloor class maps for an AOI, diversity metrics (Shannon, Simpson, richness of habitat
classes, per cell / moving window and for the whole area) and a `summary.json`.

Constraints:
- Follow the repo's `new-bat` conventions: one Python file, CLI + env vars, exit codes, Dockerfile, tests,
  `run_validation.sh`, `VALIDATION.md`, README.
- Use public European data (EMODnet Bathymetry, EMODnet Seabed Habitats EUSeaMap/EUNIS, Copernicus Marine where
  possible) and ship a small offline sample or synthetic fixture so the tests run without network.
- Work only inside the new folder, plus a short entry in the root README. Do not touch other BATs. Do not commit.

Done criteria: the folder exists, the image builds, the tests pass, a validation run on a small AOI produces habitat
maps and diversity metrics, and README and VALIDATION are written.

Later additions from the user during the work:
- export this plan/implementation report;
- add references to the README;
- commit;
- re-run the validation on the same areas as BAT-SDM_MPAEU (North Sea `-4,51,9,61` and the MPA Europe extent
  `-41,20,47,89`), saved to `validation_runs_20261201T103238Z/` (§3 step 8);
- commit only the changes made for that validation.

## 2. Plan

| # | Step | Result |
|---|---|---|
| 1 | Load the `new-bat` skill; read the SDM BAT (default template) for parameter handling, COG writing, tests, validation script and docs | done |
| 2 | Verify the real data services and their layout before coding (EMODnet WCS, EUSeaMap WFS, Bio-ORACLE ERDDAP) | done, see §3 step 2 |
| 3 | Design the analysis: grid, terrain derivatives, class schemes, diversity metrics, outputs | done, see §4 |
| 4 | Write `habitat_diversity_analysis.py`, Dockerfile, requirements | done |
| 5 | First real run on a small AOI (Iroise Sea); save the raw sources as the offline sample | done |
| 6 | Write tests: offline unit + end-to-end (synthetic seascape + bundled sample), gated online test, independent `validate_outputs.py` | done (31 offline tests) |
| 7 | `run_validation.sh`: build, pytest online/offline, real runs, offline reproduction, env-only run, error cases, independent checks | done |
| 8 | README (with references), VALIDATION.md from the real output, this report, root README entry | done (commit `a852774`) |
| 9 | Extend the validation to the BAT-SDM_MPAEU areas (North Sea, MPA Europe extent); adapt data access to AOIs of that size | done (code: commit `666263a`; results: `validation_runs_20261201T103238Z/`) |

## 3. Detailed steps as executed

### Step 1: Context

- The `new-bat` skill lists the conventions (§1). `src/BAT-SDM_MPAEU/mpa_sdm_analysis.py` was used as the template
  for the `PARAMS` table (`dest, flag, env, type, default, help, choices`), env defaults with `InputError` on bad
  values, the bbox-after-flag fix (`--aoi -5.25,…`), `EXIT_*` codes, COG writing via a temporary GTiff +
  `rasterio.shutil.copy(driver="COG")`, `summary.json` / `summary.csv` and the `run_validation.sh` layout.
- No upstream code under `src/BIO-*` / `src/Example-*` covers habitat diversity, so the methods come from the
  literature (README "References").
- `BAT-eu_protected_marine_lists` maps protected habitats to EUNIS 2022; the `eunis` scheme here outputs the same
  EUNIS 2019/2022 marine codes (e.g. `MC12`), so both can be joined. No code was shared (that BAT is a CSV product).
- The shared notes folder for the session group was empty.

### Step 2: Data services checked (2026-12-01)

| Service | Check | Finding |
|---|---|---|
| EMODnet Bathymetry WCS `https://ows.emodnet-bathymetry.eu/wcs` | `GetCapabilities`, then `GetCoverage` for a 0.3°×0.2° box | Coverages `emodnet__mean`, `emodnet__mean_2016…2022`. Returns a GeoTIFF (float32, EPSG:4326, 1/960° cells). Values are elevation with land > 0 and **no nodata**, so the tool masks land by elevation |
| EMODnet Seabed Habitats WFS `…/geoserver/emodnet_open_maps/wfs` | `GetCapabilities` | 404: wrong workspace |
| `…/geoserver/emodnet_view/wfs` | `GetCapabilities`, `DescribeFeatureType` | European layers `eusm2025_{eunis2019,eunis2007,msfd,bio,ene,…}_{full,200,400,800}`. `eusm2025_eunis2019_*` has `substrate, biozone, energy, eunis2019c, eunis2019d, all2019d, all2019dl2, salinity, oxygen`. Native CRS EPSG:3857 |
| same, `GetFeature` with bbox | lat,lon bbox → 0 features; lon,lat bbox with `EPSG:4326` → features | Axis order is lon,lat for `…,EPSG:4326`. `_full`: 29 MB for 5 features (whole dissolved polygons); `_200`: 2.4 MB / 2.6 s for the same box → `_200` is the default |
| Bio-ORACLE ERDDAP `https://erddap.bio-oracle.org/erddap/griddap` | dataset index, `.das`, CSV subset | `{thetao,so,sws,swd}_baseline_2000_2019_depthmax`, biogeochemistry `_2000_2018`, `phyc _2000_2020`. Variables `<var>_mean` etc. 0.05° grid, time = decades (2000, 2010); `[(last)]` selects 2010–2019. CSV works without authentication |
| Copernicus Marine | — | Needs a login → not fetched directly; local GeoTIFFs can be given with `--env-source <folder>` |

### Step 3: Implementation (first version)

`habitat_diversity_analysis.py` (single file, ~1,200 lines, numpy/scipy/rasterio/pyproj/shapely/matplotlib):

1. **Parameters**: 33 `MHD_*` parameters in one `PARAMS` table, validated in `parse_args` (odd windows, increasing
   depth breaks, `inner<outer` BPI radii, known schemes and Bio-ORACLE variables). argparse errors become exit 2.
2. **AOI and grid** (`resolve_aoi`, `make_grid`): bbox or GeoJSON polygon in EPSG:4326, projected to `--crs`
   (default EPSG:3035), snapped to the resolution, **padded** by the broad BPI radius + one window so neighbourhood
   operations are not truncated at the AOI edge. `--max-cells` guards against huge requests.
3. **Bathymetry** (`fetch_bathymetry`, `warp_to_grid`): WCS GetCoverage for the padded grid's lon/lat bounds; reprojection
   with `average` when the target cell is ≥ 1.5× the source cell, else `bilinear`. Land = elevation ≥ −`min_depth`.
4. **Terrain**: Horn slope; VRM from unit surface normals summed over a window; BPI = elevation − mean of an annulus
   (FFT convolution, NaN-aware via a weight convolution); BPI z-scores over the AOI; landform rules (broad BPI first,
   then fine BPI, then slope, then flat).
5. **EUSeaMap** (`fetch_habitats`, `rasterize_attr`): WFS GeoJSON → shapely → grid CRS → `rasterio.features.rasterize`
   per attribute, codes assigned to sorted labels.
6. **Bio-ORACLE** (`fetch_env`): ERDDAP CSV parsed into a lat/lon array, coastal gaps filled with the nearest value,
   bilinear to the grid. Local folders of `<var>.tif` work the same way.
7. **Schemes**: landform, depth_zone, substrate, biozone, eunis, combined (codes from the unique tuples present), and
   kmeans (own numpy k-means++ / Lloyd with a seed, fitted on ≤ 200k sampled cells, clusters re-labelled by mean depth).
8. **Diversity**: whole-AOI counts → richness, Shannon, Gini-Simpson, inverse Simpson, Pielou, exp(H′). Moving
   window: one box-filter count per class (`scipy.ndimage.uniform_filter`), then the same formulas per cell, nodata where
   fewer than `window_min_valid` of the window cells are classified.
9. **Outputs**: multi-band COGs with band descriptions, `classes.csv`, `summary.json` (with source URLs and licences,
   warnings), `summary.csv` (one row per scheme), quick-look PNG, optional `sources/`.

### Step 4: First real run and offline sample

- `--aoi -5.25,48.30,-4.95,48.50 --save-sources true` (Iroise Sea / Ouessant): first attempt failed with HTTP 400,
  because `sortBy=id` is not a valid property of the WFS layer → removed. Second attempt: exit 0 in 30 s, 667 EUSeaMap
  polygons, 7 schemes, combined richness 44, Shannon 2.61.
- Quick-look checked visually: Ouessant masked as land, rock/sediment boundaries and the shelf break show as
  moving-window diversity hotspots.
- Fixed negative zero (`-0.0`) in the window minimum (clip of float residues).
- The saved sources became `data/sample_iroise/` (bathymetry re-written with DEFLATE: 1.77 MB → 0.66 MB; 2.1 MB in
  total), with provenance in `SOURCE.md`.

### Step 5: Tests and a real bug they found

- `tests/conftest.py` builds a synthetic seascape (tilted plane + Gaussian seamount + land corner, two habitat
  polygons, temperature/salinity gradients, a triangular AOI).
- `test_vrm_flat_vs_rough` failed: VRM on a perfect plane was 3×10⁻⁴ at the grid edge instead of 0. Cause: the Horn
  kernel replaced missing neighbours with the centre value, which flattens the slope along **coasts** and edges
  (it also biased slopes next to land in real runs). Fix: a missing edge neighbour is extrapolated linearly from the
  opposite neighbour (2·z₀ − z_opp); a missing corner falls back to the plane through the two adjacent edge
  neighbours. This is exact on planes; a coastline test was added (slope stays exactly atan(0.05) next to NaN cells).
- Result: 30 passed offline (31 after the feature-order test of step 6), 2 online tests skipped without `MHD_RUN_INTEGRATION=1`.

### Step 6: Validation run and service robustness

- During the first `run_validation.sh`, the online pytest hung for more than 10 minutes. `/proc/net/tcp` in the container showed an
  open connection to `34.243.56.82:443` = `ows.emodnet-seabedhabitats.eu`. With curl, the same bbox query now took
  > 200 s (2.6 s an hour earlier), and the paged form (`count`/`startIndex`) did not finish at all, while
  `GetCapabilities` answered in 0.3 s. The service was under load and was trickling data, so urllib's per-socket timeout never fired.
- Changes:
  1. `http_get` enforces `--timeout` on the **total** download time.
  2. The WFS is called once, without paging; a warning is raised if `numberMatched > numberReturned`.
  3. If the WFS fails, the run continues without the EUSeaMap schemes, with a warning (`combined` falls back to
     depth zone × landform). The new flag `--habitats-required true` turns this into a failure; the online
     integration test uses it.
- The stuck script had to be stopped; its remaining `docker run` calls then collided with the container name of the
  second run (exit 125). After stopping it and removing the container, `run_validation.sh` was run again.
- That run passed every independent check, but the offline Iroise run did **not** exactly reproduce the online one
  for the EUSeaMap schemes (substrate H′ 0.941399 vs 0.940804). Both had the same 667 polygons with identical
  geometry, but in a different order. The generalised polygons overlap slightly, so `rasterize` (last shape wins)
  depended on the WFS order. Fix: sort polygons by area (largest first), then by feature id. A test with shuffled
  overlapping polygons was added. The offline/online comparison in `run_validation.sh` now also reports a
  relative 1e-6 comparison, because the k-means centres differ in the 7th digit (floating-point summation order).
- Final run: build 0; pytest 33 passed online and 31 passed + 2 skipped offline; 4 real runs exit 0; 7 error cases
  exit 2/2/2/2/2/3/3; offline = online; `validate_outputs.py` 304 PASS; 0 leftover containers.
  Results: [VALIDATION.md](VALIDATION.md).

Key results (whole AOI, combined scheme): Iroise Sea S = 44, H′ = 2.61; Dogger Bank S = 17, H′ = 1.65 (substrate
H′ only 0.013, 99.8 % sand); Cap de Creus canyon S = 73, H′ = 3.05.

### Step 7: Documentation

- README: what it does, class schemes, data sources with the endpoint findings, parameter table, exit codes,
  outputs, diversity formulas, build/run (PowerShell), tests, files, caveats, data licences and citation, and a
  **References** section (methods, background, classification and portals).
- VALIDATION.md written from `validation_runs/commands_and_results.txt` and the run summaries.
- Root README: new row in the BAT table and in the layout tree.

### Step 8: Validation on the BAT-SDM_MPAEU areas (North Sea and MPA Europe extent)

The SDM BAT is validated on the North Sea bbox `-4,51,9,61` and uses the MPA Europe study area `-41,20,47,89` as its
default AOI. Both were added to `run_validation.sh`, at 1 km and 5 km. The BPI radii are scaled by 5 and 25, so the
landforms keep their meaning in cells. At 200 m the two AOIs would be about 27 million and 1.7 billion cells.

Service probes (2026-12-01):

| Probe | Finding |
|---|---|
| WCS `GetCoverage` for the whole North Sea, with and without `SCALEFACTOR` | HTTP 500. A 2×2° box at full resolution works (16 MB, 7.6 s), 3×3° works (37 MB), 4×4° fails, also scaled → the limit is on the source read |
| WCS `SCALEFACTOR=0.25/0.125` on 2×2° | Works and is fast (0.4 s) |
| WCS tiles over Africa / the open Atlantic / the Arctic | GeoTIFF (nodata) |
| WCS tile east of 43°E | HTTP 404 "Empty intersection after subsetting" |
| DescribeCoverage | gzip-compressed even without `Accept-Encoding`; envelope lat 11–90, lon −70.5–43 |
| WFS `resultType=hits` | North Sea `_800` 16,256 (`_200` 101,766); Europe `_800` 192,371 |
| WFS GetFeature, North Sea `_800` | Returns exactly 1,000 features (server maximum per request) |
| Grid envelope | The EPSG:3035 grid around the Europe extent spans −92…108°E, 6–88°N in lon/lat |

Implementation (commit `666263a`):
- **Tiled bathymetry.** Tiles of ≤ 2° with a 0.02° overlap and a SCALEFACTOR that gives a source about one third of
  the target cell; mosaic with `rasterio.merge`. The tile grid is clipped to the coverage envelope, empty tiles are
  skipped, and failed tiles get a second pass.
- **Paged WFS.** `--eusm-layer auto` (`_200` / `_400` / `_800` by resolution). The first trial lost 1,000 of 35,730
  features, because the unpaged first page and the paged requests come back in different orders. Once paging is
  needed it now restarts from `startIndex=0`.
- **Fetch box.** All requests are limited to the AOI plus the padding distance and clamped to ±90/±180. Without this
  the WFS rejected `90.005°N` (HTTP 400), and the Europe run would have needed about 4,000 WCS tiles.
- **Retries.** HTTP 5xx gets 7 attempts with 2–64 s backoff. The EMODnet WCS answered 502 in bursts of up to about
  30 s, which stopped two runs before this change.
- **EUSeaMap placeholders.** The first complete Europe run showed `Na` (EUNIS) as the largest class, 44 %, on the
  same cells as substrate `Seabed`. Both are placeholders for "no information" in the deep sea; they are now
  unclassified. `SAND` / `Sand` are merged, and `validate_outputs.py` checks that no placeholder labels remain.
- New tests: layer and scale choice, fetch box, tiled mosaic with a fake WCS (envelope clip, empty tiles, retried
  tile), 502 retry, placeholder/case labels. 36 offline tests in total.

Validation attempts into `validation_runs_20261201T103238Z/`:
1. North Sea and the rest passed; Europe exit 3 (empty tile east of 43°E).
2. North Sea exit 1 (502 burst); Europe failed at the WFS (lat 90.005).
3. Everything passed, but the placeholder problem showed up in the Europe classes.
4. Europe exit 1 (502 burst at tile 798).
5. **Final: everything passed.** Build 0; pytest 38 online and 36 + 2 skipped offline; 6 real runs exit 0; error
   cases 2/2/2/2/2/3/3; offline = online; 497 PASS, 1 SKIP; 0 leftover containers. The North Sea took 22 min (16
   WCS 502s, all recovered) and Europe 45 min (1,692 tiles, 194 WFS requests).

A killed earlier run left a `run_validation.sh` subshell that kept starting containers; it was found with `ps` and
killed. Results: [VALIDATION.md](VALIDATION.md).

Key results:

| AOI | Combined classes S | H′ | Dominant EUNIS |
|---|---|---|---|
| North Sea (1 km) | 167 | 2.21 | MD52 offshore circalittoral sand, 48 % |
| Europe extent (5 km) | 704 | 4.75 | MG62 Atlantic abyssal mud, 20 % of classified cells; only 46 % of the sea has an EUSeaMap substrate |

## 4. Design decisions

| Decision | Why |
|---|---|
| Equal-area projected grid (EPSG:3035) | Slope/BPI need metric distances; equal cells make class proportions area proportions |
| Padding around the AOI | BPI (5 km annulus) and windows at the AOI edge see real neighbours instead of the grid edge |
| SD-standardised BPI instead of BTM's ×100 integer scaling | Same idea; thresholds read as "1 SD above the surroundings" and are scale-free |
| EUSeaMap `_200` generalised layer | 10× smaller than `_full` and fast enough; the analysis grid (≥ 100 m) does not need the full detail |
| Bio-ORACLE instead of Copernicus Marine | Public, no login, seafloor (`depthmax`) layers; derived from Copernicus Marine reanalyses |
| Combined scheme from present tuples only | Avoids empty codes; the label shows the parts (`Deep circalittoral \| Sand \| Flat`) |
| Own k-means (numpy) | Avoids a scikit-learn dependency (~100 MB); seeded, deterministic, clusters ordered by depth |
| Moving window via one box filter per class | O(classes × cells), fast for tens of classes; checked against a brute-force loop in the tests and in `validate_outputs.py` |
| `--save-sources` | Makes offline re-runs and the bundled sample reproducible with the same code path |
| Tiles + server-side scaling instead of a coarser product | Keeps one data source (EMODnet DTM) at every scale; the source is ~1/3 of the target cell and averaged locally |
| Placeholders as unclassified | `Na` / `Seabed` mean "no information"; counting them as a habitat would inflate richness and dominate the proportions |
| Graceful WFS fallback | A slow third-party service should not make an Argo step fail when the other layers are available; the run states it in `warnings` |

## 5. Not done / possible extensions

- Light-based zones from Kd(PAR) (EUSeaMap's biozone already integrates light and is used when available).
- Continuous heterogeneity metrics per window (e.g. SD of depth, mean VRM) as extra rasters.
- GeoPackage/Shapefile AOIs (would need pyogrio/GDAL vector drivers in the image).
- Argo manifest and RO-Crate (`argo-manifest` skill).
