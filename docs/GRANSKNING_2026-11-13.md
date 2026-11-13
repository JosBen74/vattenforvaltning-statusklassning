# Granskning av upplägget för AI-stödd statusklassning av vattendrag

**Datum:** 2026-11-13 · **Granskat:** commit `9f08cbd` (2026-02-17), körningen för Säveån, flödesmönstret för totalfosfor (TotP) och HVMFS 2019:25 · **Status:** förslag, ej beslutat

## Sammanfattning

Upplägget från februari klassificerar inte. Det läser upp den klassning som redan finns i VISS från cykel 3, och de få regler det själv tillämpar strider mot HVMFS 2019:25. Ett effektivt upplägg vänder på ordningen. Det utgår från ny övervakningsdata från SLU, räknar klasser med kod som testas mot föreskriftens tabeller och använder AI-modellen där föreskriften kräver bedömning och dokumentation.

1. **Fel indata:** koden läser förra cykelns resultat i stället för ny mätdata.
2. **Fel regler:** klassgränser och sammanvägning stämmer inte med föreskriften.
3. **Fel roll för AI:** modellen behövs i rimlighetsbedömning och dokumentation, inte i klassningen.

## Fynd

### 1. Fel indata: koden läser resultatet i stället för att ta fram det

- Steg 2 hämtar `waterclassificationmotivations` med `managementcycleidentifier="3"` och sparar VISS egna klasser. **Identifierare 3 betyder förvaltningscykel 1 (2004–2009), inte cykel 3.** Det visar VISS-metoden `managementcycles` (kontrollerat 2026-11-13): 3 = cykel 1, 1 = cykel 2, 2 = cykel 3, 4 och 5 = förlängningar av cykel 2 och 3. För Säveån ger identifierare 3 totalt 27 motiveringar med Kontinuitet "Dålig". Identifierare 2 (cykel 3) ger 99 motiveringar och ingen klassning av Kontinuitet.
- Steg 3 för vattendrag hämtar ingen mätdata. Koden säger själv: `"SLU MVM-integration planerad för nästa version"`.
- VISS returnerade inga EK-värden för Säveån. Steg 4 föll därför tillbaka på att kopiera VISS status (`"kalla": "VISS (inga egna EK-beräkningar)"`).
- **Följd:** resultatet för Säveån ("Måttlig") är VISS klassning från cykel 1, inte en ny bedömning och inte ens den senaste. Inför nästa cykel är det just den klassningen som ska tas fram, så upplägget löser inte uppgiften.
- HaV används inte alls. SLU-anropen finns bara i de äldre skripten för Mjörn (sjö).

### 2. Fel regler: klassgränser och sammanvägning stämmer inte med HVMFS 2019:25

| Regel i koden | Vad HVMFS 2019:25 säger | Konsekvens |
|---|---|---|
| `ek_till_status`: samma gränser 0,8/0,6/0,4/0,2 för alla parametrar | Varje parameter har egna gränser i bilaga 1–5. TotP i vattendrag: Hög ≥ 0,7, God 0,5–0,7, Måttlig 0,3–0,5, Otillfredsställande 0,2–0,3 (bilaga, tabell 2.1). IPS och bottenfaunaindex har andra gränser. | Ett TotP-EK på 0,75 är Hög enligt föreskriften men God i koden. 0,55 är God enligt föreskriften men Måttlig i koden. |
| Lägsta EK bland *alla* faktorer styr (one-out-all-out rakt av) | 2 kap. 5 §: biologin vägs först. Fysikalisk-kemiska faktorer får bara sänka från hög eller god till måttlig. Hydromorfologi får bara sänka från hög till god. | Om koden fått EK-värden hade Kontinuitet "Dålig" dragit Säveån till Dålig. Enligt föreskriften kan hydromorfologi aldrig ge sämre än god. |
| Ingen osäkerhets- eller rimlighetsbedömning | 2 kap. 4 §: osäkerhet och rimlighet ska bedömas per parameter och kvalitetsfaktor. Orimliga resultat ska utredas och ersättas med expertbedömning (10 §). | Kravet saknas helt. |
| Ingen dokumentation per kvalitetsfaktor | 2 kap. 12 §: underlag, val av parametrar, justerade referensvärden och expertbedömningar ska redovisas för varje vattenförekomst. | Utdata räcker inte som underlag i VISS. |
| MKN-mål "God 2027" som standardvärde om tolkningen misslyckas | Normen kan ha undantag, tidsfrist eller mindre stränga krav. | Ett tolkningsfel ser ut som ett riktigt svar. |
| Risk = "Hög" om färre än 2 år kvar till målåret | Regeln finns inte i föreskriften. | Påhittad bedömning i ett beslutsunderlag. |

### 3. Tekniska brister som ökar förvaltningskostnaden

- Tre olika bas-URL:er för VISS i repot (`/API?method=`, `/api`, `/api/Waterbody/Search`). Bara den första ger data.
- Fyra skript för Mjörn med överlappande logik. Inga tester.
- Filerna `docs/*.pdf` är zip-arkiv med fel filändelse. Föreskriften går inte att läsa därifrån. En läsbar kopia finns i `OneDrive\Dokument\Vatten\`.
- Rapportskriptet för Råödasjön hänvisar till HVMFS 2013:19, som är ersatt av 2019:25.
- API-nycklar ska bara förvaras i `.env` (som är undantagen från git) eller i en lösenordshanterare.

## Analys: vad bättre modeller ändrar, och vad de inte ändrar

**Det som inte ändras:** klassningen är myndighetsutövning med exakta tabeller. Den ska räknas med kod som ger samma svar varje gång och kan granskas. Att låta en språkmodell sätta klasser vore ett steg bakåt.

**Det som ändras:**

1. **Regler som data.** Dagens modeller kan läsa bilaga 1–5 och skriva ut klassgränser, krav på underlagsdata och sammanvägningsregler som en versionerad regelfil med hänvisning till tabell och sida. En handläggare granskar filen en gång. Tidigare hårdkodades förenklade gränser.
2. **Agentisk datahämtning.** En agent kan köra hela kedjan för alla vattendrag i länet. Den hanterar avvikande API-svar, saknade stationsnummer och #SAKNAS-fall och lägger dem på en granskningslista i stället för att stanna.
3. **Rimlighetsbedömning enligt 4 §.** Modellen kan jämföra varje resultat mot förra cykeln, mot stationer uppströms och nedströms och mot påverkansanalysen. Den flaggar det som ser orimligt ut, med motivering. Människan utreder.
4. **Dokumentation enligt 12 §.** Modellen kan skriva utkast till motiveringstext per kvalitetsfaktor utifrån beräkningen och underlaget. Det är troligen den största tidsvinsten, eftersom texten i dag skrivs för hand.
5. **Underlag för expertbedömning enligt 10 §.** Modellen sammanställer det som finns. Bedömningen görs av handläggaren.

## Förslag: effektiviserat upplägg

Börja med TotP i vattendrag. Flödet är dokumenterat, SLU har ett referensverktyg och resultatet går att jämföra.

| Steg | Vem gör vad | Ersätter i dag (flödesmönstret) |
|---|---|---|
| 1. Urval | Kod: hämta länets vattendrag och stationer från VISS. Förra cykelns klass sparas som jämförelse, inte som indata. | Manuell sökning per åtgärdsområde |
| 2. Mätdata | Kod: SLU MVM `observations-service/v2` för TotP, AbsF, SO4, Ca, Mg för 2019–2024 (eller aktuell period). Kontroll av krav på underlagsdata enligt bilagan. | Steg 1.1–1.3: nedladdning, städning av kolumn A–CE, pivottabell |
| 3. Stöddata | Kod: SLU-filen `vattendrag-i-mvm-markanvandning-och-lerhalt-cykel4_v3.xlsx` kopplas på MVM-ID. Filen innehåller redan kopplingen station till vattenförekomst för cykel 4 (`MS_CD_C4`) för 1 549 stationer. Luckor går till granskningslistan. | Steg 1.4: XLETAPP och listan "Saknar underlag" |
| 4. Beräkning | Fas A: koden fyller SLU:s Shiny-mall automatiskt och resultatet läses in. Fas B: referensmodellen implementeras i kod och testas mot Shiny-resultaten tills alla teststationer stämmer. | Steg 1.5–1.6 |
| 5. Klass och sammanvägning | Kod: regelfilen från bilagorna och 2 kap. 5 § i rätt ordning (biologi, fys-kem, hydromorfologi). | Saknas i dag |
| 6. Rimlighet och osäkerhet | AI: flaggar avvikelser mot förra cykeln, grannstationer och påverkan, med motivering. | Görs i dag i huvudet |
| 7. Dokumentation | AI: utkast till motivering per kvalitetsfaktor och VISS importmall. | Steg 1.7–1.8 och fritext i VISS |
| 8. Beslut | Handläggaren granskar flaggor och utkast, gör expertbedömningar och importerar. | Oförändrat |

**Acceptanskriterier före driftsättning:**

- Regelfilen granskad av en handläggare med ansvar för statusklassning.
- Beräkningen ger samma klass som SLU:s verktyg för alla stationer i en testmängd (förslag: ett åtgärdsområde).
- Varje klass i utdata har hänvisning till regel, data och period.
- Informationssäkerhetsklassning gjord. Data som skickas till en språkmodell är öppen miljödata, men det bör bekräftas och dokumenteras.

## Osäkerheter

- SLU:s beräkningsverktyg har flyttat till `vom.slu.se/gh/statusklassning_totalfosfor_vattendrag` och har inget API. Referensmodellen beskrivs i SLU-rapport 2021:15 (Fölster m.fl.). Om rapporten räcker för att återskapa modellen exakt är inte kontrollerat. Det avgör om fas B går att genomföra.
- Åtkomsten till datakällorna är kontrollerad 2026-11-13, se `docs/DATAKALLOR_ATKOMST_2026-11-13.md`.
- Kraven på underlagsdata för TotP i vattendrag (antal prover, period) har inte lästs i detalj i bilagan.
- Tidsvinsten är inte mätt. Påståendet "under en timme mot dagar" i tidigare material gäller hämtning av befintlig VISS-klassning, inte en ny klassning.
- VISS API:s nuvarande skick och villkor är inte testade sedan februari 2026.

## Rekommendationer

1. Behandla den befintliga koden som en prototyp för att läsa VISS, inte som en klassningsmotor.
2. Låt vattenverksamheten äga fortsättningen som internt projekt med förvaltningsobjekt och infosäkerhetsklassning. Det här dokumentet kan vara ett startunderlag.
3. Om ett test görs: ta ett åtgärdsområde, kör fas A och jämför med det manuella flödet för samma stationer. Mät tiden.
4. Rensa repot: en VISS-klient, regelfil i stället för hårdkodade gränser, läsbara PDF:er, tester.

## Källor

- HVMFS 2019:25, 2 kap. 3–5, 10 och 12 §§ samt bilagan om näringsämnen, tabell 2.1 (`OneDrive\Dokument\Vatten\Föreskrifter statusklassning ytvatten.pdf`)
- Kod: `src/base_statusklassning.py`, `src/river_statusklassning.py`, `src/viss_client.py`, commit `9f08cbd`
- Utdata: `data/statusklassning_savean.json` (körd 2026-02-17)
- Manuellt flöde: `Flödesschema statusklassning övergödning.pdf`, sammanfattat i PAI-mönster 20260303-001

---
*AI-deklaration: Granskningen är gjord av Claude (Anthropic) på uppdrag av Josef Bengtson. Regelhänvisningarna är kontrollerade mot föreskriftstexten. Förslaget är inte granskat av sakkunnig inom statusklassning.*
