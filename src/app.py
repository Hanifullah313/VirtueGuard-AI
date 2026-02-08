import streamlit as st
import pandas as pd
import json
import os
import plotly.express as px
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.agents.orchestrator import process_facility_reports
from src.agents.analyst import MedicalAnalyst

st.set_page_config(page_title="Medical Desert Agent", layout="wide")

st.title("🏥 Medical Desert Identification Agent")
st.markdown("Analyze facility reports to identify gaps in healthcare infrastructure and services.")

# Sidebar
st.sidebar.header("Configuration")
data_file = st.sidebar.text_input("Data File Path", "data/raw/Virtue Foundation Ghana v0.3 - Sheet1.csv")
limit = st.sidebar.slider("Number of Rows to Process", 5, 1000, 20)

if st.sidebar.button("Run Extraction & Analysis"):
    with st.spinner("Extracting data... This may take a moment."):
        # Create output directory if not exists
        os.makedirs("data/processed", exist_ok=True)
        
        # Run Orchestrator
        output_path = "data/processed/extracted_capabilities.json"
        
        # Run extraction
        # We need to adapt the orchestrator to be callable or run it here
        try:
            process_facility_reports(data_file, output_path, limit)
            st.success("Extraction Complete!")
        except Exception as e:
            st.error(f"Error during extraction: {e}")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Medical Deserts", "Raw Data", "Traceability"])

# Load Data
output_path = "data/processed/extracted_capabilities.json"
if os.path.exists(output_path):
    with open(output_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    analyst = MedicalAnalyst(output_path)
    deserts = analyst.analyze_maternal_deserts("Western") # Default analysis
    
    with tab1:
        st.header("Operational Overview")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Facilities Analyzed", len(data))
        col2.metric("Maternal Deserts Identified", len(deserts))
        
        # Count functional equipment
        total_equipment = sum([len([e for e in d.get('equipment', []) if e.get('status') == 'Functional']) for d in data])
        col3.metric("Functional Equipment Count", total_equipment)
        
        # Region Chart
        regions = [d.get('location', {}).get('region', 'Unknown') for d in data]
        region_counts = pd.Series(regions).value_counts().reset_index()
        region_counts.columns = ['Region', 'Count']
        fig = px.bar(region_counts, x='Region', y='Count', title="Facilities by Region")
        st.plotly_chart(fig)

    with tab2:
        st.header("Maternal Care Deserts")
        region_filter = st.selectbox("Filter by Region", ["Western", "Ashanti", "Greater Accra", "Central", "All"], index=0)
        
        filtered_deserts = analyst.analyze_maternal_deserts(region_filter if region_filter != "All" else "")
        
        if filtered_deserts:
            st.error(f"Found {len(filtered_deserts)} facilities claiming maternal care but missing resources.")
            
            desert_df = pd.DataFrame(filtered_deserts)
            st.dataframe(desert_df[['facility_name', 'city', 'missing_resources', 'citation']])
        else:
            st.success("No medical deserts identified in this region based on current criteria.")

    with tab3:
        st.header("Extracted Capabilities")
        # Flatten data for display
        flat_data = []
        for item in data:
            flat_data.append({
                "Name": item['facility_name'],
                "Region": item.get('location', {}).get('region'),
                "City": item.get('location', {}).get('city'),
                "Equipment Count": len(item.get('equipment', [])),
                "Staff Count": len(item.get('staffing', []))
            })
        st.dataframe(pd.DataFrame(flat_data))

    with tab4:
        st.header("Logic Traceability Log")
        trace_path = "trace_log.txt"
        if os.path.exists(trace_path):
            with open(trace_path, 'r') as f:
                log_content = f.read()
            st.text_area("Trace Log", log_content, height=400)
        else:
            st.warning("No trace log found.")
else:
    st.info("No data found. Click 'Run Extraction & Analysis' to start.")
