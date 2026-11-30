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

Reproducibility between the two runs: 37 of the 38 result tables (`hash_all_samples.fa`, ASV/OTU tables,
`tax_assigned_table.tsv` of every run, DADA2 included) are byte-identical. The one difference is in
`markers_12S_swarm_rdp`: RDPClassifier's confidence comes from 100 random bootstrap subsamples, so a rank close to the
0.8 cut-off can flip between runs (*Pentaceros japonicus*: genus in the first run, species in the rerun).
In the rerun, `16S_vsearch_crest` took 7,862 s instead of 111 s: the database and its index were not rebuilt (same
`silvamod138pr2.udb`); the time went into crest4's VSEARCH search against the 3.3 GB index read from the Windows bind
mount, most likely disk/memory contention on the host. The results were identical.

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
