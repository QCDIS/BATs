# BAT-Policy: BAT outputs for policy makers (Python, Docker)

Turns the outputs of the five marine BATs into what a marine manager or reporting team can use: indicators, a
one-page **area brief**, **Habitats Directive Art. 17** and **MSFD** support tables, GIS layers and a small
**dashboard**. It implements [PLAN.md](PLAN.md).

It does not change or re-run any BAT. `policy_aggregator.py` reads what the BATs wrote and joins it on WoRMS
AphiaID (species) and EUNIS codes (habitats). Two helpers produce the inputs for an area: `fetch_aois.py` builds the
AOI library and `run_sdm_batch.py` runs the SDM BAT over the protected species list.

```
fetch_aois.py ──► aoi/ (Natura 2000 polygon, reference region, context box)
                    │
   ┌────────────────┼──────────────────────────┬──────────────────────────┬──────────────────────┐
   ▼                ▼                          ▼                          ▼                      ▼
run_sdm_batch.py   BAT-marine_habitat_      BAT-temporal_trends       BAT-eDNA_PEMA +         BAT-eu_protected_
(BAT-SDM_MPAEU)    diversity (site+context) (OBIS, protected taxa)    edna_biodiversity.py    marine_lists
   └────────────────┴──────────────┬───────────┴──────────────────────────┴──────────────────────┘
                                   ▼
                        policy_aggregator.py ──► <out>/<area>/brief.html, indicators, tables, GeoTIFFs
                                             ──► <out>/index.html, network_comparison.csv
```

**Everything it writes is supporting information, not an official assessment.** Every brief and table says so.

![Data flow of policy_aggregator.py](policy_aggregator.drawio-1.%20Run%20flow.png)

The full diagram, with the function behind every step, is [policy_aggregator.drawio](policy_aggregator.drawio) (open it in draw.io / diagrams.net; the PNG above is its export of page 1). Page 3 is a simplified overview for reports: [policy_aggregator.drawio-3. Overview (report).png](policy_aggregator.drawio-3.%20Overview%20(report).png).

The EU legal and policy framework these outputs can feed (Habitats/Birds Directives, MSFD, Nature Restoration Regulation, 30x30, CFP, regional seas, …), with a sourced findings table (status Dec 2026), is in [docs/DOCS-policy_eu_marine_biodiversity.md](../../docs/DOCS-policy_eu_marine_biodiversity.md) ([single-page HTML](../../docs/DOCS-policy_eu_marine_biodiversity.html)).

## Quick start

```powershell
docker build -t bmd-bat-policy:1.0.0 src/BAT-Policy
```

```powershell
# reproduce the whole pilot (needs the four BAT images; ~1 h the first time, mostly the SDM batch)
& "C:\Program Files\Git\bin\bash.exe" src/BAT-Policy/run_pilot.sh
```

Then open `src/BAT-Policy/policy_output/index.html`.

Aggregator only, on existing BAT outputs (paths inside the container):

```powershell
docker run --rm --name bmd-bat-policy -v "${PWD}/src:/src:ro" -v "${PWD}/src/BAT-Policy/policy_output:/output" bmd-bat-policy:1.0.0 --aoi-dir /src/BAT-Policy/aoi --sdm-runs /src/BAT-Policy/pilot_runs/sdm --habitat-runs /src/BAT-Policy/pilot_runs/habitat --trends NL2008001=/src/BAT-Policy/pilot_runs/trends/NL2008001
```

The image bundles copies of the protected lists and the MPA Europe SDM species list in `/app/data` (from
`BAT-LIST-Species_Habitats` and `BAT-SDM_MPAEU/data`; refresh `data/` when those change). Outside Docker:
`pip install -r requirements.txt`, then `python policy_aggregator.py ...`. Next to the other BAT folders it uses
their lists directly.

## policy_aggregator.py parameters

Every parameter is a CLI flag or an environment variable (CLI > env > default), so it runs as an Argo/NaaVRE step.

| CLI flag | Env var | Default | Description |
|---|---|---|---|
| `--aoi-dir` | `POL_AOI_DIR` | `aoi/` | AOI library: `aois.csv` + GeoJSON files (from `fetch_aois.py`) |
| `--aois` | `POL_AOIS` | every `pilot`/`compare` area | Comma list of `aoi_id` to report on |
| `--species-csv` | `POL_SPECIES_CSV` | the protected lists BAT (or `data/`) | `eu_protected_marine_species.csv` |
| `--habitats-csv` | `POL_HABITATS_CSV` | idem | `eu_protected_marine_habitats.csv` |
| `--sdm-species-csv` | `POL_SDM_SPECIES_CSV` | `BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv` (or `data/`) | Models and fitting records per taxon (confidence, assessability) |
| `--sdm-runs` | `POL_SDM_RUNS` | `pilot_runs/sdm` | SDM runs laid out `<aoi_id>/<taxonid>/<scenario>[_<decade>]/` (as `run_sdm_batch.py` writes them) |
| `--habitat-runs` | `POL_HABITAT_RUNS` | `pilot_runs/habitat` | Habitat diversity runs `<aoi_id>/` |
| `--edna` | `POL_EDNA` | – | `AOI_ID=FOLDER,...`: `edna_biodiversity.py` output folders |
| `--trends` | `POL_TRENDS` | – | `AOI_ID=FOLDER,...`: temporal-trends output folders |
| `--viewer` | `POL_VIEWER` | – | `SITE=FOLDER,...`: BAT-Viewer `site_viewer.py` output folders. Writes only the BAT-Viewer site briefs (below) and skips the SDM-based pilot report |
| `--key-scenarios` | `POL_KEY_SCENARIOS` | `ssp245_dec50,ssp585_dec100` | Scenarios mapped in the brief |
| `--output-dir` | `POL_OUTPUT_DIR` | `output/` (`/output` in the image) | Output folder |
| `--log-level` | `POL_LOG_LEVEL` | `INFO` | Logging (stderr) |

Exit codes: `0` ok · `1` other error · `2` invalid input (unknown area, bad scenario, malformed `--edna`/`--trends`)
· `3` input not found (AOI library, lists, an eDNA/trends folder or its key file).

`aois.csv` columns: `aoi_id, kind (natura2000 | reference_bbox | context_bbox), role (pilot | compare | reference |
context), name, file, bbox, area_ha_official, reference_aoi, context_aoi, source_url, licence, retrieved, note`.
Each reported area names its **reference region** (for "% of regional habitat") and optionally a **context box**
(for the habitat-heterogeneity ratio).

### BAT-Viewer site briefs (`--viewer`)

[BAT-Viewer](../BAT-Viewer/README.md) feeds the policy briefs (its PLAN.md, decision D9). With
`--viewer SITE=FOLDER,...` the aggregator reads each `site_viewer.py` output folder and writes
`<output-dir>/viewer/<SITE>/brief.json` (structured; the BAT-Viewer UI renders it as a dashboard tab and a PDF) and
`brief.md`. The brief has:

- key messages;
- one section per BMD policy milestone: MS24 IAS Regulation; MS25 MSFD/WFD (planned); MS26 Habitats and Birds
  Directives; MS27 Nature Restoration Regulation, Biodiversity Strategy and GBF (planned);
- findings, tables and confidence notes in each section;
- data gaps and data credits.

This mode needs no AOI library or SDM runs.

```powershell
docker run --rm --network none --name bmd-bat-policy -v ${PWD}/runs:/runs bmd-bat-policy:1.0.0 --viewer NL2008001=/runs/NL2008001 --output-dir /runs/policy
```

Exit codes as above: `2` for a malformed `--viewer` item or a folder that holds another site, `3` for a missing
folder or BAT-Viewer output file. Tests: `tests/test_viewer_brief.py`.

## Outputs

Per area (`<output>/<aoi_id>/`):

| File | Content |
|---|---|
| `brief.html` | One-page area brief (self-contained, light/dark): caveats first, key-number tiles, maps, the 10 taxa most exposed to climate change, candidate protected habitat types, MSFD broad habitat types, eDNA and trend sections, licences |
| `indicators.json`, `indicators.csv` | All indicators of plan section 6.1 (nested JSON; flat `indicator,value` CSV) |
| `species_indicators.csv` | One row per protected taxon with an SDM run: instruments, model, fitting records, suitable area now, share of the reference region's suitable area, % change per SSP and period, min/max per period, future-prospects reading, confidence and reason |
| `art17_support.csv` | Habitats Directive Art. 17 style table: habitat for the species in the area, share of regional habitat, projected change ranges 2050/2100, future-prospects indicator, confidence, "modelled supporting information" |
| `habitat_types.csv` | EUNIS classes (EUSeaMap) with area, MSFD broad habitat type, candidate protected habitat ids, possible Barcelona sub-types, HD types not inferable |
| `protected_habitat_types.csv` | Protected habitat types related to the mapped classes, with `match` = candidate / possible sub-type / not inferable, area and % of the area |
| `msfd_broad_habitat_types.csv`, `msfd_support.csv` | MSFD broad habitat type extent; MSFD support table (extent + heterogeneity) |
| `assessability_gaps.csv` | Protected taxa that cannot be assessed with the SDMs here (no SDM, ESM-only, or no run) |
| `edna_protected_detections.csv`, `edna_samples.csv` | With `--edna`: protected taxa detected, samples inside the area, identity, confidence, whether the sample points are in modelled suitable habitat |
| `trends_protected_taxa.csv` | With `--trends`: protected taxa with records, status (winner/loser/stable), Sen's slope, Mann-Kendall p |
| `richness_<current|ssp…_dec…>_cog.tif` | Number of protected taxa with suitable habitat per cell (int16, −1 = no data) |
| `refugia_<ssp…_dec…>_cog.tif` | Number of taxa whose habitat stays suitable (change map = stable) per cell |
| `map_*.png` | Maps used in the brief (richness, change, refugia, protected habitats, heterogeneity, eDNA samples) |

Network level (`<output>/`): `network_comparison.csv` (use case B: taxa and habitat types per area, unique ones,
climate exposure, heterogeneity), `index.html` (dashboard linking every brief), `run_manifest.json` (parameters,
version, runtime).

## Rules

**Future prospects** (from the per-taxon % change across SSPs and both periods): *poor* when the worst scenario
loses ≥ 50 % of suitable habitat; *inadequate* 30–50 %; *uncertain* when scenarios disagree (loss > 5 % and gain
> 5 %); *good* when all scenarios are within −5 % or gain; otherwise *slight decline*. This is a reading of the model
output to support the Art. 17 parameter, not the Art. 17 assessment.

**SDM confidence** per taxon and area: *high* = ensemble model, ≥ 100 fitting records and all SSPs agree on the
direction of change; *low* = < 30 fitting records or no suitable habitat in the area today; *medium* otherwise.

**Protected habitat types from EUNIS**: a EUSeaMap class matches a protected habitat when its code starts with one of
the habitat's EUNIS codes. *Candidates* are HD 1110, 1120, 1170, 1180 and Barcelona reference-list entries at EUNIS
level 3 (MB2.5 ↔ MB25). Barcelona entries below level 3 are *possible sub-types*. HD 1130, 1140, 1150, 1160 (coastal
landforms) and 8330 (caves) are *not inferable* from EUNIS and never counted. OSPAR and HELCOM habitats have no EUNIS
codes in the list, so they are not matched. EUSeaMap carries EUNIS 2019 codes and the list EUNIS 2022; the marine
codes used here are the same in both versions, but this is not checked automatically.

**MSFD broad habitat types** are derived from the EUNIS 2019 zone letter and substrate digit (Commission Decision
(EU) 2017/848): `MB5x` → Infralittoral sand, `MD4x` → Offshore circalittoral mixed sediment, `ME`/`MF` → upper/lower
bathyal rock or sediment, etc. Pelagic (`MH`) and unknown codes get none.

**Heterogeneity ratio** = effective number of classes (exp H′) of the site / of its context box, computed only when
both habitat runs used the same CRS, resolution, window, BPI radii and depth breaks.

**eDNA point check**: each detection × sample point is looked up in the current SDM binary map of the area, else of
its reference region; "NO – review" means all checked points are outside modelled suitable habitat.

## Helpers

`fetch_aois.py` (standard library only) builds the AOI library: Natura 2000 polygons from the EMODnet Human
Activities WFS (layer `emodnet:natura2000areas`, a copy of the EEA Natura 2000 dataset), rectangular reference regions
and context boxes. Without options it writes the pilot set; `--site NL2008001 --reference-bbox -4,51,9,61
--context-pad 0.5` (env `POL_SITE`, `POL_REFERENCE_BBOX`, `POL_CONTEXT_PAD`) writes a library for one site.
Exit codes 0 / 1 (service error) / 2 (bad bbox) / 3 (site not found).

`run_sdm_batch.py` runs **inside the SDM image** and calls `mpa_sdm_analysis.py` once per (taxon, area, scenario)
with a thread pool. `--plan AOI:SET,...` with SET = `current`, `compare` (current + SSP2-4.5 and SSP5-8.5 2050) or
`full` (11 layers); `--instruments hd,ospar,...` filters the protected list; the model is the ensemble when published,
else the first single algorithm (ESM-only taxa are listed in `not_modelled.csv`). It resumes (a run with
`summary.json` and `binary_cog.tif` is skipped) and writes `runs.csv`.

## Pilot

`run_pilot.sh` reproduces the pilot of [VALIDATION.md](VALIDATION.md): two pilot sites, Doggersbank (NL2008001,
North Sea sandbank) and the Gulf of Lion canyon system (ESZZ16001, Cap de Creus), two North Sea comparison sites
(DE1003301 Doggerbank DE, NL2008002 Klaverbank), the reference regions REF_NORTHSEA (the SDM BAT's North Sea
rectangle) and REF_GULFOFLION, and context boxes for the two pilots. The eDNA input is the eDNA BAT's **synthetic**
12S survey of six North Sea samples (assumed coordinates); it demonstrates the chain, not a real survey.

Git keeps the `summary.json` of every SDM run and the aggregated outputs; the SDM rasters are re-created by
`run_pilot.sh` (see `.gitignore`).

## Argo / BMD

`argo/workflow.yaml` chains the BATs for one Natura 2000 site: `fetch-aoi` → (`sdm-batch`, `habitat-site`,
`habitat-context`, `trends`) in parallel → `aggregate`. Parameters: `sitecode`, `reference_bbox`, `context_pad`,
`instruments`, `scenario_set`, `taxa_limit`, `sdm_workers`, `habitat_resolution`, `trends_start_year`,
`trends_end_year`, `key_scenarios`. `argo/ro-crate-metadata.json` describes it (Workflow RO-Crate 1.0). The images are
the local tags; replace them with the BMD registry tags before submitting. Checked with `argo lint --offline`; not yet
run on a cluster.

## Caveats

- Suitable habitat is modelled (MPA Europe); it is not occurrence or abundance. Scenarios are not predictions and do
  not always rank by severity.
- Reference regions are rectangles, not official MSFD sub-region polygons, so "% of regional habitat" is approximate.
- EUSeaMap is a broad-scale model; candidate habitat types must be confirmed with local maps or surveys.
- Habitat heterogeneity is not species diversity and depends on the parameters.
- Occurrence-record trends reflect sampling effort as well as biodiversity.
- The eDNA demonstration uses synthetic data.
- Licences: MPA Europe SDMs CC BY-NC 4.0 (keep `licence` with any reuse); EMODnet and Bio-ORACLE CC BY 4.0; Natura
  2000 data from the EEA (reuse with attribution); OBIS records under their datasets' licences.

## Files

| Path | Purpose |
|---|---|
| `DESCRIPTION.md` | One-page description: overview, status, features, inputs, methods, outputs, planned updates, policy relevance |
| `PLAN.md` | The plan this folder implements (all BAT outputs → policy uses, use cases, gaps, roadmap) |
| `policy_aggregator.py` | The aggregator |
| `policy_aggregator.drawio`, `policy_aggregator.drawio-1. Run flow.png`, `policy_aggregator.drawio-3. Overview (report).png` | draw.io diagram of the aggregator: run flow (page 1), simplified overview for reports (page 3), with their PNG exports |
| `fetch_aois.py`, `aoi/` | AOI library and its builder |
| `run_sdm_batch.py` | SDM batch over the protected list |
| `run_pilot.sh`, `pilot_runs/`, `policy_output/` | Pilot reproduction script, BAT runs, aggregated outputs |
| `tests/test_unit.py`, `tests/validate_outputs.py` | Offline unit tests; independent checks of an output folder |
| `argo/` | Argo workflow and RO-Crate |
| `data/` | Bundled copies of the protected lists and the SDM species list (for the image) |
| `Dockerfile`, `requirements.txt`, `pytest.ini` | Image `bmd-bat-policy:1.0.0` |
| `VALIDATION.md` | Pilot results and checks |
| `REPORT.md` | Implementation report: task, plan, every step as executed, problems found and fixed, design decisions |

Code licence: Apache 2.0 (repository [LICENSE](../../LICENSE)).
