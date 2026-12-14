# BAT-eDNA_PEMA: eDNA metabarcoding and marine biodiversity analysis

## Overview

BAT-eDNA_PEMA turns environmental DNA (eDNA) sequencing data into biodiversity information. It has two parts, both
packed into one Docker image (`bmd-bat-edna-pema:1.0.0`):

- **`pema_edna.py`**: paired-end amplicon reads → ASV/OTU abundance table with a taxonomy for each ASV/OTU. It is
  a single-file Python re-implementation of the [PEMA](https://github.com/hariszaf/pema) Nextflow pipeline (v3.0.0),
  with the same steps, tools, parameters and output files.
- **`edna_biodiversity.py`**: ASV/OTU table → what lives in each sample, how diverse the samples are, which species
  were detected where (including EU-protected species), and Darwin Core occurrence records for OBIS/GBIF and species
  distribution models.

## Current status

- **Version 1.0.0, validated.** PEMA part (2026-12-02): 14/14 test runs and 182/182 checks passed across 5 markers,
  3 clustering methods and 2 classifiers. The result tables are byte-identical to the first validation run. Biodiversity
  part (2026-12-10): 36/36 unit tests, 9/9 runs and 188/188 independent checks passed, with no false positive
  against the ground truth of the mock communities.
- **Images:** `1.0.0` (3.32 GB) and `1.0.0-dada2` (5.37 GB, adds R + DADA2). The build fails if any tool is
  missing; this guard was added after a dependency pin silently removed crest4 (fixed 2026-12-02).
- **Integrated** with the other BATs: protected-species flags from BAT-LIST-Species_Habitats, SDM availability from
  BAT-SDM_MPAEU, and eDNA evidence in the BAT-Policy aggregator (use case C).

## Features

- Markers **16S, 18S, 12S, COI and ITS**; ASVs (Swarm, DADA2) or OTUs (VSEARCH); taxonomy with crest4 or RDPClassifier.
- Reference databases: built-in, downloaded (SILVA/PR2, MitoFish, MIDORI2, UNITE, PEMA's databases) or trained from
  your own files.
- Composition at every rank from domain to species; alpha and beta diversity; rarefaction; ordination (PCoA).
- Species detection with read, relative-abundance, confidence and identity thresholds.
- Offline: no network is needed after the databases are cached (NCBI Taxonomy mapping is optional).
- Built-in consistency checks between steps; exit codes 0 (ok), 1 (error), 2 (bad option), 3 (a check failed).

## User inputs

- **Reads:** a folder of paired-end FASTQ files (`<sample>_R1/_R2.fastq[.gz]`).
- **Parameters:** marker gene (required), clustering method, classifier, reference database, and optional primers
  and quality settings. Set them in a YAML/JSON file with PEMA's `pema.yaml` layout, as CLI options, or with `--set`.
- **For the biodiversity analysis (optional):**
  - sample metadata (coordinates, date, depth, site, habitat);
  - the EU protected marine species list;
  - the MPA Europe species list;
  - detection thresholds.

## Methods

1. **Primer removal** (cutadapt; on for ITS) → **quality control and pair merging** (fastp).
2. **Dereplication** (VSEARCH); every distinct sequence is named by its SHA1 hash, stable across samples and runs.
3. **Clustering:**
   - Swarm ASVs (d = 1, fastidious), or VSEARCH OTUs at 97 % with de-novo chimera removal, or DADA2 ASVs;
   - rare-variant (oligoton) removal.
4. **Taxonomy:** crest4 lowest-common-ancestor assignment, or the RDP naive Bayesian classifier (bootstrap
   confidence ≥ 0.8).
5. **Ecology:**
   - richness, Shannon, Simpson, Pielou evenness, Chao1 and Good's coverage;
   - Bray-Curtis and Jaccard dissimilarity with PCoA;
   - Hurlbert rarefaction curves;
   - presence/absence detection, matched offline to the protected and MPA Europe lists (WoRMS AphiaIDs).

## Outputs

- **`tax_assigned_table.tsv`:** reads per ASV/OTU and sample, with taxonomy. Also the ASV/OTU tables and
  representative sequences, and `run_summary.json` with the checks.
- **Biodiversity results:**
  - composition tables per rank, alpha/beta diversity and rarefaction tables;
  - detection tables, plus a list of the protected species detected;
  - `occurrences_dwc.csv` (Darwin Core), `dna_derived_data.csv` (GBIF/OBIS DNA-derived extension) and
    `sdm_presence_points.csv`;
  - PNG plots, `summary.json`/`summary.csv` and the logs.

## Planned future updates

- Test **publishing** the Darwin Core and DNA-derived files to OBIS/GBIF; so far only the format has been checked.
- Process **samples in parallel**; samples now run one after another, while each tool is multi-threaded.
- **Large surveys:** test hundreds of samples, which may need sparse matrices.
- **Untested options:** validate Swarm with d > 1, DADA2 pooling, and PEMA's large RDP MIDORI models (> 20 GB of memory).
- **Workflow deployment:** add an Argo/BMD workflow manifest and RO-Crate metadata.
- **More marine evidence:** support listing non-indigenous species (MSFD D2) and repeated surveys for trends.

## Policy relevance

- **MSFD (2008/56/EC):**
  - D1 biodiversity community indicators (richness, Shannon) per sample and site;
  - a standardised eDNA method for Art. 11 monitoring;
  - groundwork for D2 non-indigenous species detection.
- **Habitats and Birds Directives; OSPAR, HELCOM and Barcelona lists:** detections of protected species, as
  evidence for Art. 17 reporting and Natura 2000 site management.
- **EU Biodiversity Strategy 2030 and Nature Restoration Regulation:** baseline and follow-up biodiversity
  evidence for protected and restored areas.
- **Open data:** Darwin Core records with WoRMS identifiers, ready for OBIS and EMODnet Biology. eDNA detections can
  be checked against the modelled suitable habitat of BAT-SDM_MPAEU.
- **Caveats:** read counts are not abundances, and a missing detection does not mean the species is absent.
  Species-level resolution depends on the marker and the reference database.

Details: [README.md](README.md) · [VALIDATION.md](VALIDATION.md) · [REPORT.md](REPORT.md) ·
[BAT-Policy plan](../BAT-Policy/PLAN-BATs_for_policy.md)
