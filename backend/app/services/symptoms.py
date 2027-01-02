"""Symptom questions are answered by rule: her words and the documented advice, quoted."""
import re

from app.services import history, measurements, medicines

WORDS = r"\b(pain|weakness|swelling|dizz\w*|cough\w*|breathless\w*|rash|nausea)\b"


def answer(question: str) -> dict | None:
    words = re.findall(WORDS, question.lower())
    names_medicine = any(m["name"] in question.lower() for m in medicines.all_current())
    if not words or names_medicine:
        return None
    lines, sources = [], []

    def add(line: str, origin: str, label: str, date: str, text: str):
        number = len(sources) + 1
        sources.append({"number": number, "origin": origin, "label": label, "date": date, "text": text})
        lines.append(f'{line}: "{text}" [{number}]')

    for entry in history.list_all():
        if any(w in entry["text"].lower() for w in words):
            add("You wrote", "entered by Maya", entry["category"], entry["updated_at"][:10], entry["text"])
    for doc in reversed(measurements.documents()):  # newest advice first
        advice = [" ".join(a.split()) for a in re.findall(r"•\s*([^•]+?)(?=\n•|\nFollow-up|$)", doc["text"])]
        match = next((a for a in advice if any(w in a.lower() for w in words)), None)
        if match:
            add(f"Your documents say ({doc['date']})", "document", doc["id"], doc["date"], match)
            break
    if not sources:
        return None
    if all(s["origin"] != "document" for s in sources):
        lines.append("I found no advice about this in your documents.")
    lines.append("I can't tell what is causing this. Please tell your doctor or pharmacist.")
    return {"answer": "\n".join(lines), "sources": sources}
