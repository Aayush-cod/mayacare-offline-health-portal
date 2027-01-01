from fastapi import APIRouter

from app.services import measurements, medicines

router = APIRouter(prefix="/api/summary", tags=["summary"])


@router.get("")
def summary():
    return {"measurements": measurements.series(), "next_visit": measurements.next_visit(),
            "allergies": measurements.allergies(), "medicines": medicines.all_current()}
