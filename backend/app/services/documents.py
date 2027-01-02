import hashlib
from pathlib import Path
from app import config, database
from app.rag import documents, vector_store
from app.services import medicines


def files_dir() -> Path:
    return config.DB_PATH.parent / "files"


def pdf_path(doc_id: str) -> Path | None:
    if not database.query("SELECT 1 FROM documents WHERE id=?", (doc_id,)):
        return None
    paths = (folder / f"{doc_id}.pdf" for folder in (files_dir(), config.DOCS_DIR))
    return next((p for p in paths if p.is_file()), None)


def delete(doc_id: str) -> bool:
    """Remove the document, its search chunks, medicine records and uploaded copy."""
    if not database.query("SELECT 1 FROM documents WHERE id=?", (doc_id,)):
        return False
    vector_store.delete(doc_id)
    database.execute("DELETE FROM medicine_events WHERE doc_id=?", (doc_id,))
    database.execute("DELETE FROM documents WHERE id=?", (doc_id,))
    (files_dir() / f"{doc_id}.pdf").unlink(missing_ok=True)
    return True


def ingest(filename: str, data: bytes, use_ai: bool = True) -> dict:
    doc_id, sha = Path(filename).stem, hashlib.sha256(data).hexdigest()
    if database.query("SELECT 1 FROM documents WHERE id=? OR sha=?", (doc_id, sha)):
        return {"id": doc_id, "status": "already_added"}
    text = documents.extract_text(data)
    if not text:
        raise ValueError("No readable text. Scanned documents are not supported yet.")
    date = documents.find_date(text)
    chunks = documents.chunk(text)
    vector_store.add(doc_id, date, chunks)  # fails before anything else is saved
    events, confirmed = medicines.propose(doc_id, text, use_ai)
    with database.connect() as db:
        db.execute("INSERT INTO documents VALUES(?,?,?,?)", (doc_id, date, text, sha))
        for event in events:
            medicines.add_event(db, event, doc_id, date, confirmed)
    files_dir().mkdir(parents=True, exist_ok=True)
    (files_dir() / f"{doc_id}.pdf").write_bytes(data)
    return {"id": doc_id, "status": "added", "medicine_events": len(events), "confirmed": confirmed}


def ingest_folder():
    for path in sorted(config.DOCS_DIR.glob("*.pdf")):
        print(ingest(path.name, path.read_bytes(), use_ai=False))  # reviewed set


def set_date(doc_id: str, date: str) -> bool:
    if not database.execute("UPDATE documents SET date=? WHERE id=?", (date, doc_id))[1]:
        return False
    database.execute("UPDATE medicine_events SET date=? WHERE doc_id=?", (date, doc_id))
    vector_store.set_date(doc_id, date)
    return True


def list_all():
    return database.query("SELECT id, date, text FROM documents ORDER BY date")


if __name__ == "__main__":
    ingest_folder()
