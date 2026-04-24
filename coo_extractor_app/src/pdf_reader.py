from __future__ import annotations

from pathlib import Path

import fitz  # PyMuPDF


class PDFReadError(Exception):
    """Raised when a PDF cannot be read."""


class PasswordProtectedPDFError(PDFReadError):
    """Raised when a PDF is password-protected."""


def extract_text_from_pdf(pdf_path: Path) -> tuple[str, str | None]:
    """Extract text from a PDF file.

    Returns:
        tuple[text, note]
        note is non-None for non-fatal extraction notes.
    """
    try:
        doc = fitz.open(pdf_path)
    except Exception as exc:  # noqa: BLE001
        raise PDFReadError(f"Corrupted PDF or unsupported format: {exc}") from exc

    try:
        if doc.needs_pass:
            raise PasswordProtectedPDFError("Failed - Password Protected PDF")

        page_texts: list[str] = []
        for page in doc:
            page_texts.append(page.get_text("text"))

        text = "\n".join(page_texts).strip()
        if not text:
            return "", "OCR required - text not extractable"

        return text, None
    finally:
        doc.close()
