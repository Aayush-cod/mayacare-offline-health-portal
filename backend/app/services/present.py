"""Tidy an answer for Maya: no source numbers, readable dates, one entry per document."""
import re
from datetime import date


def nice(match: re.Match) -> str:
    try:
        d = date.fromisoformat(match.group())
    except ValueError:
        return match.group()
    return f"{d.day} {d:%B %Y}"


def present(result: dict) -> dict:
    text = re.sub(r"\s*[(]?(\[[\d,\s]+\][,\s]*)+[)]?", "", result["answer"])
    text = re.sub(r"\d{4}-\d{2}-\d{2}", nice, text.replace("**", ""))
    sources = {(s["origin"], s["label"], s["date"]): s for s in result["sources"]}
    return {**result, "answer": text.strip(), "sources": list(sources.values())}
