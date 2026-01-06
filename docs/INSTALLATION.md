# Installation och MCP-integration - Steg för steg

**Skapad:** 2025-12-14  
**För:** Statusklassning vattendrag med SLU MVM MCP-server  
**Version:** 1.0

---

## Innehållsförteckning

1. [Ladda ner och installera](#1-ladda-ner-och-installera)
2. [Konfigurera MCP-server](#2-konfigurera-mcp-server)
3. [Verifiera integration](#3-verifiera-integration)
4. [Köra statusklassning](#4-köra-statusklassning)
5. [Felsökning](#5-felsökning)

---

## 1. Ladda ner och installera

### 1.1 Ladda ner från Claude.ai

Du har nu tillgång till mappen `statusklassning_export` via nedladdningslänken ovan.

**Ladda ner mappen:**
1. Klicka på nedladdningslänken för `statusklassning_export`
2. Spara mappen på din lokala dator (t.ex. `C:\Projekt\Statusklassning` eller `~/Projekt/Statusklassning`)

### 1.2 Mappstruktur efter nedladdning

```
statusklassning_export/
├── .claudecode                                    # Claude Code konfiguration
├── README.md                                       # Huvuddokumentation
├── INSTALLATION.md                                 # Denna fil
├── statusklassning_workflow.py                     # Python workflow-skript
├── Ekologisk_Status_Danafjord.pdf                 # Exempel rapport
├── Ekologisk_status_sjoar_cykel3.xlsx             # Cykel 3 data
├── Kompletterande_riktlinjer_miljokonsekvensnormer_undantag.pdf
├── Miljödata_PublicTicke.txt                      # API-token
├── VM_riktlinjer_overgodning.pdf
├── föreskrifter_klassificering_MKN_normer_för_ytvatten.pdf
├── slu_mvm_251201_152734193_Matvarden_Makrofyter_data.txt
├── slu_mvm_251201_152734193_Matvarden_Vattenkemi_data.txt
└── Övervakning_i_Sjöar_SE5.csv
```

---

## 2. Konfigurera MCP-server

### 2.1 Förutsättningar

✓ Du har redan installerat SLU MVM MCP-servern (enligt tidigare instruktioner)  
✓ MCP-servern är testad och fungerar  
✓ Python 3.10+ är installerat

### 2.2 Koppla statusklassning-projektet till MCP

#### Alternativ A: Claude Desktop (rekommenderat)

1. **Öppna Claude Desktop-konfigurationen:**
   ```
   Windows: %APPDATA%\Claude\claude_desktop_config.json
   Mac: ~/Library/Application Support/Claude/claude_desktop_config.json
   Linux: ~/.config/Claude/claude_desktop_config.json
   ```

2. **Verifiera att SLU MVM MCP-servern finns i konfigurationen:**
   ```json
   {
     "mcpServers": {
       "slu-mvm": {
         "command": "uv",
         "args": [
           "--directory",
           "C:\\Projekt\\slu-mvm-mcp",
           "run",
           "slu-mvm-mcp"
         ],
         "env": {
           "SLU_MVM_TOKEN": "din-api-token-här"
         }
       }
     }
   }
   ```

3. **Starta om Claude Desktop**

4. **Öppna statusklassning-mappen:**
   - I Claude Desktop, skapa ny konversation
   - Referera till den lokala mappen:
     ```
     "Jag vill arbeta med statusklassning. Projektet finns i: 
     C:\Projekt\Statusklassning\statusklassning_export"
     ```

#### Alternativ B: Claude Code (terminal)

1. **Navigera till projektmappen:**
   ```bash
   cd /sökväg/till/statusklassning_export
   ```

2. **Starta Claude Code med MCP-server:**
   ```bash
   claude-code --mcp-server slu-mvm
   ```

3. **Eller använd konfigurationsfilen:**
   ```bash
   claude-code --config .claudecode
   ```

### 2.3 Verifiera MCP-konfiguration

I Claude Desktop eller Claude Code, testa MCP-servern:

```
"Använd SLU MVM MCP-servern för att söka efter provtagningsstationer 
inom 5 km från koordinater 319000, 6400000 (SWEREF 99 TM)"
```

**Förväntat resultat:**
- Claude anropar MCP-servern automatiskt
- Returnerar lista med stationer
- Visar både JSON och läsbar beskrivning

---

## 3. Verifiera integration

### 3.1 Testa grundläggande funktionalitet

**Test 1: Sök stationer**
```
"Använd MCP för att hitta vattenkemistationer nära Göteborg"
```

**Test 2: Hämta vattenkemi**
```
"Hämta Tot-P och Tot-N data för station XYZ för perioden 2022-2024"
```

**Test 3: Analysera data**
```
"Analysera vattenkemidata från stationen och jämför mot HVMFS 2019:25 gränsvärden"
```

### 3.2 Verifiera automatisk MCP-användning

Claude ska **automatiskt** använda MCP-servern när du:
- Nämner provtagningsstationer
- Frågar om vattenkvalitetsdata
- Refererar till koordinater
- Begär tidsseriedata från SLU

**Test:**
```
"Jag behöver statusklassa vattendraget Säveån. 
Kan du hjälpa mig att hämta relevant data?"
```

**Claude ska:**
1. Fråga om EU_CD och koordinater
2. Automatiskt söka stationer via MCP
3. Hämta vattenkemi via MCP
4. Analysera mot HVMFS 2019:25
5. Föreslå statusklassificering

---

## 4. Köra statusklassning

### 4.1 Komplett workflow i Claude

**Steg 1: Initiera statusklassning**
```
"Jag vill statusklassa ett vattendrag. Projektet finns i: 
[din sökväg]/statusklassning_export

Vattenförekomst: [namn]
EU_CD: [kod från VISS]
Koordinater (SWEREF 99 TM): X=[värde], Y=[värde]"
```

**Steg 2: Claude kör automatiskt:**
1. ✓ Söker provtagningsstationer (MCP)
2. ✓ Hämtar vattenkemidata (MCP)
3. ✓ Analyserar mätvärden
4. ✓ Jämför mot HVMFS 2019:25 gränsvärden
5. ✓ Klassificerar ekologisk status
6. ✓ Genererar rapport

**Steg 3: Granska och exportera**
```
"Skapa en slutrapport i PDF-format enligt Danafjord-mallen"
```

### 4.2 Använd Python-workflow (avancerat)

```bash
# Öppna projektet i Claude Code
cd statusklassning_export

# Be Claude köra workflow
"Kör statusklassning_workflow.py för vattenförekomst X"
```

Claude kommer att:
- Läsa Python-skriptet
- Identifiera MCP-anrop
- Exekvera workflow steg-för-steg
- Exportera resultat

---

## 5. Felsökning

### Problem 1: MCP-servern hittas inte

**Symptom:**
```
"Jag kan inte använda MCP-servern slu-mvm"
```

**Lösning:**
1. Verifiera att MCP-servern är i `claude_desktop_config.json`
2. Kontrollera att sökvägen till MCP-servern är korrekt
3. Starta om Claude Desktop
4. Testa med: `"Lista tillgängliga MCP-servrar"`

### Problem 2: API-token fungerar inte

**Symptom:**
```
"Authentication failed" eller "Invalid token"
```

**Lösning:**
1. Kontrollera `Miljödata_PublicTicke.txt` för korrekt token
2. Uppdatera `SLU_MVM_TOKEN` i MCP-konfigurationen
3. Begär ny token från SLU MVM: https://miljodata.slu.se/mvm/

### Problem 3: Koordinatsystem-fel

**Symptom:**
```
"Inga stationer hittades" eller "Invalid coordinates"
```

**Lösning:**
1. Verifiera att koordinater är i SWEREF 99 TM (EPSG:3006)
2. Konvertera från WGS84 om nödvändigt
3. Kontrollera att X och Y inte är vertbytta

### Problem 4: Data saknas för viss period

**Symptom:**
```
"Ingen data tillgänglig för perioden 2022-2024"
```

**Lösning:**
1. Utöka sökradie (standard: 5 km)
2. Sök stationer med längre tidsserie
3. Kontakta SLU MVM för dataverifiering

### Problem 5: Claude använder inte MCP automatiskt

**Symptom:**
Claude söker på webben istället för att använda MCP

**Lösning:**
1. Var explicit: "Använd MCP-servern slu-mvm för att..."
2. Kontrollera `.claudecode` konfiguration
3. Verifiera `"mcp_priority": true` i workflow

---

## Kontakt och support

### SLU MVM MCP-server
- **GitHub:** [din repo URL]
- **Support:** josef@lansstyrelsen.se

### Statusklassning
- **Dokumentation:** README.md i denna mapp
- **HVMFS frågor:** Havs- och vattenmyndigheten
- **VISS support:** viss@lansstyrelsen.se

### Claude/MCP
- **MCP dokumentation:** https://modelcontextprotocol.io/
- **Claude Desktop:** https://claude.ai/

---

## Nästa steg

När installationen är klar:

1. ✅ Verifiera att alla dokument finns lokalt
2. ✅ Testa MCP-integration
3. ✅ Kör första statusklassningen
4. ✅ Jämför med manuell metod (tidsbesparing?)
5. ✅ Dokumentera erfarenheter för kollegor

**Lycka till med statusklassningen! 🌊**

---

**Version:** 1.0  
**Uppdaterad:** 2025-12-14  
**Författare:** Länsstyrelsen Västra Götaland / Claude AI
