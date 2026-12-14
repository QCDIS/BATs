# BAT-eDNA_PEMA: eDNA metabarcoding and marine biodiversity analysis

## Overview

BAT-eDNA_PEMA turns environmental DNA (eDNA) sequencing data into biodiversity information that ecologists and
managers can use. It has two parts, packed together in one Docker image (`bmd-bat-edna-pema:1.0.0`). The first,
`pema_edna.py`, converts paired-end amplicon reads into an ASV/OTU abundance table with a taxonomy for each ASV/OTU.
It re-implements the [PEMA](https://github.com/hariszaf/pema) Nextflow pipeline (v3.0.0) as a single Python file
with the same steps, tools, parameters and output files. The second, `edna_biodiversity.py`, uses that table to
describe what lives in each sample, how diverse the samples are and which species were detected where, including
species protected under EU law. It also writes Darwin Core occurrence records for OBIS, GBIF and species
distribution modelling.

## Current status

Version 1.0.0 is complete and validated. The latest full validation of the PEMA part, on 2026-12-02, passed all
14 test runs and all 182 checks across five marker genes, three clustering methods and two classifiers. Its result
tables were byte-identical to the first validation run. The biodiversity part was validated on 2026-12-10, passing
36 of 36 unit tests, 9 of 9 analysis runs and 188 of 188 independent checks, with no false positive against the
known composition of the mock communities. The tool comes as a standard image (3.32 GB) and a variant with R and
DADA2 (5.37 GB). After a dependency pin silently removed crest4 from the image, the build now fails if any tool is
missing (fixed on 2026-12-02). The tool already exchanges data with BAT-LIST-Species_Habitats for protected-species
flags and with BAT-SDM_MPAEU for distribution-model availability. BAT-Policy uses its detections as monitoring
evidence.

## Features

The tool supports the 16S, 18S, 12S, COI and ITS markers, which cover bacteria, eukaryotes, fish, metazoans and
fungi. Sequences are resolved as exact variants (ASVs, with Swarm or DADA2) or clustered into OTUs (with VSEARCH), and
classified with crest4 or RDPClassifier. Reference databases can be the tools' built-in sets, downloaded collections
such as SILVA/PR2, MitoFish, MIDORI2 and UNITE, or databases trained from the user's own reference files. The
ecological analysis covers community composition from domain to species, alpha and beta diversity with optional
rarefaction and ordination, and species detection with adjustable thresholds. Once the databases are cached, the
tool works without network access; NCBI Taxonomy mapping is the only optional online step. Built-in checks confirm
that successive steps agree, and the exit code tells an automated workflow whether a run succeeded, failed, received
a bad option or finished with a failed check.

## User inputs

The main input is a folder of paired-end FASTQ files, in which the two files of each sample are recognised by their
names. The marker gene is the only required parameter. The clustering method, classifier, reference database,
primers and quality settings have defaults and can be changed in a YAML or JSON file with PEMA's `pema.yaml` layout,
with command-line options or with individual `--set` overrides. The biodiversity analysis needs only the output
folder of the first step. Users can add sample metadata (coordinates, date, depth, site and habitat) to place
detections on a map. The EU protected marine species list and the MPA Europe species list add protection status and
WoRMS identifiers, and detection thresholds make species calls stricter.

## Methods

Processing follows PEMA. Primers are removed with cutadapt (by default for ITS), and fastp checks read quality and
merges each read pair. VSEARCH then dereplicates the sequences and names each distinct sequence by its SHA1 hash, so
a sequence has the same name in every sample and run. The sequences are clustered into Swarm ASVs, VSEARCH OTUs at 97 %
identity with de-novo chimera removal, or DADA2 ASVs, and rare variants are removed. Each ASV/OTU is then classified,
either by crest4, which assigns the lowest common ancestor of its best reference hits, or by the RDP naive Bayesian
classifier, which keeps ranks with at least 0.8 bootstrap confidence. The ecological analysis computes richness,
Shannon and Simpson diversity, Pielou evenness, the Chao1 estimator and Good's coverage for each sample. It compares
samples with Bray-Curtis and Jaccard dissimilarities shown in a PCoA, and draws Hurlbert rarefaction curves.
Detections are recorded as presence or absence and matched offline to the reference lists through WoRMS AphiaIDs.

## Outputs

The main result, `tax_assigned_table.tsv`, gives the reads of every ASV/OTU in every sample with its taxonomy. It
comes with the ASV/OTU tables, the representative sequences and a `run_summary.json` recording the consistency
checks. The biodiversity analysis adds composition tables for each rank, diversity and rarefaction tables, and
detection tables, including a list of the protected species found. Its occurrence files are Darwin Core records, the
GBIF/OBIS DNA-derived data extension and presence points for species distribution models. Plots, summaries in JSON
and CSV, and logs complete each run.

## Planned future updates

The next steps address the gaps recorded during validation. The occurrence files have so far been checked only for
format, so the first step is to publish them to OBIS and GBIF. Samples are currently processed one after another,
although each tool is multi-threaded, and running them in parallel would shorten large jobs. Surveys with hundreds
of samples have not yet been tested and may need sparse data structures. Some options remain to be validated: Swarm
with more than one difference, DADA2 pooling and PEMA's large RDP MIDORI models, which need more than 20 GB of
memory. An Argo/BMD workflow manifest with RO-Crate metadata would allow automated deployment. Support for reporting
non-indigenous species and for repeated surveys would widen the tool's use as marine monitoring evidence.

## Policy relevance

The tool supports the Marine Strategy Framework Directive (2008/56/EC) by providing community indicators for
Descriptor 1 (biodiversity), such as richness and Shannon diversity, for each sample and site. It also offers a
standardised eDNA method for the monitoring programmes of Article 11 and a basis for detecting non-indigenous species
under Descriptor 2. Its detections of species protected by the Habitats and Birds Directives or listed by OSPAR,
HELCOM and the Barcelona Convention can serve as evidence for Article 17 reporting and Natura 2000 site management.
The same evidence helps set baselines and follow up on protected and restored areas under the EU Biodiversity
Strategy 2030 and the Nature Restoration Regulation. Because the Darwin Core records carry WoRMS identifiers, they
can be published to OBIS and EMODnet Biology, and each detection can be checked against the suitable habitat modelled
by BAT-SDM_MPAEU. Three caveats apply: read counts reflect PCR and sequencing as much as biomass, so they are not
abundances. A missing detection does not prove a species is absent, and species-level resolution depends on the
marker and the reference database.

Details: [README.md](README.md) · [VALIDATION.md](VALIDATION.md) · [REPORT.md](REPORT.md) ·
[BAT-Policy plan](../BAT-Policy/PLAN-BATs_for_policy.md)
