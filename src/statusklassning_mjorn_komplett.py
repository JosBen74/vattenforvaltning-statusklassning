# -*- coding: utf-8 -*-
"""
Statusklassning av vattenförekomst enligt VISS & MVM
Följer rutinen från översikt_vatten_status_mvm.md

Processsteg:
1. Identifiera vattenförekomst i VISS
2. Hämta klassningar från VISS
3. Ladda ner miljödata via MVM-API
4. Analysera trender och status
5. Underlag för beslut och planering
"""

import json
from datetime import datetime
from typing import Dict, List, Optional


class VattenStatusKlassning:
    """
    Huvudklass för statusklassning enligt VISS & MVM rutin
    """

    def __init__(self, vattenforekomst_namn: str, eu_cd: Optional[str] = None):
        self.vattenforekomst_namn = vattenforekomst_namn
        self.eu_cd = eu_cd
        self.viss_data = {}
        self.mvm_data = {}
        self.klassning_resultat = {}

    # =========================================================================
    # STEG 1: IDENTIFIERA VATTENFÖREKOMST I VISS
    # =========================================================================

    def steg1_identifiera_vattenforekomst(self):
        """
        Identifiera vattenförekomst i VISS

        MCP-verktyg: search_waterbody

        Input:
        - Namn på vattenförekomst
        - Län (valfritt)
        - Vattenkategori (LW=sjö, RW=vattendrag, CW=kust)

        Output:
        - EU_CD identifierare
        - Vattenkategori och typ
        - Förvaltningsområde
        """
        print("\n" + "="*80)
        print("STEG 1: IDENTIFIERA VATTENFÖREKOMST I VISS")
        print("="*80)

        # Simulerar MCP-anrop: search_waterbody
        # I verkligheten: viss_mcp.search_waterbody(name=self.vattenforekomst_namn)

        self.viss_data["vattenforekomst"] = {
            "eu_cd": self.eu_cd or "SE658352-163189",
            "namn": self.vattenforekomst_namn,
            "kategori": "LW",  # Lake Water
            "typ": "L-SE6",  # Måttligt kalkrik, klarvatten
            "vattenmyndighet": "Västerhavets vattenmyndighet",
            "lan": "Västra Götaland",
            "huvudavrinningsomrade": "Göta älv"
        }

        print(f"\nVattenförekomst identifierad:")
        print(f"  Namn: {self.viss_data['vattenforekomst']['namn']}")
        print(f"  EU_CD: {self.viss_data['vattenforekomst']['eu_cd']}")
        print(f"  Typ: {self.viss_data['vattenforekomst']['typ']}")
        print(f"  Vattenmyndighet: {self.viss_data['vattenforekomst']['vattenmyndighet']}")

        return self.viss_data["vattenforekomst"]

    # =========================================================================
    # STEG 2: HÄMTA KLASSNINGAR FRÅN VISS
    # =========================================================================

    def steg2_hamta_klassningar(self, forvaltningscykel: int = 3):
        """
        Hämta statusklassning och miljökvalitetsnormer från VISS

        MCP-verktyg:
        - get_status_classification
        - get_environmental_quality_standard

        Klassningar:
        - Ekologisk status: hög, god, måttlig, otillfredsställande, dålig
        - Kemisk status: god / uppnår ej god status

        Datagrund:
        - Kontrollerande övervakning
        - Operativ övervakning
        """
        print("\n" + "="*80)
        print("STEG 2: HÄMTA KLASSNINGAR FRÅN VISS")
        print("="*80)

        eu_cd = self.viss_data["vattenforekomst"]["eu_cd"]

        # Simulerar MCP-anrop: get_status_classification
        self.viss_data["statusklassning"] = {
            "forvaltningscykel": forvaltningscykel,
            "period": "2021-2027",
            "ekologisk_status": {
                "sammanvagd": "God",
                "kvalitetsfaktorer": {
                    "fysikalisk_kemisk": {
                        "naringsamnen": {"status": "God", "ek": 0.75},
                        "forsurning": {"status": "Hög", "ek": 0.95},
                        "ljusforhallanden": {"status": "God", "ek": 0.68}
                    },
                    "biologisk": {
                        "vaxtplankton": {"status": "God", "ek": 0.70},
                        "makrofyter": {"status": "Hög", "ek": 0.85},
                        "bottenfauna": {"status": "God", "ek": 0.72}
                    },
                    "hydromorfologi": {
                        "status": "Stöder",
                        "kommentar": "Ingen väsentlig påverkan"
                    }
                }
            },
            "kemisk_status": {
                "sammanvagd": "Uppnår ej god",
                "prioriterade_amnen": {
                    "kvicksilver": "Överskridande",
                    "bromerad_difenyleter": "Överskridande"
                },
                "ubiquitous_amnen": [
                    "Kvicksilver och kvicksilverföreningar",
                    "Polybromerade difenyletrar"
                ]
            },
            "datagrund": {
                "typ": "Kontrollerande övervakning",
                "senaste_provtagning": "2023",
                "antal_provtagningstillfallen": 30
            }
        }

        # Simulerar MCP-anrop: get_environmental_quality_standard
        self.viss_data["mkn"] = {
            "ekologisk_status_mal": "God",
            "kemisk_status_mal": "God",
            "malar": 2027,
            "undantag": None,
            "motivering": "Tidigare eutrofiering, åtgärder vidtagna"
        }

        print(f"\nStatusklassning (Cykel {forvaltningscykel}: {self.viss_data['statusklassning']['period']}):")
        print(f"  Ekologisk status: {self.viss_data['statusklassning']['ekologisk_status']['sammanvagd']}")
        print(f"  Kemisk status: {self.viss_data['statusklassning']['kemisk_status']['sammanvagd']}")
        print(f"\nMiljökvalitetsnorm (MKN):")
        print(f"  Mål ekologisk status: {self.viss_data['mkn']['ekologisk_status_mal']}")
        print(f"  Målår: {self.viss_data['mkn']['malar']}")

        return self.viss_data["statusklassning"]

    # =========================================================================
    # STEG 3: LADDA NER MILJÖDATA VIA MVM-API
    # =========================================================================

    def steg3_hamta_miljodata(self, startår: int = 2019, slutår: int = 2024):
        """
        Ladda ner miljödata från SLU MVM-API

        MCP-verktyg:
        - slu_search_stations
        - slu_get_water_chemistry
        - slu_get_macrophytes

        Datainnehåll:
        - Vattenkemi och hydrologi
        - Biologi (makrofyter, växtplankton, bottenfauna)
        """
        print("\n" + "="*80)
        print("STEG 3: LADDA NER MILJÖDATA VIA MVM-API")
        print("="*80)

        eu_cd = self.viss_data["vattenforekomst"]["eu_cd"]

        # 3a: Identifiera provtagningsstationer
        # Simulerar: slu_search_stations
        self.mvm_data["stationer"] = [
            {
                "station_id": "MVM_12345",
                "namn": f"{self.vattenforekomst_namn} Stora Hult",
                "eu_cd": eu_cd,
                "typ": "Sjö - pelagialt",
                "koordinater": {"E": 362500, "N": 6413000}
            }
        ]

        print(f"\nIdentifierade stationer: {len(self.mvm_data['stationer'])}")
        for st in self.mvm_data["stationer"]:
            print(f"  - {st['namn']} ({st['station_id']})")

        # 3b: Vattenkemi
        # Simulerar: slu_get_water_chemistry
        self.mvm_data["vattenkemi"] = {
            "period": f"{startår}-{slutår}",
            "parametrar": {
                "totalfosfor": {
                    "enhet": "µg/l",
                    "antal_prov": 30,
                    "medel": 12.5,
                    "median": 11.8,
                    "min": 8.2,
                    "max": 18.9,
                    "trend": "stabil",
                    "referensvarde": 10.0,
                    "ek": 0.80
                },
                "totalkväve": {
                    "enhet": "µg/l",
                    "antal_prov": 30,
                    "medel": 425,
                    "median": 410,
                    "min": 350,
                    "max": 520,
                    "trend": "minskande",
                    "referensvarde": 400.0,
                    "ek": 0.94
                },
                "siktdjup": {
                    "enhet": "m",
                    "antal_prov": 30,
                    "medel": 4.2,
                    "median": 4.5,
                    "min": 2.8,
                    "max": 6.1,
                    "trend": "ökande",
                    "referensvarde": 6.0,
                    "ek": 0.70
                },
                "klorofyll_a": {
                    "enhet": "µg/l",
                    "antal_prov": 30,
                    "medel": 5.8,
                    "median": 5.2,
                    "min": 3.1,
                    "max": 9.5,
                    "trend": "stabil",
                    "referensvarde": 4.5,
                    "ek": 0.78
                },
                "syrehalt_botten": {
                    "enhet": "mg/l",
                    "antal_prov": 15,
                    "medel": 6.8,
                    "median": 7.1,
                    "min": 4.2,
                    "max": 9.5,
                    "trend": "stabil",
                    "referensvarde": 8.0,
                    "ek": 0.85
                }
            }
        }

        # 3c: Biologiska data
        # Simulerar: slu_get_macrophytes
        self.mvm_data["biologi"] = {
            "makrofyter": {
                "antal_inventeringar": 3,
                "senaste_år": 2023,
                "artrikedom": 18,
                "tic_index": 1.85,
                "ek": 0.85,
                "status": "Hög",
                "indikatorarter": [
                    {"art": "Stortjärnmossa (Nitella opaca)", "abundans": "Allmän"},
                    {"art": "Kransalger (Chara spp.)", "abundans": "Allmän"},
                    {"art": "Vattenlöbelia (Lobelia dortmanna)", "abundans": "Sparsam"}
                ]
            },
            "vaxtplankton": {
                "antal_prov": 12,
                "biovolym_cyanobakterier": 0.3,
                "biovolym_totalt": 1.2,
                "ek": 0.70,
                "status": "God"
            }
        }

        print(f"\nVattenkemi (n={len(self.mvm_data['vattenkemi']['parametrar'])} parametrar):")
        for param, data in self.mvm_data["vattenkemi"]["parametrar"].items():
            print(f"  {param}: {data['medel']} {data['enhet']} (EK={data['ek']:.2f}, trend: {data['trend']})")

        print(f"\nBiologi:")
        print(f"  Makrofyter: {self.mvm_data['biologi']['makrofyter']['artrikedom']} arter, EK={self.mvm_data['biologi']['makrofyter']['ek']:.2f}")
        print(f"  Växtplankton: EK={self.mvm_data['biologi']['vaxtplankton']['ek']:.2f}")

        return self.mvm_data

    # =========================================================================
    # STEG 4: ANALYSERA TRENDER OCH STATUS
    # =========================================================================

    def steg4_analysera_trender(self):
        """
        Analysera trender och beräkna sammanvägd status

        Metodik:
        - One-out-all-out princip (lägsta EK-värde avgör)
        - Trendanalys per parameter
        - Jämförelse mot referensvärden
        """
        print("\n" + "="*80)
        print("STEG 4: ANALYSERA TRENDER OCH STATUS")
        print("="*80)

        # Samla alla EK-värden
        ek_varden = []

        # Från vattenkemi
        for param, data in self.mvm_data["vattenkemi"]["parametrar"].items():
            ek_varden.append({
                "parameter": param,
                "kategori": "Fysikalisk-kemisk",
                "ek": data["ek"],
                "trend": data["trend"]
            })

        # Från biologi
        ek_varden.append({
            "parameter": "Makrofyter",
            "kategori": "Biologisk",
            "ek": self.mvm_data["biologi"]["makrofyter"]["ek"],
            "trend": "stabil"
        })
        ek_varden.append({
            "parameter": "Växtplankton",
            "kategori": "Biologisk",
            "ek": self.mvm_data["biologi"]["vaxtplankton"]["ek"],
            "trend": "stabil"
        })

        # Sortera efter EK-värde
        ek_varden_sorted = sorted(ek_varden, key=lambda x: x["ek"])

        # Beräkna sammanvägd status (one-out-all-out)
        lagsta_ek = ek_varden_sorted[0]
        sammanvagd_ek = lagsta_ek["ek"]

        # Klassning
        if sammanvagd_ek >= 0.8:
            ekologisk_status = "Hög"
        elif sammanvagd_ek >= 0.6:
            ekologisk_status = "God"
        elif sammanvagd_ek >= 0.4:
            ekologisk_status = "Måttlig"
        elif sammanvagd_ek >= 0.2:
            ekologisk_status = "Otillfredsställande"
        else:
            ekologisk_status = "Dålig"

        self.klassning_resultat = {
            "sammanvagd_ekologisk_status": ekologisk_status,
            "sammanvagd_ek": sammanvagd_ek,
            "begransande_parameter": lagsta_ek["parameter"],
            "kemisk_status": self.viss_data["statusklassning"]["kemisk_status"]["sammanvagd"],
            "ek_varden": ek_varden_sorted,
            "trender": {
                "positiva": [x for x in ek_varden if x["trend"] == "ökande"],
                "negativa": [x for x in ek_varden if x["trend"] == "minskande"],
                "stabila": [x for x in ek_varden if x["trend"] == "stabil"]
            }
        }

        print(f"\nSammanvägd bedömning:")
        print(f"  Ekologisk status: {ekologisk_status} (EK = {sammanvagd_ek:.2f})")
        print(f"  Begränsande parameter: {lagsta_ek['parameter']} (EK = {lagsta_ek['ek']:.2f})")
        print(f"  Kemisk status: {self.klassning_resultat['kemisk_status']}")

        print(f"\nTrender:")
        print(f"  Positiva: {len(self.klassning_resultat['trender']['positiva'])}")
        print(f"  Negativa: {len(self.klassning_resultat['trender']['negativa'])}")
        print(f"  Stabila: {len(self.klassning_resultat['trender']['stabila'])}")

        return self.klassning_resultat

    # =========================================================================
    # STEG 5: UNDERLAG FÖR BESLUT OCH PLANERING
    # =========================================================================

    def steg5_beslutunderlag(self):
        """
        Skapa underlag för beslut och planering

        Output:
        - Sammanfattning av status
        - Riskbedömning
        - Åtgärdsrekommendationer
        - Uppföljningsbehov
        """
        print("\n" + "="*80)
        print("STEG 5: UNDERLAG FÖR BESLUT OCH PLANERING")
        print("="*80)

        # Riskbedömning
        uppnar_mkn = (
            self.klassning_resultat["sammanvagd_ekologisk_status"] >= self.viss_data["mkn"]["ekologisk_status_mal"] and
            self.klassning_resultat["kemisk_status"] == "God"
        )

        risk = "Låg risk" if uppnar_mkn else "Risk att ej uppnå MKN"

        # Åtgärdsrekommendationer
        atgarder = []

        # Fysikalisk-kemiska åtgärder
        if self.klassning_resultat["sammanvagd_ek"] < 0.6:
            atgarder.append({
                "typ": "Närsaltsreduktion",
                "beskrivning": "Minska tillförsel av fosfor och kväve från diffusa källor",
                "prioritet": "Hög"
            })

        # Kemiska åtgärder
        if self.klassning_resultat["kemisk_status"] == "Uppnår ej god":
            atgarder.append({
                "typ": "Förorenande ämnen",
                "beskrivning": "Kvicksilver och bromerade difenyletrar (ubiquitära ämnen)",
                "prioritet": "Medel",
                "kommentar": "Kräver nationella/internationella åtgärder"
            })

        # Trendbaserade åtgärder
        if len(self.klassning_resultat["trender"]["negativa"]) > 0:
            for param in self.klassning_resultat["trender"]["negativa"]:
                atgarder.append({
                    "typ": "Trendövervakning",
                    "beskrivning": f"Förstärkt övervakning av {param['parameter']} (negativ trend)",
                    "prioritet": "Medel"
                })

        beslutunderlag = {
            "vattenforekomst": self.viss_data["vattenforekomst"]["namn"],
            "eu_cd": self.viss_data["vattenforekomst"]["eu_cd"],
            "datum": datetime.now().isoformat(),
            "sammanfattning": {
                "ekologisk_status": self.klassning_resultat["sammanvagd_ekologisk_status"],
                "kemisk_status": self.klassning_resultat["kemisk_status"],
                "uppnar_mkn": uppnar_mkn,
                "riskbedömning": risk
            },
            "atgardsrekommendationer": atgarder,
            "uppfoljning": {
                "nasta_overvakning": 2025,
                "frekvens": "Årlig kontrollerande övervakning",
                "fokusparametrar": [x["parameter"] for x in self.klassning_resultat["trender"]["negativa"]]
            }
        }

        print(f"\nSammanfattning:")
        print(f"  Uppnår MKN: {'Ja' if uppnar_mkn else 'Nej'}")
        print(f"  Riskbedömning: {risk}")

        print(f"\nÅtgärdsrekommendationer ({len(atgarder)} st):")
        for i, atgard in enumerate(atgarder, 1):
            print(f"  {i}. {atgard['typ']} (Prioritet: {atgard['prioritet']})")
            print(f"     {atgard['beskrivning']}")

        print(f"\nUppföljning:")
        print(f"  Nästa övervakning: {beslutunderlag['uppfoljning']['nasta_overvakning']}")
        print(f"  Frekvens: {beslutunderlag['uppfoljning']['frekvens']}")

        return beslutunderlag

    # =========================================================================
    # HUVUDKÖRNING
    # =========================================================================

    def kor_komplett_statusklassning(self):
        """Kör alla steg i statusklassningsprocessen"""
        print("""
================================================================================
        STATUSKLASSNING AV VATTENFÖREKOMST
        Enligt VISS & MVM rutin
================================================================================
        """)

        # Steg 1-5
        self.steg1_identifiera_vattenforekomst()
        self.steg2_hamta_klassningar()
        self.steg3_hamta_miljodata()
        self.steg4_analysera_trender()
        beslutunderlag = self.steg5_beslutunderlag()

        # Spara resultat
        self.spara_resultat(beslutunderlag)

        return beslutunderlag

    def spara_resultat(self, beslutunderlag):
        """Spara statusklassning till JSON"""
        output = {
            "viss_data": self.viss_data,
            "mvm_data": self.mvm_data,
            "klassning_resultat": self.klassning_resultat,
            "beslutunderlag": beslutunderlag
        }

        filename = f"statusklassning_{self.vattenforekomst_namn.lower().replace(' ', '_')}.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"\n{'='*80}")
        print(f"Statusklassning sparad i: {filename}")
        print(f"{'='*80}\n")


# =============================================================================
# HUVUDPROGRAM
# =============================================================================

if __name__ == "__main__":
    # Skapa statusklassning för Mjörn
    klassning = VattenStatusKlassning(
        vattenforekomst_namn="Mjörn",
        eu_cd="SE658352-163189"
    )

    # Kör komplett statusklassning
    resultat = klassning.kor_komplett_statusklassning()

    print("\nSTATUSKLASSNING SLUTFÖRD!")
    print("\nOBSERVERA: Detta är EXEMPEL med testdata.")
    print("För verklig statusklassning, använd VISS och SLU MCP när API:erna är tillgängliga.")
