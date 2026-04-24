from __future__ import annotations

import sqlite3
from pathlib import Path


class HistoryStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS run_history (
                    run_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    source_path_or_link TEXT NOT NULL,
                    files_detected INTEGER NOT NULL,
                    pdf_files_processed INTEGER NOT NULL,
                    successful_files INTEGER NOT NULL,
                    failed_files INTEGER NOT NULL,
                    output_excel_file_path TEXT NOT NULL
                )
                """
            )

    def save_run(self, run: dict) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO run_history (
                    run_id, timestamp, source_type, source_path_or_link,
                    files_detected, pdf_files_processed, successful_files,
                    failed_files, output_excel_file_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run["Run ID"],
                    run["Timestamp"],
                    run["Source Type"],
                    run["Source Path or Link"],
                    run["Number of files detected"],
                    run["Number of PDF files processed"],
                    run["Number of successful files"],
                    run["Number of failed files"],
                    run["Output Excel file path"],
                ),
            )

    def get_recent_runs(self, limit: int = 20) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT run_id, timestamp, source_type, source_path_or_link,
                       files_detected, pdf_files_processed, successful_files,
                       failed_files, output_excel_file_path
                FROM run_history
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            {
                "Run ID": row["run_id"],
                "Timestamp": row["timestamp"],
                "Source Type": row["source_type"],
                "Source Path or Link": row["source_path_or_link"],
                "Number of files detected": row["files_detected"],
                "Number of PDF files processed": row["pdf_files_processed"],
                "Number of successful files": row["successful_files"],
                "Number of failed files": row["failed_files"],
                "Output Excel file path": row["output_excel_file_path"],
            }
            for row in rows
        ]
