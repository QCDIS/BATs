---
name: argo-manifest
description: Write an Argo Workflows manifest (workflow.yaml) and RO-Crate metadata (ro-crate-metadata.json) so a BAT Docker image can run as a BMD workflow, or plan a NaaVRE workflow for it. Use when the user wants to deploy, orchestrate or describe a BAT for Argo/BMD/NaaVRE.
---

# Argo manifest + RO-Crate for a BAT

**In-repo working example: `src/BAT-Policy/argo/`.** Its `workflow.yaml` is a multi-BAT DAG: `fetch-aoi`, then `sdm-batch`, `habitat-site`, `habitat-context` and `trends` in parallel, then `aggregate`. Its `ro-crate-metadata.json` is a Workflow RO-Crate 1.0. It passes artifacts between steps, runs the BAT images with env vars, and lists the needed egress in its header. It was checked with `argo lint --offline` but not run on a cluster. Copy its patterns first.

BMD templates: `src/Example-BMD-bat-workflow-manifests-main/` (one folder per workflow with `workflow.yaml` + `ro-crate-metadata.json`; `sdm-terrestrial/` is the filled example). RO-Crate examples also in `src/Example-BMD-freshwater_sdm_IAS/ro-crate/` and `src/Example-BMD-SDMExample/sdm_example_rocrate.R`. NaaVRE plan for the marine SDM: `docs/PLAN-Marine SDM for BMD in the NaaVRE-20261125.html`.

## workflow.yaml

- `kind: Workflow`, `generateName: bmd-<bat>-`, `podGC: OnWorkflowSuccess`, `artifactGC.forceFinalizerRemoval: true`, `entrypoint: main-workflow`.
- Expose the BAT's parameters as `spec.arguments.parameters`, each with a `description` and a working default. Use the defaults from the validation runs:
  - SDM: taxonid `151324`, scenario, decade, aoi `-4,51,9,61`, model, mask, threshold.
  - Habitat diversity: aoi `-5.25,48.30,-4.95,48.50`, resolution `200`, primary_scheme `combined`, window `9`.
  - eDNA: a config file supplied as an input artifact.
- Pass parameters to the container as **env vars** (`MPA_*`, `MHD_*`, e.g. `MPA_TAXONID: "{{inputs.parameters.taxonid}}"`), or as args. The BATs are designed for env-only runs. Each BAT's parameter table in its README gives the env var names.
- Polygon AOIs (habitat diversity takes GeoJSON only) come in as an input artifact mounted at a path that `MHD_AOI` points to.
- Online BATs need egress to their data services: S3 `obis-maps` for SDM; EMODnet and Bio-ORACLE for habitat diversity; WoRMS/GBIF/OBIS/ChecklistBank for the lists build.
- Image: the registry tag of `bmd-bat-<name>:<version>` (ask the user for the registry; don't invent one).
- Output: the BAT's output dir (`/output` for SDM and habitat diversity) as an artifact with `archive: none: {}`.
- The exit handler currently lives in the argo-connector (see the example README); don't add one unless asked.
- For batches, use `withItems`/`withParam` fan-out over taxonids.

## ro-crate-metadata.json

Copy the structure of `sdm-terrestrial/ro-crate-metadata.json`: workflow name, description, version, license, creator, the input parameters (`FormalParameter`), the data sources and output files. Example data sources: the MPA Europe dataset (doi:10.5281/zenodo.23018410, CC BY-NC 4.0) for SDM; EMODnet Bathymetry DTM, EUSeaMap 2025 and Bio-ORACLE v3 (all CC-BY 4.0, citations in the README) for habitat diversity.

## Env var prefixes

| BAT | Prefix |
|---|---|
| SDM | `MPA_*` (all-SSP runner: `MPA_SCENARIOS`, `MPA_DECADES`) |
| Habitat diversity | `MHD_*` |
| Temporal trends | `TT_*` |
| eDNA PEMA | config file, or `--set` |
| eDNA biodiversity | `EDNA_BIO_*` |
| Policy aggregator | `POL_*` |
| AOI fetch | `POL_SITE`, `POL_REFERENCE_BBOX`, `POL_CONTEXT_PAD` |

Egress: OBIS/GBIF APIs for trends; the EMODnet Human Activities WFS for Natura 2000 polygons.

## Check

Validate YAML syntax (`python -c "import yaml,sys;yaml.safe_load(open(sys.argv[1]))" workflow.yaml`) and JSON. If the `argo` CLI is available, run `argo lint --offline workflow.yaml`. Replace the local image tags with the BMD registry tags before submitting. Confirm the same env-only command works locally with `docker run` before handing over.
