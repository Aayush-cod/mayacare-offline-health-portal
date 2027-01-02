from datetime import date

from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import FileResponse
from app import config
from app.services import documents

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.get("")
def list_documents():
    return documents.list_all()


@router.post("")
def upload(file: UploadFile):
    data = file.file.read(10_000_001)
    if len(data) > 10_000_000 or not data.startswith(b"%PDF"):
        raise HTTPException(400, "Upload a PDF under 10 MB.")
    try:
        return documents.ingest(file.filename, data)
    except ValueError as error:
        raise HTTPException(422, str(error))


@router.put("/{doc_id}/date")
def set_date(doc_id: str, report_date: date):
    if report_date > config.TODAY:
        raise HTTPException(422, "A report date cannot be in the future.")
    if not documents.set_date(doc_id, report_date.isoformat()):
        raise HTTPException(404, "Not found")
    return {"id": doc_id, "date": report_date}


@router.get("/{doc_id}/file")
def open_pdf(doc_id: str):
    path = documents.pdf_path(doc_id)
    if not path:
        raise HTTPException(404, "The original PDF was not saved. Delete this document and upload it again.")
    return FileResponse(path, media_type="application/pdf", content_disposition_type="inline", filename=path.name)


@router.delete("/{doc_id}", status_code=204)
def delete(doc_id: str):
    if not documents.delete(doc_id):
        raise HTTPException(404, "Not found")
