# BAT-Viewer: species and habitats of a marine Natura 2000 site

## Overview

BAT-Viewer gives an overview of the species recorded and the habitat types mapped in one marine Natura 2000 site. It
answers the questions a site manager or a reporting team asks first:

- Which species have been recorded here, and which of them are protected or invasive?
- Which seabed habitat types does the site hold, and which Annex I habitat types could they be?
- How complete and reliable is the evidence?

To answer them, it combines occurrence records from OBIS and GBIF with the EMODnet EUSeaMap habitat map, the WoRMS
taxonomic register and the reference lists of EU nature legislation. It is built around the BMD policy milestones
MS24 to MS27, and its results feed the BAT-Policy site briefs.

## Current status

Version 0.1.0 is a prototype, built for approval before the full build ([PROTOTYPE.md](PROTOTYPE.md)). It runs as
three Docker images: the analysis (`bmd-bat-viewer:0.1.0`), the BAT-Policy brief writer, and the user interface
(`bmd-bat-viewer-ui:0.1.0`). It was validated on 15 December 2026 ([VALIDATION.md](VALIDATION.md)) on two sites,
2000–2025:

- **Doggersbank** (NL2008001), offshore in the North Sea: 27,232 records of 774 marine species, 43 species on EU or
  regional lists, and 21 non-indigenous species.
- **Flensburger Förde** (DE1123491), coastal in the western Baltic: 10,503 records of 224 species, 52 listed
  species, 6 non-indigenous species, and one species of the Union list of invasive alien species (the Egyptian
  goose).

The checks all passed:

- all 26 unit tests;
- all six error cases;
- all 76 independent output checks, which recompute areas and species counts in a different way;
- a re-run from the saved inputs, without network, reproduced the online results;
- the dashboard was checked in a browser.

Two of the four policy modules work: Habitats and Birds Directives, and invasive alien species. The others are
shown as planned.

## Features

For a chosen site and period, the tool:

- reports every marine species recorded, with its first and last year;
- marks the species listed under the Habitats Directive, the Birds Directive and the OSPAR, HELCOM and Barcelona
  conventions, and says whether each was recorded in the last six-year reporting cycle;
- identifies species of the Union list of invasive alien species, and the wider set of marine non-indigenous species
  that WoRMS lists as alien in the site's own sea region, with the year of their first record;
- measures the area and share of the site of every EUNIS habitat type, and translates it to Annex I habitat types;
- compares the recorded species with characteristic species of the mapped habitats;
- documents data coverage and quality.

The results are shown in an interactive dashboard with maps, tables and charts, and in a site brief that can be read
on screen or downloaded as a PDF. A site picker shows all 356 marine Natura 2000 sites on a map and in a searchable
table.

## User inputs

The user chooses a marine Natura 2000 site by its code, from the site picker or the searchable table, and the first
and last year of records to consider. Further settings are optional:

- which occurrence sources to use;
- which policy modules to run;
- the coordinate accuracy needed to link a record to a habitat (100 m by default, the scale of the habitat map);
- a local site boundary.

Every setting can be given as a command-line flag or an environment variable, so the tool can run as a workflow
step. For sites with more than 100,000 GBIF records, the user can add a GBIF account in a credentials file. The tool
never writes those credentials out.

## Methods

**Records.** OBIS and GBIF records are downloaded for the site polygon and clipped exactly to its boundary. Each
cleaning step is logged with the number of records it removes: records without coordinates, flagged coordinates,
fossil specimens, records not identified to species, and duplicates. Duplicates are removed within each source and
between the two sources, because many OBIS datasets are also published through GBIF.

**Species.** Each species is resolved to its accepted name in WoRMS. Taxa that WoRMS does not flag as marine or
brackish are set aside and listed separately; species on the protected lists are always kept.

**Habitats.** The EUSeaMap 2025 polygons are clipped to the site in an equal-area projection, and their overlaps are
removed so that areas add up to the site area. The EEA crosswalk between EUNIS and Annex I gives the possible Annex I
types. Because the crosswalk does not say how closely the two classifications match, a single candidate is not
treated as a confirmed occurrence, and ambiguous and unresolved matches are reported separately. A record is linked
to a habitat only when its coordinate uncertainty is below the map scale.

**Non-indigenous species.** A species is non-indigenous only when WoRMS lists it as alien in a locality of the site's
own sea, MSFD subregion or national waters.

**Characteristic species.** These come from a list merged from several sources, in which each species appears once
per habitat type.

## Outputs

Each run writes tables that can be downloaded:

- the species inventory and the conservation-relevant species;
- the Union-list and non-indigenous species;
- habitat areas and Annex I candidates;
- characteristic-species matches;
- records per year and the cleaning log.

It also writes GeoJSON map layers, a quick-look map and a machine-readable summary with the sources, queries,
licences and warnings. From these, BAT-Policy writes the site brief: key messages, one section per policy milestone
with findings, tables and confidence notes, and the data gaps. The user interface renders three pages:

- the dashboard, a single self-contained web page with ten tabs that holds all data, maps and the brief PDF;
- the brief as a print-ready PDF;
- the site picker.

## Planned future updates

The next phase adds the remaining policy modules:

- **MSFD and WFD:** species groups, non-indigenous species per assessment cycle, broad habitat types, and the status
  of overlapping water bodies;
- **Habitats and Birds Directives:** a comparison with the site's Standard Data Form and the Art. 17 context;
- **Nature restoration and global targets:** the area of the Nature Restoration Regulation habitat groups and site-level
  indicators for the Kunming-Montreal Global Biodiversity Framework.

EMODnet survey maps and habitat-specific maps of Annex I types will be added next to EUSeaMap, with a map of where the
sources agree. Characteristic species for Atlantic and Baltic habitats will come from the EUNIS habitat descriptions,
HELCOM and OSPAR. The non-indigenous list may be cross-checked against the MSFD baseline inventories. Later versions
can add the land parts of coastal sites with terrestrial EUNIS maps, and the European Red List.

## Policy relevance

BAT-Viewer is the site-level building block for the four BMD policy milestones:

- **MS24, Regulation on Invasive Alien Species:** surveillance and early detection.
- **MS25, Marine Strategy Framework Directive and Water Framework Directive:** non-indigenous species, biodiversity
  and seabed habitats, and water bodies.
- **MS26, Habitats and Birds Directives:** listed species and habitat types, and the six-yearly reporting.
- **MS27, Nature Restoration Regulation, EU Biodiversity Strategy 2030 and Kunming-Montreal Global Biodiversity
  Framework.**

It gives managers a quick, reproducible view of what is known about a site and where the evidence is thin. The
prototype also exposed two limits:

- **Annex I for offshore sites.** The EEA crosswalk cannot assign an Annex I type to offshore sands, although
  Doggersbank is designated for sandbanks, so mapped Annex I extent needs habitat-specific maps.
- **Location accuracy.** Few records are located precisely enough to be tied to a habitat.

The results show evidence of presence and mapped extent, not conservation status. They complement, rather than
replace, the Member States' own assessments.
