from typing import Optional

from fastapi_app.database.db import get_db


def find_by_id(item_id: int, table: str) -> Optional[dict]:
    db = get_db()
    cur = db.cursor()
    q = (
        f'SELECT id, code, "desc", ref, created_by, created_date, '
        f'modified_by, modified_date, deleted, deleted_by, deleted_date '
        f"FROM {table} WHERE id = %s LIMIT 1"
    )
    cur.execute(q, (item_id,))
    row = cur.fetchone()
    cur.close()
    if row is None:
        return None
    return _row_to_dict(row)


def find_by_desc(desc: str, table: str) -> Optional[dict]:
    db = get_db()
    cur = db.cursor()
    q = (
        f'SELECT id, code, "desc", ref, created_by, created_date, '
        f'modified_by, modified_date, deleted, deleted_by, deleted_date '
        f'FROM {table} WHERE lower("desc") = lower(%s) LIMIT 1'
    )
    cur.execute(q, (desc,))
    row = cur.fetchone()
    cur.close()
    if row is None:
        return None
    return _row_to_dict(row)


def find_all(table: str, offset: int = 0, limit: int = 0, sort_by: str = "code", sort_dir: str = "asc") -> list[dict]:
    db = get_db()
    cur = db.cursor()
    if limit > 0:
        q = (
            f'SELECT id, code, "desc", ref, created_by, created_date, '
            f'modified_by, modified_date, deleted, deleted_by, deleted_date '
            f'FROM {table} WHERE deleted IS NOT TRUE ORDER BY "{sort_by}" {sort_dir} '
            f"OFFSET %s LIMIT %s"
        )
        cur.execute(q, (offset, limit))
    else:
        q = (
            f'SELECT id, code, "desc", ref, created_by, created_date, '
            f'modified_by, modified_date, deleted, deleted_by, deleted_date '
            f"FROM {table} WHERE \"desc\" <> '' AND deleted IS NOT TRUE ORDER BY code"
        )
        cur.execute(q)
    rows = cur.fetchall()
    cur.close()
    return [_row_to_dict(r) for r in rows]


def count(table: str) -> int:
    db = get_db()
    cur = db.cursor()
    cur.execute(f"SELECT count(id) FROM {table} WHERE deleted IS NOT TRUE")
    n = cur.fetchone()[0]
    cur.close()
    return n


def find_by_keyword(keyword: str, offset: int, limit: int, sort_by: str, sort_dir: str, table: str) -> list[dict]:
    db = get_db()
    cur = db.cursor()
    q = (
        f'SELECT id, code, "desc", ref, created_by, created_date, '
        f'modified_by, modified_date, deleted, deleted_by, deleted_date '
        f'FROM {table} WHERE (code ILIKE %s OR "desc" ILIKE %s OR ref ILIKE %s) '
        f'AND deleted IS NOT TRUE ORDER BY "{sort_by}" {sort_dir} OFFSET %s LIMIT %s'
    )
    cur.execute(q, (keyword, keyword, keyword, offset, limit))
    rows = cur.fetchall()
    cur.close()
    return [_row_to_dict(r) for r in rows]


def count_by_keyword(keyword: str, table: str) -> int:
    db = get_db()
    cur = db.cursor()
    q = (
        f'SELECT count(id) FROM {table} WHERE (code ILIKE %s OR "desc" ILIKE %s OR ref ILIKE %s) '
        f"AND deleted IS NOT TRUE"
    )
    cur.execute(q, (keyword, keyword, keyword))
    n = cur.fetchone()[0]
    cur.close()
    return n


def save(data: dict, table: str) -> None:
    db = get_db()
    cur = db.cursor()
    q = (
        f"INSERT INTO {table} (id, code, \"desc\", ref, created_by, created_date) "
        f"VALUES (nextval('{table}_id_seq'), %s, %s, %s, %s, now())"
    )
    cur.execute(q, (data["code"], data["desc"], data["ref"], data.get("created_by")))
    db.commit()
    cur.close()


def update(data: dict, table: str) -> None:
    db = get_db()
    cur = db.cursor()
    q = (
        f'UPDATE {table} SET code = %s, "desc" = %s, ref = %s, '
        f"modified_by = %s, modified_date = now() WHERE id = %s"
    )
    cur.execute(q, (data["code"], data["desc"], data["ref"], data.get("modified_by"), data["id"]))
    db.commit()
    cur.close()


def delete_by_id(item_id: int, user_id: int, table: str) -> None:
    db = get_db()
    cur = db.cursor()
    q = f"UPDATE {table} SET deleted = TRUE, deleted_by = %s, deleted_date = now() WHERE id = %s"
    cur.execute(q, (user_id, item_id))
    db.commit()
    cur.close()


def _row_to_dict(row) -> dict:
    return {
        "id": row[0],
        "code": row[1],
        "desc": row[2],
        "ref": row[3],
        "created_by": row[4],
        "created_date": str(row[5]) if row[5] else None,
        "modified_by": row[6],
        "modified_date": str(row[7]) if row[7] else None,
        "deleted": row[8],
        "deleted_by": row[9],
        "deleted_date": str(row[10]) if row[10] else None,
    }
