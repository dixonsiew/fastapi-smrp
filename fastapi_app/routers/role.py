from fastapi import APIRouter, Depends

from fastapi_app.middleware.jwt import get_current_user
from fastapi_app.services import role as role_service

router = APIRouter(prefix="/smrp/api", tags=["Setup/Role"])


@router.get("/lookup/groups")
def lookup_list(user=Depends(get_current_user)):
    return role_service.find_all("name", "asc")
