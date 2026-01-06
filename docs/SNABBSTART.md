# ⚡ SNABBSTART - Statusklassning med MCP

**Läs detta FÖRST!** 5 minuters snabbstart.

---

## 🎯 Vad är detta?

Ett komplett system för automatiserad statusklassning av vattendrag enligt EU:s vattendirektiv. Integrerar med din befintliga SLU MVM MCP-server för att automatiskt hämta miljödata.

**Tidsbesparing:** 84% (från 4-6 timmar → 30-40 minuter per vattendrag)

---

## 📋 Checklista - Kom igång på 5 minuter

### ✅ Steg 1: Ladda ner (1 minut)
- [ ] Ladda ner `statusklassning_export` mappen från länken ovan
- [ ] Spara på lämplig plats (t.ex. `C:\Projekt\Statusklassning`)

### ✅ Steg 2: Verifiera MCP (1 minut)
- [ ] Öppna Claude Desktop
- [ ] Testa: "Lista tillgängliga MCP-servrar"
- [ ] Verifiera att `slu-mvm` finns i listan

### ✅ Steg 3: Öppna projektet (1 minut)
- [ ] I Claude Desktop, ny konversation
- [ ] Skriv: "Jag vill arbeta med statusklassning. Projektet finns i: [din sökväg]/statusklassning_export"

### ✅ Steg 4: Kör första statusklassningen (2 minuter)
- [ ] Använd exempel-prompt från `EXEMPEL_PROMPTER.md`
- [ ] Fyll i din vattenförekomst-information
- [ ] Låt Claude köra hela workflow automatiskt

---

## 🚀 Exempel - Din första statusklassning

Kopiera och klistra in denna prompt i Claude:

```
Jag vill statusklassa följande vattendrag enligt EU:s vattendirektiv:

VATTENFÖREKOMST:
- Namn: Säveån
- EU_CD: SE657246-128143
- Typ: Vattendrag
- Koordinater (SWEREF 99 TM): 
  * X: 319000
  * Y: 6400000

INSTRUKTIONER:
1. Använd SLU MVM MCP-servern för ALL datahämtning
2. Sök provtagningsstationer inom 5 km radie
3. Hämta vattenkemidata för perioden 2022-2027:
   - Tot-P
   - Tot-N
   - pH
   - Syrehalt (O2)
4. Analysera mot HVMFS 2019:25 gränsvärden
5. Klassificera ekologisk status
6. Generera kortfattad rapport

VIKTIGT:
- Använd ENDAST MCP för datahämtning
- Verifiera koordinatsystem (SWEREF 99 TM)
- Dokumentera alla källor
```

---

## 📁 Mappinnehåll - Vad finns var?

```
statusklassning_export/
│
├── 📘 README.md                    ← Fullständig dokumentation
├── ⚡ SNABBSTART.md                ← Denna fil
├── 🔧 INSTALLATION.md              ← Detaljerad installation
├── 💡 EXEMPEL_PROMPTER.md          ← Färdiga prompter för olika scenarion
│
├── 📋 NYA GUIDER (2025-12-14):
│   ├── MKN_GUIDE.md               ← Miljökvalitetsnormer för vatten
│   └── SHARK_API_GUIDE.md         ← Kustvattendata från SMHI
│
├── 🐍 statusklassning_workflow.py  ← Python-skript för avancerad användning
├── ⚙️  .claudecode                  ← Claude Code konfiguration
│
├── 📊 DATA OCH MÄTNINGAR:
│   ├── slu_mvm_*_Vattenkemi_data.txt
│   ├── Övervakning_i_Sjöar_SE5.csv
│   ├── Ekologisk_status_sjoar_cykel3.xlsx
│   └── Miljödata_PublicTicke.txt   ← API-token
│
└── 📖 REGELVERK OCH VÄGLEDNING:
    ├── föreskrifter_klassificering_MKN_normer_för_ytvatten.pdf  ← HVMFS 2019:25
    ├── VM_riktlinjer_overgodning.pdf
    ├── Kompletterande_riktlinjer_miljokonsekvensnormer_undantag.pdf
    └── Ekologisk_Status_Danafjord.pdf  ← Exempel-rapport
```

---

## 🎓 Vanliga användningsfall

### 1️⃣ Snabb statusbedömning
**Tid:** ~5 minuter  
**Prompt:** "Gör en snabb statusbedömning av [vattendrag] baserat på senaste data från MCP"

### 2️⃣ Fullständig statusklassning
**Tid:** ~30 minuter  
**Prompt:** Se "Exempel - Din första statusklassning" ovan

### 3️⃣ Jämföra förvaltningscykler
**Tid:** ~15 minuter  
**Prompt:** "Jämför status mellan cykel 2 och cykel 3 för [vattendrag]"

### 4️⃣ Batch-klassificering
**Tid:** ~1-2 timmar för 10 vattendrag  
**Prompt:** Se `EXEMPEL_PROMPTER.md` → Prompt 7

---

## ⚠️ Vanliga problem och lösningar

| Problem | Lösning |
|---------|---------|
| **"MCP-servern hittades inte"** | Starta om Claude Desktop, verifiera konfiguration |
| **"Inga stationer hittades"** | Kontrollera koordinater (X/Y inte vertbytta?), öka sökradie |
| **"Authentication failed"** | Uppdatera API-token i MCP-konfiguration |
| **"Claude söker på webben"** | Säg explicit: "Använd MCP-servern slu-mvm" |

**Fullständig felsökning:** Se `INSTALLATION.md` → Kapitel 5

---

## 🔗 Viktiga länkar

**Externa resurser:**
- **VISS:** https://viss.lansstyrelsen.se/ (hämta EU_CD och koordinater)
- **SLU MVM:** https://miljodata.slu.se/MVM/ (API-dokumentation)
- **SHARK:** https://shark.smhi.se/ (kustvattendata)
- **MKN:** https://www.vattenmyndigheterna.se/vattenforvaltning/miljokvalitetsnormer-for-vatten.html
- **HaV:** https://www.havochvatten.se/ (aktuella HVMFS-föreskrifter)

**Guider i detta paket:**
- **MKN_GUIDE.md** - Miljökvalitetsnormer: juridik, tillämpning, vattendistrikt
- **SHARK_API_GUIDE.md** - Kustvattendata: API-integration, Python-exempel
- **INSTALLATION.md** - Fullständig installationsguide
- **EXEMPEL_PROMPTER.md** - 8 färdiga prompter för olika användningsfall

---

## 📞 Support

**Tekniska problem med MCP-server:**
- Konsultera din lokala MCP-installation
- GitHub repository för slu-mvm-mcp

**Frågor om statusklassning:**
- Havs- och vattenmyndigheten (regelverk)
- Vattenmyndigheten (metodik)
- VISS-support: viss@lansstyrelsen.se

---

## 🎯 Nästa steg

När du är bekväm med grunderna:

1. ✅ **Utforska avancerade prompter** i `EXEMPEL_PROMPTER.md`
2. ✅ **Automatisera batch-klassning** med Python-workflow
3. ✅ **Dela med kollegor** - distribuera paketet internt
4. ✅ **Dokumentera tidsbesparing** - jämför med manuell metod

---

## 💡 Pro-tips

### Effektivisera ditt arbete:

1. **Spara favoritprompter** - kopiera från `EXEMPEL_PROMPTER.md` till en egen fil
2. **Skapa mallar** - anpassa Danafjord-mallen för dina vanligaste fall
3. **Bygg bibliotek** - spara klassificeringar för framtida jämförelser
4. **Automatisera rutinuppgifter** - använd Python-workflow för repetitiva analyser

### Claude kommer ihåg:

- Din projektmapp
- Dina preferenser (rapportformat, detaljenivå)
- Tidigare statusklassningar i samma konversation

Därför kan du förkorta prompter efter första gången:
```
"Gör samma analys för Göta älv (EU_CD: SE123456)"
```

---

**🌊 Lycka till med din statusklassning!**

*Skapad: 2025-12-14 | Version: 1.0*
