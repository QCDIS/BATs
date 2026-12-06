# Validation record

**Date:** 2026-12-01. The run started at about 12:12 UTC and finished at 13:20 UTC.
**Host:** Windows 11 Pro, Docker Desktop 28.5.1 (14 CPUs, 16 GB), Git Bash
**Image:** `bmd-bat-marine-habitat-diversity:1.0.0` (785 MB), built from commit `666263a`
**Command:** `bash run_validation.sh validation_runs_20261201T103238Z`
**Output:** [`validation_runs_20261201T103238Z/`](validation_runs_20261201T103238Z/). The full log is in
`validation_runs_20261201T103238Z/commands_and_results.txt`; each run has a `<run>.log` and an output folder.

**Test areas.** The North Sea and Europe runs use the same AOIs as the BAT-SDM_MPAEU validation:

| Run | AOI | Settings | Character |
|---|---|---|---|
| `iroise_online` | bbox `-5.25,48.30,-4.95,48.50`, Iroise Sea / Ouessant | defaults (200 m), `--save-sources` | rocky reefs, coarse sediment, island; 0–170 m |
| `dogger_online` | bbox `1.6,54.6,2.4,55.0`, Dogger Bank | defaults | flat sandy bank; 11–34 m |
| `northsea_sdm_aoi` | bbox **`-4,51,9,61`** (BAT-SDM_MPAEU North Sea runs) | 1 km, BPI 1–5 km / 5–25 km, `--save-sources` | whole North Sea, Skagerrak, Norwegian Trench; 0–1,137 m |
| `europe_sdm_extent` | bbox **`-41,20,47,89`** (MPA Europe study area = BAT-SDM_MPAEU default `europe`) | 5 km, BPI 5–25 km / 25–125 km, `--timeout 300` | NE Atlantic, Arctic, Baltic, Mediterranean, Black Sea; 0–7,212 m |
| `iroise_offline` | as `iroise_online`, bundled `data/sample_iroise/`, `--network none` | defaults | reproducibility |
| `env_only_capdecreus` | GeoJSON polygon, Cap de Creus canyon (Gulf of Lion) | env vars only, 250 m, primary `eunis`, window 7, k = 5, depth breaks `50,200,1000` | shelf, canyon, bathyal; 0–1,291 m |

**Result: all checks passed.**
- Build: exit 0.
- pytest: 38 passed online (`MHD_RUN_INTEGRATION=1`) and 36 passed + 2 skipped offline (`--network none`).
- 6 real runs exit 0. The 7 error cases exit with 2/2/2/2/2/3/3.
- The offline run reproduces the online run.
- `validate_outputs.py`: 497 PASS, 0 FAIL, 1 SKIP (no raw-bathymetry comparison for the tiled Europe download,
  whose mosaic was not saved), "ALL CHECKS PASSED".
- Leftover containers: 0.

Every `docker run` uses `--rm --name bmd-bat-marine-habitat-diversity`.

## 1. Build and tests

```
### docker build
build exit=0
bmd-bat-marine-habitat-diversity:1.0.0 785MB
### pytest (network, MHD_RUN_INTEGRATION=1)
============================= 38 passed in 30.95s ==============================
### pytest offline (--network none)
36 passed, 2 skipped in 11.77s
```

## 2. Data downloads

| Run | Bathymetry (EMODnet WCS `emodnet__mean`) | EUSeaMap 2025 WFS | Bio-ORACLE v3 | Runtime |
|---|---|---|---|---|
| iroise_online | 1 request, full resolution | `_200`, 481 features, 1 request | thetao, so, sws | 51 s |
| dogger_online | 1 request | `_200`, 388 features | idem | 35 s |
| northsea_sdm_aoi | **48 tiles** (2°), SCALEFACTOR 0.348, mosaic saved in `sources/` (61 MB) | `_800`, **19,188 / 19,188 features, 21 requests** | idem | 1,314 s |
| europe_sdm_extent | **1,692 tiles**, SCALEFACTOR 0.0696, clipped to the coverage envelope (lat 11–90°N, lon 70.5°W–43°E) | `_800`, **192,371 / 192,371 features, 194 requests** | idem | 2,700 s |
| env_only_capdecreus | 1 request | `_200`, 332 features | idem | 12 s |

The EMODnet WCS answered **HTTP 502 Bad Gateway** 16 times during the North Sea run and 12 times during the Europe
run. All of them were recovered by the retry with backoff, and no tile needed the second pass. The North Sea run
took 22 minutes instead of about 5 because of these waits.

## 3. Results

### Area, terrain and environment

| Run | Grid | Sea area | Land/nodata in AOI | Depth mean ± SD (min–max), m | Slope mean / p90, ° | VRM mean | Temp °C | Salinity | Current m/s |
|---|---|---|---|---|---|---|---|---|---|
| iroise_online | 132 × 133 @ 200 m | 468.9 km² | 5.1 % | 68.8 ± 32.3 (0.0–169.7) | 0.88 / 2.09 | 7.2e-5 | 11.90 | 35.38 | 0.004 |
| dogger_online | 282 × 251 @ 200 m | 2,290.8 km² | 0 % | 23.7 ± 3.6 (11.2–34.3) | 0.12 / 0.28 | 2.0e-6 | 10.60 | 34.66 | 0.014 |
| **northsea_sdm_aoi** | 922 × 1,188 @ 1 km | **588,758 km²** | 34.7 % | 84.6 ± 89.5 (0.0–1,137.0) | 0.19 / 0.33 | 4.0e-5 | 8.87 | 34.61 | 0.036 |
| **europe_sdm_extent** | 1,807 × 1,521 @ 5 km | **19,437,800 km²** | 52.7 % | 2,435.8 ± 1,786.6 (0.0–7,212.4) | 0.99 / 2.49 | 1.4e-4 | 4.93 | 34.59 | 0.018 |
| iroise_offline | 132 × 133 @ 200 m | 468.9 km² | 5.1 % | identical to iroise_online | | | | | |
| env_only_capdecreus | 177 × 148 @ 250 m | 883.8 km² | 7.8 % | 372.5 ± 309.4 (0.3–1,291.3) | 4.65 / 12.89 | 1.1e-3 | 13.43 | 38.42 | 0.017 |

### Whole-area habitat diversity: richness S / Shannon H′ / Gini-Simpson D (classified fraction for EUSeaMap schemes)

| Scheme | Iroise | Dogger Bank | **North Sea** | **Europe extent** | Cap de Creus |
|---|---|---|---|---|---|
| landform | 6 / 1.112 / 0.518 | 5 / 1.014 / 0.502 | 6 / 0.365 / 0.154 | 6 / 1.171 / 0.543 | 6 / 1.537 / 0.740 |
| depth_zone | 3 / 1.022 / 0.621 | 2 / 0.144 / 0.063 | 5 / 1.257 / 0.689 | 5 / 0.995 / 0.484 | 4 / 0.883 / 0.546 |
| substrate | 3 / 0.942 / 0.569 (97 %) | 2 / 0.013 / 0.003 (100 %) | 16 / 1.362 / 0.611 (94 %) | 21 / 1.670 / 0.738 (46 %) | 7 / 1.222 / 0.674 (99 %) |
| biozone | 3 / 0.960 / 0.577 | 3 / 0.706 / 0.482 | 8 / 0.825 / 0.410 (95 %) | 21 / 2.581 / 0.898 (82 %) | 5 / 1.133 / 0.645 |
| eunis | 9 / 1.710 / 0.767 | 4 / 0.718 / 0.484 | 33 / 1.747 / 0.722 (94 %) | 145 / 3.163 / 0.913 (46 %) | 15 / 1.546 / 0.729 |
| combined | **44 / 2.608 / 0.853** | **17 / 1.653 / 0.726** | **167 / 2.210 / 0.755** | **704 / 4.754 / 0.983** | **73 / 3.047 / 0.910** |
| kmeans | 6 / 1.440 / 0.701 | 6 / 1.619 / 0.787 | 6 / 1.069 / 0.578 | 6 / 1.331 / 0.671 | 5 / 1.414 / 0.725 |

Dominant EUNIS 2019 classes:

| AOI | Top 3 |
|---|---|
| Iroise | MD32 Atlantic offshore circalittoral coarse sediment 40.7 %, MC32 circalittoral coarse sediment 14.9 %, MB12 infralittoral rock 12.9 % |
| Dogger Bank | MC52 Atlantic circalittoral sand 60.8 %, MB52 infralittoral sand 38.3 % |
| North Sea | MD52 Atlantic offshore circalittoral sand 47.6 %, MD62 offshore circalittoral mud 16.5 %, MC52 circalittoral sand 10.5 % |
| Europe extent | MG62 Atlantic abyssal mud 19.7 %, MF65 Mediterranean lower bathyal mud 15.2 %, ME62 Atlantic upper bathyal mud 10.7 % (of classified cells) |
| Cap de Creus | MD451 Mediterranean open-sea detritic bottoms on shelf-edge 37.8 %, MF65 lower bathyal mud 30.4 %, ME65 upper bathyal mud 17.0 % |

### Moving-window diversity (primary scheme)

| Run | Scheme, window | Richness mean / max | Shannon mean / max |
|---|---|---|---|
| iroise_online | combined, 9 × 200 m = 1.8 km | 5.20 / 17 | 0.935 / 2.578 |
| dogger_online | combined, 1.8 km | 3.71 / 10 | 0.788 / 2.123 |
| northsea_sdm_aoi | combined, 9 × 1 km = 9 km | 2.31 / 20 | 0.401 / 2.782 |
| europe_sdm_extent | combined, 9 × 5 km = 45 km | 6.06 / 36 | 1.103 / 3.254 |
| env_only_capdecreus | eunis, 7 × 250 m = 1.75 km | 1.67 / 7 | 0.258 / 1.867 |

Interpretation check: the small AOIs rank as expected. The rocky Iroise Sea and the Cap de Creus canyon are much more
heterogeneous than the Dogger Bank (substrate H′ 0.013, 99.8 % sand).

The **North Sea** at 1 km is dominated by flat offshore sand and mud:
- landform H′ = 0.365, because 1 km cells smooth out most relief;
- mean slope 0.19°;
- the highest window diversity lies along the Norwegian Trench, the Skagerrak and the coasts.

The **Europe extent** has the largest combined richness (704 classes, H′ 4.75). That comes from the many biozones
(Arctic / Atlantic / Mediterranean, infralittoral to abyssal) and the 145 EUNIS classes. Only 46 % of its sea has an
EUSeaMap substrate and EUNIS class (see below).

Values are only comparable at equal resolution and radii. The North Sea (1 km) and Europe (5 km) runs use different
grids from the 200 m runs.

Quick-looks:
[Iroise](docs/quicklook_iroise.png), [North Sea](docs/quicklook_northsea.png),
[Europe extent](docs/quicklook_europe.png), [Cap de Creus](docs/quicklook_capdecreus.png).

### Warnings recorded in summary.json

These are sea cells without an EUSeaMap value, either outside every polygon or a placeholder. They are left
unclassified for the EUSeaMap schemes:

| Run | substrate / eunis | biozone |
|---|---|---|
| Iroise | 323 cells (2.8 %) | 323 (2.8 %) |
| Dogger Bank | 123 (0.2 %) | 123 (0.2 %) |
| North Sea | 37,927 (6.4 %) | 31,726 (5.4 %): fjords and coasts not covered by the `_800` polygons |
| Europe extent | 421,302 (54.2 %) | 138,095 (17.8 %): open-ocean areas without EUSeaMap polygons, plus deep-sea polygons with substrate `Seabed` and EUNIS `Na` |
| Cap de Creus | 155 (1.1 %) | 155 (1.1 %) |

## 4. Offline reproduction

`iroise_offline` used only the bundled `data/sample_iroise/` files with `--network none`:

```
offline == online (exact / rel 1e-6): diversity True True
offline == online (exact / rel 1e-6): window_diversity True True
offline == online (exact / rel 1e-6): terrain True True
offline == online (exact / rel 1e-6): environment True True
offline == online (exact / rel 1e-6): area True True
offline == online (exact / rel 1e-6): grid True True
offline == online (exact / rel 1e-6): kmeans False True
```

The k-means centres differ only in the 7th significant digit (floating-point summation order). Cluster assignments
and all diversity values are identical.

## 5. Error handling

| Case | Exit | ERROR line |
|---|---|---|
| no arguments | 2 | `invalid input: aoi is required (--aoi or MHD_AOI): …` |
| bbox `10,50,5,60` | 2 | `invalid input: bbox must satisfy minx<maxx and miny<maxy, got '10,50,5,60'` |
| `--window 4` | 2 | `invalid input: --window must be an odd number >= 3, got 4` |
| `MHD_ENV_VARS=thetao,xyz` | 2 | `invalid input: unknown Bio-ORACLE variable(s) ['xyz']; allowed: […]` |
| AOI `-10,40,10,60` at 200 m | 2 | `invalid input: grid would have 8541x11961=102,158,901 cells (> --max-cells 4,000,000); …` |
| AOI in the Sahara | 3 | `not found: no sea cells in the AOI (all land or outside the bathymetry coverage)` |
| `--bathymetry /nope/bathy.tif` | 3 | `not found: bathymetry file not found: /nope/bathy.tif` |

## 6. Independent output checks (`tests/validate_outputs.py`, 497 PASS, 1 SKIP)

| Check | Result (Iroise / Dogger / North Sea / Europe / Iroise offline / Cap de Creus) |
|---|---|
| All output files exist; no NaN/inf in summary.json | pass ×6 |
| Every scheme: richness, Shannon and Simpson recounted from the class COG with `collections.Counter` and plain-Python formulas, equal to summary.json (< 1e-5) | 7 schemes ×6, all equal |
| `classes.csv` counts = raster counts; area = n × cell area; proportions sum to 1; CRS and resolution; **no placeholder or case-duplicate labels** | pass ×6 |
| Moving-window diversity brute-forced at 300 random cells | 0 mismatches ×6 |
| Slope vs `numpy.gradient` on the output depth: median abs. diff / r | 0.064° / 0.986; 0.003° / 0.994; 0.007° / 0.988 (n = 566,161); 0.044° / 0.985 (n = 750,013); 0.064° / 0.986; 0.081° / 0.997 |
| Output depth vs raw source at 300 random cells: median abs. diff | 0.43 m (saved WCS file); 0.06 m (fresh WCS request); 0.23 m (saved 48-tile mosaic); **SKIP** (Europe: tiled, mosaic not saved); 0.43 m (bundled file); 0.97 m (fresh WCS request) |
| No land cells in the output | pass ×6 |
| k-means codes ordered by mean depth | pass ×6 (Europe 658 < 720 < 809 < 1,122 < 2,397 < 3,897 m) |
| Environment layers defined on every sea cell; raster mean = summary | pass ×6 |

## 7. Problems found and fixed while adding the North Sea and Europe runs

| Problem | Fix (tested in `tests/test_unit.py`) |
|---|---|
| The EMODnet WCS returns HTTP 500 for boxes larger than about 3 × 3°, also with SCALEFACTOR | Tiles of ≤ 2° with a 0.02° overlap, mosaicked with `rasterio.merge`; server-side SCALEFACTOR for coarse grids |
| Tiles outside the DTM (e.g. east of 43°E) return HTTP 404 "Empty intersection after subsetting", which first stopped the Europe run (exit 3) | Read the coverage envelope from DescribeCoverage (gzip) and clip to it; skip empty tiles |
| The WFS returns at most 1,000 features. The first North Sea trial got 34,730 of 35,730, because the unpaged first page and the paged pages come back in different orders | Page from `startIndex=0` with `count=1000` once paging is needed; de-duplicate by id; warn if still short |
| The lon/lat envelope of the EPSG:3035 grid around the Europe extent spans −92…108°E | All requests are limited to the AOI plus the padding distance |
| The WFS rejected the Europe bbox padded to 90.005°N (HTTP 400) | Fetch boxes are clamped to ±90° / ±180° |
| WCS 502 bursts of up to about 30 s stopped the North Sea run, and later the Europe run at tile 798 | 5xx: 7 attempts with 2–64 s backoff; tiles that still fail get a second pass after 60 s |
| EUSeaMap placeholders `Na` (EUNIS) and `Seabed` (substrate) were counted as the largest habitat class (44 % of the Europe extent), and `SAND` / `Sand` were two classes | Placeholders are burnt as unclassified, and labels that differ only in case are merged. This changed North Sea substrate S 17 → 16, Europe EUNIS H′ 2.449 → 3.163 and Cap de Creus biozone S 6 → 5 compared with the run just before the fix. The Iroise and Dogger Bank results are unchanged |

## 8. Earlier validation (2026-12-01, morning)

The first validation (`validation_runs/`, before the North Sea and Europe runs were added) covered Iroise, Dogger
Bank, Iroise offline and Cap de Creus. It gave the same numbers as above for Iroise and Dogger Bank (304 PASS). It
also found and fixed three problems:
- the slope/VRM edge bias at coasts;
- the WFS hang under load (`--timeout` now limits the total download; fallback without EUSeaMap unless
  `--habitats-required true`);
- the dependence on the order of EUSeaMap features when rasterising.

Details are in [REPORT.md](REPORT.md).

## 9. Checker fix (2026-12-05)

While checking the all-AOI batch (`aoi_runs/diversity/`, 476 AOIs), `tests/validate_outputs.py` reported
`depth vs raw source (WCS re-request): median |diff| 22.72 m < 2.6 m` for the Slovenian EEZ. The tool's output was
correct: the same WCS response saved to a file matched the output depth to a median of 0.02 m. The checker was at
fault. `source_bathy()` returned `MemoryFile(data).open()` without keeping the `MemoryFile` referenced, so the
in-memory GeoTIFF could be freed while the dataset still read from it, which gave wrong values or a segfault (exit
139) in a manual test. It only affects runs without `sources/` whose bathymetry came in a single WCS tile.

- Fix: `source_bathy()` also returns the `MemoryFile`; the caller keeps it until the dataset is closed. The tool is
  unchanged.
- Rebuilt image (`sha256:8e30bed6…`): build exit 0; pytest offline (`--network none`) 36 passed, 2 skipped.
- Checker re-run, with network, on 28 runs of `aoi_runs/diversity/` (one per catalogue × AOI type × resolution tier):
  2,303 PASS, 22 SKIP (depth vs source for tiled downloads without `--save-sources`), 0 FAIL, "ALL CHECKS PASSED".
  Output in `aoi_runs/diversity/validate_outputs.txt`; the run before the fix is in
  `aoi_runs/diversity/_attempt_logs/validate_outputs_before_checker_fix.txt`.
- The 2026-12-01 validation (sections 1–6) was not re-run.
