# BAT-Policy: task plan, implementation and detailed steps

This document records **what was asked**, **how it was planned**, **how it was implemented** and **each step that was
actually carried out** to build `BAT-Policy` (2026-12-01). For usage, parameters and outputs, see
[README.md](README.md). For the plan itself, see [PLAN.md](PLAN.md). For the check
results, see [VALIDATION.md](VALIDATION.md).

---

## 1. Task

The WP5 monthly meeting (2026-12-01) noted in [BMD-Slack.md](../../BMD-Slack.md): *"BATs output for policy
(stakeholder), may from WP1"*. The work came in four requests:

1. **Plan.** Write a plan for how policy makers can use the outputs of each BAT. The audience is EU and national
   marine managers: MSFD and Habitats Directive reporting, MPA designation and management, maritime spatial planning.
   The plan should include a per-BAT output → policy-use table, 2–3 end-to-end use cases, the gaps and a phased
   roadmap. No BAT code was to be changed.
2. **Synchronise and update.** Sync the worktree, update the plan so it includes *all* BAT outputs, then
   **implement the plan**.
3. **Comments.** Add explanatory comments to `fetch_aois.py`, `policy_aggregator.py` and `run_sdm_batch.py`.
4. **Report.** Export this implementation report.

Constraints followed throughout:
- Do not change any BAT. The policy layer only reads BAT outputs.
- Follow the repository conventions: single-file Python tools, CLI + environment variables, exit codes 0/1/2/3,
  Dockerfile, tests, `VALIDATION.md` and `README.md`.
- Commit on the session branch, and push to `main` only when asked.

## 2. Plan

| Phase in the plan | Status after this work |
|---|---|
| 0. Confirm needs with users (WP1) | open; the pilot briefs are the discussion material |
| 1. AOI library, SDM batch with real polygons, aggregator, pilot briefs | **done** |
| 2. Argo workflow + RO-Crate, eDNA and trends chained, map templates | mostly done (Argo linted, not run on a cluster; no basemap) |
| 3. Dashboard and scale-up | static dashboard done; scale-up open |
| 4. Sustain | open |

The implementation plan derived from it:

1. Build an **AOI library** of real Natura 2000 polygons, reference regions and context boxes.
2. Run the existing BATs on those areas: an SDM batch over the protected list, habitat diversity on site and
   context, temporal trends from OBIS, and eDNA biodiversity.
3. Write **one aggregator** that joins all outputs on WoRMS AphiaID and EUNIS codes. It writes indicators, tables,
   GIS layers, maps, a one-page brief per area, a network comparison and a dashboard.
4. Make every number checkable: unit tests with known answers, and an **independent checker** that recomputes the
   pilot outputs from the raw BAT outputs.
5. Package it as a Docker image and an Argo workflow with an RO-Crate, and document it.

---

## 3. Detailed steps as executed

### Step 1: Context and the first plan (commits f436b41, 15c8397, c95c106)

- Read the policy note of commit 55a831a, the root README, and each BAT's README, VALIDATION.md and output code.
- Wrote the first plan:
  - the instruments (Habitats and Birds Directives, MSFD, MSP, Biodiversity Strategy and Nature Restoration
    Regulation, OSPAR/HELCOM/Barcelona, Reg. 2019/1241);
  - per-BAT tables;
  - BAT chaining and three use cases;
  - indicators, caveats and delivery;
  - gaps and a phased roadmap.
- At the user's request the plan was moved to `src/BAT-Policy/PLAN-BATs_for_policy.md` (renamed `PLAN.md` on 2026-12-15) and pushed to `main`.

### Step 2: Synchronisation

- The branch was fast-forwarded to `origin/main` (325f388). The sync brought in:
  - BAT-temporal_trends;
  - `edna_biodiversity.py`;
  - `mpa_sdm_ssp_analysis.py`;
  - habitat diversity updates.
- Untracked files of an earlier, interrupted attempt at this task were already in `src/BAT-Policy`:
  `fetch_aois.py`, `run_sdm_batch.py`, `aoi/`, and an SDM batch that was still running.
  - No other session worked in this worktree, so these were kept and continued rather than redone.

### Step 3: Inventory of every BAT output

- A read-only sub-agent listed every output file of every BAT, with the exact JSON keys and CSV columns, checked
  against real example outputs. Findings that shaped the code:
  - `edna_biodiversity.py` already matches detections to the protected list. It writes
    `detection/protected_species_detected.tsv`, Darwin Core occurrences and `occurrence/sdm_presence_points.csv`.
  - The temporal-trends BAT writes `species_trends.csv` with a `protection` column and a winner/loser `status`, and
    `summary.json` → `trends_all_groups`.
  - The habitat diversity BAT emits **EUNIS 2019** codes; the protected lists use **EUNIS 2022**.
  - No Natura 2000 data files exist in the repository (the summary map fetches them live), so the AOI library
    fetches its own.
- The plan was rewritten from this inventory. It now has five BATs, four use cases (D = observed trends), an
  implementation-status column, gaps marked closed/partly/open, and **Appendix A**: every BAT output file and its
  policy use.

### Step 4: AOI library (`fetch_aois.py`)

- Natura 2000 polygons come from the EMODnet Human Activities WFS (`emodnet:natura2000areas`, EEA data):
  - Doggersbank NL2008001 (pilot);
  - Gulf of Lion canyons ESZZ16001 (pilot);
  - Doggerbank DE1003301 and Klaverbank NL2008002 (comparison sites).
- Rectangular reference regions: REF_NORTHSEA (the SDM BAT's North Sea box) and REF_GULFOFLION.
- Context boxes: the site envelope + 0.5°.
- Added a **single-site mode** (`--site`, `--reference-bbox`, `--context-pad`) for the Argo workflow. It derives
  `REF_<code>` and `CTX_<code>` and uses the official site name. Tested on NL2008001, on an unknown site (exit 3) and
  on a bad bbox (exit 2).

### Step 5: SDM batch (`run_sdm_batch.py`)

- Runs inside the SDM image and calls `mpa_sdm_analysis.py` once per (taxon, area, scenario) with a thread pool.
- **Model choice:** the ensemble when published, else the first single algorithm. ESM-only taxa are listed in
  `not_modelled.csv`.
- **Scenario sets:** `current`, `compare` and `full` (11 layers).
- **Pilot plan:** both pilots `full`, comparison sites `compare`, reference regions `current`.
- **Result:** 333 protected taxa have an SDM; 11 are ESM-only; 322 were run. That is **9,660 runs, all exit 0**, in
  3,600 s with 20 workers (median 7 s per run). This is also the first real-world test of polygon AOIs against S3.
- The resume rule was tightened: a run counts as done only when `binary_cog.tif` exists too. This lets a checkout
  that has only the committed `summary.json` files re-create the rasters.

### Step 6: Habitat diversity, trends and eDNA runs

- **Habitat diversity** (default parameters) ran on the 4 sites and 2 context boxes.
  - The first attempt of four runs failed with exit 3: Git Bash rewrote `/aoi/...` into a Windows path.
  - They were rerun with `MSYS_NO_PATHCONV=1`, which `run_pilot.sh` now always sets.
- **Temporal trends** (OBIS, protected taxa only, 1990–2019, 5-year bins) ran on the 4 sites.
  - The canyon site has only 177 records in one time bin, which the brief reports as "insufficient data".
- **eDNA:** there is no real survey of a pilot site.
  - The eDNA BAT's own synthetic 12S North Sea survey (six samples with assumed coordinates) was generated into
    `pilot_runs/edna/`. `edna_biodiversity.py` was run on it with the protected list.
  - Six protected taxa were flagged, including cod and harbour porpoise. It is used only to demonstrate use case C,
    and is labelled synthetic everywhere.

### Step 7: The aggregator (`policy_aggregator.py`, 1,653 lines with comments)

Structure, in processing order:

1. **`Context`** loads the AOI table, both protected lists and the SDM species list. It builds lookups by S3 taxonid,
   by AphiaID and by name (accepted name, names as listed, OBIS name).
2. **Species.**
   - `species_table` gives one row per taxon: suitable area now, share of the reference region's suitable area,
     % change for each SSP and period, the min/max range, a future-prospects reading and a confidence label.
   - `stack_sdm_rasters` sums the binary maps into **protected-species richness** and the change maps into
     **climate refugia** (cells that stay suitable). These are written as GeoTIFFs.
3. **Habitats.**
   - `habitat_tables` matches EUSeaMap EUNIS classes to the protected habitat list and derives **MSFD broad habitat
     types** from the EUNIS zone and substrate.
   - `heterogeneity` and the context comparison give the heterogeneity ratio and EUNIS representativity.
4. **eDNA.** `edna_detections` reads the eDNA BAT's protected detections. It counts the samples inside the site
   polygon and checks every sample point against the SDM binary map (of the site, else the reference region).
5. **Trends.** `load_trends` keeps the protected taxa of `species_trends.csv`; `trend_headline` turns the group
   trends into plain text.
6. **Reporting.**
   - `report_aoi` writes per area: indicators (JSON/CSV), `species_indicators.csv`, `art17_support.csv`,
     `msfd_support.csv`, habitat tables, eDNA and trend tables, `assessability_gaps.csv`, rasters and PNG maps.
   - `brief` writes a self-contained `brief.html`: caveats first, then key numbers, maps and tables, then licences.
   - `network_outputs` and `dashboard` write `network_comparison.csv` (unique taxa and habitat types per area) and
     `index.html`.

The rules are written in the README and the code:
- **Future prospects:** ≥ 50 % loss under any scenario = poor; 30–50 % = inadequate; scenarios disagreeing = uncertain.
- **SDM confidence:** ensemble, ≥ 100 fitting records and all scenarios agreeing = high; < 30 records or nothing
  suitable now = low.
- **eDNA confidence:** by best-hit identity (≥ 99 % high, ≥ 97 % medium).

### Step 8: First run on real data, and the problems it exposed

A trial run while the batch was still at ~40 % found these problems. All were fixed:

1. **Habitat types were matched too broadly.**
   - Doggersbank was reported as holding Annex I 1160 inlets/bays, 1130 estuaries and 1150 lagoons.
   - The canyon site was reported as holding 89 listed types.
   - The cause: the crosswalk lists the seabed types these habitats *can contain*, and Barcelona entries map to their
     EUNIS level-3 parent.
   - The fix: three match kinds. Candidate = HD 1110/1120/1170/1180, or a Barcelona entry at EUNIS level 3.
     Possible sub-type = Barcelona entries below level 3. Not inferable = HD 1130/1140/1150/1160/8330.
   - Only candidates are counted. The final result is 1 candidate (HD 1110) at Doggersbank and 14 at the canyon site.
2. **Maps cut the site outline** where the SDM grid (cells kept by their centre) stops short of the polygon. Projected
   axes also showed raw 1e6 offsets. Both fixed.
3. The slim image lacked **`libexpat1`**, which rasterio needs.
4. Several unit-test expectations were corrected where the test, not the code, was wrong. Example: the area where
   richness declines was row 1 only, not rows 1–3.

The full run and the independent checker found two more:

5. **Taxa whose modelled range excludes the area** (`n_cells = 0`, 76–108 per area) were written as 0 km² suitable.
   The SDM BAT gives no value for them. They are now `in_model_extent = False` with an empty area. The brief tile
   reads "110 of 215 whose modelled range reaches the area; 322 modelled in total".
6. **eDNA sample coordinates were not read.** The eDNA BAT stores them as `_lat`/`_lon`, so the inside-the-site
   check had passed without testing anything. Fixed, and the checker now also requires the coordinates to be carried
   over. A real flag appeared afterwards: one thornback ray sample point lies outside modelled suitable habitat.

### Step 9: Tests, checker and pilot script

- **`tests/test_unit.py`** (20 tests, offline):
  - pure functions (MSFD types, habitat matching, confidence, future prospects, point-in-polygon, cell areas summing
    to the WGS84 globe, trend headline);
  - an end-to-end run on synthetic BAT outputs with known answers (cod −75 %/−50 %, porpoise +25 %, shad outside its
    range, two EUNIS classes, a context box, eDNA, trends);
  - exit codes and environment-variable precedence.
- **`tests/validate_outputs.py`**: an independent checker that does not import the aggregator. It recomputes the
  following from the raw BAT outputs:
  - every species area and % change;
  - the indicator counts and the median regional share;
  - the richness raster at 300 random cells;
  - the habitat area sums;
  - the rule that landform-defined HD types are never candidates;
  - the heterogeneity ratio;
  - eDNA carry-over and inside/outside the site (with `matplotlib.path`);
  - trend rows, brief content and dashboard links.
- **`run_pilot.sh`** reproduces everything in Docker in 10 steps; each step skips work already done.
- **Final result:** 20 tests passed, 78 PASS / 0 FAIL, 5/5 error cases with the expected exit codes, 0 leftover
  containers.

### Step 10: Argo workflow and RO-Crate

- `argo/workflow.yaml` runs `fetch-aoi`, then four steps in parallel (`sdm-batch`, `habitat-site`,
  `habitat-context`, `trends`), then `aggregate`. Parameters are passed as environment variables. The protected lists
  and the batch script are handed to the SDM step as artifacts.
- The `bmd-bat-policy` image bundles copies of the protected lists and the SDM species list in `data/`, so no
  repository checkout is needed.
- `argo/ro-crate-metadata.json` follows the Workflow RO-Crate 1.0 example in
  `src/Example-BMD-bat-workflow-manifests-main/`.
- `argo lint --offline` reports no errors. The workflow has not been run on a cluster, and the image tags are local
  (the BMD registry is still to be filled in).

### Step 11: Documentation, Git layout, commits

- README, VALIDATION.md, the updated plan, and root README entries (BAT table, layout, docs list, validation-data
  table) were written or updated.
- `.gitignore` keeps the `summary.json` of every SDM run and the aggregated outputs, and drops the ~110 MB of per-run
  SDM rasters and the large habitat rasters. `run_pilot.sh` re-creates them. About 49 MB is committed.
- **Commit 035210a1** was pushed to `main` at the user's request.

### Step 12: Comments for readers (commit 953d44f8)

- Comments and docstrings were added to `fetch_aois.py` (174 → 222 lines), `run_sdm_batch.py` (223 → 258) and
  `policy_aggregator.py` (1,528 → 1,653).
  - The aggregator now opens with a "How it works" overview and a map of its sections.
  - The comments explain raster value codes, matching rules, indicator definitions, the cell-area formula (authalic
    latitude, Snyder 1987) and exit codes.
- Each file's syntax tree, with docstrings removed, is identical to the previous commit, so no code changed. All 20
  tests still pass.

---

## 4. Design decisions

| Decision | Why |
|---|---|
| A separate aggregator instead of changes to the BATs | The task forbade BAT changes. It also keeps each BAT independently validated and lets the policy layer evolve on its own. |
| Join on WoRMS AphiaID and EUNIS codes | These keys already exist in all BAT outputs and the protected lists. `mpaeu_taxonid` is used for S3 because it differs from the accepted AphiaID for 7 taxa. |
| Batch runs the single-species tool, not the SSP runner | One run per scenario gives a resumable, parallel unit of work and the same numbers. The SSP runner suits one-species fact sheets. |
| Real Natura 2000 polygons from the EMODnet WFS | They are the areas managers report on, and this also validates polygon AOIs against S3. |
| Rectangular reference regions | No MSFD sub-region polygons were at hand. The approximation is stated in every output that uses it. |
| Three habitat match kinds; only candidates counted | EUNIS seabed types cannot prove landform-defined Annex I types, and Barcelona sub-types are not resolved at 1:200k. Counting them would mislead. |
| "Outside modelled range" kept separate from "0 km²" | A species whose model does not cover the area is not assessed there, which is different from "not suitable". |
| Confidence labels from existing metadata | The fitting records, model type and scenario agreement are already published, so the rules are transparent and testable. |
| Caveats first in every brief; "supporting information, not an assessment" on every table | Briefs are meant for non-specialists, who will quote them. |
| Self-contained HTML brief and static dashboard | They can be emailed or hosted anywhere without a server, and work offline. |
| Independent checker without importing the aggregator | It catches errors that unit tests share with the code. It found two real bugs (steps 8.5 and 8.6). |
| Commit summaries, not SDM rasters | ~49 MB instead of ~200 MB; the rasters are reproducible from S3 with `run_pilot.sh`. |
| Bundled list copies in `data/` | The Argo images need no repository checkout. They must be refreshed when the lists are rebuilt. |

## 5. Not done / possible extensions

- **Phase 0:** review the pilot briefs and the indicator list with policy users (WP1).
- Run the Argo workflow on the BMD cluster with registry image tags. Build a NaaVRE version.
- Use a real eDNA survey from a pilot site, replacing the synthetic demonstration.
- Use official MSFD sub-region polygons as reference regions, and precompute all marine Natura 2000 sites.
- Read the six MPA Europe habitat products (seagrass, kelp, corals, bivalve beds, maerl, polychaete reefs).
- Add EUNIS crosswalks for OSPAR and HELCOM habitats, EUSeaMap confidence layers, and future-climate layers for
  habitat diversity.
- Add a basemap or coastline to the maps. Check the brief in several browsers and print layouts.

## 6. Reproduce

```bash
# needs the images of the four BATs (see their READMEs); ~1 h the first time (SDM batch), minutes afterwards
bash src/BAT-Policy/run_pilot.sh
```

Results are in `src/BAT-Policy/policy_output/` (open `index.html`). The log is in
`policy_output/commands_and_results.txt`.
