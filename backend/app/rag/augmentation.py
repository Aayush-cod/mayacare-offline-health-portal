from app.services import medicines

SYSTEM = """You help Maya understand her health records. Use only the numbered sources.
Talk like a kind, patient helper speaking to a 52-year-old. Answer the question directly in the
first sentence, then explain in short natural paragraphs, not a list of fragments. When you use a
medical word, say what it means in everyday words. No headings. Under 120 words. Cite every fact like [1]. Say whether it comes from her documents
or from what she entered herself. A general leaflet is not a fact about Maya.
If sources disagree, show both and do not choose. Never diagnose or advise starting,
stopping or changing a medicine.
Answer only what was asked. Do not add other advice about medicines.
A source marked OUTDATED must not be repeated as current advice.
Her own entries were not seen by a doctor unless a document says so. Do not say when to
report something unless a source states it. If
 the sources do not answer, reply exactly: NOT_FOUND"""


def outdated(source: dict, records: list[dict]) -> str:
    """Warn when an older document still mentions a medicine that was stopped later."""
    text = source["text"].lower()
    for r in records:
        stop = r["latest"]
        if stop and stop["action"] == "stop" and r["name"] in text and source["date"] < stop["date"]:
            return f"OUTDATED: {r['name']} was stopped on {stop['date']}. "
    return ""


def build(question: str, sources: list[dict], today: str) -> str:
    records = medicines.all_current()
    lines = [f"[{i}] ({s['origin']}, {s['label']}, {s['date']}) {outdated(s, records)}{s['text']}"
             for i, s in enumerate(sources, 1)]
    return f"Today is {today}.\nSources:\n" + "\n".join(lines) + f"\n\nQuestion: {question}"
