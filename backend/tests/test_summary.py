def test_latest_values_come_from_the_newest_report(client):
    data = client.get("/api/summary").json()
    latest = {name: readings[-1]["value"] for name, readings in data["measurements"].items()}
    assert latest == {"HbA1c (%)": "6.8", "Blood pressure (mmHg)": "126/78",
                      "Weight (kg)": "67", "LDL cholesterol (mg/dL)": "109"}
    assert [r["value"] for r in data["measurements"]["HbA1c (%)"]] == ["8.1", "7.2", "6.8"]
    assert data["next_visit"]["date"] == "2027-02-09"
    assert data["allergies"]["text"].startswith("Penicillin")
