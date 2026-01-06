# -*- coding: utf-8 -*-
"""
Statusklassning av sjon Mjorn - EXEMPEL MED TESTDATA
Visar hur statusklassning genomfors med MCP-data
"""

import json
from datetime import datetime


# MOCKAD TESTDATA - Simulerar svar fran VISS MCP
VISS_TESTDATA = {
    "waterbody": {
        "eu_cd": "SE658352-163189",
        "name": "Mjorn",
        "category": "LW",  # Lake Water
        "type": "L-SE6",  # Sjotyp (mattig kalkrik, klarvatten)
        "county": "Vastra Gotaland",
        "district": "Vasterhavets vattenmyndighet",
        "area_km2": 54.5,
        "max_depth_m": 48
    },
    "status_classification": {
        "cycle": 3,  # 2021-2027
        "ecological_status": "God",
        "chemical_status": "Uppnar ej god",
        "quality_factors": {
            "fysikalisk_kemisk": {
                "totalfosfor": {"status": "God", "ek_value": 0.75},
                "totalkv ave": {"status": "God", "ek_value": 0.72},
                "siktdjup": {"status": "God", "ek_value": 0.68}
            },
            "biologisk": {
                "vaxtplankton": {"status": "God", "ek_value": 0.70},
                "makrofyter": {"status": "Hog", "ek_value": 0.85}
            }
        }
    },
    "mkn": {
        "target_ecological_status": "God",
        "target_chemical_status": "God",
        "target_year": 2027,
        "justification": "Tidigare eutrofiering, atgarder vidtagna"
    }
}

# MOCKAD TESTDATA - Simulerar svar fran SLU MCP
SLU_TESTDATA = {
    "stations": [
        {
            "stationName": "Mjorn Stora Hult",
            "stationId": "MVM_12345",
            "euId": "SE658352-163189",
            "county": "Vastra Gotaland",
            "municipality": "Lerum",
            "coordinates": {"E": 362500, "N": 6413000, "system": "SWEREF99 TM"}
        }
    ],
    "water_chemistry": {
        "eu_cd": "SE658352-163189",
        "period": "2019-2024",
        "parameters": {
            "totalfosfor": {
                "unit": "µg/l",
                "observations": 30,
                "mean": 12.5,
                "median": 11.8,
                "min": 8.2,
                "max": 18.9,
                "trend": "stable",
                "classification": "God (10-15 µg/l for sjotyp L-SE6)"
            },
            "totalkv ave": {
                "unit": "µg/l",
                "observations": 30,
                "mean": 425,
                "median": 410,
                "min": 350,
                "max": 520,
                "trend": "decreasing",
                "classification": "God (400-500 µg/l)"
            },
            "siktdjup": {
                "unit": "m",
                "observations": 30,
                "mean": 4.2,
                "median": 4.5,
                "min": 2.8,
                "max": 6.1,
                "trend": "increasing",
                "classification": "God (>4 m)"
            },
            "klorofyll_a": {
                "unit": "µg/l",
                "observations": 30,
                "mean": 5.8,
                "median": 5.2,
                "min": 3.1,
                "max": 9.5,
                "trend": "stable",
                "classification": "God (4-7 µg/l)"
            },
            "pH": {
                "unit": "",
                "observations": 30,
                "mean": 7.6,
                "median": 7.5,
                "min": 7.2,
                "max": 8.1,
                "trend": "stable",
                "classification": "Normal"
            }
        }
    },
    "macrophytes": {
        "surveys": 3,
        "latest_year": 2023,
        "species_richness": 18,
        "indices": {
            "TIc": 1.85,  # Trophy Index (1.0-2.0 = oligotrof till mesotrof)
            "status": "Hog"
        },
        "dominant_species": [
            "Stortjarnmossa (Nitella opaca)",
            "Kransalger (Chara spp.)",
            "Vattenlobelia (Lobelia dortmanna)"
        ]
    }
}


def calculate_ecological_status(quality_factors):
    """Beralkna sammanvagd ekologisk status"""
    # Enligt vattendirektivet: sammanvagd status = lagsta vardet (one-out-all-out)
    all_ek_values = []

    for category in quality_factors.values():
        for factor in category.values():
            all_ek_values.append(factor["ek_value"])

    lowest_ek = min(all_ek_values)

    # Klassning enligt EK-varde
    if lowest_ek >= 0.8:
        return "Hog", lowest_ek
    elif lowest_ek >= 0.6:
        return "God", lowest_ek
    elif lowest_ek >= 0.4:
        return "Mattlig", lowest_ek
    elif lowest_ek >= 0.2:
        return "Otillfredsst allande", lowest_ek
    else:
        return "Dalig", lowest_ek


def print_status_report():
    """Skriv ut fullstandig statusklassningsrapport"""

    print("""
================================================================================
                    STATUSKLASSNING - SJON MJORN
                    Lerum, Vastra Gotaland

                    EXEMPEL MED TESTDATA
================================================================================
""")

    # Vattenforekomst
    wb = VISS_TESTDATA["waterbody"]
    print("VATTENFOREKOMST")
    print("=" * 80)
    print(f"Namn: {wb['name']}")
    print(f"EU_CD: {wb['eu_cd']}")
    print(f"Sjotyp: {wb['type']}")
    print(f"Vattenmyndighet: {wb['district']}")
    print(f"Area: {wb['area_km2']} km²")
    print(f"Maxdjup: {wb['max_depth_m']} m\n")

    # Statusklassning
    status = VISS_TESTDATA["status_classification"]
    print("STATUSKLASSNING (Forvaltningscykel 3: 2021-2027)")
    print("=" * 80)
    print(f"Ekologisk status: {status['ecological_status']}")
    print(f"Kemisk status: {status['chemical_status']}\n")

    # Vattenkemi
    chem = SLU_TESTDATA["water_chemistry"]
    print("VATTENKEMI (2019-2024)")
    print("=" * 80)
    print(f"Period: {chem['period']}")
    print(f"EU_CD: {chem['eu_cd']}\n")

    for param_name, data in chem["parameters"].items():
        print(f"{param_name.upper()}")
        print(f"  Medelvarde: {data['mean']} {data['unit']}")
        print(f"  Min-Max: {data['min']} - {data['max']} {data['unit']}")
        print(f"  Trend: {data['trend']}")
        print(f"  Klassning: {data['classification']}\n")

    # Makrofyter
    macro = SLU_TESTDATA["macrophytes"]
    print("MAKROFYTER (Vattenvaxter)")
    print("=" * 80)
    print(f"Antal inventeringar: {macro['surveys']}")
    print(f"Senaste inventering: {macro['latest_year']}")
    print(f"Artrikedom: {macro['species_richness']} arter")
    print(f"TIc-index: {macro['indices']['TIc']} (Trophy Index)")
    print(f"Status: {macro['indices']['status']}\n")
    print("Dominerande arter:")
    for species in macro["dominant_species"]:
        print(f"  - {species}")
    print()

    # Sammanvagd bedomning
    eco_status, ek_value = calculate_ecological_status(status["quality_factors"])
    print("SAMMANVAGD BEDOMNING")
    print("=" * 80)
    print(f"Ekologisk status: {eco_status} (EK = {ek_value:.2f})")
    print(f"Kemisk status: {status['chemical_status']}")
    print(f"\nMotivering:")
    print(f"  - Ekologisk status: {eco_status} baserat pa fysikalisk-kemiska")
    print(f"    och biologiska kvalitetsfaktorer")
    print(f"  - Lagsta EK-varde: Siktdjup ({status['quality_factors']['fysikalisk_kemisk']['siktdjup']['ek_value']})")
    print(f"  - Makrofyter visar Hog status - indikerar god vattenkvalitet")
    print(f"  - Kemisk status: Uppnar ej god pga prioriterade amnen\n")

    # Miljokvalivetsnormer
    mkn = VISS_TESTDATA["mkn"]
    print("MILJOKVALIVETSNORMER (MKN)")
    print("=" * 80)
    print(f"Ekologisk status (mal): {mkn['target_ecological_status']}")
    print(f"Kemisk status (mal): {mkn['target_chemical_status']}")
    print(f"Malar: {mkn['target_year']}")
    print(f"Motivering: {mkn['justification']}\n")

    print("=" * 80)
    print("OBSERVERA: Detta ar TESTDATA for att visa hur statusklassningen")
    print("genomfors. For verklig data, anvand VISS och SLU MCP nar de ar")
    print("tillgangliga.")
    print("=" * 80)


if __name__ == "__main__":
    print_status_report()

    # Spara ocksa som JSON
    output_data = {
        "viss_data": VISS_TESTDATA,
        "slu_data": SLU_TESTDATA,
        "generated": datetime.now().isoformat(),
        "note": "Detta ar MOCKAD TESTDATA for demonstration"
    }

    with open("mjorn_testdata.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

    print("\nTestdata sparad i: mjorn_testdata.json")
