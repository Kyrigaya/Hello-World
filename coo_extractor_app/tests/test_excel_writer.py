from pathlib import Path

import pandas as pd

from src.excel_writer import write_excel


def test_excel_writer_creates_expected_sheet(tmp_path: Path) -> None:
    rows = [
        {
            "Run ID": "run-1",
            "Run Timestamp": "2026-04-24 10:00:00",
            "Source Type": "Local Folder",
            "Source Path or Link": "C:/sample",
            "File Name": "a.pdf",
            "File Path or File URL": "C:/sample/a.pdf",
            "Exporter": "ACME",
            "Invoice No": "INV-1",
            "HS Code": "6109.10",
            "Description of Goods": "T-Shirts",
            "Country of Origin": "Vietnam",
            "Processing Status": "Success",
            "Error Message / Notes": "",
        }
    ]

    out = tmp_path / "result.xlsx"
    write_excel(rows, out)

    assert out.exists()
    df = pd.read_excel(out, sheet_name="COO_Extracted_Data")
    assert len(df) == 1
    assert df.loc[0, "Exporter"] == "ACME"
