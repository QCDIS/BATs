---
name: protected-lists
description: Query, rebuild or extend the EU protected marine species and habitat lists in src/BAT-eu_protected_marine_lists (Habitats/Birds Directives, OSPAR, Barcelona, HELCOM; WoRMS AphiaIDs, GBIF keys, OBIS taxon ids, Catalogue of Life ids, EUNIS 2022). Use when the user asks which species/habitats are protected, wants a subset for SDM runs, needs taxon ids for another system (GBIF, OBIS, COL), adds a new source list, or needs to rebuild after a WoRMS/GBIF/OBIS/COL update.
---

# EU protected marine lists

Reference: `src/BAT-eu_protected_marine_lists/README.md` (column definitions, sources, method, coverage), `REPORT.md` (task, design decisions, build steps), `VALIDATION.md` (unresolved names, fuzzy matches, exclusions, OBIS/COL cross-checks). Background on name handling: `docs/GBIF-OBIS_WoRMS.md`.

## Query

Read the CSVs with pandas, and pass `dtype={"obis_taxon_id": "Int64", "gbif_taxon_key": "Int64", "mpaeu_taxonid": "Int64"}` so ids are not turned into floats.

- `eu_directives.csv` (1,445 taxa, **all groups, not only marine**): every name listed in HD Annexes II/IV/V, BD Annexes I/II/III and Reg. 2019/1241 Annex I, one row per name as listed (not merged on AphiaID). Annex flags are in `hd_annex_*`, `bd_annex_*` and `eu_2019_1241_annex_i`. Ids are matched by name, with synonyms resolved: `worms_accepted_aphiaid`, `obis_taxon_id`, `gbif_accepted_key`, `col_accepted_id` and `eunis_species_id`. Rebuild with `python build_eu_directives.py` (`--parse-only` = no network); method and coverage are in the README section "`eu_directives.csv`".
- `eu_protected_marine_species.csv` (406 taxa, one row per accepted AphiaID):
  - listing columns: `hd_annex`, `bd_annex_i`, `ospar`, `barcelona_annex`, `helcom_category`, `other_lists`;
  - ids: `aphiaid` (authoritative), `mpaeu_taxonid` + `has_mpaeu_sdm` + `mpaeu_license`, `gbif_taxon_key` (+ match type/confidence), `obis_taxon_id` (+ `obis_records`, `obis_xcheck`), `col_id` (+ `col_dataset`, `col_source`, `col_xcheck`).
- `eu_protected_marine_habitats.csv` (314 habitat types): `framework`, `code_original`, `priority`, `eunis_codes`, `regions`, `mpaeu_habitat_product`, and `key_species_aphiaids` / `_gbif_keys` / `_obis_ids` / `_col_ids` (`;`-separated and aligned; an empty slot means no id).

Which id to use:

| Purpose | Column |
|---|---|
| WoRMS | `aphiaid` |
| SDM BAT | `mpaeu_taxonid` (differs for 7 taxa) |
| GBIF occurrences | `gbif_taxon_key` |
| OBIS occurrences | `obis_taxon_id` (10 MISMATCH rows where OBIS's WoRMS snapshot differs) |
| Catalogue of Life | `col_id` (XR-only ids may not show on the COL portal) |

Habitats have no OBIS/COL ids of their own; only their key species do.

## Rebuild / validate

```powershell
cd C:\DockerShare\BATs\src\BAT-eu_protected_marine_lists
python -m pytest -q tests        # offline unit tests of the OBIS/COL matching (12 tests, no network)
python build_lists.py            # options: --mpaeu-csv, --delay (PROTECTED_LISTS_DELAY), --col-dataset (COL_DATASET, default 3LR), --col-xr-dataset (COL_XR_DATASET, default 3LXR)
python validate_lists.py         # rewrites VALIDATION.md; --no-s3 skips the AWS S3 spot check
```

- `build_lists.py` needs only the standard library and `openpyxl`. It exits 0 on success, 1 on an API or other error, and 2 on invalid input.
- Cached API responses live in `raw/worms_cache/`, `raw/gbif_cache/`, `raw/obis_cache/` and `raw/col_cache/`: about 5,700 files, **tracked in Git** so a rebuild is offline and reproducible.
  - Delete a cache only when the user wants that source refreshed. A rebuild then makes thousands of requests, so keep the default delay.
  - Commit the new cache files together with the CSVs, and say so in the commit message.
- The COL release is pinned in `build_log.json` (`col_releases`, currently COL26.11 / COL26.11 XR). Changing it changes the ids: say so in the summary.
- After a rebuild, compare the CSVs, `build_log.json` and `VALIDATION.md` with git. Summarise rows added or removed, changed ids, and new unresolved, fuzzy, MISMATCH or XR-only entries. Update the coverage numbers in the README if they changed.

- **The lists are copied into other BATs**: `BAT-temporal_trends/data/` and `BAT-Policy/data/`. The `eu_protected` column of `BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv` derives from them. After any rebuild, follow the `bundled-data-sync` skill.
- `mpaeu_s3_sdm_species.csv` in this folder is a copy of the SDM BAT's species list, kept for cross-referencing. Do not edit it here.

## Adding a source

1. Put the official document in `raw/`: PDF/XLSX plus extracted `.txt`, or a `_transcribed.tsv` for texts that exist only on the web. Put the version and date in the file name.
2. Record it in the README "Sources" table.
3. Extend `build_lists.py`, add or adjust unit tests in `tests/`, then rebuild and validate.
4. Keep only marine/brackish taxa (WoRMS flags). Log every exclusion and fuzzy match. Record the steps in `REPORT.md`.
