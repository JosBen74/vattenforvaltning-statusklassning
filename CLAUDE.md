# CLAUDE.md - Vattenförvaltning Statusklassning

## Projektöversikt

AI-assisterad statusklassificering av svenska vattenförekomster enligt EU:s vattendirektiv.

## Tech Stack

- **Python 3.10+** - Huvudspråk
- **MCP-servrar** - VISS, SHARK, SLU Miljödata
- **Claude AI** - Analys och rekommendationer

## Projektstruktur

```
src/           - Python-källkod för statusklassning
data/          - Vattenkemidata, resultat (JSON, CSV, Excel)
docs/          - Guider, föreskrifter (MD, PDF)
mcp-servers/   - MCP-serverimplementationer
```

## MCP-verktyg tillgängliga

### VISS (viss-mcp)
- `search_waterbody` - Sök vattenförekomst (namn, EU_CD, län)
- `get_status_classification` - Hämta statusklassning
- `get_environmental_quality_standard` - Hämta MKN
- `check_mkn_compliance` - Kontrollera MKN-efterlevnad
- `get_measures` - Hämta åtgärder

### SHARK (shark-mcp)
- Havsmiljödata från SMHI

### SLU Miljödata
- `slu_search_stations` - Sök mätstationer
- Vattenkemi och biologiska kvalitetsfaktorer

## Vanliga arbetsflöden

### Analysera vattenförekomst
1. Sök med `search_waterbody(name="...")` eller använd EU_CD direkt
2. Hämta status med `get_status_classification(eu_cd="...")`
3. Hämta MKN med `get_environmental_quality_standard(eu_cd="...")`
4. Analysera och ge rekommendationer

### Exempel: Mjörn
```
EU_CD: SE649340-130011
Typ: Sjö (LW)
Län: Västra Götaland
```

## Statusskala

| Ekologisk | Kemisk |
|-----------|--------|
| Hög | God |
| God | Uppnår ej god |
| Måttlig | |
| Otillfredsställande | |
| Dålig | |

## Viktiga filer

- `src/statusklassning_workflow.py` - Huvudworkflow
- `docs/MKN_GUIDE.md` - Miljökvalitetsnormer
- `docs/SHARK_API_GUIDE.md` - SHARK API

## Verifiering

```bash
# Testa VISS MCP
python -c "from mcp_servers.viss_mcp import search_waterbody; print(search_waterbody(name='Mjörn'))"
```

## Konventioner

- EU_CD format: `SE` + koordinater (t.ex. `SE649340-130011`)
- Vattenkategorier: `LW` (sjö), `RW` (vattendrag), `CW` (kust), `GW` (grundvatten)
- Förvaltningscykler: 1, 2, 3 (nuvarande: 3)
