# BAT-Viewer bundled data

Built by `build_reference_data.py` on 2026-12-15. Do not edit by hand: rebuild, and keep the copies of shared lists in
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
| `characteristic_species.csv` | Merged characteristic / key species: 214 rows, 30 EUNIS codes, 92 species; by region {'Mediterranean Sea': 213, 'all': 1} | Key species of protected habitat types in BAT-LIST that carry EUNIS codes (HD Annex I, Barcelona reference list), resolved to accepted WoRMS AphiaIDs and merged without duplicates (PLAN.md 3.5.1) | see BAT-LIST |
| `build_cache/worms.json` | WoRMS responses used by this build | WoRMS REST API | CC BY 4.0 |
| `sample/DE1123491/` | Offline sample: saved inputs of a real run (see its README) | OBIS, GBIF, EUSeaMap, WoRMS | per source |

**Gap (prototype):** the only machine-readable habitat → species links available now are BAT-LIST's key species,
which are almost all Mediterranean (Barcelona list). North Sea and Baltic sites therefore get few or no
characteristic species until the EUNIS 2022 habitat descriptions, HELCOM HUB and OSPAR definitions are added
(PLAN.md Phase 1).
