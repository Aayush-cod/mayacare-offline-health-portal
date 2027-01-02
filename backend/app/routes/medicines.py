from fastapi import APIRouter, HTTPException
from app.schemas import Strip
from app.services import medicines

router = APIRouter(prefix="/api/medicines", tags=["medicines"])


@router.get("")
def list_medicines():
    return medicines.all_current()


@router.get("/events")
def list_events():
    return medicines.events()


@router.post("/check")
def check(strip: Strip):
    return medicines.check_strip(strip.name, strip.strength_mg)


@router.post("/events/{event_id}/confirm")
def confirm(event_id: int):
    if not medicines.confirm(event_id):
        raise HTTPException(409, "Not found, or add the report date first.")
    return {"confirmed": event_id}
