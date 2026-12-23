from datetime import date
from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    Depends,
    HTTPException,
    Query,
)

from src.api.dependencies import DBDep, PaginationDep, date_range
from src.exceptions import BadDataException, ObjectNotFoundException
from src.schemas.hotels import (
    HotelCreate,
    HotelResponse,
    HotelUpdatePatch,
    HotelUpdatePUT,
)
from src.services.hotels import HotelsService

router = APIRouter(prefix="/hotels", tags=["Отели"])


@router.get(
    "/",
    summary="Получить все отели",
    dependencies=[
        Depends(date_range),
    ],
)
async def get_hotels(
    db: DBDep,
    pagination: PaginationDep,
    date_from: date,
    date_to: date,
    substring: Annotated[str | None, Query(min_length=2)] = None,
) -> list[HotelResponse]:
    return await HotelsService(db).get_filtered_by_time(
        pagination=pagination,
        substring=substring,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/{hotel_id}", summary="Получить отель по айди")
async def get_hotel_by_id(
    db: DBDep,
    hotel_id: int,
) -> HotelResponse:
    try:
        return await HotelsService(db).get_hotel_by_id(hotel_id=hotel_id)
    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail="Такого отеля не существует.",
        ) from exc


@router.post(
    "/",
    summary="Создание отеля",
    description="<h1> Создаем отель с переданными данными. </h1>",
)
async def create_hotel(
    db: DBDep,
    hotel: Annotated[
        HotelCreate,
        Body(
            openapi_examples={
                "1": {
                    "summary": "Сочи",
                    "value": {
                        "title": "Отель в Сочи",
                        "location": "г. Сочи улица Пушкина",
                    },
                },
                "2": {
                    "summary": "Москва",
                    "value": {
                        "title": "Отель в Москве",
                        "location": "г. Москва улица Колотушкина",
                    },
                },
            }
        ),
    ],
) -> dict:
    hotel = await HotelsService(db).create_hotel(hotel=hotel)
    return {"status": "OK", "data": hotel}


@router.put("/{hotel_id}", summary="Изменение отеля(PUT).")
async def update_put_hotel(
    db: DBDep,
    hotel_id: int,
    hotel: HotelUpdatePUT,
) -> dict:
    try:
        hotel = await HotelsService(db).update_put_hotel(
            hotel=hotel,
            hotel_id=hotel_id,
        )
    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail=exc.detail,
        ) from exc
    return {"status": "OK", "data": hotel}


@router.patch("/{hotel_id}", summary="Изменения отеля(PATCH)")
async def update_patch_hotel(
    db: DBDep,
    hotel_id: int,
    hotel: HotelUpdatePatch,
) -> dict:
    try:
        hotel = await HotelsService(db).update_patch_hotel(
            hotel=hotel,
            hotel_id=hotel_id,
        )
    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail=exc.detail,
        )
    except BadDataException as exc:
        raise HTTPException(
            status_code=422,
            detail=exc.detail,
        )
    return {"status": "OK", "data": hotel}


@router.delete("/{hotel_id}", summary="Удаление отеля.")
async def delete_hotel(db: DBDep, hotel_id: int) -> dict:
    try:
        hotel = await HotelsService(db).delete_hotel(hotel_id=hotel_id)
    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail=exc.detail,
        )
    return {"status": "OK", "data": hotel}
