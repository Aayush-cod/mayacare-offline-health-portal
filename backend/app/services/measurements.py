"""Read key values with fixed rules, so "latest" never depends on retrieval or the model."""
import re

from app import config, database

PATTERNS = {
    "HbA1c (%)": r"HbA1c\b[^\d]{0,12}(\d{1,2}\.\d)",
    "Blood pressure (mmHg)": r"Blood pressure[^\d]{0,12}(\d{2,3}/\d{2,3})",
    "Weight (kg)": r"Weight(?: and height)?\s+(\d{2,3}(?:\.\d)?) kg",
    "LDL cholesterol (mg/dL)": r"LDL cholesterol[^\d]{0,12}(\d{2,3})",
}


def documents():
    return database.query("SELECT id, date, text FROM documents WHERE date != '' ORDER BY date, id")


def series() -> dict:
    found = {name: {} for name in PATTERNS}
    for doc in documents():
        for name, pattern in PATTERNS.items():
            match = re.search(pattern, doc["text"])
            if match:  # one reading per date
                found[name][doc["date"]] = {"value": match.group(1), "date": doc["date"], "doc_id": doc["id"]}
    return {name: list(readings.values()) for name, readings in found.items()}


def next_visit() -> dict | None:
    for doc in reversed(documents()):
        match = re.search(r"Next visit (\d{4}-\d{2}-\d{2})", doc["text"])
        if match and match.group(1) >= config.TODAY.isoformat():
            return {"date": match.group(1), "doc_id": doc["id"]}
    return None


def allergies() -> dict | None:
    for doc in reversed(documents()):
        match = re.search(r"Allergies\s*\n\s*(.+)", doc["text"])
        if match:
            return {"text": match.group(1).strip(), "doc_id": doc["id"]}
    return None
