from __future__ import annotations

import base64
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from xml.etree import ElementTree

from fastapi import UploadFile


ROOT_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = ROOT_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class SavedUpload:
    filename: str
    path: str
    content_type: str
    size: int
    extracted_text: Optional[str] = None
    data_url: Optional[str] = None


def sanitize_filename(filename: str) -> str:
    cleaned = re.sub(r"[^\w\-.()\u4e00-\u9fff]+", "_", filename)
    return cleaned[:120] or "upload.bin"


async def save_upload(upload: UploadFile) -> SavedUpload:
    data = await upload.read()
    filename = sanitize_filename(upload.filename or "upload.bin")
    destination = UPLOAD_DIR / filename
    destination.write_bytes(data)

    extracted_text = extract_text(destination)
    data_url = build_data_url(destination, upload.content_type or "application/octet-stream")

    return SavedUpload(
        filename=filename,
        path=str(destination),
        content_type=upload.content_type or "application/octet-stream",
        size=len(data),
        extracted_text=extracted_text,
        data_url=data_url,
    )


def build_data_url(path: Path, content_type: str) -> Optional[str]:
    if not content_type.startswith("image/"):
        return None

    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    return f"data:{content_type};base64,{encoded}"


def extract_text(path: Path) -> Optional[str]:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".csv", ".json"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".docx":
        return extract_docx_text(path)
    return None


def extract_docx_text(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            xml_bytes = archive.read("word/document.xml")
        root = ElementTree.fromstring(xml_bytes)
        texts = [node.text for node in root.iter() if node.text]
        return "\n".join(texts)
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError):
        return ""
