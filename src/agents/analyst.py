import json
import logging
from typing import List, Dict
import pandas as pd
from datetime import datetime

# Configure logging for traceability
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("TraceabilityLog")
file_handler = logging.FileHandler("trace_log.txt")
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
logger.addHandler(file_handler)

class MedicalAnalyst:
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.raw_data = self._load_data()

    def _load_data(self) -> List[Dict]:
        try:
            with open(self.data_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Data file not found: {self.data_path}")
            return []

    def analyze_maternal_deserts(self, region_filter: str = "Western") -> List[Dict]:
        """
        Identifies facilities claiming maternal care but lacking resources (Midwife/Ultrasound).
        """
        deserts = []
        logger.info(f"Starting analysis for region: {region_filter}")

        for facility in self.raw_data:
            name = facility.get("facility_name", "Unknown")
            location = facility.get("location", {})
            region = location.get("region") or ""
            
            # Step 1: Filter by Region
            if region_filter.lower() not in region.lower() and region_filter.lower() != "all":
                continue

            logger.info(f"Analyzing Facility: {name} | Region: {region}")

            # Step 2: Check for Maternal Care Claims
            procedures = [p['name'] for p in facility.get('procedures', [])]
            has_maternal_claim = any(p in ["Maternity Care", "Child Delivery", "Antenatal Care", "Caesarean Section"] for p in procedures)
            
            # Hybrid check: also check raw extracted text if available (implicit in keywords found)
            # In this rule-based extraction, presence in procedures means a keyword was found.
            
            if not has_maternal_claim:
                logger.info(f"  -> No maternal care claim found. Skipping.")
                continue

            logger.info(f"  -> Maternal care claim FOUND.")

            # Step 3: Verify Resources (Ultrasound, Midwife)
            equipment = [e['name'] for e in facility.get('equipment', []) if e.get('status') == 'Functional']
            staffing = [s['role'] for s in facility.get('staffing', [])]
            
            has_ultrasound = "Ultrasound Machine" in equipment
            has_midwife = "Midwife" in staffing
            
            logger.info(f"  -> Resources: Ultrasound={has_ultrasound}, Midwife={has_midwife}")

            # Step 4: Identify Desert
            if not has_ultrasound or not has_midwife:
                missing = []
                if not has_ultrasound: missing.append("Ultrasound")
                if not has_midwife: missing.append("Midwife")
                
                logger.warning(f"  -> FLAG: Medical Desert Identified! Missing: {', '.join(missing)}")
                
                deserts.append({
                    "facility_name": name,
                    "region": region,
                    "city": location.get("city"),
                    "claim": "Maternal Care / Delivery",
                    "missing_resources": missing,
                    "citation": f"Extracted from facility report for {name}"
                })
            else:
                logger.info(f"  -> Facility is well-resourced for maternal care.")

        return deserts

    def generate_report(self, deserts: List[Dict], output_path: str):
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# Maternal Care Deserts Report\n\n")
            f.write(f"**Region Analyzed**: Western Region\n")
            f.write(f"**Date**: {datetime.now().strftime('%Y-%m-%d')}\n\n")
            
            if not deserts:
                f.write("No medical deserts identified based on current criteria.\n")
                return

            f.write("| Facility Name | City | Missing Resources | Citation |\n")
            f.write("|---|---|---|---|\n")
            for d in deserts:
                f.write(f"| {d['facility_name']} | {d.get('city', 'Unknown')} | {', '.join(d['missing_resources'])} | {d['citation']} |\n")
            
            f.write("\n\n## Analysis Summary\n")
            f.write(f"Total Facilities Analyzed: {len(self.raw_data)}\n")
            f.write(f"Total Deserts Identified: {len(deserts)}\n")

        logger.info(f"Report generated at {output_path}")

if __name__ == "__main__":
    # Test run
    analyst = MedicalAnalyst("data/processed/extracted_capabilities.json")
    deserts = analyst.analyze_maternal_deserts("Western")
    analyst.generate_report(deserts, "data/processed/medical_deserts_report.md")
