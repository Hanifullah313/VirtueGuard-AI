import pandas as pd
import json
import pandas as pd
import json
import logging
import sys
import os
from src.parser.extractor import MedicalDataExtractor
from src.parser.schema import MedicalCapabilities
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def process_facility_reports(csv_path: str, output_path: str, limit: int = 5):
    """
    Reads facility reports from CSV, extracts medical capabilities, and saves to JSON.
    """
    try:
        # Load CSV
        logging.info(f"Reading CSV from {csv_path}")
        df = pd.read_csv(csv_path)
        
        # Initialize extractor
        extractor = MedicalDataExtractor()
        
        extracted_data = []
        
        # Iterate through rows
        count = 0
        for index, row in df.iterrows():
            if limit and count >= limit:
                break
                
            facility_name = row.get('name', 'Unknown Facility')
            
            # Combine relevant text fields for extraction
            text_parts = [
                str(row.get('specialties', '') or ''),
                str(row.get('procedure', '') or ''),
                str(row.get('equipment', '') or ''),
                str(row.get('capability', '') or ''),
                str(row.get('description', '') or ''),
                str(row.get('organizationDescription', '') or '')
            ]
            
            unstructured_text = " ".join([part for part in text_parts if part and part.lower() != 'nan'])
            
            if not unstructured_text.strip():
                logging.warning(f"No description found for {facility_name}, skipping.")
                continue
                
            logging.info(f"Extracting data for: {facility_name}")
            
            # Extract location data
            region = str(row.get('address_stateOrRegion', '') or row.get('address_region', '') or '')
            city = str(row.get('address_city', '') or '')

            try:
                capabilities: MedicalCapabilities = extractor.extract(facility_name, unstructured_text, region=region, city=city)
                extracted_data.append(capabilities.dict())
                count += 1
            except Exception as e:
                logging.error(f"Failed extraction for {facility_name}: {e}")
                
        # Save output
        logging.info(f"Saving extracted data to {output_path}")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(extracted_data, f, indent=4, ensure_ascii=False)
            
        logging.info("Extraction complete. Starting Analyst...")
        
        # Run Analyst
        from src.agents.analyst import MedicalAnalyst
        analyst = MedicalAnalyst(output_path)
        deserts = analyst.analyze_maternal_deserts("Western")
        report_path = "data/processed/medical_deserts_report.md"
        analyst.generate_report(deserts, report_path)
        logging.info(f"Analysis complete. Report saved to {report_path}")
        
    except FileNotFoundError:
        logging.error(f"CSV file not found at {csv_path}")
    except Exception as e:
        logging.error(f"An error occurred: {e}")

if __name__ == "__main__":
    process_facility_reports(
        csv_path="data/raw/Virtue Foundation Ghana v0.3 - Sheet1.csv",
        output_path="data/processed/extracted_capabilities.json",
        limit=5
    )
