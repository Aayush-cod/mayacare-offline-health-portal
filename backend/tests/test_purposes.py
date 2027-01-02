def test_purpose_needs_its_document(client):
    assert client.get("/api/medicines/purposes").json()["atorvastatin"] == "Cholesterol"
    client.delete("/api/documents/01_visit_note_2026-02-10")
    assert "metformin" not in client.get("/api/medicines/purposes").json()
