# Species-level abundance: terrestrial and freshwater species (no birds, no fish)

Research notes for the GEO BON Species Abundance EBV report. Compiled 23 December 2026. Emphasis on Europe, plus four globally important species.

## How to read this file

- Every number in the main table comes from a source opened while compiling these notes. Reference codes such as [R1] point to the References section. "[abstract]" means that only the abstract was read, not the full paper.
- Figures seen only in a search-result extract are left out. They are named, without the number, in "Not verified".
- **Quantity type** says what was measured. Only the first three types are abundance in the EBV sense:
  - **N**: population size (individuals, packs, breeding females).
  - **D**: density.
  - **IDX**: relative abundance index from standardised counts.
  - **LPI**: average relative change across monitored populations. Not the change in total population size.
  - **BAG**: hunting or control bag. It also depends on effort.
  - **OCC**: occupancy or detection. Not abundance.
  - **DIST**: distribution or range, including the UK Article 17 "population" figures given in 1x1 km cells. Not abundance.
- The LPI-type values all come from one file [R4], the Wildlife Comeback in Europe data as published by Our World in Data. n is the number of monitored populations.
- Scientific names were matched in the GBIF backbone; the number is the GBIF usageKey. Two flags: *Phengaris arion* is a synonym in GBIF (accepted name *Maculinea arion*), and *Lasiommata megera* has status "doubtful".

### Policy abbreviations and their sources

| Code | Meaning | Source and limits |
|---|---|---|
| HD II / IV / V | Habitats Directive 92/43/EEC annexes; `*` = priority species. Listed species are reported under Art. 17 | [P1], the UK archived copy, frozen at the UK's EU exit. The wolf change is from [P2]. Other later amendments, if any, were not checked |
| Bern II / III | Bern Convention appendices | [P3] (header: in force from 6 March 2025) and [P4] |
| CITES I / II / III | CITES appendices valid from 5 March 2026 | [P5], Dutch treaty series copy |
| IAS | Union list of invasive alien species, Regulation (EU) 1143/2014 | [P6], [P7], the UK archived copies of Regulations 2016/1141 and 2017/1263. The July 2025 update [P8] was not checked for removals |
| NRR 11 | Nature Restoration Regulation Art. 11: the Grassland Butterfly Index (GBI) is one of its indicators | [R30] |

**Wolf protection status (verified).** Directive (EU) 2025/1237 of 17 June 2025 removes *Canis lupus* from Annex IV and lists it in Annex V. Member States must transpose it by 15 January 2027 [P2]. It follows the move from Bern Appendix II to Appendix III: the wolf is absent from the current Appendix II [P3] and present in the current Appendix III, but not in the older version of that appendix [P4]. Annex V permits managed exploitation; Art. 17 reporting still applies.

## Main table

### Large carnivores and ungulates

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Grey wolf | *Canis lupus* (5219173) | Europe, 34 countries/regions | ~23,000 individuals | not given | 2023 | +35% since 2016; occupied area 2.2 M km², +35%, partly a method change | N; area = DIST | National data compiled by LCIE; mixed methods | HD V (from IV, 2025), II for some populations; Bern III; CITES II | [D1] (presence grid only) | [R1] |
| Grey wolf | same | EU only | ~20,300 individuals | not given | 2023 | 11,193 (2012); 19,400 (Boitani et al. 2022) | N | Commission in-depth analysis | as above | none found | [R2] |
| Grey wolf | same | Germany | 184 packs, 47 pairs, 22 territorial single wolves | not given | 2022/23 | not extracted | N (packs) | National monitoring year, 1 May to 30 April | as above | none found | [R2] |
| Brown bear | *Ursus arctos* (2433433) | Europe, 29 of 34 countries/regions | 20,500 individuals | not given | 2023 | +17% vs 2016; LPI +44% (1960–2016, n=67) | N; LPI | LCIE compilation | HD II*, IV; Bern II; CITES II | [D1], [D2] | [R1], [R4] |
| Eurasian lynx | *Lynx lynx* (2435240) | Europe, 25 of 34 countries/regions | ~9,400 individuals | not given | 2023 | +12% since 2016, but the page also says "little to no change"; LPI +524% (1963–2016, n=75) | N; LPI | LCIE compilation | HD II, IV (V Estonia); Bern III; CITES II | [D1], [D2] | [R1], [R4] |
| Iberian lynx | *Lynx pardinus* (2435261) | Spain and Portugal | 2,663 individuals (1,711 adults and immatures, 952 cubs); 542 breeding or territorial females | Spain 2,269; Portugal 394 | 2025 | LPI +252% (1987–2016, n=7) | N; LPI | Annual census, national and regional authorities | HD II*, IV; Bern II; CITES I | [D2] | [R3], [R4] |
| Wolverine | *Gulo gulo* (5219073) | Norway, Sweden, Finland | ~1,300 individuals | not given | 2023 | +16% since 2016 (page also says stable); LPI +196% (1989–2016, n=19) | N; LPI | LCIE compilation | HD II*; Bern II | [D1], [D2] | [R1], [R4] |
| Golden jackal | *Canis aureus* (5219219) | Europe, 29 of 34 countries/regions | at least 150,000 individuals; source: "No reliable population estimates are possible" | lower bound only | 2023 | Clearly increasing; area 765,000 km², +46%; LPI +886% (2001–2015, n=4) | N (weak); DIST; LPI | LCIE compilation | HD V; CITES III (India only); not in Bern II or III | [D1], [D2] | [R1], [R4] |
| European bison | *Bison bonasus* (2441184) | World | 10,536 individuals: 8,225 wild, 584 semi-free, 1,727 captive | full count | end 2022 | 9,554 at end 2021, of which 7,266 wild; LPI +16,626% (1960–2016, n=20) | N; LPI | European Bison Pedigree Book | HD II*, IV; Bern III | [D2] | [R4], [R5], [R6] |
| Wild boar | *Sus scrofa* (7705930) | 19 study areas, mainly eastern Europe | 0.35 to 15.25 individuals/km² | SE 0.24 and 2.41 | published 2022 | none for density; LPI +390% (1967–2016, n=73) | D; LPI | Camera traps, random encounter model; ENETWILD | Species not in HD; Bern III only for subsp. *meridionalis* | [D2] | [R7] [abstract], [R4] |
| Wild boar | same | 30 European countries | >3.3 M animals harvested per year | – | report 2025 | not extracted | BAG | National hunting statistics compiled by FACE | as above | none found | [R8] |
| Red deer | *Cervus elaphus* (2440958) | Europe | 1.7 M individuals (reported spring numbers) | not given | early 2000s | from 1.1 M in 1984; LPI +331% (1960–2016, n=63) | N (old); LPI | National game statistics | Only subsp. *corsicanus* in HD II, IV and Bern II; other populations Bern III | [D2] | [R8], [R4] |
| Red deer | same | 28 European countries | ~1 M animals harvested per year | – | report 2025 | not extracted | BAG | FACE compilation | as above | none found | [R8] |
| European roe deer | *Capreolus capreolus* (5220126) | Europe | 9.5 M individuals (spring); true size may be ~1.5 times larger | see left | early 2000s | from 6.2 M in 1984; LPI +287% (1966–2016, n=59) | N (old); LPI | National game statistics | Not in HD; Bern III | [D2] | [R9], [R4] |
| European roe deer | same | Europe | 3.5 M animals harvested per year | – | report 2025 | 1.7 M (1984) to 2.7 M (early 2000s) in [R9]; series not harmonised | BAG | FACE compilation | as above | none found | [R8], [R9] |
| Alpine ibex | *Capra ibex* (2441055) | Alps | 55,297 individuals | 95% CrI 51,157–62,710 | 2015 | Slight increase over ~10 years from 47,000–51,000; up in CH and IT, no trend in FR; LPI +417% (1975–2016, n=6) | N; LPI | Colony counts, Bayesian hierarchical model | HD V; Bern III | [D2], [D3] | [R10] [abstract], [R4] |
| Alpine ibex | same | Graubünden, Switzerland | 7,288 individuals | not given | 2024 | 7,245 in the previous comparison | N | Annual spring counts by game wardens | as above | none found | [R11] |
| Northern chamois | *Rupicapra rupicapra* (5220170) | Alps and adjacent ranges | ~440,000 individuals; Switzerland ~90,000 | not given | undated, c. 2016 | Swiss harvest fell from nearly 20,000 (1994) to 11,650 (2015); LPI +1,045% (1960–2016, n=31) | N (weak); BAG; LPI | National estimates on a cantonal map | HD V (some subspecies II, IV); Bern III | [D2] | [R12], [R4] |

### Smaller mammals and bats

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Eurasian otter | *Lutra lutra* (2433753) | Netherlands | ~450 individuals | not given | winter 2019/20 | Reintroduced from 2002; genetic population estimate since discontinued. Europe LPI +294% (1977–2016, n=31) | N; LPI | Genetic identification from spraints | HD II, IV; Bern II; CITES I | [D2], [D4] | [R13], [R4] |
| Eurasian otter | same | Wales | signs at 93% of sites | – | 7th national survey | about 1 in 5 sites in 1977–78 | OCC | National sign survey | as above | [D4] is the England survey | [R14] |
| Eurasian beaver | *Castor fiber* (4409131) | Eurasia | at least ~1.5 M individuals | minimum | 2020 | more than 3 times the 1998 estimate; Europe LPI +16,705% (1960–2016, n=98) | N; LPI | Compiled national estimates | HD II, IV (V for some northern and Baltic populations); Bern III | [D2] | [R15], [R4] |
| European hamster | *Cricetus cricetus* (2438704) | Alsace, France | 557 burrows on 3,251 ha | – | 2025 | 2021: 488 or 522 (sources differ); 2022: 960; 2023: 802; 2024: 1,155 | IDX (burrows, not individuals) | Annual spring burrow count, OFB | HD IV (V Hungary); Bern II | none found | [R16], [R17] |
| European hamster | same | Whole range | no population size | – | 2016 review | Gone from >75% of its range in Central and Eastern Europe; reproduction rate 23% of the 1914–1935 level | DIST; demography | Literature review from 1765 | as above | none found | [R18] [abstract] |
| Hazel dormouse | *Muscardinus avellanarius* (2439658) | Great Britain | index only | – | 2022 | -70% (2000–2022); lost from 20 English counties | IDX | Nest-box counts, National Dormouse Monitoring Programme | HD IV; Bern III | none found | [R19], [R20] |
| European hedgehog | *Erinaceus europaeus* (5219616) | Great Britain | index only | – | 2019 | Rural: -50% (1981–2019), -35% over 25 years, -16% (2009–2019). A second survey: -77% (2002–2019), presence-based. Urban: stable, possibly recovering | IDX; second survey OCC | National Gamebag Census; Breeding Bird Survey mammal records | Not in HD; Bern III | none found | [R21] |
| European mink | *Mustela lutreola* (5219007) | France; Spain | France <250 individuals; Spain "only a few hundred" (unpublished data) | see left | France 2014 | not quantified | N (weak) | Expert and field estimates cited in a review | HD II*, IV; Bern II | none found | [R22] |
| Garden dormouse | *Eliomys quercinus* (2439683) | Europe | no population size | – | review 2026 | May have vanished from up to 50% of its former range in 30 years; red-list category moved from Near Threatened (2008) to Vulnerable | DIST | Review | Expressly **excluded** from HD IV; Bern III | none found | [R23] |
| Common pipistrelle | *Pipistrellus pipistrellus* (5218465) | Great Britain | index only | – | 2024 | +78.2%, significant (1999–2024); -0.2% (2019–2024) | IDX | Field survey, National Bat Monitoring Programme (NBMP) | HD IV; Bern III | [D5], [D6] | [R24] |
| Lesser horseshoe bat | *Rhinolophus hipposideros* (2432614) | Great Britain | index only | – | 2024 | +130.7%, significant (since 1999); +8.9%, significant (short term) | IDX | Hibernation and roost counts combined, NBMP | HD II, IV; Bern II | [D5], [D6] cover other NBMP surveys | [R24] |
| Lesser horseshoe bat | same | Europe, 619 sites | index slope 1.06 per year (SE 0.01) | – | 2011 | Moderate increase (1993–2011) | IDX | Hibernacula counts, prototype European indicator | as above | none found | [R25] |
| Greater mouse-eared bat | *Myotis myotis* (2432416), pooled with *M. blythii oxygnathus* | Europe, 1,748 sites | index slope 1.02 per year (SE 0.00) | – | 2011 | Moderate increase (1993–2011) | IDX | Hibernacula counts, same indicator | HD II, IV; Bern II | none found | [R25] |
| Greater mouse-eared bat | same | Strzaliny, Poland | one hibernaculum | – | 2019 | About fourfold rise from 1980–82, peak 2002, weak decline since; 31 censuses 1989–2019 | IDX (site) | Winter census | as above | none found | [R26] [abstract] |
| Western barbastelle | *Barbastella barbastellus* (2432582) | Europe, 973 sites | index slope 1.04 per year (SE 0.01) | – | 2011 | Moderate increase (1993–2011) | IDX | Hibernacula counts, same indicator | HD II, IV; Bern II | none found | [R25] |
| Western barbastelle | same | Poland, 15 hibernacula and 47 small bunkers | number wintering | – | 2017 | Stable overall (2005–2017); +4.8% per year in the coldest region | IDX | 13 winter counts | as above | check paper supplement | [R27] |

### Amphibians and reptiles

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Great crested newt | *Triturus cristatus* (2431885) | United Kingdom | 22,280 occupied 1x1 km cells | – | 1989–2018 | Stable (2007–2018), extrapolated | DIST | Art. 17 report 2019 | HD II, IV; Bern II | [D7] | [R28a] |
| Common toad | *Bufo bufo* (5217160) | United Kingdom, 153 populations | mean annual growth rate 0.973 | – | 2005–2014 | Continuous decline; earlier rates 0.989 (1985–94) and 0.929 (1995–2004). 141 Swiss populations also analysed | IDX | Counts by toad-rescue patrols on roads | Not in HD; Bern III | paper supplement | [R29] |
| Common toad | same | Netherlands | index only | – | 2025 | About -40% (2008–2025), moderate decrease | IDX | Network Ecological Monitoring (NEM), RAVON | as above | [D8] | [R31] |
| Natterjack toad | *Epidalea calamita* (2422507) | Ireland | 8,250 adults, using the permutation comparable with older estimates | 8,120–8,378; all permutations 6,597–25,597 | 2018 | Same permutation: 9,914 (2016), 4,458 (2017) | N (model from egg strings) | Egg-string counts scaled by breeding rate and sex ratio, NPWS. Authors advise against relying on totals | HD IV; Bern II | none found | [R32] |
| Natterjack toad | same | United Kingdom | 142 occupied 1x1 km cells | – | 1990–2018 | Stable (2007–2018) | DIST | Art. 17 report 2019 | as above | [D7] | [R28b] |
| Fire salamander | *Salamandra salamandra* (2431776) | Netherlands | index only | – | 2016 paper | -99.9% within 7 years of the arrival of the fungus *Batrachochytrium salamandrivorans* (Bsal) | IDX | Repeated transect counts | Species not in HD; Bern III | none found | [R33] |
| European pond turtle | *Emys orbicularis* (8909809) | Venice Lagoon wetland, Italy | 1,009.4 individuals; 252.3 individuals/ha | ±365.2; ±91.3 | monitoring from 2019 | none | N, D (one site) | Capture-mark-recapture, 336 marked | HD II, IV; Bern II | none found | [R34] [abstract] |
| European pond turtle | same | Camargue, France | 63.7 individuals per km² as printed in the abstract record | ±6.6 | 10-year study | not extracted | D (one site) | Capture-mark-recapture; adult survival 0.966 (F), 0.864 (M) | as above | none found | [R35] [abstract] |
| Sand lizard | *Lacerta agilis* (6159223) | Netherlands | index 126 (1994 = 100) | 117–136 | 2025 | Peak 256 (2014), then 207 (2018), 160 (2022), 137 (2024). Long-term increase, strong decline since 2014 | IDX | Transect counts, NEM reptile scheme, RAVON and Statistics Netherlands | HD IV; Bern II | [D9] | [R36] |

### Insects

UK butterfly trends are the UK series in the 2026 official statistic, first year to 2025; `***` and `*` are the source's significance marks. The annual rates for the EU27 species are **approximate, read off a figure**, not tabulated values.

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GBI (17 species) | – | EU27 | index only | – | 2024 | -47% (1991–2024). 12 species declining, 4 stable, 1 uncertain, none increasing. The previous edition gave just over 50% for 1991–2023 | IDX | Transect counts, European Butterfly Monitoring Scheme | NRR 11 | [D10] | [R30] |
| Common blue | *Polyommatus icarus* (5140214) | EU27 / UK | index only | – | 2024 / 2025 | EU: decreasing, ~-1.6% per year. UK: -28%, not significant (from 1976); 10-year -26% | IDX | eBMS / UKBMS | NRR 11 | [D10], [D11] | [R30], [R37] |
| Large blue | *Phengaris arion*, GBIF accepted *Maculinea arion* (1922311) | EU27 / UK | index only | – | 2024 / 2025 | EU: decreasing, ~-4% per year. UK: +1,866%*** (from 1983, after reintroduction); 10-year -57% | IDX | eBMS / UKBMS | HD IV; Bern II; NRR 11 | [D10], [D11] | [R30], [R37] |
| Marsh fritillary | *Euphydryas aurinia* (4535809) | EU27 / UK | index only | – | 2024 / 2025 | EU: uncertain, very wide interval. UK: +2% (from 1981), 10-year +47%; England -55%* | IDX | eBMS / UKBMS | HD II; Bern II; NRR 11 | [D10], [D11] | [R30], [R37] |
| Small tortoiseshell | *Aglais urticae* (1894840) | UK | index only | – | 2025 | -87%*** (1976–2025); 10-year -75%* | IDX | UKBMS | None. **Not a GBI species** | [D11] | [R37] |
| Wall brown | *Lasiommata megera* (4535632, doubtful) | EU27 / UK | index only | – | 2024 / 2025 | EU: decreasing, ~-4.5% per year. UK: -83%*** (from 1976), 10-year +59% | IDX | eBMS / UKBMS | NRR 11 | [D10], [D11] | [R30], [R37] |
| Meadow brown | *Maniola jurtina* (5135513) | EU27 / UK | index only | – | 2024 / 2025 | EU: stable. UK: -1% (from 1976), 10-year -2% | IDX | eBMS / UKBMS | NRR 11 | [D10], [D11] | [R30], [R37] |
| Buff-tailed bumblebee | *Bombus terrestris* (1340503) | Great Britain | ~1.8 bees per km walked, read off a plot | wide SD band | 2025 | No clear trend (2010–2025). Lowest August and September counts on record in 2025 | IDX | BeeWalk transects, model-predicted mean | None | [D12] | [R38] |
| Moss carder bee | *Bombus muscorum* (1340286) | Great Britain | ~0.4 bees per km walked, read off a plot | wide SD band | 2025 | Lower than ~0.6–0.8 in 2010–2013, with one spike in 2016. No trend test given | IDX (weak) | BeeWalk transects | None | [D12] | [R38] |
| Stag beetle | *Lucanus cervus* (5743122) | 14 European countries | no estimate; 148 successful transects, 1,735 walks | – | 2021 paper | **No trend published yet** | programme only | European Stag Beetle Monitoring Network, standard transects | HD II; Bern III | none found | [R39] |
| Scarlet darter | *Crocothemis erythraea* (1427721) | Germany | occupied cells x53 | – | 2016 | Largest gains group (1980–2016) | OCC | Occupancy models on records | None | [D13] | [R40] |
| Yellow-winged darter | *Sympetrum flaveolum* (1428248) | Germany | occupied cells x0.01 | – | 2016 | Largest decrease (1980–2016) | OCC | Occupancy models on records | None | [D13] | [R40] |
| Marmalade hoverfly | *Episyrphus balteatus* (1536449), **pooled** with *Eupeodes corollae* | Southern Britain | up to 4 billion migrating individuals per year, both species | not extracted | 2019 paper | Relatively stable over about 10 years | N (flux, two species) | Entomological radar and netting | None | none found | [R41] |

### Freshwater invertebrates

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Freshwater pearl mussel | *Margaritifera margaritifera* (7911174) | Sweden; Finland; Austria | Sweden ~3 M at 53 sites, or ~8 M (WWF, personal communication); Finland ~3 M or "at least 1.5 M" in the same document; Austria 50,000 | sources conflict | 1990s | not quantified | N (old) | National surveys in a Council of Europe action plan | HD II, V; Bern III | none found | [R42] |
| Freshwater pearl mussel | same | United Kingdom | 549 occupied 1x1 km cells | – | report 2019 | Decreasing (1999–2018) | DIST | Art. 17 report 2019 | as above | [D7] | [R28c] |
| White-clawed crayfish | *Austropotamobius pallipes* (4312658) | United Kingdom | 933 occupied 1x1 km cells | – | 1994–2018 | Decreasing (2007–2018) | DIST | Art. 17 report 2019 | HD II, V; Bern III | [D7] | [R28d] |
| Noble crayfish | *Astacus astacus* (2226998) | Sweden | no population size | – | 2025 | 98% of populations lost since the early 1900s | share of populations | University (SLU) summary | HD V; Bern III | none found | [R43] |
| Thick-shelled river mussel | *Unio crassus* (4559558) | Germany | Mecklenburg-Vorpommern ~1.5 M individuals in 18 rivers; older expert figure for **all** Germany ~1 M | sources conflict | 2007 / 1999 | ~90% of the German population lost | N (old) | River surveys | HD II, IV; not in Bern II or III | none found | [R44] |

### Invasive alien species

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Muskrat | *Ondatra zibethicus* (5219858) | Netherlands | 84,438 animals caught | – | 2025 | more than 28% above 2024 | BAG | Water-board control programme | IAS | none found | [R45] |
| Raccoon dog | *Nyctereutes procyonoides* (2434552) | Lower Saxony, Germany | 4,193 animals, including found dead | – | 2023/24 | maximum 4,715 (2019); 3,914 (2021) | BAG | State hunting statistics | IAS (applies from 2 Feb 2019) | none found | [R46] |
| Asian (yellow-legged) hornet | *Vespa velutina* (1311477) | United Kingdom | 72 nests found, by early September | partial year | 2025 | 72 (2023), 24 (2024) | count of detections | National Bee Unit track-and-destroy | IAS (subsp. *nigrithorax*) | none found | [R47] |
| Signal crayfish | *Pacifastacus leniusculus* (2226990) | One headwater stream, northern England | 20.5–110.4 individuals/m² | see left | 2020 paper | none. Only 2.3% of animals were large enough for standard traps | D (one stream) | Triple drawdown (dewatering and removal) | IAS | check paper | [R48] [abstract] |

### Plants

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lady's slipper orchid | *Cypripedium calceolus* (2820517) | United Kingdom | minimum 2 native individuals; favourable reference population 2,000 | minimum | 2018 | Stable (2007–2018) | N | Direct count, Art. 17 report 2019 | HD II (IV not confirmed); CITES II | [D7] | [R28e] |

### Globally important species

| Common name | Scientific name (GBIF key) | Area | Latest estimate and unit | Range | Year | Trend (period) | Type | Method and programme | Policy hooks | Open data | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| African savanna elephant | *Loxodonta africana* (2435350) | 18 countries | 352,271 individuals | 95% CI 334,464–370,078 (SE 9,085) | 2014–2015 survey | -144,000 (2007–2014) where history exists; -8% per year at the time | N | Aerial sample counts, Great Elephant Census | CITES I, but II in Botswana, Namibia, South Africa, Zimbabwe | check paper | [R49] |
| African savanna elephant | same | 475 sites in 37 countries, both African species | site-level trend only | – | 2016 | Mean decline 70% savanna, 90% forest, 77% combined (1964–2016) | IDX | Model on 1,325 surveys | as above | check paper | [R50] |
| Tiger | *Panthera tigris* (5219416) | India | 3,682 individuals (average) | 3,167 (minimum) to 3,925 (upper) | 2022 cycle | +6.1% per year | N | Camera-trap capture-recapture and sign surveys | CITES I | none found | [R51] |
| Tiger | same | World | ~5,711 individuals | not extracted | 2026 | ~+78% since ~3,200 in 2010, partly better survey coverage | N | Sum of national estimates, as reported by the Government of India | CITES I | none found | [R52] |
| Mountain gorilla | *Gorilla beringei beringei* (4267319) | Virunga; Bwindi-Sarambwe | at least 1,063 individuals (604 + 459) | minimum | 2015–16; 2018 | Virunga up from 480; Bwindi up from ~400 (2011) | N | Two sweeps, faecal genetics, plus known habituated groups | CITES I | none found | [R53], [R54] |
| Monarch butterfly | *Danaus plexippus* (5133088) | Eastern population, Mexico | 2.93 ha of occupied forest, 9 colonies | – | winter 2025–26 | +64% from 1.79 ha the winter before | IDX (area, not individuals) | Overwintering colony survey | not checked | none found | [R55] |

## What the table shows

1. **Absolute numbers are rare.** They exist mainly for large mammals and a few intensively managed species. Insects, bats, amphibians and reptiles have indices only.
2. **Several "population" values are really distribution.** The UK Article 17 values for newt, natterjack, pearl mussel and white-clawed crayfish are counts of 1x1 km cells. They should not feed a Species Abundance EBV.
3. **Uncertainty is often missing.** None of the LCIE totals on the page opened has an interval. Ibex, sand lizard, elephant and tiger do.
4. **Scale can reverse the message.** The large blue is declining in the EU27 but up strongly in the UK since reintroduction. The marsh fritillary is uncertain in the EU, slightly up in the UK and down in England.
5. **Start and end years matter.** The Dutch sand lizard index is above its 1994 level and also half its 2014 peak.
6. **Bags are not abundance.** They are the only recent continental figures found for roe deer, red deer and wild boar.

### Conflicts between sources

| Species | Values | Likely reason |
|---|---|---|
| Grey wolf | ~23,000 [R1] vs ~20,300 [R2] | 34 countries/regions vs EU only |
| Eurasian lynx, wolverine | increase of 12% and 16%, and "little to no change" or stable, on the same page [R1] | Not explained; do not present it as firm growth |
| European hamster, Alsace, 2021 | 488 [R17] vs 522 [R16] burrows | Not explained by either release |
| Iberian lynx | Regional and national totals in the census report are not fully consistent for Castilla-La Mancha [R3] | Internal inconsistency; the headline total is used here |
| Pearl mussel, Sweden and Finland | ~3 M vs ~8 M; ~3 M vs at least 1.5 M [R42] | Survey total vs personal communication; two statements in one document |
| Thick-shelled river mussel, Germany | One state ~1.5 M vs whole country ~1 M [R44] | The national figure is older expert opinion |
| Grassland butterflies | -47% (to 2024) vs just over -50% (to 2023) [R30] | New year, new data and recalculation; not a recovery |

## Datasets

| Code | Dataset | Content | Access and licence |
|---|---|---|---|
| D1 | LCIE large carnivore distribution 2017–2022/23, doi:10.5061/dryad.3xsj3txrc | 10x10 km presence. **Distribution, not abundance** | Dryad; the page said a login is needed to download |
| D2 | Mammal comeback in Europe, https://ourworldindata.org/app/uploads/2022/09/Mammal-comeback-in-Europe-data-OWID-download.csv | Average relative change per species | Direct CSV; licence not checked |
| D3 | Gran Paradiso ibex counts since 1956, doi:10.5061/dryad.cfxpnvxcj | Annual total counts | Dryad |
| D4 | Otter survey of England, GBIF 3fa8e2b7-43c0-490e-b30e-b1902caa9bf0 | Sign survey records (occupancy) | GBIF; key seen in search results only |
| D5 | NBMP Sunset/Sunrise Survey, GBIF bd552593-f9c8-4b54-8887-fb00b647c6f9 | Bat records | GBIF |
| D6 | NBMP Waterway Survey, GBIF 7445a910-faa2-4f43-b650-d2f055bfb0d7 | Bat records | GBIF |
| D7 | UK Article 17 reports 2019 | One PDF per species | JNCC website, see [R28] |
| D8 | NDFF Amphibian monitoring program 2015, GBIF 7d28fe9c-190a-43ab-bdf8-a7235490bbf4 | Dutch amphibian monitoring | GBIF, CC BY 4.0 |
| D9 | RAVON reptile monitoring, GBIF faf313a1-9ae4-43f4-bfc9-974281feac0e | Dutch reptile monitoring | GBIF, CC BY |
| D10 | EU Grassland Butterfly Index 1991–2024, doi:10.5281/zenodo.18414228 | `EU27_grassland_indicator_values.csv` | Zenodo, CC BY 4.0. Previous edition: record 17174718, CC BY-SA |
| D11 | UKBMS trends 2026 release, https://jncc.gov.uk/media/3redsz0q/official-statistic-data-uk-butterfly-abundance-2026-release.xlsx; records in GBIF 1e266c3d-92ef-4d5a-8e4a-c04742c772c3 | Species trends; 10.2 M records | Direct XLSX; GBIF CC BY |
| D12 | BeeWalk, GBIF 80df9ab6-fb28-422c-8b86-e92cf9bfdbf7 | Bumblebee transects. The GBIF copy is **presence-only** | GBIF, CC BY-NC; counts are on Figshare |
| D13 | German dragonfly distribution change, doi:10.5061/dryad.73n5tb2wp | Occupancy model data | Dryad |

Other butterfly schemes on GBIF: Ireland 18cd7e06-40e8-49da-919f-66e553dda347; Flanders 81b909c7-5612-4148-8e70-99fea2cdb572; Sweden be77e203-486c-4651-91b9-8347968b728c (CC0); UK Wider Countryside Butterfly Survey 0e7ec47d-6247-4fdd-bfb7-96281e0b5ebe.

Portals that responded: European Butterfly Monitoring Scheme (https://butterfly-monitoring.net/), ENETWILD (https://enetwild.com/), European Observatory of Wildlife (https://wildlifeobservatory.org/), Living Planet Index (https://www.livingplanetindex.org/).

The European Observatory of Wildlife 2022 campaign published camera-trap densities of wild boar, roe deer and red deer for 37 areas in 20 countries. Its authors call the results a baseline that cannot yet describe European trends [R56] [abstract].

## APIs

| API | Use | Status |
|---|---|---|
| `https://api.gbif.org/v1/species/match?name=<name>` | Accepted name and usageKey | Used |
| `https://api.gbif.org/v1/dataset/search?q=<text>` and `/v1/dataset/<uuid>` | Find monitoring datasets and licences | Used |
| `https://zenodo.org/api/records/<id>` | Files, licence and version of the GBI | Used |
| `https://api.openalex.org/works/doi:<doi>` | Abstracts of paywalled papers | Used |

GBIF occurrence records are mostly presence data. Use event datasets with counts and sampling effort for abundance.

## References

### Data and literature

- **R1** European Commission, Large carnivore populations across Europe (summarises the LCIE report, Kaczensky et al. 2024). https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en
- **R2** European Commission in-depth analysis, The situation of the wolf in the EU, December 2023. https://www.euromontana.org/wp-content/uploads/2024/01/2023-12-EC-situationofthewolf.pdf
- **R3** MITECO, Iberian lynx census 2025. https://www.miteco.gob.es/content/dam/miteco/es/prensa/junio-2026/Informe%20censo%20lince%202025_para%20web.pdf
- **R4** Our World in Data, Mammal comeback in Europe (data from the 2022 Wildlife Comeback report; also cites bison and beaver totals). https://ourworldindata.org/europe-mammal-comeback
- **R5** Danila 2024, bison numbers. https://mail.technicalgeography.org/pdf/1_2024/10_danila.pdf
- **R6** IUCN 2022, European bison report news. https://www.iucn.org/news/species-survival-commission/202203/new-report-reviews-efforts-return-european-bison-brink-extinction
- **R7** ENETWILD 2022, wild boar density by camera trapping in 19 areas. doi:10.2903/sp.efsa.2022.en-7214
- **R8** FACE 2025, Ungulate Harvest Report. https://www.face.eu/wp-content/uploads/2025/07/FACE-ungulate-harvest-report-2025_687f7566.pdf
- **R9** Burbaitė and Csányi 2009, roe deer population and harvest. doi:10.3176/eco.2009.3.02. https://kirj.ee/public/Ecology/2009/issue_3/ecol-2009-3-169-180.pdf
- **R10** Brambilla et al. 2020, Alpine ibex status, Mammal Review. doi:10.1111/mam.12194
- **R11** Canton of Graubünden, Auswertung Jagden 2024, Gämse and Steinbock (PDF). https://www.gr.ch/DE/institutionen/verwaltung/diem/ajf/jagd/JagdDokumente/Merkbl%C3%A4tter,%20Publikationen,%20Projekte/Auswertung%20Jagden%202024%20-%20G%C3%A4mse,%20Steinbock.pdf
- **R12** Canton of Schwyz, Die Gämse in der Schweiz. https://www.sz.ch/public/upload/assets/60335/Die_Gaemse_in_der_Schweiz.pdf?fp=1
- **R13** Wageningen University, Dutch otter genetic monitoring. https://edepot.wur.nl/645860
- **R14** Nation.Cymru, Otters make a comeback across Wales. https://nation.cymru/news/otters-make-a-comeback-across-wales/
- **R15** Halley et al. 2021, beaver population and distribution, Mammal Review. doi:10.1111/mam.12216
- **R16** Hamster burrow count press release, October 2025. https://www.prefectures-regions.gouv.fr/irecontenu/telechargement/131694/967059/file/CP-ComptageHamsters-091025.pdf
- **R17** Hamster burrow count press release, September 2023. https://www.bas-rhin.gouv.fr/contenu/telechargement/52171/380533/file/CP+du+05.09+Comptage+hamsters.pdf
- **R18** Range and reproduction decline of the European hamster, Endangered Species Research 2016. doi:10.3354/esr00749
- **R19** PTES, dormouse press release, November 2023. https://ptes.org/press-release-hazel-dormice-have-declined-by-70-since-2000-new-report-finds/
- **R20** PTES, About hazel dormice. https://ptes.org/campaigns/dormice/about-hazel-dormice/
- **R21** State of Britain's Hedgehogs 2022. https://www.britishhedgehogs.org.uk/wp-content/uploads/2022/02/SoBH-2022-Final.pdf
- **R22** European mink article, European Journal of Wildlife Research 2023. https://link.springer.com/article/10.1007/s10344-023-01657-3
- **R23** Garden dormouse review, European Journal of Wildlife Research 2026. https://link.springer.com/article/10.1007/s10344-026-02063-1
- **R24** JNCC and Bat Conservation Trust, bat official statistics, 28 May 2026. https://jncc.gov.uk/our-work/bat-monitoring-official-statistics/
- **R25** EEA Technical Report 19/2013, European bat population trends, Table 5.1. https://www.eea.europa.eu/en/analysis/publications/european-bat-population-trends-2013
- **R26** Greater mouse-eared bat at Strzaliny, 2019. doi:10.2478/eje-2019-0019
- **R27** Barbastelle winter abundance in Poland, PLOS ONE 2020. doi:10.1371/journal.pone.0227912
- **R28** UK Habitats Directive Article 17 reports 2019, pattern `https://hub.jncc.gov.uk/jncc-assets/Art17/<code>-UK-Habitats-Directive-Art17-2019.pdf`: (a) S1166 newt; (b) S6284 natterjack; (c) S1029 pearl mussel; (d) S1092 white-clawed crayfish; (e) S1902 lady's slipper
- **R29** Petrovan and Schmidt 2016, common toad declines, PLOS ONE. doi:10.1371/journal.pone.0161943
- **R30** EU Grassland Butterfly Index 1991–2024, report VS2025.023. doi:10.5281/zenodo.18414228
- **R31** RAVON Balans 2025. https://www.ivn.nl/app/uploads/sites/22/2025/12/Balans-2025-los.pdf
- **R32** Reyne et al. 2019, Natterjack Toad Monitoring 2016–2018, Irish Wildlife Manual 107, Table 9. https://www.npws.ie/sites/default/files/publications/pdf/IWM107.pdf
- **R33** Bsal in Europe, Emerging Infectious Diseases 2016, 22(7). doi:10.3201/eid2207.160109
- **R34** Pond turtle capture-recapture, Venice Lagoon wetland, 2021. doi:10.1080/03949370.2020.1870567. Abstract read through OpenAlex. Title: "Population abundance, structure and movements of the European pond turtle, Emys orbicularis (Linnaeus 1758) based on capture-recapture data in a Venice Lagoon wetland area, Italy"
- **R35** Olivier et al. 2010, pond turtle population dynamics, Camargue. AGRIS record 65deacb54c5aef494fdd394d
- **R36** Statistics Netherlands 2026, five of seven reptile species declining. https://www.cbs.nl/nl-nl/nieuws/2026/45/5-van-de-7-reptielensoorten-gaan-achteruit-alleen-muurhagedis-neemt-toe
- **R37** UK butterfly official statistic, 2026 release. https://jncc.gov.uk/our-work/official-statistic-on-abundance-of-uk-butterflies/
- **R38** Bumblebee Conservation Trust, BeeWalk Annual Report 2026. https://www.bumblebeeconservation.org/wp-content/uploads/2026/03/BeeWalk-Annual-Report-2026-02.26.pdf
- **R39** European Stag Beetle Monitoring Network, Insects 2021. doi:10.3390/insects12090813. Power analysis: doi:10.3897/natureconservation.19.11761
- **R40** Bowler et al. 2021, German dragonflies, Diversity and Distributions. doi:10.1111/ddi.13274
- **R41** University of Exeter news, June 2019, on Wotton et al. 2019, Current Biology, doi:10.1016/j.cub.2019.05.036. https://news-archive.exeter.ac.uk/2019/june/title_720384_en.html
- **R42** Council of Europe, pearl mussel action plan. https://rm.coe.int/168074690e
- **R43** SLU 2025, The noble crayfish in danger. https://www.slu.se/en/news/2025/07/the-noble-crayfish-in-danger/
- **R44** Zettler and Jueg 2007, *Unio crassus* in Mecklenburg-Vorpommern. https://www.io-warnemuende.de/files/bio/ag-benthische-organismen/pdf/zettler_und_jueg-2007-unio-crassus.pdf
- **R45** NL Times, 30 January 2026, muskrat catch. https://nltimes.nl/2026/01/30/dutch-water-boards-capture-84438-muskrats-2025-invasive-rodents-threaten-dikes
- **R46** Lower Saxony hunting report 2023/24. https://www.ml.niedersachsen.de/download/211767/Landesjagdbericht_2023_2024.pdf
- **R47** APHA Science Blog, 1 September 2025. https://aphascience.blog.gov.uk/2025/09/01/tracking-technology-taking-on-the-yellow-legged-hornet/
- **R48** Chadwick et al. 2020, triple drawdown for signal crayfish, Journal of Applied Ecology. doi:10.1111/1365-2664.13758
- **R49** Great Elephant Census, PeerJ 2016. doi:10.7717/peerj.2354
- **R50** Edwards et al. 2024, African elephant density trends, PNAS. doi:10.1073/pnas.2403816121
- **R51** Government of India, tiger estimate 2022. https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1943922
- **R52** Government of India, tiger document, July 2026. https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jul/doc2026728934401.pdf
- **R53** Dian Fossey Gorilla Fund, Bwindi census. https://gorillafund.org/bwindi-census/
- **R54** Berggorilla und Regenwald Direkthilfe, census pages. https://www.berggorilla.org
- **R55** Monarch Watch, population status, 17 March 2026. https://monarchwatch.org/blog/2026/03/17/monarch-population-status-55/
- **R56** ENETWILD 2023, ungulate density in 37 European areas. doi:10.2903/sp.efsa.2023.en-7892

### Policy

- **P1** Directive 92/43/EEC, Annexes II, IV and V. https://www.legislation.gov.uk/eudr/1992/43/annex/II (also /IV and /V)
- **P2** Directive (EU) 2025/1237. Text read as Council document PE-CONS 8/25, https://data.consilium.europa.eu/doc/document/PE-8-2025-INIT/en/pdf, and on a mirror site. Official page, not opened: https://eur-lex.europa.eu/eli/dir/2025/1237/oj/eng
- **P3** Bern Convention Appendix II. https://rm.coe.int/168078e2ff
- **P4** Bern Convention Appendix III, current https://rm.coe.int/168097eb57 and older https://rm.coe.int/1680304356
- **P5** CITES appendices valid from 5 March 2026, Tractatenblad 2026, 100. https://zoek.officielebekendmakingen.nl/trb-2026-100.html
- **P6** Implementing Regulation (EU) 2016/1141, annex. https://www.legislation.gov.uk/eur/2016/1141/annex
- **P7** Implementing Regulation (EU) 2017/1263, annex. https://www.legislation.gov.uk/eur/2017/1263/annex
- **P8** Implementing Regulation (EU) 2025/1422, fourth Union list update. https://www.boe.es/doue/2025/1422/L00001-00004.pdf

## Not verified

### Dropped species

- **Yellow-bellied toad** (*Bombina variegata*, GBIF 2423435; HD II, IV; Bern II). Only site-level and genetic studies were found. One abstract mentions strong declines in the west and northwest of its range, without a number.

### Species kept without a usable abundance value

- **Stag beetle**: monitoring network only, no trend published in the sources opened.
- **Garden dormouse** and **noble crayfish**: range loss or share of populations lost only.
- **Great crested newt**, **white-clawed crayfish** and both **dragonflies**: distribution or occupancy only.

### Figures seen only in search extracts, or in pages that could not be opened (numbers left out)

- Iberian lynx totals for 2021 and 2024.
- European mink estimates for the Danube Delta, and a second estimate for Spain.
- Asian hornet: final 2025 nest total, and a different 2024 count from another outlet.
- Monarch: the 1996–97 peak area.
- Tiger: Global Tiger Forum total for 2023 (WWF page blocked).
- Otter in Wales: site percentage in the previous survey.
- Common toad: the long-term percentage decline quoted in the press. The paper gives growth rates instead.
- Dragonflies in Europe (Termaat et al. 2019, doi:10.1111/ddi.12913): species counts by trend class.
- Lady's slipper: long-term series for the Italian Alps and European Russia exist, but no numbers were extracted.

### Items not confirmed

- Whether the four invasive species are still on the Union list after the July 2025 update. The consolidated EUR-Lex text could not be opened.
- *Cypripedium calceolus* in HD Annex IV. The copy of Annex IV that was read did not show the plant list.
- National Red List and IUCN categories in general; they were not checked species by species.
- A complete Article 17 data download for 2019–2024. Search results showed national summaries and dashboards only; the UK values above are from the 2013–2018 cycle.
- A newer mountain gorilla census than 2018. None was found.
- BeeWalk percentage changes per species. Their table shows them graphically only, so values here are read off plots.
