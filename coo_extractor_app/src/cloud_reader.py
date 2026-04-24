from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse

import requests


def check_cloud_link_access(link: str, timeout: int = 10) -> tuple[bool, str | None]:
    try:
        response = requests.head(link, allow_redirects=True, timeout=timeout)
    except requests.RequestException:
        return False, "Authentication required or link inaccessible"

    if response.status_code in {401, 403}:
        return False, "Authentication required or link inaccessible"
    if response.status_code >= 400:
        return False, f"Cloud link inaccessible (HTTP {response.status_code})"

    return True, None


def collect_pdfs_from_cloud_link(link: str, download_dir: Path) -> tuple[list[Path], list[dict]]:
    """Best-effort support for direct links to PDF files.

    If the link points to a directory listing requiring API/auth, returns no files and note.
    """
    download_dir.mkdir(parents=True, exist_ok=True)
    parsed = urlparse(link)
    inferred_name = Path(parsed.path).name or "downloaded.pdf"

    skipped: list[dict] = []
    if not inferred_name.lower().endswith(".pdf"):
        skipped.append(
            {
                "File Name": inferred_name,
                "File Path or File URL": link,
                "Processing Status": "Skipped - Not PDF",
                "Error Message / Notes": "Cloud link did not point to a direct PDF file.",
            }
        )
        return [], skipped

    safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", inferred_name)
    destination = download_dir / safe_name

    try:
        resp = requests.get(link, timeout=20)
        if resp.status_code in {401, 403}:
            return [], [
                {
                    "File Name": inferred_name,
                    "File Path or File URL": link,
                    "Processing Status": "Failed",
                    "Error Message / Notes": "Authentication required or link inaccessible",
                }
            ]
        resp.raise_for_status()
        destination.write_bytes(resp.content)
    except requests.RequestException:
        return [], [
            {
                "File Name": inferred_name,
                "File Path or File URL": link,
                "Processing Status": "Failed",
                "Error Message / Notes": "Authentication required or link inaccessible",
            }
        ]

    return [destination], skipped
