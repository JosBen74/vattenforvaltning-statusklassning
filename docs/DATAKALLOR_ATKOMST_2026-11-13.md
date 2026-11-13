# Datakällor för statusklassning av vattendrag: åtkomst

**Kontrollerat:** 2026-11-13 med testanrop från en lokal dator. Fokus: totalfosfor (TotP) i vattendrag, cykel 4.

## Sammanfattning

Allt som behövs för att automatisera TotP-flödet är åtkomligt i dag. Mätdata och stöddata från SLU är öppna, och VISS fungerar med den nyckel som finns. Det som saknas är skrivbehörighet i VISS, som ska ligga hos handläggaren, och bekräftad åtkomst till fiskdata från elfiskeregistret.

## Översikt

| # | Källa | Behövs till | Åtkomst | Vad som krävs |
|---|---|---|---|---|
| 1 | **VISS REST-API** `viss.lansstyrelsen.se/API?method=` | Vattenförekomster, tidigare klassning, MKN, åtgärder | ✅ Fungerar med nyckel i `.env` | En verksamhet som tar över behöver egen nyckel från VISS-förvaltningen. |
| 2 | **VISS ArcGIS** `ext-geodata-applikationer.lansstyrelsen.se/.../lst_viss_karttjanst/MapServer` | Geometrier och ekologisk status som karta | ✅ Öppen, ingen nyckel | Inget. CC BY 4.0, ange "Källa: VISS". Förvaltningscykel anges inte. |
| 3 | **SLU Miljödata-MVM, API v2** `miljodata.slu.se/api/observations-service/v2/` | Mätvärden TotP, AbsF, SO4, Ca, Mg; bottenfauna och kiselalger | ✅ Fungerar med SLU:s publika biljett (`token`). Utan biljett: HTTP 400. | Inget för öppna data. Svaret anger `isAuthorized: false`, det vill säga bara publika data. Koden säger att biljetten gällde till 2026-10-31, men den fungerade 2026-11-13. Bevaka den. |
| 4 | **SLU stöddata cykel 4** `vattendrag-i-mvm-markanvandning-och-lerhalt-cykel4_v3.xlsx` | Altitud, markanvändning (PLC6), lerhalt till referensvärdet för TotP | ✅ Öppen nedladdning | Inget. Filen har också kopplingen station till vattenförekomst (`MS_CD_C4`) för 1 549 stationer med minst 6 prover 2018–2023. |
| 5 | **SLU beräkningsverktyg** `vom.slu.se/gh/statusklassning_totalfosfor_vattendrag` | Referensvärde, EK och klass för TotP | ⚠️ Nås i webbläsare, inget API | Fas A: fyll mallen automatiskt och ladda upp manuellt eller via webbläsarautomation. Fas B: återskapa modellen ur SLU-rapport 2021:15 och testa mot verktyget. Den gamla adressen på shinyapps.io svarar fortfarande. |
| 6 | **SLU Elfiskeregistret (SERS)** `aqua.slu.se/dvfisk/sers` | Fisk (VIX) för biologisk kvalitetsfaktor | ❓ Ej verifierad | Webbapplikation. Det är oklart om uttag kräver konto och om det finns ett API. Kontakta `sers@slu.se`. Behövs inte för TotP. |
| 7 | **Stationsregistret** `stationsregister.miljodatasamverkan.se` | Stationsnummer, skapa saknade stationer (steg 1.6.1) | ⚠️ Webbplatsen och en GeoServer-tjänst svarar, men inga lager lästes ut | Läsning: SLU-filen (4) och MVM (`euId`) täcker kopplingen. Att skapa stationer kräver inloggning som datavärd eller handläggare. |
| 8 | **SMHI hydrologiska observationer** `opendata-download-hydroobs.smhi.se` | Flöden till rimlighetsbedömning | ✅ Öppen | Inget. |
| 9 | **SMHI Vattenwebb** (S-HYPE, SVAR) | Modellerade flöden och belastning till rimlighet och påverkan | ✅ Webbplatsen öppen, nedladdningsvägar ej testade | Kontrollera API eller nedladdning om rimlighetssteget byggs. |
| 10 | **HaV** | Föreskrift HVMFS 2019:25 med bilagor, vägledningar | ✅ Dokument, inget data-API behövs | Läsbar kopia finns i `OneDrive\Dokument\Vatten\`. Kontrollera att versionen är konsoliderad och aktuell. |
| 11 | **Vattenkartan** | Publik visning | ❌ Svarade inte (timeout) | Behövs inte. VISS och ArcGIS täcker samma data. |
| 12 | **VISS import (skriv)** | Lägga in ny klassning | ❌ Inte för AI-flödet | Kräver VISS-konto med redigeringsrätt för länet. Ska ligga hos handläggaren som sista steg. |

## Tre fynd som påverkar upplägget

### 1. VISS cykelidentifierare är inte cykelnumret

Metoden `managementcycles` ger:

| `managementcycleidentifier` | Betyder |
|---|---|
| 3 | Förvaltningscykel 1 (2004–2009) |
| 1 | Förvaltningscykel 2 (2010–2016) |
| 4 | Förlängning av förvaltningscykel 2 |
| 2 | Förvaltningscykel 3 (2017–2021) |
| 5 | Förlängning av förvaltningscykel 3 |

Den gamla koden använde 3 och fick alltså cykel 1. Cykel 4 finns inte i listan än. Slå alltid upp identifieraren via `managementcycles` i stället för att hårdkoda den.

### 2. SLU har redan gjort det svåraste kopplingsarbetet för cykel 4

Stöddatafilen innehåller kopplingen station till vattenförekomst för cykel 4. Den innehåller också all stöddata till referensvärdet. Det ersätter steg 1.4 och 1.7 i det manuella flödet, inklusive XLETAPP och listan "Saknar underlag".

### 3. Mätdata finns i den omfattning som krävs

Testet gällde Säveån vid utloppet ur Mjörn (MVM-station 38947). Det gav 72 prov 2019–2024 med Totalfosfor i alla, 13 parametrar och produkten Vattenkemi. I Lerums kommun finns 108 MVM-stationer, varav 9 i Säveåns system.

## Vad som krävs för att gå vidare

| Behov | Vem | Hur |
|---|---|---|
| Egen VISS-nyckel för verksamheten | Vattenverksamheten | Begärs av VISS-förvaltningen vid länsstyrelserna |
| Bekräftat att SLU:s publika biljett får användas i automatiserade flöden | Verksamheten | Fråga SLU Vatten och miljö (datavärden) |
| Åtkomst till elfiskedata | Verksamheten | `sers@slu.se`, bara när fisk ska ingå |
| Skrivbehörighet i VISS | Handläggare | Finns redan hos dem som klassar i dag |

---
*AI-deklaration: Testanropen och sammanställningen är gjorda av Claude (Anthropic) på uppdrag av Josef Bengtson. Resultaten gäller 2026-11-13 och kan ändras när tjänsterna uppdateras.*
