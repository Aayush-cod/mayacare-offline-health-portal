import re
from datetime import datetime

import pymupdf

from app import config


def extract_text(data: bytes) -> str:
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        return "\n".join(page.get_text() for page in pdf).strip()


LABELS = r"(?:Date\s*:|Seen on|Visit date\s*:?|Collected(?: on)?\s*:?|Discharged)"
FORMATS = {r"\d{4}-\d{2}-\d{2}": "%Y-%m-%d", r"\d{1,2} [A-Za-z]+ \d{4}": "%d %B %Y",
           r"[A-Za-z]+ \d{1,2}, \d{4}": "%B %d, %Y"}


def find_date(text: str) -> str:
    """Return the report date as YYYY-MM-DD, or "" so that Maya can enter it."""
    for pattern, date_format in FORMATS.items():
        for value in re.findall(rf"{LABELS}\s*({pattern})", text, re.IGNORECASE):
            try:
                found = datetime.strptime(value, date_format).date()
            except ValueError:
                continue
            if found <= config.TODAY:
                return found.isoformat()
    return ""


def chunk(text: str, size: int = 700, overlap: int = 2) -> list[str]:
    chunks, current = [], []
    for line in text.splitlines():
        if current and len("\n".join(current + [line])) > size:
            chunks.append("\n".join(current))
            current = current[-overlap:]
        current.append(line)
    return chunks + ["\n".join(current)] if current else chunks
