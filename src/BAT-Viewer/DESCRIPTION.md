# BAT-Viewer: species and habitats of a marine Natura 2000 site

## Overview

BAT-Viewer gives an overview of the species recorded and the habitat types mapped in one marine Natura 2000 site,
and turns them into evidence for the four BMD policy milestones MS24 to MS27. It answers the first questions a site
manager or a reporting team asks: which species have been recorded, which of them are protected or invasive, which
seabed habitat types the site holds and which Annex I or restoration habitat types they correspond to, what the
records say for the Marine Strategy and Water Framework Directives, and how complete and reliable the evidence is. To
do so it combines occurrence records from OBIS and GBIF with the EMODnet EUSeaMap habitat map and EMODnet's
habitat-specific and survey maps, the World Register of Marine Species, and the reference lists of EU nature
legislation, including the Nature Restoration Regulation and the European Red Lists. Its results feed the site briefs
that BAT-Policy writes for policy makers.

## Current status

Version 0.2.0 implements the full plan after the prototype was approved on 16 December 2026. It runs as three Docker
images, one for the analysis, one for the BAT-Policy brief and one for the user interface, and as a three-step Argo
workflow. It was validated on 16 December 2026 on three sites for the years 2000 to 2025: Doggersbank (NL2008001),
offshore in the North Sea, with 27,232 records of 774 species; Flensburger Förde (DE1123491), on the western Baltic
coast, with 10,503 records of 224 species; and the marine area south of Mallorca and Cabrera (ES0000518), a
Mediterranean site with *Posidonia* meadows, with 5,639 records of 439 species. All 38 unit tests, the six error cases
and all 153 independent output checks passed, and a run from the saved inputs reproduced the online results without
network access. All six policy modules work. Some European data were unavailable while it was built, because the
European Environment Agency's services were down: the habitat table of the Standard Data Forms, the Article 17
species assessments and the WISE water-body database are therefore shown as pending, and the Water Framework
Directive module currently serves German sites only.

## Features

For a chosen site and period, the tool reports every marine species recorded with its first and last year, its
European Red List category and its listing under the Habitats and Birds Directives and the OSPAR, HELCOM and Barcelona
conventions. It compares these species with the site's Standard Data Form, showing species that were reported and
recorded, reported but not recorded, and recorded but not reported. It identifies species of the Union list of
invasive alien species and the wider set of marine non-indigenous species that WoRMS lists as alien in the site's own
sea, next to their status in the EU baseline lists for the MSFD and in the EASIN catalogue. It measures the area of
every EUNIS habitat type and gives the Annex I habitat types from EMODnet's Annex I maps where they exist, and
otherwise from the EEA crosswalk, together with their Article 17 conservation status in the site's country. For the
Marine Strategy Framework Directive it reports species per species group, non-indigenous species per six-year
assessment cycle, the extent of the broad habitat types and the human activities that overlap the site; for the
Water Framework Directive, the water bodies and their status. For the Nature Restoration Regulation it gives the area
of each Annex II habitat group and the Annex III species recorded, and for the Global Biodiversity Framework it
reports site-level indicators, including the site's share of the national marine Natura 2000 network and of the
exclusive economic zone. A dashboard with maps, tables and charts presents all of this, and a site brief can be read
on screen or downloaded as a PDF. A site picker shows the 356 bundled marine sites and lets users enter their own GBIF
account into a settings file that is built in the browser and never sent anywhere.

## User inputs

The user chooses a marine Natura 2000 site by its code, from the site picker or the searchable table, and the first
and last year of records to consider. Optional settings select the occurrence sources, the policy modules, the
habitat sources besides EUSeaMap, and how accurately a record must be located to be linked to a habitat; the default
is 100 metres, the grid of the EUSeaMap model. Every setting can be given as a command-line flag or as an environment
variable, so the tool also runs as a workflow step. For sites with more than 100,000 GBIF records the user adds a GBIF
account; the tool reads it from the environment and never writes it out.

## Methods

OBIS and GBIF records are downloaded for the site polygon, clipped exactly to its boundary and cleaned in logged
steps, which remove unusable records and duplicates within and between the two sources. Every species is resolved to
its accepted name in WoRMS, and taxa that WoRMS does not flag as marine or brackish are set aside, while protected
species are always kept. The EUSeaMap polygons are clipped to the site in an equal-area projection, and EMODnet's
Annex I and survey maps are read through its map library, with overlaps between maps counted once. Annex I areas from
maps take precedence over the crosswalk, which has no relationship types and therefore only yields candidates. Records
are linked to a habitat only when their location is known to within the map's resolution. A species counts as
non-indigenous only when WoRMS lists it as alien in a locality of the site's own sea, subregion or national waters.
Characteristic species come from the EUNIS 2022 habitat descriptions, which include the HELCOM biotopes, the OSPAR
habitat definitions and the key species of protected habitats, merged so that each species appears once per habitat
type, and species of finer sub-types are reported separately. Restoration habitat groups are matched to the mapped
EUNIS classes by their codes, with coarser classes counted only as possible areas, and confirmed by habitat-specific
maps where available. National figures for the 30 % target come from the union of all Natura 2000 sites with a marine
part, clipped to each country's exclusive economic zone. Every external response is saved with the run, so a run can
be repeated without network access.

## Outputs

Each run writes downloadable tables for the species inventory, the listed and Red List species, the invasive and
non-indigenous species, the habitat areas with their Annex I types, the characteristic species, the Standard Data
Form comparison, the Article 17 context, the MSFD and WFD results, the restoration habitat groups and species, the
global indicators, and the records per year with the cleaning log. It also writes map layers, a quick-look map and a
machine-readable summary with all sources, queries, licences and warnings. BAT-Policy turns these into a site brief
with key messages and one section per policy milestone, each with findings, tables and confidence notes. The user
interface renders a single self-contained web page with ten tabs that holds all data, maps and the brief PDF, a
print-ready PDF of the brief, and the site picker.

## Planned future updates

The first step is to add the European data that were unavailable when this version was built: the habitat table of
the Standard Data Forms, the Article 17 species and regional assessments, and the EEA's WISE water-body database, so
that the Water Framework Directive module covers all countries. Fishing abrasion from ICES, which is published only as
a large download, can then complete the pressure context for the seabed. Further updates can compare EUSeaMap with the
survey maps in a consensus map, add expected species from the MPA Europe distribution models to separate data gaps
from likely absence, cover the land parts of coastal sites with terrestrial EUNIS maps, and summarise several sites or
a whole region in one brief, as the milestone concepts ask for.

## Policy relevance

BAT-Viewer is the site-level building block for the four BMD policy milestones. It supports the Regulation on
Invasive Alien Species (MS24) through surveillance and early detection, the Marine Strategy Framework Directive and the
Water Framework Directive (MS25) through species groups, non-indigenous species, seabed habitats, pressures and water
bodies, the Habitats and Birds Directives (MS26) through listed species, habitat types, the Standard Data Form and the
Article 17 context, and the Nature Restoration Regulation, the EU Biodiversity Strategy 2030 and the Kunming-Montreal
Global Biodiversity Framework (MS27) through restoration habitat groups, protected-area context and site indicators.
It gives managers a quick and reproducible view of what is known about a site and where the evidence is thin. The
validation also shows its limits: the EEA crosswalk cannot assign an Annex I type to offshore sands, so mapped Annex I
extent depends on habitat maps, which exist for some sites only; few offshore records are located precisely enough to
be tied to a habitat; and survey maps and EUSeaMap can disagree, as at Doggersbank. The results show evidence of
presence and mapped extent, not conservation status, and they complement rather than replace the Member States' own
assessments.
