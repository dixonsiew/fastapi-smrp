from typing import Optional

from fastapi_app.database.db import get_db


def find_all(sort_by: str = "name", sort_dir: str = "asc") -> list[dict]:
    db = get_db()
    cur = db.cursor()
    cur.execute(f"SELECT id, name FROM role ORDER BY {sort_by} {sort_dir}")
    rows = cur.fetchall()
    cur.close()
    return [{"id": r[0], "name": r[1]} for r in rows]


def find_by_id(role_id: int) -> Optional[dict]:
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT id, name FROM role WHERE id = %s LIMIT 1", (role_id,))
    row = cur.fetchone()
    cur.close()
    if row is None:
        return None
    return {"id": row[0], "name": row[1]}
