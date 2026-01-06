# SHARK API Integration - Kustvattendata

**SHARK:** Svenskt HavsARKiv (Swedish Ocean Archive)  
**API-dokumentation:** https://shark.smhi.se/api/docs/  
**Webbgränssnitt:** http://shark.smhi.se/  
**Data-API:** https://sharkdata.smhi.se/  

---

## Om SHARK

SHARK innehåller **marint miljöövervakningsdata** från haven runt Sverige:
- Biologiska data (plankton, benthos, fisk, säl)
- Fysikaliska data (temperatur, salinitet)
- Kemiska data (näringsämnen, syreförhållanden)

**Förvaltare:** SMHI (Sveriges meteorologiska och hydrologiska institut)  
**Uppdrag:** Havs- och vattenmyndigheten (HaV) - nationellt data centrum för oceanografi och marinbiologi

---

## När använda SHARK vs SLU MVM?

### SHARK (detta API)
✓ **Kustvatten** och havsområden  
✓ Östersjön, Västerhavet, Kattegatt, Skagerrak  
✓ Marina biologiska data  
✓ Oceanografiska mätningar  

### SLU MVM (befintlig MCP-server)
✓ **Sjöar** och **vattendrag**  
✓ Inlandsvatten  
✓ Vattenkemi och makrofyter  
✓ Sötvattensekologi  

**Regel:** För **kustvattenförekomster** → använd SHARK API

---

## SHARK API-struktur

### Bas-URL:er

```
SHARKdata API: https://sharkdata.smhi.se/
SHARKweb:      http://shark.smhi.se/
API docs:      https://shark.smhi.se/api/docs/
```

### Huvudendpoints

#### 1. Datasets (datauppsättningar)

```
GET https://sharkdata.smhi.se/datasets/table.txt
GET https://sharkdata.smhi.se/datasets/list.json
GET https://sharkdata.smhi.se/datasets/table.json
```

**Returnerar:** Lista över alla tillgängliga dataset med metadata

#### 2. Dataset-metadata

```
GET https://sharkdata.smhi.se/datasets/{dataset_id}/metadata.txt
GET https://sharkdata.smhi.se/datasets/{dataset_id}/metadata.json
```

**Exempel:**
```
https://sharkdata.smhi.se/datasets/SHARK_Bacterioplankton_ABU_2006_UMSC_Bactabund/metadata.json
```

#### 3. Dataset-data

```
GET https://sharkdata.smhi.se/datasets/{dataset_id}/data.txt
GET https://sharkdata.smhi.se/datasets/{dataset_id}/data.json
```

**Format:**
- `.txt` - Tabbseparerad text (öppnas i Excel/texteditor)
- `.json` - JSON-objekt med header och rader

#### 4. Resources (administrativa data)

```
GET https://sharkdata.smhi.se/resources/table.txt
GET https://sharkdata.smhi.se/resources/table.json
```

**Innehåll:**
- Header-översättningar
- Datavalidering (screening)
- Taxonomisk information

#### 5. Export-format

```
GET https://sharkdata.smhi.se/exportformats/table.txt
GET https://sharkdata.smhi.se/exportformats/list.json
```

**Download:**
```
GET https://sharkdata.smhi.se/exportformats/{format_id}/download
```

---

## Python-integration för statusklassning

### Installation

```bash
pip install requests pandas --break-system-packages
```

### Grundläggande SHARK-klient

```python
import requests
import pandas as pd
from typing import Dict, List, Optional
import json

class SHARKClient:
    """
    Klient för SHARK API - kustvattendata från SMHI
    
    Användning:
        client = SHARKClient()
        datasets = client.list_datasets()
        data = client.get_dataset_data('SHARK_PhysicalChemical_2023')
    """
    
    BASE_URL = "https://sharkdata.smhi.se"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Lansstyrelsen-Statusklassning/1.0'
        })
    
    def list_datasets(self, format='json') -> Dict:
        """
        Hämta lista över alla tillgängliga dataset
        
        Args:
            format: 'json', 'txt' eller 'table'
            
        Returns:
            Dict eller text beroende på format
        """
        url = f"{self.BASE_URL}/datasets/list.{format}"
        response = self.session.get(url)
        response.raise_for_status()
        
        if format == 'json':
            return response.json()
        return response.text
    
    def get_dataset_metadata(self, dataset_id: str) -> Dict:
        """
        Hämta metadata för specifikt dataset
        
        Args:
            dataset_id: Dataset-identifierare
            
        Returns:
            Dict med metadata
        """
        url = f"{self.BASE_URL}/datasets/{dataset_id}/metadata.json"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()
    
    def get_dataset_data(
        self, 
        dataset_id: str, 
        as_dataframe: bool = True
    ) -> pd.DataFrame:
        """
        Hämta data från dataset
        
        Args:
            dataset_id: Dataset-identifierare
            as_dataframe: Om True, returnera pandas DataFrame
            
        Returns:
            DataFrame eller dict med data
        """
        url = f"{self.BASE_URL}/datasets/{dataset_id}/data.json"
        response = self.session.get(url)
        response.raise_for_status()
        data = response.json()
        
        if as_dataframe and 'rows' in data:
            return pd.DataFrame(data['rows'], columns=data.get('header', []))
        
        return data
    
    def search_datasets(
        self, 
        keywords: List[str],
        datatype: Optional[str] = None,
        year: Optional[int] = None
    ) -> List[Dict]:
        """
        Sök efter dataset baserat på nyckelord
        
        Args:
            keywords: Lista med sökord (t.ex. ['PhysicalChemical', 'Kattegatt'])
            datatype: Filtrera på datatyp (t.ex. 'PhysicalChemical')
            year: Filtrera på år
            
        Returns:
            Lista med matchande dataset
        """
        datasets = self.list_datasets(format='json')
        
        matches = []
        for dataset in datasets:
            dataset_name = dataset.get('dataset_name', '').lower()
            
            # Kontrollera nyckelord
            if keywords and not any(kw.lower() in dataset_name for kw in keywords):
                continue
            
            # Filtrera på datatyp
            if datatype and datatype.lower() not in dataset_name:
                continue
            
            # Filtrera på år
            if year and str(year) not in dataset_name:
                continue
            
            matches.append(dataset)
        
        return matches
    
    def get_coastal_chemistry_data(
        self,
        area: Optional[str] = None,
        year_start: int = 2022,
        year_end: int = 2027
    ) -> pd.DataFrame:
        """
        Hämta vattenkemidata för kustvatten (för statusklassning)
        
        Args:
            area: Geografiskt område (t.ex. 'Kattegatt', 'Västerhav')
            year_start: Startår
            year_end: Slutår
            
        Returns:
            DataFrame med vattenkemidata
        """
        # Sök efter fysikalisk-kemiska dataset
        all_data = []
        
        for year in range(year_start, year_end + 1):
            datasets = self.search_datasets(
                keywords=['PhysicalChemical'],
                year=year
            )
            
            for dataset in datasets:
                dataset_id = dataset.get('dataset_name')
                
                # Filtrera på område om angivet
                if area and area.lower() not in dataset_id.lower():
                    continue
                
                try:
                    data = self.get_dataset_data(dataset_id)
                    all_data.append(data)
                except Exception as e:
                    print(f"Kunde inte hämta {dataset_id}: {e}")
        
        if all_data:
            return pd.concat(all_data, ignore_index=True)
        
        return pd.DataFrame()
```

---

## Integration med statusklassning-workflow

### Utökad workflow för kustvatten

```python
class KustvattenStatusklassning:
    """
    Statusklassning för kustvattenförekomster med SHARK-integration
    """
    
    def __init__(self):
        self.shark_client = SHARKClient()
    
    def step1_identify_coastal_waterbody(
        self,
        eu_cd: str,
        name: str,
        coords_wgs84: Tuple[float, float],  # Lat, Lon
        water_type: str = "kustvatten"
    ) -> Dict:
        """
        Steg 1: Identifiera kustvattenförekomst
        
        Args:
            eu_cd: EU_CD från VISS
            name: Vattenförekomstens namn
            coords_wgs84: (Lat, Lon) i WGS84
            water_type: Typ (kustvatten/havsvatten)
        """
        waterbody = {
            "eu_cd": eu_cd,
            "name": name,
            "type": water_type,
            "coordinates": {
                "lat": coords_wgs84[0],
                "lon": coords_wgs84[1],
                "system": "WGS84"
            },
            "data_source": "SHARK"
        }
        
        return waterbody
    
    def step2_search_shark_datasets(
        self,
        area: str,
        year_start: int = 2022,
        year_end: int = 2027
    ) -> List[Dict]:
        """
        Steg 2: Sök relevanta SHARK dataset
        
        Args:
            area: Geografiskt område
            year_start: Startår för förvaltningscykel
            year_end: Slutår
            
        Returns:
            Lista med relevanta dataset
        """
        datasets = self.shark_client.search_datasets(
            keywords=['PhysicalChemical', area],
            year_start=year_start
        )
        
        return datasets
    
    def step3_fetch_coastal_chemistry(
        self,
        area: str,
        parameters: List[str] = None
    ) -> pd.DataFrame:
        """
        Steg 3: Hämta vattenkemidata från SHARK
        
        Args:
            area: Geografiskt område
            parameters: Önskade parametrar (Tot-P, Tot-N, etc.)
            
        Returns:
            DataFrame med vattenkemidata
        """
        if parameters is None:
            parameters = ['Tot-P', 'Tot-N', 'O2', 'Salinity', 'Temperature']
        
        data = self.shark_client.get_coastal_chemistry_data(area=area)
        
        # Filtrera på parametrar om möjligt
        if 'parameter' in data.columns:
            data = data[data['parameter'].isin(parameters)]
        
        return data
    
    def analyze_coastal_status(
        self,
        chemistry_data: pd.DataFrame,
        hvmfs_limits: Dict
    ) -> Dict:
        """
        Steg 4-5: Analysera och klassificera kustvatten
        
        Args:
            chemistry_data: Vattenkemidata från SHARK
            hvmfs_limits: Gränsvärden från HVMFS 2019:25
            
        Returns:
            Dict med statusklassificering
        """
        # Implementera analys enligt HVMFS 2019:25
        # för kustvattenspecifika parametrar
        pass
```

---

## Exempel: Statusklassning av kustvattenförekomst

### Praktiskt exempel

```python
# 1. Initiera klient
from statusklassning_shark import KustvattenStatusklassning

workflow = KustvattenStatusklassning()

# 2. Identifiera kustvattenförekomst
waterbody = workflow.step1_identify_coastal_waterbody(
    eu_cd="SE573456-123456",
    name="Gullmarsfjorden utanför Lysekil",
    coords_wgs84=(58.2762, 11.4382),
    water_type="kustvatten"
)

# 3. Sök SHARK dataset
datasets = workflow.step2_search_shark_datasets(
    area="Skagerrak",
    year_start=2022,
    year_end=2024
)

print(f"Hittade {len(datasets)} relevanta dataset")

# 4. Hämta vattenkemi
chemistry = workflow.step3_fetch_coastal_chemistry(
    area="Skagerrak",
    parameters=['Tot-P', 'Tot-N', 'O2', 'Salinity']
)

print(f"Hämtade {len(chemistry)} mätningar")
print(chemistry.head())

# 5. Analysera och klassificera
# (implementeras enligt HVMFS 2019:25 för kustvatten)
```

---

## Viktiga SHARK-datatyper för statusklassning

### PhysicalChemical (vattenkemi)

**Relevanta parametrar:**
- Tot-P (totalfosfor)
- Tot-N (totalkväve)
- O2 (syrehalt)
- Salinitet
- Temperatur
- pH
- Siktdjup (Secchi)

### Phytoplankton (växtplankton)

**Relevanta för:**
- Övergödningsstatus
- Algblomningar
- Ekologisk kvalitet

### Zoobenthos (bottenfauna)

**Relevanta för:**
- Ekologisk status
- BQI-index (Benthic Quality Index)
- Artsammansättning

---

## Integration med Claude Code

### Automatisk routing: Kustvatten → SHARK

```json
{
  "automation_rules": {
    "data_source_routing": {
      "coastal_waters": "SHARK API",
      "lakes": "SLU MVM MCP",
      "streams": "SLU MVM MCP",
      "groundwater": "SGU"
    },
    "identifiers": {
      "coastal": ["kustvatten", "havsvatten", "fjord", "vik", "coastal"],
      "inland": ["sjö", "vattendrag", "å", "lake", "stream"]
    }
  }
}
```

### Prompt-exempel för Claude

```
"Statusklassa följande kustvattenförekomst:
- Namn: Gullmarsfjorden
- EU_CD: SE573456-123456
- Typ: Kustvatten

Använd SHARK API för datahämtning (INTE SLU MVM).
Hämta data för 2022-2024 från Skagerrak-området."
```

---

## Begränsningar och överväganden

### SHARK API

**Fördelar:**
✓ Omfattande marina data
✓ Nationellt standardformat
✓ REST API med JSON/text-export
✓ Gratis tillgång

**Begränsningar:**
⚠ Ingen autentisering krävs (publik data)
⚠ Vissa dataset kan vara stora (>100 MB)
⚠ Dokumentation mindre omfattande än SLU MVM
⚠ Datastruktur kan variera mellan dataset

### Rekommendationer

1. **Testa små dataset först** - förstå datastrukturen
2. **Cacha lokalt** - undvik upprepade API-anrop
3. **Validera koordinater** - SHARK använder WGS84, INTE SWEREF 99 TM
4. **Kontrollera datakvalitet** - använd resources för screening

---

## Nästa steg: MCP-server för SHARK?

### Möjlighet

Precis som din SLU MVM MCP-server skulle en **SHARK MCP-server** kunna skapas för:
- Automatiserad kustvattenklassning
- Integrerad workflow för alla vattentyper
- Konsistent gränssnitt

### Struktur (förslag)

```python
# SHARK MCP-server tools:
- search_coastal_stations()
- get_coastal_chemistry()
- get_phytoplankton_data()
- get_zoobenthos_data()
- classify_coastal_status()
```

**Fördel:** Samma workflow för både inlandsvatten (SLU MVM) och kustvatten (SHARK)

---

## Resurser

### API-dokumentation

- **SHARK API:** https://shark.smhi.se/api/docs/
- **SHARKdata:** https://sharkdata.smhi.se/documentation/
- **SHARKweb:** http://shark.smhi.se/

### Data och verktyg

- **SHARK4R:** R-paket för SHARK-data  
  https://rdrr.io/github/sharksmhi/SHARK4R/
  
- **Biodiversity data:** SHARK integration  
  https://biodiversitydata.se/

### Kontakt

- **SMHI oceanografi:** shark@smhi.se
- **Teknisk support:** sharkdata@smhi.se

---

**Skapad:** 2025-12-14  
**Version:** 1.0  
**Författare:** Länsstyrelsen Västra Götaland / Claude AI

**OBS:** Detta är en teknisk guide. För juridiska tolkningar av kustvattenklassificering, konsultera HVMFS 2019:25 och vattenmyndigheternas riktlinjer.
