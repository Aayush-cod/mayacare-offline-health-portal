from app.services import explain


def test_marks_follow_the_report(client):
    may = explain.answer("explain my lab report of 12 May")["answer"]
    high, rest = may.split("Marked low")
    assert "HbA1c" in high and "was 8.1 before" in high
    assert "Total cholesterol" not in high and "Total cholesterol" in rest
    feb = explain.answer("explain my lab report of 10 February")["answer"]
    assert "albumin" not in feb.split("Marked low")[0]
