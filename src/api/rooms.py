from datetime import date

from fastapi import APIRouter, Depends, HTTPException

from src.api.dependencies import DBDep, PaginationDep, date_range
from src.exceptions import (
    BadDataException,
    HotelNotFoundException,
    ObjectMultipleResultsDeleteException,
    ObjectMultipleResultsEditException,
    RoomNotFoundException,
)
from src.schemas.rooms import RoomCreate, RoomUpdatePatch, RoomUpdatePUT
from src.services.rooms import RoomsService

router = APIRouter(prefix="/hotels/{hotel_id}/rooms", tags=["Комнаты"])


@router.get("/{room_id}", summary="Получить комнату по ID")
async def get_hotel_room_by_id(
    db: DBDep,
    hotel_id: int,
    room_id: int,
):
    try:
        return await RoomsService(db).get_room_by_id(
            hotel_id=hotel_id,
            room_id=room_id,
        )
    except RoomNotFoundException as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc


@router.get("/", dependencies=[Depends(date_range)])
async def get_rooms(
    hotel_id: int,
    db: DBDep,
    pagination: PaginationDep,
    date_to: date,
    date_from: date,
):
    return await RoomsService(db).get_filtered_by_time(
        pagination=pagination,
        hotel_id=hotel_id,
        date_to=date_to,
        date_from=date_from,
    )


@router.post("/", summary="Создать комнату в отеле")
async def create_hotel_room(
    db: DBDep,
    hotel_id: int,
    room: RoomCreate,
):
    try:
        created_room = await RoomsService(db).create_room(hotel_id=hotel_id, room=room)
    except HotelNotFoundException as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc
    return {"status": "OK", "data": created_room}


@router.put("/{room_id}", summary="Полностью обновить комнату")
async def update_hotel_room_put(
    db: DBDep,
    hotel_id: int,
    room_id: int,
    room: RoomUpdatePUT,
):
    try:
        updated_room = await RoomsService(db).update_room(
            hotel_id=hotel_id,
            room_id=room_id,
            room=room,
        )
    except (HotelNotFoundException, RoomNotFoundException) as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc
    except BadDataException as exc:
        raise HTTPException(status_code=422, detail=exc.detail) from exc
    except ObjectMultipleResultsEditException as exc:
        raise HTTPException(status_code=400, detail=exc.detail) from exc

    return {"status": "OK", "data": updated_room}


@router.patch("/{room_id}", summary="Частично обновить комнату")
async def update_hotel_room_patch(
    db: DBDep,
    hotel_id: int,
    room_id: int,
    room: RoomUpdatePatch,
):
    try:
        updated_room = await RoomsService(db).update_room(
            hotel_id=hotel_id,
            room_id=room_id,
            room=room,
        )
    except (HotelNotFoundException, RoomNotFoundException) as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc
    except BadDataException as exc:
        raise HTTPException(status_code=422, detail=exc.detail) from exc
    except ObjectMultipleResultsEditException as exc:
        raise HTTPException(status_code=400, detail=exc.detail) from exc

    return {"status": "OK", "data": updated_room}


@router.delete("/{room_id}", summary="Удалить комнату")
async def delete_hotel_room(db: DBDep, hotel_id: int, room_id: int):
    try:
        deleted_room = await RoomsService(db).delete_room(
            hotel_id=hotel_id,
            room_id=room_id,
        )
    except RoomNotFoundException as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc
    except ObjectMultipleResultsDeleteException as exc:
        raise HTTPException(status_code=400, detail=exc.detail) from exc

    return {"status": "OK", "data": deleted_room}
