# bmd-bat-edna-pema: PEMA's eDNA metabarcoding analysis as one Python file + one Docker image

`pema_edna.py` re-implements the orchestration of the [PEMA](https://github.com/hariszaf/pema) Nextflow pipeline
(v3.0.0, `../BIO-PEMA/pema.nf`) in a single Python file, and the `Dockerfile` packs it with every tool it calls
into a single image. It takes paired-end amplicon reads and returns an ASV/OTU abundance table with a taxonomy
for each ASV/OTU, with the same steps, tools, parameters and output files as PEMA.

```
raw read pairs (<sample>_R1/_R2.fastq[.gz])
  -> cutadapt          primer removal (marker_gene ITS, as PEMA; or cutadapt.enabled: true)
  -> fastp             quality control + merging of the pairs   (filtering only, for DADA2)
  -> VSEARCH           dereplication per sample, SHA1 hashing, amplicon contingency table
  -> Swarm ASVs  |  VSEARCH OTUs (precluster, de-novo chimera removal, clustering)  |  DADA2 ASVs
  -> oligoton removal (min_oligotons)
  -> crest4 (BLAST / VSEARCH)  |  RDPClassifier          (+ building / training / downloading the database)
  -> optional NCBI Taxonomy mapping (NCBI Datasets REST API)
  => <crest|rdp>_assignment/tax_assigned_table.tsv  (ASV/OTU, abundance per sample, Taxonomy)
```

What is the same as PEMA, what differs:

| | PEMA (Nextflow) | pema_edna.py |
|---|---|---|
| Orchestration | Nextflow, ~25 processes, helper scripts in `scripts/` | one Python file (helper scripts ported into it, DADA2 R script embedded) |
| Containers | 7 images (pema-nf, fastp, vsearch, swarm, cutadapt, crest4, rdp, dada2, ncbi-datasets) | 1 image |
| Tool versions | fastp 1.0.1, VSEARCH 2.30.4, Swarm 3.1.6, cutadapt 5.2, crest4 4.4.5, RDPClassifier 2.13 | same (crest4 4.4.6 from conda-forge, BLAST+ 2.17) |
| Parameters | `pema.yaml` | the same YAML (or JSON) layout, + CLI options and `--set` |
| Outputs | see `../BIO-PEMA/output_descr.md` | same files and folders, + `run_summary.json`, `parameters_used.json`, `pema_edna.log` |
| NCBI Taxonomy | `datasets` CLI container | NCBI Datasets v2 REST API (urllib), same rate limits and output files |
| DADA2 | separate R container | R + DADA2 only in the optional `WITH_DADA2=true` build (keeps the default image smaller) |
| VSEARCH OTU representatives | VSEARCH's soft-masked (lowercase) low-complexity bases kept | upper-cased, so each representative is exactly the sequence its `Seed` hash names |
| Extensions | – | `rdp.database: 16srrna` (etc.): the models shipped with RDPClassifier, no download/training needed; `cutadapt.enabled` to remove primers for any marker; built-in consistency checks |
| Parallelism | samples processed in parallel by Nextflow | samples processed one after the other (each tool multi-threaded with `threads`) |

## Build

```powershell
cd C:\DockerShare\BATs\src\BAT-eDNA_PEMA
docker build -t bmd-bat-edna-pema:1.0.0 .
# optional, with R + DADA2 for clustering_algo: dada2 (5.3 GB instead of 3.2 GB):
docker build -t bmd-bat-edna-pema:1.0.0-dada2 --build-arg WITH_DADA2=true .
```

The image (`mambaorg/micromamba` base, conda-forge + bioconda) contains Python 3.12 (PyYAML), fastp, VSEARCH,
Swarm, cutadapt, crest4 + BLAST+, RDPClassifier (+ Java). Size: about 3.2 GB, of which BLAST+ ~0.6 GB,
RDPClassifier with its built-in models ~0.55 GB and Java ~0.3 GB (crest4 needs BLAST+, RDPClassifier needs Java).

## Run

The image is `bmd-bat-edna-pema:1.0.0` and the examples name the container `bmd-bat-edna-pema` (`--name`; with `--rm`
the name is free again when a run ends, so only one run at a time can use it). The entrypoint is `pema_edna.py`;
mount your reads, output folder and (optionally) database folders:

```powershell
docker run --rm --name bmd-bat-edna-pema -v ${PWD}/my_reads:/data/reads -v ${PWD}/out:/data/out -v ${HOME}/pema_dbs:/dbs `
    bmd-bat-edna-pema:1.0.0 --config /data/out/my_params.yaml
```

```powershell
docker run --rm --name bmd-bat-edna-pema -v ${PWD}:/data bmd-bat-edna-pema:1.0.0 `
    --raw-reads reads --marker-gene 16S --outdir results `
    --clustering-algo swarm --classifier rdp --rdp-database 16srrna --threads 8
```

```powershell
docker run --rm --name bmd-bat-edna-pema -v ${PWD}:/data -v ${HOME}/.crest4:/dbs/crest4 bmd-bat-edna-pema:1.0.0 `
    --raw-reads reads --marker-gene 18S --classifier crest --crest-database silvamod138pr2 `
    --set crest.search_algo=vsearch --set fastp.length_required=100
```

- The working directory in the container is `/data`; relative paths are relative to it.
- Parameter precedence: built-in defaults (= `pema.yaml` / `pema.nf` defaults) < `--config` file < CLI options < `--set`.
- `--print-config` prints the resolved parameters (after PEMA's rules, e.g. `n_base_limit 0` for Swarm) and exits.
- crest4's built-in databases (`silvamod138pr2`, ...) are downloaded by crest4 into `crest.mount_crest_dbs`
  (default `/dbs/crest4`, `CREST4_DIR`): mount a folder there to download them only once.
- Exit codes: 0 = success, 1 = error (parameters, input, a tool failed; see `<outdir>/pema_edna.log`),
  3 = finished but a consistency check in `run_summary.json` failed.
- Without Docker: `python pema_edna.py ...` works the same if the tools are in `PATH` (e.g. a conda environment
  with the packages of the Dockerfile).

## Input

`raw_reads` is a folder of paired-end fastq files (`.fastq`, `.fq`, optionally `.gz`). The two files of a sample
are recognised by `_1/_2` or `_R1/_R2` (also `.R1`, `-1`, ...) in their names; the part before it is the sample name,
e.g. `S1_1.fastq.gz`, `S1_S1_L001_R1_001.fastq.gz` (same rules as PEMA's `findReadPairs`).

## Parameters

Every parameter can be set in the config file (YAML/JSON, same layout as PEMA's `pema.yaml`, nested keys below are
written `section.key`), and with `--set section.key=value` (value parsed as YAML, e.g. `true`, `0.97`, `null`).
"PEMA key" is the key in `../BIO-PEMA/pema.yaml`; it is the same key here unless noted.
A parameter left empty (`null`) is not passed to its tool, so the tool's own default applies.

### General

| Parameter | CLI option | Type | Default | Description | PEMA key |
|---|---|---|---|---|---|
| `raw_reads` | `--raw-reads` | path | – (required) | Folder with the paired-end fastq files | `raw_reads` |
| `marker_gene` | `--marker-gene` | `16S`/`18S`/`12S`/`COI`/`ITS` | – (required) | Marker gene; `ITS` turns primer removal (cutadapt) on | `marker_gene` |
| `threads` | `--threads` | int | `3` | Threads for fastp (max 16), Swarm, VSEARCH, cutadapt, crest4, DADA2 | `threads` |
| `outdir` | `--outdir` | path | `results` | Output folder | `outdir` |
| `clustering_algo` | `--clustering-algo` | `swarm`/`vsearch`/`dada2` | `swarm` | Swarm ASVs, VSEARCH OTUs, or DADA2 ASVs (DADA2 image only) | `clustering_algo` |
| `classifier` | `--classifier` | `crest`/`rdp` | `crest` | Taxonomy assignment with crest4 or RDPClassifier | `classifier` |
| `min_oligotons` | `--min-oligotons` | int | `5` | ASVs (Swarm, DADA2) with a total abundance below this are removed; 0 keeps all | `min_oligotons` |
| `keep_work` | `--keep-work` | bool | `false` | Keep the temporary `work_*` folder in `outdir` | – (new) |
| – | `--config`, `-c`, `--params-file` | path | – | YAML/JSON parameters file | (`--params-file` of Nextflow) |
| – | `--set` | `section.key=value` | – | Override any parameter (repeatable) | – |
| – | `--print-config` | flag | – | Print the resolved parameters and exit | – |

### cutadapt (primer removal; on for `marker_gene: ITS`)

| Parameter | CLI option | Type | Default | Description | PEMA key |
|---|---|---|---|---|---|
| `cutadapt.enabled` | `--remove-primers auto/true/false` | bool/null | `null` (= only for ITS) | Force primer removal on/off for any marker | – (new) |
| `cutadapt.forward_primer` | `--forward-primer` | IUPAC string | – (required if enabled) | Forward primer 5'->3'; removed from read 1 (`-g`), its reverse complement from read 2 (`-A`) | `cutadapt.forward_primer` |
| `cutadapt.reverse_primer` | `--reverse-primer` | IUPAC string | – (required if enabled) | Reverse primer 5'->3'; removed from read 2 (`-G`), its reverse complement from read 1 (`-a`) | `cutadapt.reverse_primer` |
| `cutadapt.<option>` | `--set cutadapt.<option>=...` | any | – | Any other cutadapt long option without `--`, e.g. `minimum-length: 50`, `discard-untrimmed: true` | `cutadapt.<option>` |

cutadapt always runs with `-n 2 --cores <threads>`. Note (inherited from PEMA): with `-n 2` and cutadapt's default
minimum overlap of 3, a second pass can trim the first bases of an amplicon when they match the end of the forward
primer (e.g. `...ATTGG` + `TGG...`). Setting `cutadapt.overlap: 10` (cutadapt `-O 10`) avoids it.

### fastp (quality control and merging)

All keys are fastp long options (`--<key> <value>`; `true` = flag, `false`/`null` = not passed). Any other fastp
option can be added the same way. fastp always runs with `--merge` (not for DADA2) and `--thread`.

| Parameter | Type | Default | Description (fastp) | PEMA key |
|---|---|---|---|---|
| `fastp.detect_adapter_for_pe` | bool | null | Adapter auto-detection for paired-end data | same |
| `fastp.adapter_sequence` | string | null | Adapter for read 1 | same |
| `fastp.adapter_sequence_r2` | string | null | Adapter for read 2 | same |
| `fastp.correction` | bool | null | Base correction in overlapped regions | same |
| `fastp.overlap_len_require` | int | null (30) | Minimum overlap length to detect/merge a pair | same |
| `fastp.overlap_diff_limit` | int | null (5) | Maximum mismatches in the overlap | same |
| `fastp.overlap_diff_percent_limit` | int | null (20) | Maximum % mismatches in the overlap | same |
| `fastp.overrepresentation_analysis` | bool | null | Overrepresented sequence analysis | same |
| `fastp.overrepresentation_sampling` | int | null (20) | One in N reads used for it | same |
| `fastp.low_complexity_filter` | bool | null | Low complexity filter | same |
| `fastp.complexity_threshold` | int | null (30) | Required complexity (%) | same |
| `fastp.disable_length_filtering` | bool | null | Disable the length filter | same |
| `fastp.length_limit` | int | null (0) | Discard reads longer than this (0 = no limit) | same |
| `fastp.length_required` | int | null (15) | Discard reads shorter than this (DADA2: min of the truncation lengths) | same |
| `fastp.n_base_limit` | int | null (5) | Discard a pair with more Ns; **forced to 0 for Swarm and DADA2** | same |
| `fastp.cut_front` / `cut_tail` / `cut_right` | bool | null | Sliding-window quality trimming from 5' / 3' / right | same |
| `fastp.cut_front_mean_quality` / `cut_tail_mean_quality` / `cut_right_mean_quality` | int | null (20) | Window mean quality | same |
| `fastp.cut_front_window_size` / `cut_tail_window_size` / `cut_right_window_size` | int | null (4) | Window size | same |
| `fastp.trim_poly_g` | bool | null | PolyG tail trimming | same |
| `fastp.poly_g_min_len` | int | null (10) | Minimum polyG length | same |
| `fastp.disable_trim_poly_g` | bool | null | Disable polyG trimming | same |
| `fastp.max_len1` / `max_len2` | int | null | Truncate reads 1 / 2 (set from `dada2.trunc_len_*`) | (set by pema.nf for DADA2) |

### swarm (`clustering_algo: swarm`)

| Parameter | Type | Default | Description | PEMA key |
|---|---|---|---|---|
| `swarm.differences` | int | `1` | Maximum differences between amplicons (`-d`) | same |
| `swarm.fastidious` | bool | `true` | Fastidious mode; only with `differences: 1` (switched off otherwise) | same |
| `swarm.boundary` | int | `2` | Minimum mass of large clusters (fastidious only) | same |
| `swarm.ceiling` | int | null | Maximum memory (MB) of the Bloom filter (fastidious only) | same |
| `swarm.bloom-bits` | int | `16` | Bits per Bloom filter entry (fastidious only) | same |
| `swarm.match-reward` | int | null | Match reward (only with `differences` > 1) | same |
| `swarm.mismatch-penalty` | int | null | Mismatch penalty (only with `differences` > 1) | same |
| `swarm.gap-opening-penalty` | int | null | Gap opening penalty (only with `differences` > 1) | same |
| `swarm.gap-extension-penalty` | int | null | Gap extension penalty (only with `differences` > 1) | same |

### vsearch (`clustering_algo: vsearch`)

| Parameter | Type | Default | Description | PEMA key |
|---|---|---|---|---|
| `vsearch.threshold` | float (0-1] | `0.97` | Identity threshold for preclustering and OTU clustering (`--id`) | same |
| `vsearch.min_oligotons` | int | null (= `min_oligotons`) | Unique amplicons with a total abundance below this are removed before clustering (`--minuniquesize`) | same |

### dada2 (`clustering_algo: dada2`, image built with `WITH_DADA2=true`)

| Parameter | Type | Default | Description | PEMA key |
|---|---|---|---|---|
| `dada2.trunc_len_forward` | int | null | Truncate forward reads to this length (fastp `max_len1`, also sets `length_required`) | same |
| `dada2.trunc_len_reverse` | int | null | Truncate reverse reads to this length (fastp `max_len2`) | same |
| `dada2.pool` | `false`/`true`/`pseudo` | `false` | Sample pooling for denoising | same |
| `dada2.min_overlap` | int | `12` | Minimum overlap to merge denoised pairs | same |
| `dada2.max_mismatch` | int | `0` | Maximum mismatches in the overlap | same |
| `dada2.chimera_method` | `consensus`/`pooled`/`per-sample` | `consensus` | Chimera removal method | same |
| `dada2.nbases` | number | `1e8` | Bases used to learn the error rates | same |

The embedded DADA2 R script is PEMA's `scripts/dada2_denoise.R`; `run_dada2` then writes PEMA's ASV tables.

### crest (`classifier: crest`)

| Parameter | CLI option | Type | Default | Description | PEMA key |
|---|---|---|---|---|---|
| `crest.database` | `--crest-database` | string/path | `silvamod138pr2` | crest4 built-in (`ssuome`, `silvamod138pr2`, `mitofish`, `midori253darn`, downloaded by crest4), PEMA database (`unite2025`, downloaded from `download_url`), the name of a custom database in `mount_crest_dbs`, or a path to a database folder | `crest.database` |
| `crest.mount_crest_dbs` | `--crest-dbs-dir` | path | null (`CREST4_DIR` = `/dbs/crest4` in the image) | Folder with one sub-folder per crest4 database; downloads and built databases are saved here | `crest.mount_crest_dbs` |
| `crest.download_url` | | URL | `https://zenodo.org/records/23298141/files` | Where PEMA's crest4 databases are downloaded from | same |
| `crest.search_algo` | | `blast`/`vsearch` | `blast` | Similarity search algorithm | same |
| `crest.min_score` | | float | null (155 for blast, 0.75 for vsearch) | Minimum bit-score (BLAST) or identity (VSEARCH) of a hit | same |
| `crest.min_smlrty` | | bool | `true` | Minimum similarity filter (no assignment to ranks whose identity threshold is not met) | same |
| `crest.score_drop` | | float | `2.0` | Hits below (100 - score_drop)% of the best hit are ignored | same |
| `crest.threads` | | int | null (= `threads`) | Threads for the search | same |
| `crest.train.taxonomy` | | path | null | Build a custom database: taxonomy file (`<acc> TAB <lineage with / or ;> [TAB <name>]`) | same |
| `crest.train.sequences` | | path | null | Build a custom database: fasta (first word = accession; gaps removed) | same |

### rdp (`classifier: rdp`)

| Parameter | CLI option | Type | Default | Description | PEMA key |
|---|---|---|---|---|---|
| `rdp.database` | `--rdp-database` | string/path | – (required) | A folder name in `databases_dir`, a path to a trained database (with `rRNAClassifier.properties`), a PEMA database (`12S_v200`/`12S_v2.0.0`, `midori_1`, `midori_2`: downloaded), or **a model shipped with RDPClassifier: `16srrna`, `fungallsu`, `fungalits_warcup`, `fungalits_unite`** (new) | `rdp.database` |
| `rdp.databases_dir` | `--rdp-databases-dir` | path | null | Folder with the trained databases; downloads and trained databases are saved here | same |
| `rdp.download_url` | | URL | `https://zenodo.org/records/23298141/files` | Where PEMA-trained databases are downloaded from | same |
| `rdp.confidence` | | float 0-1 | `0.8` | Ranks are kept from the top down while their confidence is at least this | same |
| `rdp.memory` | | string | `8 GB` | Java heap for classification (90 % of it is used, min 512 MB) | same |
| `rdp.train.taxonomy` | | path | null | Train a custom database: tsv with header, id column + one column per rank | same |
| `rdp.train.sequences` | | path | null | Train a custom database: fasta (ids as in the taxonomy file) | same |
| `rdp.train.rename_duplicates` | | bool | `false` | Rename a taxon name used under different parents (`<name>_1`, ...) instead of failing | same |
| `rdp.train.memory` | | string | `16 GB` | Java heap for training | same |

### ncbi_taxonomy (optional)

| Parameter | CLI option | Type | Default | Description | PEMA key |
|---|---|---|---|---|---|
| `ncbi_taxonomy.get_ncbi_taxonomy` | `--ncbi` | bool | `false` | Map the lowest taxon of each assignment to NCBI Taxonomy (needs internet) | same |
| `ncbi_taxonomy.ncbi_api_key` | | string | null (or env `NCBI_API_KEY`) | NCBI API key (10 instead of 5 requests/s) | same |
| `ncbi_taxonomy.max_parallel` | | int | null (2 without key, 4 with) | Concurrent lookups, capped at 2 / 4 | same |
| `ncbi_taxonomy.sleep` | | float | `0.4` | Pause after each lookup (at least 0.4 s without key, 0.1 s with) | same |

## Outputs (in `outdir`)

Same layout as PEMA (`../BIO-PEMA/output_descr.md`):

```
cutadapt/<sample>.cutadapt.json             (primer removal on)
fastp/qc/<sample>.html|json, fastp/merged/<sample>.fastq.gz   (fastp/filtered/ for DADA2)
derep_samples/<sample>.fasta, linearized/<sample>.fa, hashing/<sample>.hash|.tsv
hash_all_samples.fa, amplicon_contingency_table.tsv
swarm/asvs.stats|asvs.swarms|asvs_representatives_hash.fa, oligos/filtered_asvs.*         (swarm)
vsearch/{all_samples,derep,preclustered,nonchimeras_*,otus}.*                              (vsearch)
dada2/dada2_seqtab.tsv|dada2_read_tracking.tsv|dada2_errors.pdf                            (dada2)
asvs_contingency_table.tsv, asvs_contingency_hash.tsv, asvs_representatives.fa             (swarm, dada2)
otus_contingency_table.tsv, otus_contingency_hash.tsv, otus_representatives.fa             (vsearch)
crest_assignment/assignments.txt|search.hits|tax_assigned_table.tsv                        (crest)
rdp_assignment/rdp_assignments.txt|tax_assigned_table.tsv                                  (rdp)
ncbi_taxonomy/taxonomies.json|not_found.tsv|ambiguous_candidates.tsv|tax_assigned_with_ncbi.tsv
run_summary.json        reads per sample and step, ASV/OTU counts, assigned reads, consistency checks  (new)
parameters_used.json    the resolved parameters                                                        (new)
pema_edna.log           the commands run and the tools' messages                                       (new)
```

The main result is `<crest|rdp>_assignment/tax_assigned_table.tsv`: one row per ASV/OTU, its abundance in each
sample, and its `Taxonomy` (`No hits` / `Unassigned` / empty when none).

## Validation

`run_validation.sh` (Git Bash on Windows, or Linux) runs the whole validation inside Docker, in containers named
`bmd-bat-edna-pema`, and writes everything to `validation_runs/` (results: `VALIDATION.md`):

```powershell
& "C:\Program Files\Git\bin\bash.exe" ./run_validation.sh   # on Linux: ./run_validation.sh
```

Options: `--skip-build`, `--no-markers` (only the 5 basic tests), `--no-dada2` (no DADA2 image), and an output
folder name (`./run_validation.sh validation_runs_rerun_X` or `--out DIR`; default `validation_runs/`, wiped first). The first run
downloads the reference databases (~1.3 GB) into `data/dbs/` and builds their search indexes (7.7 GB in all);
later runs reuse them (~15 min). It needs the original PEMA repository next to this folder (`../BIO-PEMA`, mounted
read-only: test reads, reference files, PEMA's own outputs for comparison).

Steps: build both images -> make the test datasets in `data/` (deterministic; kept, `--force` in
`tests/make_test_data.py` rebuilds them) -> run every `tests/configs/<run>.yaml` -> 5 error-handling runs ->
`tests/validate_outputs.py` -> `validation_runs/validation_report.md`.

| Run | Data (`data/`) | Steps |
|---|---|---|
| `16S_swarm_rdp` | `16S_real`: PEMA's `tests/data/fastp` 16S sample (130,200 pairs) split into 2 samples | fastp (PEMA's test parameters) -> Swarm -> RDPClassifier built-in 16S -> NCBI |
| `16S_vsearch_crest` | `16S_real` | fastp -> VSEARCH OTUs -> crest4 built-in `silvamod138pr2` |
| `16S_dada2_rdp` (DADA2 image) | `16S_real` | fastp filtering -> DADA2 -> RDPClassifier built-in 16S |
| `COI_mock_swarm_crest` | `COI_mock`: 12 species from PEMA's `sanity_check` COI references, known truth | cutadapt -> fastp -> Swarm -> crest4 (BLAST), database built from `sanity_check/custom_crest` |
| `COI_mock_vsearch_rdp` | `COI_mock` | cutadapt -> fastp -> VSEARCH OTUs -> RDPClassifier trained from `sanity_check/custom_rdp` |
| `markers_16S_swarm_crest` | `markers/16S`: 16S V4 mock, 12 bacterial genera (SILVA) | cutadapt -> fastp -> Swarm -> crest4 `silvamod138pr2` |
| `markers_16S_vsearch_rdp` | `markers/16S` | VSEARCH OTUs -> RDPClassifier built-in 16S (independent training set) |
| `markers_18S_swarm_crest` | `markers/18S`: 18S V4 mock, 12 metazoan genera (SILVA/PR2) | Swarm -> crest4 `silvamod138pr2` |
| `markers_ITS_swarm_crest` | `markers/ITS`: ITS1 mock, 12 fungal genera (UNITE), reads run into the primers | cutadapt (ITS mode) -> Swarm -> crest4 `unite2025` (PEMA's Zenodo database, BLAST) |
| `markers_ITS_vsearch_rdp` | `markers/ITS` | VSEARCH OTUs -> RDPClassifier built-in `fungalits_unite` |
| `markers_12S_swarm_crest` | `markers/12S`: 12S MiFish mock, 12 fish genera (MitoFish), reads run into the primers | Swarm -> crest4 `mitofish` (BLAST) |
| `markers_12S_swarm_rdp` | `markers/12S` | Swarm -> RDPClassifier `12S_v200` (PEMA's Zenodo database) |
| `markers_COI_swarm_crest` | `markers/COI`: COI Leray mock, 12 metazoan genera (MIDORI2) | Swarm -> crest4 `midori253darn` |

The marker mocks are drawn by in-silico PCR from the real reference database of each marker (degenerate primers
attached, 2 x 250 bp reads, 0.3 % substitution errors, two samples of known composition, `truth.tsv` in each folder).

## Layout

| Path | Content |
|---|---|
| `pema_edna.py` | the whole analysis (single file; Python >= 3.8, PyYAML) |
| `Dockerfile`, `.dockerignore` | the image (`bmd-bat-edna-pema:1.0.0`; `:1.0.0-dada2` with `WITH_DADA2=true`) |
| `run_validation.sh` | full in-Docker validation (named containers) -> `validation_runs/` |
| `data/` | test datasets (`16S_real/`, `COI_mock/`, `markers/<marker>/`) and the reference database cache `dbs/` (`crest4/`, `rdp/`) |
| `tests/make_test_data.py` | builds the datasets in `data/` |
| `tests/configs/*.yaml` | the parameters of each validation run (pema.yaml layout) |
| `tests/validate_outputs.py` | independent checks of the outputs -> `validation_report.md` |
| `validation_runs/` | `<run>/` outputs, `<run>.log`, `build.log`, `validate.log`, `validation_report.md`, `commands_and_results.txt` |
| `VALIDATION.md` | validation results |

PEMA: Zafeiropoulos et al. (2020), GigaScience 9(3), giaa022. The helper scripts ported into `pema_edna.py`
(including `make_new_crest_db.py` by L. Sinclair, rewritten without ete3) come from the PEMA repository.
