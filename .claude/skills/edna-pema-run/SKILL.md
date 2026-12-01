---
name: edna-pema-run
description: Run the eDNA metabarcoding BAT (src/BAT-eDNA_PEMA) - pema_edna.py turns paired-end amplicon reads (16S/18S, COI, ITS, 12S) into an ASV/OTU table with taxonomy; edna_biodiversity.py turns that table into composition, alpha/beta diversity, species detections (flagging EU-protected species) and Darwin Core occurrences. Use for eDNA/metabarcoding runs, YAML configs, diversity or detection questions on PEMA results, publishing eDNA occurrences to OBIS/GBIF, or comparing with the original PEMA pipeline in src/BIO-PEMA.
---

# Run the eDNA PEMA BAT

Full reference: `src/BAT-eDNA_PEMA/README.md` (parameter sections per tool). The original pipeline is `src/BIO-PEMA/pema.nf` + `pema.yaml` (read-only reference).

## Choose the setup

- **Marker → classifier/database** (all validated; copy the closest `src/BAT-eDNA_PEMA/tests/configs/*.yaml`):

  | Marker | Options |
  |---|---|
  | 16S | `rdp` + `rdp.database: 16srrna` (built in, no download), or `crest` + `silvamod138pr2` |
  | 18S | `crest` + `silvamod138pr2` |
  | COI | `crest` + `midori253darn`, or a custom crest/rdp database |
  | ITS | needs primers (cutadapt is on for ITS); `crest` + `unite2025` or `rdp` `fungalits_unite` |
  | 12S | `crest` + `mitofish`, or `rdp` `12S_v200` |

  With an RDP model trained independently, species names can be wrong when the true species is missing from the reference. See the 12S example in `VALIDATION.md`.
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

## Step 2: biodiversity analysis with `edna_biodiversity.py`

The same image provides this second tool; select it with `--entrypoint edna_biodiversity.py`. It needs no network.

```powershell
docker run --rm --name bmd-bat-edna-pema -v ${PWD}:/data -v C:\DockerShare\BATs\src\BAT-eu_protected_marine_lists:/lists:ro -v C:\DockerShare\BATs\src\BAT-SDM_MPAEU\data:/sdm:ro --entrypoint edna_biodiversity.py bmd-bat-edna-pema:1.0.0 --input results --outdir results/biodiversity --metadata samples.csv --protected-list /lists/eu_protected_marine_species.csv --species-list /sdm/species-details.csv --rarefy min
```

- Parameters: `--config`, `EDNA_BIO_*` env vars, then CLI. `--print-config` shows the resolved values.
- Exit codes: 0 ok; 1 input/metadata/list error; 2 invalid option; 3 finished but a consistency check failed.
- **Metadata CSV**: sample id, `latitude`/`longitude` (WGS84), `date`, `depth`, `site`, `ecosystem`. It is needed for coordinates in the occurrence records; samples without metadata get records with no coordinates.
- **Detection thresholds**: `--min-reads` (default 2), `--min-relative-abundance`, `--min-confidence` (RDP), `--min-identity` (crest4), `--detection-rank species|genus`. Set them deliberately before claiming a protected species was detected.
- **Ranks**: for crest4 databases, ranks are inferred from the lineage. For an unfamiliar database, check `rank_method` in `asv_taxonomy_ranks.tsv`, or give `--rank-labels`.
- **Outputs**: `composition/`, `diversity/` (alpha, Bray-Curtis/Jaccard + PCoA, rarefaction), `detection/` (incl. `protected_species_detected.tsv`), `occurrence/` (`occurrences_dwc.csv` + `dna_derived_data.csv` ready for OBIS/GBIF, `sdm_presence_points.csv`), `plots/`, `summary.json`/`.csv`.
- **Links to other BATs**: `summary.json → detection.mpaeu_sdm_taxonids` lists the detected species that have an MPA Europe SDM. Run the `sdm-mpaeu-run` skill for them and overlay `sdm_presence_points.csv`. BAT-Policy takes the output folder via `--edna AOI=FOLDER`.
- **Caveats to report**: read counts are relative, not abundances (compare after `--rarefy`). Chao1 is about the same as observed richness because PEMA drops rare ASVs. A detection is a classifier result: report its confidence or identity. Names are matched to the lists by binomial, offline.

## Changing pema_edna.py or edna_biodiversity.py

For `pema_edna.py`, keep parity with PEMA (same steps, tool versions, parameter names) unless the README's "differs" table documents the change. Update that table and re-run `run_validation.sh`. For `edna_biodiversity.py`, run `tests/test_edna_biodiversity.py` and `run_biodiversity_validation.sh`, and update `REPORT.md` if the design changes (`bat-validate` skill).
