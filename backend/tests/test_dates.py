import pytest

from app import database
from app.rag.documents import find_date
from app.services import medicines


@pytest.mark.parametrize("text,expected", [
    ("Date: 2026-11-10", "2026-11-10"), ("Seen on 14 December 2026", "2026-12-14"),
    ("Visit date: December 14, 2026", "2026-12-14"), ("Next visit 2027-02-09", ""),
    ("Date of birth: 1974-01-01", "")])
def test_find_date(text, expected):
    assert find_date(text) == expected


def test_undated_event_needs_a_date_before_confirming(client):
    with database.connect() as db:
        db.execute("INSERT INTO documents VALUES('new', '', 'x', 'y')")
        medicines.add_event(db, {"name": "rosuvastatin", "action": "start", "quote": "q"}, "new", "", False)
    event_id = medicines.events("rosuvastatin")[0]["id"]
    url = f"/api/medicines/events/{event_id}/confirm"
    assert client.post(url).status_code == 409
    assert client.put("/api/documents/new/date?report_date=2026-12-14").status_code == 200
    assert client.post(url).status_code == 200
