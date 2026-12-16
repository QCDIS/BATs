# Offline sample: DE1123491 Flensburger Förde, 2020–2024

Saved inputs (`site_viewer.py --save-sources true`) of a real run on 2026-12-15, so the tool runs without network:

```powershell
docker run --rm --network none --name bmd-bat-viewer -v ${PWD}/output:/output bmd-bat-viewer:0.2.0 --site DE1123491 --start-year 2020 --end-year 2024 --sources-dir /app/data/sample/DE1123491 --output-dir /output/sample
```

| File | Content | Source, licence |
|---|---|---|
| `site.geojson` | Site polygon | EEA Natura 2000 (EMODnet WFS copy), EEA re-use policy |
| `obis_records.csv` | OBIS API v3 records returned for the (buffered) site query, 2020–2024 | OBIS; per-dataset licences (CC0 / CC BY / CC BY-NC) in the `license` column |
| `gbif_records.csv` | GBIF search API records for the same query | GBIF.org; per-dataset licences in the `license` column |
| `euseamap.geojson` | EUSeaMap 2025 polygons (`eusm2025_eunis2019_200`) around the site | EMODnet Seabed Habitats, CC BY 4.0 |
| `worms.json` | WoRMS answers (name matches, taxon records, distributions) | WoRMS, CC BY 4.0 |
| `extras.json` | Responses of the extra layers (EMODnet Annex I and survey map libraries, Art. 17 habitat layers, habitat-specific and OSPAR layers, Human Activities, UBA WFD), saved 2026-12-16 | EMODnet Seabed Habitats and Human Activities (per layer), UBA (licence not stated) |
| `sources_meta.json` | Endpoints, query filters and the number of records downloaded on 2026-12-15 | |

An offline run from this folder gives byte-identical result tables to the online run (checked 2026-12-15, see
VALIDATION.md).
