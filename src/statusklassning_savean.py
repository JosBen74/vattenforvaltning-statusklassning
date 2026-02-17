# -*- coding: utf-8 -*-
"""
Komplett statusklassning av Säveån (vattendrag, EU_CD: SE641190-129229).

Kör alla 5 steg med riktig data via VISS API:
1. Identifiera vattenförekomst
2. Hämta klassning + MKN
3. Hämta miljödata (bottenfauna, kiselalger, vattenkemi)
4. Analysera med one-out-all-out
5. Generera beslutunderlag → data/statusklassning_savean.json

Kräver: VISS_API_KEY i .env
Kör: python statusklassning_savean.py
"""

import sys
from pathlib import Path

# Se till att src/ är i path
sys.path.insert(0, str(Path(__file__).parent))

from river_statusklassning import VattendragStatusKlassning


def main():
    print("""
========================================================================
  STATUSKLASSNING: Säveån — mellan Aspen och Sävelången
  EU_CD: SE641190-129229
  Typ: Vattendrag (RW), Lerum, Västra Götaland
========================================================================
    """)

    klassning = VattendragStatusKlassning(
        vattenforekomst_namn="Säveån",
        eu_cd="SE641190-129229",
    )

    try:
        resultat = klassning.kor_komplett(
            output_dir=str(Path(__file__).parent.parent / "data")
        )

        # Sammanfattning
        bu = resultat.get("beslutunderlag", {})
        sammanf = bu.get("sammanfattning", {})

        print(f"\n{'='*70}")
        print("  RESULTATSAMMANFATTNING")
        print(f"{'='*70}")
        print(f"  Ekologisk status: {sammanf.get('ekologisk_status', 'N/A')}")
        print(f"  Kemisk status: {sammanf.get('kemisk_status', 'N/A')}")
        print(f"  Uppnår MKN: {'Ja' if sammanf.get('uppnar_mkn') else 'Nej'}")
        print(f"  Risk: {sammanf.get('risk', 'N/A')}")
        print(f"  Målår: {sammanf.get('malar', 'N/A')}")
        print(f"\n  Resultat sparat i data/statusklassning_säveån.json")

    except Exception as e:
        print(f"\nFEL: {e}")
        print("\nTroliga orsaker:")
        print("  1. VISS_API_KEY saknas i .env")
        print("  2. VISS API är nere")
        print("  3. Nätverksfel")
        print(f"\nDetaljer: {type(e).__name__}: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
