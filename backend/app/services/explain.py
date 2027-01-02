"""Summarise or explain one whole document, chosen by its type and date."""
import re

from app import database
from app.rag import llm
from app.services import labsummary, medicines

INTENT = r"summar|explain|simple|simpler|understand|tell me about|what does .*(report|note|summary) (say|mean)|(tell|show|give) me.*(prescription|report|document|note)|latest (prescription|lab|discharge|eye|vaccin|visit)"
TYPES = {"lab": "lab_report", "blood test": "lab_report", "prescription": "prescription",
         "discharge": "discharge", "hospital": "discharge", "eye": "eye", "vaccin": "vaccination",
         "leaflet": "leaflet", "visit": "visit_note"}
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
MONTH = rf"({'|'.join(MONTHS)})[a-z]*"
PROMPT = """You are talking with Maya, 52, about one of her medical documents.
Start with one sentence saying what this document is and its main message. Then explain what matters
in short, warm, natural paragraphs in everyday English. After each medical word, say what it means.
Mention which results are marked high or low. Do not list reference ranges, her name or her age.
Use only the document. Keep numbers exactly. No advice of your own, no diagnosis. Under 180 words."""


def find_date(question: str) -> str:
    """Return "MM-DD" if the question names a day, else ""."""
    if iso := re.search(r"\d{4}-(\d{2}-\d{2})", question):
        return iso.group(1)
    if m := re.search(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+{MONTH}\b", question):
        return f"{MONTHS.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}"
    if m := re.search(rf"\b{MONTH}\s+(\d{{1,2}})(?!\d)", question):
        return f"{MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"
    return ""


def numbers(text: str) -> set[float]:
    text = re.sub(r"\[\d+\]|^\s*\d+[.)]\s", " ", text, flags=re.M)  # citations, list numbers
    return {float(n) for n in re.findall(r"\d+(?:\.\d+)?", text)}


def answer(question: str) -> dict | None:
    q = question.lower()
    kind = next((value for word, value in TYPES.items() if re.search(rf"\b{word}", q)), "")
    day = find_date(q)
    if not re.search(INTENT, q) or not (kind or day):
        return None
    docs = [d for d in database.query("SELECT id, date, text FROM documents ORDER BY date, id")
            if kind in d["id"] and (not day or d["date"].endswith(day))]
    if not docs:
        return {"answer": "I couldn't find a document of that kind and date. See Medical History for the list.",
                "sources": []}
    doc = docs[-1]  # the newest match
    source = {"number": 1, "origin": "document", "label": doc["id"], "date": doc["date"], "text": doc["text"]}
    reply = labsummary.summarise(doc["text"]) if "lab" in doc["id"] else None
    if reply is None:
        reply = llm.generate(PROMPT, doc["text"][:6000])
    if numbers(reply) - numbers(f"{doc['text']} {doc['date'].replace('-', ' ')}"):
        reply = "I couldn't summarise this reliably. Please read the document below."
    if any(e["date"] > doc["date"] for e in medicines.events()):
        reply += ("\n\nPlease note: your medicines changed after this document. "
                  "The Medications page shows the latest records.")
    return {"answer": reply, "sources": [source]}
