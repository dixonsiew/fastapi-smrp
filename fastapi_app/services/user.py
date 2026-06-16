from __future__ import annotations

import hashlib
from typing import Optional

from fastapi_app.database.db import get_db


def _hash_password(password: str) -> bytes:
    return hashlib.sha256(password.encode()).hexdigest().encode()


def find_by_id(user_id: int) -> Optional[dict]:
    db = get_db()
    cur = db.cursor()
    cur.execute(
        "SELECT id, username, first_name, last_name, password, last_login "
        "FROM app_user WHERE id = %s LIMIT 1",
        (user_id,),
    )
    row = cur.fetchone()
    cur.close()
    if row is None:
        return None
    user = _row_to_dict(row)
    user["roles"] = _get_roles(db, user_id)
    return user


def find_by_username(username: str) -> Optional[dict]:
    db = get_db()
    cur = db.cursor()
    cur.execute(
        "SELECT id, username, first_name, last_name, password, last_login "
        "FROM app_user WHERE username = %s LIMIT 1",
        (username,),
    )
    row = cur.fetchone()
    cur.close()
    if row is None:
        return None
    user = _row_to_dict(row)
    user["roles"] = _get_roles(db, user["id"])
    return user


def find_all(offset: int, limit: int, sort_by: str, sort_dir: str) -> list[dict]:
    db = get_db()
    cur = db.cursor()
    q = (
        f"SELECT id, username, first_name, last_name, password, last_login "
        f"FROM app_user ORDER BY {sort_by} {sort_dir} OFFSET %s LIMIT %s"
    )
    cur.execute(q, (offset, limit))
    rows = cur.fetchall()
    cur.close()
    result = []
    for row in rows:
        u = _row_to_dict(row)
        u["roles"] = _get_roles(db, u["id"])
        result.append(u)
    return result


def count() -> int:
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT count(id) FROM app_user")
    n = cur.fetchone()[0]
    cur.close()
    return n


def exists_by_username(username: str) -> bool:
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT EXISTS (SELECT 1 FROM app_user WHERE username = %s)", (username,))
    b = cur.fetchone()[0]
    cur.close()
    return b


def exists_by_other_username(username: str, user_id: int) -> bool:
    db = get_db()
    cur = db.cursor()
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM app_user WHERE username = %s AND id <> %s)",
        (username, user_id),
    )
    b = cur.fetchone()[0]
    cur.close()
    return b


def find_by_keyword(keyword: str, offset: int, limit: int, sort_by: str, sort_dir: str) -> list[dict]:
    db = get_db()
    cur = db.cursor()
    kw = f"%{keyword}%"
    q = (
        f"SELECT id, username, first_name, last_name, password, last_login "
        f"FROM app_user WHERE (username ILIKE %s OR first_name ILIKE %s OR last_name ILIKE %s) "
        f"ORDER BY {sort_by} {sort_dir} OFFSET %s LIMIT %s"
    )
    cur.execute(q, (kw, kw, kw, offset, limit))
    rows = cur.fetchall()
    cur.close()
    result = []
    for row in rows:
        u = _row_to_dict(row)
        u["roles"] = _get_roles(db, u["id"])
        result.append(u)
    return result


def count_by_keyword(keyword: str) -> int:
    db = get_db()
    cur = db.cursor()
    kw = f"%{keyword}%"
    cur.execute(
        "SELECT count(id) FROM app_user WHERE (username ILIKE %s OR first_name ILIKE %s OR last_name ILIKE %s)",
        (kw, kw, kw),
    )
    n = cur.fetchone()[0]
    cur.close()
    return n


def save(user: dict) -> None:
    import bcrypt

    db = get_db()
    cur = db.cursor()
    pwd = bcrypt.hashpw(user["password"].encode(), bcrypt.gensalt())
    cur.execute(
        "INSERT INTO app_user (id, username, password, first_name, last_name, active) "
        "VALUES (nextval('app_user_id_seq'), %s, %s, %s, %s, %s) RETURNING id",
        (user["username"], pwd, user["first_name"], user.get("last_name", ""), True),
    )
    new_id = cur.fetchone()[0]
    for role in user.get("roles", []):
        cur.execute(
            "INSERT INTO app_user_roles (app_user_id, roles_id) VALUES (%s, %s)",
            (new_id, role["id"]),
        )
    db.commit()
    cur.close()


def update(user: dict) -> None:
    import bcrypt

    db = get_db()
    cur = db.cursor()
    if user.get("password"):
        pwd = bcrypt.hashpw(user["password"].encode(), bcrypt.gensalt())
        cur.execute(
            "UPDATE app_user SET password = %s, first_name = %s, last_name = %s WHERE id = %s",
            (pwd, user["first_name"], user.get("last_name", ""), user["id"]),
        )
    else:
        cur.execute(
            "UPDATE app_user SET first_name = %s, last_name = %s WHERE id = %s",
            (user["first_name"], user.get("last_name", ""), user["id"]),
        )
    cur.execute("DELETE FROM app_user_roles WHERE app_user_id = %s", (user["id"],))
    for role in user.get("roles", []):
        cur.execute(
            "INSERT INTO app_user_roles (app_user_id, roles_id) VALUES (%s, %s)",
            (user["id"], role["id"]),
        )
    db.commit()
    cur.close()


def delete_by_id(user_id: int) -> None:
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM app_user_roles WHERE app_user_id = %s", (user_id,))
    cur.execute("DELETE FROM app_user WHERE id = %s", (user_id,))
    db.commit()
    cur.close()


def update_last_login(user_id: int) -> None:
    db = get_db()
    cur = db.cursor()
    cur.execute("UPDATE app_user SET last_login = now() WHERE id = %s", (user_id,))
    db.commit()
    cur.close()


def update_password(user_id: int, password: str) -> None:
    import bcrypt

    db = get_db()
    cur = db.cursor()
    pwd = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    cur.execute("UPDATE app_user SET password = %s WHERE id = %s", (pwd, user_id))
    db.commit()
    cur.close()


def validate_credentials(user: dict, password: str) -> bool:
    import bcrypt

    return bcrypt.checkpw(password.encode(), user["password"].encode())


def _row_to_dict(row) -> dict:
    return {
        "id": row[0],
        "username": row[1],
        "first_name": row[2],
        "last_name": row[3],
        "password": row[4] or "",
        "last_login": str(row[5]) if row[5] else "",
    }


def _get_roles(db, user_id: int) -> list[dict]:
    cur = db.cursor()
    cur.execute(
        "SELECT r.id, r.name FROM app_user_roles aur "
        "INNER JOIN role r ON aur.roles_id = r.id WHERE aur.app_user_id = %s",
        (user_id,),
    )
    rows = cur.fetchall()
    cur.close()
    return [{"id": r[0], "name": r[1]} for r in rows]
