"""What each medicine is for, only as far as Maya's documents show it."""
import re

from app import database
from app.services import medicines

# (label, supporting document), read by hand from the documents
REVIEWED = {"metformin": ("Type 2 diabetes", "01_visit_note_2026-02-10"),
            "amlodipine": ("High blood pressure", "01_visit_note_2026-02-10"),
            "losartan": ("Blood pressure (it replaced amlodipine)", "05_visit_note_2026-05-12"),
            "atorvastatin": ("Cholesterol", "03_prescription_2026-02-24"),
            "azithromycin": ("Chest infection", "07_discharge_summary_2026-07-19")}
STATED = r"\bfor (cholesterol|blood pressure|diabetes|blood sugar|infection|pain|thyroid)\b"


def all_purposes() -> dict:
    present = {d["id"] for d in database.query("SELECT id FROM documents")}
    found = {name: label for name, (label, doc_id) in REVIEWED.items() if doc_id in present}
    for event in medicines.events():
        if match := re.search(STATED, event["quote"], re.I):
            found.setdefault(event["name"], match.group(1).capitalize())
    return found
