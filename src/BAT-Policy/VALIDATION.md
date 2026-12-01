# Validation record

**Date:** 2026-12-01
**Host:** Windows 11 Pro, Docker Desktop 28.5.1, Git Bash
**Images:** `bmd-bat-policy:1.0.0` (531 MB), `bmd-bat-sdm-mpaeu:1.0.0`, `bmd-bat-marine-habitat-diversity:1.0.0`,
`bmd-bat-temporal-trends:1.0.0`, `bmd-bat-edna-pema:1.0.0`, all built from this repository at commit 325f388.
**Command:** `bash run_pilot.sh` (log: `policy_output/commands_and_results.txt`)

**Result: all checks passed.**
- Unit tests: **20 passed** (offline, `--network none`).
- SDM batch: **9,660 runs, 0 failed** (60 min, 20 workers).
- Habitat diversity: 6/6 runs exit 0. Temporal trends: 4/4 runs exit 0. eDNA biodiversity: exit 0.
- Aggregator: exit 0 for 4 areas in about 205 s.
- Independent output checks (`tests/validate_outputs.py`): **78 PASS, 0 FAIL**.
- Error cases: 5/5 with the expected exit codes (2, 2, 2, 3, 3).
- `argo lint --offline argo/workflow.yaml`: no errors. YAML and RO-Crate JSON parse.
- Leftover containers: 0.

## 1. Pilot areas

`aoi/` was built by `fetch_aois.py` on 2026-12-01 from the EMODnet Human Activities WFS (`emodnet:natura2000areas`,
EEA Natura 2000 data).

| aoi_id | Role | Name | Official area | Reference region | Context box |
|---|---|---|---|---|---|
| NL2008001 | pilot | Doggersbank (NL), SCI | 4,735 km² | REF_NORTHSEA `-4,51,9,61` | CTX_NL2008001 `2.26,53.88,4.76,56.15` |
| ESZZ16001 | pilot | Sistema de cañones submarinos occidentales del Golfo de León (ES), SCI | 938 km² | REF_GULFOFLION `0,40,6.5,43.7` | CTX_ESZZ16001 `2.67,41.73,4.10,43.12` |
| DE1003301 | compare | Doggerbank (DE) | 1,692 km² | REF_NORTHSEA | – |
| NL2008002 | compare | Klaverbank (NL) | 1,539 km² | REF_NORTHSEA | – |

The reference regions are rectangles, not MSFD sub-region polygons (see README caveats).

## 2. BAT runs (`pilot_runs/`)

### SDM batch (`run_sdm_batch.py` in `bmd-bat-sdm-mpaeu:1.0.0`)

- 333 protected taxa have an MPA Europe SDM. 11 have only an ESM model and are listed in `pilot_runs/sdm/not_modelled.csv`.
  The remaining 322 were run with the ensemble (313), maxent (4), rf (4) or xgboost (1).
- Plan: NL2008001 and ESZZ16001 `full` (11 layers each), DE1003301 and NL2008002 `compare` (3 layers), both
  reference regions `current`. That is 3,542 + 3,542 + 966 + 966 + 322 + 322 = **9,660 runs, all exit 0**.
  Median run time 7.0 s, max 20.0 s. Manifest: `pilot_runs/sdm/runs_first_batch.csv`.
- This is the first use of **real Natura 2000 polygons** as SDM AOIs against S3. The SDM BAT's VALIDATION.md had
  tested polygons offline only.
- A rerun inside `run_pilot.sh` skipped all 9,660 runs as complete (9 s).

### Habitat diversity (default parameters: EPSG:3035, 200 m, window 9, BPI 200–1000 / 1000–5000 m)

| Area | Runtime | Sea area | EUNIS classes | Combined richness / H′ / effective no. |
|---|---|---|---|---|
| NL2008001 | 100 s | 4,739.6 km² | 9 | 38 / 2.160 / 8.67 |
| ESZZ16001 | 44 s | 938.5 km² | 14 | 68 / 2.977 / 19.62 |
| DE1003301 | 71 s | 1,691.6 km² | 3 | 13 / 1.621 / 5.06 |
| NL2008002 | 91 s | 1,539.5 km² | 4 | 23 / 1.699 / 5.47 |
| CTX_NL2008001 | 142 s | 40,399.5 km² | – | context |
| CTX_ESZZ16001 | 138 s | 12,543.8 km² | – | context |

Each run records 3 warnings: a few coastal or edge cells have no EUSeaMap value.

The first attempt of the last four runs exited with code 3: Git Bash rewrote `/aoi/...` into a Windows path. They
were rerun with `MSYS_NO_PATHCONV=1`, which `run_pilot.sh` now sets.

### Temporal trends (OBIS, `--protected-only true`, 1990–2019, 5-year bins)

| Area | Records | Species | Group trends | Species status |
|---|---|---|---|---|
| NL2008001 | 1,740 | 42 | no trend (6 bins) | stable 18, insufficient data 24 |
| ESZZ16001 | 177 | 28 | **insufficient data (1 bin)** | insufficient data 21 |
| DE1003301 | 744 | 24 | no trend (6 bins) | stable 12, insufficient data 12 |
| NL2008002 | 1,480 | 35 | no trend (5 bins) | stable 14, winner 1, insufficient data 19 |

### eDNA (`edna_biodiversity.py`)

Input: the eDNA BAT's **synthetic** 12S survey (`tests/make_biodiversity_data.py`). It has six North Sea samples at
Dogger Bank (UK side), the Southern Bight and the Wadden Sea, with assumed coordinates. It was run with the protected
list and attached to NL2008001 to demonstrate use case C. The eDNA BAT flagged 6 protected taxa: cod, whiting, twaite
shad, thornback ray, European eel and harbour porpoise.

## 3. Aggregated results (`policy_output/`)

| | NL2008001 | ESZZ16001 | DE1003301 | NL2008002 |
|---|---|---|---|---|
| Protected taxa modelled / modelled range outside the area | 322 / 107 | 322 / 76 | 322 / 108 | 322 / 108 |
| With suitable habitat now | 110 | 161 | 98 | 112 |
| Losing > 50 % by 2050, any SSP | 21 | 65 | 14 | 15 |
| Losing > 50 % by 2100, any SSP | 37 | 105 | (compare set: 2050 only) | (2050 only) |
| Median share of regional suitable habitat | 0.87 % | 1.93 % | 0.32 % | 0.31 % |
| Confidence high / medium / low | 91 / 19 / 0 | 114 / 45 / 2 | 93 / 5 / 0 | 104 / 8 / 0 |
| Candidate protected habitat types | 1 (HD 1110) | 14 (HD 1110, 1170; 12 Barcelona) | 1 (HD 1110) | 1 (HD 1110) |
| Barcelona possible sub-types | 0 | 71 | 0 | 0 |
| HD types not inferable from EUNIS | 1130, 1150, 1160 | 1130, 1150, 1160, 8330 | 1160 | 1160 |
| Heterogeneity ratio to context (combined / EUNIS) | 1.04 / 0.98 | 0.87 / 0.73 | – | – |
| EUNIS representativity (site classes / context classes) | 90 % | 58 % | – | – |
| Protected taxa with OBIS trend rows | 70 | 21 | 35 | 49 |
| Protected taxa not assessable by SDM | 84 (73 no SDM, 11 ESM-only) | 84 | 84 | 84 |

The results are plausible:
- Doggersbank is a sandbank: HD 1110 is the only candidate habitat type, and its heterogeneity is close to that of
  its surroundings.
- The Gulf of Lion canyon site is the most heterogeneous area (effective number 19.6), holds the most protected taxa
  and is the most exposed to climate change.
- Most taxa unique to one area (96) are in the Mediterranean site, as expected for a network of three North Sea
  sites and one Mediterranean site.

eDNA (attached to NL2008001):
- None of the six samples lies inside NL2008001. The two Dogger Bank samples are on the UK side.
- For each protected detection, the sample points were checked against the SDM current binary maps of
  REF_NORTHSEA. All points are in modelled suitable habitat except one thornback ray point (2 of 3, "partly").
  That is the kind of flag use case C is meant to raise.

## 4. Independent output checks (`tests/validate_outputs.py`, 78 PASS)

The checker does not import the aggregator. Per area it checks:

| Check | Result |
|---|---|
| Core files exist | pass ×4 |
| One species row per taxon with a current run; suitable area and % change per scenario equal the SDM `summary.json` values (322 taxa × up to 11 layers per area) | pass ×4 |
| Count of taxa with suitable habitat now; taxa losing > 50 % (recounted from the species table) | pass ×4 |
| Median share of regional habitat recomputed from the reference-region summaries | pass ×4 |
| Richness raster recounted from the 322 binary maps at 300 random cells | 0 mismatches ×4 |
| Art. 17 table: rows ≥ taxa present; every row labelled as supporting information | pass ×4 |
| One habitat row per EUNIS class; class areas preserved; MSFD broad habitat type areas = derivable EUNIS area; each protected type's area = sum of its EUNIS classes | pass ×4 |
| Landform-defined HD types (1130, 1140, 1150, 1160, 8330) never reported as candidates | pass ×4 |
| Heterogeneity copied from the habitat summary; ratio to context recomputed | pass |
| eDNA: detections and reads carried over; sample coordinates carried over; inside/outside the site recomputed with `matplotlib.path` | pass |
| Trends: one protected row per species of the protected-only run | pass ×4 |
| Brief has caveats, licences and embedded maps | pass ×4 |
| Network comparison has one row per area; dashboard links every brief | pass |

## 5. Unit tests (`tests/test_unit.py`, 20 passed)

- **Pure functions:**
  - MSFD broad habitat types from EUNIS (10 cases).
  - EUNIS code parsing; protected habitat matching (candidate, possible sub-type, not inferable).
  - SDM confidence rules; future-prospects reading.
  - Point-in-polygon.
  - Cell areas (the globe sums to 510,065,621.7 km²).
  - Trend headline.
- **End to end on synthetic BAT outputs with known answers.** Three real protected taxa are used:
  - cod: −75 % under SSP2-4.5, −50 % under SSP5-8.5;
  - harbour porpoise: +25 %;
  - twaite shad: outside its modelled range.

  The run also has two EUNIS classes (one matching HD 1110), a context box at half the heterogeneity, two eDNA
  samples (one inside the site) and a trends folder. The test checks every indicator, the richness and refugia rasters
  cell by cell, the area where richness declines, the CSV tables, the brief and the dashboard.
- Exit codes 2 and 3; environment variables versus CLI precedence.

## 6. Problems found and fixed during validation

1. **Over-matching of protected habitat types.** In a first run, Doggersbank was reported as holding Annex I 1160
   "Large shallow inlets and bays", 1130 "Estuaries" and 1150 "Coastal lagoons". The Gulf of Lion site was reported
   as holding 89 listed types. The cause: the EUNIS crosswalk lists the seabed types these habitats *can contain*,
   and Barcelona entries map only to their EUNIS level-3 parent. Fix: three match kinds. Landform-defined HD types
   and caves are *not inferable*. Barcelona entries below level 3 are *possible sub-types*. Only *candidates* are
   counted. The independent checker now verifies that landform types never appear as candidates.
2. **Taxa whose modelled range excludes the area** (`n_cells = 0`) were written as 0 km² suitable. The SDM BAT
   reports no value for them, and the checker flagged the difference. They are now an explicit `in_model_extent =
   False` with an empty area, counted in `sdm_taxa_outside_model_extent`. The brief compares "present now" with the
   taxa whose range reaches the area.
3. **eDNA sample coordinates** were not read: `edna_biodiversity.py` stores them as `_lat`/`_lon`. The inside/outside
   check therefore passed without testing anything. Fixed, and the checker now also requires the coordinates to be
   carried over.
4. **Maps cut the site outline** where the SDM grid stops short of the polygon (cells are kept by centre). The map
   extent now covers the outline too.
5. The slim Python image lacked `libexpat1`, which rasterio needs. It is now installed in the Dockerfile.

## 7. Not covered / limitations

- The Argo workflow is linted but **not run on a BMD cluster**. Image tags are local.
- The eDNA input is synthetic; no real eDNA survey of a pilot site was available.
- Reference regions are rectangles, so the share of regional habitat is approximate.
- OSPAR and HELCOM habitat types are not matched, because the list has no EUNIS codes for them.
- MPA Europe habitat products (seagrass, kelp, …) are not read.
- Maps have no basemap or coastline. The brief was checked as generated HTML text and PNG maps, not in several
  browsers.
- `policy_output/` and the briefs show results for the four pilot areas only. They have not been reviewed by policy
  users (Phase 0 of the plan).
