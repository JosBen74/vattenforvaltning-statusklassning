# Exempel-prompter för statusklassning med MCP

Detta dokument innehåller färdiga prompter för att effektivisera statusklassning med MCP-integration.

---

## 1. Grundläggande statusklassning

### Prompt 1: Komplett statusklassning

```
Jag vill statusklassa följande vattendrag enligt EU:s vattendirektiv:

VATTENFÖREKOMST:
- Namn: [fyll i]
- EU_CD: [från VISS]
- Typ: Vattendrag
- Koordinater (SWEREF 99 TM): 
  * X: [fyll i]
  * Y: [fyll i]

INSTRUKTIONER:
1. Använd SLU MVM MCP-servern för ALL datahämtning
2. Sök provtagningsstationer inom 5 km radie
3. Hämta vattenkemidata för perioden 2022-2027:
   - Tot-P
   - Tot-N
   - pH
   - Syrehalt (O2)
   - Alkalinitet
4. Analysera mätvärden mot HVMFS 2019:25 gränsvärden
5. Jämför med cykel 3 data (Ekologisk_status_sjoar_cykel3.xlsx)
6. Klassificera ekologisk status
7. Generera rapport enligt Danafjord-mallen

VIKTIGT:
- Verifiera koordinatsystem (SWEREF 99 TM)
- Dokumentera alla MCP-anrop
- Inkludera osäkerhetsanalys
- Ange källor för alla data
```

---

## 2. Snabb datahämtning

### Prompt 2: Endast hämta mätdata

```
Använd SLU MVM MCP-servern för att:

1. Hitta alla vattenkemistationer inom 10 km från:
   - X: [koordinat]
   - Y: [koordinat]
   - Koordinatsystem: SWEREF 99 TM

2. För varje station, hämta:
   - Tot-P (µg/l)
   - Tot-N (µg/l)
   - pH
   - Syrehalt (mg/l)
   
3. Tidsperiod: 2022-01-01 till 2024-12-31

4. Exportera som:
   - JSON för vidare bearbetning
   - Excel-tabell för granskning
   - Sammanfattande statistik (medel, median, min, max)

Använd ENDAST MCP-servern, skapa inga fiktiva data.
```

---

## 3. Jämförelse mellan förvaltningscykler

### Prompt 3: Trendanalys cykel 2 vs cykel 3

```
Analysera trend för vattenkvalitet mellan förvaltningscykler:

VATTENFÖREKOMST: [namn] (EU_CD: [kod])

ANALYS:
1. Hämta data via MCP för:
   - Cykel 2: 2016-2021
   - Cykel 3: 2022-2027

2. Jämför följande parametrar:
   - Tot-P: medelkoncentration och trend
   - Tot-N: medelkoncentration och trend
   - pH: förändring
   - Syreförhållanden: förbättring/försämring

3. Bedöm om status:
   - Förbättrats
   - Oförändrad
   - Försämrats

4. Identifiera möjliga orsaker till förändringar

5. Exportera jämförelse som:
   - Tabell med före/efter värden
   - Graf som visar trend
   - Textanalys med slutsatser

Referera till Ekologisk_status_sjoar_cykel3.xlsx för cykel 3 data.
```

---

## 4. Kvalitetskontroll av data

### Prompt 4: Verifiera datakvalitet

```
Utför kvalitetskontroll av mätdata från MCP:

1. Hämta all tillgänglig vattenkemi för station [ID]

2. Kontrollera:
   - Antal mätningar per parameter
   - Tidstäckning (finns luckor?)
   - Extremvärden (outliers)
   - Mätfrekvens (månadsvis/kvartalsvis?)
   - Detektionsgränser

3. Bedöm datakvalitet enligt:
   - Tillräckligt antal mätningar för klassning?
   - Representativ tidsperiod?
   - Data från flera årstider?

4. Sammanfatta:
   - Styrkor i dataset
   - Brister/osäkerheter
   - Rekommendationer för kompletterande mätningar

Exportera som kvalitetsrapport med flaggade problem.
```

---

## 5. Automatiserad rapport

### Prompt 5: Generera standardrapport

```
Skapa en komplett statusklassningsrapport enligt Danafjord-mallen:

INDATA:
- Vattenförekomst: [namn]
- EU_CD: [kod]
- Koordinater: [X, Y] (SWEREF 99 TM)

RAPPORTSTRUKTUR:
1. Sammanfattning (1 sida)
   - Klassificering: [Hög/God/Måttlig/Otillfredsställande/Dålig]
   - Trend: [Förbättring/Oförändrat/Försämring]
   - Huvudsakliga påverkansfaktorer

2. Bakgrund
   - Beskrivning av vattenförekomst
   - Tidigare klassificering (cykel 2)
   - Miljökvalitetsnorm

3. Metod
   - Provtagningsstationer (från MCP)
   - Analyserade parametrar
   - Klassificeringsmetod (HVMFS 2019:25)

4. Resultat
   - Mätdata (tabeller och grafer)
   - Jämförelse med gränsvärden
   - Statistisk analys

5. Bedömning
   - Ekologisk status: [motivering]
   - Osäkerhet: [bedömning]
   - Kvalitetsfaktorer som avgör status

6. Slutsatser
   - Sammanfattning
   - Åtgärdsbehov
   - Rekommendationer

EXPORTFORMAT: PDF (Danafjord-stil)

Använd MCP för all datahämtning. Referera till:
- HVMFS 2019:25 (föreskrifter_klassificering_MKN_normer_för_ytvatten.pdf)
- Övergödningsriktlinjer (VM_riktlinjer_overgodning.pdf)
```

---

## 6. Felsökning och verifiering

### Prompt 6: Felsök MCP-integration

```
Verifiera att MCP-integration fungerar korrekt:

TEST 1: Lista tillgängliga MCP-servrar
- Visa vilka servrar som är aktiva

TEST 2: Testa SLU MVM MCP-server
- Sök efter en teststation
- Hämta en testmätning
- Verifiera att data returneras

TEST 3: Koordinatsystem
- Konvertera koordinat från WGS84 till SWEREF 99 TM
- Verifiera transformation

TEST 4: API-token
- Testa autentisering mot SLU MVM
- Verifiera behörigheter

Om något test misslyckas:
- Beskriv felet detaljerat
- Föreslå lösning baserat på INSTALLATION.md
- Hjälp mig att åtgärda problemet
```

---

## 7. Batch-statusklassning

### Prompt 7: Klassificera flera vattenförekomster

```
Statusklassa följande vattenförekomster:

LISTA:
1. [Namn 1] - EU_CD: [kod] - Koordinater: [X, Y]
2. [Namn 2] - EU_CD: [kod] - Koordinater: [X, Y]
3. [Namn 3] - EU_CD: [kod] - Koordinater: [X, Y]

WORKFLOW:
För varje vattenförekomst:
1. Hämta data via MCP (2022-2027)
2. Analysera mot HVMFS 2019:25
3. Klassificera status
4. Dokumentera resultat

EXPORTERA:
- Sammanfattande tabell (Excel)
- Individuella rapporter (PDF)
- Jämförelsematris (alla förekomster)

PRIORITERA:
- Effektivitet (batch-anrop till MCP)
- Konsistens (samma metod för alla)
- Verifierbarhet (dokumentera källor)
```

---

## 8. Expertkonsultation

### Prompt 8: Komplex bedömningssituation

```
Jag har en komplex statusklassningssituation:

SITUATION:
[Beskriv problematiken, t.ex. motstridiga data, gränsvärden nära trösklar, etc.]

VATTENFÖREKOMST:
- Namn: [fyll i]
- EU_CD: [fyll i]

DATA VIA MCP:
- [Sammanfatta tillgängliga data]

FRÅGESTÄLLNINGAR:
1. [Specifik fråga 1]
2. [Specifik fråga 2]

BEGÄRAN:
- Analysera situationen mot HVMFS 2019:25
- Referera till relevanta paragrafer
- Diskutera alternativa tolkningar
- Ge rekommendation med motivering
- Identifiera behov av kompletterande data

Basera analys på:
- Vattenkemidata från MCP
- HVMFS 2019:25 (lokala filer)
- Övergödningsriktlinjer (lokala filer)
- Eventuella undantagsmöjligheter
```

---

## Tips för effektiv användning

### Generella riktlinjer:

1. **Var specifik med koordinater**
   - Ange alltid koordinatsystem (SWEREF 99 TM)
   - Dubbelkolla X och Y (lätt att vända)

2. **Definiera tidsperiod**
   - Förvaltningscykel 3: 2022-2027
   - Tidigare cykler för jämförelse

3. **Namnge exportfiler logiskt**
   ```
   [EU_CD]_statusklassning_[datum].pdf
   [vattendrag]_vattenkemi_[år].xlsx
   ```

4. **Verifiera innan rapportering**
   - Granska MCP-data visuellt
   - Kontrollera extremvärden
   - Jämför med tidigare klassningar

5. **Dokumentera MCP-anrop**
   - Spara JSON-svar för transparens
   - Notera stations-ID och parametrar
   - Timestamp på datahämtning

---

**Använd dessa prompter som mallar och anpassa efter ditt specifika behov!**

*Skapad: 2025-12-14*
