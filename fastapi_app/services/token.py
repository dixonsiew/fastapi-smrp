from datetime import datetime, timedelta, timezone

import jwt

from fastapi_app.constants import JWT_SECRET
from fastapi_app.services.user import find_by_id


def decode_token_str(token_str: str) -> tuple[str, int]:
    payload = jwt.decode(token_str, JWT_SECRET, algorithms=["HS256"])
    username = payload.get("username", "")
    user_id = int(payload.get("subject", 0))
    return username, user_id


def generate_access_token(user_id: int, username: str) -> str:
    payload = {
        "username": username,
        "subject": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=720),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def generate_refresh_token(user_id: int, username: str) -> str:
    payload = {
        "username": username,
        "subject": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=87600),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def resolve_refresh_token(encoded: str):
    _, user_id = decode_token_str(encoded)
    if user_id == 0:
        raise Exception("refresh token not found")
    user = find_by_id(user_id)
    if user is None:
        raise Exception("refresh token malformed")
    return user


def create_access_token_from_refresh_token(refresh: str) -> dict:
    user = resolve_refresh_token(refresh)
    token = generate_access_token(user["id"], user["username"])
    refresh_token = generate_refresh_token(user["id"], user["username"])
    return {
        "user": user,
        "token": token,
        "refreshToken": refresh_token,
    }
