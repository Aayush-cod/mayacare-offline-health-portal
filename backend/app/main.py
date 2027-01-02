from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app import config
from app.rag.llm import ModelUnavailable
from app.routes import chat, documents, history, medicines, questions, summary

app = FastAPI(title="MayaCare API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

for module in (documents, medicines, history, chat, summary, questions):
    app.include_router(module.router)


@app.exception_handler(ModelUnavailable)
def model_unavailable(request: Request, error: ModelUnavailable):
    return JSONResponse({"detail": str(error)}, status_code=503)


@app.get("/api/health")
def health():
    return {"status": "ok", "today": config.TODAY.isoformat()}
