from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Response, Depends, HTTPException

from fastapi_app.middleware.jwt import get_current_user
from fastapi_app.models import (
    LoginDto,
    RefreshTokenDto,
    ChangePasswordDto,
)
from fastapi_app.services.token import (
    generate_access_token,
    generate_refresh_token,
    create_access_token_from_refresh_token,
    decode_token_str,
)
from fastapi_app.services import user as user_service

router = APIRouter(prefix="/smrp/o", tags=["Auth"])


@router.post("/token")
def login(data: LoginDto, response: Response):
    user = user_service.find_by_username(data.username)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid Credentials")

    valid = user_service.validate_credentials(user, data.password)
    if not valid:
        raise HTTPException(status_code=401, detail="Invalid Credentials")

    user_service.update_last_login(user["id"])
    token = generate_access_token(user["id"], user["username"])
    refresh_token = generate_refresh_token(user["id"], user["username"])

    response.set_cookie(
        key="token",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
        max_age=30 * 24 * 60 * 60,
    )
    response.set_cookie(
        key="refreshToken",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/smrp/o/refresh-token",
        max_age=3650 * 24 * 60 * 60,
    )

    return {"type": "bearer", "token": token, "refresh_token": refresh_token}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="token", path="/")
    response.delete_cookie(key="refreshToken", path="/smrp/o/refresh-token")
    return {"message": "Logged out successfully"}


@router.post("/refresh-token")
def refresh(data: RefreshTokenDto | None = None, response: Response = None):
    refresh_token = ""
    if data and data.refresh_token:
        refresh_token = data.refresh_token

    if not refresh_token:
        raise HTTPException(status_code=401, detail="Invalid Credentials")

    md = create_access_token_from_refresh_token(refresh_token)

    response.set_cookie(
        key="token",
        value=md["token"],
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
        max_age=30 * 24 * 60 * 60,
    )
    response.set_cookie(
        key="refreshToken",
        value=md["refreshToken"],
        httponly=True,
        secure=False,
        samesite="lax",
        path="/smrp/o/refresh-token",
        max_age=3650 * 24 * 60 * 60,
    )

    return {"type": "bearer", "token": md["token"], "refreshToken": md["refreshToken"]}


@router.get("/api/current-user", tags=["Auth"])
def user_details(user=Depends(get_current_user)):
    return {
        "id": user["id"],
        "username": user["username"],
        "first_name": user["first_name"],
        "last_name": user["last_name"],
        "roles": user["roles"],
    }


@router.post("/api/change-password", tags=["Auth"])
def change_password(data: ChangePasswordDto, user=Depends(get_current_user)):
    if data.password != data.confirm_password:
        raise HTTPException(status_code=400, detail="Confirm Password does not match")
    user_service.update_password(user["id"], data.password)
    return {"success": 1}
