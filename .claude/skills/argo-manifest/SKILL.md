---
name: argo-manifest
description: Write an Argo Workflows manifest (workflow.yaml) and RO-Crate metadata (ro-crate-metadata.json) so a BAT Docker image can run as a BMD workflow, or plan a NaaVRE workflow for it. Use when the user wants to deploy, orchestrate or describe a BAT for Argo/BMD/NaaVRE.
---

# Argo manifest + RO-Crate for a BAT

Templates: `src/Example-BMD-bat-workflow-manifests-main/` (one folder per workflow with `workflow.yaml` + `ro-crate-metadata.json`; `sdm-terrestrial/` is the filled example). RO-Crate examples also in `src/Example-BMD-freshwater_sdm_IAS/ro-crate/` and `src/Example-BMD-SDMExample/sdm_example_rocrate.R`. NaaVRE plan for the marine SDM: `docs/PLAN-Marine SDM for BMD in the NaaVRE-20261125.html`.

## workflow.yaml

- `kind: Workflow`, `generateName: bmd-<bat>-`, `podGC: OnWorkflowSuccess`, `artifactGC.forceFinalizerRemoval: true`, `entrypoint: main-workflow`.
- Expose the BAT's parameters as `spec.arguments.parameters` with `description` and a working default (for SDM: taxonid 151324, scenario, decade, aoi, model, mask, threshold).
- Pass parameters to the container as **env vars** (`MPA_TAXONID: "{{inputs.parameters.taxonid}}"`) — the BATs are designed for env-only runs — or as args.
- Image: the registry tag of `bmd-bat-<name>:<version>` (ask the user for the registry; don't invent one).
- Output: the BAT's output dir (`/output` for SDM) as an artifact with `archive: none: {}`.
- The exit handler currently lives in the argo-connector (see the example README); don't add one unless asked.
- For batches, use `withItems`/`withParam` fan-out over taxonids.

## ro-crate-metadata.json

Copy the structure of `sdm-terrestrial/ro-crate-metadata.json`: workflow name, description, version, license, creator, the input parameters (`FormalParameter`), the data sources (e.g. MPA Europe dataset doi:10.5281/zenodo.23018410, licence CC BY-NC 4.0) and output files.

## Check

Validate YAML syntax (`python -c "import yaml,sys;yaml.safe_load(open(sys.argv[1]))" workflow.yaml`) and JSON. If `argo` CLI is available, `argo lint workflow.yaml`. Confirm the same env-only command works locally with `docker run` before handing over.
