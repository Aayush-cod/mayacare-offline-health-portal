def test_visit_instructions_and_own_questions(client):
    visit = client.get("/api/summary").json()["next_visit"]
    assert "8 hours" in visit["instructions"] and len(visit["advice"]) == 3
    new_id = client.post("/api/questions", json={"text": "Can I fast with my tablets?"}).json()["id"]
    assert len(client.get("/api/questions").json()) == 1
    client.delete(f"/api/questions/{new_id}")
    assert client.get("/api/questions").json() == []
