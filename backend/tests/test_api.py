import pytest
from app.rag import llm
from app.services import medicines


@pytest.mark.parametrize("name,mg,expected", [
    ("Metformin", 1000, "matches"), ("Metformin", 500, "different_strength"),
    ("Atorvastatin", 10, "different_strength"), ("Losartan", 50, "matches"),
    ("Amlodipine", 5, "stopped"), ("Azithromycin", 500, "short_course"),
    ("Paracetamol", 500, "not_found")])
def test_strips(client, name, mg, expected):
    r = client.post("/api/medicines/check", json={"name": name, "strength_mg": mg})
    assert r.json()["result"] == expected


def test_history_saves_and_updates(client):
    entry = {"category": "habit", "text": "Walks daily"}
    entry_id = client.post("/api/history", json=entry).json()["id"]
    client.put(f"/api/history/{entry_id}", json={**entry, "text": "Walks 30 minutes"})
    assert client.get("/api/history").json()[0]["text"] == "Walks 30 minutes"


def test_answer_without_citation_is_rejected(client, monkeypatch):
    monkeypatch.setattr(llm, "generate", lambda *a, **k: "You are fine.")
    r = client.post("/api/chat", json={"question": "Am I fine?"}).json()
    assert r["sources"] == [] and "couldn't find" in r["answer"]


def test_invented_quote_is_rejected():
    fake = {"name": "aspirin", "action": "start", "quote": "Aspirin 75 mg", "strength_mg": 75}
    assert not medicines.is_supported(fake, "Metformin 500 mg")


def test_unconfirmed_event_needs_review(client):
    event = {"name": "losartan", "action": "stop", "quote": "Losartan stopped"}
    from app import database
    with database.connect() as db:
        medicines.add_event(db, event, "new_note", "2026-12-20", False)
    assert medicines.check_strip("losartan", 50)["result"] == "needs_review"


def test_model_down_gives_503(client, monkeypatch):
    def down(*a, **k):
        raise llm.ModelUnavailable("off")
    monkeypatch.setattr(llm, "generate", down)
    assert client.post("/api/chat", json={"question": "HbA1c?"}).status_code == 503
