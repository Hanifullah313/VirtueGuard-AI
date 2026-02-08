from .schema import MedicalCapabilities, Status, Equipment, Staffing, Procedure, SuspiciousClaim, Infrastructure, InfrastructureType, Location
import google.generativeai as genai
import json
import os
from typing import Optional

class MedicalDataExtractor:
    def __init__(self, api_key: str = None):
        # Configure Gemini
        key = api_key or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise ValueError("Google API Key not found. Please set GOOGLE_API_KEY in .env file.")
            
        genai.configure(api_key=key)
        self.model = genai.GenerativeModel('gemini-1.5-flash',
            generation_config={"response_mime_type": "application/json"})

    def extract(self, facility_name: str, unstructured_text: str, region: Optional[str] = None, city: Optional[str] = None) -> MedicalCapabilities:
        prompt = f"""
        You are an expert Medical Data Auditor for the Virtue Foundation.
        Goal: Transform messy, unstructured facility reports from Ghana into high-fidelity structured data.
        
        Facility Name: {facility_name}
        Location Context: Region={region}, City={city}
        
        Report Text:
        "{unstructured_text}"
        
        Rules for Extraction:
        1. Analyze Context: 
           - 'The X-ray is gathering dust/not in use' -> Status: Broken.
           - 'Patients are sent to the capital for surgery' -> Procedure Status: Absent/Missing.
        2. Identify Staff: 
           - Extract specific numbers (e.g., '2 Surgeons'). 
           - If vague, use 'Present' (count=None).
        3. Infrastructure Check: 
           - Pay close attention to Water (borehole, running) and Electricity (generator, mains).
           - If intermittent, record specific limitations in description.
        4. Flag Anomalies: 
           - If a facility claims a service (e.g. Maternity) but has no corresponding staff (Midwives) or equipment (Ultrasound), add a SuspiciousClaim.
        
        Output Schema (JSON):
        {{
            "facility_name": "{facility_name}",
            "location": {{ "region": "{region or ''}", "city": "{city or ''}" }},
            "equipment": [ {{ "name": "...", "status": "Functional|Broken|Missing|Unknown", "count": 1, "description": "..." }} ],
            "staffing": [ {{ "role": "...", "count": 1, "expertise": "..." }} ],
            "procedures": [ {{ "name": "...", "status": "Functional|Broken|Missing|Unknown" }} ],
            "infrastructure": [ {{ "type": "Power|Water|Sanitation|Other", "status": "...", "description": "..." }} ],
            "suspicious_claims": [ {{ "claim": "...", "reason": "..." }} ]
        }}
        """

        try:
            response = self.model.generate_content(prompt)
            data = json.loads(response.text)
            # Ensure location is correctly structure if model hallucinates or omits
            if 'location' not in data or not data['location']:
                 data['location'] = {"region": region, "city": city}
            
            return MedicalCapabilities(**data)
        except Exception as e:
            print(f"Error extracting for {facility_name}: {e}")
            # Fallback to empty or rule-based? For now, return empty safely.
            return MedicalCapabilities(
                facility_name=facility_name,
                location=Location(region=region, city=city)
            )
