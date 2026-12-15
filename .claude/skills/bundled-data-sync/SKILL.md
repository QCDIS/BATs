---
name: bundled-data-sync
description: Keep the copies of shared reference lists in sync across BATs (EU protected species/habitat lists, MPA Europe SDM species list) after one of them is rebuilt, and check for drift. Use after running build_lists.py or build_species_list.py, before rebuilding Docker images that bundle these lists, or when results from two BATs disagree about which species are protected or modelled.
---

# Sync the bundled reference lists

The BATs share lists by **copying** them into each folder, so Docker images stay self-contained. A rebuild of the source does not update the copies.

| Source (edit/rebuild here) | Built by | Copies |
|---|---|---|
| `src/BAT-LIST-Species_Habitats/eu_protected_marine_species.csv` | `build_lists.py` | `src/BAT-temporal_trends/data/`, `src/BAT-Policy/data/`, `src/BAT-CAPTAIN/data/`, `src/BAT-Viewer/data/` |
| `src/BAT-LIST-Species_Habitats/eu_protected_marine_habitats.csv` | `build_lists.py` | `src/BAT-Policy/data/`, `src/BAT-Viewer/data/` |
| `src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv` | `build_species_list.py` (≈7 min, STAC cache) | `src/BAT-Policy/data/`, `src/BAT-LIST-Species_Habitats/mpaeu_s3_sdm_species.csv` |
| `src/BAT-SDM_MPAEU/data/species-details.csv` | copied from `src/BIO-MPA-mpaeu_maps-main/` | used by `build_lists.py` via `--mpaeu-csv` |

The `eu_protected` column of `mpaeu_sdm_species.csv` is derived from the protected species list. After a protected-list rebuild, re-run `build_species_list.py` before copying.

## Check for drift

```bash
cd /c/DockerShare/BATs/src
L=BAT-LIST-Species_Habitats; S=BAT-SDM_MPAEU/data
for p in "$L/eu_protected_marine_species.csv BAT-temporal_trends/data/eu_protected_marine_species.csv" \
         "$L/eu_protected_marine_species.csv BAT-Policy/data/eu_protected_marine_species.csv" \
         "$L/eu_protected_marine_species.csv BAT-CAPTAIN/data/eu_protected_marine_species.csv" \
         "$L/eu_protected_marine_species.csv BAT-Viewer/data/eu_protected_marine_species.csv" \
         "$L/eu_protected_marine_habitats.csv BAT-Policy/data/eu_protected_marine_habitats.csv" \
         "$L/eu_protected_marine_habitats.csv BAT-Viewer/data/eu_protected_marine_habitats.csv" \
         "$S/mpaeu_sdm_species.csv BAT-Policy/data/mpaeu_sdm_species.csv" \
         "$S/mpaeu_sdm_species.csv $L/mpaeu_s3_sdm_species.csv"; do
  set -- $p; cmp -s "$1" "$2" && echo "same  $2" || echo "DIFF  $2"; done
```

## Sync

1. Copy each source over its copies. Byte-identical copies are expected.
2. Update the "copied <date>" notes in the README Files tables (`BAT-temporal_trends/README.md` mentions its copy date).
3. Rebuild the affected images: `bmd-bat-temporal-trends`, `bmd-bat-policy`, `bmd-bat-captain`.
4. Rerun their unit tests (`bat-validate` skill).
5. Re-run the dependent outputs if their numbers depend on the lists, e.g. the BAT-Policy aggregator, the protected-only trends runs and BAT-CAPTAIN's empirical runs on SDM rasters, and BAT-Viewer (rerun `build_reference_data.py`: its characteristic-species list is built from the habitats list). Report which outputs are now stale rather than silently leaving them.
6. Commit the source and its copies together.
