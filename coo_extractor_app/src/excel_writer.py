from __future__ import annotations

from pathlib import Path

import pandas as pd

OUTPUT_COLUMNS = [
    "Run ID",
    "Run Timestamp",
    "Source Type",
    "Source Path or Link",
    "File Name",
    "File Path or File URL",
    "Exporter",
    "Invoice No",
    "HS Code",
    "Description of Goods",
    "Country of Origin",
    "Processing Status",
    "Error Message / Notes",
]


def write_excel(rows: list[dict], output_file: Path) -> Path:
    output_file.parent.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(rows)
    for col in OUTPUT_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[OUTPUT_COLUMNS]

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="COO_Extracted_Data", index=False)

        ws = writer.book["COO_Extracted_Data"]
        for idx, col_name in enumerate(OUTPUT_COLUMNS, start=1):
            cell = ws.cell(row=1, column=idx)
            cell.font = cell.font.copy(bold=True)
            ws.column_dimensions[cell.column_letter].width = max(18, len(col_name) + 2)

    return output_file
