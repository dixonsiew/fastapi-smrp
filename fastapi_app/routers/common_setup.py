from fastapi import APIRouter, Depends, HTTPException, Query, Response

from fastapi_app import constants
from fastapi_app.middleware.jwt import get_current_user
from fastapi_app.models import (
    CommonSetupDto,
    KeywordDto,
    get_pager,
)
from fastapi_app.services import common_setup as cs
from fastapi_app import constants


def create_common_setup_router(
    prefix: str,
    table: str,
    lookup_path: str,
    list_path: str,
    tag: str,
    default_sort_by: str = "code",
) -> APIRouter:
    r = APIRouter(prefix=prefix, tags=[tag])

    @r.get(lookup_path)
    def lookup_list(user=Depends(get_current_user)):
        lx = cs.find_all(table, 0, 0, "", "")
        return lx

    @r.get(list_path)
    def list_items(
        response: Response,
        _page: str = Query("1"),
        _limit: str = Query("20"),
        sort: str = Query(""),
        user=Depends(get_current_user),
    ):
        sort_by = default_sort_by
        sort_dir = "asc"
        if sort:
            parts = sort.split("$")[0].split(":")
            sort_by = parts[0]
            sort_dir = parts[1] if len(parts) > 1 else "asc"

        total = cs.count(table)
        pg = get_pager(total, _page, _limit)
        lx = cs.find_all(table, pg.get_lower_bound(), pg.page_size, sort_by, sort_dir)

        response.headers[constants.X_TOTAL_COUNT] = str(total)
        response.headers[constants.X_TOTAL_PAGE] = str(pg.get_total_pages())
        return lx

    @r.post(list_path)
    def search_list(
        response: Response,
        data: KeywordDto,
        _page: str = Query("1"),
        _limit: str = Query("20"),
        sort: str = Query(""),
        user=Depends(get_current_user),
    ):
        sort_by = default_sort_by
        sort_dir = "asc"
        if sort:
            parts = sort.split("$")[0].split(":")
            sort_by = parts[0]
            sort_dir = parts[1] if len(parts) > 1 else "asc"

        key = f"%{data.keyword}%"
        total = cs.count_by_keyword(key, table)
        pg = get_pager(total, _page, _limit)
        lx = cs.find_by_keyword(key, pg.get_lower_bound(), pg.page_size, sort_by, sort_dir, table)

        response.headers[constants.X_TOTAL_COUNT] = str(total)
        response.headers[constants.X_TOTAL_PAGE] = str(pg.get_total_pages())
        return lx

    @r.post(f"/{table}")
    def create_item(data: CommonSetupDto, user=Depends(get_current_user)):
        o = {
            "code": data.code,
            "desc": data.desc,
            "ref": data.ref,
            "created_by": user["id"],
        }
        cs.save(o, table)
        return {"success": 1}

    @r.get(f"/{table}/{{item_id}}")
    def edit_item(item_id: int, user=Depends(get_current_user)):
        o = cs.find_by_id(item_id, table)
        if o is None:
            raise HTTPException(status_code=404, detail="Record not found")
        return o

    @r.put(f"/{table}/{{item_id}}")
    def update_item(item_id: int, data: CommonSetupDto, user=Depends(get_current_user)):
        o = cs.find_by_id(item_id, table)
        if o is None:
            raise HTTPException(status_code=404, detail="Record not found")
        o["code"] = data.code
        o["desc"] = data.desc
        o["ref"] = data.ref
        o["modified_by"] = user["id"]
        cs.update(o, table)
        return {"success": 1}

    @r.delete(f"/{table}/{{item_id}}")
    def delete_item(item_id: int, user=Depends(get_current_user)):
        cs.delete_by_id(item_id, user["id"], table)
        return {"success": 1}

    return r
