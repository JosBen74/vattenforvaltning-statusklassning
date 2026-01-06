# Statusklassningsapp - Arkitektur & Implementation

**Syfte:** Generell app för statusklassning av alla vattentyper i Sverige
**Datum:** 2025-12-14
**Status:** Under utveckling

---

## Översikt

En komplett lösning för automatiserad statusklassning av:
- ✅ Sjöar (t.ex. Mjörn)
- ✅ Vattendrag
- ✅ Kustvatten
- ✅ Grundvatten

---

## Datakällor & MCP-servrar

### 1. VISS MCP - Officiell statusklassning
**Täcker:** Alla vattentyper
**Status:** ⏳ API nere (tillgängligt efter 2025-12-16)

**Funktioner:**
- `search_waterbody` - Hitta vattenförekomst
- `get_status_classification` - Hämta officiell statusklassning
- `get_environmental_quality_standard` - Hämta miljökvalitetsnormer (MKN)
- `check_mkn_compliance` - Kontrollera om MKN uppnås
- `get_measures` - Hämta åtgärder

**Använd för:**
- EU_CD identifiering
- Officiell statusklassning (förvaltningscykel 1-3)
- MKN och åtgärdsprogram
- Riskbedömning

---

### 2. SLU Miljödata MCP - Sjöar & Vattendrag
**Täcker:** Sötvatten (sjöar, vattendrag)
**Status:** ✅ FUNGERAR (efter Opus-fix)

**Funktioner:**
- `slu_search_stations` - Sök provtagningsstationer
- `slu_get_water_chemistry` - Vattenkemi med statistik
- `slu_get_macrophytes` - Makrofytdata
- `slu_get_observations` - Generella observationer

**API-endpoints (verifierade):**
```python
# Hitta stationer
GET /observations-service/v2/stations/query
  ?municipality={kommun}  # VIKTIGT: municipality, inte county!

# Hämta vattenkemi
GET /observations-service/v2/full-samples/query
  ?stationIds={id}
  &fromYear={år}  # MÅSTE ha tidsfilter!
  &toYear={år}
```

**Använd för:**
- Detaljerad vattenkemi (fosfor, kväve, pH, siktdjup, klorofyll)
- Biologiska kvalitetsfaktorer (makrofyter, växtplankton)
- Trendanalys över tid
- EK-värden beräkning

**Verifierad data:**
- Mjörn: 957 mätningar, 156 parametrar (2018-2024)

---

### 3. SHARK MCP - Kustvatten
**Täcker:** Marina vatten (kust, öppet hav)
**Status:** ❌ Behöver fixas (fel URL)

**Funktioner:**
- `search_datasets` - Sök SHARK dataset
- `get_dataset_data` - Hämta kustdata
- `get_coastal_chemistry` - Aggregerad vattenkemi
- `list_available_areas` - Lista kustområden

**Problem:**
```python
# Nuvarande (FEL):
SHARK_BASE_URL = "https://sharkdata.smhi.se"  # DNS-fel

# Ska vara:
SHARK_BASE_URL = "https://shark.smhi.se"  # ✓ Fungerar
```

**Använd för:**
- Kustvattendata (salinitet, näringsämnen)
- Biologiska data (växtplankton, djurplankton, bottenfauna)
- Statusklassning av kustvattenförekomster

---

## Routing-logik

### Automatisk vattentypdetektering

```python
def get_data_sources(vattenforekomst):
    """
    Bestäm vilka datakällor som ska användas baserat på vattentyp
    """
    # 1. Hämta från VISS först (ger vattentyp)
    viss_data = viss_mcp.search_waterbody(name=vattenforekomst)

    vattenkategori = viss_data["kategori"]

    sources = {
        "viss": True,  # Används alltid
        "slu": False,
        "shark": False
    }

    # 2. Routing baserat på kategori
    if vattenkategori == "LW":  # Lake Water (Sjö)
        sources["slu"] = True

    elif vattenkategori == "RW":  # River Water (Vattendrag)
        sources["slu"] = True

    elif vattenkategori == "CW":  # Coastal Water (Kustvatten)
        sources["shark"] = True

    elif vattenkategori == "GW":  # Groundwater (Grundvatten)
        # Endast VISS (ingen detaljdata från SLU/SHARK)
        pass

    return sources
```

---

## App-arkitektur

### Modular uppbyggnad

```
statusklassning-app/
├── core/
│   ├── classifier.py          # Huvudlogik för klassning
│   ├── data_aggregator.py     # Aggregerar data från källor
│   └── ek_calculator.py       # Beräknar EK-värden
│
├── datasources/
│   ├── viss_client.py         # VISS MCP integration
│   ├── slu_client.py          # SLU MCP integration
│   └── shark_client.py        # SHARK MCP integration
│
├── models/
│   ├── waterbody.py           # Vattenförekomst-modell
│   ├── classification.py      # Statusklassning-modell
│   └── quality_factors.py     # Kvalitetsfaktorer
│
├── utils/
│   ├── router.py              # Routing-logik
│   ├── validators.py          # Datavalidering
│   └── formatters.py          # Output-formattering
│
└── api/
    ├── routes.py              # REST API endpoints
    └── schemas.py             # Pydantic schemas
```

---

## Workflow för statusklassning

### Steg 1: Identifiera vattenförekomst

```python
# Input: Namn eller EU_CD
vattenforekomst = identify_waterbody(
    name="Mjörn",
    county="Västra Götaland"
)

# Output:
{
    "eu_cd": "SE658352-163189",
    "namn": "Mjörn",
    "kategori": "LW",  # Sjö
    "typ": "L-SE6",
    "vattenmyndighet": "Västerhavets vattenmyndighet"
}
```

### Steg 2: Hämta officiell klassning (VISS)

```python
viss_klassning = get_viss_classification(
    eu_cd=vattenforekomst.eu_cd,
    cycle=3  # Förvaltningscykel 2021-2027
)

# Output:
{
    "ekologisk_status": "God",
    "kemisk_status": "Uppnår ej god",
    "mkn": {
        "mal": "God",
        "malar": 2027
    }
}
```

### Steg 3: Hämta detaljdata (SLU/SHARK)

```python
if vattenforekomst.kategori in ["LW", "RW"]:
    # Sjö/Vattendrag → SLU
    detaljdata = get_slu_data(
        eu_cd=vattenforekomst.eu_cd,
        from_year=2018,
        to_year=2024
    )

elif vattenforekomst.kategori == "CW":
    # Kustvatten → SHARK
    detaljdata = get_shark_data(
        area=vattenforekomst.omrade,
        from_year=2018,
        to_year=2024
    )
```

### Steg 4: Beräkna EK-värden

```python
ek_varden = calculate_ek_values(
    observationer=detaljdata,
    vattentyp=vattenforekomst.typ,
    referensvarden=get_reference_values(vattenforekomst.typ)
)

# Output:
{
    "totalfosfor": 0.80,  # God
    "totalkväve": 0.94,   # Hög
    "siktdjup": 0.70,     # God (begränsande)
    "klorofyll": 0.78,    # God
    "makrofyter": 0.85    # Hög
}
```

### Steg 5: Sammanvägd bedömning

```python
klassning = aggregate_classification(
    viss_data=viss_klassning,
    ek_varden=ek_varden,
    metod="one-out-all-out"
)

# Output:
{
    "sammanvagd_ekologisk_status": "God",
    "begransande_parameter": "siktdjup",
    "lagsta_ek": 0.70,
    "uppnar_mkn": False,  # pga kemisk status
    "riskbedomning": "Risk att ej uppnå MKN"
}
```

### Steg 6: Åtgärdsrekommendationer

```python
atgarder = recommend_measures(
    klassning=klassning,
    mkn=viss_klassning.mkn,
    trender=detaljdata.trender
)

# Output:
[
    {
        "typ": "Förorenande ämnen",
        "beskrivning": "Kvicksilver (ubiquitärt ämne)",
        "prioritet": "Medel",
        "ansvar": "Nationellt/internationellt"
    },
    {
        "typ": "Trendövervakning",
        "beskrivning": "Förstärkt övervakning av siktdjup",
        "prioritet": "Hög",
        "ansvar": "Regionalt"
    }
]
```

---

## API-design

### REST API endpoints

```python
# 1. Sök vattenförekomst
GET /api/waterbodies/search?name={namn}&county={län}

# 2. Hämta vattenförekomst
GET /api/waterbodies/{eu_cd}

# 3. Genomför statusklassning
POST /api/classify
{
    "eu_cd": "SE658352-163189",
    "from_year": 2018,
    "to_year": 2024,
    "include_measures": true
}

# 4. Hämta historisk klassning
GET /api/waterbodies/{eu_cd}/classifications?cycle=3

# 5. Exportera rapport
GET /api/waterbodies/{eu_cd}/report?format=pdf
```

### Response-format

```json
{
    "vattenforekomst": {
        "eu_cd": "SE658352-163189",
        "namn": "Mjörn",
        "kategori": "Sjö",
        "typ": "L-SE6"
    },
    "klassning": {
        "ekologisk_status": "God",
        "kemisk_status": "Uppnår ej god",
        "ek_varden": {...},
        "begransande_parameter": "siktdjup"
    },
    "data": {
        "sources": ["VISS", "SLU"],
        "period": "2018-2024",
        "antal_matningar": 957
    },
    "atgarder": [...],
    "genererad": "2025-12-14T19:30:00Z"
}
```

---

## Nästa steg

### Fas 1: Grundläggande funktion (vecka 1)
- [x] Verifiera SLU MCP ✓
- [ ] Fixa SHARK MCP URL
- [ ] Vänta på VISS API
- [ ] Skapa router-logik
- [ ] Implementera basklassning

### Fas 2: Beräkningsmotor (vecka 2)
- [ ] EK-värde beräkning
- [ ] Referensvärden per sjötyp
- [ ] Trendanalys
- [ ] One-out-all-out aggregering
- [ ] Osäkerhetsanalys

### Fas 3: API & Integration (vecka 3)
- [ ] REST API med FastAPI
- [ ] WebSocket för realtidsuppdateringar
- [ ] Caching-lager
- [ ] Rate limiting
- [ ] Autentisering

### Fas 4: UI & Rapportering (vecka 4)
- [ ] Web-gränssnitt
- [ ] Kartvisning
- [ ] PDF-rapporter
- [ ] Excel-export
- [ ] Dashboard för flera vatten

---

## Teknisk stack

### Backend
- **Python 3.14**
- **FastAPI** - REST API
- **Pydantic** - Datavalidering
- **SQLAlchemy** - Databas (cache)
- **httpx** - API-anrop
- **pandas** - Dataanalys

### MCP Integration
- **FastMCP** - MCP server framework
- **VISS MCP** - Officiell klassning
- **SLU MCP** - Sötvattendata
- **SHARK MCP** - Kustvattendata

### Frontend (framtida)
- **React** eller **Svelte**
- **Leaflet** - Kartvisning
- **Chart.js** - Grafer
- **TailwindCSS** - Styling

### Deployment
- **Docker** - Containerisering
- **Docker Compose** - Multi-container
- **PostgreSQL** - Persistent storage
- **Redis** - Caching

**Se komplett deployment-guide:** `DEPLOYMENT_GUIDE.md`

Deployment-alternativ:
1. **Claude Desktop + MCP** - För 1-5 användare (enklast)
2. **Claude Code CLI** - För tekniska användare
3. **Web-app (intern server)** - För 5-20 användare (rekommenderat)
4. **Web-app (cloud)** - För 20+ användare
5. **Claude.ai + HTTP MCP** - Kräver konvertering till HTTP/SSE

---

## Exempel: Olika vattentyper

### Sjö (Lake)
```python
classify("Mjörn", county="Västra Götaland")
# → Använder: VISS + SLU
# → Data: Vattenkemi, makrofyter från SLU
```

### Vattendrag (River)
```python
classify("Göta älv", county="Västra Götaland")
# → Använder: VISS + SLU
# → Data: Vattenkemi, bottenfauna från SLU
```

### Kustvatten (Coastal)
```python
classify("Gullmarsfjorden", area="Västerhavet")
# → Använder: VISS + SHARK
# → Data: Salinitet, växtplankton från SHARK
```

### Grundvatten (Groundwater)
```python
classify("Kristianstadslätten", type="GW")
# → Använder: VISS endast
# → Data: Kvantitativ status, kemisk status
```

---

## Kvalitetssäkring

### Datavalidering
- ✓ Verifiera EU_CD format
- ✓ Kontrollera datumintervall
- ✓ Validera mätvärden mot fysiska gränser
- ✓ Flagga outliers

### Felhantering
- ✓ Graceful degradation (om en källa saknas)
- ✓ Retry-logik för API-anrop
- ✓ Logging av alla fel
- ✓ Användarvänliga felmeddelanden

### Testing
- Unit tests (pytest)
- Integration tests (MCP-servrar)
- End-to-end tests
- Performance tests

---

**Skapad:** 2025-12-14
**Uppdaterad:** 2025-12-15
**Status:** Arkitektur klar, MCP-servrar uppdaterade, deployment-guide skapad

**Genomfört:**
- ✅ SLU MCP verifierad och fungerande
- ✅ SHARK MCP uppdaterad med nya API-endpoints (v2.0.0)
- ✅ Deployment-guide skapad (5 olika alternativ)
- ✅ Docker-konfiguration klar

**Nästa:**
- ⏳ Vänta på VISS API (efter 2025-12-16)
- 🔄 Implementera routing-logik
- 🧪 Testa med kustvattenexempel (Gullmarsfjorden)
