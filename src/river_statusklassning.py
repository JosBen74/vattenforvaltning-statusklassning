# -*- coding: utf-8 -*-
"""
Statusklassning av vattendrag (RW — River Water).

Biologiska kvalitetsfaktorer för vattendrag:
- Bottenfauna (t.ex. ASPT, DJ-index)
- Kiselalger (IPS, ACID, TDI)
- Fisk (VIX, EQR)

OBS: Vattendrag har INTE makrofyter eller växtplankton som standard.

Fysikalisk-kemiska stödparametrar:
- Totalfosfor, totalkväve
- pH, alkalinitet
- Syrgas
"""

import logging
from typing import Any, Dict, List

from base_statusklassning import BaseStatusKlassning

logger = logging.getLogger(__name__)


class VattendragStatusKlassning(BaseStatusKlassning):
    """Statusklassning för vattendrag (RW)."""

    VATTENKATEGORI = "RW"

    BIOLOGISKA_FAKTORER = ["Bottenfauna", "Kiselalger", "Fisk"]
    KEMISKA_PARAMETRAR = [
        "totalfosfor", "totalkväve", "pH", "alkalinitet", "syrgas",
    ]

    def get_kvalitetsfaktorer_for_vattentyp(self) -> List[str]:
        return self.BIOLOGISKA_FAKTORER

    def steg3_hamta_miljodata(self) -> Dict[str, Any]:
        """
        Hämta vattendragspecifik miljödata.

        Datakällor:
        - VISS kvalitetsfaktorer (redan hämtade i steg 2)
        - SLU MVM (vattenkemi, bottenfauna, kiselalger) — framtida integration
        """
        print(f"\n{'='*70}")
        print("STEG 3: HÄMTA MILJÖDATA (VATTENDRAG)")
        print(f"{'='*70}")

        # Filtrera till vattendragsrelevanta kvalitetsfaktorer
        rw_faktorer = [
            qf for qf in self.kvalitetsfaktorer
            if any(bf.lower() in qf["namn"].lower() for bf in self.BIOLOGISKA_FAKTORER)
        ]

        # Även fysikalisk-kemiska
        fyskem_faktorer = [
            qf for qf in self.kvalitetsfaktorer
            if any(kp.lower() in qf["namn"].lower() for kp in self.KEMISKA_PARAMETRAR)
            or "fysikalisk" in qf.get("kategori", "").lower()
            or "näring" in qf["namn"].lower()
            or "försurning" in qf["namn"].lower()
        ]

        print(f"  Biologiska faktorer: {len(rw_faktorer)} st")
        for qf in rw_faktorer:
            ek_str = f" (EK={qf['ek']:.2f})" if qf.get("ek") else ""
            print(f"    - {qf['namn']}: {qf['status']}{ek_str}")

        print(f"  Fysikalisk-kemiska faktorer: {len(fyskem_faktorer)} st")
        for qf in fyskem_faktorer:
            ek_str = f" (EK={qf['ek']:.2f})" if qf.get("ek") else ""
            print(f"    - {qf['namn']}: {qf['status']}{ek_str}")

        self.miljodata = {
            "kalla": "VISS kvalitetsfaktorer",
            "parametrar": {},
            "biologi": {
                "rw_faktorer": rw_faktorer,
                "fyskem_faktorer": fyskem_faktorer,
            },
            "kommentar": "SLU MVM-integration planerad för nästa version",
        }

        print(f"\n  Källa: VISS kvalitetsfaktorer")
        print(f"  SLU MVM: Ej integrerad ännu")

        return self.miljodata


if __name__ == "__main__":
    # Testfall: Säveån
    print("Kör statusklassning för Säveån...")
    klassning = VattendragStatusKlassning(
        vattenforekomst_namn="Säveån",
        eu_cd="SE641190-129229",
    )
    try:
        resultat = klassning.kor_komplett(output_dir="data")
        print("\nKlart!")
    except Exception as e:
        print(f"\nFel: {e}")
        print("Kontrollera att VISS_API_KEY är satt i .env")
