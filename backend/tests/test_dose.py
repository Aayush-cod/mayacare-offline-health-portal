from app.services import chat


def test_dose_answer_keeps_each_source_separate(client):
    result = chat.answer("What dose of metformin is in my latest record?")
    latest, reported = result["sources"]
    assert latest["date"] == "2026-05-12" and "1000 mg" in latest["text"]
    assert reported["date"] == "2026-07-19" and "500 mg" in reported["text"]


def test_why_questions_still_go_to_the_model(client):
    assert chat.medicine_answer("Why was amlodipine stopped?") is None