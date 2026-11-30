---
name: protected-lists
description: Query, rebuild or extend the EU protected marine species and habitat lists in src/BAT-eu_protected_marine_lists (Habitats/Birds Directives, OSPAR, Barcelona, HELCOM; WoRMS AphiaIDs, GBIF keys, EUNIS 2022). Use when the user asks which species/habitats are protected, wants a subset for SDM runs, adds a new source list, or needs to rebuild after a WoRMS/GBIF update.
---

# EU protected marine lists

Reference: `src/BAT-eu_protected_marine_lists/README.md` (column definitions, sources, coverage), `IMPLEMENTATION_PLAN.md` (design decisions), `VALIDATION.md` (unresolved names, fuzzy matches, exclusions). Background on name handling: `docs/GBIF-OBIS_WoRMS.md`.

## Query

Read the CSVs with pandas: `eu_protected_marine_species.csv` (406 taxa, one row per accepted AphiaID) and `eu_protected_marine_habitats.csv` (314 habitat types). Useful columns: `aphiaid`, `mpaeu_taxonid`, `has_mpaeu_sdm`, `hd_annex`, GBIF keys, `mpaeu_license`; for habitats `mpaeu_habitat_product`, `key_species_aphiaids` (`;`-separated). Check exact column names in the CSV header before filtering. Use `mpaeu_taxonid` (not `aphiaid`) when feeding the SDM BAT.

## Rebuild / validate

```powershell
cd C:\DockerShare\BATs\src\BAT-eu_protected_marine_lists
python build_lists.py
python validate_lists.py
```

- `build_lists.py` needs only the standard library + `openpyxl`; it reuses `raw/worms_cache/` and `raw/gbif_cache/` (git-ignored). Delete a cache only when the user wants fresh taxonomy — that triggers thousands of API calls; be polite to WoRMS/GBIF.
- `validate_lists.py` rewrites `VALIDATION.md`; review the diff of the CSVs, `build_log.json` and `VALIDATION.md` and summarise changes (rows added/removed, new unresolved/fuzzy names).

## Adding a source

Put the official document in `raw/` (PDF/XLSX + extracted `.txt`, or a `_transcribed.tsv` for web-only texts) with version and date in the filename, record it in the README "Sources" table, extend `build_lists.py`, rebuild, validate. Keep only marine/brackish taxa (WoRMS flags) and log every exclusion and fuzzy match.
