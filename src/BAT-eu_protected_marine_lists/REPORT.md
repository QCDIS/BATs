# EU protected marine lists: task plan, implementation and detailed steps

This document records **what was asked**, **how it was planned**, **how it was implemented** and **each step that was actually carried out** to build `eu_protected_marine_species.csv` and `eu_protected_marine_habitats.csv` (2026-11-30). For sources and columns, see `README.md`. For check results, see `VALIDATION.md`.

---

## 1. Task

Compile two CSVs for batch runs of the MPA Europe SDM tool (`mpa_sdm_analysis.py`, keyed by WoRMS AphiaID = `taxonid`):

1. **Protected marine species in the EU** from these sources:
   - Habitats Directive Annexes II/IV/V
   - Birds Directive Annex I
   - OSPAR List
   - Barcelona SPA/BD Annexes II/III
   - HELCOM Red List CR/EN/VU
   - optionally, Bern Convention and Reg. 2019/1241
2. **Protected marine habitats** from these sources:
   - HD Annex I (11xx/12xx/8330)
   - OSPAR habitats
   - Barcelona Reference List
   - HELCOM threatened biotopes (HUB codes)
   - a EUNIS 2019/2022 crosswalk where available

Constraints:
- Work only in this new folder. Read the sibling SDM tool, but do not edit it.
- Use official sources and record their versions.
- Resolve names with the WoRMS REST API (cached, polite rate) and keep marine/brackish taxa only.
- Expand higher taxa only when the legal text covers all species.
- Never invent entries; flag what is uncertain.
- Provide `build_lists.py`, a `raw/` cache, `README.md` and `VALIDATION.md`.
- Do not push anything.

Done criteria:
- Both CSVs load with `pandas.read_csv`.
- `aphiaid` values are unique integers.
- Every species row has at least one list flag.
- Habitat IDs are unique.
- The README covers sources, columns, coverage and usage.
- VALIDATION.md holds the real results and the unresolved names.

## 2. Plan

| # | Step | Result |
|---|---|---|
| 1 | Inspect the SDM tool, the MPA Europe species list and the sibling notes | done |
| 2 | Obtain every official source and cache it in `raw/` | done |
| 3 | Write `build_lists.py` (parsing, WoRMS resolution, merging, habitats) | done |
| 4 | Build, review the log, fix problems, rebuild; validate | done (4 build iterations) |
| 5 | Write `README.md`; generate `VALIDATION.md` | done |
| 6 | Export this plan and implementation document | done |

## 3. Detailed steps as executed

### Step 1: Context

- The sibling folder has been renamed `BMD-BAT-SDM_MPAEU` (hand-over note in the shared notes folder).
- `mpa_sdm_analysis.py` takes `--taxonid` (int AphiaID, env `MPA_TAXONID`), `--model`, `--scenario`, `--decade`, `--aoi`, `--mask`, `--threshold`, `--output-dir` and `--species-csv`. It handles species only; there is no habitat mode.
- `species-details.csv` has 12,039 rows with the columns `AphiaID, species, kingdom, phylum, class, order, family, genus, possibleLicense`.
- The habitat product IDs were confirmed with `aws s3 ls --no-sign-request --recursive s3://obis-maps/sdm/habitat/model=mpaeu/`: `bivalves_beds, corals, kelp, maerl, polychaete_reefs, seagrass` (89 files each).
- The taxa each product is stacked from were read from `BIO-MPA-mpaeu_sdm-main/codes/post_habitat.R` (`biogenic_groups`) and resolved in WoRMS. Two of those IDs are not accepted: *Zostera marina* 145795 → 495077, and *Lithothamnion corallioides* 145165 → 1871796.

### Step 2: Sources (problems met and how they were solved)

| Source | Obstacle | Solution |
|---|---|---|
| EUR-Lex (HD, BD, 2019/1241) | `curl` gets HTTP 202 (AWS WAF bot challenge). Chrome extension not connected | Opened in the in-app browser. Annex text was read from the DOM (same-origin `fetch` for other consolidations) and transcribed into `raw/*_transcribed.tsv` with source headers. Reusing the WAF cookie in curl was deliberately avoided |
| HD versions | which consolidation is current? | The EUR-Lex "ALL" page lists 01992L0043-20250714. Diffing it against the 2013-07-01 version showed that only the *Canis lupus* entry changed |
| Eionet/EEA SDI (Art. 17 checklists, EUNIS xlsx) | timeouts / HTTP 403 from this network | Not used. The EUNIS crosswalk came from the CRAN package `eunis.habitats` (EEA data, CC0), exported with `export_eunis_crosswalk.R` (base R, `--vanilla`; the user profile made R segfault) |
| OSPAR | the 2008 `.doc` is outdated (2014 text) | Downloaded the current PDF (`documents?v=32794`), which includes the 2021 additions (Haploops, kelp forests). The old `.doc` is kept as `raw/_superseded_*` |
| SPA/RAC | old site moved; `rac-spa.org` annex PDF returns 403 | Used `legacy.spa-rac.org`: Decision IG.26/4 (COP 23, full amended Annex II/III text), Decision IG.27/7 (COP 24, Dec 2025 amendments) and Decision IG.24/7 (COP 21, Reference List of habitats, Annex VII) |
| HELCOM | the public `species_with_redlist_category.csv` holds only the 2013 assessment | Found the XLSX links embedded in the Red List II (2024) PDF annex pages and downloaded the 5 species and 3 habitat XLSX files |
| WoRMS attributes (cross-check) | `AphiaIDsByAttributeKeyID/26` returns HTTP 500 on page 2 | Used only as a secondary cross-check; the gap is reported in VALIDATION.md |

### Step 3: Implementation (`build_lists.py`)

Only the standard library plus `openpyxl` is used. Pandas is avoided because the local NumPy/pandas mix prints ABI warnings.

1. **WoRMS client (`worms()`).**
   - Every GET is cached in `raw/worms_cache/<sha1(url)>.json`.
   - A 0.3 s delay is applied before each uncached request.
   - Up to 6 retries with back-off; HTTP 204/400/404 → `None`.
   - Endpoints used: `AphiaRecordsByMatchNames` (batches of 50), `AphiaRecordByAphiaID`, `AphiaChildrenByAphiaID`, `AphiaDistributionsByAphiaID`, `AphiaVernacularsByAphiaID`, `AphiaSynonymsByAphiaID`.
2. **Loaders**, one per source. Each produces listing records (source, target column, value, entry as printed, English name, note, source label with version).
   - **Barcelona.** Parses Annex II/III from the IG.26/4 text. It then applies the IG.27/7 changes and asserts that every added name occurs in the cached decision text. Reservations go into `notes`.
   - **HELCOM.** Reads the XLSX files and keeps CR/EN/VU. Assessment units (e.g. "Phocoena phocoena (Baltic Proper)") and breeding/wintering sections go into `notes`.
   - **HD.** `(V)` on an Annex II entry also adds Annex V. Qualifiers ("only in fresh water", "except Finnish populations") and priority (`*`) go into `notes`.
3. **Name parsing (`parse_entry`).** Strips `*`, `(o)`, `(V)`, authors and subgenera. Handles `ssp.`/trinomials. Keeps parenthesised synonyms as alternatives and puts the bare binomial last.
4. **Resolution (`resolve_listings`).**
   - Picks the best candidate in this order: exact > exact_* > marine > accepted.
   - Fuzzy `near_2`/`near_3` candidates need genus similarity ≥0.85 and epithet similarity ≥0.8.
   - Explicit, flagged `ALIASES` cover typos and historical spellings. `INFRA_NOT_MARINE` excludes the freshwater Saimaa ringed seal.
   - The listed name is mapped to its accepted record. Infraspecific taxa are mapped to the parent species; if the infraspecific record itself is non-marine, nothing is credited.
5. **Higher taxa (`HIGHER` table, `resolve_higher`).**
   - With `expand=True` (legal text covers all species): recursive `AphiaChildrenByAphiaID` (marine_only), keeping species that have a WoRMS distribution locality matching `EUROPEAN_LOCALITY` (ERMS scope, OSPAR/HELCOM, European seas, EU/EEA EEZs), minus the legal exclusions.
   - With `expand=False` (`sp. plur.`): the genus row is kept and flagged.
6. **Marine filter.** The accepted record must have `isMarine=1` or `isBrackish=1`. Brackish-only taxa are kept and flagged in `notes`.
7. **Merge (`build_species`).**
   - One row per accepted AphiaID. Columns are aggregated, HELCOM takes the worst category, and sources and notes are joined.
   - `has_mpaeu_sdm` is matched on the accepted ID, the matched IDs and the WoRMS synonyms, with a name match as the last resort. The ID found is written to the extra column `mpaeu_taxonid`.
   - English names come from the listing source first, then WoRMS vernaculars.
8. **Habitats (`build_habitats`).**
   - HD Annex I gets the EUNIS 2022 crosswalk, reduced to top-level codes.
   - OSPAR rows are numbered `OSPAR_01..18` in list order.
   - Barcelona: the Reference List is parsed from IG.24/7 Annex VII, with page-break splits and broken words repaired. The EUNIS level-3 parent is derived from the code and checked against the EUNIS 2022 code list.
   - HELCOM: CR/EN/VU HUB units and biotope complexes.
   - Product mapping (`product_rules`) works on the structuring taxa of each product. It is `direct` when one product matches and `partial` when several do; 1170 and Coral gardens are flagged as interpretive.
   - Key species (`KEY_OVERRIDES` plus taxa named in the habitat name) must be exact WoRMS matches, with a genus fallback. Otherwise a direct product match takes the product's taxa.
9. **Outputs.** The two CSVs (UTF-8, comma-separated, header row) and `build_log.json`.

### Step 4: Build iterations and fixes found by reviewing the log

| Run | Finding | Fix |
|---|---|---|
| 1 | 394 rows. Bad fuzzy matches: *Sylvia sarda* → *Syllis sardai* (polychaete), *Hoplopterus spinosus* → *Haploporus*, *Tetrax tetrax* → *Tetrao tetrix* | Similarity gate on fuzzy matches |
| 1 | *Phoca hispida saimensis* (freshwater) credited HD II/IV to *Pusa hispida* through the binomial fallback | `INFRA_NOT_MARINE` exclusion |
| 1 | *Geodia hydronium* unresolved (printed name, likely a typo for *G. cydonium* — same author and year) | Alias flagged **UNCERTAIN** |
| 1 | The ERMS-scope-only "European" test dropped *Hyperoodon ampullatus*, *Pusa hispida*, *Acipenser oxyrinchus* and *Coregonus maraena* | `EUROPEAN_LOCALITY` regex over WoRMS distribution localities |
| 2 | Similarity gate too loose for *Tetrax*/*Tetrao* (0.83) | Genus threshold raised to 0.85 |
| 2 | HELCOM typo *Amblyrayes radiata* now rejected | Flagged alias → *Amblyraja radiata* |
| 3 | *Lithothamnium coralloides* (HD V maerl) rejected at 0.85 | Alias (historical spelling) → *Boreolithothamnion corallioides* |
| 4 | Key species for "Zostera beds" fell back to the genus, because WoRMS returns `exact_subgenus` for *Zostera noltei* | Accept `exact*` match types for key species |

Final build: 794 listing entries → 406 species rows, 314 habitat rows. 62 distinct names unresolved (55 BD land birds, 7 HD land/freshwater molluscs); 227 entries excluded as non-marine.

### Step 5: Validation (`validate_lists.py` → `VALIDATION.md`)

28/28 checks pass:
- Both CSVs load in pandas; the required columns are present.
- `aphiaid` is int64, unique and never missing; the boolean columns are bool.
- Every species row has a flag; annex and category values are valid.
- `habitat_id` is unique; product IDs are among the 6 published IDs; key species are integers.
- `mpaeu_taxonid` and the licence agree with `species-details.csv`.
- S3 spot check: 12/12 `taxonid=<id>/model=mpaeu/` prefixes exist, and the 6 habitat products exist.
- Spot checks of well-known taxa and habitats pass.

The report also lists the unresolved names, the accepted and rejected fuzzy matches, the non-marine exclusions, every higher-taxon expansion (kept and left-out species), and a cross-check against WoRMS' own list-membership attributes, with their annex or category values.

### Step 6: Documentation

`README.md` covers sources (URLs, versions, cached files), method, column definitions, coverage counts, SDM usage (loop over `has_mpaeu_sdm`, pass `mpaeu_taxonid`; habitat product paths) and limitations. This file covers the plan and the process.

### Step 7: GBIF Backbone keys (follow-up request, same day)

The request: add GBIF unique IDs for the scientific names of the species and of the habitats' key species. It was relayed by the coordinating session.

1. **Probe the APIs.**
   - GBIF `v1/species/match` works, and synonyms carry `acceptedUsageKey`. `v2/species/match` also responds and is kept as a fallback.
   - WoRMS `AphiaExternalIDByAphiaID?type=gbif` returns HTTP 400 (allowed types: algaebase, bold, dyntaxa, fishbase, iucn, lsid, ncbi, tsn, gisd). So the cross-check uses GBIF's copy of the WoRMS checklist instead: `v1/species?datasetKey=2d59e5db-…&sourceId=urn:lsid:marinespecies.org:taxname:<AphiaID>` → `nubKey`.
2. **Implement `gbif_for()` in `build_lists.py`.**
   - Matches the accepted WoRMS name with `strict=true` and WoRMS kingdom, phylum and rank as hints. If there is no match, it retries with kingdom only.
   - It is cached in `raw/gbif_cache/` and shares the polite delay with the WoRMS client.
   - Key rules: EXACT, or FUZZY with confidence ≥ 90 → accepted key. Everything else is left empty, with the reason in `notes`.
   - Cross-check: the WoRMS-checklist `nubKey` is resolved to its accepted key and compared. MISMATCH, or a link for an empty row, is written to `notes`.
3. **New columns.**
   - Species CSV: `gbif_taxon_key`, `gbif_scientific_name`, `gbif_rank`, `gbif_match_type` and `gbif_confidence`, appended after `mpaeu_taxonid`.
   - Habitat CSV: `key_species_gbif_keys`, after `key_species_aphiaids` and aligned with it position by position, empty slots included.
4. **Iteration.** The first run left 7 genera as HIGHERRANK, because a bare uninomial is ambiguous. Adding the `rank` hint fixed *Pennatula* and *Salicornia*. *Alcyonium*, *Axinella*, *Cliona* and *Tethya* stay HIGHERRANK and are left empty, as instructed.
5. **Validation.** 9 new checks: the columns exist, keys are integers, match types are valid, keys are filled only by rule, and habitat key species stay aligned. Result: 37/37 pass. VALIDATION.md gains a "GBIF Backbone matching" section with statistics, the unmatched species, the empty habitat slots and the cross-check mismatches.
6. **Result.**
   - Species: 402/406 keyed (EXACT 401, FUZZY 1; empty: 3 NONE, 1 HIGHERRANK).
   - Cross-check: 377 agree, 0 mismatches among filled keys, 28 with no WoRMS-checklist link.
   - Habitat key species: 276/301 slots keyed.

### Step 8: OBIS and Catalogue of Life identifiers (follow-up request, 2026-12-01)

**Task.** Add OBIS and Catalogue of Life (COL) identifiers as extra columns, looked up by the accepted scientific name and reconciled with the existing WoRMS, GBIF and EUNIS ids. Cache responses and respect rate limits, keeping to the single-file BAT conventions (CLI + env vars, exit codes, tests). Rebuild, test and document with real numbers. For habitats, leave the columns empty and explain why if OBIS/COL have no meaningful id. Do not commit.

**Plan.**

| # | Step | Result |
|---|---|---|
| 1 | Read the skill, the README/REPORT/VALIDATION, `build_lists.py` and `docs/GBIF-OBIS_WoRMS.md` | done |
| 2 | Probe the OBIS and ChecklistBank APIs on known cases (accepted, synonym, genus, missing name, algae) | done |
| 3 | Implement `obis_for()` / `col_for()` with caches, cross-checks, CLI options and exit codes | done |
| 4 | Add validator checks and offline unit tests | done (63/63 checks, 12/12 tests) |
| 5 | Rebuild (cached WoRMS/GBIF, about 2,900 new OBIS/ChecklistBank requests) and validate | done |
| 6 | Update README (columns, sources, method, coverage, references), this report, VALIDATION.md (generated) | done |

**API probing (findings that shaped the design).**
- `GET https://api.obis.org/v3/taxon/{name}` returns OBIS taxa with `taxonID` (= AphiaID), `taxonomicStatus` and `acceptedNameUsageID`. `/v3/taxon/{id}` works by AphiaID. `/v3/statistics?taxonid=` gives a record count. OBIS knows only taxa it indexes; *Boreolithothamnion corallioides* returns nothing.
- OBIS's WoRMS snapshot can differ from live WoRMS. It already had *Zostera noltei* as a "superseded combination" of *Nanozostera noltei*, while WoRMS (live, 2026-12-01) still accepts *Z. noltei*.
- ChecklistBank `GET /dataset/3LR/match/nameusage` returns a match `type` (`exact`, `variant`, `canonical`, `ambiguous`, `none`, `unsupported`, `higherrank`, per `/vocab/matchtype`) and a usage. A synonym usage's `parentId` is its accepted usage. Passing `authorship` turns `variant` into `exact` when the authors agree.
- Some algae (e.g. *Phymatolithon calcareum*) are only `higherrank` in the base COL release but `variant` in the eXtended Release (3LXR), so XR is used as a fallback.
- COL records carry no WoRMS or GBIF cross-reference field. `GET /dataset/{key}/taxon/{id}/source` gives the source dataset and its record id: an LSID/AphiaID for WoRMS-hosted global species databases, a TSN for ITIS. WoRMS stores TSN/AlgaeBase/FishBase ids (`AphiaExternalIDByAphiaID?type=`), which makes a cross-check possible.

**Implementation (`build_lists.py`).**
1. `_cached_get()` is a generic cached GET (sha1(url) file cache, shared `--delay`, 6 retries with back-off, 400/404/410 → `None`). It backs the new clients `obis()` (`raw/obis_cache/`) and `clb()` (`raw/col_cache/`). The existing WoRMS and GBIF clients are unchanged, so their caches stay valid.
2. `obis_for(aphiaid)`:
   - name lookup; `pick_obis()` prefers the result whose accepted id is the AphiaID, then the first accepted result;
   - an unaccepted name → its accepted id (`SYNONYM`); no name hit → lookup by AphiaID (`BY_ID`);
   - record count from `/statistics`;
   - `obis_xcheck` = `agrees` / `MISMATCH` / `no OBIS taxon`, with mismatches explained in `notes`.
3. `col_for(aphiaid)`:
   - resolves `3LR`/`3LXR` once to release keys (cached, recorded in `build_log.json` → `col_releases`, so the build is pinned to COL26.11);
   - matches with name, WoRMS authority, rank and kingdom; then retries without kingdom; then tries XR;
   - `col_decision()` accepts exact/variant/canonical only and maps synonyms to their accepted parent;
   - `col_source_check()` runs the provenance cross-check described in the README (WoRMS-hosted → AphiaID or a WoRMS synonym; ITIS/AlgaeBase/FishBase → WoRMS external id).
4. New columns:
   - species CSV (after `gbif_confidence`): `obis_taxon_id`, `obis_scientific_name`, `obis_match_type`, `obis_records`, `obis_xcheck`, `col_id`, `col_scientific_name`, `col_rank`, `col_match_type`, `col_dataset`, `col_source`, `col_xcheck`;
   - habitat CSV: `key_species_obis_ids`, `key_species_col_ids`, aligned with `key_species_aphiaids`.

   Existing columns were not changed: all 406 rows are identical apart from `notes`.
5. CLI/env:
   - `--delay` / `PROTECTED_LISTS_DELAY`, `--col-dataset` / `COL_DATASET`, `--col-xr-dataset` / `COL_XR_DATASET`;
   - exit codes 0 ok, 1 API/other error (`ERROR` line on stderr), 2 invalid input;
   - the two new caches are git-ignored.

**Habitats: why no habitat-level OBIS/COL id.** OBIS and COL are taxonomic indexes. Natura 2000 codes, EUNIS 2022 codes, OSPAR/Barcelona/HELCOM habitat names and syntaxa such as *Posidonion oceanicae* are not taxa, and neither service has an identifier for them. Mapping a habitat to a taxon id would invent a relation that does not exist. The habitat rows therefore get OBIS/COL ids only for their key species, which are real taxa that are already resolved in WoRMS.

**Tests.**
- `validate_lists.py` has 26 new checks. They cover:
  - column presence and dtypes, and controlled vocabularies;
  - an id only where the match rules allow it;
  - `obis_xcheck` recomputed from `obis_taxon_id == aphiaid`;
  - `col_dataset` ∈ the recorded releases;
  - habitat slot alignment, and habitat key-species ids equal to the species-row ids of the same AphiaID;
  - a *Phocoena phocoena* spot check.
- `tests/test_unit.py` holds 12 offline tests (every API call patched): OBIS pick/exact/synonym/by-id/none, the COL decision table, the provenance cross-check, the XR fallback, and the no-match case.

**Iteration.** The first validation failed 1 check (`obis_records >= 1`): *Antipathes fragilis* (AphiaID 103311) is an OBIS taxon with 0 records. That is a legitimate state, so the check was relaxed to "non-negative integer". After that, 63/63 checks pass.

**Result (real numbers, also in README "Coverage" and VALIDATION.md).**
- OBIS:
  - 404/406 species have an id (EXACT 392, SYNONYM 12; NONE 2: *Boreolithothamnion corallioides*, *Felicinia spathulata*);
  - cross-check: 394 agree, 10 MISMATCH. All 10 are OBIS-side synonymies of names that live WoRMS still accepts (six *Acipenser* → *Huso*, *Acipenser huso* → *Huso huso*, *Thalasseus* → *Sterna* ×2, *Zostera noltei* → *Nanozostera noltei*);
  - 71 rows have fewer than 100 OBIS records;
  - habitat key species: 297/302 slots.
- COL:
  - 397/406 species have an id (base release 378, XR 19; exact 367, variant 30; 5 via a COL synonym). The 9 unmatched are all algae matched only at genus (higherrank);
  - provenance cross-check: 370 agree (233 WoRMS AphiaID, 137 ITIS TSN), 4 MISMATCH, 4 ITIS-sourced rows without a WoRMS TSN, 19 from sources with no cross-reference, 9 without a COL id. The 4 MISMATCH are ITIS-based genus changes that COL accepts and WoRMS does not (*Hydrobates*, *Microcarbo*, *Calidris*, *Ichthyaetus*);
  - habitat key species: 295/302 slots.

### Step 9: All species of the EU directives (`eu_directives.csv`, follow-up request, 2026-12-02)

Request: list every species in the EU Habitats Directive, the EU Birds Directive and other EU directives, save the list as `eu_directives.csv`, and map each scientific name to WoRMS, OBIS, GBIF, COL and EUNIS.

1. **Sources.**
   - The existing HD transcription covers only the groups that contain marine taxa. The full EUR-Lex page texts were therefore saved to `raw/`: HD consolidated 2025-07-14 and BD consolidated 2019-06-26.
   - EUR-Lex returns HTTP 202 (a bot challenge) to scripts, so the pages were rendered in a browser and their text submitted to a local receiver.
   - Reg. 2019/1241 Annex I reuses the existing transcription.
   - No other EU directive lists species (the MSFD and the WFD have no species annexes). The CITES Wildlife Trade Regulation and the IAS Union list were left out.
2. **Parsing** (`build_eu_directives.py`):
   - Each annex is read line by line. Headings (ALL CAPS, or one capitalised word) set the group; every other line is one entry. A line that is neither stops the build (exit 1).
   - Manual readings, all in the settings block:
     - two names on one line (*Cerastium alsinifolium* / *C. dinaricum*);
     - BD "*Lagopus lagopus scoticus et hibernicus*" split into its subspecies;
     - spelling variants between annexes merged (*Rutilus frisii*/*friesii meidingeri*, *Lethenteron zanandreai*/*zanandrai*);
     - "All species" headings kept as higher taxa.
   - Annex IV(b) membership of Annex II(b) plants is derived from the `(o)`/`(V)` symbols.
   - Checks: BD Annex I gives exactly the 193 entries of the hand transcription, and every entry of the old marine HD transcription is found (only formatting differs).
3. **Mapping.** One thread per registry; the clients and caches of `build_lists.py` are reused. Problems found by reviewing the first build, and how they were fixed:
   - *GBIF and COL returned HIGHERRANK for some plants that both have, e.g. Narcissus humilis.* Their backbones hold several homonyms of these names with different authors. Fix: retry with the authorship printed in the act, then with the GBIF v2 match API; spelling VARIANTs are accepted.
   - *WoRMS's matcher accepted wrong near-matches* (*Ovis gmelini musimon* → *Corica*, *Sciurus anomalus* → *Scirpus*/*Silurus*, *Lycopodium* → *Leucopodum*, *Salix* → *Alix*). Fix: a stricter choice. The kingdom must agree with the act, the number of name parts must be equal, and the genus must be ≥ 0.9 and each epithet ≥ 0.8 similar.
   - *Old names in parentheses were cut to two words* (*Triturus carnifex* matched *T. cristatus* through "(*Triturus cristatus carnifex*)"). Fix: these names are now kept whole.
   - *Subspecies were matched through their species.* Removed: a subspecies row now carries only ids of the subspecies itself.
   - GBIF FUZZY *Agriades glandon aquilo* → *A. g. aquilina* (another taxon) is refused, and *Agriades aquilo* is tried instead.
   - *Phoca hispida* subspecies are also tried under *Pusa*.
4. **Result:**
   - 1,445 taxa from 1,694 listings.
   - Coverage: GBIF 1,435, COL 1,414 (60 XR), EUNIS 1,425, WoRMS 516, OBIS 515. The full table is in the README.
   - 62 rows carry a "(check)" note for a non-exact match.
   - Tests: `tests/test_eu_directives.py` (offline); `python -m pytest -q tests` → 26 passed.
   - `VALIDATION.md` (generated by `validate_lists.py` for the marine lists) was not changed.

## 4. Decisions worth knowing

- **`mpaeu_taxonid` extra column.** For 7 taxa, MPA Europe publishes the SDM under a non-accepted AphiaID. Passing the accepted `aphiaid` would fail on S3, so batch runs should use `mpaeu_taxonid`.
- **Marine test = WoRMS flags of the accepted record.** As a result, several Barcelona Annex II coastal birds (e.g. *Falco eleonorae*, *Microcarbo pygmaeus*) are excluded because WoRMS does not flag them as marine. See VALIDATION.md for the full list if you want to add them back.
- **Populations and subspecies are credited to the species, with the unit in `notes`.** Legal scope is narrower than the row suggests in these cases.
- **Not included:** Bern Convention; HELCOM RE/NT/DD categories; HELCOM 2013 assessment; HD Annex I sections 13–16 (salt marshes, Baltic archipelago types), except where HELCOM lists them.

## 5. Reproduce

```powershell
cd C:\DockerShare\BATs\src\BAT-eu_protected_marine_lists
```
```powershell
python build_lists.py
```
```powershell
python validate_lists.py
```
```powershell
python -m pytest -q tests
```

Delete `raw\worms_cache` to refresh the taxonomy from WoRMS; a full uncached run takes about 20–30 minutes. Delete `raw\obis_cache` or `raw\col_cache` to refresh OBIS or COL; about 2,900 requests, roughly an hour at the default delay.
