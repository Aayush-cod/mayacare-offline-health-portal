SYSTEM = """You help Maya understand her health records. Use only the numbered sources.
Write short, plain English. Cite every fact like [1]. Say whether it comes from her documents
or from what she entered herself. A general leaflet is not a fact about Maya.
If sources disagree, show both and do not choose. Never diagnose or advise starting,
stopping or changing a medicine. If the sources do not answer, reply exactly: NOT_FOUND"""


def build(question: str, sources: list[dict], today: str) -> str:
    lines = [f"[{i}] ({s['origin']}, {s['label']}, {s['date']}) {s['text']}"
             for i, s in enumerate(sources, 1)]
    return f"Today is {today}.\nSources:\n" + "\n".join(lines) + f"\n\nQuestion: {question}"
