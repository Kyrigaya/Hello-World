from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse


def validate_local_folder(path_str: str) -> tuple[bool, str | None]:
    if not path_str or not path_str.strip():
        return False, "Please provide a local folder path."

    path = Path(path_str).expanduser().resolve()
    if not path.exists():
        return False, "Invalid folder path: path does not exist."
    if not path.is_dir():
        return False, "Invalid folder path: path is not a directory."

    return True, None


def validate_cloud_link(link: str) -> tuple[bool, str | None]:
    if not link or not link.strip():
        return False, "Please provide a cloud folder/link."

    parsed = urlparse(link.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return False, "Invalid cloud link format. Provide a valid http(s) URL."

    return True, None
