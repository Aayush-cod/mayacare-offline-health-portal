from app.rag import llm


def test_open_then_delete_a_document(client):
    url = "/api/documents/10_visit_note_2026-11-10"
    assert client.get(url + "/file").content.startswith(b"%PDF")
    assert client.delete(url).status_code == 204
    assert client.get(url + "/file").status_code == 404
    assert client.get("/api/summary").json()["next_visit"] is None


def test_answers_have_no_source_numbers(client, monkeypatch):
    monkeypatch.setattr(llm, "generate", lambda *a, **k: "Seen on 2026-11-10 [1][2].")
    r = client.post("/api/chat", json={"question": "How am I doing?"}).json()
    assert r["answer"] == "Seen on 10 November 2026."


def test_follow_up_rewrites_the_last_answer(client, monkeypatch):
    monkeypatch.setattr(llm, "generate", lambda *a, **k: "Your sugar test was 6.8.")
    body = {"question": "Make that simpler", "previous": "HbA1c was 6.8 %."}
    assert client.post("/api/chat", json=body).json()["followup"]
