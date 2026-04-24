# COO PDF Extractor Local App

A local Windows-friendly web application that scans COO (Certificate of Origin) PDF files, extracts fixed-format fields, and exports a single timestamped Excel output per run.

## Features
- Simple local web UI (Streamlit)
- Input support for:
  - Local folder path (recursive scan)
  - Cloud link (best effort for direct downloadable PDF links)
- Extracts:
  - Exporter
  - Invoice No
  - HS Code
  - Description of Goods
  - Country of Origin
- Handles multiple goods/items per file where possible
- Generates one Excel file per run:
  - `coo_extraction_YYYYMMDD_HHMMSS.xlsx`
- Stores run history locally in SQLite
- Graceful error handling for common PDF and source issues

## Project Structure

```text
coo_extractor_app/
  app.py
  requirements.txt
  config/
    extraction_patterns.yaml
  src/
    pdf_reader.py
    coo_parser.py
    excel_writer.py
    history_store.py
    cloud_reader.py
    validators.py
  data/
    outputs/
    history/
  tests/
    test_parser.py
    test_excel_writer.py
```

## Installation (Windows)
1. Install Python 3.10+.
2. Open PowerShell in the repository root.
3. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   pip install -r coo_extractor_app/requirements.txt
   ```

## Run the App
From repository root:

```powershell
streamlit run coo_extractor_app/app.py
```

The app opens in your default browser.

## How to Use
1. Choose **Source Type**:
   - **Local Folder**: paste a local folder path.
   - **Cloud Link**: paste a direct downloadable PDF link (best effort).
2. Click **Run Extraction**.
3. Review the processing table.
4. Download the generated Excel file from the app.
5. Check **Run history** at the bottom.

## Output and History Locations
- Excel output files:
  - `coo_extractor_app/data/outputs/`
- Run history SQLite database:
  - `coo_extractor_app/data/history/run_history.db`

## Adjust Extraction Patterns
To tune rule-based parsing for your fixed COO format, edit:

- `coo_extractor_app/config/extraction_patterns.yaml`

You can adjust regex patterns for:
- Exporter
- Invoice No
- HS Code
- Description of Goods
- Country of Origin
- Item-level extraction lines

## Cloud Link Handling Notes
Cloud link processing is implemented as best effort:
- Works for direct downloadable PDF links.
- If authentication/login is needed or access is denied, app reports:
  - `Authentication required or link inaccessible`

## Known Limitations
- OCR is **not included by default**.
- Image-only/scanned PDFs are marked:
  - `OCR required - text not extractable`
- Complex cloud folder traversal APIs (Google Drive/SharePoint with auth workflows) are not implemented in MVP.

## Run Tests
```powershell
pytest -q
```

