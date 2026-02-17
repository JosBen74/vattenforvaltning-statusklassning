# -*- coding: utf-8 -*-
"""
Abstrakt basklass för statusklassning av vattenförekomster.

Implementerar den gemensamma 5-stegsprocessen enligt EU:s vattendirektiv:
1. Identifiera vattenförekomst i VISS
2. Hämta klassning och MKN från VISS
3. Hämta miljödata (abstrakt — skiljer sig per vattentyp)
4. Analysera med one-out-all-out
5. Skapa beslutunderlag

VISS API returnerar:
- waters: [{Name, SwedishName, EU_CD, MS_CD, WaterKind, RBD, ...}]
- waterclassificationmotivations: [{EU_CD, Name, Motivations: [{
    Parameter, ParameterSwedishName, ClassificationSwedishName,
    ClassificationConfidence: {EcologicalQuote, ConfidenceIndicator, ...}
  }]}]
- mkn: [{EU_CD, Name, MKNSections: [{ParameterSwedishName, ClassificationSwedishName, ...}]}]
"""

import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from viss_client import VISSClient

logger = logging.getLogger(__name__)

STATUS_RANG = {"Hög": 5, "God": 4, "Måttlig": 3, "Otillfredsställande": 2, "Dålig": 1}


def ek_till_status(ek: float) -> str:
    """Konvertera EK-värde till statusklass."""
    if ek >= 0.8:
        return "Hög"
    elif ek >= 0.6:
        return "God"
    elif ek >= 0.4:
        return "Måttlig"
    elif ek >= 0.2:
        return "Otillfredsställande"
    return "Dålig"


class BaseStatusKlassning(ABC):
    """
    Abstrakt basklass. Subklasser implementerar:
    - steg3_hamta_miljodata()
    - get_kvalitetsfaktorer_for_vattentyp()
    """

    VATTENKATEGORI: str = ""

    def __init__(
        self,
        vattenforekomst_namn: str,
        eu_cd: str,
        viss_client: VISSClient = None,
    ):
        self.namn = vattenforekomst_namn
        self.eu_cd = eu_cd
        self.viss = viss_client or VISSClient()

        self.vattenforekomst_info: Dict[str, Any] = {}
        self.viss_klassning: Dict[str, Any] = {}
        self.viss_mkn: Dict[str, Any] = {}
        self.kvalitetsfaktorer: List[Dict[str, Any]] = []
        self.miljodata: Dict[str, Any] = {}
        self.analys_resultat: Dict[str, Any] = {}
        self.beslutunderlag: Dict[str, Any] = {}

    # ------------------------------------------------------------------
    # Steg 1: Identifiera vattenförekomst
    # ------------------------------------------------------------------

    def steg1_identifiera(self) -> Dict[str, Any]:
        """Identifiera vattenförekomst via VISS API."""
        print(f"\n{'='*70}")
        print("STEG 1: IDENTIFIERA VATTENFÖREKOMST")
        print(f"{'='*70}")

        waters = self.viss.search_waters(eu_cd=self.eu_cd)

        if not waters:
            waters = self.viss.search_waters(
                name=self.namn, category=self.VATTENKATEGORI
            )

        if not waters:
            raise ValueError(
                f"Kunde inte hitta vattenförekomst: {self.namn} ({self.eu_cd})"
            )

        vf = waters[0]
        self.vattenforekomst_info = {
            "eu_cd": vf.get("EU_CD", self.eu_cd),
            "ms_cd": vf.get("MS_CD", ""),
            "namn": vf.get("SwedishName") or vf.get("Name", self.namn),
            "kategori": vf.get("WaterKind", ""),
            "rbd": vf.get("RBD", ""),
            "langd_km": vf.get("LengthKM"),
            "yta_km2": vf.get("SurfaceAreaKM2"),
        }

        print(f"  Namn: {self.vattenforekomst_info['namn']}")
        print(f"  EU_CD: {self.vattenforekomst_info['eu_cd']}")
        print(f"  Kategori: {self.vattenforekomst_info['kategori']}")
        print(f"  Distrikt: {self.vattenforekomst_info['rbd']}")

        return self.vattenforekomst_info

    # ------------------------------------------------------------------
    # Steg 2: Hämta VISS-klassning + MKN
    # ------------------------------------------------------------------

    def steg2_hamta_viss_klassning(self) -> Dict[str, Any]:
        """Hämta officiell statusklassning och MKN från VISS."""
        print(f"\n{'='*70}")
        print("STEG 2: HÄMTA VISS-KLASSNING OCH MKN")
        print(f"{'='*70}")

        # Statusklassning (returnerar lista med vattenförekomster)
        klass_items = self.viss.get_classification(self.eu_cd)
        self.viss_klassning, self.kvalitetsfaktorer = self._parse_klassning(klass_items)

        print(f"  Ekologisk status: {self.viss_klassning.get('ekologisk_status', 'N/A')}")
        print(f"  Kemisk status: {self.viss_klassning.get('kemisk_status', 'N/A')}")
        print(f"  Kvalitetsfaktorer: {len(self.kvalitetsfaktorer)} st")
        for qf in self.kvalitetsfaktorer:
            ek_str = f" (EK={qf['ek']:.3f})" if qf.get("ek") is not None else ""
            print(f"    - {qf['namn']}: {qf['status']}{ek_str}")

        # MKN
        mkn_items = self.viss.get_mkn(self.eu_cd)
        self.viss_mkn = self._parse_mkn(mkn_items)

        print(f"  MKN ekologisk: {self.viss_mkn.get('ekologisk_mal', 'God')}")
        print(f"  MKN kemisk: {self.viss_mkn.get('kemisk_mal', 'God')}")
        print(f"  Målår: {self.viss_mkn.get('malar', 2027)}")

        return {
            "klassning": self.viss_klassning,
            "kvalitetsfaktorer": self.kvalitetsfaktorer,
            "mkn": self.viss_mkn,
        }

    # ------------------------------------------------------------------
    # Steg 3: Hämta miljödata (abstrakt)
    # ------------------------------------------------------------------

    @abstractmethod
    def steg3_hamta_miljodata(self) -> Dict[str, Any]:
        """Hämta miljödata. Implementeras per vattentyp."""
        ...

    @abstractmethod
    def get_kvalitetsfaktorer_for_vattentyp(self) -> List[str]:
        """Returnera namn på relevanta kvalitetsfaktorer för denna vattentyp."""
        ...

    # ------------------------------------------------------------------
    # Steg 4: Analysera (one-out-all-out)
    # ------------------------------------------------------------------

    def steg4_analysera(self) -> Dict[str, Any]:
        """Analysera med one-out-all-out-principen."""
        print(f"\n{'='*70}")
        print("STEG 4: ANALYSERA — ONE-OUT-ALL-OUT")
        print(f"{'='*70}")

        # Samla EK-värden från VISS kvalitetsfaktorer
        ek_varden = []
        for qf in self.kvalitetsfaktorer:
            if qf.get("ek") is not None:
                ek_varden.append({
                    "parameter": qf["namn"],
                    "kategori": qf.get("kategori", "Okänd"),
                    "ek": qf["ek"],
                    "status": qf["status"],
                })

        if not ek_varden:
            logger.warning("Inga EK-värden — använder VISS-klassning direkt")
            self.analys_resultat = {
                "sammanvagd_ekologisk_status": self.viss_klassning.get("ekologisk_status", "Okänd"),
                "kemisk_status": self.viss_klassning.get("kemisk_status", "Okänd"),
                "begransande_parameter": "N/A (inga EK-värden)",
                "ek_varden": [],
                "kalla": "VISS (inga egna EK-beräkningar)",
            }
            print(f"  Ekologisk status (VISS): {self.analys_resultat['sammanvagd_ekologisk_status']}")
            print(f"  Kemisk status: {self.analys_resultat['kemisk_status']}")
            return self.analys_resultat

        ek_varden_sorted = sorted(ek_varden, key=lambda x: x["ek"])
        lagsta = ek_varden_sorted[0]
        sammanvagd_status = ek_till_status(lagsta["ek"])

        self.analys_resultat = {
            "sammanvagd_ekologisk_status": sammanvagd_status,
            "sammanvagd_ek": lagsta["ek"],
            "begransande_parameter": lagsta["parameter"],
            "kemisk_status": self.viss_klassning.get("kemisk_status", "Okänd"),
            "ek_varden": ek_varden_sorted,
            "kalla": "VISS kvalitetsfaktorer",
        }

        print(f"  Sammanvägd ekologisk status: {sammanvagd_status} (EK={lagsta['ek']:.3f})")
        print(f"  Begränsande: {lagsta['parameter']}")
        print(f"  Kemisk status: {self.analys_resultat['kemisk_status']}")
        print(f"\n  Alla EK-värden:")
        for ev in ek_varden_sorted:
            print(f"    {ev['parameter']}: EK={ev['ek']:.3f} → {ev['status']}")

        return self.analys_resultat

    # ------------------------------------------------------------------
    # Steg 5: Beslutunderlag
    # ------------------------------------------------------------------

    def steg5_beslutunderlag(self) -> Dict[str, Any]:
        """Skapa beslutunderlag med riskbedömning och åtgärdsrekommendationer."""
        print(f"\n{'='*70}")
        print("STEG 5: BESLUTUNDERLAG")
        print(f"{'='*70}")

        eko_status = self.analys_resultat.get("sammanvagd_ekologisk_status", "Okänd")
        kem_status = self.analys_resultat.get("kemisk_status", "Okänd")
        eko_mal = self.viss_mkn.get("ekologisk_mal", "God")

        eko_ok = STATUS_RANG.get(eko_status, 0) >= STATUS_RANG.get(eko_mal, 4)
        kem_ok = "god" in kem_status.lower() and "ej" not in kem_status.lower()
        uppnar_mkn = eko_ok and kem_ok

        malar = self.viss_mkn.get("malar", 2027)
        ar_kvar = malar - datetime.now().year

        # Hämta åtgärder
        try:
            viss_atgarder = self.viss.get_measures(self.eu_cd)
        except Exception:
            viss_atgarder = []

        risk = "Låg" if uppnar_mkn else ("Hög" if ar_kvar < 2 else "Medel")

        rekommendationer = []
        if not eko_ok:
            begr = self.analys_resultat.get("begransande_parameter", "okänd")
            rekommendationer.append({
                "typ": "Ekologisk förbättring",
                "beskrivning": f"Begränsande faktor: {begr}. Åtgärder behövs.",
                "prioritet": "Hög" if ar_kvar < 3 else "Medel",
            })
        if not kem_ok:
            rekommendationer.append({
                "typ": "Kemisk förbättring",
                "beskrivning": "Kemisk status uppnår ej god. Ofta ubiquitära ämnen (Hg, PBDE).",
                "prioritet": "Medel",
                "kommentar": "Kräver ofta nationella/internationella åtgärder",
            })

        self.beslutunderlag = {
            "vattenforekomst": self.vattenforekomst_info,
            "datum": datetime.now().isoformat(),
            "sammanfattning": {
                "ekologisk_status": eko_status,
                "kemisk_status": kem_status,
                "uppnar_mkn": uppnar_mkn,
                "risk": risk,
                "malar": malar,
                "ar_kvar": ar_kvar,
            },
            "analys": self.analys_resultat,
            "mkn": self.viss_mkn,
            "atgardsrekommendationer": rekommendationer,
            "viss_atgarder_antal": len(viss_atgarder),
            "uppfoljning": {
                "nasta_overvakning": datetime.now().year + 1,
                "fokusparametrar": [
                    ev["parameter"]
                    for ev in self.analys_resultat.get("ek_varden", [])[:3]
                ],
            },
        }

        print(f"  Uppnår MKN: {'Ja' if uppnar_mkn else 'Nej'}")
        print(f"  Risk: {risk}")
        print(f"  Åtgärder i VISS: {len(viss_atgarder)} st")
        print(f"  Rekommendationer: {len(rekommendationer)} st")
        for r in rekommendationer:
            print(f"    - {r['typ']}: {r['beskrivning']}")

        return self.beslutunderlag

    # ------------------------------------------------------------------
    # Huvudkörning
    # ------------------------------------------------------------------

    def kor_komplett(self, output_dir: str = "data") -> Dict[str, Any]:
        """Kör alla 5 steg och spara resultat."""
        print(f"\n{'='*70}")
        print(f"  STATUSKLASSNING: {self.namn} ({self.eu_cd})")
        print(f"{'='*70}")

        self.steg1_identifiera()
        self.steg2_hamta_viss_klassning()
        self.steg3_hamta_miljodata()
        self.steg4_analysera()
        self.steg5_beslutunderlag()

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        safe_name = self.namn.lower().replace(" ", "_").replace("å", "a").replace("ä", "a").replace("ö", "o")
        filename = output_path / f"statusklassning_{safe_name}.json"

        full_output = {
            "vattenforekomst": self.vattenforekomst_info,
            "viss_klassning": self.viss_klassning,
            "kvalitetsfaktorer": self.kvalitetsfaktorer,
            "miljodata": self.miljodata,
            "analys": self.analys_resultat,
            "beslutunderlag": self.beslutunderlag,
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(full_output, f, indent=2, ensure_ascii=False, default=str)

        print(f"\n  Resultat sparat: {filename}")
        return full_output

    # ------------------------------------------------------------------
    # Parsning av VISS API-svar
    # ------------------------------------------------------------------

    def _parse_klassning(self, items: List[Dict]) -> tuple[Dict, List[Dict]]:
        """
        Parsa waterclassificationmotivations-svar.
        Returnerar (klassning_dict, kvalitetsfaktorer_lista).
        """
        klassning = {
            "ekologisk_status": None,
            "kemisk_status": None,
            "kemisk_exkl_hg": None,
        }
        faktorer = []

        if not items:
            return klassning, faktorer

        item = items[0]
        for m in item.get("Motivations", []):
            param_id = m.get("Parameter", "")
            namn = m.get("ParameterSwedishName", "")
            status = m.get("ClassificationSwedishName", "")
            conf = m.get("ClassificationConfidence") or {}
            ek = conf.get("EcologicalQuote")
            konfidens = conf.get("ConfidenceIndicator", "")

            # Övergripande statusar
            if param_id == "ECO_STAT":
                klassning["ekologisk_status"] = status
                continue
            elif param_id == "CHEM_STAT":
                klassning["kemisk_status"] = status
                continue
            elif param_id == "CHEM_STAT_NON_HG":
                klassning["kemisk_exkl_hg"] = status
                continue

            # Hoppa över metadata-parametrar
            if param_id.startswith("RISK_") or param_id.startswith("SWB_TYPES"):
                continue
            if not status or status == "?":
                continue

            faktorer.append({
                "parameter_id": param_id,
                "namn": namn,
                "status": status,
                "ek": float(ek) if ek is not None else None,
                "konfidens": konfidens,
                "kategori": self._kategorisera_parameter(param_id),
            })

        return klassning, faktorer

    def _kategorisera_parameter(self, param_id: str) -> str:
        """Kategorisera en VISS-parameter baserat på ID-prefix."""
        bio = ["BEN_INV", "FISH", "PHYTOP", "MACROPHYT", "DIAT"]
        fyskem = ["NUTRIENTS", "ACIDIFICATION", "GEN_COND", "ACID"]
        hydro = ["HYDRO", "RIV_CONT", "MORPH"]

        for prefix in bio:
            if param_id.startswith(prefix):
                return "Biologisk"
        for prefix in fyskem:
            if param_id.startswith(prefix):
                return "Fysikalisk-kemisk"
        for prefix in hydro:
            if param_id.startswith(prefix):
                return "Hydromorfologisk"
        if param_id.startswith("CHEM"):
            return "Kemisk"
        return "Övrigt"

    def _parse_mkn(self, items: List[Dict]) -> Dict[str, Any]:
        """Parsa MKN-svar."""
        mkn = {
            "ekologisk_mal": "God",
            "kemisk_mal": "God",
            "malar": 2027,
            "undantag": [],
        }

        if not items:
            return mkn

        item = items[0]
        for section in item.get("MKNSections", item.get("Sections", [])):
            param = (
                section.get("ParameterSwedishName", "")
                or section.get("Parameter", "")
            ).lower()
            norm = section.get("ClassificationSwedishName", section.get("NormValue", ""))
            year = section.get("TargetYear")

            if "ekologisk" in param:
                mkn["ekologisk_mal"] = norm
            elif "kemisk" in param:
                mkn["kemisk_mal"] = norm
            if year:
                mkn["malar"] = int(year)

            exc = section.get("ExemptionType")
            if exc:
                mkn["undantag"].append(exc)

        return mkn
