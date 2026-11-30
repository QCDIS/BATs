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

Delete `raw\worms_cache` to refresh the taxonomy from WoRMS; a full uncached run takes about 20–30 minutes.
