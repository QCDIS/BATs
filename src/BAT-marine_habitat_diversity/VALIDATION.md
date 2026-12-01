# Validation record

**Date:** 2026-12-01 (final run finished about 06:57 UTC)
**Host:** Windows 11 Pro, Docker Desktop 28.5.1, Git Bash
**Image:** `bmd-bat-marine-habitat-diversity:1.0.0` (785 MB)
**Command:** `bash run_validation.sh` (output in `validation_runs/`, full log in `validation_runs/commands_and_results.txt`)
**Test areas:**

| Run | AOI | Character |
|---|---|---|
| `iroise_online` | bbox `-5.25,48.30,-4.95,48.50`, Iroise Sea / Ouessant (Brittany) | rocky reefs, coarse sediment, island; 0–170 m |
| `dogger_online` | bbox `1.6,54.6,2.4,55.0`, Dogger Bank (North Sea) | flat sandy bank; 11–34 m |
| `iroise_offline` | same as `iroise_online`, from the bundled `data/sample_iroise/` with `--network none` | reproducibility |
| `env_only_capdecreus` | GeoJSON polygon around the Cap de Creus canyon (Gulf of Lion), env vars only, 250 m, primary scheme `eunis`, window 7, k = 5, depth breaks `50,200,1000` | shelf, canyon, bathyal; 0–1,291 m |

**Result: all checks passed.**
- Build: exit 0.
- pytest: 33 passed (online, `MHD_RUN_INTEGRATION=1`) and 31 passed + 2 skipped (offline, `--network none`).
- 4 real runs exit 0. The 7 error cases exit with the expected codes 2/2/2/2/2/3/3.
- Offline run = online run.
- `validate_outputs.py`: 304 PASS, 0 FAIL, "ALL CHECKS PASSED".
- Leftover containers: 0.

Every `docker run` uses `--rm --name bmd-bat-marine-habitat-diversity`.

## 1. Build and tests

```
### docker build
build exit=0
bmd-bat-marine-habitat-diversity:1.0.0 785MB
### pytest (network, MHD_RUN_INTEGRATION=1)
tests/test_integration_online.py::test_online_small_aoi PASSED
tests/test_integration_online.py::test_online_outside_coverage PASSED
... (31 unit tests PASSED)
============================= 33 passed in 35.75s ==============================
### pytest offline (--network none)
31 passed, 2 skipped in 7.98s
```

## 2. Real runs (default parameters unless stated: EPSG:3035, 200 m, window 9, BPI 200–1000 m / 1000–5000 m)

All four runs downloaded or read every source. The online runs used the EMODnet Bathymetry WCS (`emodnet__mean`),
the EUSeaMap 2025 WFS (`eusm2025_eunis2019_200`; 667 polygons for Iroise) and Bio-ORACLE v3 ERDDAP (`thetao`, `so`, `sws`, seafloor).

### Area, terrain and environment

| Run | Runtime | Grid | Sea area | Land/nodata in AOI | Depth mean ± SD (min–max), m | Slope mean / p90, ° | VRM mean | Temp °C | Salinity | Current m/s |
|---|---|---|---|---|---|---|---|---|---|---|
| iroise_online | 10.4 s | 132 × 133 | 468.9 km² | 5.1 % (Ouessant) | 68.8 ± 32.3 (0.0–169.7) | 0.88 / 2.09 | 7.2e-5 | 11.90 | 35.38 | 0.0044 |
| dogger_online | 23.2 s | 282 × 251 | 2,290.8 km² | 0 % | 23.7 ± 3.6 (11.2–34.3) | 0.12 / 0.28 | 2.0e-6 | 10.60 | 34.66 | 0.0136 |
| iroise_offline | 6.7 s | 132 × 133 | 468.9 km² | 5.1 % | 68.8 ± 32.3 (0.0–169.7) | 0.88 / 2.09 | 7.2e-5 | 11.90 | 35.38 | 0.0044 |
| env_only_capdecreus | 6.5 s | 177 × 148 (250 m) | 883.8 km² | 7.8 % (coast) | 372.5 ± 309.4 (0.3–1,291.3) | 4.65 / 12.89 | 1.1e-3 | 13.43 | 38.42 | 0.0175 |

### Whole-area habitat diversity (richness S, Shannon H′, Gini-Simpson D, Pielou J)

| Scheme | Iroise S / H′ / D / J | Dogger Bank S / H′ / D / J | Cap de Creus S / H′ / D / J |
|---|---|---|---|
| landform | 6 / 1.112 / 0.518 / 0.621 | 5 / 1.014 / 0.502 / 0.630 | 6 / 1.537 / 0.740 / 0.858 |
| depth_zone | 3 / 1.022 / 0.621 / 0.930 | 2 / 0.144 / 0.063 / 0.207 | 4 / 0.883 / 0.546 / 0.637 |
| substrate | 3 / 0.942 / 0.569 / 0.858 | 2 / 0.013 / 0.003 / 0.018 | 7 / 1.222 / 0.674 / 0.628 |
| biozone | 3 / 0.960 / 0.577 / 0.873 | 3 / 0.706 / 0.482 / 0.643 | 6 / 1.155 / 0.647 / 0.645 |
| eunis | 9 / 1.710 / 0.767 / 0.778 | 4 / 0.718 / 0.484 / 0.518 | 15 / 1.546 / 0.729 / 0.571 |
| combined | **44 / 2.608 / 0.853 / 0.689** | **17 / 1.653 / 0.726 / 0.583** | **73 / 3.047 / 0.910 / 0.710** |
| kmeans | 6 / 1.440 / 0.701 / 0.803 | 6 / 1.619 / 0.787 / 0.903 | 5 / 1.414 / 0.725 / 0.879 |

Dominant EUNIS 2019 classes:
- Iroise: MD32 Atlantic offshore circalittoral coarse sediment 40.7 %, MC32 Atlantic circalittoral coarse sediment 14.9 %, MB12 Atlantic infralittoral rock 12.9 %.
- Dogger Bank: MC52 Atlantic circalittoral sand 60.8 %, MB52 Atlantic infralittoral sand 38.3 %.
- Cap de Creus: MD451 Mediterranean open-sea detritic bottoms on shelf-edge 37.8 %, MF65 lower bathyal mud 30.4 %, ME65 upper bathyal mud 17.0 %.

### Moving-window diversity (primary scheme)

| Run | Scheme, window | Window richness mean / max | Window Shannon mean / max |
|---|---|---|---|
| iroise_online | combined, 9 × 200 m = 1.8 km | 5.20 / 17 | 0.935 / 2.578 |
| dogger_online | combined, 1.8 km | 3.71 / 10 | 0.788 / 2.123 |
| env_only_capdecreus | eunis, 7 × 250 m = 1.75 km | 1.67 / 7 | 0.258 / 1.867 |

Interpretation check: the results rank the areas as expected. The rocky, island-fringed Iroise Sea and the Cap de
Creus canyon are far more heterogeneous than the Dogger Bank:
- Dogger Bank substrate H′ = 0.013: 99.8 % is sand.
- Dogger Bank depth zones H′ = 0.144.
- Dogger Bank mean slope 0.12° versus 0.88° (Iroise) and 4.65° (canyon).

The Dogger Bank still gets 17 combined classes, because its landform classes (broad crests and depressions of the
sand bank, from the standardised BPI) and its three biozones divide the area. Standardised BPI finds relative relief
even on flat seabed. See the README caveats.

Quick-looks: [docs/quicklook_iroise.png](docs/quicklook_iroise.png), [docs/quicklook_capdecreus.png](docs/quicklook_capdecreus.png).

### Warnings recorded in summary.json

Coastal cells that the generalised EUSeaMap polygons do not cover are left unclassified for the EUSeaMap schemes:
323 cells = 2.8 % (Iroise), 123 = 0.2 % (Dogger), 155 = 1.1 % (Cap de Creus). No other warnings; the WFS answered
within the timeout in this run.

## 3. Offline reproduction

`iroise_offline` used only the bundled `data/sample_iroise/` files, with `--network none`:

```
offline == online (exact / rel 1e-6): diversity True True
offline == online (exact / rel 1e-6): window_diversity True True
offline == online (exact / rel 1e-6): terrain True True
offline == online (exact / rel 1e-6): environment True True
offline == online (exact / rel 1e-6): area True True
offline == online (exact / rel 1e-6): grid True True
offline == online (exact / rel 1e-6): kmeans False True
```

The k-means centres differ only in the 7th significant digit (e.g. salinity 35.37329 vs 35.37328; floating-point
summation order). Cluster assignments and all diversity values are identical.

## 4. Error handling

| Case | Exit | ERROR line |
|---|---|---|
| no arguments | 2 | `invalid input: aoi is required (--aoi or MHD_AOI): …` |
| bbox `10,50,5,60` | 2 | `invalid input: bbox must satisfy minx<maxx and miny<maxy, got '10,50,5,60'` |
| `--window 4` | 2 | `invalid input: --window must be an odd number >= 3, got 4` |
| `MHD_ENV_VARS=thetao,xyz` | 2 | `invalid input: unknown Bio-ORACLE variable(s) ['xyz']; allowed: […]` |
| AOI `-10,40,10,60` at 200 m | 2 | `invalid input: grid would have 8541x11961=102,158,901 cells (> --max-cells 4,000,000); …` |
| AOI in the Sahara | 3 | `not found: no sea cells in the AOI (all land or outside the bathymetry coverage)` |
| `--bathymetry /nope/bathy.tif` | 3 | `not found: bathymetry file not found: /nope/bathy.tif` |

## 5. Independent output checks (`tests/validate_outputs.py`, 304 PASS)

For each of the 4 runs:

| Check | Result (Iroise online / Dogger / Iroise offline / Cap de Creus) |
|---|---|
| All output files exist; no NaN/inf in summary.json | pass ×4 |
| Every scheme: richness, Shannon and Simpson recounted from the class COG with `collections.Counter` and plain-Python formulas, equal to summary.json (< 1e-5) | 7 schemes ×4, all equal |
| `classes.csv` counts = raster counts; area = n × cell area; proportions sum to 1; CRS and resolution | pass ×4 |
| Moving-window richness/Shannon/Simpson brute-forced at 300 random cells | 0 mismatches ×4 |
| Slope vs `numpy.gradient` (central differences) on the output depth | median abs. diff 0.064° / 0.003° / 0.064° / 0.081°; r = 0.986 / 0.994 / 0.986 / 0.997 |
| Output depth vs raw source bathymetry at 300 random cell centres | median abs. diff 0.43 m (saved WCS file) / 0.03 m (fresh WCS request) / 0.43 m (bundled file) / 0.97 m (fresh WCS request) |
| No land cells in the output | pass ×4 |
| k-means codes ordered by mean depth | Iroise 15.2 < 38.0 < 40.2 < 57.4 < 88.4 < 114.8 m; Dogger 18.4 … 27.9 m; Cap de Creus 113 … 870 m |
| Environment layers defined on every sea cell; raster mean = summary | pass ×4 |

## 6. Problems found and fixed during validation

1. **Slope/VRM edge bias** (unit test `test_vrm_flat_vs_rough`). The Horn kernel used the centre value for missing
   neighbours, which flattened slopes along coasts. Now missing neighbours are extrapolated linearly; a coastline test was added.
2. **WFS hang.** The EUSeaMap WFS slowed from 2.6 s to more than 200 s for the same query (server load). Paged requests did not finish,
   and a trickling response never hit urllib's socket timeout. Changes:
   - `--timeout` now limits the total download.
   - The WFS is called once, without paging.
   - When the WFS fails, the run continues without the EUSeaMap schemes and records a warning; `--habitats-required true` makes it fail instead.
3. **EUSeaMap feature order.** The first complete validation showed offline ≠ online for the EUSeaMap schemes
   (e.g. substrate H′ 0.941399 vs 0.940804) although both had the same 667 polygons with identical geometry. The WFS
   returns features in a varying order, and the generalised polygons overlap slightly, so `rasterize` (last shape
   wins) depended on that order. Polygons are now sorted (largest first, then by feature id); test
   `test_habitat_rasterization_independent_of_feature_order` added. After the fix, offline = online (section 3).
4. The killed first validation script kept starting containers, which collided with the second run's container name
   (exit 125). It was stopped, and the final run above started from a clean state with 0 leftover containers.
