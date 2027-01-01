import re
from app import config
from app.rag import augmentation, llm, retriever
from app.services import history, medicines, measurements

NOT_FOUND = "I couldn't find that in your documents or history. Please ask your doctor."


def gather(question: str) -> list[dict]:
    def source(origin, label, date, text):
        return {"origin": origin, "label": label, "date": date, "text": text}

    found = [source("document", c["doc_id"], c["date"], c["text"]) for c in retriever.retrieve(question)]
    for name, readings in measurements.series().items():
        for i, r in enumerate(reversed(readings[-3:])):
            rank = "LATEST" if i == 0 else "earlier"
            found.append(source("document", r["doc_id"], r["date"], f"{rank} {name}: {r['value']}"))
    for record in medicines.all_current():
        for e in filter(None, [record["latest"], *record["conflicts"]]):
            note = " (as told by patient, not checked)" if e["patient_reported"] else ""
            found.append(source("document", e["doc_id"], e["date"], f"{e['name']}: {e['quote']}{note}"))
    for h in history.list_all():
        found.append(source("entered by Maya", h["category"], h["updated_at"][:10], h["text"]))
    return found



DOSE_WORDS = r"\b(dose|dosage|how much|how many|mg|take|taking)\b"


def medicine_answer(question: str) -> dict | None:
    """Dose questions are answered from the records by rule, never written by the model."""
    text = question.lower()
    records = [r for r in medicines.all_current() if r["name"] in text]
    if not records or not re.search(DOSE_WORDS, text):
        return None
    lines, sources = [], []

    def add(label: str, e: dict):
        number = len(sources) + 1
        sources.append({"number": number, "origin": "document", "label": e["doc_id"],
                        "date": e["date"], "text": e["quote"]})
        lines.append(f'{label} ({e["date"]}): "{e["quote"]}" [{number}]')

    for record in records:
        if record["latest"]:
            add("Latest clinician record", record["latest"])
        for e in record["conflicts"]:
            add("Different, as told by you and not checked", e)
        for e in record["pending"]:
            add("Not yet confirmed", e)
    lines.append("Please confirm with your doctor or pharmacist before changing what you take.")
    return {"answer": "\n".join(lines), "sources": sources}


def answer(question: str) -> dict:
    if ready := medicine_answer(question):
        return ready
    sources = gather(question)
    reply = llm.generate(augmentation.SYSTEM, augmentation.build(question, sources, config.TODAY.isoformat()))
    groups = re.findall(r"\[([\d,\s]+)\]", reply)
    cited = sorted({int(n) for g in groups for n in re.findall(r"\d+", g) if 0 < int(n) <= len(sources)})
    if "NOT_FOUND" in reply or not cited:  # no citation, no answer
        return {"answer": NOT_FOUND, "sources": []}
    return {"answer": reply, "sources": [{"number": n, **sources[n - 1]} for n in cited]}


def to_english(transcript: str) -> str:
    return llm.generate("Translate this Nepali-English speech into English. Keep medicine names, "
                        "numbers, units and negations exactly. Output only the translation. Do not answer it.", transcript)
