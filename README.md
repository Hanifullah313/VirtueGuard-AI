# Medical Data Extraction Agent

This project analyzes unstructured facility reports from Ghana to extract medical capabilities using an LLM.

## Setup

1.  **Install Python**: Ensure Python 3.8+ is installed.
2.  **Install Dependencies**:
3.  **API Key**:
    The system now uses Google's Gemini Flash model. Ensure you have the `google-generativeai` package installed.
    The API key has been configured in the extractor.

## Usage

### Interactive Dashboard (Recommended)

```bash
streamlit run src/app.py
```

The script will read `data/raw/Virtue Foundation Ghana v0.3 - Sheet1.csv` and output:
1.  **Extracted Data**: `data/processed/extracted_capabilities.json`
2.  **Analysis Report**: `data/processed/medical_deserts_report.md` (Identifies Maternal Care Deserts in the Western Region)
3.  **Traceability Log**: `trace_log.txt` (Logs the decision-making process for each facility)

## Interactive Dashboard (UI)

To visualize the results and interact with the data:

```bash
streamlit run src/app.py
```

This will launch a web interface where you can:
-   Run extraction on different datasets.
-   Filter medical deserts by region.
-   View raw data and traceability logs.

## Configuration

You can adjust the limit of processed rows in the UI sidebar or in `src/agents/orchestrator.py`.
