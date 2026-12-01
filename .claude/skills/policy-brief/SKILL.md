---
name: policy-brief
description: Produce policy outputs from the BATs with src/BAT-Policy - area briefs, indicators, Habitats Directive Art. 17 and MSFD support tables, protected-species richness and climate-refugia layers for Natura 2000 sites - by running fetch_aois.py, run_sdm_batch.py, the other BATs and policy_aggregator.py, or the whole run_pilot.sh. Use when the user wants results for policy makers or managers, a brief for a Natura 2000 site or MPA, a comparison of sites, or to add a new site to the pilot.
---

# BAT outputs for policy makers

References: `src/BAT-Policy/README.md` (parameters, outputs, rules), `PLAN-BATs_for_policy.md` (use cases, indicators, roadmap) and `VALIDATION.md` (pilot results). Everything it produces is **supporting information, not an official assessment**. Keep that sentence in anything you write from it.

## The chain

1. `fetch_aois.py` builds the AOI library `aoi/` (`aois.csv` + GeoJSON). It takes the Natura 2000 polygon from the EMODnet Human Activities WFS, plus a reference region (bbox) and a context box. For one site: `--site NL2008001 --reference-bbox -4,51,9,61 --context-pad 0.5`.
2. `run_sdm_batch.py` runs **inside the SDM image** over the protected taxa:
   - `--plan AOI:current|compare|full,...` picks the scenarios; `--instruments hd,ospar,...` filters the lists;
   - it uses the ensemble when one exists, else a single algorithm; ESM-only taxa go to `not_modelled.csv`;
   - it resumes where it stopped and writes `runs.csv`;
   - it is the slow step: the pilot made 9,660 runs in about 60 min with 20 workers.
3. Habitat diversity (`habitat-diversity-run` skill) on the site and its context box, **with identical parameters**. Otherwise the heterogeneity ratio is not computed.
4. Temporal trends (`temporal-trends-run` skill), OBIS, protected taxa in the site.
5. Optional eDNA: `edna_biodiversity.py` output (`edna-pema-run` skill).
6. `policy_aggregator.py` (`POL_*` env vars) joins everything on AphiaID and EUNIS codes. It writes `<out>/<aoi_id>/brief.html`, indicators, `species_indicators.csv`, `art17_support.csv`, `habitat_types.csv`, `protected_habitat_types.csv`, `msfd_*.csv`, `assessability_gaps.csv`, `richness_*`/`refugia_*` COGs, maps, `index.html` and `network_comparison.csv`.

## Commands

```powershell
docker build -t bmd-bat-policy:1.0.0 src/BAT-Policy
& "C:\Program Files\Git\bin\bash.exe" src/BAT-Policy/run_pilot.sh            # whole pilot; needs the SDM, habitat, trends and eDNA images
```

Aggregator only, on existing runs:

```powershell
docker run --rm --name bmd-bat-policy -v "${PWD}/src:/src:ro" -v "${PWD}/src/BAT-Policy/policy_output:/output" bmd-bat-policy:1.0.0 --aoi-dir /src/BAT-Policy/aoi --sdm-runs /src/BAT-Policy/pilot_runs/sdm --habitat-runs /src/BAT-Policy/pilot_runs/habitat --trends NL2008001=/src/BAT-Policy/pilot_runs/trends/NL2008001
```

`run_pilot.sh` skips finished work, so a rerun only fills gaps. Run it in the background: the first run takes about 1 h. Check `policy_output/commands_and_results.txt`, then run `tests/validate_outputs.py`. At the last record that gave 78 PASS, 20 unit tests passed, and 5 error cases exited 2/2/2/3/3.

## Adding a site

1. Run `fetch_aois.py` for the site code.
2. Add it to `aois.csv` with its role (`pilot` or `compare`), its reference region and its context box.
3. Run the SDM batch, habitat and trends steps for that `aoi_id` only.
4. Rerun the aggregator with `--aois <id>`.

Pilot sites: NL2008001 Doggersbank and ESZZ16001 Cap de Creus / Gulf of Lion. Comparison sites: DE1003301 and NL2008002. Reference regions: REF_NORTHSEA and REF_GULFOFLION.

## Interpreting outputs (rules from the README)

- **Future prospects** come from the worst-case loss across SSPs and periods: ≥ 50 % = poor; 30–50 % = inadequate; mixed gain and loss (> 5 % each) = uncertain; all within −5 % or gaining = good; otherwise slight decline.
- **SDM confidence**:
  - high = ensemble model, ≥ 100 fitting records, and all SSPs agree on the direction of change;
  - low = < 30 fitting records, or no suitable habitat in the area now;
  - medium = everything else.
- **Habitats**:
  - EUNIS prefix matches to HD 1110/1120/1170/1180 and Barcelona level-3 types are candidates;
  - HD 1130–1160 and 8330 are never inferable;
  - OSPAR/HELCOM habitats are not matched.
- Reference regions are rectangles, so "% of regional habitat" is approximate.
- The pilot's eDNA input is synthetic.

## When the inputs change

`data/` bundles copies of the protected lists and `mpaeu_sdm_species.csv`. Refresh them after a rebuild (see the `bundled-data-sync` skill), then rebuild the image. Git keeps the SDM `summary.json` files and the aggregated outputs; the SDM rasters are re-created by `run_pilot.sh`. The Argo version is `argo/workflow.yaml` (see the `argo-manifest` skill).
