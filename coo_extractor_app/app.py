from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.cloud_reader import check_cloud_link_access, collect_pdfs_from_cloud_link
from src.coo_parser import COOParser
from src.excel_writer import write_excel
from src.history_store import HistoryStore
from src.pdf_reader import PDFReadError, PasswordProtectedPDFError, extract_text_from_pdf
from src.validators import validate_cloud_link, validate_local_folder

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "data" / "outputs"
HISTORY_DB = BASE_DIR / "data" / "history" / "run_history.db"
CONFIG_FILE = BASE_DIR / "config" / "extraction_patterns.yaml"
TEMP_CLOUD_DIR = BASE_DIR / "data" / "tmp_cloud"


def discover_local_files(root: Path) -> list[Path]:
    return [path for path in root.rglob("*") if path.is_file()]


def process_files(
    files: list[Path],
    run_id: str,
    run_timestamp: str,
    source_type: str,
    source_value: str,
    parser: COOParser,
) -> tuple[list[dict], dict]:
    rows: list[dict] = []
    files_detected = len(files)
    pdf_processed = 0
    success = 0
    failed = 0

    for file_path in files:
        if file_path.suffix.lower() != ".pdf":
            rows.append(
                {
                    "Run ID": run_id,
                    "Run Timestamp": run_timestamp,
                    "Source Type": source_type,
                    "Source Path or Link": source_value,
                    "File Name": file_path.name,
                    "File Path or File URL": str(file_path),
                    "Processing Status": "Skipped - Not PDF",
                    "Error Message / Notes": "Skipped - Not PDF",
                }
            )
            continue

        pdf_processed += 1
        try:
            text, note = extract_text_from_pdf(file_path)
            if not text:
                failed += 1
                rows.append(
                    {
                        "Run ID": run_id,
                        "Run Timestamp": run_timestamp,
                        "Source Type": source_type,
                        "Source Path or Link": source_value,
                        "File Name": file_path.name,
                        "File Path or File URL": str(file_path),
                        "Processing Status": note or "Failed",
                        "Error Message / Notes": note or "Unknown text extraction error",
                    }
                )
                continue

            parsed_rows, parse_note = parser.parse(text)
            for parsed in parsed_rows:
                rows.append(
                    {
                        "Run ID": run_id,
                        "Run Timestamp": run_timestamp,
                        "Source Type": source_type,
                        "Source Path or Link": source_value,
                        "File Name": file_path.name,
                        "File Path or File URL": str(file_path),
                        "Exporter": parsed.get("Exporter", ""),
                        "Invoice No": parsed.get("Invoice No", ""),
                        "HS Code": parsed.get("HS Code", ""),
                        "Description of Goods": parsed.get("Description of Goods", ""),
                        "Country of Origin": parsed.get("Country of Origin", ""),
                        "Processing Status": "Success" if not parse_note else "Success with Notes",
                        "Error Message / Notes": parse_note or note or "",
                    }
                )
            success += 1
        except PasswordProtectedPDFError as exc:
            failed += 1
            rows.append(
                {
                    "Run ID": run_id,
                    "Run Timestamp": run_timestamp,
                    "Source Type": source_type,
                    "Source Path or Link": source_value,
                    "File Name": file_path.name,
                    "File Path or File URL": str(file_path),
                    "Processing Status": "Failed - Password Protected PDF",
                    "Error Message / Notes": str(exc),
                }
            )
        except PDFReadError as exc:
            failed += 1
            rows.append(
                {
                    "Run ID": run_id,
                    "Run Timestamp": run_timestamp,
                    "Source Type": source_type,
                    "Source Path or Link": source_value,
                    "File Name": file_path.name,
                    "File Path or File URL": str(file_path),
                    "Processing Status": "Failed",
                    "Error Message / Notes": str(exc),
                }
            )
        except Exception as exc:  # noqa: BLE001
            failed += 1
            rows.append(
                {
                    "Run ID": run_id,
                    "Run Timestamp": run_timestamp,
                    "Source Type": source_type,
                    "Source Path or Link": source_value,
                    "File Name": file_path.name,
                    "File Path or File URL": str(file_path),
                    "Processing Status": "Failed",
                    "Error Message / Notes": f"Unexpected parsing error: {exc}",
                }
            )

    summary = {
        "files_detected": files_detected,
        "pdf_processed": pdf_processed,
        "success": success,
        "failed": failed,
    }
    return rows, summary


def main() -> None:
    st.set_page_config(page_title="COO PDF Extractor", layout="wide")
    st.title("COO PDF Extractor")

    parser = COOParser(CONFIG_FILE)
    history_store = HistoryStore(HISTORY_DB)

    source_type = st.radio("Select Source Type", ["Local Folder", "Cloud Link"], horizontal=True)

    local_folder = st.text_input("Browse/select local folder path", value="")
    cloud_link = st.text_input("Paste cloud folder/link", value="")

    run_clicked = st.button("Run Extraction", type="primary")
    status_placeholder = st.empty()

    if run_clicked:
        run_id = str(uuid.uuid4())
        run_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        files: list[Path] = []
        pre_rows: list[dict] = []

        if source_type == "Local Folder":
            ok, err = validate_local_folder(local_folder)
            if not ok:
                st.error(err)
                st.stop()
            source_value = str(Path(local_folder).resolve())
            files = discover_local_files(Path(source_value))
        else:
            ok, err = validate_cloud_link(cloud_link)
            if not ok:
                st.error(err)
                st.stop()
            source_value = cloud_link.strip()

            access_ok, access_err = check_cloud_link_access(source_value)
            if not access_ok:
                st.error(access_err)
                st.stop()

            files, skipped = collect_pdfs_from_cloud_link(source_value, TEMP_CLOUD_DIR / run_id)
            for item in skipped:
                pre_rows.append(
                    {
                        "Run ID": run_id,
                        "Run Timestamp": run_timestamp,
                        "Source Type": source_type,
                        "Source Path or Link": source_value,
                        **item,
                    }
                )

        if not files and not pre_rows:
            st.warning("No files found in the selected source.")
            st.stop()

        status_placeholder.info("Processing files... please wait.")
        rows, summary = process_files(
            files=files,
            run_id=run_id,
            run_timestamp=run_timestamp,
            source_type=source_type,
            source_value=source_value,
            parser=parser,
        )
        all_rows = pre_rows + rows

        if summary["pdf_processed"] == 0:
            st.warning("No PDF files found.")

        out_name = f"coo_extraction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        output_path = OUTPUT_DIR / out_name
        write_excel(all_rows, output_path)

        history_store.save_run(
            {
                "Run ID": run_id,
                "Timestamp": run_timestamp,
                "Source Type": source_type,
                "Source Path or Link": source_value,
                "Number of files detected": summary["files_detected"] + len(pre_rows),
                "Number of PDF files processed": summary["pdf_processed"],
                "Number of successful files": summary["success"],
                "Number of failed files": summary["failed"],
                "Output Excel file path": str(output_path),
            }
        )

        status_placeholder.success("Run completed.")
        st.subheader("Processing status")
        st.dataframe(pd.DataFrame(all_rows), use_container_width=True)

        with output_path.open("rb") as fp:
            st.download_button(
                "Download Result Excel",
                data=fp.read(),
                file_name=output_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

        st.success(f"Output saved to: {output_path}")

    st.subheader("Run history")
    history = history_store.get_recent_runs()
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True)
    else:
        st.info("No run history yet.")


if __name__ == "__main__":
    main()
