#!/usr/bin/env python3
"""
Statusklassning av sjön Mjörn
Hämtar data från SLU Miljödata och VISS för att genomföra statusklassning
"""

import httpx
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Any

# SLU Miljödata API
SLU_BASE_URL = "https://miljodata.slu.se/api"
SLU_TOKEN = "PUJD93023KAS943HD"  # Public token

async def search_slu_stations(station_name: str, region: str = None):
    """Sök efter provtagningsstationer i SLU:s databas"""
    url = f"{SLU_BASE_URL}/observations-service/v2/stations/query?token={SLU_TOKEN}"

    params = {}
    if station_name:
        params["study"] = station_name
    if region:
        params["county"] = region

    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            print(f"\n{'='*80}")
            print(f"SÖK RESULTAT: Stationer vid {station_name}")
            print(f"{'='*80}\n")

            stations = data.get("stations", [])
            num_stations = data.get("numberOfStations", len(stations))

            print(f"Hittade {num_stations} stationer\n")

            for i, station in enumerate(stations[:10], 1):
                name = station.get('stationName', station.get('preferredName', 'Okänd'))
                station_id = station.get('stationId', station.get('nationalStationId', '—'))
                eu_id = station.get('euId', station.get('sampleSiteEUId', '—'))
                county = station.get('county', '—')
                municipality = station.get('municipality', '—')
                station_type = station.get('stationType', '—')

                coord_x = station.get('stationCoordinateE', station.get('sampleSiteCoordinateE'))
                coord_y = station.get('stationCoordinateN', station.get('sampleSiteCoordinateN'))

                print(f"{i}. {name}")
                print(f"   Station ID: {station_id}")
                print(f"   EU ID: {eu_id}")
                print(f"   Typ: {station_type}")
                print(f"   Kommun: {municipality}, Län: {county}")
                if coord_x and coord_y:
                    print(f"   Koordinater: E {coord_x}, N {coord_y}")
                print()

            return stations

        except Exception as e:
            print(f"Fel vid sökning: {e}")
            return []


async def search_viss_waterbody(name: str):
    """Sök efter vattenförekomst i VISS"""
    # VISS API endpoint (kan behöva uppdateras)
    viss_url = "https://viss.lansstyrelsen.se/api/Waterbody/Search"

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            params = {
                "searchText": name,
                "type": "Lake"  # Sjö
            }

            response = await client.get(viss_url, params=params)

            if response.status_code == 200:
                data = response.json()

                print(f"\n{'='*80}")
                print(f"VISS VATTENFÖREKOMST: {name}")
                print(f"{'='*80}\n")

                if isinstance(data, list) and len(data) > 0:
                    for wb in data[:3]:
                        print(f"Namn: {wb.get('name', '—')}")
                        print(f"EU_CD: {wb.get('euCd', '—')}")
                        print(f"Kategori: {wb.get('category', '—')}")
                        print(f"Typ: {wb.get('type', '—')}")
                        print(f"Vattenmyndighet: {wb.get('waterDistrict', '—')}")

                        # Statusklassning
                        if 'status' in wb:
                            status = wb['status']
                            print(f"\nStatusklassning:")
                            print(f"  Ekologisk status: {status.get('ecologicalStatus', '—')}")
                            print(f"  Kemisk status: {status.get('chemicalStatus', '—')}")

                        print("\n" + "-"*80 + "\n")

                return data
            else:
                print(f"VISS API returnerade status {response.status_code}")
                print(f"URL: {response.url}")
                return None

        except Exception as e:
            print(f"Kunde inte hämta VISS-data: {e}")
            return None


async def get_water_chemistry_summary(stations: List[Dict]):
    """Hämta sammanfattning av vattenkemidata för stationer"""
    if not stations:
        return

    print(f"\n{'='*80}")
    print(f"VATTENKEMI - SAMMANFATTNING")
    print(f"{'='*80}\n")

    # För demonstration - API:t kräver mer specifika anrop
    print("För att hämta fullständig vattenkemidata behövs:")
    print("- EU_CD kod för vattenförekomsten")
    print("- Specifika parametrar (totalfosfor, totalkväve, pH, siktdjup, klorofyll)")
    print("- Tidsperiod för analys")
    print("\nAnvänd slu_get_water_chemistry verktyget med korrekt EU_CD.")


async def main():
    """Huvudfunktion för statusklassning av Mjörn"""
    print("""
================================================================================
                    STATUSKLASSNING - SJÖN MJÖRN
                    Lerum, Västra Götaland
================================================================================
    """)

    # Steg 1: Sök stationer i SLU
    stations = await search_slu_stations("Mjörn", "Västra Götaland")

    # Steg 2: Sök vattenförekomst i VISS
    viss_data = await search_viss_waterbody("Mjörn")

    # Steg 3: Vattenkemi (sammanfattning)
    await get_water_chemistry_summary(stations)

    print(f"\n{'='*80}")
    print("NÄSTA STEG")
    print(f"{'='*80}\n")
    print("1. Identifiera korrekt EU_CD kod från VISS eller SLU-stationerna")
    print("2. Hämta vattenkemidata för de senaste 6 åren")
    print("3. Hämta biologiska kvalitetsfaktorer (växtplankton, makrofyter)")
    print("4. Beräkna EK-värden (Ekologisk kvalitetskvot)")
    print("5. Klassificera enligt vattendirektivets 5-gradiga skala")
    print()


if __name__ == "__main__":
    asyncio.run(main())
