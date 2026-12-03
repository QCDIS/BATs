# **GBIF vs. OBIS: Comparison of Taxonomic Names and Identifiers**

**GBIF and OBIS share the Darwin Core biodiversity data standard, but they differ in how they manage, validate, identify, and harmonise scientific names.**

The most important distinction is:

- **GBIF (Global Biodiversity Information Facility)** provides a global biodiversity data infrastructure covering terrestrial, freshwater, and marine organisms. Its taxonomic infrastructure uses the Catalogue of Life eXtended Release (COL XR) as its primary taxonomy, while retaining the legacy GBIF Backbone Taxonomy for compatibility.
- **OBIS (Ocean Biodiversity Information System)** focuses on marine biodiversity and uses the World Register of Marine Species (WoRMS) as its authoritative taxonomic backbone.

This difference matters when combining species occurrence records from GBIF and OBIS, particularly for marine species distribution modelling (SDM), multi-species biodiversity assessments, and cross-dataset taxonomic harmonisation.

## **1. Fundamental differences**

**GBIF**

Global biodiversity infrastructure

- Terrestrial, freshwater and marine species.
- Primary taxonomy: Catalogue of Life eXtended Release.
- Global taxonomic coverage.
- Taxon identifiers: COL XR keys and legacy GBIF taxonKeys.

  [GBIF taxonomy documentation](https://techdocs.gbif.org/en/data-processing/taxonomy-interpretation?utm_source=chatgpt.com)

**OBIS**

Marine biodiversity infrastructure

- Primarily marine and coastal species.
- Taxonomic backbone: WoRMS.
- Marine-focused taxonomic validation.
- Taxon identifiers: WoRMS AphiaID and LSID.

  [OBIS taxonomic matching documentation](https://manual.obis.org/name_matching.html?utm_source=chatgpt.com)

| Characteristic            | GBIF                                  | OBIS                                          |
| ------------------------- | ------------------------------------- | --------------------------------------------- |
| Main scope                | Global biodiversity                   | Marine biodiversity                           |
| Taxonomic authority       | COL XR (primary)                      | WoRMS                                         |
| Historical taxonomy       | GBIF Backbone                         | WoRMS                                         |
| Taxonomic coverage        | All major biological realms           | Marine-focused                                |
| Name matching             | Exact, fuzzy and identifier-based     | WoRMS matching and expert-reviewed resolution |
| Accepted names            | Yes                                   | Yes                                           |
| Synonyms                  | Yes                                   | Yes                                           |
| Persistent identifiers    | COL XR keys; legacy GBIF keys         | AphiaID / WoRMS LSID                          |
| Taxonomic hierarchy       | Kingdom to infraspecific levels       | Kingdom to infraspecific levels               |
| External taxonomy mapping | Multiple taxonomic registers          | External identifiers mapped through WoRMS     |
| Main application          | Global species occurrence aggregation | Marine species occurrence aggregation         |

An important recent development: GBIF migrated its primary taxonomic interpretation to COL XR in 2026. The older GBIF Backbone remains accessible for backward compatibility, but is no longer being updated.&#x20;

## **2. Comparison of taxonomic names and identifiers**

There are three important concepts to distinguish:

1. **Scientific name:** The actual nomenclatural name, e.g. *Gadus morhua*.
2. **Taxonomic identifier:** A unique identifier assigned to a name or taxon usage in a particular register.
3. **Accepted taxon:** The taxonomic concept currently recognised by the selected taxonomic authority.

A scientific name and its identifier are not interchangeable. The same scientific name can be represented by different identifiers in different taxonomic databases.

### **2.1 Identifier comparison**

| Identifier                | GBIF                                        | OBIS / WoRMS                                |
| ------------------------- | ------------------------------------------- | ------------------------------------------- |
| Taxon identifier          | COL XR key or legacy GBIF taxonKey          | AphiaID                                     |
| Identifier format         | Alphanumeric COL XR key; legacy integer     | Numeric AphiaID                             |
| Persistent identifier     | Taxonomy-dependent key                      | WoRMS LSID                                  |
| Example                   | `gbif:1427067` (legacy)                     | `urn:lsid:marinespecies.org:taxname:126436` |
| Name identifier           | `scientificNameID`                          | `scientificNameID`                          |
| Accepted taxon identifier | `acceptedTaxonKey` in GBIF interpreted data | Accepted AphiaID                            |
| Synonym relationship      | Linked to accepted taxon                    | Linked to accepted taxon                    |

The WoRMS LSID format is particularly useful because it explicitly identifies the issuing authority.

Example:

```
urn:lsid:marinespecies.org:taxname:126436
```

This identifies a WoRMS taxonomic record. The numeric part is its AphiaID.

GBIF can also recognise WoRMS identifiers and map them to its own taxonomic representation.&#x20;


### **2.2 Example: Same species, different taxonomic identifiers**

Consider Atlantic cod:

**Gadus morhua**

Common name: Atlantic cod

Scientific name: *Gadus morhua* (Linnaeus, 1758)

The same species can be represented in different systems:

| Field                | GBIF                 | OBIS                |
| -------------------- | -------------------- | ------------------- |
| Scientific name      | *Gadus morhua*       | *Gadus morhua*      |
| Taxonomic authority  | COL XR               | WoRMS               |
| Taxon ID             | COL XR taxon key     | AphiaID             |
| Identifier namespace | Catalogue of Life    | WoRMS               |
| Accepted status      | Determined by COL XR | Determined by WoRMS |

**Important:** The actual identifier values must be retrieved from the respective taxonomic services. Never assume that a GBIF taxonKey and WoRMS AphiaID have the same numerical value or represent interchangeable identifiers.

### **2.3 Scientific name versus accepted name versus synonym**

A second important difference is how taxonomic changes are represented.

For example, a species may be:

- Originally described under one scientific name.
- Subsequently transferred to another genus.
- Recognised under a new accepted scientific name.
- Retained in historical datasets under its previous name.

Both GBIF and WoRMS maintain synonym relationships, but their accepted-name decisions can differ.

| Concept         | Description                                           | Why it matters                                                          |
| --------------- | ----------------------------------------------------- | ----------------------------------------------------------------------- |
| Scientific name | Name recorded in the original dataset                 | Preserve the original identification                                    |
| Accepted name   | Currently accepted name in the selected register      | Standardise species records                                             |
| Synonym         | Alternative or historically used name                 | Avoid duplicate species counts                                          |
| Basionym        | Original name on which a new combination is based     | Trace nomenclatural history                                             |
| Taxon ID        | Identifier associated with a taxonomic record         | Enable reliable database joins                                          |
| Taxon concept   | The biological circumscription represented by a taxon | Avoid assuming that identical names always represent identical concepts |

A critical distinction: a synonym is not necessarily a different biological species. It may represent a different name for the same accepted taxon.

GBIF documents the distinction between matched taxon keys and accepted taxon keys in its occurrence interpretation.&#x20;

## **3. Key differences in practice**

These differences become particularly important when integrating occurrence records from multiple biodiversity platforms.

| Practical issue                         | GBIF behaviour                                                 | OBIS behaviour                                                    |
| --------------------------------------- | -------------------------------------------------------------- | ----------------------------------------------------------------- |
| Species name not recognised             | May match against another checklist or a higher taxonomic rank | Attempts WoRMS matching; unresolved names require further review  |
| Misspelled scientific name              | Fuzzy matching and issue flags                                 | Fuzzy matching and ambiguous match review                         |
| Synonyms                                | Maps synonyms to accepted taxa                                 | Maps synonyms to accepted WoRMS taxa                              |
| Marine species absent from its backbone | May be available through other integrated taxonomies           | May lack an AphiaID                                               |
| Non-marine species                      | Fully within scope                                             | May be flagged as non-marine                                      |
| eDNA taxonomic assignment               | Supports multiple taxonomic identifiers and reference systems  | Uses WoRMS as its backbone, with additional identifiers supported |
| Taxonomic updates                       | COL XR updates; legacy GBIF backbone discontinued              | WoRMS updates maintained by taxonomic experts                     |

### **Particularly important: eDNA and molecular biodiversity data**

This is an area where differences can become significant.

For example, a marine eDNA dataset might contain:

- A species identified through a reference sequence.
- A genus-level assignment.
- A sequence assigned to a Barcode Index Number (BIN).
- An unidentified taxonomic group.

GBIF may be able to match a name through its broader taxonomic infrastructure even when it is not represented in WoRMS.

OBIS, however, needs to preserve the WoRMS-based taxonomic framework.

The OBIS guidance recommends:

- Using a WoRMS LSID in `scientificNameID` whenever available.
- Using `taxonConceptID` for external identifiers such as BOLD BINs when appropriate.
- Preserving the original identification in `verbatimIdentification`.
- Using `Biota incertae sedis` with the appropriate WoRMS identifier for completely unclassified sequences.

This is particularly relevant when combining marine eDNA datasets from GBIF and OBIS.&#x20;

## **4. Taxonomic name matching workflow**

For a biodiversity project that combines GBIF and OBIS data, I recommend treating taxonomy harmonisation as an independent data-processing step rather than relying on the occurrence platforms' default taxonomic interpretations.

[repun-app.fish.hokudai.ac.jp](https://repun-app.fish.hokudai.ac.jp/mod/page/view.php?id=1804\&utm_source=chatgpt.com)

The following workflow provides a practical approach.

## **Recommended taxonomic harmonisation pipeline**

**1. Collect occurrence records**

GBIF + OBIS + other biodiversity datasets

**2. Preserve original taxonomy**

scientificName, scientificNameID, taxonID, taxonRank, verbatimIdentification

**3. Match against authoritative registers**

**GBIF records**

COL XR / GBIF API

**Marine records**

WoRMS / Aphia API

**4. Resolve taxonomic differences**

Accepted names, synonyms, homonyms, missing taxa and ambiguous matches

**5. Create cross-reference mapping**

GBIF ID ↔ WoRMS AphiaID ↔ COL XR ID

**6. Produce harmonised biodiversity dataset**

Unique taxonomic concepts, accepted names, original names and provenance

### **Recommended tools and APIs**

| Resource               | Purpose                                        | URL                                                                                     |
| ---------------------- | ---------------------------------------------- | --------------------------------------------------------------------------------------- |
| GBIF Species API       | Match scientific names against GBIF taxonomies | [GBIF API](https://techdocs.gbif.org/en/openapi/v1/species?utm_source=chatgpt.com)      |
| GBIF Species Match API | Resolve names and identifiers                  | [Species Match](https://api.gbif.org/v2/species/match?utm_source=chatgpt.com)           |
| GBIF COL XR            | Current primary GBIF taxonomy                  | [Catalogue of Life](https://www.catalogueoflife.org/?utm_source=chatgpt.com)            |
| WoRMS Aphia API        | Resolve marine taxonomic names                 | [WoRMS API](https://www.marinespecies.org/rest/?utm_source=chatgpt.com)                 |
| WoRMS Taxon Match      | Batch matching of scientific names             | [Taxon Match](https://www.marinespecies.org/aphia.php?p=match\&utm_source=chatgpt.com)  |
| OBIS Manual            | Taxonomic matching and data publishing         | [OBIS documentation](https://manual.obis.org/name_matching.html?utm_source=chatgpt.com) |

Useful API examples:

**GBIF — match a scientific name against COL XR**

```
GET https://api.gbif.org/v2/species/match
    ?scientificName=Gadus%20morhua
    &checklistKey=7ddf754f-d193-4cc9-b351-99906754a03b
```

**WoRMS — match a marine species**

```
GET https://www.marinespecies.org/rest/AphiaRecordsByName/Gadus%20morhua
    ?marine_only=true
    &like=false
```

**WoRMS — retrieve taxonomic classification**

```
GET https://www.marinespecies.org/rest/AphiaClassificationByAphiaID/{AphiaID}
```

For WoRMS, review the response and its accepted-status and classification information rather than automatically assuming the first returned record is the correct accepted taxon.

## **5. Recommendations for BMD / MPAEU species distribution modelling**

For the BMD biodiversity monitoring and assessment work, especially marine and freshwater BATs, I recommend the following approach.

### **5.1 Use realm-specific authoritative taxonomies**

| Biodiversity realm | Recommended authority                                 | Reason                                                                 |
| ------------------ | ----------------------------------------------------- | ---------------------------------------------------------------------- |
| Terrestrial        | COL XR / GBIF                                         | Broad global taxonomic coverage                                        |
| Freshwater         | COL XR / GBIF, with specialist registers where needed | Broad coverage of freshwater organisms                                 |
| Marine             | WoRMS                                                 | Marine-focused, expert-curated taxonomy                                |
| Marine eDNA        | WoRMS + BOLD / NCBI references                        | Supports sequence-based identification and cross-reference identifiers |

These are recommended authorities for harmonisation, not a requirement to discard the original taxonomy supplied by data publishers.

### **5.2 Build a unified taxonomic cross-reference table**

I recommend maintaining a separate taxonomic mapping table in your biodiversity data infrastructure.

Example schema:

| Field                        | Description                        |
| ---------------------------- | ---------------------------------- |
| `taxon_concept_id`           | Internal stable identifier         |
| `scientific_name`            | Harmonised scientific name         |
| `scientific_name_authorship` | Name authority                     |
| `accepted_name`              | Accepted scientific name           |
| `taxon_rank`                 | Species, genus, family, etc.       |
| `kingdom`                    | Taxonomic kingdom                  |
| `phylum`                     | Taxonomic phylum                   |
| `class`                      | Taxonomic class                    |
| `order`                      | Taxonomic order                    |
| `family`                     | Taxonomic family                   |
| `genus`                      | Taxonomic genus                    |
| `gbif_taxon_key`             | GBIF identifier                    |
| `col_taxon_id`               | COL XR identifier                  |
| `worms_aphia_id`             | WoRMS identifier                   |
| `worms_lsid`                 | WoRMS persistent identifier        |
| `taxonomic_status`           | Accepted, synonym, etc.            |
| `match_status`               | Exact, fuzzy, ambiguous, unmatched |
| `taxonomic_source`           | Source register                    |
| `taxonomy_version`           | Version of the source taxonomy     |
| `last_verified`              | Last verification date             |

**Important architectural recommendation:** Do not use `scientific_name` as your database primary key. Use an internal identifier and retain the external identifiers as separately namespaced references.

This also enables you to update taxonomic classifications without changing the original occurrence records.

### **5.3 Implications for species distribution modelling**

Taxonomic harmonisation affects several important stages of SDM/MSDM modelling.

| SDM/MSDM stage       | Taxonomic consideration                                               |
| -------------------- | --------------------------------------------------------------------- |
| Data acquisition     | GBIF and OBIS may contain different identifiers for the same species  |
| Data integration     | Resolve accepted names and synonyms before merging                    |
| Duplicate removal    | Avoid counting the same occurrence under alternative scientific names |
| Species selection    | Ensure target species are consistently identified                     |
| Occurrence filtering | Preserve identification uncertainty and taxonomic match quality       |
| Spatial modelling    | Aggregate records under a consistent taxonomic concept                |
| Temporal modelling   | Track taxonomic changes over time                                     |
| Model interpretation | Maintain links to accepted names and original dataset names           |

One particularly important consideration: **taxonomic harmonisation should not automatically imply biological equivalence.**

If two registers disagree about species boundaries, splitting or lumping taxa can affect occurrence counts, geographical distributions, and model predictions.

For this reason, preserve the original name, source identifier, accepted name and mapping history.

## **6. Suggested implementation architecture**

For a unified BMD biodiversity knowledge graph, I would separate taxonomic concepts from occurrence records.

This would also make it possible to trace how taxonomic changes affect biodiversity assessments over time.

## **7. Scientific and technical references**

The following references are particularly useful for designing a reproducible GBIF–OBIS integration workflow.

| Reference                              | Relevance                                                                                                                                                             |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| GBIF (2026), Taxonomy interpretation   | Current COL XR and legacy GBIF taxonomy support. [Documentation](https://techdocs.gbif.org/en/data-processing/taxonomy-interpretation?utm_source=chatgpt.com)         |
| GBIF (2026), Migration to COL XR       | Explains the transition from GBIF Backbone to COL XR. [Migration guide](https://data-blog.gbif.org/post/catalogue-of-life-taxonomic-backbone/?utm_source=chatgpt.com) |
| OBIS Manual, Name matching             | WoRMS matching, AphiaIDs and LSIDs. [Documentation](https://manual.obis.org/name_matching.html?utm_source=chatgpt.com)                                                |
| OBIS, Quality control                  | Taxonomic validation and marine-specific checks. [Documentation](https://www.obis.org/data/quality/?utm_source=chatgpt.com)                                           |
| GBIF, Processing taxonomic identifiers | Handling scientificNameID, taxonID and taxonConceptID. [Documentation](https://techdocs.gbif.org/en/data-publishing/LSID-lookup?utm_source=chatgpt.com)               |
| GBIF, Publishing DNA-derived data      | GBIF–OBIS interoperability for eDNA datasets. [Guidelines](https://docs.gbif.org/publishing-dna-derived-data/en/?utm_source=chatgpt.com)                              |
| EurOBIS, Standards                     | Darwin Core and WoRMS-based taxonomic standardisation. [Standards](https://www.eurobis.org/standards?utm_source=chatgpt.com)                                          |
| WoRMS, About                           | Role of WoRMS in international biodiversity infrastructures. [About WoRMS](https://www.marinespecies.org/about.php?utm_source=chatgpt.com)                            |

## **8. Final assessment**

Recommended approach

For BMD, I would adopt a **multi-taxonomy, cross-reference architecture** rather than forcing all biodiversity records into one external taxonomy.

The key principles are:

1. Use COL XR as the primary global taxonomy for GBIF-oriented terrestrial and freshwater datasets.
2. Use WoRMS as the authoritative marine taxonomy.
3. Preserve original scientific names and source identifiers.
4. Maintain a persistent internal taxonomic concept identifier.
5. Explicitly map GBIF, COL XR and WoRMS identifiers.
6. Record taxonomy versions and mapping provenance.
7. Flag ambiguous, fuzzy and unmatched taxonomic records for review.
8. Ensure that SDM/MSDM workflows use consistent taxonomic concepts.

**My main recommendation:** Make taxonomic harmonisation a shared BMD data service, rather than implementing separate name-matching logic in each BAT.

This would allow terrestrial, freshwater and marine BATs to use the same taxonomic infrastructure while retaining the specialist taxonomic authorities required by each biodiversity realm.