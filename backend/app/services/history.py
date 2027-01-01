from app import database


def list_all():
    return database.query("SELECT * FROM history ORDER BY id")


def create(category: str, text: str) -> int:
    return database.execute("INSERT INTO history(category, text) VALUES(?,?)", (category, text))[0]


def update(entry_id: int, category: str, text: str) -> bool:
    sql = "UPDATE history SET category=?, text=?, updated_at=CURRENT_TIMESTAMP WHERE id=?"
    return database.execute(sql, (category, text, entry_id))[1] > 0


def delete(entry_id: int) -> bool:
    return database.execute("DELETE FROM history WHERE id=?", (entry_id,))[1] > 0
