#!/usr/bin/env python3
"""
Automatiserad statusklassning av vattendrag
Integration med SLU MVM MCP-server

Författare: Länsstyrelsen Västra Götaland
Datum: 2025-12-14
Version: 1.0
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

# Konfigurera logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class StatusklassningWorkflow:
    """
    Huvudklass för automatiserad statusklassning med MCP-integration.
    
    Workflow:
    1. Identifiera vattenförekomst (manuell input)
    2. Sök provtagningsstationer (MCP)
    3. Hämta vattenkemidata (MCP)
    4. Analysera mätvärden
    5. Klassificera status enligt HVMFS 2019:25
    6. Generera rapport
    """
    
    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir)
        self.mcp_available = self._check_mcp_availability()
        self.results = {}
        
    def _check_mcp_availability(self) -> bool:
        """
        Kontrollera om SLU MVM MCP-server är tillgänglig.
        
        OBS: Detta förutsätter att MCP-servern är konfigurerad i Claude Code.
        I Claude Desktop/Code sker detta automatiskt via MCP-konfiguration.
        """
        # I Claude Code kommer MCP-verktyg att vara tillgängliga direkt
        # Detta är en placeholder för verifiering
        logger.info("Kontrollerar MCP-servertillgänglighet...")
        return True  # Anpassas baserat på din MCP-setup
    
    def step1_identify_waterbody(
        self,
        eu_cd: str,
        name: str,
        coords_sweref99: Tuple[float, float],
        waterbody_type: str = "vattendrag"
    ) -> Dict:
        """
        Steg 1: Identifiera vattenförekomst
        
        Args:
            eu_cd: EU_CD från VISS
            name: Vattenförekomstens namn
            coords_sweref99: (X, Y) koordinater i SWEREF 99 TM
            waterbody_type: Typ av vattenförekomst
            
        Returns:
            Dict med vattenförekomstinformation
        """
        logger.info(f"Steg 1: Identifierar vattenförekomst {name} ({eu_cd})")
        
        waterbody = {
            "eu_cd": eu_cd,
            "name": name,
            "type": waterbody_type,
            "coordinates": {
                "x": coords_sweref99[0],
                "y": coords_sweref99[1],
                "system": "SWEREF99TM",
                "epsg": 3006
            },
            "identified_at": datetime.now().isoformat()
        }
        
        self.results["waterbody"] = waterbody
        logger.info(f"✓ Vattenförekomst identifierad: {name}")
        return waterbody
    
    def step2_search_stations(
        self,
        coords: Tuple[float, float],
        radius_km: float = 5.0
    ) -> Dict:
        """
        Steg 2: Sök provtagningsstationer via MCP
        
        OBS: Detta kräver att SLU MVM MCP-servern är aktiv.
        I Claude Code, anropa detta genom att be Claude:
        
        "Använd MCP-servern slu_mvm för att söka stationer 
        inom 5 km från koordinater X, Y (SWEREF 99 TM)"
        
        Args:
            coords: (X, Y) i SWEREF 99 TM
            radius_km: Sökradie i km
            
        Returns:
            Dict med stationsinformation
        """
        logger.info(f"Steg 2: Söker provtagningsstationer inom {radius_km} km")
        
        # I Claude Code, detta görs automatiskt via MCP
        # Exempel på hur det kommer att anropas:
        instruction = {
            "action": "USE_MCP",
            "server": "slu_mvm",
            "tool": "search_stations",
            "parameters": {
                "x_coord": coords[0],
                "y_coord": coords[1],
                "coordinate_system": "SWEREF99TM",
                "radius_km": radius_km,
                "station_type": "water_chemistry"
            }
        }
        
        logger.warning(
            "⚠️  MCP-anrop krävs här. I Claude Code, be Claude:\n"
            f"   'Sök stationer med MCP: {json.dumps(instruction, indent=2)}'"
        )
        
        # Placeholder för resultat från MCP
        self.results["stations_search"] = {
            "instruction": instruction,
            "status": "pending_mcp_call",
            "note": "Använd Claude Code för att exekvera MCP-anrop"
        }
        
        return self.results["stations_search"]
    
    def step3_fetch_water_chemistry(
        self,
        station_ids: List[str],
        parameters: List[str] = None,
        start_year: int = 2022,
        end_year: int = 2027
    ) -> Dict:
        """
        Steg 3: Hämta vattenkemidata via MCP
        
        Args:
            station_ids: Lista med stations-ID från steg 2
            parameters: Vattenkemiska parametrar (None = alla)
            start_year: Startår för datahämtning
            end_year: Slutår för datahämtning
            
        Returns:
            Dict med vattenkemidata
        """
        if parameters is None:
            parameters = ["Tot-P", "Tot-N", "pH", "O2", "Alkalinitet"]
        
        logger.info(f"Steg 3: Hämtar vattenkemidata för {len(station_ids)} stationer")
        
        instruction = {
            "action": "USE_MCP",
            "server": "slu_mvm",
            "tool": "get_water_chemistry",
            "parameters": {
                "station_ids": station_ids,
                "parameters": parameters,
                "start_date": f"{start_year}-01-01",
                "end_date": f"{end_year}-12-31",
                "include_metadata": True
            }
        }
        
        logger.warning(
            "⚠️  MCP-anrop krävs här. I Claude Code, be Claude:\n"
            f"   'Hämta vattenkemi med MCP: {json.dumps(instruction, indent=2)}'"
        )
        
        self.results["water_chemistry"] = {
            "instruction": instruction,
            "status": "pending_mcp_call",
            "required_parameters": parameters,
            "time_period": f"{start_year}-{end_year}"
        }
        
        return self.results["water_chemistry"]
    
    def step4_analyze_measurements(
        self,
        water_chemistry_data: Dict
    ) -> Dict:
        """
        Steg 4: Analysera mätvärden
        
        Args:
            water_chemistry_data: Data från MCP (steg 3)
            
        Returns:
            Dict med statistisk analys
        """
        logger.info("Steg 4: Analyserar mätvärden")
        
        # Denna funktion skulle göra faktisk dataanalys
        # För närvarande är det en template
        
        analysis = {
            "status": "requires_mcp_data",
            "note": "Väntar på data från steg 3",
            "planned_analysis": {
                "descriptive_stats": ["mean", "median", "std", "min", "max"],
                "temporal_trends": "cykel 2 vs cykel 3 jämförelse",
                "exceedances": "identifiera överskridanden av gränsvärden",
                "uncertainty": "osäkerhetsanalys"
            }
        }
        
        self.results["analysis"] = analysis
        return analysis
    
    def step5_classify_status(
        self,
        analysis_results: Dict,
        hvmfs_reference: Path = None
    ) -> Dict:
        """
        Steg 5: Klassificera ekologisk status enligt HVMFS 2019:25
        
        Args:
            analysis_results: Resultat från steg 4
            hvmfs_reference: Sökväg till HVMFS-föreskrifter
            
        Returns:
            Dict med statusklassificering
        """
        logger.info("Steg 5: Klassificerar ekologisk status")
        
        classification = {
            "status": "requires_analysis_data",
            "framework": "HVMFS 2019:25",
            "classes": {
                "5": "Hög",
                "4": "God", 
                "3": "Måttlig",
                "2": "Otillfredsställande",
                "1": "Dålig"
            },
            "assessment_basis": [
                "Näringsämnen (Tot-P, Tot-N)",
                "Surhet (pH)",
                "Syreförhållanden",
                "Försurningsstatus (alkalinitet)"
            ],
            "note": "Klassificering sker efter analys i steg 4"
        }
        
        self.results["classification"] = classification
        return classification
    
    def step6_generate_report(
        self,
        output_dir: Path = None,
        formats: List[str] = None
    ) -> Dict:
        """
        Steg 6: Generera rapport
        
        Args:
            output_dir: Mapp för rapporter
            formats: Lista med format (pdf, xlsx, docx)
            
        Returns:
            Dict med rapportinformation
        """
        if output_dir is None:
            output_dir = self.project_dir / "reports"
        if formats is None:
            formats = ["pdf", "xlsx"]
        
        output_dir.mkdir(exist_ok=True)
        logger.info(f"Steg 6: Genererar rapport i format: {', '.join(formats)}")
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "output_directory": str(output_dir),
            "formats": formats,
            "template": "Ekologisk_Status_Danafjord.pdf",
            "sections": [
                "Sammanfattning",
                "Vattenförekomst",
                "Provtagningsstationer",
                "Mätdata och analys",
                "Statusklassificering",
                "Trendanalys",
                "Osäkerhetsbedömning",
                "Slutsatser och rekommendationer"
            ],
            "status": "template_ready"
        }
        
        self.results["report"] = report
        return report
    
    def export_workflow_state(self, output_file: Path = None) -> Path:
        """
        Exportera arbetets tillstånd för verifiering
        
        Args:
            output_file: Sökväg för export
            
        Returns:
            Path till exporterad fil
        """
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.project_dir / f"workflow_state_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✓ Workflow-tillstånd exporterat till: {output_file}")
        return output_file


def main():
    """
    Huvudfunktion för att köra statusklassning
    
    ANVÄNDNING I CLAUDE CODE:
    
    1. Öppna detta projekt i Claude Code
    2. Säkerställ att SLU MVM MCP-server är konfigurerad
    3. Kör detta skript genom att be Claude:
       
       "Kör statusklassning för vattenförekomst X med EU_CD Y"
       
    4. Claude kommer automatiskt att:
       - Anropa MCP-servern för datahämtning
       - Analysera mätvärden
       - Klassificera status
       - Generera rapport
    """
    
    # Exempel på användning
    project_dir = Path(__file__).parent
    workflow = StatusklassningWorkflow(project_dir)
    
    print("\n" + "="*70)
    print("STATUSKLASSNING VATTENDRAG - MCP-INTEGRERAD WORKFLOW")
    print("="*70 + "\n")
    
    print("Denna workflow kräver MCP-integration i Claude Code.")
    print("Steg som kräver MCP kommer att markeras med ⚠️\n")
    
    # Exempel på workflow-körning
    print("Exempel på användning:\n")
    print("# Steg 1: Identifiera vattenförekomst")
    print('workflow.step1_identify_waterbody(')
    print('    eu_cd="SE123456-78901",')
    print('    name="Exempelån",')
    print('    coords_sweref99=(123456, 654321)')
    print(')\n')
    
    print("# Steg 2: Sök stationer (MCP)")
    print('workflow.step2_search_stations(coords=(123456, 654321), radius_km=5)\n')
    
    print("# Steg 3: Hämta data (MCP)")
    print('workflow.step3_fetch_water_chemistry(station_ids=["STA001", "STA002"])\n')
    
    print("# Steg 4-6: Analys, klassificering, rapportering")
    print('# ... (automatiseras av Claude Code)\n')
    
    print("="*70)
    print("\nFör att köra en fullständig statusklassning, be Claude:")
    print('"Utför statusklassning för [vattenförekomst] med MCP-integration"')
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
