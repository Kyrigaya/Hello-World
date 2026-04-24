from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


class COOParser:
    def __init__(self, config_path: Path) -> None:
        with config_path.open("r", encoding="utf-8") as fp:
            self.config = yaml.safe_load(fp)

        self.patterns: dict[str, list[str]] = self.config.get("patterns", {})
        self.item_patterns: dict[str, list[str]] = self.config.get("item_patterns", {})
        self.delimiter: str = self.config.get("settings", {}).get("concatenate_delimiter", "; ")

    @staticmethod
    def normalize_text(text: str) -> str:
        cleaned = text.replace("\r", "\n")
        cleaned = re.sub(r"\u00a0", " ", cleaned)
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        return cleaned.strip()

    def _extract_first(self, text: str, key: str) -> str:
        for pattern in self.patterns.get(key, []):
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return ""

    def _extract_all(self, text: str, key: str) -> list[str]:
        results: list[str] = []
        for pattern in self.patterns.get(key, []):
            matches = re.findall(pattern, text)
            for match in matches:
                value = match.strip() if isinstance(match, str) else str(match).strip()
                if value and value not in results:
                    results.append(value)
        return results

    def _extract_item_rows(self, text: str) -> list[dict[str, str]]:
        for pattern in self.item_patterns.get("item_line", []):
            matches = re.findall(pattern, text)
            if matches:
                return [
                    {
                        "HS Code": hs_code.strip(),
                        "Description of Goods": description.strip(),
                    }
                    for _, hs_code, description in matches
                ]
        return []

    def parse(self, text: str) -> tuple[list[dict[str, Any]], str | None]:
        normalized = self.normalize_text(text)

        exporter = self._extract_first(normalized, "exporter")
        invoice_no = self._extract_first(normalized, "invoice_no")
        country_of_origin = self._extract_first(normalized, "country_of_origin")

        notes: list[str] = []
        if not exporter:
            notes.append("Missing field: Exporter")
        if not invoice_no:
            notes.append("Missing field: Invoice No")
        if not country_of_origin:
            notes.append("Missing field: Country of Origin")

        item_rows = self._extract_item_rows(normalized)
        if item_rows:
            rows = []
            for item in item_rows:
                row = {
                    "Exporter": exporter,
                    "Invoice No": invoice_no,
                    "HS Code": item.get("HS Code", ""),
                    "Description of Goods": item.get("Description of Goods", ""),
                    "Country of Origin": country_of_origin,
                }
                if not row["HS Code"]:
                    notes.append("Missing field: HS Code")
                if not row["Description of Goods"]:
                    notes.append("Missing field: Description of Goods")
                rows.append(row)
            note_text = self.delimiter.join(sorted(set(notes))) if notes else None
            return rows, note_text

        hs_codes = self._extract_all(normalized, "hs_code")
        descriptions = self._extract_all(normalized, "description_of_goods")

        if not hs_codes:
            notes.append("Missing field: HS Code")
        if not descriptions:
            notes.append("Missing field: Description of Goods")

        row = {
            "Exporter": exporter,
            "Invoice No": invoice_no,
            "HS Code": self.delimiter.join(hs_codes),
            "Description of Goods": self.delimiter.join(descriptions),
            "Country of Origin": country_of_origin,
        }
        note_text = self.delimiter.join(sorted(set(notes))) if notes else None
        return [row], note_text
