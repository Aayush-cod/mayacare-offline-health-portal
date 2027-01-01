from datetime import date

from fastapi import FastAPI

TODAY = date(2026, 12, 28)  # the "current date" set by the brief

app = FastAPI(title="MayaCare API")


@app.get("/api/health")
def health():
    return {"status": "ok", "today": TODAY.isoformat()}