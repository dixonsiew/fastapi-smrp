from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from fastapi_app.services.token import decode_token_str
from fastapi_app.services.user import find_by_id

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    request: Request = None,
):
    token = None
    if credentials:
        token = credentials.credentials
    else:
        token = request.cookies.get("token", "")

    if not token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        _, user_id = decode_token_str(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = find_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user
