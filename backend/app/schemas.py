from typing import Literal
from pydantic import BaseModel, Field


class Strip(BaseModel):
    name: str = Field(min_length=1)
    strength_mg: float = Field(gt=0)


class HistoryEntry(BaseModel):
    category: Literal["illness", "allergy", "medicine", "family", "symptom", "habit"]
    text: str = Field(min_length=1, max_length=1000)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    previous: str = Field(default="", max_length=6000)
