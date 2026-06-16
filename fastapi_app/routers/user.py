from fastapi import APIRouter, Depends, HTTPException, Query, Response

from fastapi_app.middleware.jwt import get_current_user
from fastapi_app.models import UserDto, KeywordDto, get_pager
from fastapi_app.services import user as user_service
from fastapi_app.services import role as role_service
from fastapi_app import constants

router = APIRouter(prefix="/smrp/api", tags=["Setup/User"])


@router.get("/users")
def list_users(
    response: Response,
    _page: str = Query("1"),
    _limit: str = Query("20"),
    sort: str = Query(""),
    user=Depends(get_current_user),
):
    sort_by = "username"
    sort_dir = "asc"
    if sort:
        parts = sort.split("$")[0].split(":")
        sort_by = parts[0]
        sort_dir = parts[1] if len(parts) > 1 else "asc"

    total = user_service.count()
    pg = get_pager(total, _page, _limit)
    lx = user_service.find_all(pg.get_lower_bound(), pg.page_size, sort_by, sort_dir)

    response.headers[constants.X_TOTAL_COUNT] = str(total)
    response.headers[constants.X_TOTAL_PAGE] = str(pg.get_total_pages())
    return lx


@router.post("/users")
def search_users(
    response: Response,
    data: KeywordDto,
    _page: str = Query("1"),
    _limit: str = Query("20"),
    sort: str = Query(""),
    user=Depends(get_current_user),
):
    sort_by = "username"
    sort_dir = "asc"
    if sort:
        parts = sort.split("$")[0].split(":")
        sort_by = parts[0]
        sort_dir = parts[1] if len(parts) > 1 else "asc"

    key = f"%{data.keyword}%"
    total = user_service.count_by_keyword(key)
    pg = get_pager(total, _page, _limit)
    lx = user_service.find_by_keyword(key, pg.get_lower_bound(), pg.page_size, sort_by, sort_dir)

    response.headers[constants.X_TOTAL_COUNT] = str(total)
    response.headers[constants.X_TOTAL_PAGE] = str(pg.get_total_pages())
    return lx


@router.post("/user")
def create_user(data: UserDto):
    if user_service.exists_by_username(data.username):
        raise HTTPException(status_code=400, detail="A user with that username already exists")

    role = role_service.find_by_id(data.role_id)
    if role is None:
        raise HTTPException(status_code=404, detail="Role not found")

    user_service.save({
        "username": data.username,
        "password": data.password,
        "first_name": data.first_name,
        "last_name": data.last_name,
        "roles": [role],
    })
    return {"success": 1}


@router.get("/user/{user_id}")
def edit_user(user_id: int):
    o = user_service.find_by_id(user_id)
    if o is None:
        raise HTTPException(status_code=404, detail="User not found")
    return o


@router.put("/user/{user_id}")
def update_user(user_id: int, data: UserDto):
    if user_service.exists_by_other_username(data.username, user_id):
        raise HTTPException(status_code=400, detail="A user with that username already exists")

    role = role_service.find_by_id(data.role_id)
    if role is None:
        raise HTTPException(status_code=404, detail="Role not found")

    o = {
        "id": user_id,
        "username": data.username,
        "password": data.password if data.password != "********" else "",
        "first_name": data.first_name,
        "last_name": data.last_name,
        "roles": [role],
    }
    user_service.update(o)
    return {"success": 1}


@router.delete("/user/{user_id}")
def delete_user(user_id: int):
    user_service.delete_by_id(user_id)
    return {"success": 1}
