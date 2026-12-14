# PEMA v3.0.0: a reference to the original Nextflow pipeline

This document describes the **original PEMA pipeline** as it is kept in this repository, in
[`../BIO-PEMA`](../BIO-PEMA) (upstream reference code, not modified here). It is meant for readers who want to
understand PEMA itself, and to compare it with this BAT's port, [`pema_edna.py`](pema_edna.py).

Every statement below comes from the PEMA source files, with paths relative to `src/BIO-PEMA/`. Where PEMA's own
documentation and its code disagree, this document follows the code and says so (see
[Documentation vs code](#documentation-vs-code)).

![PEMA v3.0.0 workflow](DOCS-PEMA.drawio.png)

The diagram is [`DOCS-PEMA.drawio`](DOCS-PEMA.drawio) (draw.io / diagrams.net; the PNG above is its export). It uses
the same layout and colours as [`pema_edna.drawio`](pema_edna.drawio), so the two can be compared side by side.

Contents:
[1 Purpose and history](#1-purpose-and-history) ·
[2 Repository layout](#2-repository-layout) ·
[3 The workflow](#3-the-workflow) ·
[4 Branches](#4-branches) ·
[5 Inputs and outputs](#5-inputs-and-outputs) ·
[6 Running it](#6-running-it) ·
[7 Strengths, limitations and known issues](#7-strengths-limitations-and-known-issues) ·
[8 Mapping to this repository's port](#8-mapping-to-this-repositorys-port)

---

## 1. Purpose and history

**PEMA** (*Pipeline for Environmental DNA Metabarcoding Analysis*) turns paired-end Illumina amplicon reads into an
**ASV or OTU table with a taxonomy** for each ASV/OTU and its abundance in each sample, plus per-sample quality
reports (`README.md`, "PEMA: biodiversity in all its different levels"). It supports five marker genes: 16S rRNA
(bacteria), 18S rRNA and COI (metazoa), ITS (fungi) and, since v2.1.4, 12S rRNA (fish/vertebrates).

- **Citation.** Zafeiropoulos H., Viet H.Q., Vasileiadou K., Potirakis A., Arvanitidis C., Topalis P., Pavloudi C.,
  Pafilis E. (2020). *PEMA: a flexible Pipeline for Environmental DNA Metabarcoding Analysis of the 16S/18S
  ribosomal RNA, ITS, and COI marker genes.* GigaScience 9(3): giaa022.
  <https://doi.org/10.1093/gigascience/giaa022> (`README.md`, "Citation").
- **Version in this repository: 3.0.0** (`nextflow.config`, `manifest.version = '3.0.0'`; requires
  `nextflowVersion >= 25.04.0`). Upstream: <https://github.com/hariszaf/pema>. License: GNU GPLv3.
- **History** (`CHANGELOG.md`). PEMA v1.x and v2.x were written in BigDataScript, shipped as one large
  Docker/Singularity image and configured with a `parameters.tsv` file (tags `v.2.1.5` and `v2.2.0`). v3.0.0 is a
  rewrite in **Nextflow** in which every step runs in its own container and one YAML file (`pema.yaml`) holds all
  parameters. In v3, fastp replaces Trimmomatic, BayesHammer and PANDAseq/SPAdes; crest4 replaces CREST; the NCBI
  Datasets CLI replaces ncbi-taxonomist; DADA2 is new. The v2 phylogeny-based assignment (EPA-ng), the phyloseq
  analysis and CROP clustering are **not** in v3.

## 2. Repository layout

| Path (in `src/BIO-PEMA/`) | Purpose |
|---|---|
| `pema.nf` | The main Nextflow script. It reads the YAML file, checks and adjusts the parameters (`checkSupported`, `resolve*Params`), and holds the `workflow {}` that chains all processes. |
| `pema.yaml` | The parameters file to copy and fill in. It documents every key, with example values (these are not always the code's defaults, see [3.1](#31-parameters-and-defaults)). |
| `nextflow.config` | Manifest (name, version 3.0.0), container profiles (`docker` default, `podman`, `singularity`, `apptainer`), the `slurm` executor profile, the `reports` profile (timeline, report, trace in `pipeline_info/`), and the retry policy. |
| `modules/*.nf` | One file per tool or step: `utils.nf` (YAML loading, `findReadPairs`, `paramsToCliArgs`, `VSEARCH_MAP_BACK`, `GUNZIP`), `cutadapt.nf`, `fastp.nf`, `vsearch.nf`, `hash.nf`, `contingency.nf`, `swarm.nf`, `oligos.nf`, `dada2.nf`, `crest.nf`, `rdpclassifier.nf`, `ncbi.nf`. `fastp.nf`, `swarm.nf`, `crest.nf` and `ncbi.nf` also have a standalone `workflow {}` for testing one step. `modules/README.md` has developer notes (strict syntax, how parameters load). |
| `scripts/` | Helper scripts that run inside the `hariszaf/pema-nf` image (copied to `/opt/pema/scripts`): hashing (`hash_fasta.py`), contingency tables (`contingency_table.sh`, `asv_contingency_table.sh`, `otu_contingency_table.py`), oligoton removal (`remove_oligotons.py`), VSEARCH map-back (`map_vsearch.py`), taxonomy tables (`crest_tax_table.py`, `rdp_tax_table.py`), database preparation (`crest_training_files.py`, `make_new_crest_db.py`, `rdp_training_files.py`), NCBI merging (`ncbi_taxonomy_table.py`) and `dada2_denoise.R` (staged from `${projectDir}`, run in the DADA2 container). `phyloTaxTable.py` and `makePhyloseqForCoiCase.sh` are v2 leftovers that nothing calls. |
| `containers/` | `Dockerfile.pema_nf` (Debian + Python/pandas/numpy, gawk, procps + `scripts/`), `Dockerfile.crest4` (crest4 4.4.5 with BLAST+, VSEARCH, ete3), and two Dockerfiles that the pipeline does **not** use (`Dockerfile.dada2`, `Dockerfile.rdpclassifier`). `containers/README.md` lists which image each process uses. |
| `output_descr.md` | Description of every output file and folder. |
| `sanity_check/` | `run_sanity_check.sh` runs `pema.nf` on a test dataset per marker (downloaded, ~280 MB) with different clustering/classifier combinations and reports OK/FAILED/SKIPPED per test. `custom_crest/` and `custom_rdp/` hold small reference sets (Amvrakikos COI species) to build/train a database without downloading one. The `*/parameters.tsv` files are PEMA v2.2.0 parameter files and are not used by v3. |
| `tests/` | Small inputs (`tests/data/`) and YAML files (`tests/configs/`) to run the `fastp`, `swarm` and `crest` modules on their own (`tests/README.md`). |
| `docs/` | Sources of the Jekyll documentation site (<https://hariszaf.github.io/pema_documentation/>): v3 pages in `docs/`, v2 pages in `docs/v2/`. |
| `.github/workflows/` | Empty in this copy. `README.md` refers to `tests.yml` and `docs.yml`, which are not here. |
| `runtime/` | Not part of the pipeline: `pema.nf` and PEMA's README do not refer to it. Its README describes a "dedicated runtime environment" image (`vre-bio-pema-runtime`) with Python, Nextflow and YAML tooling, apparently added for a VRE deployment. |
| `CHANGELOG.md`, `CONTRIBUTING.md`, `README.md` | Release notes, contribution guide, user documentation. |

## 3. The workflow

`pema.nf` is a single `workflow {}` block (lines 326-532). Every step is a Nextflow **process** that runs in its own
container. Processes pass files to each other through **channels**. A process that gets one item per sample runs
once per sample, and these tasks run in parallel. `.collect()` waits for all samples and passes them to the next
process as one list.

### 3.1 Parameters and defaults

The pipeline is started with `nextflow run pema.nf --params-file my.yaml`. `params.paramsFile` holds the path, and
`loadYamlParams()` (`modules/utils.nf`) reads one section at a time with Groovy's `YamlSlurper`. `valueOr()` gives
the default only when a key is missing, so `0` and `false` are kept. In the tool sections (`fastp`, `swarm`,
`cutadapt`), `paramsToCliArgs()` turns every non-null key into a `--key value` option and every `true` into a
`--key` flag. **An empty key is not passed, so the tool's own default applies.**

| Key | Default in the code (`pema.nf`) | Value in the shipped `pema.yaml` |
|---|---|---|
| `raw_reads` | required | `path/to/your/reads` |
| `marker_gene` | required: `16S`, `18S`, `12S`, `COI`, `ITS` | `16S` |
| `threads` | 3 | 3 |
| `outdir` | `results` | `results` |
| `clustering_algo` | `swarm` (`swarm`, `vsearch`, `dada2`) | `swarm` |
| `classifier` | `crest` (`crest`, `rdp`) | `crest` |
| `min_oligotons` | 5 | **10** |
| `cutadapt.forward_primer` / `reverse_primer` | required for ITS (IUPAC checked) | ITS1F `CTTGGTCATTTAGAGGAAGTAA` / ITS2 `GCTGCGTTCTTCATCGATGC` |
| `fastp.*` | the section must exist; any fastp option | all keys empty (fastp defaults) |
| `swarm.differences` | 1 | 1, `fastidious: true`, `boundary: 2`, `bloom-bits: 16` |
| `vsearch.threshold` | 0.97 | **0.98** |
| `vsearch.min_oligotons` | the global `min_oligotons` | **2** |
| `dada2.trunc_len_forward` / `_reverse` | none (no truncation) | **240 / 200** |
| `dada2.pool`, `min_overlap`, `max_mismatch`, `chimera_method`, `nbases` | `false`, 12, 0, `consensus`, 1e8 | same |
| `crest.database` | required (no default) | `silvamod138pr2` |
| `crest.search_algo` | `blast` | **`vsearch`** |
| `crest.min_score` | 155 with BLAST (bit score), 0.75 with VSEARCH (identity) | 0.75 |
| `crest.min_smlrty`, `score_drop`, `threads` | `true`, 2.0, `threads` | same |
| `crest.mount_crest_dbs`, `download_url` | none, `https://zenodo.org/records/23298141/files` | empty, same URL |
| `rdp.database` | required | `12S_v200` |
| `rdp.confidence`, `memory` | 0.8, `8 GB` | same |
| `rdp.train.rename_duplicates`, `train.memory` | `false`, `16 GB` | same |
| `ncbi_taxonomy.get_ncbi_taxonomy` | off | `false` |
| `ncbi_taxonomy.max_parallel` | 2 without an API key, 4 with one (capped to these) | empty |
| `ncbi_taxonomy.sleep` | 0.4 s (minimum 0.4 s without a key, 0.1 s with one) | empty |

The rules that `pema.nf` applies before anything runs:

- `checkSupported()` stops on an unknown `marker_gene`, `clustering_algo` or `classifier` (lines 72-82).
- `resolveFastpParams()` stops if there is no `fastp` section. With Swarm **or DADA2** it forces `n_base_limit = 0`,
  because neither accepts `N`s (lines 98-107).
- `resolveSwarmParams()`: `fastidious` is turned off when `differences != 1`. `boundary`, `ceiling` and `bloom-bits`
  are dropped unless fastidious is on. The pairwise-alignment options (`match-reward`, etc.) are dropped when
  `differences == 1` (lines 109-135).
- `resolveVsearchParams()` checks that `0 < threshold <= 1` (lines 137-147). `resolveDada2Params()` checks `pool`
  and `chimera_method` (lines 149-164).
- DADA2 only: `trunc_len_forward/_reverse` become fastp's `max_len1/max_len2`. Unless `length_required` is set,
  it becomes the smaller of the two, so shorter reads are dropped (lines 335-348).
- `resolveCrestParams()` / `resolveRdpParams()` decide where the reference database comes from: built-in, already
  on disk, **downloaded**, or **built/trained** (see [4.4](#44-reference-databases-download-and-training)).
- `checkNcbiParams()` lowers `max_parallel` to the NCBI rate limit and logs a warning (lines 64-70).

### 3.2 Step by step

| # | Process (module) | Container | Input → output | Key parameters |
|---|---|---|---|---|
| 0 | `findReadPairs()` (`utils.nf`) | – (runs in Nextflow) | `raw_reads/` → channel of `[sample, R1, R2]` | file naming rules, see [5.1](#51-input) |
| 1 | `CUTADAPT` (`cutadapt.nf`), **ITS only** | `quay.io/biocontainers/cutadapt:5.2--py312hfabe715_2` | raw pair → `<s>_1/_2.trimmed.fastq.gz` + `cutadapt/<s>.cutadapt.json` | `-g FWD -a rc(REV) -G REV -A rc(FWD) -n 2`, plus any other `cutadapt.*` option |
| 2 | `FASTP` (`fastp.nf`) | `quay.io/biocontainers/fastp:1.0.1--heae3180_0` | pair → `fastp/qc/<s>.html/.json` and **either** `fastp/merged/<s>.fastq.gz` (`--merge`) **or**, for DADA2, `fastp/filtered/<s>_1/_2.fastq.gz` | all `fastp.*` keys; `--thread threads` |
| 3 | `VSEARCH_DEREP` (`vsearch.nf`) | `quay.io/biocontainers/vsearch:2.30.4--hd6d6fdc_0` | merged reads → `derep_samples/<s>.fasta` (`;size=N`) | `--fastx_uniques --sizeout` |
| 4 | `LINEARIZE` (`hash.nf`) | `hariszaf/pema-nf:0.3.0` | → `linearized/<s>.fa` (one line per sequence) | awk |
| 5 | `HASH_DEREP_FASTA` (`hash.nf`, `hash_fasta.py`) | pema-nf | → `hashing/<s>.hash`, headers `>SHA1(sequence)_abundance` | – |
| 5b | `HASH_MAP` (`hash.nf`) | pema-nf | `.hash` joined with `.fa` by sample name → `hashing/<s>.tsv` (hash, read id, sequence) | side output only: nothing downstream reads it |
| 6 | `CONCATENATE_FASTA` (`hash.nf`) | pema-nf | all `.hash` (`.collect()`) → `hash_all_samples.fa`: unique amplicons, total abundance, sorted by decreasing abundance | – |
| 7 | `CONTINGENCY_TABLE` (`contingency.nf`, `contingency_table.sh`) | pema-nf | all `.hash` → `amplicon_contingency_table.tsv` (amplicon × sample + `total`) | – |
| 8 | **Clustering**: `SWARM` → `REMOVE_OLIGOS_SWARM` → `ASVS_CONTINGENCY_TABLE`, **or** the `VSEARCH_OTUS` sub-workflow, **or** `DADA2` (on the fastp-filtered pairs, replacing steps 3-7) | see [4.2](#42-clustering-swarm-vsearch-or-dada2) | → `*_contingency_hash.tsv` (`clusters_hash`) + `*_representatives.fa` (`representatives`) | `swarm.*`, `vsearch.*`, `dada2.*`, `min_oligotons` |
| 9 | **Taxonomy**: `CREST_TAXONOMY_ASSIGNMENT` → `BUILD_TAXONOMY_TABLE`, **or** `RDP_CLASSIFY` → `BUILD_RDP_TAXONOMY_TABLE` (each optionally preceded by a database download or training) | see [4.3](#43-classifiers-crest4-or-rdpclassifier) | representatives → assignments; + `clusters_hash` → `<crest|rdp>_assignment/tax_assigned_table.tsv` | `crest.*`, `rdp.*` |
| 10 | **NCBI Taxonomy** (optional): `UNIQUE_TAXA` → `NCBI_TAXONOMY_QUERY` (one task per taxon) → `MERGE_NCBI_TAXONOMIES` → `MERGE_NCBI_TAXONOMY_TABLE` | see [4.5](#45-ncbi-taxonomy-mapping-optional) | `tax_assigned_table.tsv` → `ncbi_taxonomy/tax_assigned_with_ncbi.tsv` | `ncbi_taxonomy.*` |

**How the steps are chained** (`pema.nf` lines 352-531):

```
paired_raw_reads = channel.fromList(findReadPairs(raw_reads))      // [sample, R1, R2], one item per sample
  └─ (ITS) CUTADAPT(...).trimmed_reads
FASTP(pairs, fastpParams, merge = clustering_algo != 'dada2')
  ├─ dada2:          qc.filtered_reads.toSortedList() → DADA2(forward list, reverse list, dada2_denoise.R, ...)
  └─ swarm/vsearch:  qc.merged_reads → VSEARCH_DEREP → LINEARIZE → HASH_DEREP_FASTA
                       hash_fasta.map{[baseName, f]}.join(linearized...) → HASH_MAP
                       hash_fasta.collect(sorted by name) → CONCATENATE_FASTA  → all_samples (hash_all_samples.fa)
                       hash_fasta.collect(sorted by name) → CONTINGENCY_TABLE  → amplicon_contingency_table.tsv
                       swarm:   SWARM(all_samples) → [REMOVE_OLIGOS_SWARM if min_oligotons > 0] → ASVS_CONTINGENCY_TABLE
                       vsearch: VSEARCH_OTUS(all_samples, contingency_table, threshold, vsearch.min_oligotons)
  ⇒ clusters_hash (ASV/OTU × sample table with a Seed hash column), representatives (FASTA named by hash)
crest: [PREPARE_CREST_TRAINING → TRAIN_CREST_DB | DOWNLOAD_CREST_DB] → CREST_TAXONOMY_ASSIGNMENT → BUILD_TAXONOMY_TABLE
rdp:   [PREPARE_RDP_TRAINING → TRAIN_RDP_DB | DOWNLOAD_RDP_DB]       → RDP_CLASSIFY → BUILD_RDP_TAXONOMY_TABLE
  ⇒ tax_assigned_table
ncbi (get_ncbi_taxonomy: true): UNIQUE_TAXA → .splitText() → NCBI_TAXONOMY_QUERY (maxForks max_parallel)
                                 → .collect() → MERGE_NCBI_TAXONOMIES → MERGE_NCBI_TAXONOMY_TABLE
```

The key idea that holds the pipeline together: **every distinct sequence is named by the SHA1 hash of its
sequence** (`scripts/hash_fasta.py`). The same amplicon therefore has the same name in every sample and every run.
Each clustering branch ends with a table that links every ASV/OTU to the hash of its representative (`Seed`
column), and the taxonomy tables are joined on that hash (`scripts/crest_tax_table.py`, `scripts/rdp_tax_table.py`).

## 4. Branches

### 4.1 Marker genes and cutadapt

`marker_gene` has only two effects in the code. It is validated, and **`ITS` turns on `CUTADAPT`** (`pema.nf`
lines 358-360). It does **not** choose a reference database, a clustering method or any parameter: the user sets
those in `crest`/`rdp`. For ITS, the primers are removed while the reads are still pairs, because variable-length
ITS amplicons can be shorter than the reads, which then run into the opposite primer. Read 1 loses the forward
primer at the 5' end and the reverse complement of the reverse primer at the 3' end. Read 2 loses the reverse primer
and the reverse complement of the forward primer. `-n 2` allows two removals per read (`modules/cutadapt.nf`). For
16S/18S/12S/COI, PEMA has no primer-removal step.

The usual databases per marker, from `README.md` and `sanity_check/run_sanity_check.sh`:

| Marker | crest4 database | RDPClassifier database |
|---|---|---|
| 16S, 18S | `silvamod138pr2` (built-in; SILVA 138 + PR2, ~4 GB) or `ssuome` | – (any RDP-trained folder) |
| 12S | `mitofish` (built-in) | `12S_v200` (PEMA, Zenodo, 30 MB) |
| COI | `midori253darn` (built-in, ~3 GB) | `midori_1`, `midori_2` (PEMA, Zenodo; ≥ 20 GB of memory) |
| ITS | `unite2025` (PEMA, Zenodo, 12 MB) | – |
| any | custom: built from a taxonomy + FASTA (`crest.train`) | custom: trained from a taxonomy + FASTA (`rdp.train`) |

### 4.2 Clustering: Swarm, VSEARCH or DADA2

| | Swarm (ASVs, default) | VSEARCH (OTUs) | DADA2 (ASVs) |
|---|---|---|---|
| Module | `swarm.nf`, `oligos.nf`, `contingency.nf` | `vsearch.nf` (sub-workflow `VSEARCH_OTUS`), `utils.nf` | `dada2.nf`, `scripts/dada2_denoise.R` |
| Container | `quay.io/biocontainers/swarm:3.1.6--h9948957_0` + pema-nf | vsearch 2.30.4 + pema-nf | `quay.io/biocontainers/bioconductor-dada2:1.38.0--r45ha27e39d_0` |
| Input | `hash_all_samples.fa` (abundance as `_N`) | `hash_all_samples.fa` + `amplicon_contingency_table.tsv` | fastp-**filtered, unmerged** pairs of all samples (steps 3-7 are skipped) |
| Method | `swarm --threads --statistics-file asvs.stats --seeds asvs_representatives_hash.fa [swarm.*] < input > asvs.swarms`: single-linkage growth by ≤ `d` differences, with optional fastidious grafting | as the [VSEARCH pipeline](https://github.com/torognes/vsearch/wiki/VSEARCH-pipeline): `VSEARCH_DEREP_ALL` (`--derep_fulllength --minuniquesize vsearch.min_oligotons`) → `VSEARCH_PRECLUSTER` (`--cluster_size --id threshold --strand both`) → `VSEARCH_CHIMERAS` (`--uchime_denovo`) → `VSEARCH_MAP_BACK_DEREP` and `_ALL` (`map_vsearch.py`: keep the amplicons of non-chimeric preclusters) → `VSEARCH_CLUSTER_OTUS` (`--cluster_size --id threshold`) → `OTUS_CONTINGENCY_TABLE` (`otu_contingency_table.py`) | `learnErrors` (F and R separately, `nbases`), `dada(pool=)`, `mergePairs(minOverlap, maxMismatch)`, `makeSequenceTable`, `removeBimeraDenovo(method=chimera_method)`; then a bash loop names the ASVs `ASV_1..n` and hashes each sequence with `sha1sum` |
| Oligotons | `REMOVE_OLIGOS_SWARM` (`remove_oligotons.py`): drop ASVs whose **total** abundance is < `min_oligotons` (skipped if 0) | amplicons with total abundance < `vsearch.min_oligotons` are dropped **before** clustering | ASVs with total < `min_oligotons` dropped in the R script |
| Tables | `ASVS_CONTINGENCY_TABLE` (`asv_contingency_table.sh`): sums the amplicon table per swarm → `asvs_contingency_hash.tsv`, `asvs_contingency_table.tsv`, `asvs_representatives.fa` | `otus_contingency_hash.tsv`, `otus_contingency_table.tsv`, `otus_representatives.fa`; OTUs named `OTU_1..n` by decreasing abundance | `asvs_*` as Swarm, + `dada2/dada2_seqtab.tsv`, `dada2_read_tracking.tsv`, `dada2_errors.pdf` |

### 4.3 Classifiers: crest4 or RDPClassifier

- **crest4** (`modules/crest.nf`, image `hariszaf/crest4:4.4.5`). `CREST_TAXONOMY_ASSIGNMENT` calls the crest4
  Python API (`Classify(fasta, search_algo, num_threads, search_db, min_score, score_drop, min_smlrty)`); the
  comment says this avoids a crest4 CLI bug with numbers and booleans. crest4 searches each representative
  against the database (BLAST or VSEARCH), keeps the hits within `score_drop` % of the best one, and assigns
  their lowest common ancestor. With `min_smlrty`, a rank needs a minimum identity. A custom database folder is
  mounted at `/crest4/.crest4` with `containerOptions -v <mount_crest_dbs>:/crest4/.crest4:rw`.
  `BUILD_TAXONOMY_TABLE` (`crest_tax_table.py`, pandas) left-joins `assignments.txt` (hash → lineage) onto
  `clusters_hash` by `Seed` and drops `Seed`.
- **RDPClassifier** (`modules/rdpclassifier.nf`, image `quay.io/biocontainers/rdp_classifier:2.13--hdfd78af_1`).
  `RDP_CLASSIFY` runs `rdp_classifier -Xmx<90 % of rdp.memory> classify -t <db>/rRNAClassifier.properties`.
  `BUILD_RDP_TAXONOMY_TABLE` (`rdp_tax_table.py`) skips the root triple and keeps ranks from the top down while
  the confidence is ≥ `rdp.confidence`. It also removes rank prefixes (`g__`), turns `_` into spaces and drops
  `undef_` placeholder ranks. A sequence with no rank kept is `Unassigned`.

Both write `<crest|rdp>_assignment/tax_assigned_table.tsv`, with the same columns: ASV/OTU id, one column per
sample, `Taxonomy`.

### 4.4 Reference databases: download and training

`resolveCrestParams()` and `resolveRdpParams()` (`pema.nf` lines 166-321) decide, before the workflow starts, which
of these applies. They also create the target folder.

| Case | crest4 (`crest` section) | RDPClassifier (`rdp` section) |
|---|---|---|
| Built-in | `ssuome`, `silvamod138pr2`, `mitofish`, `midori253darn`: crest4 downloads them itself (into `mount_crest_dbs` if set, so only once) | – |
| Already on disk | `mount_crest_dbs/<db>/<db>.names` exists | `<databases_dir>/<db>/rRNAClassifier.properties` exists, or `database` is a full path |
| Download from Zenodo | `DOWNLOAD_CREST_DB` for `unite2025`: `wget <download_url>/unite2025.tar.gz`, find the folder with the `.names` file, rename the files after the folder, name the tree root if needed; published to `mount_crest_dbs` | `DOWNLOAD_RDP_DB` for `12S_v200` (alias `12S_v2.0.0`), `midori_1`, `midori_2`; published to `databases_dir` |
| Build / train from files | `crest.train.taxonomy` + `sequences` → `PREPARE_CREST_TRAINING` (`crest_training_files.py`, pema-nf) → `TRAIN_CREST_DB` (`make_new_crest_db.py` writes `.tre/.map/.names`, then builds the BLAST or VSEARCH index; crest4 image) | `rdp.train.taxonomy` + `sequences` → `PREPARE_RDP_TRAINING` (`rdp_training_files.py`: checks ranks, missing taxonomies, duplicate names under different parents; `rename_duplicates`) → `TRAIN_RDP_DB` (`rdp_classifier train`, `train.memory`, writes `rRNAClassifier.properties`) |

A database that was downloaded or built is published to the databases folder, and later runs find and reuse it.

### 4.5 NCBI Taxonomy mapping (optional)

With `ncbi_taxonomy.get_ncbi_taxonomy: true` (`pema.nf` lines 507-531, `modules/ncbi.nf`):

1. `UNIQUE_TAXA` (pema-nf): takes the **last** `;`-separated name of each `Taxonomy` and drops `No hits` and
   `Unassigned` → `unique_taxa.tsv`.
2. `.splitText()` makes one channel item per taxon. `NCBI_TAXONOMY_QUERY` (`staphb/ncbi-datasets:18.36.0`,
   `maxForks max_parallel`) runs `datasets summary taxonomy taxon "<name>"`. A failure does not stop the run: the
   error goes to an `.err` file. If NCBI reports "more than one taxid", all candidates are fetched as JSON lines.
   Each task then sleeps `sleep` seconds.
3. `MERGE_NCBI_TAXONOMIES` (pema-nf) → `taxonomies.json` (report per query), `not_found.tsv`,
   `ambiguous_candidates.tsv`.
4. `MERGE_NCBI_TAXONOMY_TABLE` (`ncbi_taxonomy_table.py`) → `tax_assigned_with_ncbi.tsv`, which adds
   `last_taxon`, `ncbi_taxonomy`, `ncbi_taxonomy_ids` and `ncbi_taxid`. An ambiguous name gets the candidate
   whose lineage is most similar to the classifier's lineage (`taxonomy_similarity()`: the number of shared
   names, plus 2 for each classifier name that shares a prefix of at least 5 characters with a candidate name).

The API key comes from `ncbi_taxonomy.ncbi_api_key` or the `NCBI_API_KEY` environment variable.

## 5. Inputs and outputs

### 5.1 Input

`raw_reads` is one folder of paired-end `.fastq`, `.fq`, `.fastq.gz` or `.fq.gz` files. `findReadPairs()`
(`modules/utils.nf` lines 44-125) takes the **last** `1`/`2` or `R1`/`R2` marker between `_`, `.` or `-`
separators as the mate. The part before it is the sample name, and the two mates must be otherwise identical.
Examples: `S1_1.fastq.gz` → `S1`; `S1_S1_L001_R1_001.fastq.gz` → `S1_S1_L001`. All problems are reported together
before anything runs: no fastq, no marker, no mate, two files for the same mate, the same sample name twice, or
whitespace in a name. Lanes (`_L001`, `_L002`) become separate samples.

### 5.2 Output folder

Everything is published (copied) under `outdir` (`output_descr.md`):

```
<outdir>/
├── cutadapt/            <s>.cutadapt.json                                   (ITS)
├── fastp/qc/            <s>.html, <s>.json
├── fastp/merged/        <s>.fastq.gz                                        (Swarm, VSEARCH)
├── fastp/filtered/      <s>_1.fastq.gz, <s>_2.fastq.gz                      (DADA2)
├── derep_samples/ linearized/ hashing/                                       (Swarm, VSEARCH)
├── hash_all_samples.fa, amplicon_contingency_table.tsv                       (Swarm, VSEARCH)
├── swarm/  oligos/                                                           (Swarm)
├── vsearch/             all_samples.fasta, derep.*, preclustered.*, nonchimeras*.fasta, otus.*   (VSEARCH)
├── dada2/               dada2_seqtab.tsv, dada2_read_tracking.tsv, dada2_errors.pdf               (DADA2)
├── asvs_contingency_table.tsv, asvs_contingency_hash.tsv, asvs_representatives.fa  (Swarm, DADA2)
├── otus_contingency_table.tsv, otus_contingency_hash.tsv, otus_representatives.fa  (VSEARCH)
├── crest_assignment/    assignments.txt, search.hits, tax_assigned_table.tsv      (crest)
├── rdp_assignment/      rdp_assignments.txt, tax_assigned_table.tsv               (rdp)
└── ncbi_taxonomy/       taxonomies.json, not_found.tsv, ambiguous_candidates.tsv, tax_assigned_with_ncbi.tsv
```

Nextflow itself keeps every task's files in `work/` and its run history in `.nextflow/` and `.nextflow.log`, in the
folder it was started from. With `-profile reports` it also writes `pipeline_info/timeline.html`, `report.html` and
`trace.txt`.

### 5.3 Main result files

| File | Content |
|---|---|
| `<crest\|rdp>_assignment/tax_assigned_table.tsv` | **The main result.** One row per ASV/OTU: `ASV` (or `OTU`) id, read count per sample, `Taxonomy` (`;`-separated lineage; crest4 `No hits`, RDP `Unassigned`). |
| `ncbi_taxonomy/tax_assigned_with_ncbi.tsv` | The same, plus `last_taxon`, `ncbi_taxonomy`, `ncbi_taxonomy_ids`, `ncbi_taxid` (empty when not found). |
| `asvs_/otus_contingency_table.tsv` | ASV/OTU × sample counts, without taxonomy. |
| `asvs_/otus_contingency_hash.tsv` | The same with a `Seed` column (SHA1 of the representative), used for the join. |
| `asvs_/otus_representatives.fa` | Representative sequence of each ASV/OTU, named by its hash: the sequences that were classified. |
| `amplicon_contingency_table.tsv` | Every unique sequence (hash) × sample, plus `total`, by decreasing total. |
| `fastp/qc/*.html` | Per-sample read quality and filtering report. |
| `dada2/dada2_read_tracking.tsv` | Reads per sample after each DADA2 step (input, denoised F/R, merged, non-chimeric). |

## 6. Running it

```bash
# Nextflow >= 25.04 (tested with 26.04) and one container engine
nextflow run pema.nf --params-file my_analysis.yaml                       # Docker (default)
nextflow run pema.nf --params-file my_analysis.yaml -profile singularity   # or podman, apptainer
nextflow run pema.nf --params-file my_analysis.yaml -profile singularity,slurm -process.queue <partition>
nextflow run pema.nf --params-file my_analysis.yaml -profile docker,reports -resume
```

- `--params-file` (two dashes) is read by PEMA itself. Nextflow's own `-params-file` (one dash) is a different
  option (`README.md`, "Run").
- Every process names its container image, and Nextflow pulls the images on the first run (9 images, listed in
  `containers/README.md`). Nothing has to be installed apart from Nextflow (which needs Java) and a container
  engine. The scripts in `scripts/` live inside `hariszaf/pema-nf:0.3.0`, so changing a script means building a
  new image.
- `-resume` reruns only the steps whose inputs, code or parameters changed. Each process receives only its own
  YAML section, so changing the classifier reruns only the taxonomy steps. Run it from the same folder, and do not
  delete `work/`.
- Failed tasks with exit codes 104, 134, 137, 139 or 143 (killed, out of memory) are retried once
  (`nextflow.config`, `process.errorStrategy`).
- **Resources.** Multi-threaded processes declare `cpus params.threads`: cutadapt, fastp, Swarm, the VSEARCH
  preclustering and clustering, and DADA2. crest4 declares `crest.threads`. RDP sets `memory` from `rdp.memory`
  (default 8 GB) and training from `rdp.train.memory` (default 16 GB). `README.md` gives these figures: the crest4
  SILVA database is ~4 GB and MIDORI ~3 GB to download; RDP with `midori_1/2` needs ≥ 20 GB of memory; training
  MIDORI needed > 50 GB; the sanity dataset is ~280 MB; the 16S DADA2 sanity test is the slowest (~15-20 min).
  No other `memory` or `time` directives are set, so the other processes use the executor's defaults.
- **Single modules.** `nextflow run modules/{fastp,swarm,crest}.nf --params-file tests/configs/<x>.yaml -c nextflow.config`
  (the `-c` is needed so containers are enabled, `README.md`).
- **Sanity check.** `sanity_check/run_sanity_check.sh [--ncbi] [--profile P] [--resume] [test ...]`, with the tests
  `16S 18S 12S COI ITS 16S-vsearch 18S-vsearch 16S-dada2 12S-rdp COI-rdp COI-rdp-custom COI-crest-custom`.
  `COI-rdp-custom` and `COI-crest-custom` need no external database.

## 7. Strengths, limitations and known issues

**Strengths**

- Each step runs in its own pinned container (fastp 1.0.1, VSEARCH 2.30.4, Swarm 3.1.6, cutadapt 5.2, crest4 4.4.5,
  RDPClassifier 2.13, DADA2 1.38.0, NCBI datasets 18.36.0), so results are reproducible and the pipeline is portable
  across Docker, Podman, Singularity, Apptainer and SLURM.
- Samples are processed in parallel, `-resume` reuses finished steps, and execution reports are available.
- SHA1 naming gives stable sequence ids across samples and runs. All clustering branches have the same output
  format, so the classifiers can be swapped.
- Three clustering methods, two classifiers, and database download or training are all automatic, and every tool
  option can be set from one YAML file.
- Thorough checks up front: read-pair naming, primer syntax, parameter consistency, and database presence.
- The NCBI step respects the rate limits, never fails the run, and resolves ambiguous names from the lineage.
- Includes a sanity-check suite with offline tests (custom databases) and standalone module tests.

**Limitations**

- Primers are removed only for ITS. For the other markers they stay in the reads unless fastp options (e.g.
  `trim_front1`) or upstream tools remove them. `marker_gene` does not select a database.
- With Swarm and VSEARCH, only read pairs that fastp can **merge** are used; unmerged pairs are dropped. Amplicons
  longer than the two reads together are lost.
- `min_oligotons` means different things per method: whole ASVs after clustering (Swarm, DADA2), but single
  amplicons before clustering (VSEARCH, which has its own `vsearch.min_oligotons`).
- DADA2 runs as one task on all samples, with no per-sample parallelism and no amplicon table. Hashing its ASVs
  uses a bash loop that starts `sha1sum` once per ASV, which is slow for large ASV sets.
- NCBI mapping uses only the lowest name of each lineage, needs internet access and is rate-limited.
- Not in v3: phylogenetic placement (EPA-ng), phyloseq output, CROP clustering (`CHANGELOG.md`).

**Known issues seen in the code**

1. **The Swarm ASV table is not sorted.** `asv_contingency_table.sh` writes the rows with
   `for (seed in used_seeds)`, in gawk's hash order. `ASV_n` is the line number of the seed in the (filtered)
   `.swarms` file. The VSEARCH (`otu_contingency_table.py`) and DADA2 tables are sorted by decreasing abundance.
2. **Possible container-engine issue with custom crest4 databases.** `CREST_TAXONOMY_ASSIGNMENT` mounts
   `mount_crest_dbs` with `containerOptions "-v host:/crest4/.crest4:rw"`. That is Docker/Podman syntax;
   Singularity/Apptainer use `-B`. Not tested here.
3. **Dead or leftover code:** `GUNZIP` and `REMOVE_OLIGOS_VSEARCH` (with the `vsearch` mode of
   `remove_oligotons.py`) are never called. `phyloTaxTable.py` imports a missing `utilsForTables`.
   `makePhyloseqForCoiCase.sh` is unused. `HASH_MAP`'s output is not consumed. `crest_tax_table.py` ignores its
   `--clustering-algo` argument, and `BUILD_TAXONOMY_TABLE` passes `swarm` to it when DADA2 was used. The
   `asv_contingency_table.sh` header fix (`gsub(/\.derep\.fa/...)`) and the `createASVsContingencyTable.sh` usage
   comment refer to v2 file names.
4. `resolveSwarmParams()` logs a warning about nulling the alignment options on every run with `differences: 1`,
   which is the default.
5. Findings from running the port against PEMA's tools (VSEARCH soft-masked centroids in `otus_representatives.fa`,
   cutadapt `-n 2` over-trimming, a low fastp merge rate on PEMA's 16S test sample) are documented in this BAT's
   [VALIDATION.md, "Findings about PEMA itself"](VALIDATION.md#findings-about-pema-itself). They are not repeated
   here.

### Documentation vs code

Where these disagree, the code (`pema.nf`, `modules/`) is what runs:

| Documentation says | Code does |
|---|---|
| `README.md`: "With Swarm, fastp's `n_base_limit` is set to `0`" | also with DADA2 (`resolveFastpParams()`) |
| `README.md`: `threads` = "Threads for fastp, Swarm and crest4" | also cutadapt, the VSEARCH preclustering/clustering, and DADA2 (`cpus params.threads`) |
| `pema.yaml` ships `min_oligotons: 10`, `vsearch.threshold: 0.98`, `crest.search_algo: vsearch` | defaults when the key is missing: 5, 0.97, `blast` (`README.md`'s table gives the code defaults) |
| `pema.nf`'s and `crest.nf`'s error text: crest database "By default, `ssuome`" | `crest.database` is required: a missing value stops the run |
| `README.md` "Running the tests": GitHub Actions `.github/workflows/tests.yml` | `.github/workflows/` is empty in this copy |
| `modules/README.md`: tool sections `fastp`, `swarm`, `crest` are resolved in the workflow | so are `cutadapt`, `vsearch`, `dada2`, `rdp` |
| `pema.yaml` comment: setting a fastidious option with `d > 1` (or an alignment option with `d = 1`) makes "pema fail" | `resolveSwarmParams()` turns off or drops those options and carries on (with a warning for `fastidious` and the alignment options) |

## 8. Mapping to this repository's port

[`pema_edna.py`](pema_edna.py) runs the same steps, tools and parameters as PEMA, in one Python process and one image.
The design differences (orchestration, containers, NCBI via REST API, sequential samples, extensions) are in
[README.md, "What is the same as PEMA, what differs"](README.md). The port's validation, and what it found about
PEMA, is in [VALIDATION.md](VALIDATION.md). Its data-flow diagram is [`pema_edna.drawio`](pema_edna.drawio).

| PEMA (`src/BIO-PEMA`) | `pema_edna.py` |
|---|---|
| `loadYamlParams`, `valueOr`, `checkSupported`, `resolve{Fastp,Swarm,Vsearch,Dada2,Cutadapt}Params`, `checkNcbiParams` (`pema.nf`, `utils.nf`) | `build_config()`, `load_config_file()`, `apply_set()`, `value_or()`, `resolve_params()` |
| `resolveCrestParams`, `resolveRdpParams` | `resolve_crest()`, `resolve_rdp()` |
| `paramsToCliArgs` | `params_to_cli_args()` |
| `findReadPairs` | `find_read_pairs()` |
| `CUTADAPT` (+ `reverseComplement`) | `run_cutadapt()`, `reverse_complement()` |
| `FASTP` | `run_fastp()` |
| `VSEARCH_DEREP`, `LINEARIZE`, `HASH_DEREP_FASTA` (`hash_fasta.py`), `HASH_MAP`, `CONCATENATE_FASTA`, `CONTINGENCY_TABLE` (`contingency_table.sh`) | `dereplicate_and_hash()` |
| `SWARM`, `REMOVE_OLIGOS_SWARM` (`remove_oligotons.py`), `ASVS_CONTINGENCY_TABLE` (`asv_contingency_table.sh`) | `run_swarm()` |
| `VSEARCH_OTUS`: `VSEARCH_DEREP_ALL`, `VSEARCH_PRECLUSTER`, `VSEARCH_CHIMERAS`, `VSEARCH_CLUSTER_OTUS`, `OTUS_CONTINGENCY_TABLE` (`otu_contingency_table.py`) | `run_vsearch_otus()` |
| `VSEARCH_MAP_BACK` (`map_vsearch.py`) | `map_back()` |
| `DADA2` (`dada2_denoise.R` + the bash ASV tables) | `run_dada2()` (R script embedded as `DADA2_R`) |
| `DOWNLOAD_CREST_DB` | `download_crest_db()` |
| `PREPARE_CREST_TRAINING` (`crest_training_files.py`), `TRAIN_CREST_DB` (`make_new_crest_db.py` + index) | `prepare_crest_training()`, `make_new_crest_db()` (without ete3), index built in `run_crest()` |
| `CREST_TAXONOMY_ASSIGNMENT` | `run_crest()` (with `crest_env()`) |
| `BUILD_TAXONOMY_TABLE` (`crest_tax_table.py`), `BUILD_RDP_TAXONOMY_TABLE` (`rdp_tax_table.py`) | `build_tax_table()`, `rdp_taxonomy()` |
| `DOWNLOAD_RDP_DB`, `TRAIN_RDP_DB`, `RDP_CLASSIFY` | `run_rdp()` |
| `PREPARE_RDP_TRAINING` (`rdp_training_files.py`) | `prepare_rdp_training()` |
| `UNIQUE_TAXA`, `NCBI_TAXONOMY_QUERY`, `MERGE_NCBI_TAXONOMIES`, `MERGE_NCBI_TAXONOMY_TABLE` (`ncbi_taxonomy_table.py`) | `run_ncbi()`, `ncbi_lookup()`, `ncbi_get()`, `_classification()`, `_similarity()` |
| Nextflow `-resume`, `work/`, `pipeline_info/` | – (no resume); `run_summary.json` from `summarize()`, `parameters_used.json`, `pema_edna.log` |
| `GUNZIP`, `REMOVE_OLIGOS_VSEARCH`, `phyloTaxTable.py`, `makePhyloseqForCoiCase.sh` (unused in PEMA) | not ported |
