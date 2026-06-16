from __future__ import annotations

import math
from typing import Optional

from pydantic import BaseModel


class Pager:
    def __init__(self, total: int, page_num: int, page_size: int):
        self.total = total
        self.page_num = page_num
        self.page_size = page_size
        self._set_page_size(page_size)

    def _set_page_size(self, page_size: int):
        if (self.total < page_size or page_size < 1) and self.total > 0:
            self.page_size = self.total
        else:
            self.page_size = page_size

        if self.get_total_pages() < self.page_num:
            self.page_num = self.get_total_pages()

        if self.page_num < 1:
            self.page_num = 1

    def get_lower_bound(self) -> int:
        return (self.page_num - 1) * self.page_size

    def get_upper_bound(self) -> int:
        x = self.page_num * self.page_size
        if self.total < x:
            x = self.total
        return x

    def get_total_pages(self) -> int:
        v = self.total / self.page_size if self.page_size > 0 else 0
        return math.ceil(v)


def get_pager(total: int, page: str, limit: str) -> Pager:
    page_num = int(page) if page else 1
    page_size = int(limit) if limit else 20
    return Pager(total=total, page_num=page_num, page_size=page_size)


class RoleOut(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None


class UserOut(BaseModel):
    id: Optional[int] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    last_login: Optional[str] = None
    roles: list[RoleOut] = []


class CommonSetupOut(BaseModel):
    id: Optional[int] = None
    code: Optional[str] = None
    desc: Optional[str] = None
    ref: Optional[str] = None
    created_by: Optional[int] = None
    created_date: Optional[str] = None
    modified_by: Optional[int] = None
    modified_date: Optional[str] = None
    deleted: Optional[bool] = None
    deleted_by: Optional[int] = None
    deleted_date: Optional[str] = None


class LoginDto(BaseModel):
    username: str = "admin"
    password: str = "admin123"


class RefreshTokenDto(BaseModel):
    refresh_token: str


class ChangePasswordDto(BaseModel):
    password: str
    confirm_password: str


class KeywordDto(BaseModel):
    keyword: str = ""


class CommonSetupDto(BaseModel):
    code: str
    desc: str
    ref: str


class UserDto(BaseModel):
    username: str
    password: str
    first_name: str
    last_name: str = ""
    role_id: int


class ReportQueryDto(BaseModel):
    _page: int = 1
    _limit: int = 20
    vt: int = 0
    datefrom: str
    dateto: str
