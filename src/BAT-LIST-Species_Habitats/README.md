# EU protected marine species and habitats: batch input for the MPA Europe SDM tool

This folder holds two CSV files of the **marine** species and habitats protected or listed in the EU and in its regional sea conventions. They are keyed so that they can be fed straight into the MPA Europe SDM analysis tool (`mpa_sdm_analysis.py`, in `..\BAT-SDM_MPAEU\`).

| File | Content |
|---|---|
| `eu_protected_marine_species.csv` | 406 marine/brackish taxa (one row per WoRMS accepted AphiaID, all sources merged), with GBIF Backbone keys, OBIS taxon ids and Catalogue of Life ids |
| `eu_protected_marine_habitats.csv` | 314 protected/threatened marine habitat types (HD Annex I, OSPAR, Barcelona, HELCOM) |
| `eu_directives.csv` | **All** 1,445 taxa (every group, not only marine) listed in the Habitats Directive Annexes II/IV/V, the Birds Directive Annexes I/II/III and Reg. (EU) 2019/1241 Annex I, with the listed names mapped to WoRMS, OBIS, GBIF, Catalogue of Life and EUNIS. See [below](#eu_directivescsv-all-species-of-the-eu-nature-directives) |
| `build_lists.py` | Regenerates both CSVs from `raw/` (with cached WoRMS responses) |
| `build_eu_directives.py` | Regenerates `eu_directives.csv` from the EUR-Lex texts in `raw/` (reuses the API clients and caches of `build_lists.py`) |
| `validate_lists.py` | Runs the checks and rewrites `VALIDATION.md` |
| `tests/test_unit.py` | Offline unit tests of the OBIS/COL matching rules (`python -m pytest -q tests`) |
| `tests/test_eu_directives.py` | Offline tests of the legal-text parsing and name cleaning of `build_eu_directives.py` |
| `export_eunis_crosswalk.R` | Exports the EUNIS 2022 ↔ Annex I crosswalk from the CRAN package (already run, output in `raw/eunis/`) |
| `VALIDATION.md` | The checks and their actual results, the unresolved names, the exclusions and the cross-checks |
| `build_log.json` | Machine-readable build log: unresolved names, fuzzy matches, expansions, exclusions |
| `REPORT.md` | The task plan, the design decisions and the detailed build steps |
| `raw/` | Every source as downloaded (PDF/XLSX/text), transcriptions of web-only texts, the WoRMS/GBIF/OBIS/COL API caches, and the EUNIS data |

Build date: 2026-11-30 (OBIS and Catalogue of Life ids added 2026-12-01). Nothing here has been pushed or published.

## Quick start

```powershell
python build_lists.py       # offline re-run uses raw/*_cache; delete a cache folder to refresh that source
```
```powershell
python validate_lists.py    # rewrites VALIDATION.md (needs pandas; the AWS CLI is used for the S3 spot check)
```

`build_lists.py` needs only the Python standard library and `openpyxl`. Pass `--mpaeu-csv PATH` if `species-details.csv` is not at `..\BIO-MPA-mpaeu_maps-main\species-details.csv`.

| Name | CLI flag | Env var | Default | Description |
|---|---|---|---|---|
| MPA Europe species list | `--mpaeu-csv` | `MPAEU_SPECIES_CSV` | `..\BIO-MPA-mpaeu_maps-main\species-details.csv` | used for `has_mpaeu_sdm` / `mpaeu_taxonid` |
| Request delay | `--delay` | `PROTECTED_LISTS_DELAY` | `0.3` | seconds before each uncached WoRMS/GBIF/OBIS/ChecklistBank request (back-off on retries) |
| COL release | `--col-dataset` | `COL_DATASET` | `3LR` | ChecklistBank alias or key of the Catalogue of Life release |
| COL XR release | `--col-xr-dataset` | `COL_XR_DATASET` | `3LXR` | COL eXtended Release, queried only when the base release has no accepted match |

Exit codes: `0` ok, `1` API or other error (an `ERROR` line on stderr), `2` invalid input (missing or malformed input file).

## Sources (official texts, with version and date)

| Key | Source | Version used | URL | Cached as |
|---|---|---|---|---|
| HD | Habitats Directive 92/43/EEC, Annexes I, II, IV, V | EUR-Lex consolidated **01992L0043-20250714** (after Dir. (EU) 2025/1237). The only change from the 2013-07-01 version is the *Canis lupus* entry (diff checked) | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:01992L0043-20250714 | `raw/hd_92-43-EEC_annexes_II_IV_V_transcribed.tsv`, `raw/hd_92-43-EEC_annex_I_marine_coastal_transcribed.tsv` |
| BD | Birds Directive 2009/147/EC, Annex I | EUR-Lex consolidated **02009L0147-20190626** | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02009L0147-20190626 | `raw/bd_2009-147-EC_annex_I_transcribed.tsv` |
| OSPAR | OSPAR List of Threatened and/or Declining Species and Habitats, Agreement 2008-06 | current text (amended 2021: Haploops habitat and kelp forests added; 2014 cod-stock naming fix) | https://www.ospar.org/documents?v=32794 | `raw/ospar_agreement_2008-06_list_current.pdf` (+ `.txt`, transcription `raw/ospar_2008-06_list_transcribed.tsv`) |
| Barcelona (species) | SPA/BD Protocol Annex II (endangered or threatened) and Annex III (exploitation regulated) | full amended annexes in **Decision IG.26/4 (COP 23, Dec 2023)** plus the amendments of **Decision IG.27/7 (COP 24, Dec 2025)**: 3 sharks and 6 sponge taxa added to Annex II; *Alopias vulpinus*, *Carcharhinus plumbeus*, *Centrophorus* spp. and *Prionace glauca* moved from III to II | https://legacy.spa-rac.org/en/decision/download/1680/… (IG.26/4) and https://legacy.spa-rac.org/en/decision/download/1888/… (IG.27/7) | `raw/barcelona_decision_IG26-4_COP23_2023.pdf`, `raw/barcelona_decision_IG27-7.pdf` |
| Barcelona (habitats) | Updated Reference List of Marine Habitat Types for the selection of sites | **Decision IG.24/7, Annex VII (COP 21, 2019)** | https://legacy.spa-rac.org/en/decision/download/79/… | `raw/barcelona_decision_IG24-7_COP21_2019.pdf` (also `raw/barcelona_habitats_reference_list_2019_en.pdf`, the Annex VI classification) |
| HELCOM (species) | HELCOM Red List II of Baltic Sea species, **2024 assessment** (report June 2025), Annexes 1–5 | official XLSX annexes; species in **CR, EN, VU** only (RE excluded) | https://helcom.fi/baltic-sea-trends/biodiversity/2024-red-list-of-species/ | `raw/helcom_rl2024/Annex-*.xlsx`, `raw/helcom_red_list_II_species_2025.pdf` |
| HELCOM (habitats) | HELCOM Red List II habitats, biotopes and biotope complexes, 2024 | official XLSX annexes (HUB codes); CR/EN/VU only | https://helcom.fi/baltic-sea-trends/biodiversity/2024-red-list-of-biotopes-habitats-and-biotope-complexes/ | `raw/helcom_rl2024/HUB_Annex-*.xlsx`, `raw/helcom_red_list_II_habitats_biotopes_2025.pdf` |
| EU 2019/1241 (optional) | Technical-measures Regulation (EU) 2019/1241, Annex I prohibited species | EUR-Lex consolidated **02019R1241-20260101** | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02019R1241-20260101 | `raw/eu_2019-1241_annex_I_prohibited_species_transcribed.tsv` |
| EUNIS | EUNIS marine habitat classification 2022 ↔ HD Annex I crosswalk (EEA data) | CRAN package `eunis.habitats` 0.1.0 (2023-07-11, CC0), which redistributes the EEA tables | https://cran.r-project.org/package=eunis.habitats | `raw/eunis/` |
| WoRMS | World Register of Marine Species REST API | queried 2026-11-30, every response cached | https://www.marinespecies.org/rest/ | `raw/worms_cache/` |
| GBIF | GBIF Backbone species-match API v1 (v2 used as a fallback), plus GBIF's copy of the WoRMS checklist (dataset `2d59e5db-57ad-41ff-97d6-11f5fb264527`) for the cross-check | queried 2026-11-30, every response cached | https://api.gbif.org/v1/species/match | `raw/gbif_cache/` |
| OBIS | OBIS API v3: `taxon/{name}`, `taxon/{id}`, `statistics?taxonid=` | queried 2026-12-01, every response cached | https://api.obis.org/v3/ | `raw/obis_cache/` |
| Catalogue of Life | ChecklistBank API: `dataset/{key}/match/nameusage`, `dataset/{key}/taxon/{id}/source`. Releases pinned in `build_log.json` (`col_releases`): base release **COL26.11** (dataset 317005, 2026-11-11, DOI 10.48580/dgzy8) and **COL26.11 XR** (dataset 317037, 2026-11-20, DOI 10.48580/dgzzc) | queried 2026-12-01, every response cached | https://api.checklistbank.org/ | `raw/col_cache/` |
| MPA Europe | species list and habitat products | `species-details.csv` (12,039 AphiaIDs); `s3://obis-maps/sdm/habitat/model=mpaeu/` | — | read in place |

**Extraction notes.**
- **EUR-Lex** blocks scripted downloads, so the Habitats Directive, Birds Directive and 2019/1241 texts were read in a browser. The relevant annexes were transcribed into the `raw/*_transcribed.tsv` files, with source and consolidation date in their headers.
- **HD Annexes II/IV/V.** Groups with no marine members were not transcribed: insects, arachnids, amphibians, lizards, snakes, terrestrial tortoises, bats, terrestrial mammal orders and land plants. All fish, molluscs, crustaceans and so on were transcribed and then filtered by WoRMS.
- **OSPAR** was transcribed from the official PDF.
- **Barcelona and HELCOM** were parsed straight from the cached decision text and the XLSX files.
- **Not covered:** the Bern Convention appendices (optional in the brief).

## Method

1. **Read all listings.** There are 794 listing entries: HD 221, BD 193, OSPAR 42, Barcelona 208, HELCOM CR/EN/VU 95, EU 2019/1241 35.
2. **Parse names.** The parser drops authors, annex symbols (`*`, `(o)`, `(V)`) and subgenera, and keeps synonyms given in parentheses as alternative names.
3. **Resolve each name with WoRMS** `AphiaRecordsByMatchNames`, then map it to the **accepted AphiaID**. Infraspecific taxa and populations are mapped to their species, with the listed unit recorded in `notes`.
   - Fuzzy matches are accepted only when the genus is ≥0.85 similar and the epithet ≥0.8 similar. This rejected, for example, *Sylvia sarda* → the polychaete *Syllis sardai*.
   - Three names were corrected through an explicit, flagged alias: *Lithothamnium coralloides* (historical spelling), *Geodia hydronium* → *Geodia cydonium* (**UNCERTAIN**, printed name not in WoRMS), and HELCOM's *Amblyrayes radiata* → *Amblyraja radiata*.
4. **Apply the marine filter.** A taxon is kept only if WoRMS flags its accepted record `isMarine=1` or `isBrackish=1`. The Saimaa ringed seal (*Phoca hispida saimensis*, a freshwater lake endemic) is excluded explicitly, because WoRMS has no record for the subspecies.
5. **Handle higher-taxon listings.**
   - Where the legal text covers **all** species (for example "CETACEA – All species", "Phocidae – all species not in Annex IV", "Alosa spp.", "Centrophorus spp.", "Rhinobatidae"), the taxon is expanded to the WoRMS accepted marine species that have a WoRMS distribution record in European seas or EU/EEA EEZs. Each such row says so in `notes`.
   - "*sp. plur.*" listings (*Aplysina*, *Tethya*, *Antipathes*) do not say "all species". They are kept at genus rank and flagged, and have no SDM.
   - *Cystoseira* is expanded to the current WoRMS genus only. Species moved to *Ericaria*/*Gongolaria* are flagged for manual review.
6. **Merge by AphiaID.** All sources for the same accepted taxon go into one row.
7. **Link to MPA Europe.**
   - `has_mpaeu_sdm` checks `species-details.csv` against the accepted AphiaID, its WoRMS synonyms and the matched names.
   - When MPA Europe uses a different (non-accepted) AphiaID, that ID goes in the extra column **`mpaeu_taxonid`**. This applies to 7 taxa, for example *Zostera marina* 495077 → 145795 and *Boreolithothamnion corallioides* 1871796 → 145165.
8. **Build the habitats.**
   - HD Annex I covers 11xx, 12xx and 8330.
   - OSPAR has 18 habitats. Barcelona has 267 Reference List entries (all levels). HELCOM has 15 CR/EN/VU benthic, pelagic and biotope-complex units.
   - The EUNIS 2022 crosswalk is filled for HD Annex I (top-level codes only). For Barcelona codes, the EUNIS level-3 parent is derived from the code structure (MB2.54 → MB25) and checked against the EUNIS 2022 list.
   - No EUNIS crosswalk was available here for OSPAR (Agreement 2008-07 gives EUNIS 2004 codes) or for the HELCOM HUB codes. Those fields are left empty, with a note.

9. **Match to GBIF.** The accepted WoRMS name of every species row and habitat key species is matched with `GET https://api.gbif.org/v1/species/match?name=…&kingdom=…&phylum=…&rank=…&strict=true`.
   - Kingdom, phylum and rank come from WoRMS and are passed to disambiguate homonyms. If there is no match, the query is retried with kingdom only, and this is noted. v2 is used if v1 is unavailable.
   - A synonym match uses its `acceptedUsageKey`.
   - Keys are written only for EXACT matches, or FUZZY matches with confidence ≥ 90. NONE, HIGHERRANK and low-confidence FUZZY matches are left empty.
   - **Cross-check.** WoRMS' `AphiaExternalIDByAphiaID` has no `gbif` type (it returns HTTP 400), so the check runs the other way. GBIF's own copy of the WoRMS checklist is looked up by WoRMS LSID, and its backbone `nubKey` (resolved to the accepted key) is compared with the matched key. Mismatches, and links for rows left empty, go into `notes`.

10. **Match to OBIS and the Catalogue of Life** (accepted WoRMS name of every species row and habitat key species).
    - **OBIS**: `GET https://api.obis.org/v3/taxon/{name}`. Among several results, the one whose accepted id is the AphiaID wins. An unaccepted OBIS name gives its `acceptedNameUsageID` (`SYNONYM`). If the name is unknown, `GET /v3/taxon/{aphiaid}` is tried (`BY_ID`). The record count comes from `GET /v3/statistics?taxonid=`. Because OBIS uses WoRMS as its backbone, the id should equal `aphiaid`; any difference is `obis_xcheck = MISMATCH`. The `aphiaid` column stays authoritative.
    - **Catalogue of Life**: ChecklistBank `GET /dataset/{key}/match/nameusage` with the accepted name, the WoRMS authority, rank and kingdom. If needed it is retried without kingdom, then against the COL eXtended Release. Only `exact`, `variant` and `canonical` matches give an id, and a synonym resolves to its accepted parent. The aliases `3LR`/`3LXR` are resolved once to numeric release keys; these are cached and recorded in `build_log.json`, so the build stays pinned to one release.
    - **Cross-check**: COL has no WoRMS or GBIF cross-reference field, so the check uses COL's provenance (`GET /dataset/{key}/taxon/{id}/source`). For WoRMS-hosted sources (WoRMS and its global species databases) the source id must be the AphiaID or a WoRMS synonym of it. For ITIS, AlgaeBase and FishBase sources it must equal the external id that WoRMS stores for the AphiaID (`AphiaExternalIDByAphiaID?type=tsn|algaebase|fishbase`). Other sources (WCVP, UKSI, ReptileDB, …) are reported as `no cross-reference`.
    - **Habitats**: OBIS and COL hold **taxa only**. They have no identifiers for habitat types, Natura 2000/EUNIS codes or phytosociological units such as *Posidonion oceanicae*. Habitat rows therefore get OBIS/COL ids **only for their key species** (`key_species_obis_ids`, `key_species_col_ids`, aligned with `key_species_aphiaids`), and no id is invented for the habitat itself.

## Column definitions

### `eu_protected_marine_species.csv`

| Column | Meaning |
|---|---|
| `aphiaid` | int, WoRMS **accepted** AphiaID (unique). 3 rows are genera (*Aplysina*, *Tethya*, *Antipathes*) |
| `scientific_name` | accepted WoRMS name |
| `name_as_listed` | every name as printed in the sources, joined with ` \| ` |
| `common_name_en` | English name from the listing source (OSPAR, HELCOM, 2019/1241), otherwise the first WoRMS English vernacular; empty for 89 taxa |
| `kingdom`…`family` | WoRMS classification of the accepted name |
| `group` | mammal / bird / fish / reptile / invertebrate / algae / plant |
| `hd_annex` | Habitats Directive annexes, e.g. `II;IV` |
| `bd_annex_i` | bool, Birds Directive Annex I |
| `ospar` | bool, OSPAR List (regions in `notes`) |
| `barcelona_annex` | `II` or `III` (SPA/BD Protocol, as amended in 2025) |
| `helcom_category` | HELCOM 2024 category (`CR`/`EN`/`VU`); the worst category across assessment units (units in `notes`) |
| `other_lists` | `EU 2019/1241 Annex I (prohibited)` |
| `has_mpaeu_sdm` | bool, the taxon is in MPA Europe `species-details.csv` |
| `mpaeu_license` | that file's `possibleLicense` (all 333 matches are `CC-BY-NC`) |
| `sources` | source labels with versions, joined with ` \| ` |
| `notes` | qualifiers (populations, subspecies, regions, reservations), synonym mapping, expansion method and flags |
| `mpaeu_taxonid` | **extra column**: the taxonid under which the SDM is published on S3. It equals `aphiaid` except for 7 taxa |
| `gbif_taxon_key` | int, GBIF Backbone key of the **accepted** usage. When GBIF matched a synonym, this is the `acceptedUsageKey`. Empty for NONE or HIGHERRANK matches and for FUZZY matches with confidence < 90. Read it with `pd.read_csv(..., dtype={"gbif_taxon_key": "Int64"})` to keep integers alongside the empty values |
| `gbif_scientific_name` | GBIF name of that accepted usage (with authorship) |
| `gbif_rank` | GBIF rank of that usage (`SPECIES`, `GENUS`, …) |
| `gbif_match_type` | `EXACT` / `FUZZY` / `HIGHERRANK` / `NONE`, as returned by the GBIF species-match API |
| `gbif_confidence` | GBIF match confidence (0–100) |
| `obis_taxon_id` | int, OBIS taxonID of the accepted usage, looked up by the accepted WoRMS name (`GET https://api.obis.org/v3/taxon/{name}`). OBIS uses WoRMS as its backbone, so this is an AphiaID and normally equals `aphiaid`. When OBIS lists the name as unaccepted, its `acceptedNameUsageID` is used. Empty when OBIS has no taxon for the name or the AphiaID (OBIS indexes only taxa with occurrence records). Read with `dtype={"obis_taxon_id": "Int64"}` |
| `obis_scientific_name` | OBIS name of that taxon (no authorship) |
| `obis_match_type` | `EXACT` (name found and accepted in OBIS), `SYNONYM` (name found but unaccepted in OBIS; accepted id used), `BY_ID` (name not found, `GET /v3/taxon/{aphiaid}` found), `NONE` |
| `obis_records` | int, number of OBIS occurrence records for `obis_taxon_id`, children included (`GET /v3/statistics?taxonid=`), at query time |
| `obis_xcheck` | `agrees` (`obis_taxon_id` = `aphiaid`), `MISMATCH` (OBIS's WoRMS snapshot treats the name differently: review, details in `notes`), `no OBIS taxon` |
| `col_id` | Catalogue of Life identifier (alphanumeric, e.g. `77C9R`) of the **accepted** usage. Matched with ChecklistBank `GET /dataset/{key}/match/nameusage?q=<accepted name>&authorship=<WoRMS authority>&rank=…&kingdom=…`; retried without kingdom, then against COL XR. A synonym match uses its accepted parent. Filled only for `exact`, `variant` or `canonical` matches. The same id resolves at `https://www.catalogueoflife.org/data/taxon/<col_id>` (base-release ids) |
| `col_scientific_name` | COL name of that accepted usage, with authorship |
| `col_rank` | COL rank (`species`, `genus`, …) |
| `col_match_type` | ChecklistBank match type: `exact`, `variant` (orthographic/authorship variant, e.g. *Zostera noltei* → *Z. noltii*), `canonical`, `ambiguous`, `higherrank`, `unsupported`, `none` |
| `col_dataset` | COL release that gave the id: `COL26.11` (base) or `COL26.11 XR` (eXtended Release, only when the base release had no accepted match). Empty when `col_id` is empty |
| `col_source` | the COL source dataset the taxon comes from (`ITIS`, `WoRMS …`, `WCVP`, `AlgaeBase`, …), from `GET /dataset/{key}/taxon/{id}/source` |
| `col_xcheck` | provenance cross-check against WoRMS. `agrees (WoRMS AphiaID)`: the COL record comes from a WoRMS-hosted source whose id equals `aphiaid`; `agrees (WoRMS synonym)`: it equals a WoRMS synonym of `aphiaid`; `agrees (ITIS tsn)` / `agrees (AlgaeBase algaebase)` / `agrees (FishBase fishbase)`: the source id equals the external id WoRMS stores for the AphiaID; `MISMATCH`: they differ (details in `notes`); `no WoRMS <type> id`: WoRMS stores no such external id; `no cross-reference`: the source (e.g. WCVP) cannot be linked to WoRMS; `no COL id` |

### `eu_protected_marine_habitats.csv`

| Column | Meaning |
|---|---|
| `habitat_id` | `HD1110`…, `OSPAR_01`…`OSPAR_18` (numbered in the order of the official list), `BARC_<code>` (e.g. `BARC_MB2.54`), `HELCOM_<HUB code>` or `HELCOM_BC<Annex I code>` for biotope complexes |
| `name` | as printed |
| `framework` | `HD Annex I` / `OSPAR` / `Barcelona` / `HELCOM` |
| `code_original` | Natura 2000 code, OSPAR name, Barcelona code or HUB code |
| `priority` | bool, HD priority type (`*`): 1120, 1150 |
| `eunis_codes` | EUNIS marine 2022 codes, separated by `;` (see Method) |
| `regions` | sea or region scope |
| `mpaeu_habitat_product` | one or more of `seagrass`, `kelp`, `corals`, `bivalves_beds`, `maerl`, `polychaete_reefs` (verified with `aws s3 ls --no-sign-request s3://obis-maps/sdm/habitat/model=mpaeu/`). `notes` says whether the match is `direct` or `partial` |
| `key_species_aphiaids` | accepted AphiaIDs, separated by `;`. They are the taxa named in the habitat name or definition (e.g. *Posidonia oceanica* for 1120). Otherwise, for a direct product match, the taxa the MPA Europe product is stacked from |
| `key_species_gbif_keys` | GBIF Backbone keys for those taxa, **in the same order** and separated by `;`. A slot is empty (e.g. `123;;456`) when GBIF gave no accepted match, using the same rules as `gbif_taxon_key` |
| `key_species_obis_ids` | OBIS taxon ids for those taxa, same order and same empty-slot convention, same rules as `obis_taxon_id` |
| `key_species_col_ids` | Catalogue of Life ids for those taxa, same order and same empty-slot convention, same rules as `col_id` |
| `sources`, `notes` | as above |

**Product mapping rule.** The six products are stacked from these taxa (from `codes/post_habitat.R`):

| Product | Stacked from |
|---|---|
| seagrass | *Posidonia oceanica*, *Cymodocea nodosa*, *Zostera marina* |
| kelp | *Laminaria hyperborea*, *L. ochroleuca*, *L. digitata*, *Saccharina latissima*, *Saccorhiza polyschides* |
| corals | *Desmophyllum pertusum*, *Madrepora oculata*, *Solenosmilia variabilis* |
| bivalves_beds | *Mytilus edulis*, *M. galloprovincialis*, *Modiolus modiolus*, *Ostrea edulis* |
| maerl | *Lithothamnion corallioides*, *L. glaciale*, *Phymatolithon calcareum* |
| polychaete_reefs | *Sabellaria alveolata*, *S. spinulosa* |

A habitat is mapped only when its name names those structuring taxa, or the habitat type itself (e.g. "Maerl beds", "Kelp forests").

The mapping is interpretive in two places, both flagged `partial` in `notes`:
- HD 1170 "Reefs" is mapped to corals, bivalves_beds, polychaete_reefs and kelp.
- OSPAR "Coral gardens" is mapped to corals.

## Coverage

| List | Species rows | With MPA Europe SDM |
|---|---|---|
| Habitats Directive (`hd_annex`) | 98 | 77 |
| Birds Directive Annex I (`bd_annex_i`) | 60 | 57 |
| OSPAR (`ospar`) | 42 | 41 |
| Barcelona Annex II/III (`barcelona_annex`) | 211 (II: 180, III: 31) | 171 |
| HELCOM CR/EN/VU (`helcom_category`) | 86 (CR 14, EN 23, VU 49) | 83 |
| EU 2019/1241 Annex I (`other_lists`) | 33 | 21 |
| **All (merged, unique AphiaIDs)** | **406** | **333** |

By group: invertebrate 131, fish 111, bird 78, mammal 50, algae 25, reptile 6, plant 5.

Habitats: HD Annex I 14 (2 mapped to a product), OSPAR 18 (10 mapped), Barcelona 267 (32 mapped), HELCOM 15 (3 mapped).

**GBIF Backbone keys.**
- Species: 402 of 406 rows have a `gbif_taxon_key` (EXACT 401, FUZZY 1). Four are empty:
  - *Boreolithothamnion corallioides*, *Lithophyllum woelkerlingii* and *Titanoderma trochanter*: NONE, not in the GBIF Backbone under these names.
  - the genus *Tethya*: HIGHERRANK. GBIF's WoRMS checklist links it to key 2247747, which is recorded in `notes`.
- Cross-check against GBIF's WoRMS-checklist link: 377 agree, 0 disagree among the filled keys, and 28 AphiaIDs have no link in that checklist.
- Habitats: 276 of 301 key-species slots have a GBIF key. The 25 empty slots cover 8 taxa: the genera *Alcyonium*, *Axinella* and *Cliona* (HIGHERRANK), plus the *Boreolithothamnion* maerl species and three others (NONE). They are listed in VALIDATION.md.

**OBIS taxon ids** (queried 2026-12-01).
- Species: 404 of 406 rows have an `obis_taxon_id` (EXACT 392, SYNONYM 12). Two are not in OBIS at all: *Boreolithothamnion corallioides* and *Felicinia spathulata* (recent WoRMS combinations).
- Cross-check: 394 agree with `aphiaid`, and 10 are MISMATCH. In all 10, OBIS treats the current WoRMS accepted name as unaccepted: six *Acipenser* species → *Huso*, *A. huso* → *Huso huso*, *Thalasseus sandvicensis*/*bengalensis* → *Sterna*, and *Zostera noltei* → *Nanozostera noltei*. Live WoRMS (checked 2026-12-01) still accepts all of them, so OBIS's taxonomic snapshot differs from WoRMS here. Use `aphiaid` for WoRMS and `obis_taxon_id` to query OBIS occurrences.
- 71 rows with an OBIS id have fewer than 100 OBIS records. *Antipathes fragilis* is indexed with 0 records.
- Habitats: 297 of 302 key-species slots have an OBIS id.

**Catalogue of Life ids** (COL26.11, with COL26.11 XR as fallback).
- Species: 397 of 406 rows have a `col_id`: 378 from the base release and 19 only in XR (mostly Mediterranean algae, plus *Phalacrocorax pygmaeus*, *Megabalanus azoricus* and *Pachylasma giganteum*). Match types: exact 367, variant 30, higherrank 9. In 5 rows the match was to a COL synonym, and the accepted id was used.
- The 9 empty rows are all algae where COL knows only the genus (higherrank): *Boreolithothamnion corallioides*, *Cystoseira crinitophylla*, *C. pelagosae*, *Laminaria rodriguezii*, *Felicinia spathulata*, *Ptilophora dentata*, *Sphaerococcus rhizophylloides*, *Lithophyllum woelkerlingii* and *Titanoderma trochanter*.
- Provenance cross-check: 370 agree (233 WoRMS AphiaID, 137 ITIS TSN). 19 have no cross-reference (WCVP, UKSI, Artsnavnebasen, ReptileDB, …), and 4 ITIS-sourced birds have no TSN in WoRMS.
- 4 rows are MISMATCH: *Oceanodroma leucorhoa*, *Phalacrocorax pygmaeus*, *Philomachus pugnax* and *Larus audouinii*. In each, COL (from ITIS) accepts another genus (*Hydrobates*, *Microcarbo*, *Calidris*, *Ichthyaetus*), whose TSN differs from the TSN WoRMS stores for the older name. These are taxonomic disagreements, not wrong matches.
- Habitats: 295 of 302 key-species slots have a COL id.

**Unresolved names.** 62 distinct listed names had no WoRMS match: 55 land birds of BD Annex I and 7 land or freshwater molluscs of HD Annex II/IV. None of them is a marine taxon. A further 227 listing entries resolved to taxa that WoRMS does not flag as marine or brackish (freshwater fish, land birds, terrestrial snails) and were excluded. Every name is listed in `VALIDATION.md`.

## How to feed the lists to the SDM tool

`mpa_sdm_analysis.py` takes `--taxonid` (env `MPA_TAXONID`), `--model`, `--scenario`, `--decade`, `--aoi`, `--mask`, `--threshold` and `--output-dir`. Loop over the rows with `has_mpaeu_sdm == True` and pass **`mpaeu_taxonid`** as the taxonid. It equals `aphiaid` for all but 7 taxa, and is the ID that exists on S3.

```python
import subprocess, pandas as pd
sp = pd.read_csv("eu_protected_marine_species.csv")
todo = sp[sp["has_mpaeu_sdm"]]
# optional subsets, e.g. only Habitats Directive species: todo = todo[todo["hd_annex"].notna()]
for r in todo.itertuples():
    tid = int(r.mpaeu_taxonid)
    for scen, dec in [("current", None), ("ssp245", "dec50"), ("ssp245", "dec100")]:
        cmd = ["python", r"..\BAT-SDM_MPAEU\mpa_sdm_analysis.py", "--taxonid", str(tid),
               "--scenario", scen, "--aoi", "europe", "--output-dir", f"out/{tid}_{scen}_{dec or 'now'}"]
        if dec:
            cmd += ["--decade", dec]
        subprocess.run(cmd, check=False)
```

The same loop works in PowerShell with `Import-Csv` and `Where-Object { $_.has_mpaeu_sdm -eq 'True' }`.

For licensing, all 333 linked SDMs are `CC-BY-NC` in `species-details.csv`. Keep `mpaeu_license` with your outputs.

**Habitat runs.** The tool analyses species COGs only. The six habitat products are separate stacked rasters on S3: `s3://obis-maps/sdm/habitat/model=mpaeu/habitat=<product>_model=mpaeu_scen=<current|sspXXX_decYY>_th=<p10|mss>_type=<const|std>_what=<continuous|binary>_cog.tif`. To run per habitat, take the distinct `mpaeu_habitat_product` values (split on `;`) from `eu_protected_marine_habitats.csv`. You can then do either of the following:
- read those rasters directly, or
- run the species tool over that habitat's `key_species_aphiaids` (map each ID to `mpaeu_taxonid` through the species CSV, or `species-details.csv`).

```python
hb = pd.read_csv("eu_protected_marine_habitats.csv")
products = sorted({p for v in hb["mpaeu_habitat_product"].dropna() for p in v.split(";")})
```

## `eu_directives.csv`: all species of the EU nature directives

`build_eu_directives.py` lists **every** taxon in the EU nature directives, terrestrial and freshwater as well as marine, and maps the names to five registries. Unlike `eu_protected_marine_species.csv`, it keeps the names as the acts print them. It does not filter to marine taxa, and it does not merge rows on a WoRMS AphiaID.

```powershell
python build_eu_directives.py               # offline when raw/*_cache already holds the answers
```
```powershell
python build_eu_directives.py --parse-only  # parse the legal texts only and print the listings (no network)
```

Options: `--out` / `EU_DIRECTIVES_CSV` (default `eu_directives.csv`) and `--delay` / `PROTECTED_LISTS_DELAY`. The exit codes are the same as for `build_lists.py`.

**Sources** (in `raw/`):

| Act | Annexes | File |
|---|---|---|
| Habitats Directive 92/43/EEC, consolidated 2025-07-14 | II, IV, V (animals and plants) | `hd_92-43-EEC_consolidated_2025-07-14_eurlex.txt` (full EUR-Lex page text, saved 2026-12-02) |
| Birds Directive 2009/147/EC, consolidated 2019-06-26 | I, II (parts A/B), III (parts A/B) | `bd_2009-147-EC_consolidated_2019-06-26_eurlex.txt` (idem) |
| Regulation (EU) 2019/1241, consolidated 2026-01-01 | Annex I, prohibited species | `eu_2019-1241_annex_I_prohibited_species_transcribed.tsv` (shared with `build_lists.py`) |

The Habitats and Birds Directives are the only EU directives with species annexes; the MSFD and the WFD list none. Reg. 2019/1241 is included as the EU fisheries act that protects named species. The EU Wildlife Trade Regulation (CITES annexes) and the Invasive Alien Species Union list are **not** included.

**Rules applied when reading the annexes**

- The Annex II symbols are read as the preamble defines them: `*` = priority species, `(o)` = Annex II only, `(V)` = also in Annex V.
- Annex IV(b) says it contains all Annex II(b) plants. Annex II(b) plants without `(o)`/`(V)` are therefore flagged Annex IV.
- Higher taxa stay **one row at their own rank** and are not expanded to species: CETACEA, MICROCHIROPTERA, Gliridae, Phocidae/Acipenseridae "not in Annex IV", *Alosa*/*Barbus*/*Coregonus*/*Zingel*/*Eudontomyzon*/*Phoxinellus*/*Sphagnum*/*Lycopodium* spp., *Cladonia* subg. *Cladina*, Rhinobatidae and *Palinurus*.
- Subspecies are looked up as subspecies and are **not** given the ids of their species.

**How names are mapped.** Each registry is queried with the listed name. If that fails, the old names printed in parentheses are tried. Synonyms are then resolved to that registry's accepted name.

| Registry | Method |
|---|---|
| WoRMS | `AphiaRecordsByMatchNames` (marine_only=false). A non-exact match must agree with the act on kingdom and on the number of name parts, with genus ≥ 0.9 and epithets ≥ 0.8 similar. |
| OBIS | `/v3/taxon/{accepted AphiaID}` plus the record count. No AphiaID means no OBIS id. |
| GBIF | Backbone `/v1/species/match` (strict, kingdom hint). Homonyms are retried with the authorship printed in the act, then the v2 match API is tried. FUZZY matches are accepted at ≥ 90. |
| COL | ChecklistBank `match/nameusage` on COL26.11 (homonyms retried with the printed authorship), then COL26.11 XR. |
| EUNIS | Offline lookup of the canonical name in the EUNIS species checklist (`raw/eunis_species/`, EEA DwC-A of 2010). Links go to `https://eunis.eea.europa.eu/species/{id}`. |

**Columns:**

| Group | Columns |
|---|---|
| Listing | `scientific_name`, `authorship_as_printed`, `rank_listed`, `names_as_printed`, `group_as_printed`, `kingdom` |
| Habitats Directive | `hd_annex_ii`, `hd_annex_iv`, `hd_annex_v`, `hd_priority`, `hd_symbol`, `hd_macaronesia` |
| Birds Directive | `bd_annex_i`, `bd_annex_ii` (`IIA`/`IIB`), `bd_annex_iii` (`IIIA`/`IIIB`) |
| Reg. 2019/1241 and summary | `eu_2019_1241_annex_i` (item, common name, area), `acts` |
| WoRMS | `worms_aphiaid` (matched record), `worms_scientific_name`, `worms_status`, `worms_match_type`, `worms_accepted_aphiaid`, `worms_accepted_name`, `worms_rank`, `worms_environment` (marine;brackish;freshwater;terrestrial) |
| OBIS | `obis_taxon_id`, `obis_scientific_name`, `obis_records` |
| GBIF | `gbif_usage_key`, `gbif_scientific_name`, `gbif_match_type`, `gbif_confidence`, `gbif_status`, `gbif_accepted_key`, `gbif_accepted_name`, `gbif_kingdom` … `gbif_family` |
| COL | `col_id`, `col_scientific_name`, `col_match_type`, `col_status`, `col_accepted_id`, `col_accepted_name`, `col_dataset` |
| EUNIS | `eunis_species_id`, `eunis_scientific_name`, `eunis_valid_name`, `eunis_url` |
| Remarks | `listing_qualifiers` (population restrictions printed in the act), `notes` (alternative names used, non-exact matches marked "(check)", XR-only COL ids) |

Use the `*_accepted_*` columns to join with other data; the matched record can be a synonym.

**Coverage** (build of 2026-12-02): 1,445 taxa from 1,694 listings.

- By act:
  - Habitats Directive: 1,147 taxa (Annex II 903, Annex IV 931, Annex V 85; 257 priority).
  - Birds Directive: 271 taxa (Annex I 193, Annex II 83, Annex III 28).
  - Reg. 2019/1241: 34 taxa.
- By rank: 1,318 species, 111 subspecies, 16 higher taxa.

| Registry | Animals (767) | Plants (677) | Fungi (1) | All |
|---|---|---|---|---|
| WoRMS accepted AphiaID | 408 | 107 | 1 | 516 |
| OBIS taxon id | 408 | 106 | 1 | 515 |
| GBIF accepted key | 761 | 673 | 1 | 1,435 |
| COL accepted id | 757 | 657 | 0 | 1,414 (60 from XR) |
| EUNIS species id | 750 | 675 | 0 | 1,425 |

WoRMS and OBIS cover mainly marine, brackish and freshwater taxa, so most terrestrial plants and insects have no id there; this is expected. 162 taxa are marine or brackish according to WoRMS.

GBIF matches: 1,377 EXACT, 42 FUZZY and 16 VARIANT. These are mostly spelling variants in the acts, e.g. *Vipera seoanni* → *seoanei* and *Telescopus falax* → *fallax*, and are flagged "(check)" in `notes`.

Names without a GBIF key: *Catopta thrips*, *Proterebia afra dalmata*, *Rhynchosinapis erucastrum* subsp. *cintrana*, Microchiroptera, *Stellio stellio*, *Coluber caspius*, *Erebia sudetica*, *Scrophularia berminii* and two plant autonyms.

**Limitations**

- The EUNIS checklist is the 2010 export: names described or renamed since then have no EUNIS id.
- The rows are the taxa as listed, not current taxonomy. One accepted taxon can appear in several rows: an old name plus a subspecies, or a name listed in two acts under different spellings. Group on `gbif_accepted_key` or `worms_accepted_aphiaid` if you need one row per accepted taxon.
- The population qualifiers ("except the Finnish populations", "only in fresh water") are kept as text in `listing_qualifiers`. They decide where a listing applies legally; read them before using the annex flags.

## Known limitations and flags

- **The "European" filter for expanded higher taxa** is based on WoRMS distribution records. It keeps some vagrants (e.g. *Mesoplodon hectori*) and can miss species without a European record (e.g. *Kogia sima*). `VALIDATION.md` lists what was left out, including species MPA Europe models anyway.
- **Populations and subspecies** are credited to the species: OSPAR cod in Regions II/III, the Iberian guillemot, *Larus fuscus fuscus*, *Pusa hispida botnica*, and the "only in fresh water" qualifier on *Salmo salar*. Always read `notes` before using `hd_annex` or `ospar` legally.
- **Barcelona IG.27/7 (Dec 2025)** amendments are included as adopted. Reservations (Tunisia, Libya; the EU on *Myliobatis aquila*) are in `notes`. Entry into force follows the Protocol's procedure.
- **Bern Convention** appendices are not included. HELCOM 2013 categories and the RE category are not used.
- **WoRMS cross-check.** WoRMS' own "Habitats Directive Annex" attribute listing could only be fetched partly (HTTP 500 on page 2). See `VALIDATION.md`.
- **OBIS and COL are snapshots.** `obis_records` and the OBIS/COL ids reflect the cached responses of 2026-12-01 and the pinned COL releases. Delete `raw/obis_cache` or `raw/col_cache` to refresh them; `COL_DATASET` can pin another release. COL XR ids may not appear on the catalogueoflife.org portal, which shows the base release.

## References

- WoRMS Editorial Board (2026). *World Register of Marine Species*. https://www.marinespecies.org, doi:10.14284/170. REST API: https://www.marinespecies.org/rest/
- GBIF Secretariat (2023). *GBIF Backbone Taxonomy*. Checklist dataset, doi:10.15468/39omei. Species API: https://techdocs.gbif.org/en/openapi/v1/species
- OBIS (2026). *Ocean Biodiversity Information System*. Intergovernmental Oceanographic Commission of UNESCO. https://obis.org. API v3: https://api.obis.org/ ; taxonomic matching: https://manual.obis.org/name_matching.html
- Bánki, O., Roskov, Y., Döring, M., Ower, G., Hernández Robles, D. R., Plata Corredor, C. A., et al. (2026). *Catalogue of Life* (Version 2026-11-11). Catalogue of Life Foundation, Amsterdam, Netherlands. https://doi.org/10.48580/dgzy8
- Bánki, O., Roskov, Y., Döring, M., Ower, G., Hernández Robles, D. R., Plata Corredor, C. A., et al. (2026). *Catalogue of Life* (2026-11-20 XR). Catalogue of Life Foundation, Amsterdam, Netherlands. https://doi.org/10.48580/dgzzc
- ChecklistBank API (Catalogue of Life): https://api.checklistbank.org/ (name matching: `/dataset/{key}/match/nameusage`)
- Council Directive 92/43/EEC (Habitats Directive), consolidated 01992L0043-20250714. https://eur-lex.europa.eu/eli/dir/1992/43/oj
- Directive 2009/147/EC (Birds Directive), consolidated 02009L0147-20190626. https://eur-lex.europa.eu/eli/dir/2009/147/oj
- OSPAR Commission. *OSPAR List of Threatened and/or Declining Species and Habitats* (Agreement 2008-06, as amended 2021). https://www.ospar.org/documents?v=32794
- UNEP/MAP SPA/RAC. *Protocol concerning Specially Protected Areas and Biological Diversity in the Mediterranean*, Annexes II and III (Decisions IG.26/4, 2023 and IG.27/7, 2025); Reference List of Marine Habitat Types (Decision IG.24/7, 2019). https://www.rac-spa.org
- HELCOM (2025). *HELCOM Red List II of Baltic Sea species and of habitats/biotopes* (2024 assessment). Baltic Sea Environment Proceedings. https://helcom.fi
- Regulation (EU) 2019/1241 (technical measures), consolidated 02019R1241-20260101. https://eur-lex.europa.eu/eli/reg/2019/1241/oj
- EEA. *EUNIS marine habitat classification 2022* and crosswalks, via R package `eunis.habitats` 0.1.0 (CRAN, CC0). https://cran.r-project.org/package=eunis.habitats
- MPA Europe project. Species distribution models and habitat products, `s3://obis-maps/sdm/`. https://mpa-europe.eu
- Background on GBIF/OBIS/WoRMS identifiers in this repository: `docs/GBIF-OBIS_WoRMS.md`.
