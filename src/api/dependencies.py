from datetime import date
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from pydantic import BaseModel, Field

from src.database import async_session_maker
from src.exceptions import InvalidTokenException
from src.services.auth import AuthService
from src.utils.db_manager import DBManager


class Pagination(BaseModel):
    page: int = Field(1, ge=1)
    per_page: int = Field(10, ge=5, le=30)


PaginationDep = Annotated[Pagination, Depends()]


def get_access_token(request: Request):
    access_token = request.cookies.get("access_token")
    if access_token is None:
        raise HTTPException(status_code=401, detail="Пользователь не аутентифицирован.")
    return access_token


def get_current_user_id(token: Annotated[str, Depends(get_access_token)]) -> int:
    try:
        decode_token = AuthService().decode_token(token)
    except InvalidTokenException as exc:
        raise HTTPException(status_code=401, detail=exc.detail) from exc
    try:
        return int(decode_token["sub"])
    except (KeyError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=401, detail="Некорректный токен.") from exc


UserIdDep = Annotated[int, Depends(get_current_user_id)]


def get_db_manager():
    return DBManager(session_factory=async_session_maker)


async def get_db():
    async with get_db_manager() as db:
        yield db


DBDep = Annotated[DBManager, Depends(get_db)]


def date_range(
    date_from: date,
    date_to: date,
):
    if date_to <= date_from:
        raise HTTPException(
            status_code=422, detail="Дата выезда должна быть позже даты заезда."
        )
    return date_from, date_to


DateRangeDep = Annotated[tuple[date, date], Depends(date_range)]
