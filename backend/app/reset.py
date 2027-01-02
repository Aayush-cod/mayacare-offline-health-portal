"""Start again: python -m app.reset [number of documents]. Stop the server first."""
import shutil
import sys

from app import config
from app.services import documents

if config.DB_PATH.exists():
    shutil.copy(config.DB_PATH, config.DB_PATH.with_suffix(".backup"))
    config.DB_PATH.unlink()
for folder in (config.CHROMA_DIR, config.DB_PATH.parent / "files"):
    shutil.rmtree(folder, ignore_errors=True)
count = int(sys.argv[1]) if len(sys.argv) > 1 else None
for path in sorted(config.DOCS_DIR.glob("*.pdf"))[:count]:
    print(documents.ingest(path.name, path.read_bytes(), use_ai=False))
