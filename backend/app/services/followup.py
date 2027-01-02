"""'Make that simpler': rewrite the previous answer without searching again."""
import re

from app.rag import llm
from app.services.explain import numbers

FOLLOW = r"simpler|simplify|(explain|say) (that|it|this)|what does (that|it|this) mean|easier|in simple (words|english)$"
PROMPT = """Rewrite this answer in very simple, friendly English. Explain any medical word.
Do not add facts or advice. Keep every number and every "not"."""


def answer(question: str, previous: str) -> dict | None:
    if not previous or not re.search(FOLLOW, question.lower().strip(" ?.!")):
        return None
    reply = llm.generate(PROMPT, previous)
    if numbers(reply) - numbers(previous):
        reply = previous
    return {"answer": reply, "sources": [], "followup": True}
