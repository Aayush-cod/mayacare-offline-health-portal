import re
from app import config
from app.rag import augmentation, llm, retriever
from app.services import history, medicines

NOT_FOUND = "I couldn't find that in your documents or history. Please ask your doctor."


def gather(question: str) -> list[dict]:
    def source(origin, label, date, text):
        return {"origin": origin, "label": label, "date": date, "text": text}

    found = [source("document", c["doc_id"], c["date"], c["text"]) for c in retriever.retrieve(question)]
    for record in medicines.all_current():
        for e in filter(None, [record["latest"], *record["conflicts"]]):
            note = " (as told by patient, not checked)" if e["patient_reported"] else ""
            found.append(source("document", e["doc_id"], e["date"], f"{e['name']}: {e['quote']}{note}"))
    for h in history.list_all():
        found.append(source("entered by Maya", h["category"], h["updated_at"][:10], h["text"]))
    return found


def answer(question: str) -> dict:
    sources = gather(question)
    reply = llm.generate(augmentation.SYSTEM, augmentation.build(question, sources, config.TODAY.isoformat()))
    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", reply) if 0 < int(n) <= len(sources)})
    if "NOT_FOUND" in reply or not cited:  # no citation, no answer
        return {"answer": NOT_FOUND, "sources": []}
    return {"answer": reply, "sources": [{"number": n, **sources[n - 1]} for n in cited]}


def to_english(transcript: str) -> str:
    return llm.generate("Translate this Nepali-English speech into English. Keep medicine names, "
                        "numbers, units and negations exactly. Output only the translation. Do not answer it.", transcript)
