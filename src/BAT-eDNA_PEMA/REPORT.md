# edna_biodiversity.py: task plan, implementation and detailed steps

This document records **what was asked**, **how it was planned**, **how it was implemented** and **each step that was
actually carried out** to add `edna_biodiversity.py` to this BAT (2026-12-01). For parameters and outputs, see the
section "Biodiversity analysis of the results" in `README.md`. For check results, see the `edna_biodiversity.py`
section of `VALIDATION.md`.

---

## 1. Task

Add downstream functionality that turns the ASV/OTU tables of `pema_edna.py` into ecological insight, as a **new
script in this BAT folder** (not inside `pema_edna.py`):

1. **Community composition**: read the ASV/OTU table with taxonomy of a PEMA run
   (`rdp_assignment/tax_assigned_table.tsv` or the crest4 equivalent), aggregate reads per sample at every rank
   (phylum → species), report relative abundances.
2. **Diversity**: alpha per sample (richness, Shannon, Simpson, Chao1 if feasible), beta between samples
   (Bray-Curtis, Jaccard), optional rarefaction to an even depth.
3. **Species presence**: a species-level presence/absence table with configurable minimum reads, minimum relative
   abundance and taxonomy-confidence thresholds; a per-species detection list.
4. **Species-distribution support**: optional sample metadata (ID, latitude, longitude, date, depth, site/ecosystem);
   Darwin Core–style occurrence records (scientificName, decimalLatitude/Longitude, eventDate, sample ID,
   organismQuantity, taxon IDs) usable by `../BAT-SDM_MPAEU` or for GBIF/OBIS publishing; optional flags for species on
   the EU protected marine lists (`../BAT-eu_protected_marine_lists`), offline.
5. **Outputs**: TSV/CSV tables, `summary.json`, plots (composition bar chart, alpha diversity, PCoA).

Constraints:
- Follow the BAT conventions (`.claude/skills/new-bat`, `edna-pema-run`): one self-contained Python file, CLI + env
  vars / YAML config, exit codes 0 / 1 (`ERROR` line) / 2 (bad option), logging in the style of `pema_edna.py`.
- Add Python dependencies to the `Dockerfile` but keep the image lean; add tests under `tests/`.
- Use the existing validation outputs (`validation_runs/`, gitignored, only in the main checkout) as real input, plus
  synthetic data.
- Document in `README.md` and `VALIDATION.md`. Done = runs in the Docker image on at least one real PEMA output and a
  synthetic dataset with metadata, tests pass, committed on the session branch (no push, no merge).

---

## 2. Plan

| # | Step | Outcome |
|---|---|---|
| 1 | Read the conventions (skills, `pema_edna.py`, `README.md`, `run_validation.sh`, `tests/`) | Style to copy: `log()`/`step()` format, config precedence, run summary with consistency checks, exit 3 on a failed check |
| 2 | Inspect the real PEMA outputs and the sibling BATs' data | Input layout known (see Step 2 below); ranks are only available from RDP |
| 3 | Design one file with one option table driving CLI, env vars and config | `edna_biodiversity.py` |
| 4 | Implement: input discovery → rank parsing → composition → diversity → detections → occurrences → plots → summary | Pure Python + numpy (already in the image via pandas); matplotlib only for plots |
| 5 | Dockerfile: add matplotlib-base + pytest in their **own layer** (keeps the 3.2 GB tool layer cached); expose the script as a command | `--entrypoint edna_biodiversity.py` |
| 6 | Tests: pytest unit + end-to-end on a deterministic synthetic survey; independent checker; in-Docker validation script | `tests/test_edna_biodiversity.py`, `tests/make_biodiversity_data.py`, `tests/validate_biodiversity.py`, `run_biodiversity_validation.sh` |
| 7 | Run on real PEMA outputs and synthetic data, fix what the runs reveal | 9 runs, 188/188 checks |
| 8 | Document (`README.md`, `VALIDATION.md`, root `README.md`), commit | commit `49c2e0d` on `claude/edna-biodiversity-analysis-c6304a` |

---

## 3. Detailed steps as executed

### Step 1: Context

- `pema_edna.py` (1,652 lines): parameters via `DEFAULTS` < `--config` < CLI < `--set`; `PemaError` → exit 1;
  `summarize()` writes `run_summary.json` with consistency checks and exit 3 when one fails. The new tool copies
  this pattern (`summary.json` → `checks`, exit 3).
- The `new-bat` skill asks for every parameter as a CLI flag *and* an env var with a common prefix (env-only runs
  are how Argo/NaaVRE call a BAT). Prefix chosen: `EDNA_BIO_`.
- Local Python on the host is broken (numpy 1.x/2.x binary mix), so everything was developed and tested **inside the
  `bmd-bat-edna-pema:1.0.0` image**.

### Step 2: The real inputs (what the PEMA outputs actually contain)

| File | Content | Used for |
|---|---|---|
| `<rdp\|crest>_assignment/tax_assigned_table.tsv` | `ASV`/`OTU`, one column per sample, `Taxonomy` (`; `-separated lineage, no rank labels) | main input |
| `asvs_contingency_hash.tsv` / `otus_contingency_hash.tsv` | ASV id → `Seed` (SHA1 of the sequence) | links ASVs to the classifier outputs and the sequences |
| `rdp_assignment/rdp_assignments.txt` | per seed: `name, rank, confidence` triples (first triple = root) | rank labels + bootstrap confidence |
| `crest_assignment/search.hits` | BLAST: `query subject bitscore length nident`; **VSEARCH search: 12-column blast6out** (`%id` in column 3) | best-hit identity |
| `ncbi_taxonomy/tax_assigned_with_ncbi.tsv` | extra columns incl. `ncbi_taxid` | `taxonID` |
| `asvs_representatives.fa` | headers = seed hashes | `DNA_sequence` of the occurrences |
| `parameters_used.json`, `run_summary.json` | marker, clustering, classifier, database, primers, `min_oligotons`, total reads | metadata of the records, a cross-check of the totals |

Lineage styles met: RDP (`Bacteria; Cyanobacteria/Chloroplast; Chloroplast; ...`), crest4 SILVA
(`root; Main genome; Bacteria; Bacteria (superkingdom); FCB group; Bacteroidota; ...`), MitoFish/MIDORI2
(`root; Cellular organisms; Eukaryota; Amorphea; Metazoa; Chordata; Actinopteri; ...; Plotosus canius`), UNITE
(`meta; Fungi; ...; Pseudowrightoporia_hamata; SH0002007.10FU`), and a custom fixed-rank COI database
(`root; Eukaryota; Annelida; Polychaeta; Orbiniidae; Orbiniidae; Naineris; Naineris_laevigata`).

Sibling data, both read offline:
- `../BAT-eu_protected_marine_lists/eu_protected_marine_species.csv` (406 species): `aphiaid`, `scientific_name`,
  `name_as_listed`, `hd_annex`, `bd_annex_i`, `ospar`, `barcelona_annex`, `helcom_category`, `other_lists`,
  `has_mpaeu_sdm`, `mpaeu_taxonid`, `gbif_scientific_name`.
- `../BAT-SDM_MPAEU/data/species-details.csv` (12,039 rows): `AphiaID`, `species`, ... = the species that have an
  MPA Europe SDM. The SDM BAT takes a `--taxonid` (AphiaID) and reads published predictions; it does not take
  occurrences as input. So the useful link is: give each detected species its AphiaID / `mpaeu_taxonid`, and write
  presence points to overlay on its suitability map.

### Step 3: Implementation (`edna_biodiversity.py`, 1,674 lines)

**Parameters.** One `OPTIONS` table (key, type, default, help) generates the argparse flags, the `EDNA_BIO_<KEY>` env
vars and the accepted config keys. Precedence: defaults < `--config` (YAML/JSON) < env < CLI. `convert()` types every
value (booleans `true/false/1/0/yes/no/on/off`); `validate_params()` checks ranges and choices.
`OptionError` → exit 2, `BioError` → exit 1, unexpected exceptions → exit 1 with an `ERROR` line and the traceback in
the log, failed consistency check → exit 3.

**Pipeline (`run()`):**

1. **Input discovery (`locate_inputs`)**: accepts a PEMA outdir, an `*_assignment/` folder or any table. With both
   assignments, `--classifier` or the run's `parameters_used.json` decides. Finds every optional side file.
2. **Table (`read_abundance_table`)**: ID column, sample columns up to `Taxonomy`, extra columns kept; rejects
   empty files, missing `Taxonomy`, duplicated samples, non-numeric or negative counts.
3. **Ranks (`parse_taxonomy`)**, per ASV, in this order:
   - `--rank-labels` (positional ranks given by the user);
   - RDP: `read_rdp_assignments()` re-applies `pema_edna.rdp_taxonomy`'s rules (skip the root triple, stop at the
     first rank below the run's `rdp.confidence`, skip `undef`) and keeps the rank labels and confidences only when
     the rebuilt lineage equals the `Taxonomy` column (otherwise it falls back to inference, with a WARN). RDP's ITS
     models label `Fungi` as *domain*; it is moved to kingdom.
   - Inference (`parse_lineage_heuristic`) for crest4 and other tables: drop non-taxa (`root`, `meta`, `Main genome`,
     `Cellular organisms`, `... group`, `superphylum`, UNITE `SH...FU`, `Genus sp.`, `uncultured ...`, duplicates such
     as `Bacteria (superkingdom)`); domain/kingdom by name; species = binomial last level; genus = its first word, or
     the level after a family; phylum from a list of ~125 phyla or the suffixes `-ota`/`-mycota`/`-phyta`; family by
     `-idae`/`-aceae`; class and order = first and last level between phylum and family (`-iformes`/`-ales` = order
     when there is only one).
   - crest4 best-hit identity from `search.hits` (BLAST: highest bit-score hit, `nident/length`; VSEARCH: highest
     `%id`), NCBI taxid from `ncbi_taxonomy/`.
   - Written to `asv_taxonomy_ranks.tsv` with a `rank_method` column, so every inference can be inspected.
4. **Composition (`composition`)**: per rank, reads per taxon and sample (`Unassigned` for reads without a name at
   that rank), relative abundance, lineage of the higher ranks, number of ASVs; plus the % of reads assigned per rank.
5. **Diversity (`diversity`)**: unit = ASVs or a rank (`--diversity-level`); optional rarefaction
   (`numpy.random.Generator.multivariate_hypergeometric`, without replacement, fixed seed; samples below the depth are
   dropped with a WARN). Alpha (`alpha_metrics`): richness, Shannon (ln), Gini-Simpson, inverse Simpson, Pielou,
   bias-corrected Chao1 `S + F1(F1-1)/(2(F2+1))`, singletons/doubletons, Good's coverage. Beta: Bray-Curtis on
   proportions (independent of sequencing depth), Jaccard on presence. PCoA (`pcoa`): classical scaling via
   `numpy.linalg.eigh` of the double-centred matrix, positive axes only, sum of negative eigenvalues reported, sign
   fixed for reproducible output. Rarefaction curves: Hurlbert's expected richness with log-gamma binomials.
   A WARN explains that Chao1 ≈ richness when PEMA removed rare ASVs (`min_oligotons`).
6. **Detections (`detections`)**: ASVs with a name at `--detection-rank` (species or genus), minus those below
   `--min-confidence` (RDP) or `--min-identity` (crest4), summed per taxon; detected in a sample when reads ≥
   `--min-reads` and ≥ `--min-relative-abundance` % of the sample's reads. Names matched by binomial to the
   protected list (accepted name, listed name, GBIF name) and the species list → AphiaID, protection lists,
   `mpaeu_taxonid`.
7. **Metadata (`load_metadata`)**: CSV/TSV/`;`, column aliases (e.g. `sample_id`/`materialSampleID`,
   `lat`/`decimalLatitude`), coordinate range and pairing checks, ISO-date WARN, `depth` or min/max depth, group
   column for the plots (`ecosystem`, else `site`). Samples missing from either side are reported.
8. **Occurrences (`occurrences`)**: one Darwin Core record per detected taxon and sample (`basisOfRecord`
   MaterialSample, `scientificNameID` = WoRMS LSID, `taxonID` = `NCBI:txid…`, reads as `organismQuantity`, sample
   reads as `sampleSizeValue`, coordinates/WGS84, date, depths, locality, habitat, method and thresholds in
   `identificationRemarks`); a DNA-derived data extension (most abundant ASV sequence, `target_gene`, clustering and
   classifier, database, primers, ASV ids); `sdm_presence_points.csv`.
9. **Plots (`make_plots`)**: stacked composition bars (top N taxa, `Other`, `Not assigned`), alpha lollipops,
   Bray-Curtis/Jaccard PCoA, rarefaction curves. Matplotlib Agg; a fixed, colour-blind-checked 8-colour categorical
   order plus marker shapes per group, so colour is never the only cue; skipped with a WARN if matplotlib is missing.
10. **Summary**: `summary.json` (parameters, inputs, per-sample results, beta matrices, detected taxa, occurrence
    counts, warnings) with consistency checks: rank totals = sample totals, relative abundances sum to 100, beta
    matrices symmetric and in [0, 1], richness ≤ units, equal rarefied depth, detection reads ≤ sample reads,
    occurrences = detections, total reads = `run_summary.json`. Flat `summary.csv` per sample.

**Docker.** A second `micromamba install` layer adds `matplotlib-base=3.10` and `pytest` (+70 MB, 3.22 → 3.29 GB).
pytest is deliberately not pinned: crest4 4.4.6 requires `pytest >= 9.0.2`, and an earlier `pytest=8.4` pin made
micromamba silently uninstall crest4 (every CREST run then failed with `No module named 'crest4'`). A build step now
imports crest4, yaml, pandas, matplotlib and pytest and checks every tool is on the PATH, so such a build fails;
the script is copied next to `pema_edna.py`, CRLF stripped (the repository checks out with `core.autocrlf=true`, which
would break the shebang), symlinked as `/usr/local/bin/edna_biodiversity.py`; `MPLCONFIGDIR=/tmp/matplotlib` for the
non-root user. `.dockerignore` and the root `.gitignore` exclude `biodiversity_runs*/` and
`data/biodiversity_synthetic/`.

### Step 4: Test data and tests

- `tests/make_biodiversity_data.py` (deterministic): a PEMA-like crest4 run of a 12S fish survey with 17 ASVs and 6
  samples at 3 North Sea sites (Dogger Bank, Southern Bight, Wadden Sea), with all side files (hash table, sequences,
  BLAST `search.hits`, parameters, run summary). Edge cases by design: two ASVs of cod (summed), a 1-read eel
  detection (below `min_reads`), a 3-read ray (below 0.1 %), an 88 %-identity anglerfish hit, a genus-only, a
  family-only and a "No hits" ASV. Also `metadata.csv`, `truth.tsv`, made-up coordinates for the mocks' samples A/B,
  and small extracts of the two reference lists.
- `tests/test_edna_biodiversity.py`, 36 pytest tests, offline: diversity maths by hand (alpha, Bray-Curtis, Jaccard,
  PCoA reproducing Euclidean distances, rarefaction, Hurlbert curve); rank inference on every lineage style above;
  RDP and crest4 side-file parsing; parameter precedence and env-only use; exit codes 2 and 1; full runs checking
  composition sums, detections, protection flags, Darwin Core fields and joins, alpha/beta values, thresholds and
  rarefaction, a generic table; the real reference lists when mounted.
- `tests/validate_biodiversity.py`, the independent checker: re-reads each input and recomputes totals, composition
  sums, alpha, beta, the PCoA embedding, detection thresholds and the occurrence/metadata joins with numpy; compares
  detections to ground truth (no false positive allowed; `@genus` for independent classifiers).
- `run_biodiversity_validation.sh`: build (optional) → pytest with `--network none` → synthetic data → 9 runs →
  5 error cases → checker, everything `tee`d into `biodiversity_runs/commands_and_results.txt`.

### Step 5: Runs, problems found and fixes

| Found while running | Fix |
|---|---|
| 16S VSEARCH/18S crest4 identities were nonsense (1.6 %, 0 %) | `search.hits` of crest4's VSEARCH search is 12-column blast6out; both formats now parsed |
| UNITE lineages end with `SH0002007.10FU`, read as genus | SH codes and the `meta` root are dropped before inference |
| RDP's ITS model labels `Fungi` as domain | moved to kingdom |
| `Gadus sp.` blocked the genus | non-species binomials (`sp.`, `uncultured`, ...) are dropped |
| Shell edits mangled backslashes in the Dockerfile and a regex | redone with exact file edits |
| 12S RDP run: *Naso lopezi* detected where the truth is *Naso unicornis* | a classifier error, not a tool error; that run's truth check is at genus level |

Final run (2026-12-01): **36/36 unit tests, 9/9 runs exit 0, 5/5 error cases with the expected exit code and message,
188/188 independent checks** (numbers in `VALIDATION.md`). An extra sweep over all 14 PEMA validation runs gave the
same species resolution as PEMA's own validation table and no false positive for any crest4 run; the one
disagreement is RDP `fungalits_unite`'s *Anguillospora longissima* for *Amniculicola parva*, already listed there.

### Step 6: Documentation and commit

- `README.md`: new section (diagram, run examples, parameter table with CLI flag and env var, metadata format, rank
  inference, outputs table, links to the SDM and protected-list BATs, caveats, tests), image description, layout rows.
- `VALIDATION.md`: new section with the run table, truth comparison, error cases and limitations.
- Root `README.md`: the BAT row mentions the new tool.
- Commit `49c2e0d` on `claude/edna-biodiversity-analysis-c6304a` (not pushed, not merged).

---

## 4. Decisions worth knowing

- **Separate script, same image.** No new image to maintain; `pema_edna.py` stays the image entrypoint, so existing
  runs are unchanged.
- **No pandas/scipy/scikit-bio in the code.** numpy already ships with the image; the maths is short and is checked
  against an independent numpy re-implementation.
- **Bray-Curtis on proportions**, so unrarefied samples of different depth can be compared; rarefaction stays optional.
- **Detection on unrarefied reads.** Rarefaction only feeds diversity; thresholds use each sample's own reads.
- **Occurrence = taxon × sample**, not ASV × sample: what an SDM or a species list needs. The ASV ids and the main
  sequence go to the DNA-derived extension.
- **Offline reference lists, matched by binomial.** No WoRMS calls at run time; unmatched names keep an empty
  `scientificNameID` rather than a guessed one.
- **Exit 3 for a failed consistency check**, as `pema_edna.py`.

## 5. Reproduce

```bash
cd src/BAT-eDNA_PEMA
./run_validation.sh                          # once: PEMA outputs in validation_runs/ and test data in data/
./run_biodiversity_validation.sh --build     # -> biodiversity_runs/ (report: biodiversity_report.md)
```
