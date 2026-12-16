# BAT-Viewer bundled data

Built by `build_reference_data.py` on 2026-12-16. Do not edit by hand: rebuild, and keep the copies of shared lists in
sync with the `bundled-data-sync` skill.

| File | Content | Source | Licence |
|---|---|---|---|
| `sites/natura2000_marine_sites.csv`, `sites/natura2000/*.geojson` | 356 marine Natura 2000 sites: polygon, name, area, MSFD region/subregion, IHO seas | Copied from `BAT-SDM_MPAEU/data/aoi/natura2000` (EEA Natura 2000 via the EMODnet Human Activities WFS `emodnet:natura2000areas`); regions intersected with `regions/` | EEA standard re-use policy |
| `sites/natura2000_marine_sites.geojson` | The same sites, simplified (0.003°), for the site picker map | derived | as above |
| `regions/*.geojson` | 41 MSFD regions/subregions and IHO sea areas | Copied from `BAT-SDM_MPAEU/data/aoi` (EEA MSFD regions; Marine Regions IHO Sea Areas) | CC BY 4.0 |
| `eu_protected_marine_species.csv` | EU / regionally protected marine species with AphiaIDs and GBIF keys | Copy of `BAT-LIST-Species_Habitats` | see that BAT |
| `eu_protected_marine_habitats.csv` | Protected marine habitat types with EUNIS 2022 codes and key species | Copy of `BAT-LIST-Species_Habitats` | see that BAT |
| `eunis_marine_2022_codes.csv` | EUNIS 2022 marine codes and names | Copy of `BAT-LIST-Species_Habitats/raw/eunis` (EEA, via R package `eunis.habitats` 0.1.0) | CC0 |
| `eunis_annex1_crosswalk.csv` | EUNIS 2022 marine → HD Annex I (`from`, `to`; **no relationship types**) | as above | CC0 |
| `annex1_habitat_types.csv` | 23 Annex I codes with name and priority flag | BAT-LIST transcription of Annex I; names of the salt-marsh and Boreal Baltic types added from the same EUR-Lex text | EUR-Lex reuse |
| `ias_union_list.csv` | 113 species of the Union list of invasive alien species, 58 with a WoRMS AphiaID; marine or brackish in WoRMS: *Asterias amurensis*, *Baccharis halimifolia*, *Eriocheir sinensis*, *Fundulus heteroclitus*, *Gambusia affinis*, *Gambusia holbrooki*, *Lepomis gibbosus*, *Limnoperna fortunei*, *Misgurnus anguillicaudatus*, *Morone americana*, *Mulinia lateralis*, *Nanozostera japonica*, *Perccottus glenii*, *Plotosus lineatus*, *Procambarus clarkii*, *Pseudorasbora parva*, *Rugulopteryx okamurae*, *Threskiornis aethiopicus* | GBIF checklist `79d65658-526c-4c78-9d24-1870d67f8439` (List of Invasive Alien Species of Union concern, INBO/TrIAS; modified 2025-09-30), matched to WoRMS | CC0 (checklist) |
| `characteristic_species.csv` | Merged characteristic / key species: 1032 rows, 341 EUNIS codes, 380 species; by region {'Baltic Sea': 484, 'Mediterranean Sea': 243, 'North-east Atlantic Ocean': 181, 'all': 124} | EUNIS 2022 descriptions (EEA; `raw/eunis2022_characteristic_species.tsv`), OSPAR Agreement 2008-07 rev. 2021 (`raw/ospar_habitat_species.tsv`) and BAT-LIST key species, resolved to accepted WoRMS AphiaIDs and merged without duplicates (PLAN.md 3.5.1) | CC BY 4.0 (EEA); OSPAR; see BAT-LIST |
| `nrr_habitat_groups.csv`, `nrr_annex3_species.csv` | Nature Restoration Regulation (EU) 2024/1991: 231 Annex II rows (7 marine habitat groups x 4 regions, EUNIS 2022 codes) and 23 Annex III marine species with WoRMS AphiaIDs | Transcription of the Official Journal text (Publications Office cellar, retrieved 2026-12-16; EUR-Lex returned a bot challenge), `raw/nrr_*.tsv` | EUR-Lex reuse |
| `red_list_habitats_marine.csv` | European Red List of Habitats (marine) cross-walked to EUNIS 2022, with relationship type and EU28 / EU28+ categories | EEA "EUNIS marine habitat classification 2022 with crosswalks to Red List" (Internet Archive copy of the EEA file; EEA services returned 503 on 2026-12-16), `raw/rlh_*.tsv` | CC BY 4.0 |
| `red_list_species_europe.csv` | European Red Lists of species 2006-2017 (11670 taxa; birds named from genus + species) | EEA "European Red Lists of species" CSV (Internet Archive copy), compact extract `raw/european_red_list_species_2017_compact.csv` | CC BY 4.0 |
| `nis_baseline_jrc.csv`, `easin_marine.csv` | JRC MSFD-NIS lists per MSFD subregion (2023 updates; status non-indigenous / cryptogenic / ...) and the EASIN marine catalogue (2265 species) | JRC open data `jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/MSFD-NIS/`; EASIN API `catxg/env/MAR` | CC BY 4.0 (JRC); EASIN terms |
| `characteristic_unmatched.csv` | Characteristic-species names WoRMS could not match exactly (for review) | derived | |
| `sdf_species.csv`, `sdf_habitats.csv` | Standard Data Form species (end-2023 release) for the bundled sites; habitat table when the EEA download works | EEA Natura 2000 tabular data (species table via the Internet Archive copy of the EEA download) | CC BY 4.0 (DG ENV) |
| `national_marine_areas.csv` | Per Member State: EEZ area and the area of the marine Natura 2000 network (union of all sites with a marine part, clipped to the EEZ) | Marine Regions EEZ v12 (bundled in BAT-SDM_MPAEU); EEA Natura 2000 via the EMODnet Human Activities WFS | CC BY 4.0 |
| `raw/` | The transcriptions and source extracts above, with their provenance in header comments | see each file | as above |
| `build_cache/worms.json` | WoRMS responses used by this build | WoRMS REST API | CC BY 4.0 |
| `sample/DE1123491/` | Offline sample: saved inputs of a real run (see its README) | OBIS, GBIF, EUSeaMap, WoRMS | per source |

**Characteristic species** now merge three sources (decision D): EUNIS 2022 habitat descriptions (Baltic ones
from HELCOM HUB), OSPAR habitat definitions (EUNIS 2004 codes cross-walked to 2022, many-to-many) and BAT-LIST key
species. **Pending EEA data** (services unavailable on 2026-12-16): Standard Data Form habitats, Art. 17 species and
habitat tables, WISE WFD. Rebuild with `python build_reference_data.py` once they are reachable.
