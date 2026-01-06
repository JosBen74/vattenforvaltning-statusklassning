#!/usr/bin/env python3
"""
Statusklassning av sjön Mjörn med MCP-servrar
Använder VISS MCP och SLU Miljödata MCP
"""

import asyncio
import sys

# Importera VISS MCP
try:
    from viss_mcp import search_waterbody, get_status_classification, get_environmental_quality_standard
    VISS_AVAILABLE = True
except ImportError as e:
    print(f"VISS MCP kunde inte importeras: {e}")
    VISS_AVAILABLE = False

# Importera SLU MCP verktyg
import httpx

SLU_BASE_URL = "https://miljodata.slu.se/api"
SLU_TOKEN = "PUJD93023KAS943HD"


async def search_mjorn_viss():
    """Sök efter Mjörn i VISS och hämta statusklassning"""
    if not VISS_AVAILABLE:
        print("\n⚠️  VISS MCP är inte tillgänglig")
        return None

    print("\n" + "="*80)
    print("VISS - Söker efter sjön Mjörn")
    print("="*80 + "\n")

    try:
        # Försök importera och använda VISS MCP funktioner
        # Detta kan kräva att MCP-servern körs som subprocess
        print("Försöker använda VISS MCP...")

        # Alternativ: Använd direkt API-anrop till VISS (om MCP inte fungerar)
        # VISS API är dock nere just nu enligt tidigare test

        return None

    except Exception as e:
        print(f"Fel: {e}")
        return None


async def search_mjorn_slu():
    """Sök efter stationer vid Mjörn i SLU Miljödata"""
    print("\n" + "="*80)
    print("SLU MILJÖDATA - Söker efter provtagningsstationer")
    print("="*80 + "\n")

    # Använd SLU API v2
    url = f"{SLU_BASE_URL}/observations-service/v2/stations/query"

    params = {
        "token": SLU_TOKEN
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            # Först: hämta alla stationer (utan filter)
            print("Hämtar stationer från SLU API...")
            response = await client.get(url, params=params)

            if response.status_code != 200:
                print(f"API returnerade felkod: {response.status_code}")
                print(f"URL: {response.url}")
                return None

            data = response.json()

            # Filtrera manuellt efter "Mjörn" i namnet
            all_stations = data.get("stations", [])

            print(f"Total antal stationer i databasen: {len(all_stations)}")

            # Sök efter Mjörn
            mjorn_stations = []
            for station in all_stations:
                name = station.get('stationName', station.get('preferredName', '')).lower()
                if 'mjörn' in name or 'mjorn' in name:
                    mjorn_stations.append(station)

            print(f"\nHittade {len(mjorn_stations)} stationer relaterade till Mjörn:\n")

            for i, station in enumerate(mjorn_stations, 1):
                name = station.get('stationName', station.get('preferredName', 'Okänd'))
                station_id = station.get('stationId', station.get('nationalStationId', '—'))
                eu_id = station.get('euId', station.get('sampleSiteEUId', '—'))
                county = station.get('county', '—')
                municipality = station.get('municipality', '—')

                print(f"{i}. {name}")
                print(f"   Station ID: {station_id}")
                print(f"   EU ID: {eu_id}")
                print(f"   Kommun: {municipality}, Län: {county}")

                # Koordinater
                coord_x = station.get('stationCoordinateE', station.get('sampleSiteCoordinateE'))
                coord_y = station.get('stationCoordinateN', station.get('sampleSiteCoordinateN'))
                if coord_x and coord_y:
                    print(f"   Koordinater: E {coord_x}, N {coord_y}")
                print()

            return mjorn_stations

        except Exception as e:
            print(f"Fel vid API-anrop: {e}")
            import traceback
            traceback.print_exc()
            return None


async def get_water_chemistry_for_station(eu_cd: str):
    """Hämta vattenkemidata för en station med EU_CD"""
    print("\n" + "="*80)
    print(f"VATTENKEMI - Hämtar data för EU_CD: {eu_cd}")
    print("="*80 + "\n")

    # Detta skulle användaslu_get_water_chemistry från MCP
    # Men eftersom MCP-verktygen inte är tillgängliga direkt, använder vi API:et

    url = f"{SLU_BASE_URL}/observations-service/v2/observations/query"

    params = {
        "token": SLU_TOKEN,
        "euId": eu_cd
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(url, params=params)

            if response.status_code == 200:
                data = response.json()
                print(f"Mottog data: {len(str(data))} tecken")
                return data
            else:
                print(f"API returnerade felkod: {response.status_code}")
                return None

        except Exception as e:
            print(f"Fel: {e}")
            return None


async def main():
    """Huvudfunktion"""
    print("""
================================================================================
                    STATUSKLASSNING - SJÖN MJÖRN
                    Med MCP-servrar (VISS och SLU)
================================================================================
    """)

    # Steg 1: Sök i VISS (om tillgänglig)
    viss_data = await search_mjorn_viss()

    # Steg 2: Sök stationer i SLU
    slu_stations = await search_mjorn_slu()

    # Steg 3: Om vi hittat stationer, hämta vattenkemi
    if slu_stations and len(slu_stations) > 0:
        # Använd första stationen med EU_CD
        for station in slu_stations:
            eu_id = station.get('euId', station.get('sampleSiteEUId'))
            if eu_id and eu_id != '—':
                print(f"\n✓ Hittade EU_CD: {eu_id}")
                # Hämta vattenkemidata
                chem_data = await get_water_chemistry_for_station(eu_id)
                break

    print("\n" + "="*80)
    print("STATUSKLASSNING - NÄSTA STEG")
    print("="*80)
    print("\n1. Verifiera EU_CD kod från SLU-stationerna")
    print("2. Hämta vattenkemidata (fosfor, kväve, siktdjup, klorofyll)")
    print("3. Hämta biologiska data (växtplankton, makrofyter)")
    print("4. Beräkna EK-värden enligt vattendirektivet")
    print("5. Sammanställ statusklassning\n")


if __name__ == "__main__":
    asyncio.run(main())
