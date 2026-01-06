# Statusklassning - Sjon Mjorn
## Lerum, Vastra Gotaland

**Datum:** 2025-12-14
**Genomford med:** MCP-servrar (VISS, SLU Miljodata)

---

## Sammanfattning

En statusklassning av sjon Mjorn har inletts med anv andning av tillgangliga MCP-servrar for miljodatabaser.

### Vattenforekomst
- **Namn:** Mjorn
- **Kommun:** Lerum och Alingsas
- **Lan:** Vastra Gotaland
- **Kategori:** Sjo (Lake)
- **Area:** 54,5 km²
- **Maxdjup:** 48 meter
- **Hojd over havet:** 57,1 m

### VISS-information
- **VISS URL:** https://viss.lansstyrelsen.se/Waters.aspx?waterMSCD=WA92968406
- **Naturvardesklass:** "Sarskilt hoga naturvarden" (hogsta klassningen)

---

## Aktuellt lage (2025-12-14)

### API-tillganglighet

#### VISS API - NERE FOR UNDERHALL
VISS-systemet ar for narvarande inte tillgangligt pa grund av underhallsarbete.

**Status:**
- Externt tillgangligt: NEJ
- Lansstyrelseanvandare: Fr.o.m. 2025-12-16
- Externa anvandare: Prognos kommer nasta vecka

**Alternativ:**
- Lansstyrelsens vattenkarta: https://ext-webbgis.lansstyrelsen.se/e17e00dc-cfac-4314-a619-ec4533254346/
- Miljokvalivetsnormer: https://www.vattenmyndigheterna.se/vattenforvaltning/miljokvalitetsnormer-for-vatten.html

#### SLU Miljodata API
SLU:s API fungerar! Problem loste genom att anvanda ratta parametrar.

**Status:** ✓ FUNGERANDE

**Losning:**
- Anvand `municipality` istallet for `county` vid stationssok
- Filtrera alltid med `fromYear` och `toYear` for att undvika timeout
- Anvand endpoint `/full-samples/query` for vattenkemi
- Station-ID for Mjorn: 6121 (EU_CD: SE642849-129932)

**Verifierad data hamtad:**
- 957 vattenkemimatningar fran 22 provtillfallen (2018-2024)
- 156 olika parametrar inklusive fosfor, kvave, pH, siktdjup, klorofyll

---

## MCP-servrar konfigurerade

### 1. VISS MCP
**Status:** Installerad men VISS API ar nere
**Version:** 1.0.0
**Plats:** `C:\Users\josef\mcp-servers\viss-mcp`

**Verktyg:**
- `search_waterbody` - Sok vattenforekomster i VISS
- `get_environmental_quality_standard` - Hamta miljokvalitetsnormer (MKN)
- `get_status_classification` - Hamta statusklassning per forvaltningscykel
- `check_mkn_compliance` - Kontrollera MKN-compliance
- `get_measures` - Hamta atgarder och atgardsprogram

### 2. SLU Miljodata MCP
**Status:** ✓ Installerad och FUNGERANDE
**Version:** Konfigurerad med fastmcp
**Plats:** `C:\Users\josef\mcp-servers\slu_miljodata_mcp.py`

**Verktyg:**
- `slu_search_stations` - Sok provtagningsstationer
- `slu_get_station_details` - Hamta stationsdetaljer
- `slu_get_water_chemistry` - Hamta vattenkemidata med statistik
- `slu_get_macrophytes` - Hamta makrofytdata
- `slu_search_parameters` - Sok tillgangliga parametrar
- `slu_get_observations` - Hamta miljoobservationer

**Fungerande API-anrop (verifierade):**

```python
# Hitta stationer
GET https://miljodata.slu.se/api/observations-service/v2/stations/query
  ?token=PUJD93023KAS943HD
  &municipality=Lerum

# Hamta vattenkemi
GET https://miljodata.slu.se/api/observations-service/v2/full-samples/query
  ?token=PUJD93023KAS943HD
  &stationIds=6121
  &fromYear=2018
  &toYear=2024
```

### 3. SHARK MCP
**Status:** Installerad (for kustvattenforestaltet, ej relevant for Mjorn)
**Version:** 1.0.0
**Plats:** `C:\Users\josef\mcp-servers\shark-mcp`

---

## Faktisk vattenkemidata for Mjorn (2018-2024)

**Hamtad fran SLU Miljodata API - Station 6121**

| Parameter | Matningar | Medel | Min | Max | Enhet |
|-----------|-----------|-------|-----|-----|-------|
| Totalfosfor | 36 | 11.1 | 6.9 | 26.0 | µg/l P |
| Totalkväve | 35 | 728 | 560 | 850 | µg/l N |
| pH | 20 | 7.4 | 7.0 | 7.9 | - |
| Siktdjup | 19 | 3.2 | 2.0 | 4.5 | m |
| Klorofyll a | 11 | 6.4 | 3.9 | 10.0 | µg/l |
| Syrgashalt | 32 | 9.3 | 5.9 | 14.0 | mg/l O2 |
| Vattentemperatur | 36 | 11.6 | 0.7 | 22.3 | °C |
| TOC | 18 | 7.0 | 5.3 | 8.2 | mg/l C |
| Alkalinitet | 19 | 0.28 | 0.25 | 0.33 | mekv/l |

**Provtillfallen:** 22 st (2018-03-09 till 2024-08-07)
**Totalt antal matningar:** 957
**Antal parametrar:** 156

**Identifierade Mjorn-stationer:**

| Station ID | Namn | Typ | EU_CD | Kommun |
|------------|------|-----|-------|--------|
| 6121 | Mjorn | Sjo | SE642849-129932 | Alingsas |
| 59379 | Mjorn | Sjo | - | Alingsas |
| 26075 | Mjorn tillfode | Vattendrag | SE642454-129420 | Lerum |
| 38947 | Savean, utlopp ur Mjorn | Vattendrag | SE642140-130060 | Lerum |
| 42711 | Savean, inlopp Mjorn | Vattendrag | SE642765-130540 | Alingsas |

---

## For att genomfora statusklassning

### Steg 1: Identifiera vattenforekomst i VISS
**Nar VISS API ar tillgangligt:**

```python
# Anvand VISS MCP
search_waterbody(
    name="Mjorn",
    county="Vastra Gotaland",
    water_category="LW"  # Lake Water
)
```

**Forvantat resultat:**
- EU_CD: `SE<nummer>` (t.ex. SE658352-163189)
- Vattenmyndighet: Vasterhavets vattenmyndighet
- Forvaltningscykel: 3 (2021-2027)

### Steg 2: Hamta statusklassning fran VISS

```python
# Anvand VISS MCP
get_status_classification(
    eu_cd="SE<nummer>",
    cycle=3
)
```

**Forvantat resultat:**
- Ekologisk status: (Hog/God/Mattlig/Otillfredsst allande/Dalig)
- Kemisk status: (Uppnar ej god/Uppnar god)
- Kvalitetsfaktorer: Fysikalisk-kemisk, Biologisk
- Hydromorfologi

### Steg 3: Hamta vattenkemidata fran SLU

**VIKTIGT: Anvand MUNICIPALITY istallet for region/county**

```python
# Anvand SLU MCP - KORREKT metod
import httpx

# 1. Sok stationer med municipality-parameter
url = "https://miljodata.slu.se/api/observations-service/v2/stations/query"
params = {
    "token": "PUJD93023KAS943HD",
    "municipality": "Lerum"  # INTE county eller region!
}
response = httpx.get(url, params=params)
stations = response.json()["stations"]

# 2. Hamta vattenkemi for specifik station
url = "https://miljodata.slu.se/api/observations-service/v2/full-samples/query"
params = {
    "token": "PUJD93023KAS943HD",
    "stationIds": "6121",  # Station ID for Mjorn
    "fromYear": "2018",    # MASTE inkludera tidsintervall!
    "toYear": "2024"
}
response = httpx.get(url, params=params, timeout=120.0)
data = response.json()

# 3. Extrahera varden
for sample in data["samples"]:
    datum = sample["samplingDate"]
    for obs in sample["observations"]:
        parameter = obs["propertyName"]
        for val in obs["observationValues"]:
            varde = val["value"]
            enhet = val["unit"]
```

**VERIFIERAT FUNGERANDE for Mjorn:**
- Station ID: 6121
- EU_CD: SE642849-129932
- 957 matningar hamtade (2018-2024)

**Parametrar for statusklassning:**
- **Totalfosfor** (µg/l) - Trofitillstand
- **Totalkv ave** (µg/l) - Naringsberikning
- **Siktdjup** (m) - Ljusforhallanden
- **Klorofyll-a** (µg/l) - Algforekomst
- **pH** - Surhet/alkalinitet
- **Syrehalt** - Bottenvatten

### Steg 4: Hamta biologiska kvalitetsfaktorer

```python
# Hamta makrofytdata (vattenvaxter)
slu_get_macrophytes(
    eu_cd="SE<nummer>",
    start_year=2019,
    end_year=2024,
    include_species_list=True
)
```

**Biologiska kvalitetsfaktorer:**
- V axtplankton (artsammansattning, abundans)
- Makrofyter (vattenvaxter, artdiversitet)
- Bottenfauna (artforekomst, index)
- Fisk (artsammansattning)

---

## Klassningssystem enligt vattendirektivet

### Ekologisk status (5-gradig skala)

| Klass | Beskrivning | EK-vardespann |
|-------|-------------|---------------|
| **Hog** | Opaverkad eller nara opaverkad | 0,8 - 1,0 |
| **God** | Svagt paverkad | 0,6 - 0,8 |
| **Mattlig** | Maattligt paverkad | 0,4 - 0,6 |
| **Otillfredsst allande** | Kraftigt paverkad | 0,2 - 0,4 |
| **Dalig** | Mycket kraftigt paverkad | 0 - 0,2 |

**EK-varde (Ekologisk Kvalitetskvot):**
Jamforelse mellan observerat varde och referensvarde for opaverkade sjoar av samma typ.

### Kemisk status (2-gradig skala)

- **Uppnar god kemisk status:** Alla prioriterade amnen underunskride r gransvardet
- **Uppnar ej god kemisk status:** Minst ett prioriterat amne overskrider gransvardet

---

## Historisk information om Mjorn

### Tidigare miljoproblem
- **Eutrofiering:** Sjion hade tidigare problem med oversigodning
- **Nuvarande bedomning (Lansstyrelsen):** Eutrofieringsproblem anses inte langre foreligga

### Aktuella projekt (2025)
- **Vattentakt:** Undersoke ning pagar for att anvanda Mjorn som ravattenkalla for dricksvatten
- **Samverkan:** Lerum kommun och Goteborgs stad
- **Planerad samradstid:** Hosten 2025

### Vattenstand
- **Vinter 2025:** Onormalt hoga nivaer i januari (58,81 m, +35 cm over medel)
- **Uppstromning:** Ca 55 km rinnande vatten

---

## Rekommendationer

### 1. Nar VISS API ar tillgangligt (efter 2025-12-16)

Kor foljande MCP-kommandon:

```bash
# I Claude Desktop med MCP aktiverat
# Sok Mjorn
search_waterbody(name="Mjorn", county="Vastra Gotaland")

# Hamta statusklassning
get_status_classification(eu_cd="<EU_CD>", cycle=3)

# Hamta MKN
get_environmental_quality_standard(eu_cd="<EU_CD>")
```

### 2. Hamta kompletterande data fran SLU

```bash
# Sok stationer
slu_search_stations(station_name="Mjorn")

# Hamta vattenkemi
slu_get_water_chemistry(eu_cd="<EU_CD>", parameters=["totalfosfor", "totalkv ave"])

# Hamta makrofyter
slu_get_macrophytes(eu_cd="<EU_CD>")
```

### 3. Kompletterande kallor

- **VISS vattenkarta:** Karttjanst med alla vattenforekomster
- **Vattenmyndigheterna.se:** Officiell information om MKN
- **Projekt Mjorn:** https://projektmjorn.se/ - Lokal information

---

## Kontakt

**VISS-support:** viss-support@lansstyrelsen.se
**SLU Miljodata:** Via https://miljodata.slu.se/

---

**Rapport genererad:** 2025-12-14
**Verktyg:** VISS MCP, SLU Miljodata MCP
**Status:** Avvaktar VISS API-tillganglighet
