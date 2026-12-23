from typing import Annotated

from fastapi import APIRouter, Body, HTTPException, Response

from src.api.dependencies import DBDep, UserIdDep
from src.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
    UserNotRegisteredException,
    VerificationException,
)
from src.schemas.users import UserRequestAdd
from src.services.auth import AuthService

router = APIRouter(prefix="/auth")


@router.post("/register", summary="Регистрация")
async def register(
    db: DBDep,
    user: Annotated[
        UserRequestAdd,
        Body(
            openapi_examples={
                "1": {
                    "summary": "Иванов Иван Иваныч",
                    "value": {
                        "email": "ivanov@blabla.com",
                        "password": "ivanchik2003",
                    },
                }
            }
        ),
    ],
):
    try:
        await AuthService(db).register_user(user)
    except UserAlreadyExistsException as exc:
        raise HTTPException(status_code=409, detail=exc.detail) from exc
    return {"status": "OK"}


@router.post("/login", summary="Логин")
async def login(
    db: DBDep,
    user: Annotated[UserRequestAdd, Body()],
    response: Response,
):
    try:
        access_token = await AuthService(db).login(user)
    except (UserNotRegisteredException, VerificationException) as exc:
        raise HTTPException(status_code=401, detail=exc.detail) from exc

    response.set_cookie(
        "access_token",
        access_token,
        httponly=True,
        secure=True,
        samesite="lax",
    )
    return {"access_token": access_token}


@router.post("/logout", summary="Выход")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"status": "OK"}


@router.get("/me", summary="Профиль")
async def profile(
    user_id: UserIdDep,
    db: DBDep,
):
    try:
        user = await AuthService(db).get_profile(user_id)
    except UserNotFoundException as exc:
        raise HTTPException(status_code=404, detail=exc.detail)
    return {
        "user_id": user.id,
        "email": user.email,
    }
