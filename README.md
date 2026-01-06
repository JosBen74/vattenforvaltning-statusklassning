# Vattenförvaltning Statusklassning

AI-assisterad statusklassificering av svenska vattenförekomster enligt EU:s vattendirektiv och svenska miljökvalitetsnormer (MKN).

## Översikt

Detta projekt kombinerar:
- **VISS API** - Vatteninformationssystem Sverige (statusdata, MKN)
- **SLU Miljödata** - Vattenkemi och biologiska kvalitetsfaktorer
- **SHARK** - Havsmiljödata från SMHI
- **Claude AI** - Analys och rekommendationer

## Projektstruktur

```
vattenforvaltning-statusklassning/
├── src/                          # Källkod
│   ├── statusklassning_workflow.py   # Huvudworkflow
│   ├── statusklassning_mjorn_komplett.py  # Komplett exempel Mjörn
│   ├── mjorn_status.py               # Mjörn statusanalys
│   ├── mjorn_mcp_status.py           # MCP-baserad analys
│   └── mjorn_statusklassning_exempel.py
│
├── data/                         # Data
│   ├── mjorn_vattenkemi_data.json    # Vattenkemidata
│   ├── statusklassning_mjörn.json    # Statusklassning resultat
│   ├── slu_mvm_*.txt                 # SLU rådata
│   └── *.csv, *.xlsx                 # Övervakningsdata
│
├── docs/                         # Dokumentation
│   ├── MKN_GUIDE.md                  # Miljökvalitetsnormer
│   ├── SHARK_API_GUIDE.md            # SHARK API guide
│   ├── SNABBSTART.md                 # Kom igång
│   ├── INSTALLATION.md               # Installation
│   ├── STATUSKLASSNING_APP_ARKITEKTUR.md
│   └── *.pdf                         # Föreskrifter och riktlinjer
│
└── mcp-servers/                  # MCP-servrar
    ├── viss-mcp/                     # VISS API integration
    ├── shark-mcp/                    # SHARK havsmiljödata
    └── slu_miljodata_mcp.py          # SLU miljödata
```

## Installation

### Förutsättningar

- Python 3.10+
- Claude Code CLI med MCP-stöd

### MCP-servrar

Konfigurera i `.mcp.json`:

```json
{
  "mcpServers": {
    "viss-mcp": {
      "command": "uv",
      "args": ["--directory", "path/to/viss-mcp", "run", "viss-mcp"]
    },
    "shark-mcp": {
      "command": "uv",
      "args": ["--directory", "path/to/shark-mcp", "run", "shark-mcp"]
    }
  }
}
```

## Användning

### Statusklassning av vattenförekomst

```python
from src.statusklassning_workflow import StatusklassningWorkflow

# Analysera sjö med EU_CD
workflow = StatusklassningWorkflow()
result = workflow.analyze("SE649340-130011")  # Mjörn
```

### Med MCP-verktyg

```
# Sök vattenförekomst
mcp__viss-mcp__search_waterbody(name="Mjörn")

# Hämta statusklassning
mcp__viss-mcp__get_status_classification(eu_cd="SE649340-130011")

# Hämta MKN
mcp__viss-mcp__get_environmental_quality_standard(eu_cd="SE649340-130011")
```

## Statusklassning

### Ekologisk status (5-gradig skala)

| Status | Betydelse |
|--------|-----------|
| Hög | Inga eller mycket små avvikelser från opåverkade förhållanden |
| God | Liten avvikelse från opåverkade förhållanden |
| Måttlig | Måttlig avvikelse |
| Otillfredsställande | Stor avvikelse |
| Dålig | Allvarlig avvikelse |

### Kemisk status (2-gradig skala)

| Status | Betydelse |
|--------|-----------|
| God | Uppfyller alla gränsvärden |
| Uppnår ej god | Överskrider ett eller flera gränsvärden |

## Dokumentation

- [Snabbstart](docs/SNABBSTART.md)
- [Installation](docs/INSTALLATION.md)
- [MKN Guide](docs/MKN_GUIDE.md)
- [SHARK API Guide](docs/SHARK_API_GUIDE.md)
- [App-arkitektur](docs/STATUSKLASSNING_APP_ARKITEKTUR.md)

## Datakällor

| Källa | Data | API |
|-------|------|-----|
| [VISS](https://viss.lansstyrelsen.se) | Statusklassning, MKN, åtgärder | REST |
| [SLU Miljödata](https://miljodata.slu.se) | Vattenkemi, biologiska data | REST |
| [SHARK](https://shark.smhi.se) | Havsmiljödata | REST |

## Licens

MIT
