# Validation of pema_edna.py / bmd-bat-edna-pema:1.0.0

Date: 2026-11-30. Host: Windows 11, Docker Desktop 28.5.1 (Linux containers, 14 CPUs, 15 GB RAM).
Everything ran **inside Docker**, in containers named `bmd-bat-edna-pema`, with the images
`bmd-bat-edna-pema:1.0.0` (3.22 GB) and `bmd-bat-edna-pema:1.0.0-dada2` (5.28 GB).

**Result: 14/14 pipeline runs exit 0, 5/5 error cases rejected with a clear message, 182/182 checks passed**
(`validation_runs/validation_report.md`: "ALL CHECKS PASSED").

Reproduce (Git Bash on Windows, or Linux):

```bash
./run_validation.sh                 # build both images + datasets + 14 runs + error cases + checks
./run_validation.sh --skip-build    # reuse the images (~15 min once the databases are in data/dbs/)
```

Everything is written to `validation_runs/`: `<run>/` (all PEMA outputs), `<run>.log`, `build.log`,
`validate.log`, `validation_report.md` (every check, per taxon) and `commands_and_results.txt` (the console record).

## Reruns

| Folder | Date | Runs | Error cases | Checks |
|---|---|---|---|---|
| `validation_runs/` | 2026-11-30 | 14/14 exit 0 | 5/5 | 182/182 passed |
| `validation_runs_rerun_20261130-1151/` (`./run_validation.sh validation_runs_rerun_20261130-1151`) | 2026-11-30 | 14/14 exit 0 | 5/5 | 182/182 passed |
| `validation_runs_rerun_20261130-1631/` | 2026-11-30 | 14/14 exit 0 | 5/5 | 182/182 passed |
| `validation_runs_rerun_20261202-0935/` (after the crest4 image fix) | 2026-12-02 | 14/14 exit 0 | 5/5 | 182/182 passed |

Reproducibility between the two runs: 37 of the 38 result tables (`hash_all_samples.fa`, ASV/OTU tables,
`tax_assigned_table.tsv` of every run, DADA2 included) are byte-identical. The one difference is in
`markers_12S_swarm_rdp`: RDPClassifier's confidence comes from 100 random bootstrap subsamples, so a rank close to the
0.8 cut-off can flip between runs (*Pentaceros japonicus*: genus in the first run, species in the rerun).
In the rerun, `16S_vsearch_crest` took 7,862 s instead of 111 s: the database and its index were not rebuilt (same
`silvamod138pr2.udb`); the time went into crest4's VSEARCH search against the 3.3 GB index read from the Windows bind
mount, most likely disk/memory contention on the host. The results were identical.
In `validation_runs_rerun_20261130-1631`, DADA2's R step in `16S_dada2_rdp` took 11,417 s instead of ~320 s, again with
identical results (602 ASVs, 32,101 reads), most likely the same host contention.

**2026-12-02, crest4 missing from the image.** Adding `matplotlib-base` and `pytest=8.4` for edna_biodiversity.py in a
second `micromamba install` layer made micromamba uninstall crest4 (crest4 4.4.6 requires `pytest >= 9.0.2`), so the
`1.0.0` image rebuilt on 2026-12-01 failed every CREST run (`No module named 'crest4'`; the 7 `*_crest` runs exit 1).
The Dockerfile no longer pins pytest (9.2.0 now) and fails the build if crest4, any tool, or DADA2 (dada2 image) is
missing. After rebuilding both images (`1.0.0` 3.32 GB, `1.0.0-dada2` 5.37 GB) `validation_runs_rerun_20261202-0935`
passes 182/182, and its 63 result tables (`hash_all_samples.fa`, ASV/OTU tables and representatives,
`tax_assigned_table.tsv` of every run) are byte-identical to `validation_runs/`. `tests/test_edna_biodiversity.py` in
the rebuilt image: 35 passed, 1 skipped.

## Tool versions in the image

fastp 1.0.1, VSEARCH 2.30.4, Swarm 3.1.6, cutadapt 5.2 (as PEMA's containers); crest4 4.4.6 (PEMA: 4.4.5) with
BLAST+ 2.17.0; RDPClassifier 2.13 (OpenJDK 27); Python 3.12; DADA2 image: bioconductor-dada2 from bioconda.

## Test data (`data/`)

Built inside the container by `tests/make_test_data.py` (deterministic, kept between runs). The PEMA repository
(`../BIO-PEMA`) is mounted read-only and not modified.

| Dataset | Content | Truth |
|---|---|---|
| `16S_real/` | PEMA's `tests/data/fastp/14free14_*` (real 16S V3-V4, 2 x 300 bp, 130,200 pairs), split into S1/S2 (odd/even pairs, 65,100 each) | PEMA's own `hash_all_samples.fa` (`tests/data/swarm/all_samples.fa`) |
| `COI_mock/` | 12 species from PEMA's `sanity_check` COI reference files, 300 bp + LCO1490/HCO2198 primers | `truth.tsv` |
| `markers/16S/` | **16S rRNA, Bacteria**: V4, 515F-Y/806R, 12 genera drawn from SILVA (crest4 `silvamod138pr2`), 253-257 bp | `truth.tsv` |
| `markers/18S/` | **18S rRNA, Metazoa**: V4, TAReuk454FWD1/TAReukREV3, 12 genera from SILVA/PR2, 361-405 bp | `truth.tsv` |
| `markers/ITS/` | **ITS, Fungi**: ITS1, ITS1F/ITS2, 12 genera from UNITE (`unite2025`), 166-308 bp: most shorter than the reads, which run into the opposite primer | `truth.tsv` |
| `markers/12S/` | **12S rRNA, fish**: MiFish-U, 12 genera from MitoFish, 168-175 bp, reads run into the primers | `truth.tsv` |
| `markers/COI/` | **COI, Metazoa**: Leray mlCOIintF/jgHCO2198, 12 genera from MIDORI2 (`midori253darn`), 310-313 bp | `truth.tsv` |
| `dbs/` | reference databases downloaded on first use: crest4 `silvamod138pr2`, `mitofish`, `midori253darn` (crest4's servers), `unite2025` and RDP `12S_v200` (PEMA's Zenodo record), with their search indexes | – |

Marker mocks: in-silico PCR on the real reference database of the marker (primer sites matched with IUPAC codes, SILVA
RNA converted to DNA); taxa with a species-level name whose amplicon no other species shares, one per genus; a
different variant of the degenerate primers on each read; 2 x 250 bp reads (adapter after the insert),
0.3 % substitution errors; two samples A/B with different abundances (0-3000 read pairs per taxon, ~10,000 per sample).

## Runs and results

| Run | Steps | Time | ASVs/OTUs | Key result |
|---|---|---|---|---|
| `16S_swarm_rdp` | fastp (PEMA's test parameters) -> derep/SHA1 -> Swarm -> RDP 16S -> NCBI | 196 s | 269 | 99.94 % of the amplicons have the same SHA1 name in PEMA's own `hash_all_samples.fa`; 100 % of the reads Bacteria; 248 ASVs with an NCBI taxid |
| `16S_vsearch_crest` | fastp -> VSEARCH OTUs -> crest4 `silvamod138pr2` | 111 s | 251 | 96.3 % of the reads Bacteria/Archaea or chloroplast 16S |
| `16S_dada2_rdp` (DADA2 image) | fastp filter/truncate -> DADA2 -> RDP 16S | 323 s | 602 | read tracking per step (e.g. S1: 64,184 -> 27,033 merged -> 16,576 non-chimeric), error plots |
| `COI_mock_swarm_crest` | cutadapt -> fastp -> Swarm -> crest4 BLAST, database **built** from `sanity_check/custom_crest` | 9 s | 12 | 12/12 species, exact amplicons, counts within 6.7 % |
| `COI_mock_vsearch_rdp` | cutadapt -> fastp -> VSEARCH OTUs -> RDP **trained** from `sanity_check/custom_rdp` | 8 s | 12 | 12/12 species, composition within 2.34 points |

### Marker genes (12-taxon mocks, ground truth)

| Marker / run | Exact true amplicon recovered | Composition vs truth (max diff.) | Reads in spurious clusters | Per-taxon counts (max dev.) | Taxonomy vs truth | Resolution genus / species |
|---|---|---|---|---|---|---|
| **16S Bacteria** – Swarm + crest4 `silvamod138pr2` | 12/12 | 0.08 points | 0 | 6.7 % | 12/12 consistent, 0 conflicts | 6/12 / 2/12 |
| **16S Bacteria** – VSEARCH + RDP 16S (independent) | 12/12 | 2.11 points | 0 | – (VSEARCH) | 11/12 consistent | 10/12 / 0/12 |
| **18S Metazoa** – Swarm + crest4 `silvamod138pr2` | 12/12 | 0.26 points | 0 | 18.3 % (49 of 60 reads, within 3 SD) | 12/12 consistent, 0 conflicts | 6/12 / 4/12 |
| **ITS Fungi** – Swarm + crest4 `unite2025` (BLAST) | 12/12 | 0.22 points | 0 | 5.0 % | 12/12 consistent, 0 conflicts | 12/12 / 11/12 |
| **ITS Fungi** – VSEARCH + RDP `fungalits_unite` (independent) | 12/12 | 3.35 points | 0 | – (VSEARCH) | 11/12 consistent | 0/12 / 0/12 |
| **12S fish** – Swarm + crest4 `mitofish` (BLAST) | 12/12 | 0.05 points | 0 | 2.0 % | 12/12 consistent, 0 conflicts | 12/12 / 9/12 |
| **12S fish** – Swarm + RDP `12S_v200` (independent) | 12/12 | 0.05 points | 0 | 2.0 % | 11/12 consistent | 7/12 / 4/12 |
| **COI Metazoa** – Swarm + crest4 `midori253darn` | 12/12 | 0.18 points | 0 | 6.7 % | 12/12 consistent, 0 conflicts | 11/12 / 9/12 |

What the checks mean:

- **Exact true amplicon recovered**: for each taxon there is one ASV/OTU whose representative sequence is
  exactly the simulated amplicon without primers. This covers primer removal with degenerate primers and reads
  running into the opposite primer (ITS, 12S), fastp merging, dereplication/hashing and clustering.
- **Composition**: the relative abundance of each taxon in each sample, against the truth; for Swarm also the
  absolute read counts (within 15 %, or 3 binomial SD for the rare taxa). VSEARCH keeps ~60-70 % of the reads by
  design (singleton amplicons are removed before clustering, as in PEMA), so only its composition is checked.
- **Taxonomy vs truth**: the deepest assigned rank must be in the true lineage. Names are compared without
  numbering/suffixes (`Bacillaceae 2` vs `Bacillaceae6`, UNITE `|SH...`). crest4 with the database the mock was
  drawn from must have **no** conflict; an independently trained RDP model must agree for at least 75 % of the taxa.
- **Resolution** is reported, not checked. crest4's lowest-common-ancestor assignment stops above genus when other
  genera have near-identical sequences within `score_drop` (frequent for the short 16S V4 and 18S V4 regions in
  SILVA): this is crest4's design. With MitoFish, UNITE and MIDORI2 it reaches the genus for 11-12/12.

Disagreements of the independent classifiers (taxa missing from their older training sets, not pipeline errors):
RDP 16S: *Soonwooa buanensis* -> *Chryseobacterium* (same family, Weeksellaceae; *Soonwooa* is not in RDP's set).
RDP `fungalits_unite` (UNITE 2014): *Amniculicola parva* -> *Anguillospora longissima* (same order, Pleosporales),
and at confidence 0.8 the short ITS1 amplicons mostly stop at class/order. RDP `12S_v200`: *Crenicichla
lacustris* (Cichliformes) -> *Piaractus* (Characiformes).

### Error handling (exit codes and messages)

| Case | Exit | Message |
|---|---|---|
| reads folder missing | 1 | `ERROR raw_reads: '/data/missing' is not a directory.` |
| unsupported marker `28S` | 2 | `argument --marker-gene: invalid choice: '28S' (choose from 16S, 18S, 12S, COI, ITS)` |
| ITS without primers | 1 | `ERROR Primer removal is on (marker_gene ITS or cutadapt.enabled): please set cutadapt.forward_primer.` |
| custom crest4 database without `mount_crest_dbs` | 1 | `ERROR Since you are using a custom CREST database, set crest.mount_crest_dbs ...` |
| `dada2` in the image without R | 1 | `ERROR clustering_algo dada2 needs R and DADA2: use the image built with --build-arg WITH_DADA2=true ...` (before any processing) |

## Downloads tested

crest4's own downloads (`silvamod138pr2`, `mitofish`, `midori253darn`) and the code ported from PEMA that downloads
its Zenodo databases: crest4 `unite2025` (renaming the files after the folder) and RDP `12S_v200`. Training/building
of custom databases: crest4 (from `sanity_check/custom_crest`) and RDP (from `sanity_check/custom_rdp`).

## Findings about PEMA itself

1. **VSEARCH soft-masking.** `vsearch --cluster_size` writes centroids with low-complexity regions in lowercase.
   PEMA copies them as they are into `otus_representatives.fa`, so a representative is not the sequence its `Seed`
   (SHA1) names. pema_edna.py upper-cases them (classification unaffected).
2. **cutadapt `-n 2` over-trimming.** With PEMA's cutadapt command (`-g` 5' primer, `-n 2`, minimum overlap 3), a
   second pass trims the first bases of an amplicon that match the end of the forward primer. The test configs set
   `cutadapt.overlap: 10` (passed to cutadapt); the default stays as in PEMA.
3. **fastp merge rate of PEMA's 16S test sample** is low (~23 % of the pairs with PEMA's test parameters; DADA2's
   merging gets ~42 %): the tool and parameters are PEMA's.
4. Some UNITE reference sequences start with the end of the ITS1F primer (e.g. `GAGGAAGTAA`); cutadapt removes it
   with the primer, so the ASV is 10 bp shorter than the reference (the test truth accounts for it).

## Limitations

- The marker mocks are drawn from the same databases crest4 uses, so crest4 has the true sequence; resolution
  therefore shows crest4's LCA behaviour on perfect matches. The independent RDP models give the non-circular check.
- Simulated reads have uniform quality and substitution errors only (no indels, chimeras or PCR bias); the real
  16S data covers real error profiles but has no ground truth beyond PEMA's own amplicon file.
- Not run: PEMA's RDP `midori_1/2` (needs > 20 GB of memory), Swarm with `differences` > 1, `dada2.pool`
  true/pseudo, a side-by-side run of the original Nextflow pipeline.

---

# Validation of edna_biodiversity.py (biodiversity analysis of the results)

Date: 2026-12-01. Host: as above (Windows 11, Docker Desktop 28.5.1). Everything ran **inside Docker**, in containers
named `bmd-bat-edna-pema`, with `bmd-bat-edna-pema:1.0.0` rebuilt with `edna_biodiversity.py`, matplotlib-base and
pytest (3.29 GB; the tool layer above is unchanged). Inputs: the outputs of `run_validation.sh` in
`validation_runs/` (2026-11-30) and a synthetic survey.

**Result: 36/36 unit tests passed (offline, `--network none`), 9/9 runs exit 0, 5/5 error cases rejected with a clear
message, 188/188 independent checks passed** (`biodiversity_runs/biodiversity_report.md`: "ALL CHECKS PASSED").

Reproduce (Git Bash on Windows, or Linux; needs `validation_runs/` and `data/` of `run_validation.sh`):

```bash
./run_biodiversity_validation.sh --build      # unit tests + synthetic data + 9 runs + error cases + checks
```

**2026-12-10, rerun on `validation_runs_rerun_20261202-0935`** (the PEMA outputs after the crest4 fix):

```bash
./run_biodiversity_validation.sh --build --pema-runs validation_runs_rerun_20261202-0935 --pema-data data \
  biodiversity_runs_rerun_20261202-0935
```

Image rebuilt (`bmd-bat-edna-pema:1.0.0`, 3.32 GB, `edna_biodiversity 1.0.0`). **36/36 unit tests passed** (offline,
`--network none`; the 1 skip of 2026-12-02 does not occur because the reference lists are mounted), **9/9 runs exit 0,
5/5 error cases rejected** with the same exit codes (1, 2, 2, 1, 1) and messages as below, **188/188 independent
checks passed** ("ALL CHECKS PASSED"); both mock `truth.tsv` files were present, so no truth check was skipped.
Every key result equals the 2026-12-01 run: 16S_swarm_rdp 269 ASVs, 9,323 reads, Shannon 4.879 / 4.902, 33 genera,
66 occurrences (rarefied: 1,888 reads, 26 genera); 16S_vsearch_crest 251 OTUs, richness 221 / 204; 12S crest4 9
species, 18/22 recall; 12S RDP 9/22 at genus level; COI mock 12 species, 22/22; synthetic 49/50 with the same 6
protected species and PCoA 85.1 % + 14.1 %; synthetic_strict 46/50; no false positive in any run. This is expected,
since the PEMA result tables of that rerun are byte-identical to `validation_runs/`. PNGs checked by eye
(PCoA, composition, rarefaction): they render correctly.

`tests/validate_biodiversity.py` re-reads each run's input table and recomputes, with numpy and independently of the
tool's functions: read totals; composition sums at all 8 ranks (counts = sample totals, relative abundances = 100 %);
richness, Shannon, Simpson and Chao1; the Bray-Curtis and Jaccard matrices; that PCoA distances reproduce
Bray-Curtis; the detection thresholds; that occurrences = detections with the right reads and the metadata's
coordinates and dates; the PNGs; and detections against the ground truth of the mocks (no false positive allowed).

## Runs

| Run | Input | Options | Key results |
|---|---|---|---|
| `synthetic` | synthetic 12S survey: 17 ASVs (13 species, 1 genus-only, 1 family-only, 1 "No hits"), 6 samples at 3 North Sea sites, metadata | real EU protected list + MPA Europe species list | 13 species, 49 occurrences, all with coordinates and a WoRMS `scientificNameID`; protected detected: *Gadus morhua*, *Merlangius merlangus*, *Alosa fallax*, *Raja clavata*, *Anguilla anguilla*, *Phocoena phocoena*; 13 species with an MPA Europe SDM; Bray-Curtis PCoA 85.1 % + 14.1 %, samples grouped by ecosystem (sandbank / coastal / estuary) |
| `synthetic_strict` | same | `--min-identity 97 --min-relative-abundance 0.1 --rarefy min` | rarefied to 3,263 reads; the 88 %-identity *Lophius* ASV and *Raja clavata* in S01 (3 reads = 0.08 %) left out: 12 species, 46 occurrences |
| `synthetic_env` | same | environment variables only (`EDNA_BIO_*`), `diversity_level species` | same detections (49 occurrences); species richness 7-9 per sample |
| `16S_swarm_rdp` | real 16S (PEMA test sample, 2 sub-samples), Swarm + RDP 16S + NCBI | `--detection-rank genus` | 269 ASVs, 9,323 reads; RDP ranks + confidences for all 269; reads assigned: phylum 79-81 %, genus 41-42 %; top phyla S1: Bacteroidetes 36.3 %, Proteobacteria 22.1 %, Cyanobacteria/Chloroplast 12.4 %; Shannon 4.88 / 4.90; Bray-Curtis S1-S2 0.113; 33 genera with NCBI taxids, 66 occurrences (no metadata: no coordinates, WARN) |
| `16S_swarm_rdp_genus_rarefied` | same | `--diversity-level genus --rarefy min --min-confidence 0.9` | rarefied to 1,888 genus-assigned reads; 33 genera per sample, Shannon 2.47 / 2.45; 15 ASVs below confidence 0.9 left out: 26 genera |
| `16S_vsearch_crest` | real 16S, VSEARCH OTUs + crest4 `silvamod138pr2` (VSEARCH search) | `--detection-rank genus` | 251 OTUs; ranks inferred from SILVA lineages (phylum 82 %, family 58 %, genus 25 % of the reads); richness 221 / 204, Chao1 252.5 / 261.8 (VSEARCH keeps singletons); best-hit identities from the VSEARCH `search.hits` |
| `markers_12S_swarm_crest` | 12S fish mock, crest4 `mitofish` | made-up coordinates for A/B, both lists | 9 species, 18 occurrences with coordinates; none of these tropical/freshwater fish is on the EU lists or in the MPA Europe list (correct) |
| `markers_12S_swarm_rdp` | 12S fish mock, RDP `12S_v200` | `--min-confidence 0.8` | 5 species; checked at genus level (see below) |
| `COI_mock_swarm_crest` | COI mock of PEMA's `sanity_check` (marine invertebrates), crest4 custom database | coordinates, both lists | 12/12 species, 22 occurrences; 10 species have an MPA Europe SDM (e.g. *Naineris laevigata*, *Monocorophium insidiosum*, *Hediste diversicolor*) |

Detections against the ground truth (no false positive in any run; recall = true (sample, species) pairs detected):
COI mock 22/22, 12S crest4 18/22 (3 ASVs stop at genus, crest4's LCA), synthetic 49/50 (the missing pair is the
1-read *Anguilla anguilla* in S05, below `min_reads` 2 by design), synthetic_strict 46/50 (*Lophius* removed by
`--min-identity 97`, *Raja clavata* in S01 by `--min-relative-abundance 0.1`). 12S RDP is checked at genus level (9/22, no false genus): its
independent `12S_v200` model names *Naso lopezi* for *Naso unicornis*.

Rank inference on all 14 PEMA validation runs (extra sweep, same checker): the detected species per run equal the
species resolution in the PEMA table above (16S crest4 2, 18S 4, 12S 9, COI 9, ITS 11, COI mock 12), and every
crest4 run has no false positive against its truth. The one disagreement is the independent RDP `fungalits_unite`
model's *Anguillospora longissima* for *Amniculicola parva* (already listed above), i.e. a classifier error, not a
parsing error.

## Error handling

| Case | Exit | Message |
|---|---|---|
| input folder missing | 1 | `ERROR input: '/pema_runs/does_not_exist' not found.` |
| `--rarefy lots` | 2 | `ERROR rarefy must be a positive integer, 'min' or none, not 'lots'.` |
| `--detection-rank family` | 2 | `ERROR detection_rank must be species or genus, not 'family'.` |
| latitude 123 in the metadata | 1 | `ERROR metadata: sample 'S01': coordinates (123.0, 2.0) out of range (...)` |
| metadata without a sample column | 1 | `ERROR metadata '...': no sample ID column (one of sample, sample_id, ...)` |

## Limitations

- Ranks of crest4 lineages are inferred (no rank labels in crest4's output); checked on SILVA, MitoFish, MIDORI2,
  UNITE and a custom COI database, not on every possible database (`--rank-labels` overrides it).
- The coordinates of the mock samples A/B are made up (marked in `metadata_mock_AB.csv`); the real 16S data has no
  metadata, so its occurrences have no coordinates.
- Not tested: a run with hundreds of samples (all matrices are dense; fine for typical eDNA surveys), publishing the
  Darwin Core files to OBIS/GBIF (format only).
