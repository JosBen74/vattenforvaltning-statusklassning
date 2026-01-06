# Statusklassning vattendrag - Dokumentation

**Exportdatum:** 2025-12-14  
**Syfte:** Underlag för statusklassning av vattendrag enligt EU:s vattendirektiv

---

## Innehåll

### 1. Regelverk och föreskrifter

#### föreskrifter_klassificering_MKN_normer_för_ytvatten.pdf (9.2 MB)
- **Typ:** Myndighetsdokument - Föreskrifter
- **Beskrivning:** HVMFS 2019:25 - Havs- och vattenmyndighetens föreskrifter om klassificering och miljökvalitetsnormer avseende ytvatten
- **Användning:** Juridiskt bindande regelverk för statusklassificering
- **Innehåll:** 
  - Klassindelning (hög, god, måttlig, otillfredsställande, dålig)
  - Gränsvärden för kvalitetsfaktorer
  - Bedömningsgrunder för ekologisk och kemisk status

#### VM_riktlinjer_overgodning.pdf (5.2 MB)
- **Typ:** Vägledning
- **Beskrivning:** Vattenmyndigheternas riktlinjer för övergödning
- **Användning:** Metodstöd för bedömning av näringsämnen (Tot-P, Tot-N)
- **Relevant för:** Övergödningspåverkan i sjöar och vattendrag

#### Kompletterande_riktlinjer_miljokonsekvensnormer_undantag.pdf (6.9 MB)
- **Typ:** Vägledning
- **Beskrivning:** Kompletterande riktlinjer för miljökonsekvensbedömningar och undantag
- **Användning:** Vid bedömning av möjligheter till undantag från MKN
- **Relevant för:** Långsiktig planering och motivering av statusbedömningar

---

### 2. Data och mätningar

#### slu_mvm_251201_152734193_Matvarden_Vattenkemi_data.txt (1.6 MB)
- **Typ:** Rådata - Vattenkemi
- **Källa:** SLU MVM (Miljödata)
- **Datum:** 2024-12-01, 15:27:34
- **Format:** Textfil med vattenkemiska mätdata
- **Parametrar:** Tot-P, Tot-N, pH, syrehalt, alkalinitet m.fl.
- **Användning:** Primärdata för ekologisk statusbedömning

#### slu_mvm_251201_152734193_Matvarden_Makrofyter_data.txt (0 byte)
- **Typ:** Rådata - Makrofyter (vattenväxter)
- **Status:** Tom fil - ingen data tillgänglig vid export
- **Not:** Kontrollera SLU MVM för aktuella makrofytdata om relevant

#### Övervakning_i_Sjöar_SE5.csv (672 KB)
- **Typ:** Övervakningsdata - Sjöar
- **Region:** SE5 (Västerhavets vattendistrikt)
- **Format:** CSV (cp1252-kodning)
- **Encoding-varning:** Använd korrekt teckenkodning vid inläsning
- **Användning:** Regional översikt av sjöövervakning
- **Innehåll:** Provtagningsstationer, frekvens, parametrar

---

### 3. Statusbedömningar

#### Ekologisk_status_sjoar_cykel3.xlsx (9.5 KB)
- **Typ:** Statusklassificering
- **Förvaltningscykel:** Cykel 3 (2022-2027)
- **Format:** Excel-fil
- **Innehåll:** Sammanställning av ekologisk status för sjöar
- **Användning:** Jämförelse mellan förvaltningscykler, trendanalys

#### Ekologisk_Status_Danafjord.pdf (188 KB)
- **Typ:** Exempel/fallstudie
- **Vattenkropp:** Danafjorden
- **Beskrivning:** Komplett statusklassificering av specifik vattenförekomst
- **Användning:** Referensdokument för metodologi och rapportstruktur

---

### 4. API-åtkomst

#### Miljödata_PublicTicke.txt (512 byte)
- **Typ:** API-nyckel
- **System:** SLU MVM miljödata
- **Säkerhet:** Public token - begränsad åtkomst
- **Användning:** Automatiserad datahämtning från SLU:s miljödatabas
- **API-dokumentation:** https://miljodata.slu.se/MVM/OpenAPI

---

## Arbetsflöde för statusklassning

### Steg 1: Identifiera vattenförekomst
- Använd VISS (https://viss.lansstyrelsen.se/) för att identifiera EU_CD
- Lokalisera geografiska koordinater (SWEREF 99 TM)

### Steg 2: Hämta mätdata
- Via SLU MVM API (använd Miljödata_PublicTicke.txt)
- Sök efter relevanta provtagningsstationer
- Exportera vattenkemiska data (Tot-P, Tot-N, pH, syre, etc.)

### Steg 3: Analysera data
- Jämför mätvärden mot gränsvärden i HVMFS 2019:25
- Bedöm trend mellan förvaltningscykler
- Använd Ekologisk_status_sjoar_cykel3.xlsx för jämförelse

### Steg 4: Klassificera status
- Tillämpa föreskrifter från HVMFS 2019:25
- Dokumentera enligt struktur i Ekologisk_Status_Danafjord.pdf
- Beakta riktlinjer för övergödning (VM_riktlinjer_overgodning.pdf)

### Steg 5: Rapportering
- Följ standardiserad rapportstruktur
- Inkludera osäkerhetsanalys
- Motivera eventuella undantag (Kompletterande_riktlinjer_miljokonsekvensnormer_undantag.pdf)

---

## Tekniska specifikationer

### Koordinatsystem
- **Standard:** SWEREF 99 TM (EPSG:3006)
- **Alternativ:** WGS84 för internationell kompatibilitet
- **Viktigt:** Kontrollera alltid metadata - anta aldrig koordinatsystem

### Teckenkodning
- **CSV-filer:** cp1252 (Windows-1252)
- **Konvertering:** UTF-8 rekommenderas för modern systemkompatibilitet

### Dataformat
- **Excel:** .xlsx (Office Open XML)
- **Text:** .txt med variabel struktur
- **PDF:** Skannade och digitala dokument

---

## Viktiga länkar

- **VISS:** https://viss.lansstyrelsen.se/
- **SLU MVM:** https://miljodata.slu.se/MVM/
- **SHARK (kustvatten):** https://shark.smhi.se/api/docs/
- **Vattenmyndigheterna:** https://www.vattenmyndigheterna.se/
- **MKN (miljökvalitetsnormer):** https://www.vattenmyndigheterna.se/vattenforvaltning/miljokvalitetsnormer-for-vatten.html
- **HaV:** https://www.havochvatten.se/

---

## Begränsningar och förbehåll

1. **Regelverk kan ändras:** Kontrollera alltid gällande version av HVMFS och andra föreskrifter
2. **Dataaktualitet:** Verifiera att mätdata är från relevant tidsperiod
3. **Kompletterande källor:** Dessa dokument täcker inte alla aspekter - komplettera vid behov med:
   - Hydromorfologi
   - Biologiska kvalitetsfaktorer (fisk, bottenfauna)
   - Specifika förorenande ämnen
4. **Juridisk rådgivning:** Detta utgör inte individuell juridisk rådgivning

---

## Support och kontakt

Vid frågor om:
- **Regelverk:** Havs- och vattenmyndigheten (HaV)
- **Data:** SLU MVM support
- **Metodologi:** Respektive vattenmyndighet
- **VISS:** Länsstyrelsen i ditt vattendistrikt

---

**Dokumentsammanställning:** Claude AI (Anthropic)  
**Version:** 1.0  
**Senast uppdaterad:** 2025-12-14
