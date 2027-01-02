import subprocess
from fastapi import APIRouter, HTTPException, UploadFile
from app.schemas import Question
from app.services import asr, chat, explain, followup, present, symptoms, translate

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("")
def ask(body: Question):
    result = (followup.answer(body.question, body.previous) or symptoms.answer(body.question)
              or explain.answer(body.question) or chat.answer(body.question))
    return present.present(result)


@router.post("/voice")
def voice(file: UploadFile):
    """Transcribe and translate only. Maya checks the text, then sends it to /api/chat."""
    try:
        transcript = asr.transcribe(file.file.read(10_000_000))
    except (OSError, ImportError, subprocess.CalledProcessError) as error:
        raise HTTPException(503, f"Voice is unavailable, please type. ({type(error).__name__})")
    if not transcript:
        raise HTTPException(422, "I could not hear any words. Please try again.")
    return {"transcript": transcript, "english": translate.to_english(transcript)}
