from app.rag import llm
from app.services import explain


def test_summary_uses_the_document_asked_for(client):
    result = explain.answer("can u tell the summary of my lab report in 10 feb 2026")
    assert result["sources"][0]["label"] == "02_lab_report_2026-02-10"


def test_invented_number_is_not_shown(client, monkeypatch):
    monkeypatch.setattr(llm, "generate", lambda *a, **k: "Your HbA1c was 9.9 %.")
    result = explain.answer("explain my latest visit note")
    assert "9.9" not in result["answer"] and "reliably" in result["answer"]


def test_ordinary_questions_are_left_alone(client):
    assert explain.answer("What did the eye check find?") is None
    assert explain.answer("Explain what HbA1c is") is None
