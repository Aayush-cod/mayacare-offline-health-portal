from app.rag import augmentation


def test_old_advice_about_a_stopped_medicine_is_marked(client):
    old = {"origin": "document", "label": "prescription", "date": "2026-02-24",
           "text": "Keep taking Amlodipine."}
    new = {**old, "date": "2026-11-10"}
    assert "OUTDATED" in augmentation.build("q", [old], "2026-12-28")
    assert "OUTDATED" not in augmentation.build("q", [new], "2026-12-28")


def test_history_uses_the_app_date(client):
    client.post("/api/history", json={"category": "symptom", "text": "Sore legs"})
    assert client.get("/api/history").json()[0]["updated_at"] == "2026-12-28"
