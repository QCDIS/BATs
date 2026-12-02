# Mapping BAT outputs onto EU marine policy

The marine Biodiversity Analysis Tools (BATs) give the most direct support to obligations that ask for **where protected features are, how much of their habitat a site holds, and how that habitat may change under climate change**. The strongest links are four. The Nature Restoration Regulation asks national plans to set favourable reference areas and re-establishment areas "taking into account … projected changes … due to climate change" (Art. 14(2)). The Habitats Directive Art. 17 asks for "future prospects". MSFD criteria D1C4/D1C5 are primary for Habitats Directive species. The EU and regional 30 % protection targets need network gap analysis. As of 2 December 2026 none of the core directives has been amended. The Ocean Act has not been proposed (now "early 2027"). Draft national restoration plans were due on 1 September 2026. The third MSFD cycle is under way, with the Art. 11 monitoring update due on 15 October 2026. The EU sea area under protection stands at **13.8 %** against a 30 % goal. The BATs cannot yet supply habitat condition, seabed loss and pressure, non-indigenous species, bycatch, Art. 17 population and reference values, or seabird at-sea evidence. Their outputs are supporting information, not official assessments.

## 1. Purpose and scope

This document maps the outputs of the BMD marine BATs onto the EU legal acts, strategies, action plans and reporting obligations that concern marine biodiversity. It also covers the related regional sea conventions (OSPAR, HELCOM, Barcelona, Bucharest), the Bern Convention and the CBD Kunming-Montreal Global Biodiversity Framework (GBF). For each instrument it describes what the text says, by when, and which BAT outputs can help. It names the outputs as `src/BAT-Policy` writes them (README and PLAN-BATs_for_policy.md, sections 2, 3, 6 and 8). The pilot sites are NL2008001 Doggersbank and ESZZ16001 (Gulf of Lion canyon system), with comparison sites DE1003301 Doggerbank and NL2008002 Klaverbank.

**Status: as of December 2026. Access date for every source: 2026-12-02.** Everything the BATs and `policy_aggregator.py` produce is **supporting information, not an official assessment**. This document describes what the instruments say and how outputs can help. It is not legal advice, and it does not say what any authority has to do.

**How sources were checked.** The EUR-Lex web front end (eur-lex.europa.eu) blocked automated fetching: it returned a bot challenge (HTTP 202) or an empty body. Legal texts were therefore read in one of three ways:

- the official Journal text, through the EU Publications Office Cellar resolver (`http://publications.europa.eu/resource/celex/<CELEX>`): NRR, CFP, technical measures, INSPIRE, HVD, EMFAF, Space Programme, Climate Law, Biodiversity Strategy, Adaptation Strategy;
- legislation.gov.uk "as originally adopted" copies: MSFD articles, Decision 2017/848 Annex, MSP Directive Art. 15;
- the EUR-Lex page opened in a browser: Habitats and Birds Directives, consolidated.

The Cellar and legislation.gov.uk copies are original OJ versions, not consolidated ones. The legislation.gov.uk annex of Decision 2017/848 shows UK-adapted wording in places, but its criteria and tables are the same. Several Eionet, EEA/BISE and Council of Europe pages were unreachable on the access date (TLS errors, HTTP 503 or 403). Items that rest only on search snippets or background knowledge are marked "(unverified)" in the findings table and listed in section 6. The findings table cites the URL that was actually checked. Where that is not EUR-Lex, the canonical EUR-Lex link is given in section 7.

**URL check (2026-12-02).** Every URL in this document was requested once. 61 answered HTTP 200 directly. The 15 EUR-Lex links (and the ELI link of Delegated Regulation 2025/2191) answer automated requests with a bot challenge, so each was opened in a browser; all load and show the act cited. The Council press release of 30 Sep 2026, the Council of Europe Emerald barometer page and the EP Legislative Train page on climate resilience refuse automated requests (HTTP 403) but load in a browser. Five URLs could not be opened on the access date and remain unverified: three Eionet CDR pages (`cdr.eionet.europa.eu`, TLS/connection failure), the BISE State of Nature page (HTTP 503, "Temporary disruption to European Environment Agency online services") and the WISE-Marine Art. 8 view (`water.europa.eu`, connection failure). Re-check these once the EEA services are back.

## 2. Executive summary for policy makers

Ten hooks matter most. Each one names the BAT outputs that serve it.

**1. NRR Art. 14(2), climate projections in restoration plans.** Regulation (EU) 2024/1991 asks Member States to set favourable reference areas and "areas most suitable for re-establishment" while taking projected climate change into account. For species, it asks for sufficient habitat quantity and quality ([NRR OJ text](http://publications.europa.eu/resource/celex/32024R1991)). The SDM change under 5 SSPs × 2050/2100 (`species_indicators.csv`) and the refugia rasters (`refugia_*_cog.tif`) are the closest fit of any BAT output to any legal text. Draft plans were due **1 September 2026**. The Commission has 6 months to comment, and final plans follow about a year after submission ([Commission, 1 Sep 2026](https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en)). Revisions are due by **30 June 2032**.

**2. Habitats Directive Art. 17, "future prospects".** Art. 1(i) defines favourable status in forward-looking terms: a range "neither being reduced nor … likely to be reduced for the foreseeable future". `art17_support.csv` gives a future-prospects reading with a confidence label. The 2019–2024 reports were due in 2025. The State of Nature report was expected in "late 2026" but was not confirmed as published by 2 December 2026 ([Council 6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)). The SSP horizons (2050, 2100) are much longer than the roughly 12-year future-prospects horizon (unverified). They are best presented as climate-threat context.

**3. MSFD third cycle.** The Art. 8/9/10 updates were due 15 October 2024. The Art. 11 monitoring update was due **15 October 2026** (unverified). The programmes of measures follow, with dates not confirmed. Under Decision 2017/848, D1C4 (distribution) and D1C5 (habitat for the species) are primary criteria for Habitats Directive Annex II/IV/V species ([2017/848 Annex](https://www.legislation.gov.uk/eudn/2017/848/annex)). `msfd_broad_habitat_types.csv` gives the extent of the 22 benthic broad habitat types.

**4. 30/10 protection targets.** The Biodiversity Strategy aims to legally protect 30 % of EU seas and strictly protect 10 % by 2030. The EEA puts current marine protection at **13.8 %** (2024 data) and judges the target "unlikely" to be met ([EEA](https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas)). `network_comparison.csv`, `richness_*_cog.tif` and the refugia rasters support gap analysis and the choice of strictly protected areas. The GBF Target 3, OSPAR, HELCOM and Barcelona 30 % targets work the same way.

**5. CFP Art. 11 and the Dogger Bank.** Delegated Regulation (EU) 2025/2191 (OJ 29.10.2025) bans mobile bottom-contacting gear in parts of the Dogger Bank to protect sandbank habitat 1110. It covers the pilot **NL2008001** and the comparison site DE1003301 ([Council ST 12186/25](https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf)). Art. 11(3) asks the initiating Member State for "scientific evidence in support". Habitat maps, `protected_habitat_types.csv` and site briefs (`brief.html`) are this kind of evidence. `trends_protected_taxa.csv` and eDNA can help follow up the measures.

**6. Marine Action Plan.** Member States were asked to ban mobile bottom fishing in Natura 2000 MPAs that protect the seabed, to phase it out in all MPAs by 2030, and to adopt bycatch measures for named species by 2023/2024 ([COM(2023) 102](https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf)). No Commission progress report was found.

**7. Ocean Pact and Ocean Act.** The Ocean Pact (COM(2025) 281, 5 June 2025) announced an Ocean Act that would revise the MSP Directive. The Act is **not yet proposed**: the Commission now indicates early 2027 ([EP Legislative Train](https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act)). OceanEye was presented on 3 June 2026, and the Digital Twin of the Ocean is to be operational by 2030. The Argo workflow, RO-Crate and COG outputs align technically with this direction.

**8. MSP revisions.** 20 of 22 coastal Member States have adopted plans. The Commission finds that the ecosystem-based approach in most plans is "largely narrative" ([COM(2026) 174](https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf)). Protected-species richness and refugia layers can make it spatial.

**9. Regional conventions.**
- OSPAR's network covered 12.0 % of its maritime area at the end of 2025. Its Intermediate Assessment 2029 builds in climate change for the first time.
- HELCOM's Red List II (2025) replaces the 2013 lists. The protected list should be updated to it.
- Barcelona COP24 (December 2025) changed the SPA/BD Protocol Annex II/III. Its habitat Reference List is EUNIS-based, so it matches `protected_habitat_types.csv` directly.

**10. Data rules cut both ways.** The High-Value Datasets Regulation (2023/138) asks for environmental datasets, including Habitats Directive Art. 17 and MSFD data, to be released under CC BY 4.0 or more open terms ([HVD OJ text](http://publications.europa.eu/resource/celex/32023R0138)). Layers derived from the MPA Europe SDMs carry a CC BY-NC licence. They cannot become official high-value datasets without a licence change. The licence lineage recorded in the RO-Crate makes this visible.

## 3. Instruments, obligations and how BAT outputs help

### 3.1 Habitats Directive 92/43/EEC

**Legal basis and articles.** The latest consolidated text is dated 01.07.2013. No amendment since then was found ([HD consolidated](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701)). The marine-relevant articles are:
- Art. 1(e) and 1(i): favourable conservation status. A species' range must be "neither being reduced nor … likely to be reduced for the foreseeable future", and there must be, and "will probably continue to be", a sufficiently large habitat.
- Art. 4: site proposal on the Annex III criteria, adapted "in the light of the results of the surveillance". SACs to be designated within six years of SCI adoption.
- Art. 6: conservation measures (6(1)), avoiding deterioration (6(2)), appropriate assessment (6(3)) and derogation (6(4)).
- Art. 11: surveillance across the whole territory.
- Art. 12(4): a system to monitor incidental capture and killing of Annex IV(a) species.
- Art. 17: a report every six years, plus a Commission composite report "not later than two years after receipt".

Annex I marine types are 1110–1180 and 8330; 1120\* Posidonia beds and 1150\* coastal lagoons are priority types. Annex IV(a) lists all cetaceans and all marine turtles. Annex II lists harbour porpoise, bottlenose dolphin, three seals, monk seal\*, loggerhead\* and green turtle\*, sturgeon\*, *Alosa* spp. and sea lamprey.

**Obligations and status.** The 2019–2024 Art. 17 reports ("2025 reporting") were due in 2025. The Commission says so, and a CDR snippet gives the date as 31 July 2025 (unverified). The Commission told the Council in February 2026 that the EEA's next State of Nature report was "due in late 2026" ([Council 6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)). BISE said 2027 (unverified). Publication by 2 December 2026 could not be confirmed. Under Art. 17(2) the composite report falls due about July 2027 at the latest.

Species are assessed on Range, Population, Habitat for the species and Future prospects. Habitats are assessed on Range, Area, Structure and functions and Future prospects. Future prospects come from a matrix of future trends, which weigh threats against measures, and current status. Range may be calculated "using a modelling tool … from modelled distribution" ([JNCC 2026](https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf)).

The directive has not been amended. A stress test of both nature directives runs through 2026, with a final report due at the end of 2026; publication was not confirmed. Its scope includes Art. 6, monitoring and reporting, and annex updates ([Green Forum](https://green-forum.ec.europa.eu/nature-and-biodiversity/stress-test-birds-and-habitats-directives_en)). The Omnibus VIII regulation on speeding up environmental assessments streamlines Art. 6(3) assessment without amending the directive. The Council agreed its mandate on 30 September 2026 ([Council](https://www.consilium.europa.eu/en/press/press-releases/2026/09/30/simplification-council-agrees-negotiating-stance-to-fast-track-environmental-assessments/)).

**How BAT outputs help.**
- `eu_protected_marine_species.csv` and `eu_protected_marine_habitats.csv` give the Annex II/IV/V and Annex I checklist for any area.
- `species_indicators.csv` and `art17_support.csv` provide, per taxon:
  - modelled habitat for the species now;
  - the share of regional suitable habitat inside the site, which is evidence for Art. 4/Annex III site importance and the Art. 17(2) "contribution of Natura 2000";
  - projected change per SSP and period;
  - a future-prospects reading (poor, inadequate, uncertain, good or slight decline) with a high/medium/low confidence label.
- `protected_habitat_types.csv` lists 1110, 1120\*, 1170 and 1180 as EUSeaMap-based candidates. 1120\* is a priority type, which brings in the stricter Art. 6(4) second subparagraph.
- `richness_*_cog.tif` and `refugia_*_cog.tif` give spatial context for Art. 6(3) screening.
- `edna_protected_detections.csv`, the Darwin Core occurrences and `trends_protected_taxa.csv` add presence evidence for Art. 11 surveillance.

**Limits.** The SSP periods (2030–2050 and 2080–2100) run well past the roughly 12-year future-prospects horizon of the 2013–2018 guidelines; the 2019–2024 horizon is unverified. The model readings fit best as evidence of climate "threats" feeding the future-trend judgement, not as the conclusion itself. The BATs give no population size, no Favourable Reference Values, no structure-and-functions condition and no bycatch monitoring. The habitat types 1130, 1140, 1150, 1160 and 8330 cannot be inferred from EUNIS.

### 3.2 Birds Directive 2009/147/EC

**Legal basis and articles.** Art. 4(1)–(2) asks Member States to classify the most suitable territories as SPAs "in the geographical sea and land area". This covers Annex I species and regularly occurring migratory species, including moulting, wintering and staging areas. Art. 4(3) requires SPAs to form "a coherent whole". Art. 12(1), as amended by Regulation (EU) 2019/1010, sets a six-yearly report "in the same year as" the Habitats Directive Art. 17 report, in an aligned format ([BD consolidated](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626); [2019/1010](http://publications.europa.eu/resource/celex/32019R1010)).

**Status.** The 2019–2024 Art. 12 reports were due in 2025 ([Council 6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)). The directive is unamended, and the same stress test covers it.

**How BAT outputs help, and limits.** The protected species list carries Birds Directive Annex I seabirds. SDM outputs and `trends_protected_taxa.csv` can add context where seabird taxa are modelled or recorded. The BATs hold no seabird at-sea survey or tracking data, so they cannot support SPA identification or Art. 12 population trends in a meaningful way. See section 5.

### 3.3 Bern Convention and the Emerald Network

**Framework.** Resolution No. 8 (2012) sets six-yearly reporting on conservation status. For 2019–2024 the Bern Convention adopted the EU Art. 17 approach. JNCC confirms this and notes that birds were not included in the 2019–2024 Resolution 8 round ([JNCC 2026](https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf)). Three further points rest only on snippets (unverified):
- the 2019–2024 format is T-PVS/PA(2024)14;
- a 2023 working group proposed that marine features be reported voluntarily;
- the Emerald barometer draws on EU Parties' Art. 12/17 data.

**How BAT outputs help.** EU Member States in practice meet these duties through Natura 2000 and Art. 17. For non-EU Parties such as the UK and Norway, `art17_support.csv` uses the same parameter logic. The protected list does not include Bern Appendices, which is a known gap.

### 3.4 MSFD 2008/56/EC, Decision (EU) 2017/848 and the MSFD review

**Legal basis and articles.**
- Art. 17 sets a six-yearly update of the assessment (Art. 8), the GES determination (Art. 9), targets (Art. 10), monitoring (Art. 11) and programmes of measures (Art. 13) ([Art. 17](https://www.legislation.gov.uk/eudr/2008/56/article/17)).
- Art. 13(4) asks programmes of measures to include spatial protection measures that build "coherent and representative networks" of MPAs, including SACs, SPAs and regional-convention MPAs ([Art. 13](https://www.legislation.gov.uk/eudr/2008/56/article/13)).
- Decision 2017/848 sets the criteria:
  - D1C4 (distributional range) and D1C5 (habitat for the species) are primary for Habitats Directive Annex II/IV/V species;
  - D1C1 (bycatch) and D1C2 (abundance) are primary;
  - D2C1 (new non-indigenous species per 6-year period) is primary;
  - D6C1–D6C5 cover seabed loss and disturbance, with D6C4/D6C5 assessed per benthic broad habitat type;
  - Table 2 lists 22 benthic broad habitat types keyed to EUNIS codes MA–MG ([2017/848 Annex](https://www.legislation.gov.uk/eudn/2017/848/annex)).
- In June 2023 EU Marine Directors endorsed seabed thresholds: no more than 2 % of seabed irreversibly lost and no more than 25 % adversely affected ([Commission](https://environment.ec.europa.eu/news/eu-green-week-first-ever-eu-wide-criteria-seabed-protection-2023-06-08_en)).

**Deadlines and status.** The third cycle is labelled 2024–2030, and the Art. 8/9/10 updates were due 15 October 2024 ([DG ENV](https://environment.ec.europa.eu/topics/marine-and-coastal-environment/implementation-marine-strategy-framework-directive_en)). No Commission Art. 12 assessment of the 2024 reports was found. The Art. 11 monitoring update was due 15 October 2026 through Reportnet 3, and guidance GD21 was adopted on 24 April 2026 (both unverified, snippets). A third-cycle programme of measures around 2027, reported by 31 March 2028, is an inference only. The evaluation SWD(2025) 50 (6 March 2025) found GES not reached by 2020 and pointed to "data issues" ([Commission](https://environment.ec.europa.eu/news/commission-evaluates-sea-protection-and-bathing-water-quality-laws-2025-03-06_en)). A revision consultation ran from 16 December 2025 to 9 March 2026, to be coordinated with the Ocean Act ([Commission](https://environment.ec.europa.eu/news/commission-launches-consultation-marine-protection-rules-2025-12-16_en)). No legislative proposal was found by 2 December 2026, so the Directive and Decision 2017/848 stand unchanged.

**How BAT outputs help.**
- `msfd_broad_habitat_types.csv` and `msfd_support.csv` give broad habitat type extent and heterogeneity, derived from the EUNIS zone and substrate. This is the "natural extent" denominator that the D6C4/D6C5 percentages need.
- `species_indicators.csv` serves D1C4/D1C5 for Habitats Directive species. The SSP projections help separate climate-driven range shifts from pressure effects.
- eDNA detections, Darwin Core occurrences and alpha/beta diversity fit the Art. 11 monitoring update.
- `trends_protected_taxa.csv` is at most a proxy for D1C2, because occurrence reporting rates are not abundance.
- `network_comparison.csv` and `brief.html` support the Art. 13(4) MPA-network element.

**Limits.** The BATs measure no loss or pressure (D6C1–D6C5), do not flag non-indigenous species (D2), and have no bycatch data (D1C1). Reference regions are rectangles, not official MSFD sub-region polygons.

### 3.5 Nature Restoration Regulation (EU) 2024/1991

**Legal basis and articles.** The Regulation entered into force on 18 August 2024 ([NRR OJ text](http://publications.europa.eu/resource/celex/32024R1991)).

Art. 5 covers marine ecosystems:
- 5(1): restoration measures on at least 30 % / 60 % / 90 % of the area of Annex II groups 1–6 that is not in good condition, by 2030 / 2040 / 2050. Group 7 (soft sediments down to 1,000 m) has its own targets.
- 5(2): re-establishment towards the favourable reference area (30 % / 60 % / 100 %).
- 5(5): restoring the habitats of Annex III species, Habitats Directive Annex II/IV/V marine species and Birds Directive birds.
- 5(6): choosing the "most suitable areas" from Art. 17, Art. 12 and MSFD reporting.
- 5(7): making unknown condition known, for at least 50 % of groups 1–6 by 2030 and all of them by 2040.
- 5(8): ecological coherence and connectivity.

Annex II uses the EUNIS marine typology as revised in 2022, cross-walked to Habitats Directive Annex I types. Annex III lists 22 entries, mainly elasmobranchs and salmonids.

The planning articles set out what a plan contains:
- Art. 14(2): habitat area and maps, area not in good condition, favourable reference area "taking into account … projected changes to environmental conditions due to climate change", and the areas most suitable for re-establishment "in view of ongoing and projected changes … due to climate change".
- Art. 15(3)(a): "indicative maps of potential areas to be restored".
- Art. 20: monitoring at least every 6 years. Art. 20(8) asks for INSPIRE-compliant public data. Art. 20(9) names GIS, Copernicus, "artificial intelligence, advanced data analysis".
- Art. 21: reporting, including "geographically referenced maps".

**Deadlines and status.**
- Draft plans (Art. 16): 1 September 2026. Counts of submissions conflict between secondary sources: 7 submitted vs 20 missing (unverified).
- Commission observations: within 6 months, so around 1 March 2027.
- Final plans: within one year of submission ([Commission](https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en)).
- Plan format: Implementing Regulation (EU) 2025/912, submitted via Reportnet 3 ([2025/912](http://publications.europa.eu/resource/celex/32025R0912)).
- Reports: area under restoration by 30 June 2028 and then every 3 years; a full report with maps by 30 June 2031.
- Plan revisions: by 30 June 2032 and 2042, taking climate projections into account.
- Commission evaluation: by 31 December 2033 (Art. 26).

**How BAT outputs help.**
- The SDM SSP change in `species_indicators.csv` and `refugia_*_cog.tif` answer Art. 14(2)'s climate-projection inputs for species habitats and re-establishment areas.
- `richness_*_cog.tif` and the share of regional habitat support the "most suitable areas" choice under Art. 5(6).
- `protected_habitat_types.csv` and the EUNIS class maps link to Annex II groups. The EUNIS codes overlap, for example MB252 *Posidonia*, which corresponds to 1120.
- The heterogeneity ratio and terrain speak to connectivity and coherence under Art. 5(8).
- eDNA and trend outputs feed Art. 20 monitoring.
- The COG maps match the Art. 15(3)(a) and Art. 21(2) map requirements.

**Limits.** The BATs do not assess habitat condition, so they cannot fill the Art. 5(7) "unknown condition" gap. The six MPA Europe habitat products (seagrass, kelp, maerl, corals, bivalve beds, polychaete reefs), which correspond closely to Annex II groups 1–5, are not read yet. The protected list has no NRR Annex III column.

### 3.6 EU Biodiversity Strategy for 2030, COM(2020) 380

**Commitments.** The strategy commits to legally protect at least 30 % of EU sea and strictly protect at least a third of that (10 %). All protected areas are to be effectively managed with "clear conservation objectives and measures" and monitoring. Strict protection is aimed at areas of "very high biodiversity value or potential" that "are the most vulnerable to climate change". Member States were to show significant progress by the end of 2023, and the Commission was to assess progress by 2024 ([COM(2020) 380](http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1)). Under target 4, protected habitats and species are to show no deterioration, and at least 30 % of those not in favourable status are to reach it or show a positive trend by 2030 ([Council 6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)).

**Status.** EU marine protected-area coverage is 13.8 % (2024 data), and the 30 % target is "unlikely" to be met ([EEA](https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas)). No 2024 assessment and no mid-term review were found. The criteria guidance SWD(2022) 23 could not be verified.

**How BAT outputs help.** `network_comparison.csv` and the dashboard show which areas add unique protected taxa or habitat types. Richness and refugia rasters point to candidate areas of high value that are climate-stable, which fits the strict-protection criteria. `brief.html` supports the "effectively manage … clear conservation objectives" commitment. `art17_support.csv` and `trends_protected_taxa.csv` give context for target 4.

### 3.7 Marine Action Plan, COM(2023) 102 (21 February 2023)

**Actions.**
- By the end of March 2024, Member States were to adopt measures or joint recommendations banning mobile bottom fishing in Natura 2000 MPAs that protect the seabed and marine species.
- They were to outline the phase-out in all MPAs by 2030, with a detailed plan for at least 20 % of their waters, and publish roadmaps.
- Bycatch measures were due for harbour porpoise (Baltic Proper, Black Sea, Iberian Atlantic) and common dolphin (Bay of Biscay) by the end of 2023.
- Bycatch measures for angel sharks, common skate, guitarfish, sturgeons, marine turtles, Balearic shearwater, monk seal and others were due by the end of 2024.
- Member States should set D6 seabed thresholds under Decision 2017/848.
- By 2030, strict protection of important spawning and nursery areas ([COM(2023) 102](https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf)).

**Status.** No Commission report on the roadmaps was found.

**How BAT outputs help.** `species_indicators.csv` covers named bycatch species where they are modelled. Seabed broad habitat and protected habitat tables support the bottom-fishing plans. The BATs hold no fishing-effort data.

### 3.8 European Ocean Pact (2025), Ocean Act, OceanEye and the Digital Twin of the Ocean

**What it is.** The Ocean Pact, COM(2025) 281 (5 June 2025), is a non-legislative Communication whose first priority is "protecting and restoring ocean health". It announces an Ocean Act "by 2027" built on a revised MSP Directive, an ocean observation initiative, an operational Digital Twin of the Ocean by 2030, and blue carbon reserves ([Ocean Pact](https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en)).

**Milestones in 2026.**
- Ocean Act consultation: 23 April to 16 July 2026.
- OceanEye presented: 3 June 2026.
- CFP evaluation: 30 April 2026.
- Vision 2040 for fisheries and aquaculture: 20 October 2026.

As of 20 November 2026 the Ocean Act was still "Announced", with no proposal. The Commission now intends early 2027 ([EP train](https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act)).

**How BAT outputs help.** The Argo workflow, RO-Crate, COG rasters and Darwin Core records fit a cloud data lake model. EMODnet and Copernicus Marine together form the EDITO data lake ([EMODnet](https://emodnet.ec.europa.eu/en/partnership/emodnet-european-digital-twin-ocean-edito)). EDITO's technical requirements were not checked.

### 3.9 MSP Directive 2014/89/EU, with RED III acceleration areas

**Obligations.** Member States were to transpose by 18 September 2016 and adopt plans by 31 March 2021 ([Art. 15](https://www.legislation.gov.uk/eudr/2014/89/article/15)). The second implementation report, COM(2026) 174 (29 April 2026), found three things:
- 20 of 22 coastal Member States have plans; Greece and Croatia have not yet covered all their waters.
- The ecosystem-based approach is "largely narrative" outside a few plans.
- Data and monitoring are fragmented. A review is forthcoming, and the Ocean Act will build on the MSP revision ([COM(2026) 174](https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf)).

**Renewables acceleration areas (partly unverified).** Council Recommendation (EU) 2024/1343 calls MSP "a key tool" for identifying renewables acceleration areas under RED III Arts 15b/15c. The Art. 15c text, its 21 February 2026 deadline and the exclusion of Natura 2000 areas were not verified.

**How BAT outputs help.** Richness, refugia, heterogeneity hotspot and terrain rasters, together with site briefs, can serve as environmental-sensitivity layers for plan revisions, SEA and acceleration-area screening.

### 3.10 Common Fisheries Policy, Regulation (EU) No 1380/2013, Art. 11

**Legal basis.** Art. 2(3) sets the ecosystem-based approach. Art. 11(1) allows national measures for own-flag vessels where needed for MSFD Art. 13(4), Birds Directive Art. 4 or Habitats Directive Art. 6. Where other Member States have a direct management interest, Art. 11(2)–(3) provides for Commission delegated acts on a joint recommendation. The initiating state supplies a "rationale, scientific evidence in support". Other states have six months to submit a joint recommendation, and the Commission three months to adopt. Art. 18(5) asks for joint recommendations "based on the best available scientific advice" ([CFP](http://publications.europa.eu/resource/celex/32013R1380)).

**Pilot relevance.**
- Delegated Regulation (EU) 2023/340 protects 1110, 1170 and harbour porpoise in German sites, including **DE1003301 Doggerbank**. It also covers Dutch sites including **Klaverbank (NL2008002)** ([2023/340](http://publications.europa.eu/resource/celex/32023R0340)).
- Delegated Regulation (EU) 2025/2191 (OJ 29.10.2025) covers **DE1003301 and NL2008001** for 1110 sandbanks and Kattegat sites for harbour porpoise. The process ran from discussions in 2008 to a joint recommendation in 2019, an updated one in 2023, a positive STECF assessment in 2024 and the act in 2025. The conservation status of 1110 was "still assessed as unfavourable" ([Council ST 12186/25](https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf); [BOE OJ mirror](https://www.boe.es/doue/2025/2191/L00001-00008.pdf)).
- The CFP evaluation (30 April 2026) found "slow progress". No proposal to revise the CFP was found.

**How BAT outputs help.** For a new joint recommendation, Doggersbank-style briefs, `protected_habitat_types.csv`, terrain and SDM maps for harbour porpoise are the kind of supporting evidence Art. 11(3) describes. After a measure is adopted, `trends_protected_taxa.csv` and eDNA can show whether conditions change. A 2026 Kattegat draft act exists but is unverified.

### 3.11 Technical measures Regulation (EU) 2019/1241 and deep-sea Regulations 2016/2336 and 2022/1614

**Regulation 2019/1241** ([OJ text](http://publications.europa.eu/resource/celex/32019R1241)):
- Art. 10 prohibits catching Habitats Directive Annex IV fish and Annex I (2019/1241) species.
- Art. 11 prohibits catching Habitats Directive Annex II/IV marine mammals and reptiles and Birds Directive seabirds.
- Art. 12 bans listed gears in sensitive-habitat areas and allows VME closures via CFP Art. 11.
- Art. 15 and Annex XIII allow regional bycatch measures through joint recommendations, including mandatory acoustic deterrents in listed areas.
- Art. 31 sets a Commission report every three years (2020, 2023, 2026). The 2026 report was not found.

**Regulation 2016/2336** applies VME encounter rules below 400 m ([OJ text](http://publications.europa.eu/resource/celex/32016R2336)). **Implementing Regulation 2022/1614** closes 87 VME areas at 400–800 m to bottom gears ([OJ text](http://publications.europa.eu/resource/celex/32022R1614)).

**How BAT outputs help.** The protected species list carries a 2019/1241 column, so SDMs and eDNA can show where prohibited species have suitable habitat or were detected. Terrain and EUNIS maps can be compared with the VME polygons in the Gulf of Lion canyon pilot style. All of this is context only: there is no fishing-effort or bycatch data.

### 3.12 Climate Adaptation Strategy, Climate Law, EUCRA and the 2026 resilience package

**What the instruments say.**
- COM(2021) 82 makes nature-based solutions cross-cutting. It names protecting and restoring "coastal and marine ecosystems" as no-regret options and closes ocean knowledge gaps through Copernicus and EMODnet ([COM(2021) 82](http://publications.europa.eu/resource/celex/52021DC0082)).
- Climate Law Art. 5(4) asks for national adaptation strategies "based on robust climate change and vulnerability analyses" that promote ecosystem-based adaptation ([2021/1119](http://publications.europa.eu/resource/celex/32021R1119)).
- EUCRA (11 March 2024) identified 36 major risks ([EEA](https://www.eea.europa.eu/en/analysis/publications/european-climate-risk-assessment)).
- On 27 October 2026 the Commission presented a resilience package with a proposed European Climate Resilience Law, COM(2026) 720. Its marine content was not verified ([EP train](https://www.europarl.europa.eu/legislative-train/theme-a-new-plan-for-europe-s-sustainable-prosperity-and-competitiveness/file-european-framework-for-climate-resilience-(1))).

**How BAT outputs help.** SSP-based habitat change and refugia are exactly the kind of vulnerability analysis these texts describe.

### 3.13 INSPIRE Directive 2007/2/EC and its 2025 revision proposal

**Relevant themes.** I.9 Protected sites, III.15 Oceanographic geographical features, III.16 Sea regions, III.17 Bio-geographical regions, III.18 Habitats and biotopes, and III.19 Species distribution ([INSPIRE](http://publications.europa.eu/resource/celex/32007L0002)).

**Revision.** Procedure 2025/0393(COD) (10 December 2025, Omnibus VIII) would remove the implementing-rule empowerments, including interoperability, and move data access to data.europa.eu. It was not adopted as far as found ([OEIL](https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1878164)).

**How BAT outputs help.** The COG rasters and CSV tables map onto these themes. Publishing them with DCAT-AP metadata would fit the proposed direction (an inference). NRR Art. 20(8) also refers to INSPIRE.

### 3.14 Open Data Directive (EU) 2019/1024 and High-Value Datasets Regulation (EU) 2023/138

**Scope.** Regulation 2023/138 applies from 9 June 2024 (computed date). Its environment category covers the INSPIRE themes above. It also covers data under Habitats Directive Arts 4, 6, 16 and 17, Birds Directive Arts 4, 9 and 12, and MSFD Arts 6–11, 13, 14, 17–19, 26 and 27. These are to be released under CC0, CC BY 4.0 or "equivalent or less restrictive" licences ([HVD](http://publications.europa.eu/resource/celex/32023R0138)). The Digital Omnibus (COM(2025) 837) would fold the Open Data Directive into the Data Act (unverified).

**Licence conflict.** The MPA Europe SDMs are CC BY-NC 4.0. They are not themselves high-value datasets, but any official layer derived from them conflicts with the HVD licence condition. The RO-Crate keeps the licence lineage explicit.

### 3.15 Reporting Regulation (EU) 2019/1010 and EEA Reportnet

Regulation 2019/1010 aligned Birds Directive Art. 12 with the Art. 17 six-year cycle and changed INSPIRE reporting: an annual summary by 31 March and an annual EEA overview ([2019/1010](http://publications.europa.eu/resource/celex/32019R1010)). Art. 17, MSFD and NRR plan submissions run through Reportnet 3. The EEA's obligations database (ROD) was unreachable, so obligation IDs are unverified. The BATs do not yet write Reportnet schemas. Their CSV tables are a step toward them.

### 3.16 EMODnet, Copernicus Marine and the EU Digital Twin of the Ocean

**Legal basis.** EMFAF Regulation 2021/1139 Art. 32 funds marine knowledge for "monitoring and site designation and management requirements" under the nature directives and for MSP. Art. 52 supports EMODnet ([EMFAF](http://publications.europa.eu/resource/celex/32021R1139)). Copernicus marine monitoring is part of Space Programme Regulation 2021/696 ([OJ text](http://publications.europa.eu/resource/celex/32021R0696)). EMODnet is the in-situ component of the Digital Twin of the Ocean.

**How BAT outputs help.** The BATs already read EMODnet bathymetry and EUSeaMap, OBIS and MPA Europe data. Their Darwin Core eDNA output can flow back to OBIS and EMODnet Biology.

### 3.17 OSPAR

**Framework.**
- NEAES 2030 was adopted in 2021 and amended at Vigo on 26 June 2025. Objective S5.04 is recovery of species and benthic and pelagic habitats.
- The policy objective is an MPA and OECM network covering at least 30 % of the maritime area by 2030 ([NEAES](https://www.ospar.org/convention/strategy)).

**Status.**
- At the end of 2025 the network had 625 MPAs covering 12.0 %. The Greater North Sea was at 22.0 %. The network "cannot yet be considered ecologically coherent" ([MPA status 2025](https://oap.ospar.org/en/versions/3771-en-1-0-0-mpa-status-2025/)).
- The Threatened and/or Declining list is Agreement 2008-06, revised in 2021. New status assessments (cod, *Sabellaria spinulosa*, Azorean limpet, maerl) were approved on 25 June 2026.
- RAP-Benthic covers shelf and slope down to 800 m.
- The Intermediate Assessment 2029 integrates climate change "across all assessments for the first time" ([OSPAR 2026](https://www.ospar.org/news/osparcommission2026)).
- Vigo extended the maritime area to Macaronesia.

**How BAT outputs help.** The protected list includes OSPAR species, and the SDMs cover 41 of the 42 OSPAR species. SSP projections suit the IA 2029 climate integration. `network_comparison.csv` speaks to coherence. OSPAR habitats have no EUNIS codes in the list, so they cannot yet be matched to habitat maps.

### 3.18 HELCOM

**Framework.** The updated BSAP (2021) sets actions "by 2030 at the latest". These include an MPA network covering at least 30 % of the Baltic, one third of it strictly protected ([BSAP](https://helcom.fi/baltic-sea-action-plan/)). Coverage was about 16.5 % in 2023 ([HELCOM 2023](https://stateofthebalticsea.helcom.fi/wp-content/uploads/2023/11/Protection-and-restoration-chapter.pdf)). Action B7 asks that the MPA network protect red-listed species and biotopes by 2030.

**Red List II and HOLAS.** Red List II (BSEP 205/206, 2025) has 95 threatened species, up from 69 in 2013, and 15 threatened biotopes and habitats, down from 25. Part of the change reflects a new data-driven method ([Red List II species](https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-species-2025.pdf)). HOLAS 4 covers 2022–2027 and reports in 2029 ([HOLAS](https://helcom.fi/baltic-sea-trends/holistic-assessments/)).

**How BAT outputs help.** Trends and eDNA from 2022–2027 can feed HOLAS 4. Briefs can report B7-style coverage. Two things are needed first: updating the HELCOM columns of the protected list to Red List II, and a crosswalk from HELCOM HUB to EUNIS.

### 3.19 Barcelona Convention (UNEP/MAP)

**Framework.**
- The EU is party to the SPA/BD Protocol (Council Decision 1999/800/EC). Annex amendments bind the Union, and the Council text links them to the MSFD ([Council ST 14612/25](https://data.consilium.europa.eu/doc/document/ST-14612-2025-INIT/en/pdf)).
- COP24 (Cairo, 2–5 December 2025) considered adding 3 cartilaginous fishes and 6 sponges to Annex II and moving 4 elasmobranchs from Annex III to Annex II. The final text was not seen.
- Decision IG.27/6 adopted the EcAp Roadmap 2026–2035 and an upgraded IMAP.
- The Cairo Declaration commits to 30 % protection by 2030. COP25 will be in Croatia in 2027 ([UNEP/MAP](https://www.unep.org/unepmap/news/news/cop24-reaffirms-mediterranean-commitment-environmental-protection-and-sustainable)).
- The 2019 habitat Reference List (IG.24/7) uses the revised EUNIS codes ([IG.24/7](https://www.rac-spa.org/sites/default/files/doc_cop/cop21/decision_24_7_eng.pdf)).
- MED QSR 2023 covers 2018–2023 ([WeDocs](https://wedocs.unep.org/20.500.11822/46733)).

**How BAT outputs help.** For the ESZZ16001 pilot, `protected_habitat_types.csv` matches Barcelona entries at EUNIS level 3 as candidates and deeper entries as possible sub-types. SDMs can serve as proxies for IMAP CI3 (species distribution) and habitat extent for CI1 (unverified CI wording). The Barcelona columns of the protected list may predate the COP24 changes.

### 3.20 Black Sea (Bucharest Convention), briefly

The Bucharest Convention (in force 1994) is implemented through the Strategic Action Plan, amended in 2009, and a Biodiversity Protocol adopted in 2002 ([UNEP](https://www.unep.org/en/bucharest-convention)). The EU is not a Contracting Party (unverified, observer). Bulgaria and Romania apply the MSFD there. The BATs can be run for Black Sea areas, but the protected list has no Black Sea convention column.

### 3.21 CBD Kunming-Montreal Global Biodiversity Framework

**Targets and EU position.** Target 3 aims to conserve at least 30 % of coastal and marine areas by 2030 through protected areas and OECMs, prioritising areas important for biodiversity ([CBD](https://www.cbd.int/gbf/targets/3)). The EU uploaded national targets for all GBF targets in July 2024 and treats the Biodiversity Strategy as its NBSAP ([CBD EU profile](https://www.cbd.int/countries/profile?country=eur)).

**Status.** 7th national reports were due 28 February 2026 (unverified). COP17 in Yerevan (19–31 October 2026) found the world behind on 22 of 23 targets. COP18 will be in 2028 ([Carbon Brief](https://www.carbonbrief.org/cop17-key-outcomes-agreed-at-the-un-biodiversity-conference-in-yerevan)).

**How BAT outputs help.** Indirectly, through EU reporting: Art. 17, MSFD and NRR Art. 21 feed the EU's national reports. Network and richness outputs relate to Target 3, NRR-oriented outputs to Target 2 and species outputs to Target 4. The wording of Targets 2 and 4 was not verified.

## 4. Findings table

| # | Instrument | Article / provision | Finding (obligation or action) | Deadline / status | Relevant BAT output(s) | Source URL |
|---|---|---|---|---|---|---|
| 1 | Habitats Directive | Art. 1(i) | Species FCS: range not "likely to be reduced for the foreseeable future"; sufficient habitat will "probably continue" | In force; unamended (consolidated 2013) | `species_indicators.csv`, `art17_support.csv` (SSP change) | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 2 | Habitats Directive | Art. 1(e) | Habitat FCS: range and area stable or increasing; structure and functions likely to continue | In force | `protected_habitat_types.csv`, `msfd_broad_habitat_types.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 3 | Habitats Directive | Art. 4(1), Annex III | Site lists on Annex III criteria; adapted in light of Art. 11 surveillance | Ongoing | Share of regional suitable habitat, `network_comparison.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 4 | Habitats Directive | Art. 4(4) | Designate SCIs as SACs within 6 years at most | Ongoing | `brief.html` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 5 | Habitats Directive | Art. 6(1)–(2) | Conservation measures for SACs; avoid deterioration and disturbance | Ongoing | `brief.html`, `trends_protected_taxa.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 6 | Habitats Directive | Art. 6(3)–(4) | Appropriate assessment; IROPI and compensation; stricter rules for priority types (e.g. 1120\*) | Ongoing | `richness_*_cog.tif`, `protected_habitat_types.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 7 | Habitats Directive | Art. 11 | Surveillance of conservation status across the whole territory | Continuous | `edna_protected_detections.csv`, Darwin Core, `trends_protected_taxa.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 8 | Habitats Directive | Art. 12(4) | Monitor incidental capture and killing of Annex IV(a) species (cetaceans, turtles) | Continuous | SDM context only (no bycatch data) | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 9 | Habitats Directive | Art. 17(1) | Six-yearly report on measures, conservation status and surveillance | 2019–2024 due 31 Jul 2025 (unverified; "due in 2025" confirmed) | `art17_support.csv` | https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf |
| 10 | Habitats Directive | Art. 17 format | Parameters: range, population, habitat for species, future prospects; matrix of threats vs measures | 2019–2024 guidelines June 2023 (unverified) | `art17_support.csv` (future prospects, confidence) | https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf |
| 11 | Habitats Directive | Art. 17 format | Range may be calculated from modelled distribution | 2019–2024 cycle | `species_indicators.csv` (suitable area) | https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf |
| 12 | Habitats Directive | Art. 17 future prospects | Horizon about 12 years, shorter than SSP 2050/2100 | (unverified) | SSP change as climate-threat context | https://cdr.eionet.europa.eu/help/habitats_art17/Reporting2025/Final%20Guidelines%20Art.%2017_2019-2024.pdf/ |
| 13 | Habitats Directive | Art. 17(2) | Commission composite report within 2 years of receipt; State of Nature due late 2026 | Not confirmed published by 2 Dec 2026; BISE says 2027 (unverified) | `network_comparison.csv` (Natura 2000 contribution) | https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf |
| 14 | Habitats Directive | Annex I | Marine types 1110–1180, 8330; 1120\*, 1150\* priority | In force | `protected_habitat_types.csv` (1110/1120/1170/1180 candidates) | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 15 | Habitats Directive | Annexes II, IV, V | Marine species incl. all cetaceans and turtles (IV), seals, sturgeon, maerl (V) | In force | `eu_protected_marine_species.csv`, `assessability_gaps.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 16 | Habitats + Birds Directives | Stress test | Fitness-check update: Art. 6, monitoring and reporting, annex updates | Final report end 2026; not confirmed published | RO-Crate, `assessability_gaps.csv` | https://green-forum.ec.europa.eu/nature-and-biodiversity/stress-test-birds-and-habitats-directives_en |
| 17 | Habitats + Birds Directives | Omnibus VIII (RSEA) | Streamlines Art. 6(3) assessments; does not amend the directives | Council mandate 30 Sep 2026; awaits EP | Site briefs for faster screening | https://www.consilium.europa.eu/en/press/press-releases/2026/09/30/simplification-council-agrees-negotiating-stance-to-fast-track-environmental-assessments/ |
| 18 | Birds Directive | Art. 4(1)–(2) | Classify most suitable territories as SPAs "in the geographical sea and land area" | Ongoing | Protected list (BD Annex I); no at-sea seabird data | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 |
| 19 | Birds Directive | Art. 4(3)–(4) | SPAs to form a coherent whole; avoid deterioration (HD Art. 6(2)–(4) via Art. 7) | Ongoing | `network_comparison.csv` (limited) | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 |
| 20 | Birds Directive | Art. 12(1) | Six-yearly report in same year as HD Art. 17; aligned format | 2019–2024 due 2025 | `trends_protected_taxa.csv` (birds, limited) | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 |
| 21 | Bern Convention | Resolution No. 8 (2012) | Six-yearly reporting; 2019–2024 uses EU Art. 17 approach; birds excluded | 2019–2024 round | `art17_support.csv` (non-EU Parties) | https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf |
| 22 | Bern Convention | T-PVS/PA(2024)14; PA(2023)06 | 2019–2024 format; marine features reportable voluntarily | (unverified) | `art17_support.csv` | https://rm.coe.int/pa06e-2023-report-4th-meeting-ad-hoc-working-group-on-reporting/1680ad54a4 |
| 23 | Bern Convention | Emerald Network | Barometer uses EU Parties' Art. 12/17 data | Online; page checked in a browser 2026-12-02 | Indirect via Art. 17 | https://www.coe.int/en/web/bern-convention/-/launch-of-emerald-network-barometer-and-national-summary-dashboards-of-the-first-reporting-under-resolution-no-8-2012- |
| 24 | MSFD | Art. 17(2) | Six-yearly review of Art. 8, 9, 10, 11, 13 elements | Third cycle "2024–2030" | All tables | https://www.legislation.gov.uk/eudr/2008/56/article/17 |
| 25 | MSFD | Arts 8, 9, 10 | Updated assessment, GES and targets | Due 15 Oct 2024; no Commission Art. 12 assessment found | `msfd_broad_habitat_types.csv`, `species_indicators.csv` | https://environment.ec.europa.eu/topics/marine-and-coastal-environment/implementation-marine-strategy-framework-directive_en |
| 26 | MSFD | Art. 11 | Updated monitoring programmes via Reportnet 3; GD21 guidance 24 Apr 2026 | Due 15 Oct 2026 (unverified) | eDNA Darwin Core, alpha/beta diversity, `trends_protected_taxa.csv` | https://cdr.eionet.europa.eu/help/msfd/2024/Documents/Webinar_MSFD_Reporting_Arts_11and7_05-03-2026_FINAL.pdf |
| 27 | MSFD | Art. 13(1)–(3) | Programmes of measures; cost-effective; impact assessment | Third-cycle date ~2027/Mar 2028 (unverified) | `brief.html` | https://www.legislation.gov.uk/eudr/2008/56/article/13 |
| 28 | MSFD | Art. 13(4) | Spatial protection measures; coherent, representative MPA networks | Part of each PoM | `network_comparison.csv`, `richness_*_cog.tif` | https://www.legislation.gov.uk/eudr/2008/56/article/13 |
| 29 | MSFD | Art. 20(1) | Commission evaluation report by 2019, then every six years | Second-cycle PoM assessment COM(2025) 3, 4 Feb 2025 | — | https://www.legislation.gov.uk/eudr/2008/56/article/20 |
| 30 | MSFD | Art. 6 | Use Regional Sea Convention structures for coordination | In force (text unverified) | RSC columns in protected list | https://eur-lex.europa.eu/eli/dir/2008/56/oj |
| 31 | Decision 2017/848 | D1C4 | Distributional range in line with conditions; primary for HD II/IV/V species | Applies to third cycle | `species_indicators.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 32 | Decision 2017/848 | D1C5 | Habitat for the species: extent and condition; primary for HD species | Applies | `summary.json` suitable area, `art17_support.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 33 | Decision 2017/848 | D1C2 | Population abundance not adversely affected (primary) | Applies | `trends_protected_taxa.csv` (proxy only) | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 34 | Decision 2017/848 | D1C1 | Bycatch mortality below threatening levels | Applies | None (gap) | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 35 | Decision 2017/848 | D2C1–D2C3 | New NIS per 6-year period minimised | Applies | `edna_protected_detections.csv` (no NIS flag; gap) | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 36 | Decision 2017/848 | D6C1–D6C5 | Seabed loss and adverse effects per broad habitat type | Applies | `msfd_broad_habitat_types.csv` (extent only) | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 37 | Decision 2017/848 | Table 2 | 22 benthic broad habitat types keyed to EUNIS MA–MG | Applies | `msfd_broad_habitat_types.csv`, `msfd_support.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 38 | Decision 2017/848 | Table 1 | Species groups (birds, mammals, turtles, fish, cephalopods) | Applies | `species_indicators.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 39 | MSFD / 2017/848 | Seabed thresholds | ≤2 % lost, ≤25 % adversely affected; endorsed by Marine Directors | June 2023; for updated assessments and PoMs | `msfd_support.csv` (natural-extent baseline) | https://environment.ec.europa.eu/news/eu-green-week-first-ever-eu-wide-criteria-seabed-protection-2023-06-08_en |
| 40 | MSFD | Commission notice C/2024/2078 | Clarifies use of threshold values | Published 2024 (content unverified) | `msfd_support.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:C_202402078 |
| 41 | MSFD | Evaluation SWD(2025) 50 | GES not reached by 2020; data issues; scope for simplification | Published 6 Mar 2025 | RO-Crate, Argo workflow | https://environment.ec.europa.eu/news/commission-evaluates-sea-protection-and-bathing-water-quality-laws-2025-03-06_en |
| 42 | MSFD | Revision | Consultation on revision; coordinated with Ocean Act | 16 Dec 2025–9 Mar 2026; no proposal found | — | https://environment.ec.europa.eu/news/commission-launches-consultation-marine-protection-rules-2025-12-16_en |
| 43 | MSFD | WISE-Marine | 2024 Art. 8 national descriptor views | Online (unverified) | Tables per broad habitat type and criterion | https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/de/bal/d6/art8-2024/@@view-report-data-2024 |
| 44 | NRR 2024/1991 | Art. 28 | Entry into force | 18 Aug 2024 | — | http://publications.europa.eu/resource/celex/32024R1991 |
| 45 | NRR 2024/1991 | Art. 5(1) | Restore ≥30/60/90 % of groups 1–6 not in good condition | 2030 / 2040 / 2050 | `protected_habitat_types.csv` (partial) | http://publications.europa.eu/resource/celex/32024R1991 |
| 46 | NRR 2024/1991 | Art. 5(2)–(3) | Re-establish towards favourable reference area (30/60/100 %) | 2030 / 2040 / 2050 | `refugia_*_cog.tif`, SDM change | http://publications.europa.eu/resource/celex/32024R1991 |
| 47 | NRR 2024/1991 | Art. 5(5) | Restore habitats of Annex III, HD II/IV/V and BD marine species | Ongoing to 2050 | `species_indicators.csv`, `richness_*_cog.tif` | http://publications.europa.eu/resource/celex/32024R1991 |
| 48 | NRR 2024/1991 | Art. 5(6) | "Most suitable areas" from Art. 17, Art. 12 and MSFD reporting | In plans | Share of regional habitat, `art17_support.csv` | http://publications.europa.eu/resource/celex/32024R1991 |
| 49 | NRR 2024/1991 | Art. 5(7) | Make condition known: ≥50 % groups 1–6 by 2030; all by 2040; group 7 by 2040/2050 | 2030 / 2040 / 2050 | None for condition (gap); eDNA partial | http://publications.europa.eu/resource/celex/32024R1991 |
| 50 | NRR 2024/1991 | Art. 5(8) | Consider ecological coherence and connectivity | In plans | Heterogeneity ratio, terrain | http://publications.europa.eu/resource/celex/32024R1991 |
| 51 | NRR 2024/1991 | Art. 14(2) | Set FRA and re-establishment areas "taking into account … projected changes … due to climate change" | For draft plans (1 Sep 2026) | SDM 5 SSPs × 2050/2100, `refugia_*_cog.tif` | http://publications.europa.eu/resource/celex/32024R1991 |
| 52 | NRR 2024/1991 | Art. 15(3)(a) | Indicative maps of potential areas to be restored | In plans | COG rasters, `map_*.png` | http://publications.europa.eu/resource/celex/32024R1991 |
| 53 | NRR 2024/1991 | Arts 16–17 | Draft plans; Commission observations within 6 months; final plans | Drafts 1 Sep 2026; final ~2027 | `brief.html`, all tables | https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en |
| 54 | NRR 2024/1991 | Impl. Reg. 2025/912 | Uniform plan format; Reportnet 3; "report once" | Adopted 19 May 2025 | CSV tables (format mapping needed) | http://publications.europa.eu/resource/celex/32025R0912 |
| 55 | NRR 2024/1991 | Art. 18 | Marine measures needing CFP action go via joint recommendations | In plans | Site briefs as evidence | http://publications.europa.eu/resource/celex/32024R1991 |
| 56 | NRR 2024/1991 | Art. 19 | Plan review accounting for climate projections | By 30 Jun 2032, 30 Jun 2042 | SDM SSP change | http://publications.europa.eu/resource/celex/32024R1991 |
| 57 | NRR 2024/1991 | Art. 20 | Monitor area and condition every 6 years; INSPIRE public data; GIS, Copernicus, AI | From 18 Aug 2024 | eDNA, trends, COGs | http://publications.europa.eu/resource/celex/32024R1991 |
| 58 | NRR 2024/1991 | Art. 21 | Report area under restoration; progress with geo-referenced maps | 30 Jun 2028 (then 3-yearly); 30 Jun 2031 | COG rasters | http://publications.europa.eu/resource/celex/32024R1991 |
| 59 | NRR 2024/1991 | Art. 26 | Commission evaluation, possibly with updated targets | By 31 Dec 2033 | — | http://publications.europa.eu/resource/celex/32024R1991 |
| 60 | NRR 2024/1991 | Annexes II, III | Seven habitat groups in EUNIS 2022; 22 Annex III species | In force | `eu_protected_marine_habitats.csv` (no NRR Annex III column) | http://publications.europa.eu/resource/celex/32024R1991 |
| 61 | Biodiversity Strategy 2030 | COM(2020) 380 | Legally protect ≥30 % of EU sea; strictly protect ≥10 % | 2030 | `network_comparison.csv`, `richness_*_cog.tif`, `refugia_*_cog.tif` | http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 |
| 62 | Biodiversity Strategy 2030 | COM(2020) 380 | Effectively manage all PAs with clear objectives and monitoring | 2030 | `brief.html` | http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 |
| 63 | Biodiversity Strategy 2030 | COM(2020) 380 | Show significant progress by end 2023; Commission assessment by 2024 | No assessment found | — | http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 |
| 64 | Biodiversity Strategy 2030 | EEA indicator | EU marine PA coverage 13.8 % (2024 data); target "unlikely" | Page dated 24 Nov 2026 | Context in `brief.html` | https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas |
| 65 | Biodiversity Strategy 2030 | Target 4 | No deterioration; ≥30 % of non-FCS reach FCS or positive trend | 2030 | `art17_support.csv`, `trends_protected_taxa.csv` | https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf |
| 66 | Marine Action Plan | COM(2023) 102 | Ban mobile bottom fishing in seabed N2000 MPAs; phase out in all MPAs | Measures/roadmaps end Mar 2024; phase-out 2030; no progress report found | `msfd_broad_habitat_types.csv`, `protected_habitat_types.csv` | https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf |
| 67 | Marine Action Plan | COM(2023) 102 | Bycatch measures for named sensitive species | End 2023 / end 2024 / 2030 | `species_indicators.csv` (named species) | https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf |
| 68 | Marine Action Plan | COM(2023) 102 | Set D6 seabed thresholds; strictly protect spawning and nursery areas | Thresholds "without delay"; areas by 2030 | `msfd_support.csv` | https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf |
| 69 | European Ocean Pact | COM(2025) 281 | Six priorities; protect and restore ocean health; blue carbon reserves | Adopted 5 Jun 2025 | `refugia_*_cog.tif`, briefs | https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en |
| 70 | European Ocean Act | Announced | Revise MSP Directive; single ocean act; synergies with MSFD | Not proposed; "early 2027" | All spatial layers | https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act |
| 71 | Ocean Pact | OceanEye, DTO | Ocean observation initiative; DTO operational | OceanEye 3 Jun 2026; DTO by 2030 | Argo workflow, RO-Crate, COGs | https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en |
| 72 | MSP Directive | Art. 15 | Plans adopted at the latest | 31 Mar 2021; 20 of 22 adopted | Spatial layers for revisions | https://www.legislation.gov.uk/eudr/2014/89/article/15 |
| 73 | MSP Directive | Art. 5(1), Art. 14(2) report | Ecosystem-based approach "largely narrative"; review forthcoming | COM(2026) 174, 29 Apr 2026 | `richness_*_cog.tif`, `refugia_*_cog.tif`, heterogeneity | https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf |
| 74 | RED III / MSP | Arts 15b/15c; Reco 2024/1343 | Renewables acceleration areas; MSP as key tool | Designation by 21 Feb 2026 (unverified) | Sensitivity layers, briefs | https://eur-lex.europa.eu/eli/reco/2024/1343/oj/eng |
| 75 | CFP 1380/2013 | Art. 2(3) | Ecosystem-based approach; minimise fishing impacts | In force | Context | http://publications.europa.eu/resource/celex/32013R1380 |
| 76 | CFP 1380/2013 | Art. 11(1)–(3) | Measures for HD Art. 6, BD Art. 4, MSFD 13(4); "scientific evidence in support" | JR within 6 months; adoption within 3 months | `brief.html`, `protected_habitat_types.csv`, SDM maps | http://publications.europa.eu/resource/celex/32013R1380 |
| 77 | CFP 1380/2013 | Art. 18 | Regionalisation; joint recommendations on best available science | In force | Site briefs | http://publications.europa.eu/resource/celex/32013R1380 |
| 78 | CFP | Del. Reg. 2023/340 | Gear measures in German sites incl. DE1003301; Dutch sites incl. Klaverbank | OJ 16 Feb 2023 | Comparison briefs DE1003301, NL2008002 | http://publications.europa.eu/resource/celex/32023R0340 |
| 79 | CFP | Del. Reg. 2025/2191 | Bottom-gear ban for 1110 at Dogger Bank (DE1003301, NL2008001); Kattegat porpoise | OJ 29 Oct 2025 | Pilot NL2008001 brief, trends, eDNA | https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf |
| 80 | Technical measures 2019/1241 | Arts 10–11 | Prohibited species; mammals, reptiles, seabirds not to be caught | In force | Protected list (2019/1241 column), SDM | http://publications.europa.eu/resource/celex/32019R1241 |
| 81 | Technical measures 2019/1241 | Art. 15, Annex XIII | Regional bycatch measures via joint recommendations; acoustic deterrents | In force | SDM of cetaceans (context) | http://publications.europa.eu/resource/celex/32019R1241 |
| 82 | Technical measures 2019/1241 | Art. 31 | Commission report every 3 years | 2026 report not found | Trends (context) | http://publications.europa.eu/resource/celex/32019R1241 |
| 83 | Deep-sea 2016/2336, 2022/1614 | Art. 9; Annex | VME encounter rules below 400 m; 87 VME areas closed (400–800 m) | In force since 2022 | `terrain_cog.tif`, EUNIS classes | http://publications.europa.eu/resource/celex/32022R1614 |
| 84 | Climate Adaptation Strategy | COM(2021) 82 | Nature-based solutions; restore coastal and marine ecosystems; Copernicus and EMODnet knowledge | Adopted 24 Feb 2021 | `refugia_*_cog.tif` | http://publications.europa.eu/resource/celex/52021DC0082 |
| 85 | European Climate Law 2021/1119 | Art. 5(4) | National adaptation plans on "robust climate change and vulnerability analyses" | In force | SDM SSP change | http://publications.europa.eu/resource/celex/32021R1119 |
| 86 | EUCRA / resilience package | COM(2026) 720 | 36 climate risks (2024); proposed Climate Resilience Law | Presented 27 Oct 2026; marine content unverified | SDM SSP change | https://www.europarl.europa.eu/legislative-train/theme-a-new-plan-for-europe-s-sustainable-prosperity-and-competitiveness/file-european-framework-for-climate-resilience-(1) |
| 87 | INSPIRE 2007/2/EC | Annexes I, III | Themes: protected sites, sea regions, habitats and biotopes, species distribution | In force | COGs, CSV tables | http://publications.europa.eu/resource/celex/32007L0002 |
| 88 | INSPIRE | 2025/0393(COD) | Remove interoperability rules; access via data.europa.eu | Proposed 10 Dec 2025; not adopted | Metadata, RO-Crate | https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1878164 |
| 89 | HVD Reg. 2023/138 | Art. 4(3), Annex | HD Art. 17, MSFD and INSPIRE biodiversity data open under CC BY 4.0 or less restrictive | Applies from 9 Jun 2024 | Licence lineage (CC BY-NC conflict) | http://publications.europa.eu/resource/celex/32023R0138 |
| 90 | Reporting Reg. 2019/1010 | BD Art. 12; INSPIRE Arts 21, 23 | Six-yearly bird report aligned with Art. 17; annual INSPIRE summaries | In force | Reportnet-ready tables (future) | http://publications.europa.eu/resource/celex/32019R1010 |
| 91 | EMFAF 2021/1139 | Arts 32, 52 | Marine knowledge for nature-directive monitoring and MSP; support EMODnet | 2021–2027 | Darwin Core to EMODnet Biology | http://publications.europa.eu/resource/celex/32021R1139 |
| 92 | EMODnet / DTO | EDITO | EMODnet in-situ + Copernicus Marine data lake for the DTO | Ongoing | Argo + RO-Crate, COGs | https://emodnet.ec.europa.eu/en/partnership/emodnet-european-digital-twin-ocean-edito |
| 93 | OSPAR | NEAES 2030, S5.04 | Recovery of species and benthic and pelagic habitats; ≥30 % MPA+OECM | 2030; amended 26 Jun 2025 | `species_indicators.csv`, `network_comparison.csv` | https://www.ospar.org/convention/strategy |
| 94 | OSPAR | MPA status 2025 | 12.0 % covered; network not ecologically coherent | End 2025 | `network_comparison.csv` | https://oap.ospar.org/en/versions/3771-en-1-0-0-mpa-status-2025/ |
| 95 | OSPAR | Agreement 2008-06 | T&D list (rev. 2021); new status assessments approved | 25 Jun 2026 | OSPAR columns of protected list | https://www.ospar.org/news/osparcommission2026 |
| 96 | OSPAR | IA 2029; RAP-Benthic | Climate integrated in all assessments; benthic recovery to 800 m | IA 2029 | SDM SSP change, terrain | https://www.ospar.org/news/osparcommission2026 |
| 97 | HELCOM | BSAP 2021 | ≥30 % MPA, one third strict; B7 protect red-listed features | By 2030; ~16.5 % in 2023 | `network_comparison.csv` | https://stateofthebalticsea.helcom.fi/wp-content/uploads/2023/11/Protection-and-restoration-chapter.pdf |
| 98 | HELCOM | Red List II (BSEP 205/206) | 95 threatened species; 15 threatened biotopes | Published 2025 | Protected list update needed | https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-species-2025.pdf |
| 99 | HELCOM | HOLAS 4 | Holistic assessment 2022–2027 | Results 2029 | `trends_protected_taxa.csv`, eDNA | https://helcom.fi/baltic-sea-trends/holistic-assessments/ |
| 100 | Barcelona Convention | SPA/BD Annexes II/III | COP24 amendments: 3 fishes + 6 sponges added; 4 uplisted | COP24 2–5 Dec 2025; final text unverified | Barcelona columns of protected list | https://data.consilium.europa.eu/doc/document/ST-14612-2025-INIT/en/pdf |
| 101 | Barcelona Convention | Decision IG.24/7 | Reference List of habitat types on revised EUNIS | Adopted Dec 2019 | `protected_habitat_types.csv` (ESZZ16001) | https://www.rac-spa.org/sites/default/files/doc_cop/cop21/decision_24_7_eng.pdf |
| 102 | Barcelona Convention | IG.27/6; Cairo Declaration | EcAp Roadmap 2026–2035, upgraded IMAP; 30 % protection by 2030 | Adopted Dec 2025; COP25 2027 | SDM (CI3 proxy), habitat extent (CI1) | https://www.unep.org/unepmap/news/news/cop24-reaffirms-mediterranean-commitment-environmental-protection-and-sustainable |
| 103 | Black Sea | Bucharest Convention | SAP (amended 2009); Biodiversity Protocol 2002; EU not a party | In force 1994 (EU status unverified) | BATs runnable; no list column | https://www.unep.org/en/bucharest-convention |
| 104 | CBD GBF | Target 3 | ≥30 % of coastal and marine areas conserved via PAs and OECMs | 2030 | `network_comparison.csv`, richness | https://www.cbd.int/gbf/targets/3 |
| 105 | CBD GBF | EU national targets, NBSAP | EU targets uploaded; Biodiversity Strategy as NBSAP | Jul 2024 | Indirect via EU reporting | https://www.cbd.int/countries/profile?country=eur |
| 106 | CBD GBF | COP17 global review; 7th national report | Off track on 22 of 23 targets; reports due 28 Feb 2026 | COP17 Oct 2026; COP18 2028; report date unverified | Indirect | https://www.carbonbrief.org/cop17-key-outcomes-agreed-at-the-un-biodiversity-conference-in-yerevan |

## 5. Gaps: obligations the BATs cannot support yet

These are candidate future work items. They come from the instrument texts above and from PLAN-BATs_for_policy.md section 8.

| Gap | Instruments affected | Candidate work |
|---|---|---|
| Habitat **condition** and the "unknown condition" share | NRR Art. 5(1), 5(7), 20; HD Art. 17 structure and functions | Condition indicators from typical species, pressure layers or monitoring data |
| Seabed **loss and physical disturbance** (D6C1–D6C5) | MSFD; Marine Action Plan thresholds (2 % / 25 %) | Overlay EMODnet Human Activities and fishing-effort layers on `msfd_broad_habitat_types.csv` |
| **Non-indigenous species** (D2) | MSFD D2C1–D2C3 | Flag NIS in eDNA and trend outputs against a NIS list |
| **Bycatch** monitoring | HD Art. 12(4); MSFD D1C1; 2019/1241 Annex XIII; Marine Action Plan | Out of scope without fishing-effort and observer data; SDM overlap with gear areas only as context |
| Art. 17 **range, population and FRVs**; future-prospects horizon | HD Art. 17; Bern Res. 8 | Report a ~12-year-compatible horizon (e.g. 2030–2050 only) and keep 2100 as context; FRVs need national input |
| **Birds and SPAs**: no seabird at-sea data | BD Art. 4, 12; NRR Art. 5(5) | Add ESAS or tracking-based seabird distributions |
| **OSPAR/HELCOM habitat crosswalks** to EUNIS | OSPAR T&D, RAP-Benthic; HELCOM B7, Red List II (HUB) | Build OSPAR→EUNIS and HELCOM HUB→EUNIS crosswalks |
| **HELCOM Red List II** not yet in the protected list | HELCOM BSAP B7, B22/B23 | Rebuild the list with BSEP 205/206 (bundled-data-sync) |
| **Barcelona COP24** annex changes | SPA/BD Protocol | Update Annex II/III columns once the adopted text is available |
| **NRR Annex III** and **Bern Appendices** missing from the list | NRR Art. 5(5); Bern | Add instrument columns |
| **MPA Europe habitat products** (seagrass, kelp, maerl, corals, bivalve beds, polychaete reefs) not read | NRR Annex II groups 1–5; HD 1120, 1170 | Read the six products into habitat outputs |
| Reference regions are rectangles, not **official MSFD sub-region polygons** | MSFD reporting units; share of regional habitat | Use official marine reporting units |
| **CC BY-NC** SDM licence vs **HVD** CC BY 4.0 | HVD 2023/138; official Art. 17/MSFD datasets | Seek licence clarification; keep lineage in RO-Crate |
| No **Reportnet 3 / NRR 2025/912** output formats | Art. 17, MSFD, NRR reporting | Map tables to Reportnet schemas |
| **EUSeaMap confidence** not used; no future habitat layers | All habitat-based uses | Add EMODnet confidence layers; add climate scenarios to habitat diversity |
| 73 protected taxa have no SDM; ESM-only models unreadable | All species-based uses | Shown in `assessability_gaps.csv`; extend readers |
| No real eDNA survey at a pilot site (synthetic demo) | MSFD Art. 11; HD Art. 11 | Run a real survey at NL2008001 or ESZZ16001 |
| Argo workflow not yet run on the BMD cluster | DTO/EDITO uptake | Deploy and test |

## 6. Unverified items

These items rest on search snippets, background knowledge or pages that could not be opened on 2026-12-02. They are flagged as unverified or appear in "Gaps" in the research notes.

1. The Art. 17 and Art. 12 2019–2024 delivery date of 31 July 2025 (CDR snippet). Only "due in 2025" is confirmed.
2. The Art. 17 2019–2024 guidelines (June 2023): their future-prospects horizon (about 12 years is assumed from the 2013–2018 guidance), their climate-projection text and the FRV operators.
3. State of Nature 2019–2024 publication: "late 2026" (Commission) vs 2027 (BISE). Not confirmed published.
4. Whether the stress-test final report was published by 2 December 2026. The European Parliament position on the RSEA.
5. Bern Convention items: format T-PVS/PA(2024)14, voluntary marine reporting (PA(2023)06), and the Appendix contents.
6. The MSFD Art. 11 deadline of 15 October 2026 and GD21 guidance (Eionet snippets). The third-cycle programme-of-measures date. The text of MSFD Arts 3, 6, 8–12, 19 and 23.
7. The contents of Commission notice C/2024/2078. Directive 2017/845. The EU-original wording of D6C4/D6C5 and the formal record of the 2 %/25 % assessment scale.
8. WISE-Marine 2024 Art. 8 views. EEA Marine Messages and State of Europe's Seas.
9. NRR draft-plan submission counts (7 submitted vs 20 missing). The Art. 21(3) reporting implementing act. The EEA NRR reference portal.
10. SWD(2022) 23 protected-area criteria. The 2024 Biodiversity Strategy assessment or mid-term review. The EU strictly protected marine share.
11. Follow-up to the Marine Action Plan roadmaps. The *npj Ocean Sustainability* (2026) paper on CFP Art. 11.
12. The OceanEye document number. The launch of the Ocean Pact dashboard. Whether the MSFD revision is part of the Ocean Act.
13. RED III Art. 15c text, the 21 February 2026 designation deadline and the Natura 2000 exclusion. The text of MSP Arts 5, 6, 8, 10 and 14.
14. The 2026 Kattegat (Nordvästra Skåne) delegated act. The entry-into-force date of 2025/2191. SWD(2026) 120/121 and Vision 2040 COM(2026) 701 contents.
15. Consolidated amendments of 2019/1241 and 2022/1614. The 2026 Art. 31 technical-measures report.
16. The text and marine provisions of COM(2026) 720. EUCRA marine risk ratings.
17. Adoption of the INSPIRE revision 2025/0393(COD) and repeal of Reg. 1089/2010. The Digital Omnibus COM(2025) 837 and its treatment of high-value datasets.
18. ROD obligation IDs and deadlines. The Reportnet 3 platform pages.
19. OSPAR: the QSR 2023 date, the T&D list revision content, the MPCA database launch, whether the Macaronesia amendment is in force, and the Texel-Faial criteria.
20. HELCOM: the BSAP adoption date (20 October 2021), current MPA coverage beyond 2023, and the HUB version.
21. Barcelona: the adopted COP24 species names and entry into force, IMAP CI wording (IG.22/7), and Mediterranean MPA coverage of 8.33 % (2020).
22. Bucharest: the Biodiversity Protocol's entry into force and EU observer status.
23. CBD: the 7th national report deadline (28 February 2026) and EU submission, the text of Targets 2 and 4, and the COP17 decision texts.

## 7. References

All accessed 2026-12-02. Where EUR-Lex blocked automated access, the verified copy is listed first and the canonical EUR-Lex link follows.

1. Council Directive 92/43/EEC (Habitats Directive), consolidated 01.07.2013. https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 (read in browser, 2026-12-02)
2. Directive 2009/147/EC (Birds Directive), consolidated 26.06.2019. https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 (read in browser, 2026-12-02)
3. Council doc. 6341/26 (SWD(2026) 66, EU 7th national report to the CBD), 13 Feb 2026. https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf (2026-12-02)
4. JNCC et al., Habitats Regulations reporting 2019–2024 approach, Jan 2026. https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf (2026-12-02)
5. Eionet CDR, Art. 17 help page (unverified). https://cdr.eionet.europa.eu/help/habitats_art17/index_html (2026-12-02)
6. Eionet CDR, Final Guidelines Art. 17 2019–2024 (unverified). https://cdr.eionet.europa.eu/help/habitats_art17/Reporting2025/Final%20Guidelines%20Art.%2017_2019-2024.pdf/ (2026-12-02)
7. BISE, State of Nature (unverified, HTTP 503). https://biodiversity.europa.eu/europes-biodiversity/state-of-nature (2026-12-02)
8. European Commission, Stress test of the Birds and Habitats Directives. https://green-forum.ec.europa.eu/nature-and-biodiversity/stress-test-birds-and-habitats-directives_en (2026-12-02)
9. Council of the EU, press release 30 Sep 2026 (RSEA mandate). https://www.consilium.europa.eu/en/press/press-releases/2026/09/30/simplification-council-agrees-negotiating-stance-to-fast-track-environmental-assessments/ (2026-12-02)
10. Council of Europe, Emerald Network barometer news. https://www.coe.int/en/web/bern-convention/-/launch-of-emerald-network-barometer-and-national-summary-dashboards-of-the-first-reporting-under-resolution-no-8-2012- (2026-12-02)
11. Council of Europe, T-PVS/PA(2024)14 reporting format (unverified). https://rm.coe.int/pa14e-2024-reporting-format-final-version-final-version-2769-0143-4122/1680b1f579 (2026-12-02)
12. Council of Europe, T-PVS/PA(2023)06 (unverified). https://rm.coe.int/pa06e-2023-report-4th-meeting-ad-hoc-working-group-on-reporting/1680ad54a4 (2026-12-02)
13. Directive 2008/56/EC (MSFD), Arts 5, 13, 17, 20 (legislation.gov.uk, as adopted). https://www.legislation.gov.uk/eudr/2008/56/article/17 ; https://www.legislation.gov.uk/eudr/2008/56/article/13 ; https://www.legislation.gov.uk/eudr/2008/56/article/5 ; https://www.legislation.gov.uk/eudr/2008/56/article/20 ; canonical https://eur-lex.europa.eu/eli/dir/2008/56/oj (2026-12-02)
14. Commission Decision (EU) 2017/848, Annex (legislation.gov.uk). https://www.legislation.gov.uk/eudn/2017/848/annex ; canonical https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32017D0848 (2026-12-02)
15. European Commission, Implementation of the MSFD. https://environment.ec.europa.eu/topics/marine-and-coastal-environment/implementation-marine-strategy-framework-directive_en (2026-12-02)
16. Eionet, MSFD Art. 11 and 7 reporting webinar, 5 Mar 2026 (unverified). https://cdr.eionet.europa.eu/help/msfd/2024/Documents/Webinar_MSFD_Reporting_Arts_11and7_05-03-2026_FINAL.pdf (2026-12-02)
17. European Commission, seabed thresholds news, 8 Jun 2023. https://environment.ec.europa.eu/news/eu-green-week-first-ever-eu-wide-criteria-seabed-protection-2023-06-08_en (2026-12-02)
18. Commission notice C/2024/2078 on threshold values (link only). https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:C_202402078 (2026-12-02)
19. European Commission, MSFD evaluation news, 6 Mar 2025. https://environment.ec.europa.eu/news/commission-evaluates-sea-protection-and-bathing-water-quality-laws-2025-03-06_en (2026-12-02)
20. European Commission, MSFD revision consultation news, 16 Dec 2025. https://environment.ec.europa.eu/news/commission-launches-consultation-marine-protection-rules-2025-12-16_en (2026-12-02)
21. WISE-Marine, Art. 8 2024 assessment view (unverified). https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/de/bal/d6/art8-2024/@@view-report-data-2024 (2026-12-02)
22. Regulation (EU) 2024/1991 (Nature Restoration), OJ text via Publications Office. http://publications.europa.eu/resource/celex/32024R1991 ; canonical https://eur-lex.europa.eu/eli/reg/2024/1991/oj/eng (2026-12-02)
23. Implementing Regulation (EU) 2025/912 (NRR plan format). http://publications.europa.eu/resource/celex/32025R0912 ; canonical https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng (2026-12-02)
24. European Commission, NRR plan format news, 20 May 2025. https://environment.ec.europa.eu/news/commission-adopts-user-friendly-planning-tool-support-member-states-implementing-nature-restoration-2025-05-20_en (2026-12-02)
25. European Commission, draft restoration plans news, 1 Sep 2026. https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en (2026-12-02)
26. European Commission, Nature Restoration Regulation page. https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en (2026-12-02)
27. COM(2020) 380, EU Biodiversity Strategy for 2030. http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 ; canonical https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52020DC0380 (2026-12-02)
28. European Commission, Biodiversity Strategy 2030 page. https://environment.ec.europa.eu/strategy/biodiversity-strategy-2030_en (2026-12-02)
29. EEA, Marine protected areas in Europe's seas (indicator). https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas (2026-12-02)
30. COM(2023) 102, EU Action Plan: protecting and restoring marine ecosystems. https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf (2026-12-02)
31. European Commission, European Ocean Pact page. https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en (2026-12-02)
32. European Parliament Legislative Train, European Ocean Act (updated 20 Nov 2026). https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act (2026-12-02)
33. Directive 2014/89/EU (MSP), Art. 15 (legislation.gov.uk). https://www.legislation.gov.uk/eudr/2014/89/article/15 ; canonical https://eur-lex.europa.eu/eli/dir/2014/89/oj (2026-12-02)
34. COM(2026) 174, Second MSP implementation report, 29 Apr 2026. https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf (2026-12-02)
35. Council Recommendation (EU) 2024/1343 (unverified; fetch empty). https://eur-lex.europa.eu/eli/reco/2024/1343/oj/eng (2026-12-02)
36. Regulation (EU) No 1380/2013 (CFP). http://publications.europa.eu/resource/celex/32013R1380 ; canonical https://eur-lex.europa.eu/eli/reg/2013/1380/oj/eng (2026-12-02)
37. Delegated Regulation (EU) 2023/340. http://publications.europa.eu/resource/celex/32023R0340 ; canonical https://eur-lex.europa.eu/eli/reg_del/2023/340/oj/eng (2026-12-02)
38. Council doc. ST 12186/25 (draft C(2025) 4706, Dogger Bank and Kattegat). https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf (2026-12-02)
39. Delegated Regulation (EU) 2025/2191, OJ mirror (BOE). https://www.boe.es/doue/2025/2191/L00001-00008.pdf ; ELI http://data.europa.eu/eli/reg_del/2025/2191/oj (2026-12-02)
40. Regulation (EU) 2019/1241 (technical measures). http://publications.europa.eu/resource/celex/32019R1241 (2026-12-02)
41. Regulation (EU) 2016/2336 (deep-sea). http://publications.europa.eu/resource/celex/32016R2336 (2026-12-02)
42. Implementing Regulation (EU) 2022/1614 (VME areas). http://publications.europa.eu/resource/celex/32022R1614 ; canonical https://eur-lex.europa.eu/eli/reg_impl/2022/1614/oj/eng (2026-12-02)
43. COM(2021) 82, EU Adaptation Strategy. http://publications.europa.eu/resource/celex/52021DC0082 (2026-12-02)
44. Regulation (EU) 2021/1119 (European Climate Law). http://publications.europa.eu/resource/celex/32021R1119 (2026-12-02)
45. EEA, European Climate Risk Assessment (EUCRA). https://www.eea.europa.eu/en/analysis/publications/european-climate-risk-assessment (2026-12-02)
46. European Parliament Legislative Train, European framework for climate resilience. https://www.europarl.europa.eu/legislative-train/theme-a-new-plan-for-europe-s-sustainable-prosperity-and-competitiveness/file-european-framework-for-climate-resilience-(1) (2026-12-02)
47. Directive 2007/2/EC (INSPIRE). http://publications.europa.eu/resource/celex/32007L0002 (2026-12-02)
48. European Parliament OEIL, 2025/0393(COD) summary. https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1878164 (2026-12-02)
49. Implementing Regulation (EU) 2023/138 (High-value datasets). http://publications.europa.eu/resource/celex/32023R0138 ; canonical https://eur-lex.europa.eu/eli/reg_impl/2023/138/oj/eng (2026-12-02)
50. Regulation (EU) 2019/1010 (alignment of reporting). http://publications.europa.eu/resource/celex/32019R1010 (2026-12-02)
51. Regulation (EU) 2021/1139 (EMFAF). http://publications.europa.eu/resource/celex/32021R1139 (2026-12-02)
52. Regulation (EU) 2021/696 (Space Programme). http://publications.europa.eu/resource/celex/32021R0696 (2026-12-02)
53. EMODnet, EMODnet and the European Digital Twin Ocean (EDITO). https://emodnet.ec.europa.eu/en/partnership/emodnet-european-digital-twin-ocean-edito (2026-12-02)
54. OSPAR, NEAES 2030. https://www.ospar.org/convention/strategy (2026-12-02)
55. OSPAR, MPA status 2025. https://oap.ospar.org/en/versions/3771-en-1-0-0-mpa-status-2025/ (2026-12-02)
56. OSPAR, Commission 2026 press release, 25 Jun 2026. https://www.ospar.org/news/osparcommission2026 (2026-12-02)
57. OSPAR, Acquis (agreements). https://www.ospar.org/convention/agreements (2026-12-02)
58. HELCOM, Baltic Sea Action Plan. https://helcom.fi/baltic-sea-action-plan/ (2026-12-02)
59. HELCOM, State of the Baltic Sea 2023, protection and restoration chapter. https://stateofthebalticsea.helcom.fi/wp-content/uploads/2023/11/Protection-and-restoration-chapter.pdf (2026-12-02)
60. HELCOM, Red List II species (BSEP 205). https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-species-2025.pdf (2026-12-02)
61. HELCOM, Red List II habitats and biotopes (BSEP 206). https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-habitats-and-biotopes-2025.pdf (2026-12-02)
62. HELCOM, Holistic assessments. https://helcom.fi/baltic-sea-trends/holistic-assessments/ (2026-12-02)
63. Council doc. ST 14612/25 (COM(2025) 656, EU position for Barcelona COP24). https://data.consilium.europa.eu/doc/document/ST-14612-2025-INIT/en/pdf (2026-12-02)
64. UNEP/MAP, COP24 news, 8 Dec 2025. https://www.unep.org/unepmap/news/news/cop24-reaffirms-mediterranean-commitment-environmental-protection-and-sustainable (2026-12-02)
65. UNEP/MAP, Decision IG.24/7 (Reference List of habitats). https://www.rac-spa.org/sites/default/files/doc_cop/cop21/decision_24_7_eng.pdf (2026-12-02)
66. UNEP, 2023 Mediterranean Quality Status Report. https://wedocs.unep.org/20.500.11822/46733 (2026-12-02)
67. UNEP, Bucharest Convention. https://www.unep.org/en/bucharest-convention (2026-12-02)
68. CBD, GBF Target 3. https://www.cbd.int/gbf/targets/3 (2026-12-02)
69. CBD, country profile: European Union. https://www.cbd.int/countries/profile?country=eur (2026-12-02)
70. Carbon Brief, COP17 key outcomes (secondary). https://www.carbonbrief.org/cop17-key-outcomes-agreed-at-the-un-biodiversity-conference-in-yerevan (2026-12-02)

## Abbreviations

Abbreviations and acronyms used in this document, in alphabetical order.

| Abbreviation | Meaning |
|---|---|
| BAT | Biodiversity Analysis Tool |
| BD | Birds Directive 2009/147/EC; in “SPA/BD Protocol”, Biological Diversity |
| BISE | Biodiversity Information System for Europe |
| BMD | Biodiversity Meets Data (project) |
| BSAP | Baltic Sea Action Plan (HELCOM) |
| BSEP | Baltic Sea Environment Proceedings (HELCOM series) |
| CBD | Convention on Biological Diversity |
| CC BY | Creative Commons Attribution licence |
| CDR | Central Data Repository (Eionet) |
| CELEX | Document number used by EUR-Lex |
| CFP | Common Fisheries Policy, Regulation (EU) No 1380/2013 |
| CI | Common Indicator (Barcelona Convention IMAP) |
| COG | Cloud-Optimised GeoTIFF |
| COM | European Commission document (communication or proposal) |
| COP | Conference of the Parties |
| CSV | Comma-separated values (table file) |
| D1C1, D1C4, … | MSFD descriptor and criterion code (e.g. D1C4: Descriptor 1, criterion 4) |
| DCAT-AP | DCAT Application Profile for European data portals |
| DG | Directorate-General of the European Commission |
| DTO | Digital Twin of the Ocean |
| EC | European Commission; in act numbers, European Community |
| EcAp | Ecosystem Approach (Barcelona Convention) |
| EDITO | European Digital Twin of the Ocean platform |
| EEA | European Environment Agency |
| EEC | European Economic Community |
| Eionet | European Environment Information and Observation Network |
| ELI | European Legislation Identifier |
| EMFAF | European Maritime, Fisheries and Aquaculture Fund |
| EMODnet | European Marine Observation and Data Network |
| EP | European Parliament |
| ESAS | European Seabirds at Sea database |
| EU | European Union |
| EUCRA | European Climate Risk Assessment |
| EUNIS | European Nature Information System (habitat classification) |
| FCS | Favourable conservation status |
| FRA | Favourable reference area |
| FRV | Favourable reference value |
| GBF | Kunming-Montreal Global Biodiversity Framework |
| GES | Good environmental status (MSFD) |
| HD | Habitats Directive 92/43/EEC |
| HELCOM | Baltic Marine Environment Protection Commission (Helsinki Commission) |
| HOLAS | HELCOM holistic assessment |
| HUB | HELCOM Underwater Biotope and habitat classification |
| HVD | High-value datasets, Implementing Regulation (EU) 2023/138 |
| IA | Intermediate Assessment (OSPAR) |
| IG | Code of Barcelona Convention meeting decisions (e.g. Decision IG.27/6) |
| IMAP | Integrated Monitoring and Assessment Programme (Barcelona Convention) |
| INSPIRE | Infrastructure for Spatial Information in the European Community, Directive 2007/2/EC |
| IROPI | Imperative reasons of overriding public interest |
| JNCC | Joint Nature Conservation Committee (UK) |
| JR | Joint recommendation (CFP) |
| MAP | Mediterranean Action Plan (UNEP/MAP) |
| MPA | Marine protected area |
| MSFD | Marine Strategy Framework Directive 2008/56/EC |
| MSP | Maritime spatial planning, Directive 2014/89/EU |
| NBSAP | National biodiversity strategy and action plan |
| NEAES | North-East Atlantic Environment Strategy (OSPAR) |
| NIS | Non-indigenous species |
| NRR | Nature Restoration Regulation (EU) 2024/1991 |
| OBIS | Ocean Biodiversity Information System |
| OECM | Other effective area-based conservation measure |
| OEIL | Legislative Observatory of the European Parliament |
| OJ | Official Journal of the European Union |
| OSPAR | Convention for the Protection of the Marine Environment of the North-East Atlantic |
| PoM | Programme of measures (MSFD) |
| QSR | Quality Status Report (OSPAR; MED QSR: Mediterranean) |
| RED III | Renewable Energy Directive as amended by Directive (EU) 2023/2413 |
| RO-Crate | Research Object Crate (packaging and metadata standard) |
| ROD | Reporting Obligations Database (EEA) |
| RSC | Regional sea convention |
| SAC | Special Area of Conservation (Habitats Directive) |
| SAP | Strategic Action Plan (Bucharest Convention) |
| SCI | Site of Community Importance (Habitats Directive) |
| SDM | Species distribution model |
| SEA | Strategic environmental assessment |
| SPA | Special Protection Area (Birds Directive); in “SPA/BD Protocol”, Specially Protected Areas |
| SSP | Shared Socioeconomic Pathway (climate scenario) |
| ST | Prefix of Council of the EU document numbers |
| STECF | Scientific, Technical and Economic Committee for Fisheries |
| SWD | Commission staff working document |
| T-PVS | Code of Bern Convention Standing Committee documents |
| UNEP | United Nations Environment Programme |
| VME | Vulnerable marine ecosystem |
| WISE-Marine | Water Information System for Europe, marine part |
