import resource
import subprocess
import time

from app.services import chat

CASES = [
    ("What was my latest HbA1c?", "6.8"),
    ("Why was amlodipine stopped?", "swelling"),
    ("What dose of metformin is in my latest record?", "1000"),
    ("Is my sugar getting better?", "6.8"),
    ("What is my blood group?", "couldn't find"),
]

for question, expected in CASES:
    start = time.time()
    result = chat.answer(question)
    ok = expected in result["answer"]
    print(f"\n{'PASS' if ok else 'CHECK'} {time.time() - start:.1f}s  {question}")
    print(result["answer"])
    print("sources:", [s["label"] for s in result["sources"]])

# on macOS this value is in bytes
print(f"\nPython peak memory: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9:.2f} GB")
subprocess.run(["ollama", "ps"])