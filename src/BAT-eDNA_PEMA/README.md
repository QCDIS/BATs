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

## Analysis methods

This BAT has two parts. `pema_edna.py` turns raw amplicon reads into an ASV/OTU table with a taxonomy (the
bioinformatics). `edna_biodiversity.py` turns that table into ecological results (the ecology). This section
summarises the methods both scripts use, as implemented in the source. The defaults are those of the code. Every
parameter is listed under [Parameters](#parameters) and in the
[`edna_biodiversity.py` parameter table](#biodiversity-analysis-of-the-results-edna_biodiversitypy).

### Part 1: from reads to an ASV/OTU table with taxonomy (`pema_edna.py`)

![Data flow of pema_edna.py](pema_edna.drawio-1.%20Run%20flow.png)

The diagram, with the function behind every step, is [pema_edna.drawio](pema_edna.drawio). Open it in draw.io /
diagrams.net; the PNG above is its export.

| Step | Method | Tool and default settings | Output |
|---|---|---|---|
| Input | Read pairs found by file name: `_1/_2`, `_R1/_R2`, ... marks read 1 and 2, and the text before it is the sample name (`find_read_pairs()`). All naming problems are reported together. | – | – |
| 1. Primer removal (optional) | The forward primer is removed from the 5' end of read 1, and the reverse primer from the 5' end of read 2. When the amplicon is shorter than the read, the reverse complement of the other primer is removed from the 3' end. IUPAC codes allowed; a second pass (`-n 2`) catches primers at both ends. | cutadapt; on for `marker_gene: ITS` (as PEMA) or with `cutadapt.enabled: true` | `cutadapt/` reports |
| 2. Quality control and merging | Adapter and quality trimming and filtering, then the two reads of a pair are merged into one amplicon sequence by their overlap. For Swarm and DADA2, reads with any `N` are discarded (`n_base_limit 0`, forced). For DADA2 the pairs are only filtered and truncated (`dada2.trunc_len_*`), not merged. | fastp; any `fastp.*` option, otherwise fastp's defaults | `fastp/qc/`, `fastp/merged/` (or `filtered/`) |
| 3. Dereplication and naming | Identical sequences of a sample are collapsed with their count. Every distinct sequence is then named by the **SHA1 hash** of its sequence, so the same sequence has the same name in every sample and every run. The amplicon × sample table is built. | VSEARCH `--fastx_uniques` | `hash_all_samples.fa`, `amplicon_contingency_table.tsv` |
| 4a. ASVs (default) | **Swarm** clustering: amplicons linked by ≤ `d` differences grow into a cluster around the most abundant sequence (its seed). Fastidious mode grafts small clusters onto large ones. **Oligotons** (ASVs with < `min_oligotons` reads in all samples together, mostly errors) are removed. | Swarm, `d` = 1, fastidious, boundary 2; `min_oligotons` 5 | `asvs_contingency_table.tsv`, `asvs_representatives.fa` |
| 4b. OTUs | Dereplicate all samples together, dropping amplicons seen < `vsearch.min_oligotons` times. Precluster at the identity threshold, remove chimeras de novo (UCHIME), map the non-chimeric preclusters back to their amplicons, then cluster at the threshold into OTUs (centroid = most abundant). | VSEARCH, `--id` 0.97, both strands | `otus_contingency_table.tsv`, `otus_representatives.fa` |
| 4c. ASVs (DADA2) | Error model learnt from the quality scores, denoising of each read direction into exact sequence variants, merging of the pairs, removal of bimeras (chimeras), and removal of ASVs with < `min_oligotons` reads. The ASVs are then named by SHA1 as above. | DADA2 (R, `:1.0.0-dada2` image); `nbases` 1e8, `pool` false, `min_overlap` 12, `max_mismatch` 0, chimera method `consensus` | `dada2/`, ASV files as 4a |
| 5a. Taxonomy (default) | **crest4**, lowest common ancestor (LCA): each ASV/OTU representative is searched against the reference. All hits scoring within `score_drop` % of the best hit are kept, and the ASV gets the deepest taxon they share. With `min_smlrty`, a rank is assigned only if the identity reaches that rank's threshold (e.g. species needs about 99 %). | crest4 + BLAST (or VSEARCH); database `silvamod138pr2`; `min_score` 155 (bit score; 0.75 identity with VSEARCH), `score_drop` 2 | `crest_assignment/tax_assigned_table.tsv` |
| 5b. Taxonomy | **RDPClassifier**, naive Bayesian classifier on 8-mer words. 100 bootstrap subsamples give a confidence per rank, and ranks are kept from the top down while their confidence is ≥ `rdp.confidence`. | RDPClassifier 2.13; built-in models (`16srrna`, ...) or PEMA/trained databases; confidence 0.8 | `rdp_assignment/tax_assigned_table.tsv` |
| 6. NCBI Taxonomy (optional) | The lowest taxon of each lineage is looked up in NCBI Taxonomy. When a name matches several taxa, the candidate whose lineage agrees best with the assignment is taken. | NCBI Datasets v2 API (internet) | `ncbi_taxonomy/` |
| Checks | Consistency between the files of different steps: reads per sample = amplicon table; ASV/OTU reads ≤ merged reads; the clustering total = the tool's own total; the taxonomy table = the ASV/OTU table, row by row. A failed check gives exit code 3. | – | `run_summary.json` |

### Part 2: from the ASV/OTU table to biodiversity results (`edna_biodiversity.py`)

![Data flow of edna_biodiversity.py](edna_biodiversity.drawio.png)

The diagram is [edna_biodiversity.drawio](edna_biodiversity.drawio) (draw.io source; the PNG above is its export).

| Step | Method | Default settings | Output |
|---|---|---|---|
| Ranks | Each ASV/OTU's taxonomy is split into domain, kingdom, phylum, class, order, family, genus and species. RDP results take RDP's own rank labels and bootstrap confidences (with the run's cut-off re-applied). crest4 lineages carry no rank labels, so their ranks are inferred:<br>- domain and kingdom by name<br>- species = a binomial in the last position<br>- phylum from a list of phyla or the suffixes -ota/-mycota/-phyta<br>- family by -idae/-aceae<br>- class and order between phylum and family<br>`--rank-labels` sets fixed ranks instead. crest4's best-hit identity and NCBI taxids are attached. | – | `asv_taxonomy_ranks.tsv` |
| Composition | Reads of each taxon per sample at every rank, and relative abundance (% of the sample's reads). Reads without a name at a rank count as `Unassigned` there. | – | `composition/` |
| Alpha diversity | Per sample:<br>- richness *S*<br>- Shannon *H* = −Σ *pᵢ* ln *pᵢ*<br>- Gini-Simpson 1 − Σ *pᵢ*² and inverse Simpson 1/Σ *pᵢ*²<br>- Pielou evenness *H*/ln *S*<br>- bias-corrected Chao1 *S* + *F₁*(*F₁* − 1)/(2(*F₂* + 1))<br>- Good's coverage 1 − *F₁*/*N*<br>*pᵢ* = share of reads; *F₁*, *F₂* = units with 1 or 2 reads. Unit: ASVs/OTUs, or the taxa of a rank (`--diversity-level`). | ASVs/OTUs | `diversity/alpha_diversity.tsv` |
| Rarefaction | Optional: every sample is subsampled without replacement to the same read depth (multivariate hypergeometric, fixed seed), so samples of different sequencing depth can be compared. Rarefaction curves are always computed: the expected richness at increasing depth (Hurlbert 1971). | off (`--rarefy N` or `min`); seed 42 | `rarefied_table.tsv`, `rarefaction_curves.tsv` |
| Beta diversity | Between every pair of samples: **Bray-Curtis** on proportions (composition, independent of depth) and **Jaccard** on presence/absence. **PCoA** (classical scaling, Gower 1966) of both matrices: % of variance per axis, with the size of any negative eigenvalues reported. | – | `beta_*.tsv`, `pcoa_*.tsv` |
| Species detection | An ASV/OTU counts for its species (or genus, `--detection-rank`) unless its RDP confidence is below `--min-confidence` or its crest4 identity below `--min-identity`. The ASVs/OTUs of a species are summed. A species is **detected** in a sample when its reads are ≥ `--min-reads` **and** ≥ `--min-relative-abundance` % of the sample's reads (unrarefied). Detection is presence/absence: read numbers are not abundances. | `min_reads` 2, other thresholds off | `detection/` |
| Reference lists (offline) | Detected names are matched by binomial (accepted, listed and GBIF names) to two lists:<br>- the EU protected marine species list: protection status (Habitats and Birds Directives, OSPAR, Barcelona, HELCOM)<br>- the MPA Europe species list: WoRMS AphiaID, and whether an SDM exists | only when given | `protected_species_detected.tsv` |
| Occurrence records | One Darwin Core record per detected species and sample (`basisOfRecord` MaterialSample, reads as `organismQuantity`), joined to the sample metadata (coordinates, date, depth, site, habitat). Also a GBIF/OBIS DNA-derived data extension (the ASV sequence, marker, primers, classifier, database) and presence points for SDMs. | – | `occurrence/` |
| Checks | Each rank sums to the sample totals; relative abundances sum to 100 %; distance matrices are symmetric and within 0–1; rarefied samples have equal depth; occurrences = detections; total reads = PEMA's `run_summary.json`. A failed check gives exit code 3. | – | `summary.json` |

How to read the results: read counts reflect PCR and sequencing as much as biomass, so compare **relative
abundances**, **detections** and **rarefied diversity** between samples rather than raw reads. A species name is only
as good as the reference database and the classifier: check the confidence or identity of each detection. Formulas
are cited under [References](#references); caveats are listed under [Caveats](#caveats).

## Build

```powershell
cd C:\DockerShare\BATs\src\BAT-eDNA_PEMA
docker build -t bmd-bat-edna-pema:1.0.0 .
# optional, with R + DADA2 for clustering_algo: dada2 (5.3 GB instead of 3.2 GB):
docker build -t bmd-bat-edna-pema:1.0.0-dada2 --build-arg WITH_DADA2=true .
```

The image (`mambaorg/micromamba` base, conda-forge + bioconda) contains Python 3.12 (PyYAML), fastp, VSEARCH,
Swarm, cutadapt, crest4 + BLAST+, RDPClassifier (+ Java), and for `edna_biodiversity.py` matplotlib-base and pytest
(own layer, +70 MB). Size: about 3.3 GB, of which BLAST+ ~0.6 GB,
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

## Biodiversity analysis of the results: `edna_biodiversity.py`

`edna_biodiversity.py` (same image, separate single-file tool, no network) turns a PEMA output folder into
ecological results: what is in each sample, how diverse the samples are and how they differ, which species were
detected where, and occurrence records that can feed species-distribution work (`../BAT-SDM_MPAEU`) or be published
to OBIS/GBIF.

```
<outdir of pema_edna.py>  (or any table: ID, sample columns, Taxonomy)
  -> taxonomy -> ranks domain ... species   RDP: its own rank labels + bootstrap confidence (rdp_assignments.txt);
                                            crest4/other: inferred from the lineage (see "Ranks" below), crest4
                                            best-hit identity (search.hits); NCBI taxids if pema_edna.py mapped them
  -> composition       reads and relative abundance per sample at each rank
  -> diversity         alpha: richness, Shannon, Simpson, inverse Simpson, Pielou, Chao1, Good's coverage
                       beta: Bray-Curtis (proportions), Jaccard (presence) + PCoA; rarefaction curves;
                       optional rarefaction to an even depth (--rarefy N|min) and diversity of a rank (--diversity-level)
  -> detection         species x sample presence/absence with min reads / min % of the sample / min RDP confidence /
                       min crest4 identity; per-species list
  -> occurrences       Darwin Core records joined to the sample metadata (coordinates, date, depth, site, habitat),
                       DNA-derived data extension, SDM presence points; WoRMS AphiaIDs, MPA Europe SDM availability and
                       EU protection status from the local lists of the sibling BATs (optional)
```

### Run

The image's entrypoint is `pema_edna.py`; select this tool with `--entrypoint edna_biodiversity.py`:

```powershell
docker run --rm --name bmd-bat-edna-pema -v ${PWD}:/data --entrypoint edna_biodiversity.py bmd-bat-edna-pema:1.0.0 `
    --input results --outdir results/biodiversity --metadata samples.csv
```

With the EU protected species list and the MPA Europe species list of the sibling BATs (mounted read-only):

```powershell
docker run --rm --name bmd-bat-edna-pema -v ${PWD}:/data `
    -v C:\DockerShare\BATs\src\BAT-LIST-Species_Habitats:/lists:ro -v C:\DockerShare\BATs\src\BAT-SDM_MPAEU\data:/sdm:ro `
    --entrypoint edna_biodiversity.py bmd-bat-edna-pema:1.0.0 `
    --input results --outdir results/biodiversity --metadata samples.csv `
    --protected-list /lists/eu_protected_marine_species.csv --species-list /sdm/species-details.csv --rarefy min
```

- Precedence: defaults < `--config` (YAML/JSON, keys as below) < environment variables `EDNA_BIO_<NAME>` < CLI
  options. Env-only runs work (`EDNA_BIO_INPUT=... EDNA_BIO_OUTDIR=...`, booleans `true/false/1/0/yes/no/on/off`).
- `--print-config` prints the resolved parameters and exits. Without Docker: `python edna_biodiversity.py ...`
  (Python >= 3.10, numpy; matplotlib for the plots, PyYAML for a YAML config).
- Exit codes: 0 = success, 1 = error (input/metadata/list problem: `ERROR` line on stderr and in
  `edna_biodiversity.log`), 2 = invalid option, 3 = finished but a consistency check in `summary.json` failed.

### Parameters

| Name | CLI flag | Env var | Type | Default | Description |
|---|---|---|---|---|---|
| input | `--input` | `EDNA_BIO_INPUT` | path | – (required) | PEMA outdir (uses `rdp_assignment/` or `crest_assignment/`, plus `parameters_used.json`, `run_summary.json`, `*_contingency_hash.tsv`, `*_representatives.fa`, `rdp_assignments.txt`/`search.hits`, `ncbi_taxonomy/` when present), an `*_assignment/` folder, or a table (ID, sample columns, `Taxonomy`) |
| outdir | `--outdir` | `EDNA_BIO_OUTDIR` | path | `biodiversity` | Output folder |
| classifier | `--classifier` | `EDNA_BIO_CLASSIFIER` | `auto`/`rdp`/`crest`/`generic` | `auto` | Which assignment when both exist (auto: the run's `classifier`); `generic` ignores RDP ranks |
| metadata | `--metadata` | `EDNA_BIO_METADATA` | path | – | Sample metadata CSV/TSV (see below) |
| protected_list | `--protected-list` | `EDNA_BIO_PROTECTED_LIST` | path | – | `../BAT-LIST-Species_Habitats/eu_protected_marine_species.csv`: flags protected species (HD, BD, OSPAR, Barcelona, HELCOM, ...) |
| species_list | `--species-list` | `EDNA_BIO_SPECIES_LIST` | path | – | `../BAT-SDM_MPAEU/data/species-details.csv` (`AphiaID`, `species`): WoRMS AphiaIDs and the `--taxonid` of the MPA Europe SDM |
| rank_labels | `--rank-labels` | `EDNA_BIO_RANK_LABELS` | comma list | – | Rank of each lineage level for fixed-rank databases, `-` to skip, e.g. `-,domain,phylum,class,order,family,genus,species`; overrides the inference |
| diversity_level | `--diversity-level` | `EDNA_BIO_DIVERSITY_LEVEL` | `asv` or a rank | `asv` | Unit of alpha/beta diversity; for a rank, reads not assigned at it are left out |
| rarefy | `--rarefy` | `EDNA_BIO_RAREFY` | int / `min` / none | none | Subsample every sample (without replacement) to this depth before diversity; samples with fewer reads are dropped |
| seed | `--seed` | `EDNA_BIO_SEED` | int | `42` | Random seed of the rarefaction |
| min_reads | `--min-reads` | `EDNA_BIO_MIN_READS` | int >= 1 | `2` | Detection: minimum reads of a species in a sample |
| min_relative_abundance | `--min-relative-abundance` | `EDNA_BIO_MIN_RELATIVE_ABUNDANCE` | % (0-100) | `0` | Detection: minimum reads as % of all reads of the sample |
| min_confidence | `--min-confidence` | `EDNA_BIO_MIN_CONFIDENCE` | 0-1 | `0` | Detection: minimum RDP bootstrap confidence at the detection rank (ASVs without one are not filtered; ranks below the run's `rdp.confidence` are never assigned) |
| min_identity | `--min-identity` | `EDNA_BIO_MIN_IDENTITY` | % (0-100) | `0` | Detection: minimum identity of the crest4 best hit |
| detection_rank | `--detection-rank` | `EDNA_BIO_DETECTION_RANK` | `species`/`genus` | `species` | Rank of the detections and occurrence records |
| group_column | `--group-column` | `EDNA_BIO_GROUP_COLUMN` | metadata column | `ecosystem`, else `site` | Colours/markers of the plots |
| plot_ranks | `--plot-ranks` | `EDNA_BIO_PLOT_RANKS` | comma list | `phylum,genus` | Ranks of the composition bar charts |
| top_taxa | `--top-taxa` | `EDNA_BIO_TOP_TAXA` | 1-8 | `8` | Taxa with their own colour in the bar charts (rest: "Other") |
| plots | `--plots` / `--no-plots` | `EDNA_BIO_PLOTS` | bool | `true` | Write the PNG plots |
| marker_gene | `--marker-gene` | `EDNA_BIO_MARKER_GENE` | string | from `parameters_used.json` | `target_gene` of the occurrences |
| dataset_name | `--dataset-name` | `EDNA_BIO_DATASET_NAME` | string | input folder name | `datasetName`, prefix of `occurrenceID` |
| – | `--config`, `-c` | `EDNA_BIO_CONFIG` | path | – | YAML/JSON file with any of the keys above |

**Sample metadata** (CSV, TSV or `;`-separated; column names case-insensitive): sample ID (`sample`, `sample_id`,
`materialSampleID`, `eventID`, ...), `latitude`/`decimalLatitude`, `longitude`/`decimalLongitude` (decimal degrees,
WGS84), `date`/`eventDate` (ISO 8601), `depth` (m; or `minimumDepthInMeters`/`maximumDepthInMeters`), `site`/
`station`/`locality`, `ecosystem`/`habitat`, `coordinateUncertaintyInMeters`; other columns are kept (usable as
`--group-column`). Samples missing from the metadata still get occurrence records, without coordinates (WARN).

**Ranks.** RDP (`rdp_assignments.txt`) gives rank labels and confidences; they are used when its lineage matches the
`Taxonomy` column. crest4 lineages (SILVA, PR2, MitoFish, MIDORI2, UNITE) carry no rank labels and mix ranks with
clades (`Amorphea`, `FCB group`), so ranks are inferred: domain and kingdom by name; species = a binomial last level
(not `sp.`/`uncultured`); genus = its first word, or the level after a family; phylum from a list of ~125 phyla or the
suffixes `-ota`/`-mycota`/`-phyta`; family by `-idae`/`-aceae`; class and order = the first and last level between
phylum and family (`-iformes`/`-ales` = order when there is only one). Checked on all 14 PEMA validation runs; for
other databases check `asv_taxonomy_ranks.tsv` (column `rank_method`) or give `--rank-labels`.

### Outputs (in `outdir`)

| File | Content |
|---|---|
| `asv_taxonomy_ranks.tsv` | Per ASV/OTU: reads, name and (RDP) confidence at each rank, crest4 best-hit identity, NCBI taxid, how the ranks were found |
| `composition/<rank>_counts.tsv`, `<rank>_relative_abundance.tsv` | Reads / % per sample of each taxon at domain ... species (+ `Unassigned`), with its lineage and number of ASVs |
| `composition/assigned_share_by_rank.tsv` | % of the reads of each sample assigned at each rank |
| `diversity/alpha_diversity.tsv` | Per sample: reads, richness, Chao1, Shannon (ln), Simpson (1-D), inverse Simpson, Pielou, singletons, doubletons, Good's coverage (+ the group column) |
| `diversity/beta_braycurtis.tsv`, `beta_jaccard.tsv`, `pcoa_*.tsv` | Distance matrices and PCoA coordinates (eigenvalue % in `summary.json`) |
| `diversity/rarefaction_curves.tsv`, `rarefied_table.tsv` | Expected richness vs reads (Hurlbert); the rarefied table (with `--rarefy`) |
| `detection/<rank>_reads.tsv`, `<rank>_presence_absence.tsv` | Reads and 0/1 detection of each species (genus) per sample |
| `detection/<rank>_detections.tsv` | Per detected taxon: lineage, ASVs, reads, samples, max %, mean confidence/identity, NCBI taxid, AphiaID, protection lists, MPA Europe taxonid |
| `detection/protected_species_detected.tsv` | Detected species on the EU protected lists (with `--protected-list`) |
| `occurrence/occurrences_dwc.csv` | Darwin Core occurrences, one per detected species and sample: `occurrenceID`, `eventID`, `materialSampleID`, `basisOfRecord` (MaterialSample), `occurrenceStatus`, `scientificName`, `scientificNameID` (WoRMS LSID), `taxonID` (NCBI), `taxonRank`, kingdom ... genus, `organismQuantity` (reads), `sampleSizeValue` (sample reads), `decimalLatitude`/`Longitude`, `geodeticDatum`, `eventDate`, depths, `locality`, `habitat`, `samplingProtocol`, `identificationRemarks`, ... |
| `occurrence/dna_derived_data.csv` | GBIF/OBIS DNA-derived data extension: `DNA_sequence` (most abundant ASV), `target_gene`, `otu_class_appr`, `otu_seq_comp_appr`, `otu_db`, primers, ASV ids |
| `occurrence/sdm_presence_points.csv` | Presence points with coordinates (name, AphiaID, MPA Europe taxonid, lon, lat, date, sample, reads) |
| `plots/composition_<rank>.png`, `alpha_diversity.png`, `pcoa_braycurtis.png`, `pcoa_jaccard.png`, `rarefaction_curves.png` | Quick-look plots |
| `summary.json` | Parameters, inputs, per-sample reads/alpha/top phyla/detections/metadata, assigned % per rank, beta matrices + PCoA %, detected taxa (AphiaID, protection, SDM taxonid), occurrence counts, warnings, consistency checks |
| `summary.csv` | One row per sample: reads, ASVs, alpha metrics, species detected, coordinates, date, site |
| `parameters_used.json`, `edna_biodiversity.log` | Resolved parameters; the log |

Linking to the other BATs: `summary.json` → `detection.mpaeu_sdm_taxonids` lists the detected species that have an MPA
Europe SDM; run `../BAT-SDM_MPAEU` with `--taxonid <id>` for each and overlay `sdm_presence_points.csv` on the
habitat-suitability map. `protected_species_detected.tsv` gives the protected species found and their lists.

### Caveats

- Read counts are relative, not abundances: compare samples with relative abundance or after `--rarefy`.
- PEMA removes ASVs with fewer than `min_oligotons` reads in all samples, so singletons are rare and Chao1 ≈
  observed richness (a WARN says so). Rarefaction draws one random subsample (`--seed`).
- A detection is a classifier result: check `mean_confidence`/`mean_best_hit_identity`, and use the thresholds. With
  an independently trained classifier, species names can be wrong where its reference lacks the true species
  (see the 12S RDP example in `VALIDATION.md`).
- Names are matched to the protected/species lists by binomial (first two words), including the listed names and
  synonyms of the protected list; no WoRMS lookup is made (offline).

### Tests

```powershell
docker run --rm --name bmd-bat-edna-pema --network none -v ${PWD}:/app -w /app --entrypoint python `
    bmd-bat-edna-pema:1.0.0 -m pytest -q -p no:cacheprovider tests/test_edna_biodiversity.py
& "C:\Program Files\Git\bin\bash.exe" ./run_biodiversity_validation.sh   # needs validation_runs/ of run_validation.sh
```

`run_biodiversity_validation.sh [--build] [--pema-runs DIR] [--pema-data DIR] [OUT_DIR]` runs the unit tests offline,
makes the synthetic survey (`tests/make_biodiversity_data.py` -> `data/biodiversity_synthetic/`), analyses it and
five real PEMA validation runs, checks five error cases and runs the independent checker
`tests/validate_biodiversity.py` -> `biodiversity_runs/biodiversity_report.md` (results: `VALIDATION.md`).
Plan, implementation and the steps carried out: `REPORT.md`.

### References

Methods implemented in `edna_biodiversity.py`:

| Used for | Reference |
|---|---|
| Shannon index (natural log) | Shannon, C.E. (1948). A mathematical theory of communication. *Bell System Technical Journal* 27: 379–423, 623–656. |
| Simpson index (reported as 1 − D and 1/D) | Simpson, E.H. (1949). Measurement of diversity. *Nature* 163: 688. |
| Pielou evenness (H / ln S) | Pielou, E.C. (1966). The measurement of diversity in different types of biological collections. *Journal of Theoretical Biology* 13: 131–144. |
| Chao1 richness estimator | Chao, A. (1984). Nonparametric estimation of the number of classes in a population. *Scandinavian Journal of Statistics* 11: 265–270. |
| Bias-corrected Chao1, S + F1(F1 − 1) / (2(F2 + 1)) | Chao, A. (2005). Species estimation and applications. In: *Encyclopedia of Statistical Sciences*, 2nd ed., vol. 12, pp. 7907–7916. Wiley. |
| Good's coverage, 1 − F1/N | Good, I.J. (1953). The population frequencies of species and the estimation of population parameters. *Biometrika* 40: 237–264. |
| Rarefaction curves (expected richness in a subsample) | Hurlbert, S.H. (1971). The nonconcept of species diversity: a critique and alternative parameters. *Ecology* 52: 577–586. |
| Bray-Curtis dissimilarity | Bray, J.R. & Curtis, J.T. (1957). An ordination of the upland forest communities of southern Wisconsin. *Ecological Monographs* 27: 325–349. |
| Jaccard dissimilarity | Jaccard, P. (1912). The distribution of the flora in the alpine zone. *New Phytologist* 11: 37–50. |
| PCoA (classical scaling of a distance matrix) | Gower, J.C. (1966). Some distance properties of latent root and vector methods used in multivariate analysis. *Biometrika* 53: 325–338. |
| All of the above, negative eigenvalues in PCoA | Legendre, P. & Legendre, L. (2012). *Numerical Ecology*, 3rd English ed. Elsevier, Amsterdam. |
| Caveat on rarefying (why it is optional here) | McMurdie, P.J. & Holmes, S. (2014). Waste not, want not: why rarefying microbiome data is inadmissible. *PLoS Computational Biology* 10: e1003531. |

Inputs, standards and data used:

| Used for | Reference |
|---|---|
| ASV/OTU tables (input) | Zafeiropoulos, H. et al. (2020). PEMA: a flexible Pipeline for Environmental DNA Metabarcoding Analysis of the 16S/18S ribosomal RNA, ITS, and COI marker genes. *GigaScience* 9(3): giaa022. |
| RDP ranks and bootstrap confidence | Wang, Q., Garrity, G.M., Tiedje, J.M. & Cole, J.R. (2007). Naïve Bayesian classifier for rapid assignment of rRNA sequences into the new bacterial taxonomy. *Applied and Environmental Microbiology* 73: 5261–5267. |
| crest4 lineages and best-hit identity | Lanzén, A. et al. (2012). CREST – Classification Resources for Environmental Sequence Tags. *PLoS ONE* 7: e49334. |
| Occurrence file format | Wieczorek, J. et al. (2012). Darwin Core: an evolving community-developed biodiversity data standard. *PLoS ONE* 7: e29715. Term list: <https://dwc.tdwg.org/terms/> |
| DNA-derived data extension, `organismQuantity` as reads | Finstad, A.G., Andersson, A.F., Bissett, A. et al. (2023). *Publishing DNA-derived data through biodiversity data platforms*, v1.3. GBIF Secretariat, Copenhagen (v1.0: Andersson et al. 2020). <https://doi.org/10.35035/doc-vf1a-nr22> |
| eDNA records in OBIS | OBIS manual, "DNA derived data": <https://manual.obis.org/dna_data.html> |
| `scientificNameID` (WoRMS LSIDs) | WoRMS Editorial Board. *World Register of Marine Species*. <https://www.marinespecies.org>, doi:10.14284/170 (AphiaIDs taken offline from the two lists below). |
| Protection status | `../BAT-LIST-Species_Habitats` (`eu_protected_marine_species.csv`; sources listed in its `README.md`). |
| MPA Europe SDM availability (`mpaeu_taxonid`) | `../BAT-SDM_MPAEU` (`data/species-details.csv`; data source and licence in its `README.md`). |
| Numerical and plotting libraries | Harris, C.R. et al. (2020). Array programming with NumPy. *Nature* 585: 357–362. Hunter, J.D. (2007). Matplotlib: a 2D graphics environment. *Computing in Science & Engineering* 9: 90–95. |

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
| `edna_biodiversity.py` | composition, diversity, detections and occurrences from the results (single file; numpy, matplotlib) |
| `pema_edna.drawio` (+ `-1. Run flow.png`, `-3. Overview (report).png`), `edna_biodiversity.drawio` (+ `.drawio.png`) | data-flow diagrams of the two scripts (draw.io source and PNG exports; `pema_edna.drawio` also has a simplified overview tab for reports; the earlier version of that tab is kept as `3. Overview (report)-Original`) |
| [`DOCS-PEMA.md`](DOCS-PEMA.md), [`DOCS-PEMA.drawio`](DOCS-PEMA.drawio) (+ `.drawio.png`) | reference to the original PEMA v3.0.0 Nextflow pipeline (`../BIO-PEMA`) and its workflow diagram, with a mapping to `pema_edna.py` |
| `run_biodiversity_validation.sh` | its in-Docker validation -> `biodiversity_runs/` |
| `REPORT.md` | its task, plan, implementation and the steps carried out |
| `tests/test_edna_biodiversity.py` | its unit and end-to-end tests (pytest, offline) |
| `tests/make_biodiversity_data.py` | synthetic North Sea survey + metadata + list extracts -> `data/biodiversity_synthetic/` |
| `tests/validate_biodiversity.py` | independent checks of its outputs -> `biodiversity_report.md` |
| `VALIDATION.md` | validation results |

PEMA: Zafeiropoulos et al. (2020), GigaScience 9(3), giaa022. The helper scripts ported into `pema_edna.py`
(including `make_new_crest_db.py` by L. Sinclair, rewritten without ete3) come from the PEMA repository.
