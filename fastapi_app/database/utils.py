from typing import Any

from fastapi_app.database.db import get_db


def get_data_list(cursor) -> tuple[list[dict], list[str]]:
    cols = [desc[0] for desc in cursor.description]
    la: list[dict] = []

    for row in cursor:
        mx = {}
        for i, col in enumerate(cols):
            val = row[i]
            if val is None:
                mx[col] = None
            else:
                mx[col] = val
        la.append(mx)

    return la, cols
