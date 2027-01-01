"""Run a report the app has never seen through the real models, in a throwaway database."""
import tempfile
from pathlib import Path

import pymupdf

from app import config
from app.services import documents, medicines

REPORT = """CITY HEART CENTRE - Consultation
Seen on 14 December 2026
Name: Maya Example

Plan: Stop Atorvastatin. Begin Rosuvastatin 10 mg nightly.
Carry on with Losartan 50 mg every morning.
Sugar test (HbA1c): 6.7 %
"""

with tempfile.TemporaryDirectory() as folder:
    config.DB_PATH = Path(folder) / "try.db"
    config.CHROMA_DIR = Path(folder) / "chroma"
    pdf = pymupdf.open()
    pdf.new_page().insert_text((50, 60), REPORT)
    print(documents.ingest("unseen_report.pdf", pdf.tobytes()))
    for event in medicines.events():
        print(event["name"], event["action"], event["strength_mg"], repr(event["date"]), "|", event["quote"])