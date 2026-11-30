---
name: edna-pema-run
description: Run the eDNA metabarcoding BAT (src/BAT-eDNA_PEMA, pema_edna.py) on paired-end amplicon reads (16S/18S, COI, ITS, 12S) to get an ASV/OTU table with taxonomy, write its YAML config, or compare its behaviour with the original PEMA Nextflow pipeline in src/BIO-PEMA. Use for eDNA/metabarcoding runs, parameter questions, or debugging pema_edna.py.
---

# Run the eDNA PEMA BAT

Full reference: `src/BAT-eDNA_PEMA/README.md` (parameter sections per tool). The original pipeline is `src/BIO-PEMA/pema.nf` + `pema.yaml` (read-only reference).

## Choose the setup

- **Marker → classifier/database**: 16S/18S → `rdp` with `rdp.database: 16srrna` (built in, no download) or `crest` with `silvamod138pr2`; COI → crest or rdp with a COI DB; ITS → needs primers (cutadapt is on for ITS); 12S → crest. Working examples for each: `src/BAT-eDNA_PEMA/tests/configs/*.yaml` — copy the closest one.
- **Clustering**: `swarm` (ASVs, default), `vsearch` (OTUs), `dada2` (needs the `:1.0.0-dada2` image built with `--build-arg WITH_DADA2=true`).
- Input: a folder of `<sample>_R1/_R2.fastq[.gz]` (also `_1/_2`).

## Run (image `bmd-bat-edna-pema:1.0.0`, working dir `/data`)

```powershell
docker run --rm --name bmd-bat-edna-pema -v ${PWD}:/data -v ${HOME}/pema_dbs:/dbs bmd-bat-edna-pema:1.0.0 --config my_params.yaml
```

- Precedence: defaults < `--config` < CLI options < `--set section.key=value`.
- Check resolved parameters first with `--print-config` (shows PEMA rules such as `n_base_limit 0` for Swarm).
- Mount a persistent folder on `/dbs` so crest4 databases download only once.
- Exit codes: 0 ok, 1 error (see `<outdir>/pema_edna.log`), 3 finished but a consistency check in `run_summary.json` failed.
- Samples run one after another; set `threads` for speed.

## Results

`<outdir>/<crest|rdp>_assignment/tax_assigned_table.tsv` (ASV/OTU × sample abundance + taxonomy), plus `run_summary.json`, `parameters_used.json`, `pema_edna.log`. Output layout follows `src/BIO-PEMA/output_descr.md`. Report the number of reads kept per step, ASVs/OTUs, the share assigned at each rank, and any failed consistency checks.

## Changing pema_edna.py

Keep parity with PEMA (same steps, tool versions, parameter names) unless the README's "differs" table documents the change; update that table and re-run the validation (`bat-validate` skill).
