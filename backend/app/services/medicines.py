import json
from app import config, database
from app.rag import llm

MESSAGES = {
    "matches": "This matches your latest record.",
    "different_strength": "This strength differs from your latest record. Ask your doctor or pharmacist before taking it.",
    "stopped": "Your records say this was stopped. Show this strip to your doctor or pharmacist.",
    "short_course": "Your records show this was a short course. Ask before taking it.",
    "needs_review": "A document mentions a change that is not confirmed yet. Ask before taking it.",
    "not_found": "I can't find this medicine in your documents. Ask before taking it.",
}
ACTIONS = {"start", "change", "stop", "short_course"}
EXTRACT = """List medicine events stated in this document. Reply as JSON:
{"events":[{"name":"","action":"start|change|stop|short_course","strength_mg":null,
"instruction":"","quote":"exact words copied from the document, including the medicine name",
"patient_reported":false}]}"""


def flat(text: str) -> str:
    return " ".join(text.split())


def add_event(db, e: dict, doc_id: str, date: str, confirmed: bool):
    db.execute("INSERT INTO medicine_events VALUES(NULL,?,?,?,?,?,?,?,?,?)",
               (e["name"].lower(), e["action"], e.get("strength_mg"), e.get("instruction", ""),
                doc_id, date, e["quote"], bool(e.get("patient_reported")), confirmed))


def propose(doc_id: str, text: str, use_ai: bool) -> tuple[list[dict], bool]:
    """Return (events, confirmed). Reviewed seed rows first, else unconfirmed AI proposals."""
    seed = [e for e in json.loads(config.SEED_PATH.read_text()) if e["doc_id"] == doc_id]
    if seed and all(e["quote"] in flat(text) for e in seed):
        return seed, True
    if not use_ai:
        return [], False
    try:
        found = json.loads(llm.generate(EXTRACT, text, as_json=True))["events"]
    except (llm.ModelUnavailable, ValueError, KeyError, TypeError):
        return [], False
    return [e for e in found if is_supported(e, text)], False


def is_supported(e, text: str) -> bool:
    """Reject proposals whose quote, name or strength is not really in the document."""
    if not isinstance(e, dict) or e.get("action") not in ACTIONS:
        return False
    name, quote, mg = str(e.get("name", "")), flat(str(e.get("quote", ""))), e.get("strength_mg")
    if not name or name.lower() not in quote.lower() or quote not in flat(text):
        return False
    return mg is None or (isinstance(mg, (int, float)) and f"{mg:g} mg" in flat(text))


def events(name: str | None = None) -> list[dict]:
    rows = database.query("SELECT * FROM medicine_events ORDER BY date, id")
    return [r for r in rows if name is None or r["name"] == name]


def current(name: str) -> dict | None:
    rows = events(name)
    if not rows:
        return None
    trusted = [r for r in rows if r["confirmed"] and not r["patient_reported"]]
    latest = trusted[-1] if trusted else None
    pending = [r for r in rows if not r["confirmed"] and (not latest or r["date"] >= latest["date"] or not r["date"])]
    known = [r for r in trusted if r["strength_mg"] is not None]
    strength = known[-1]["strength_mg"] if known else None
    conflicts = [r for r in rows if r["patient_reported"] and r["strength_mg"] != strength]
    return {"name": name, "latest": latest, "strength_mg": strength, "pending": pending, "conflicts": conflicts}


def all_current() -> list[dict]:
    return [current(n) for n in sorted({r["name"] for r in events()})]


def check_strip(name: str, strength_mg: float) -> dict:
    record = current(name.strip().lower())
    if record is None:
        result = "not_found"
    elif record["pending"] or not record["latest"]:
        result = "needs_review"
    elif record["latest"]["action"] in ("stop", "short_course"):
        result = "stopped" if record["latest"]["action"] == "stop" else "short_course"
    else:
        result = "matches" if strength_mg == record["strength_mg"] else "different_strength"
    return {"result": result, "message": MESSAGES[result], "record": record}


def confirm(event_id: int) -> bool:
    return database.execute("UPDATE medicine_events SET confirmed=1 WHERE id=? AND date != ''", (event_id,))[1] > 0
