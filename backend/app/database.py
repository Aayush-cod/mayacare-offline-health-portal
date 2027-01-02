import sqlite3
from contextlib import contextmanager
from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY, date TEXT, text TEXT, sha TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS medicine_events(id INTEGER PRIMARY KEY, name TEXT, action TEXT,
  strength_mg REAL, instruction TEXT, doc_id TEXT, date TEXT, quote TEXT,
  patient_reported INTEGER, confirmed INTEGER);
CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY, text TEXT);
CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, category TEXT, text TEXT,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


@contextmanager
def connect():
    db = sqlite3.connect(config.DB_PATH)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    try:
        with db:
            yield db
    finally:
        db.close()


def query(sql, args=()):
    with connect() as db:
        return [dict(r) for r in db.execute(sql, args)]


def execute(sql, args=()):
    with connect() as db:
        cur = db.execute(sql, args)
        return cur.lastrowid, cur.rowcount
