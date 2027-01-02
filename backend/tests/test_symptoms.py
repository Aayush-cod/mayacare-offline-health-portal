from app.services import symptoms


def test_symptom_answer_quotes_entry_and_latest_advice(client):
    client.post("/api/history", json={"category": "symptom", "text": "Mild muscle pain in my legs."})
    result = client.post("/api/chat", json={"question": "What did my doctor say about muscle pain?"}).json()
    own, advice = result["sources"]
    assert own["origin"] == "entered by Maya"
    assert advice["date"] == "2026-11-10" and "no clear cause" in advice["text"]
    assert "next visit" not in result["answer"] and "all medicines" not in result["answer"]


def test_other_questions_still_reach_the_model(client):
    assert symptoms.answer("Did amlodipine cause swelling?") is None
    assert symptoms.answer("What was my latest HbA1c?") is None
