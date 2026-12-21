# Vijf BMD-EBV's omzetten in producten met niveaus

De geprioriteerde EBV's kunnen worden geleverd, maar elke EBV kan volgens een andere standaard worden opgebouwd, en de duidelijkste bijdrage die BMD kan leveren is die standaard openlijk te benoemen. De EBV Soortabundantie wordt door GEO BON gedefinieerd als een **"voorspeld aantal individuen over aaneengesloten ruimtelijke en temporele eenheden"** ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). Dat maakt haar een modeluitkomst met bijbehorende onzekerheid, geen tabel met surveytellingen. De resolutie hoort aan te sluiten bij het beschikbare bewijs en een aanvaardbaar onzekerheidsniveau ([Jetz et al. 2019](https://www.doi.org/10.1038/S41559-019-0826-1)); dat is het idee van de collega van "nauwkeurigheid afhankelijk van databeschikbaarheid" in zijn oorspronkelijke vorm. Voor zeezoogdieren zijn **de gewone en de grijze zeehond het juiste eerste doel**. OSPAR M-3, de kwantitatieve zeehondenindicatoren van HELCOM, jaarlijkse nationale tellingen en nieuwe dichtheidskaarten op zee van 5 km bestaan al voor het Noordwest-Europees Plat. EuropaBON daarentegen werkte zeezoogdieren alleen uit als *verspreidings*-EBV en rapporteerde geen integratie van de gegevens op EU-niveau ([EuropaBON-sjablonen](https://zenodo.org/records/10680436)). De bestaande BAT's sluiten goed aan bij de mariene EBV's (zeegras, benthische ongewervelden), zijn zwak op abundantie en dekken terrestrische connectiviteit en zoetwaterhabitats helemaal niet. Eén overkoepelende "laag voor hiaten en nauwkeurigheid" zou ze verbinden. Die zou elke EBV een dataniveau en een onzekerheidskaart geven, en die kaart kan in BAT-CAPTAIN worden ingevoerd om te vragen waar nieuwe monitoring beslissingen het meest zou veranderen. Dit rapport onderscheidt geverifieerde feiten (met bron), repo-feiten (gecontroleerd in `C:/DockerShare/BATs` op 18 dec 2026) en voorstellen (als zodanig aangeduid).

## Soortabundantie vraagt om gemodelleerde, gebiedsdekkende aantallen met onzekerheid

**Geverifieerd.** GEO BON onderscheidt **6 EBV-klassen en 21 EBV-namen**. "Soortabundanties" valt in de klasse Soortpopulaties, naast "Soortverspreidingen", gedefinieerd als de *kans* op voorkomen over dezelfde aaneengesloten eenheden ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). De formulering komt van Jetz et al. (2019). Dat artikel beschrijft een ruimte–tijd–soort-"kubus" waarvan de resolutie "wordt aangepast aan het beschikbare bewijs en aanvaardbare onzekerheidsniveaus". Het stelt dat schaarse ruwe gegevens worden ondervangen door modellen en remote-sensingcovariaten die voorspellingen geven die "aaneengesloten zijn in ruimte en tijd en mondiaal in omvang" ([Jetz et al. 2019](https://www.doi.org/10.1038/S41559-019-0826-1)). Het merkt ook op dat abundantie veel moeilijker te leveren is dan verspreiding. De definitie legt **geen vaste korrelgrootte of tijdstap** vast. Het uitwisselingsformaat van GEO BON is de EBVCube-netCDF (CF 1.8/ACDD 1.3, dimensies lon × lat × tijd × entiteit), gemaakt met het R-pakket `ebvcube` en gepubliceerd op het EBV Data Portal. De metadata vereisen een geldig paar `ebv_class`/`ebv_name`, een domein en een temporele resolutie volgens ISO 8601. **Er is geen specifiek veld voor onzekerheid**, dus onzekerheid wordt meestal als extra metriek opgeslagen ([ebvcube refman](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)).

Op Europees niveau identificeerde EuropaBON eerst **70 beleidsrelevante EBV's** en voerde het een workflow-sjabloonoefening van 297 pagina's uit ([EuropaBON-sjablonen](https://zenodo.org/records/10680436)). De routekaart van 2026 breidt de ruggengraat uit tot **84 EBV's** en stelt een Europees Coördinatiecentrum voor Biodiversiteitswaarneming voor ([UvA-nieuws](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)). Vier van de vijf BMD-prioriteiten komen exact of vrijwel exact overeen met namen van EuropaBON-sjablonen: connectiviteit van terrestrische ecosysteemhabitattypen, ecosysteemverspreiding van mariene zeegrashabitats en ecosysteemverspreiding van zoetwater-EUNIS-habitats. "Gemeenschapssamenstelling van benthische ongewervelden" komt slechts losjes overeen met EuropaBON's "Soortverspreidingen van benthische mariene ongewervelden" en de zoetwater-"EQR van benthische ongewervelden". EuropaBON heeft abundantiesjablonen voor vogels, vissen, dagvlinders en geselecteerde terrestrische zoogdieren, maar **geen sjabloon "Soortabundanties van zeezoogdieren"** ([EuropaBON-sjablonen](https://zenodo.org/records/10680436)).

**Afleiding.** Hieruit volgen twee consequenties. Ten eerste zijn OSPAR-tellingen op rustplaatsen *invoer* voor de EBV. De EBV is het gemodelleerde, gerasterde of eenheidsdekkende voorspelde aantal, en elke waarde moet een SD of geloofwaardigheidsinterval hebben. Ten tweede vult een BMD-EBV voor abundantie van zeezoogdieren een hiaat dat EuropaBON openliet, en is ze een *regionale realisatie* van een mondiale EBV, wat in de metadata van de kubus moet worden vermeld (ruimtelijk bereik = regionaal). Een praktische codering is één EBVCube per EBV, met metrieken `abundance_mean`, `abundance_sd` (of onder- en bovengrens van het BI) en een categorische `data_tier`, en met entiteiten = soorten. Dit blijft binnen de standaard, omdat metrieken vrij te kiezen zijn.

## Zeehonden zijn de haalbare eerste EBV voor abundantie van zeezoogdieren

**Geverifieerd, OSPAR.** M-3 "Abundantie en verspreiding van zeehonden" omvat de gewone zeehond (*Phoca vitulina*) en de grijze zeehond (*Halichoerus grypus*). Ze is gebaseerd op tellingen op rustplaatsen, waarbij gewone zeehonden in de augustusrui worden geteld, en wordt per kustgebonden beoordelingseenheid (Assessment Unit, AU) beoordeeld ten opzichte van een **referentiejaar 1992** ([OSPAR IA2017 M3](https://oap.ospar.org/en/ospar-assessments/intermediate-assessment-2017/biodiversity-status/marine-mammals/seal-abundance-and-distribution/)). De QSR 2023-versie breidde de dekking uit tot Regio II en heel Regio III ([OSPAR M3 QSR 2023](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/)). Het oordeel van QSR 2023 luidt dat **"de toestand van zeehonden en kleine tandwalvissen niet goed is"**. Het vertrouwen is gemiddeld in de Grotere Noordzee en laag in de Keltische Zeeën en de Golf van Biskaje/Iberische kust, omdat de gegevens beperkt zijn ([OSPAR QSR 2023 toestand](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)). Grijze zeehonden namen grotendeels toe en gewone zeehonden lieten een gemengd beeld zien, met afnames in sommige AU's. M-5, de pupproductie van grijze zeehonden, is een secundaire proxy, en de dekking in de Arctische Wateren beperkt zich tot IJsland, waar de pupproductie daalt ([OSPAR M5](https://oap.ospar.org/en/versions/2336-en-1-0-0-grey-seal-pup-production/)). Het VK gebruikte M-3 voor zijn GES-beoordeling onder de KRM (MSFD) van 2024 ([Cefas MOAT](https://moat.cefas.co.uk/biodiversity-food-webs-and-marine-protected-areas/seals/abundance-and-distribution/)).

**Geverifieerd, HELCOM en nationale reeksen.** HELCOM HOLAS 3 is kwantitatiever dan OSPAR en vormt een kant-en-klaar sjabloon voor een EBV met expliciete nauwkeurigheid. Bij grijze zeehonden werden er circa **42.000 geteld, wat circa 60.000 oplevert bij een fractie van 70% op de rustplaats**. Het grensreferentieniveau (Limit Reference Level) is 10.000. Een groei van 5,1%/jr werd getoetst tegen een drempel van 7%/jr met Bayesiaanse ondersteuning van 80%, dus de trend haalt de GES niet ([HELCOM grijze zeehond](https://indicators.helcom.fi/indicator/grey-seal-abundance)). Alle eenheden van de gewone zeehond halen de GES niet ([HELCOM gewone zeehond](https://indicators.helcom.fi/indicator/harbour-seal-abundance/)). Toch stelt het KRM-rapport van Estland uit 2024 dat grijze zeehonden de GES bereiken ([WISE Marine EE](https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ee/bal/d1.2/art8-2024/@@view-report-data-2024)), een nationale/regionale inconsistentie die een transparante EBV zichtbaar zou maken. In het VK schat SCOS 2025 **36.956 gewone zeehonden (95%-BI 30.236–49.274)**, circa 16% onder de vorige samengestelde schatting, met een aandeel op de rustplaats van 0,72 (BI 0,54–0,88). Alle SMU's met meer dan 250 gewone zeehonden nemen af of zijn uitgeput, terwijl de pupproductie van grijze zeehonden een record van 79.122 bereikte. SCOS waarschuwt ook dat minder financiering de surveyfrequentie kan verlagen ([SCOS 2025](https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf)). De ruitelling in de Waddenzee was in 2025 stabiel op circa 23.954 ([CWSS](https://waddensea-worldheritage.org/news/high-numbers-harbour-seal-pup-wadden-sea-despite-long-term-population-decline)). Ierse gewone zeehonden namen sinds 2003 met circa 37% toe ([NPWS IWM 158](https://www.npws.ie/sites/default/files/publications/pdf/IWM158.pdf)). Cruciaal is dat Carter et al. (2026) **de dichtheid op zee op 5 km voor het hele Noordwest-Europees Plat** modelleren op basis van 842 gezenderde zeehonden, geschaald naar ICES-tellingen op rustplaatsen, met uitzondering van Noorwegen ([Carter et al. 2026](https://doi.org/10.1111/1365-2664.70236)).

**Geverifieerd, alternatieven.** Voor walvisachtigen bestaan DSM-dichtheidsoppervlakken die al aansluiten bij de formulering "aaneengesloten eenheden". De recentste zijn SCANS-IV 2022 ([Gilles et al. 2025](https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022)) en de ACCOBAMS-survey van 2018 ([ASI](https://accobams.org/main-activites/accobams-survey-initiative-2/asi-preliminary-results/)), maar die worden slechts ongeveer eens per tien jaar herhaald. De mediterrane monniksrob is klein in aantal en versnipperd, met gepubliceerde schattingen die variëren van circa 450–600 volwassen individuen tot circa 800–1.000 dieren ([IUCN](https://iucn.org/node/45893?language=fr)).

**Voorstel.** Richt u op *P. vitulina* en *H. grypus* als de "soortgroep", met de bruinvis als tweede entiteit zodra een tijdstap van tien jaar wordt geaccepteerd. Behandel de monniksrob als een product voor populatiegrootte op locatieniveau in plaats van als een gerasterde EBV. Bouw de productieketen in vijf stappen:

1. Verzamel tellingen per AU en per jaar (ruitellingen; pupproductie plus augustustellingen voor grijze zeehonden) bij ICES WGMME, de HELCOM Seal Expert Group, TSEG/CWSS, SCOS, NPWS en IMR.
2. Corrigeer de tellingen met uit telemetrie afgeleide fracties op de rustplaats.
3. Pas per AU een Bayesiaans toestandsruimte-trendmodel toe, dat jaren zonder surveys opvult.
4. Verdeel de abundantie over zee met de gebruikskaarten van Carter et al.
5. Propageer alle drie de onzekerheidsbronnen naar intervallen per cel en per AU.

Elk AU-resultaat moet vervolgens op OSPAR-wijze worden gerapporteerd: afname, stabiel, toename of "onbeslist" wanneer het interval de drempel overspant. Het 10 km ETRS89-raster van Art. 17 ([data.gov.ie](https://data.gov.ie/dataset/seal-distribution)) is een logisch uitvoerraster, omdat lidstaten het hergebruiken voor de rapportage onder de Habitatrichtlijn. **Niet geverifieerd:** de exacte numerieke drempel van M-3. Herinnering en ingekorte fragmenten wijzen op een afname van meer dan 25% sinds het referentiejaar, mogelijk met een clausule over de jaarlijkse snelheid, maar OSPAR-pagina's gaven HTTP 403. Controleer de CEMP-richtlijn ([OSPAR doc 38980](https://www.ospar.org/documents?v=38980)) voordat u die aanhaalt. Ook niet geverifieerd: of de rasters van Carter et al. openlijk zijn gedeponeerd, en of er een geharmoniseerde open dataset met tellingen per locatie bestaat. Die werd niet gevonden, en dit is het belangrijkste risico voor de toegang tot gegevens.

## Vier EBV's voor habitats en gemeenschappen verkeren in zeer verschillende stadia van volwassenheid

**Zeegras (geverifieerd).** De beste pan-Europese basislijn is de **samengestelde zeegras-EOV van EMODnet uit 2023**. Die combineert EMODnet-surveykaarten met UNEP-WCMC v7.1, wordt onregelmatig bijgewerkt en de polygoonlaag is gelabeld als "work in progress" ([EMODnet-record](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5)). Kartering van *Posidonia oceanica* met Sentinel-2 haalt **~72% totale nauwkeurigheid ten opzichte van 2.480 veldpunten tot 25 m diepte** ([Traganos et al. 2022](https://www.frontiersin.org/articles/10.3389/fmars.2022.871799)). Ongeveer een derde van het Europese zeegrasareaal is verloren gegaan ([de los Santos et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699)), en OSPAR vermeldt Zostera-velden als bedreigd en/of achteruitgaand ([OSPAR](https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds)). Zeegras is Groep 1 van de mariene Bijlage II van de Natuurherstelverordening ([richtsnoer van Seas At Risk](https://seas-at-risk.org/wp-content/uploads/2025/12/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf)), dus lidstaten hebben een basislijn voor omvang en toestand nodig. Geen van de bestaande producten is een gebiedsdekkende tijdreeks, en optische remote sensing werkt niet in de troebele wateren van de Noordzee en de Oostzee.

**Benthische ongewervelden (geverifieerd).** "Gemeenschapssamenstelling" is een GEO BON-klasse die gemeenschapsabundantie en taxonomische, functionele en interactiediversiteit omvat ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)). Er bestaan meerdere kant-en-klare bronnen. EMODnet Biology publiceert een reproduceerbaar gerasterd **product voor macrobenthosabundantie in de Noordzee en Oostzee** ([EMODnet 6648](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648)). De BQI van HELCOM dekt de open zee boven de halocline ([HELCOM](https://indicators.helcom.fi/indicator/soft-bottom-macrofauna)). OSPAR BH2 heeft geen overeengekomen regionale drempels en de resultaten zijn niet vergelijkbaar tussen regio's ([OSPAR BH2](https://oap.ospar.org/en/versions/2569-en-1-0-0-condition-benthic-habitat/)). ARMS-MBON, nu onderdeel van EMO BON, voegt gestandaardiseerde metabarcoding van harde substraten toe ([Daraghmeh et al. 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969632/)). AMBI op basis van COI volgt de morfologische AMBI redelijk goed ([Aylagas et al. 2016](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2016.00096/full)). Daarentegen blijven benthische beoordelingen voor de offshore Middellandse Zee en de Zwarte Zee grotendeels kwalitatief of "niet beoordeeld", omdat gegevens ontbreken ([WISE Marine](https://water.europa.eu/marine/europe-seas/biodiversity/benthic-habitats)).

**Zoetwaterhabitats (geverifieerd).** De overeenkomende EBV van EuropaBON is "Ecosysteemverspreiding van zoetwater-EUNIS-habitats". Die staat naast een afzonderlijke EBV "Rivierconnectiviteit/vrij stromende rivieren" ([EuropaBON-wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Freshwater-Ecosystem-structure)). Invoergegevens bestaan: de Copernicus HRL Water & Wetness op 10 m (de editie van 2018 is als verouderd gemarkeerd), EU-Hydro, JRC Global Surface Water en **GLWD v2 met 33 wetlandklassen op ~500 m** ([Lehner et al. 2025](https://essd.copernicus.org/articles/17/2277/2025/)). Een CLMS-vergelijking toont dat deze producten **wezenlijk van elkaar verschillen in wateroppervlak** ([CLMS-validatie](https://land.copernicus.eu/en/technical-library/comparative-validation-of-surface-water-products/@@download/file)), en die onenigheid is zelf een bruikbare onzekerheidslaag. AMBER registreert circa 630.000 barrières in rivieren, meer dan een derde van de barrières wordt niet geregistreerd en het werkelijke totaal ligt boven de 1 miljoen ([Belletti et al. 2020](https://www.nature.com/articles/s41586-020-3005-2)). De Natuurherstelverordening (NHV) heeft als doel **25.000 km vrij stromende rivieren tegen 2030** ([EC NHV](https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en)).

**Terrestrische connectiviteit (geverifieerd).** De BMD-naam komt woord voor woord overeen met de EuropaBON-lijst ([EuropaBON-wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure)), maar GEO BON heeft geen afzonderlijke connectiviteits-EBV. De indicator van beleidskwaliteit is **ProtConn**, die is gebaseerd op Probability of Connectivity en Equivalent Connected Area bij een dispersieafstand van 10 km, wordt gehost door JRC DOPA en is goedgekeurd als componentindicator voor GBF-doel 3 ([CBD-doel 3](https://www.cbd.int/gbf/targets/3); [JRC107478](https://publications.jrc.ec.europa.eu/repository/handle/JRC107478)). De effectieve maaswijdte van het EEA is de standaardindicator voor versnippering ([EEA-rapport 2/2011](https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download)). Het connectiviteitssjabloon van EuropaBON heeft **vrijwel lege cellen voor gegevensverzameling en voor "schatting en onzekerheid"** ([EuropaBON-sjablonen](https://zenodo.org/records/10680436)), wat het de minst volwassen prioriteit maakt en het meest open voor een methodologische bijdrage. **Niet geverifieerd:** de officiële EuropaBON-definitie, -metriek en -korrelgrootte per EBV voor connectiviteit en voor zoetwaterhabitats. De wikipagina's werden omgeleid en moeten uit de gekloonde wiki worden gelezen voordat een specificatie wordt vastgelegd.

## Wat de BAT's al leveren en wat moet worden gebouwd

**Repo-feiten (gecontroleerd op 18 dec 2026).**

*BAT-SDM_MPAEU*
- Gepubliceerde MPA Europe-SDM's met ensembles bestaan voor elke focale soort: *Zostera marina* (931 fitpunten), *Z. noltei* (738), *Posidonia oceanica* (1.129) en *Cymodocea nodosa* (439); *Phoca vitulina* (624), *Halichoerus grypus* (523) en *Monachus monachus* (125); *Phocoena phocoena* (594) en *Tursiops truncatus* (6.144). Elk dekt alle 11 scenario's (`src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv`).
- De AOI-set omvat het OSPAR-zeegebied en de Regio's I–V, maar **geen OSPAR-beoordelingseenheden voor zeehonden** (`src/BAT-SDM_MPAEU/data/aoi/aois.csv`).

*BAT-Viewer*
- Bevraagt al EMODnet `seagrass_eov_poly_2025` als bewijs voor NHV-Groep 1 en koppelt de OSPAR-habitats "Zostera beds" en "Cymodocea meadows" aan die groep (`src/BAT-Viewer/policy_modules.py`).

*BAT-Policy*
- Heeft een betrouwbaarheidsregel die van de gegevens afhangt. **Hoog** betekent een ensemble, ten minste 100 fitrecords en alle SSP's eens over de richting van de verandering. **Laag** betekent minder dan 30 records, of nu geen geschikt habitat. **Gemiddeld** is al het overige (`src/BAT-Policy/README.md`).

*BAT-CAPTAIN*
- Past vooraf getrainde CAPTAIN-beleidsregels toe op uit SDM's afgeleide planningseenheden, met willekeurige, gulzige (greedy) en complementariteitsbaselines.
- Heeft een `--uncertainty`-trekking die in elke replicaat aanwezigheden uitdunt.
- Heeft **geen connectiviteitsterm**. De upstream-simulator in `src/BIO-captain-project-main` modelleert dispersie alleen binnen zijn gesimuleerde omgeving (`src/BAT-CAPTAIN/README.md`).

*BAT-temporal_trends*
- Leest abundantie uit `individualCount`/`organismQuantity`.
- Geeft Mann-Kendall/Sen-trends en turnover.

*BAT-eDNA_PEMA*
- De detecties zijn aanwezigheid/afwezigheid met classificatiebetrouwbaarheid, geen abundantie.

*Zoetwater*
- Er bestaat geen onderhouden BAT voor zoetwater of land. `src/Example-BMD-freshwater_sdm_IAS` is alleen een voorbeeld.

**Voorstel: koppeltabel.** Niveaunummering die overal wordt gebruikt (een BMD-voorstel, geen gevestigde standaard):

- **Niveau 1:** gestructureerde surveygegevens geïntegreerd in een model met gekwantificeerde intervallen.
- **Niveau 2:** opportunistische waarnemingen of remote sensing plus een model, met bootstrap- of ensemblespreiding.
- **Niveau 3:** alleen een proxy (habitatkaart of geschiktheid), gemarkeerd als monitoringhiaat.

| EBV | Bron van de definitie | Belangrijkste gegevens | Beleidskoppeling | Nu haalbaar nauwkeurigheidsniveau | BAT-ondersteuning (bestaand) | Hiaten / nieuwe componenten |
|---|---|---|---|---|---|---|
| Soortabundantie van zeezoogdieren (zeehonden) | GEO BON "Soortabundanties" ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/)); geen EuropaBON-abundantiesjabloon | OSPAR M-3/M-5, HELCOM SEG-database, tellingen van SCOS, CWSS, NPWS, IMR; kaarten op zee van 5 km van Carter et al. 2026; SCANS-IV DSM's voor de bruinvis | OSPAR M-3, HELCOM-zeehondenindicatoren, KRM D1C2, HR Art. 17 (Bijlage II/V) | Niveau 1 voor het VK, de Waddenzee en de Oostzee; Niveau 2 voor Noorwegen, Ierland en Frankrijk; Niveau 3 voor Iberië en de Middellandse Zee (monniksrob) | SDM_MPAEU: verspreiding voor beide zeehonden, bruinvis en tuimelaar (verspreiding, geen abundantie). temporal_trends: telltrends uit opportunistische OBIS/GBIF-records. Viewer/Policy: locatiecontext | Inlezen van tellingen, AU-polygonen voor zeehonden, een toestandsruimte-trendmodel met correctie voor rustplaatsfractie, verdeling over zee, een OSPAR-regel voor "onbeslist", EBVCube-uitvoer. M-3-drempel niet geverifieerd; open telgegevens niet gevonden |
| Ecosysteemverspreiding van mariene zeegrashabitats | EuropaBON-sjabloon (exacte naam) | EMODnet 2023 samengestelde EOV, Posidonia-kaarten van Telesca 2015 en Traganos 2022, OBIS/GBIF-punten | NHV Bijlage II Groep 1, OSPAR Zostera-velden, HR 1120*, KRM D6 | Niveau 2 (samenstelling + SDM-ensemble); lokaal Niveau 1 in helder mediterraan water via Sentinel-2 | SDM_MPAEU: vier zeegrassoorten met ensembles. Viewer: EMODnet-zeegraslaag. habitat_diversity: EUSeaMap-masker voor substraat/biozone en betrouwbaarheid. Policy: Art. 17-tabellen | Polygonen, SDM en punten samenvoegen tot één omvangskaart met de minimum-van-componenten-betrouwbaarheid van EUSeaMap; de habitatrasters van MPA Europe inlezen (nu gekoppeld maar niet gelezen); optionele Sentinel-2-classificator; reeks van veranderingen in omvang |
| Gemeenschapssamenstelling van benthische ongewervelden | GEO BON-klasse Gemeenschapssamenstelling; EuropaBON kadert het als mariene verspreiding en zoetwater-EQR, dus BMD heeft een eigen specificatie nodig | EMODnet 6648-raster, HELCOM BQI, OSPAR BH2, ARMS-MBON/EMO BON, OBIS-eventgegevens | KRM D1/D6, KRW | Niveau 1 Noordzee–Oostzee; Niveau 2 Atlantisch plat/Middellandse Zee; Niveau 3 diepzee en Zwarte Zee | temporal_trends: rijkdom, turnover, winnaars/verliezers per groep. eDNA_PEMA: COI/18S-samenstelling en bètadiversiteit. habitat_diversity: EUNIS-stratificatie. SDM_MPAEU: gestapelde SDM's | Screening op steekproefdekking en bias, gebootstrapte BI's voor samenstelling en turnover, benthosfilter, JSDM of spatiotemporeel model, uitvoer van het type AMBI/BQI |
| Verspreiding van zoetwaterhabitats | EuropaBON "Ecosysteemverspreiding van zoetwater-EUNIS-habitats" | HRL Water & Wetness, EU-Hydro, JRC GSW, GLWD v2, AMBER-barrières, WISE KRW | KRW, HR Bijlage I 3xxx/7xxx, NHV Art. 9 (rivieren) | Niveau 2 voor omvang (overeenstemming tussen producten als onzekerheid); Niveau 3 voor EUNIS-typologie | Geen onderhouden BAT; zoetwater-SDM-voorbeeld; LIST `eu_directives.csv` bevat terrestrische en zoetwatertaxa | Nieuwe zoetwater-BAT: samenvoegen van omvang, EUNIS/Bijlage I-kruistabel, connectiviteit van het riviernetwerk (gedeeld met de connectiviteitsmodule) |
| Connectiviteit van terrestrische ecosysteemhabitattypen | EuropaBON-sjabloon (exacte naam); geen GEO BON-equivalent | CLC+/HRL's, EEA-kaart van ecosysteemtypen, lagen met beschermde gebieden | GBF-doel 3 (ProtConn), corridors van de Biodiversiteitsstrategie, NHV | Structureel (effectieve maaswijdte) klaar om te berekenen; functioneel (PC/ECA) als Niveau 2 met gevoeligheid voor dispersieafstand | CAPTAIN: alleen machinerie voor planningseenheden en budget | Module voor grafconnectiviteit (PC/ECA/ProtConn bij meerdere dispersieafstanden); onzekerheid uit dispersiegevoeligheid en thematische nauwkeurigheid van de habitatkaart; connectiviteitsterm in CAPTAIN |

## Hiaatkaarten, nauwkeurigheidsniveaus en CAPTAIN vormen één workflow

**Geverifieerde fundamenten.** EuropaBON kwantificeerde al voor 48 EBV's hoever transnationale monitoring tekortschiet ten opzichte van continentbrede behoeften, en vond grote verschillen tussen landen ([Santana et al. 2025](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf)). Verschillende operationele systemen kennen al betrouwbaarheid toe op basis van gegevens:

- EUSeaMap kent elke habitatcel de **minimale** betrouwbaarheid van haar invoerdescriptoren toe ([EMODnet SH 2021](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf)).
- OSPAR noemt een resultaat "onbeslist" wanneer het interval de drempel overspant ([OSPAR M3](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/)).
- b3gbi voegt bootstrap-BI's op kubusniveau toe aan indicatoren ([b3gbi-vignet](https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html)).
- Geïntegreerde SDM's combineren alleen-aanwezigheids-, aanwezigheid–afwezigheids- en telgegevens, elk via een eigen waarnemingssubmodel ([Isaac et al. 2020](https://nora.nerc.ac.uk/id/eprint/526349/)). Dit is de methodische route waarlangs de nauwkeurigheid van een EBV stijgt naarmate betere gegevens binnenkomen.

CAPTAIN modelleert monitoring expliciet. Vergeleken met willekeurige bescherming beschermde volledige herhaalde monitoring circa **35% meer soorten**, alleen-aanwezigheidsmonitoring door "burgerwetenschap" circa 32% meer, en determinatiefouten tot 20% hadden slechts een marginaal effect ([Silvestro et al. preprint](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)). Er gelden twee kanttekeningen. Die winst komt uit simulaties, en de simulator richt zich op sessiele organismen. Geen gepubliceerde CAPTAIN-toepassing optimaliseert de toewijzing van *monitoring*, en de behandeling van connectiviteit is impliciet, alleen via dispersie. prioritizr heeft daarentegen expliciete symmetrische en asymmetrische connectiviteitsstraffen ([prioritizr](https://search.r-project.org/CRAN/refmans/prioritizr/html/add_connectivity_penalties.html)).

**Voorstel.** Eén kleine overkoepelende module, een nieuwe BAT of een onderdeel van BAT-Policy, zou vier dingen doen:

1. De vereisten van elke EBV vastleggen: korrelgrootte, herhalingsinterval, taxa en meettype.
2. Per eenheid metrieken voor dekking en bias berekenen uit OBIS/GBIF-kubussen en gestructureerde reeksen. Eenheden zijn KRM-subregio's, OSPAR-AU's en Natura 2000-gebieden.
3. Een niveau toekennen door de betrouwbaarheidsregel van BAT-Policy te veralgemenen.
4. `ebv_gap_matrix.csv` en een onzekerheids-GeoTIFF wegschrijven.

De onzekerheidskaart *is* de kaart van monitoringhiaten: cellen met een hoge SD en een hoge beleidswaarde zijn de plekken waar monitoring ontbreekt. CAPTAIN beantwoordt vervolgens twee vragen. Draai het met verslechterde invoer (alleen aanwezigheid in plaats van abundantie, schaars in plaats van volledig) en het verschil toont de **informatiewaarde** van elk niveau, dat wil zeggen welke hiaten beschermingsbeslissingen werkelijk veranderen. Voer connectiviteitslagen (ECA, of stroomdichtheid uit circuittheorie) in als kenmerken of als beloningsbonus, en vergelijk het resultaat met prioritizr met connectiviteitsstraffen op dezelfde invoer. Voor zeehonden kunnen gebruikskaarten op zee planningseenheden wegen, wat de abundantie-EBV koppelt aan ruimtelijke prioritering. Voor rivieren past "welke barrières verwijderen binnen een budget" bij NHV Art. 9, maar daarvoor is een simulator voor vertakte netwerken nodig die het raster van CAPTAIN niet biedt.

## Eerste gedachten voor het antwoord aan de BMD-collega

*(Voorstellen, klaar om te plakken na lichte redactie.)*

1. **Eerst zeehonden, als "Verandering in zeehondenabundantie".** Gebruik gewone en grijze zeehond als soortgroep en OSPAR-AU's als rapportage-eenheden. Corrigeer tellingen met fracties op de rustplaats, pas per AU een Bayesiaanse trend toe en verdeel de abundantie over zee met de NWES-kaarten van 5 km uit 2026. Rapporteer op OSPAR-wijze (afnemend / stabiel / toenemend / onbeslist) met intervallen. Voeg later de bruinvis uit SCANS toe en behandel de monniksrob op locatieniveau. Het grootste risico is toegang tot geharmoniseerde tellingen per locatie; we moeten ICES WGMME en de HELCOM Seal Expert Group vroeg benaderen.
2. **Ja tegen "EBV's met nauwkeurigheid afhankelijk van databeschikbaarheid".** Dit is precies wat de GEO BON-definitie beoogt. Stel drie niveaus voor (gestructureerde survey + model; opportunistisch + model; alleen proxy), vastgelegd als metriek `data_tier` naast gemiddelde en SD in elke EBVCube, met de conservatieve minimum-van-invoer-regel van EUSeaMap bij het combineren van bronnen.
3. **Identificatie van hiaten volgt uit stap 2.** Kaarten van onzekerheid en gegevensondersteuning per eenheid, plus een matrix EBV × vereiste × rapportage-eenheid, leveren de monitoringhiaten direct op. Het hiatenartikel van EuropaBON uit 2025 is het kader om aan te halen.
4. **Zeegras en benthos zijn de snelle successen.** Bestaande BAT's leveren al SDM-ensembles voor alle vier zeegrassoorten, de EMODnet-zeegraslaag en instrumenten voor benthische samenstelling/turnover. Het nieuwe werk is samenvoegen en een onzekerheidslaag, geen nieuwe modellering.
5. **Connectiviteit plus CAPTAIN is een goede onderzoeksdemonstrator, maar vraagt om nieuwe invoer.** We hebben nog geen module voor terrestrische of zoetwaterhabitats. Voorgestelde demonstrator: bereken PC/ECA (in de stijl van ProtConn) bij meerdere dispersieafstanden, voer dit in CAPTAIN in, vergelijk met prioritizr en gebruik de monitoringinstellingen van CAPTAIN om de waarde van elk EBV-niveau te schatten. Dit zou nieuw zijn: geen gepubliceerd CAPTAIN-werk optimaliseert monitoring of gebruikt expliciete connectiviteit.
6. **Zoetwaterhabitats hebben een nieuwe BAT nodig.** Die kan de code voor connectiviteit van riviernetwerken hergebruiken, met NHV Art. 9 (25.000 km vrij stromende rivieren) als beleidskoppeling.
7. **Verpakking.** Publiceer uitvoer als EBVCube-netCDF en als pijplijnen in de stijl van BON in a Box met tussentijdse uitvoer, om aan te sluiten bij de beoordelingsverwachtingen van GEO BON.

**Open controles vóór toezegging:** de exacte M-3-drempel (CEMP-richtlijn); de EuropaBON-specificaties per EBV voor connectiviteit, zoetwater en benthische samenstelling; of BMD's eigen MS-documenten korrelgroottes of tijdstappen vastleggen; en de licenties van de rasters van Carter et al. en van de nationale zeehondentellingen.

## Conclusie

De vijf prioriteiten zijn niet één soort taak. Zeehonden hebben een nieuw *abundantiemodel* nodig bovenop volwassen telreeksen. Zeegras en benthos hebben *samenvoeging en onzekerheid* nodig bovenop gegevens en BAT-capaciteit die al bestaan. Connectiviteit en zoetwater hebben *nieuwe invoer en een nieuwe module* nodig voordat er een EBV kan worden berekend. Door het dataniveau een expliciete metriek per cel te maken, worden alle vijf één productfamilie, en wordt het identificeren van hiaten een bijproduct in plaats van een afzonderlijke studie.

Het meest onderscheidende idee is CAPTAIN niet te gebruiken om beschermde gebieden te kiezen, maar om informatie te prijzen: te vragen welke niveauverhoging, in welke eenheid, beslissingen het meest verandert. Dat verbindt EBV-productie, monitoringontwerp en beleidsdoelen (OSPAR M-3, NHV, GBF-doel 3) op een manier die geen hier beoordeelde bron tot nu toe heeft gedaan. Het moet worden gepresenteerd als een onderzoeksvoorstel, niet als een gevalideerde methode.

## Afkortingen

Afkortingen die in dit rapport en in de interactieve kaart worden gebruikt, in alfabetische volgorde. Officiële namen blijven in het Engels.

| Afkorting | Betekenis |
|---|---|
| ACCOBAMS | Agreement on the Conservation of Cetaceans of the Black Sea, Mediterranean Sea and contiguous Atlantic area |
| ACDD | Attribute Convention for Data Discovery |
| AMBER | Adaptive Management of Barriers in European Rivers (atlas van barrières) |
| AMBI | AZTI Marine Biotic Index |
| AOI | Interessegebied |
| API | Programmeerinterface |
| ARMS-MBON | Autonomous Reef Monitoring Structures – Marine Biodiversity Observation Network |
| AU | Beoordelingseenheid (OSPAR-beoordelingsgebied voor zeehonden) |
| BAT | Biodiversiteitsanalysetool (BMD) |
| BH2 | OSPAR-indicator voor bodemhabitats: toestand van bodemgemeenschappen |
| BMD | Biodiversity Meets Data (Horizon Europe-project) |
| BQI | Benthische kwaliteitsindex |
| CAPTAIN | Conservation Area Prioritization Through Artificial INtelligence |
| CBD | Verdrag inzake biologische diversiteit |
| CEMP | Coordinated Environmental Monitoring Programme (OSPAR) |
| CF | Climate and Forecast metadata conventions (netCDF) |
| CI | Betrouwbaarheids- of geloofwaardigheidsinterval |
| CLC | CORINE Land Cover |
| CLMS | Copernicus Land Monitoring Service |
| COI | Cytochroom-c-oxidase subeenheid I (DNA-barcodegen) |
| CORINE | Coordination of Information on the Environment |
| CWSS | Common Wadden Sea Secretariat |
| D1C2 | KRM-descriptor 1, criterium 2: populatieomvang |
| DOPA | Digital Observatory for Protected Areas (JRC) |
| DSM | Dichtheidsoppervlaktemodel |
| EBV | Essentiële biodiversiteitsvariabele |
| ECA | Equivalent verbonden oppervlak |
| EEA | Europees Milieuagentschap |
| EEZ | Exclusieve economische zone |
| EMODnet | European Marine Observation and Data Network |
| EOV | Essentiële oceaanvariabele |
| EQR | Ecologische kwaliteitsratio (KRW) |
| EU | Europese Unie |
| EUNIS | European Nature Information System (habitat classification) |
| EuropaBON | Europa Biodiversity Observation Network |
| GBF | Mondiaal biodiversiteitskader van Kunming-Montreal |
| GBIF | Global Biodiversity Information Facility |
| GEBCO | General Bathymetric Chart of the Oceans |
| GEO BON | Group on Earth Observations Biodiversity Observation Network |
| GES | Goede milieutoestand (KRM) |
| GLWD | Global Lakes and Wetlands Database |
| GSW | Global Surface Water (JRC) |
| HD | Habitatrichtlijn (92/43/EEG) |
| HELCOM | Baltic Marine Environment Protection Commission (Helsinki Commission) |
| HRL | High Resolution Layer (Copernicus) |
| ICES | International Council for the Exploration of the Sea |
| IMR | Instituut voor Marien Onderzoek (Noorwegen) |
| IUCN | International Union for Conservation of Nature |
| JRC | Gemeenschappelijk Centrum voor Onderzoek (Europese Commissie) |
| JSDM | Gezamenlijk soortverspreidingsmodel |
| MMU | Minimale karteringseenheid |
| MPA | Beschermd zeegebied |
| MSFD | Kaderrichtlijn Mariene Strategie (KRM, 2008/56/EG) |
| NM | Zeemijl |
| NPWS | National Parks and Wildlife Service (Ireland) |
| NRR | Natuurherstelverordening (EU 2024/1991) |
| NWES | Noordwest-Europees Plat |
| OBIS | Ocean Biodiversity Information System |
| OGC | Open Geospatial Consortium |
| OSPAR | Verdrag inzake de bescherming van het mariene milieu in het noordoostelijk deel van de Atlantische Oceaan (Oslo–Parijs) |
| PC | Connectiviteitskans |
| ProtConn | Indicator voor beschermd en verbonden land (ProtConn) |
| QSR | Quality Status Report (OSPAR) |
| SCANS | Small Cetaceans in European Atlantic waters and the North Sea (survey) |
| SCOS | Special Committee on Seals (UK) |
| SD | Standaardafwijking |
| SDM | Soortverspreidingsmodel |
| SEG | Seal Expert Group (HELCOM) |
| SMU | Seal Management Unit (UK) |
| SSP | Shared Socioeconomic Pathway (klimaatscenario) |
| TSEG | Trilateral Seal Expert Group (Wadden Sea) |
| UK | Verenigd Koninkrijk |
| VLIZ | Vlaams Instituut voor de Zee |
| WFD | Kaderrichtlijn Water (KRW, 2000/60/EG) |
| WGMME | ICES Working Group on Marine Mammal Ecology |
| WISE | Water Information System for Europe |
| WMS | Web Map Service (OGC standard) |

## Referenties, datasets en bronnen

Alle links zijn verzameld tijdens het onderzoek op 18 dec 2026; de volledige bronnenlijsten per onderwerp staan in [research_notes/](research_notes/). Items gemarkeerd met † konden tijdens het onderzoek niet worden geopend (HTTP 403 of betaalmuur) en zijn alleen via fragmenten gebruikt.

### EBV-kader en standaarden

- GEO BON — What are EBVs (klassen en definities): <https://geobon.org/ebvs/what-are-ebvs/>
- Jetz, W. et al. (2019) Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3:539–551. <https://doi.org/10.1038/s41559-019-0826-1> †
- EuropaBON EBV-workflowsjablonen (297 pp., 2023): <https://zenodo.org/records/10680436>
- EuropaBON-wiki met EBV-beschrijvingen (Master EBV list; structuur van terrestrische en zoetwaterecosystemen): <https://github.com/EuropaBON/EBV-Descriptions/wiki/Master-EBV-List>, <https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure>, <https://github.com/EuropaBON/EBV-Descriptions/wiki/Freshwater-Ecosystem-structure>
- Kissling, W.D. et al. (2026) routekaart voor Europa's biodiversiteitsmonitoringsysteem, *Nature Reviews Biodiversity*: <https://doi.org/10.1038/s44358-026-00140-6>; nieuws: <https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system>
- Santana, J. et al. (2025) Large biodiversity monitoring gaps remain across Europe. *Conservation Letters* e13134: <https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf>
- R-pakket ebvcube (EBVCube-netCDF): <https://ftp.fau.de/cran/web/packages/ebvcube/index.html>; EBV Data Portal: <https://portal.geobon.org>
- BON in a Box-pijplijnengine, standaarden en peerreview: <https://geo-bon.github.io/bon-in-a-box-pipeline-engine>, <https://geo-bon.github.io/bon-in-a-box-pipeline-engine/pipeline_standards.html>
- GBIF-waarnemingskubussen / B-Cubed: <https://www.gbif.org/occurrence-cubes>; b3gbi-vignet over onzekerheid: <https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html>; indicator-uncertainty: <https://github.com/b-cubed-eu/indicator-uncertainty>
- Isaac, N.J.B. et al. (2020) Data integration for large-scale models of species distributions. *TREE*: <https://nora.nerc.ac.uk/id/eprint/526349/>

### Zeezoogdieren en zeehonden

- OSPAR M-3 Abundantie en verspreiding van zeehonden, QSR 2023 †: <https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/>
- OSPAR M-5 Pupproductie van grijze zeehonden †: <https://oap.ospar.org/en/versions/2336-en-1-0-0-grey-seal-pup-production/>
- OSPAR QSR 2023 thematische beoordeling zeezoogdieren (toestand) †: <https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/>
- OSPAR CEMP-richtlijn (M-3-drempel, te controleren): <https://www.ospar.org/documents?v=38980>
- OSPAR ODIMS-aanleveringen van pupgegevens grijze zeehond: <https://odims.ospar.org/en/submissions/ospar_grey_seal_pup_msfd_2021_06_001/>
- HELCOM-indicatoren — abundantie van grijze zeehond, gewone zeehond en ringelrob: <https://indicators.helcom.fi/indicator/grey-seal-abundance>, <https://indicators.helcom.fi/indicator/harbour-seal-abundance/>, <https://indicators.helcom.fi/indicator/ringed-seal-abundance/>
- SCOS (2025) Scientific advice on matters related to the management of seal populations: <https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf>
- NatureScot Research Report 1421 — luchtsurveys van zeehonden in Schotland 2021–2025: <https://www.nature.scot/doc/naturescot-research-report-1421-aerial-surveys-seals-scotland-during-harbour-seal-moult-2021-2025>
- Cefas MOAT — abundantie en verspreiding van zeehonden (VK, KRM 2024): <https://moat.cefas.co.uk/biodiversity-food-webs-and-marine-protected-areas/seals/abundance-and-distribution/>
- Trilaterale zeehondenrapporten Waddenzee (CWSS/TSEG): <https://www.waddensea-worldheritage.org/sites/default/files/Harbour_Seal_Report_2024.pdf>, <https://waddensea-worldheritage.org/2024-2025-grey-seal-report>
- NPWS Irish Wildlife Manual 158 (survey gewone zeehond): <https://www.npws.ie/sites/default/files/publications/pdf/IWM158.pdf>; verspreiding van zeehonden, 10 km Art. 17-raster: <https://data.gov.ie/dataset/seal-distribution>
- IMR Noorwegen — gewone en grijze zeehond: <https://www.hi.no/en/hi/temasider/species/harbour-seals>, <https://hi.no/en/hi/temasider/species/grey-seal>
- Carter, M.I.D. et al. (2026) verspreiding op zee van grijze en gewone zeehonden over het Noordwest-Europees Plat. *J. Appl. Ecol.*: <https://doi.org/10.1111/1365-2664.70236>
- ICES WGMME-rapporten: <https://ices-library.figshare.com/articles/report/Working_Group_on_Marine_Mammal_Ecology_WGMME_/24131736>
- SCANS-IV-abundantie en dichtheidsmodellen (Gilles et al. 2023, 2025): <https://tethys.pnnl.gov/sites/default/files/publications/Gilles_etal_2023.pdf>, <https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022>
- ACCOBAMS Survey Initiative (Middellandse Zee, 2018): <https://accobams.org/main-activites/accobams-survey-initiative-2/asi-preliminary-results/>
- Status van de mediterrane monniksrob (IUCN 2023): <https://iucn.org/node/45893?language=fr>
- WISE Marine KRM Art. 8-rapporten (2024), bijv. Estland D1.2: <https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ee/bal/d1.2/art8-2024/@@view-report-data-2024>
- Rapportage onder Art. 17 van de Habitatrichtlijn: <https://cdr.eionet.europa.eu/help/habitats_art17>

### Zeegras

- EMODnet Seabed Habitats — samengestelde zeegras-EOV (metadata): <https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5>; data box: <https://emodnet.ec.europa.eu/en/seabed-habitats-databox>
- EMODnet EOV-rapport: <https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/d304_eov-report.pdf>
- Traganos, D. et al. (2022) Posidonia-kartering van de Middellandse Zee met Sentinel-2. *Front. Mar. Sci.*: <https://www.frontiersin.org/articles/10.3389/fmars.2022.871799>
- de los Santos, C.B. et al. (2019) Recent trend reversal for declining European seagrass meadows. *Nat. Commun.*: <https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699>
- OSPAR bedreigd/achteruitgaand habitat — Zostera-velden: <https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds>
- Seas At Risk (2025) Implementing the EU Nature Restoration Regulation at sea: <https://seas-at-risk.org/wp-content/uploads/2025/12/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf>
- EU-Natuurherstelverordening: <https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en>

### Benthische ongewervelden

- EMODnet Biology-product 6648 — macrobenthos Noordzee–Oostzee (metadata, ERDDAP): <https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648>, <https://erddap.emodnet.eu/erddap/griddap/biology_6648_Benthos_NorthSea-BalticSea_7eb9_d3ea_6c8d.html>
- EMODnet Biology-portaal: <https://emodnet.ec.europa.eu/biology>
- HELCOM macrofauna van zachte bodems (BQI): <https://indicators.helcom.fi/indicator/soft-bottom-macrofauna>
- OSPAR BH2 toestand van benthische habitatgemeenschappen †: <https://oap.ospar.org/en/versions/2569-en-1-0-0-condition-benthic-habitat/>
- WISE Marine — benthische habitats: <https://water.europa.eu/marine/europe-seas/biodiversity/benthic-habitats>
- Daraghmeh, N. et al. (2025) ARMS-MBON-datarelease: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969632/>
- Aylagas, E. et al. (2016) AMBI met COI-metabarcoding. *Front. Mar. Sci.*: <https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2016.00096/full>
- EMODnet Seabed Habitats eindrapport 2021 (betrouwbaarheid van EUSeaMap): <https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf>

### Zoetwaterhabitats

- Lehner, B. et al. (2025) Global Lakes and Wetlands Database v2. *ESSD* 17:2277: <https://essd.copernicus.org/articles/17/2277/2025/>
- Copernicus HRL Water & Wetness: <https://land.copernicus.eu/api/en/products/high-resolution-layer-water-and-wetness>
- CLMS vergelijkende validatie van oppervlaktewaterproducten: <https://land.copernicus.eu/en/technical-library/comparative-validation-of-surface-water-products/@@download/file>
- JRC Global Surface Water Explorer: <https://global-surface-water.appspot.com/>
- Belletti, B. et al. (2020) More than one million barriers fragment Europe's rivers. *Nature* 588:436–441: <https://www.nature.com/articles/s41586-020-3005-2>
- Grill, G. et al. (2019) Mapping the world's free-flowing rivers. *Nature* 569:215–221: <https://doi.org/10.1038/s41586-019-1111-9>
- EEA — barrières en hun effecten op Europese rivierecosystemen in beeld brengen: <https://www.eea.europa.eu/en/analysis/publications/tracking-barriers-and-their-impacts-on-european-river-ecosystems/>

### Terrestrische connectiviteit

- CBD GBF-doel 3 (ProtConn-componentindicator): <https://www.cbd.int/gbf/targets/3>
- Saura, S. et al. (2017) Protected area connectivity (ProtConn), JRC107478: <https://publications.jrc.ec.europa.eu/repository/handle/JRC107478>
- BISE — connectiviteit van beschermde gebieden in Europa: <https://biodiversity.europa.eu/europes-biodiversity/protected-areas/connectivity>
- JRC DOPA (Digital Observatory for Protected Areas): <https://dopa.jrc.ec.europa.eu/>
- EEA-rapport 2/2011 Landscape fragmentation in Europe (effectieve maaswijdte): <https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download>
- USGS — EBV voor ecosysteemomvang en versnippering: <https://www.usgs.gov/publications/ecosystem-extent-and-fragmentation>

### CAPTAIN en ruimtelijke prioritering

- CAPTAIN-projectsite en code: <https://www.captain-project.net/>, <https://github.com/captain-project>, <https://pypi.org/project/captain-project>
- Silvestro, D. et al. (2022) Improving biodiversity protection through artificial intelligence. *Nature Sustainability*: <https://www.captain-project.net/papers/Silvestro_et_al_2022_NatSust.pdf>; preprint met monitoringexperimenten: <https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full>
- CAPTAIN-uitbreiding voor herstel (2025), *Global Change Biology*: <https://onlinelibrary.wiley.com/doi/10.1111/gcb.71165>
- CAPTAIN-perspectief (2026), *Environmental Research Letters*: <https://iopscience.iop.org/article/10.1088/1748-9326/aea2ab>
- prioritizr-connectiviteitsstraffen en tutorial: <https://search.r-project.org/CRAN/refmans/prioritizr/html/add_connectivity_penalties.html>, <https://search.r-project.org/CRAN/packages/prioritizr/vignettes/connectivity_tutorial.html>
- Zonation 5: <https://syke.fi/en-US/Research__Development/Nature/Specialist_work/Zonation_in_Finland/Zonation_software>

### Webdiensten gebruikt in de interactieve kaart

- EMODnet Seabed Habitats WMS (zeegras, EUSeaMap): <https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms>
- EEA WMS Natura 2000-gebieden: <https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer>
- OBIS API (gerasterde waarnemingsrecords): <https://api.obis.org/>
- JRC Global Surface Water-tegels: <https://global-surface-water.appspot.com/>
- EEA CORINE Land Cover 2018 WMS: <https://image.discomap.eea.europa.eu/arcgis/services/Corine/CLC2018_WM/MapServer/WMSServer>

### Gebruikte repositorycomponenten

- [BAT-SDM_MPAEU](../../../../src/BAT-SDM_MPAEU/README.md), [BAT-Viewer](../../../../src/BAT-Viewer/README.md), [BAT-Policy](../../../../src/BAT-Policy/README.md), [BAT-CAPTAIN](../../../../src/BAT-CAPTAIN/README.md), [BAT-temporal_trends](../../../../src/BAT-temporal_trends/README.md), [BAT-eDNA_PEMA](../../../../src/BAT-eDNA_PEMA/README.md), [BAT-marine_habitat_diversity](../../../../src/BAT-marine_habitat_diversity/README.md), [BAT-LIST-Species_Habitats](../../../../src/BAT-LIST-Species_Habitats/README.md)
