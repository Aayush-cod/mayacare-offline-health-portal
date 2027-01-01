from fastapi import APIRouter, HTTPException
from app.schemas import HistoryEntry
from app.services import history

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("")
def list_entries():
    return history.list_all()


@router.post("", status_code=201)
def create(entry: HistoryEntry):
    return {"id": history.create(entry.category, entry.text)}


@router.put("/{entry_id}")
def update(entry_id: int, entry: HistoryEntry):
    if not history.update(entry_id, entry.category, entry.text):
        raise HTTPException(404, "Not found")
    return {"id": entry_id}


@router.delete("/{entry_id}", status_code=204)
def delete(entry_id: int):
    if not history.delete(entry_id):
        raise HTTPException(404, "Not found")
