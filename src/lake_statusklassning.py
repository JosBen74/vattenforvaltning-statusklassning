# -*- coding: utf-8 -*-
"""
Statusklassning av sjöar (LW — Lake Water).

Biologiska kvalitetsfaktorer för sjöar:
- Växtplankton
- Makrofyter
- Bottenfauna (litoral)

Fysikalisk-kemiska stödparametrar:
- Totalfosfor, totalkväve
- Siktdjup, klorofyll-a
- pH, alkalinitet
- Syrehalt (botten)
"""

import logging
from typing import Any, Dict, List

from base_statusklassning import BaseStatusKlassning

logger = logging.getLogger(__name__)


class SjoStatusKlassning(BaseStatusKlassning):
    """Statusklassning för sjöar (LW)."""

    VATTENKATEGORI = "LW"

    BIOLOGISKA_FAKTORER = ["Växtplankton", "Makrofyter", "Bottenfauna"]
    KEMISKA_PARAMETRAR = [
        "totalfosfor", "totalkväve", "siktdjup",
        "klorofyll_a", "pH", "alkalinitet", "syrehalt_botten",
    ]

    def get_kvalitetsfaktorer_for_vattentyp(self) -> List[str]:
        return self.BIOLOGISKA_FAKTORER

    def steg3_hamta_miljodata(self) -> Dict[str, Any]:
        """
        Hämta sjöspecifik miljödata.

        Datakällor:
        - VISS kvalitetsfaktorer (redan hämtade i steg 2)
        - SLU MVM (vattenkemi, makrofyter, växtplankton) — framtida integration
        """
        print(f"\n{'='*70}")
        print("STEG 3: HÄMTA MILJÖDATA (SJÖ)")
        print(f"{'='*70}")

        # Kvalitetsfaktorer från VISS finns redan i self.kvalitetsfaktorer
        # Filtrera till sjörelevanta
        sjo_faktorer = [
            qf for qf in self.kvalitetsfaktorer
            if any(bf.lower() in qf["namn"].lower() for bf in self.BIOLOGISKA_FAKTORER)
        ]

        print(f"  Sjöspecifika biologiska faktorer: {len(sjo_faktorer)} st")
        for qf in sjo_faktorer:
            ek_str = f" (EK={qf['ek']:.2f})" if qf.get("ek") else ""
            print(f"    - {qf['namn']}: {qf['status']}{ek_str}")

        # Placeholder: SLU MVM-data hämtas här i framtiden
        self.miljodata = {
            "kalla": "VISS kvalitetsfaktorer",
            "parametrar": {},
            "biologi": {
                "sjo_faktorer": sjo_faktorer,
            },
            "kommentar": "SLU MVM-integration planerad för nästa version",
        }

        print(f"\n  Källa: VISS kvalitetsfaktorer")
        print(f"  SLU MVM: Ej integrerad ännu")

        return self.miljodata


if __name__ == "__main__":
    # Testfall: Mjörn
    from viss_client import VISSClient

    print("Kör statusklassning för Mjörn...")
    klassning = SjoStatusKlassning(
        vattenforekomst_namn="Mjörn",
        eu_cd="SE658352-163189",
    )
    try:
        resultat = klassning.kor_komplett(output_dir="data")
        print("\nKlart!")
    except Exception as e:
        print(f"\nFel: {e}")
        print("Kontrollera att VISS_API_KEY är satt i .env")
