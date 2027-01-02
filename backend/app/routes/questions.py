"""Maya's own questions for her next visit. Kept apart from health facts."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app import database

router = APIRouter(prefix="/api/questions", tags=["questions"])


class NewQuestion(BaseModel):
    text: str = Field(min_length=1, max_length=300)


@router.get("")
def list_questions():
    return database.query("SELECT * FROM questions ORDER BY id")


@router.post("", status_code=201)
def add(question: NewQuestion):
    return {"id": database.execute("INSERT INTO questions(text) VALUES(?)", (question.text,))[0]}


@router.delete("/{question_id}", status_code=204)
def delete(question_id: int):
    database.execute("DELETE FROM questions WHERE id=?", (question_id,))
