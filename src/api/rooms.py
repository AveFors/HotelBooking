from datetime import date

from fastapi import APIRouter, Depends, HTTPException

from src.api.dependencies import DBDep, PaginationDep, date_range
from src.exceptions import (
    BadDataException,
    ObjectMultipleResultsDeleteException,
    ObjectMultipleResultsEditException,
    ObjectNotFoundException,
)
from src.schemas.facilities import RoomFacilityCreate
from src.schemas.rooms import RoomAdd, RoomCreate, RoomUpdatePatch, RoomUpdatePUT

router = APIRouter(prefix="/hotels/{hotel_id}/rooms", tags=["Комнаты"])


@router.get("/{room_id}", summary="Получить комнату по ID")
async def get_hotel_room_by_id(
    db: DBDep,
    hotel_id: int,
    room_id: int,
):
    try:
        room = await db.rooms.get_one_with_rels(
            hotel_id=hotel_id,
            id=room_id,
        )
    except ObjectNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="Комната не найдена.",
        )

    return room


@router.get("/", dependencies=[Depends(date_range)])
async def get_rooms(
    hotel_id: int,
    db: DBDep,
    pagination: PaginationDep,
    date_to: date,
    date_from: date,
):
    return await db.rooms.get_filtered_by_time(
        limit=pagination.per_page,
        offset=pagination.per_page * (pagination.page - 1),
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
        await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail=exc.detail,
        )
    new_room = RoomAdd(hotel_id=hotel_id, **room.model_dump())
    created_room = await db.rooms.add(schema=new_room)

    rooms_facilities = [
        RoomFacilityCreate(room_id=created_room.id, facility_id=f_id)
        for f_id in (room.facility_ids or [])
    ]

    await db.room_facilities.add_bulk(rooms_facilities)
    await db.commit()
    return {"status": "OK", "data": created_room}


@router.put("/{room_id}", summary="Полностью обновить комнату")
async def update_hotel_room_put(
    db: DBDep,
    hotel_id: int,
    room_id: int,
    room: RoomUpdatePUT,
):
    try:
        update_room = await db.rooms.edit(
            room,
            hotel_id=hotel_id,
            id=room_id,
            exclude={"facility_ids"},
        )
    except BadDataException as exc:
        raise HTTPException(status_code=422, detail=exc.detail)

    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail=exc.detail,
        )

    except ObjectMultipleResultsEditException as exc:
        raise HTTPException(
            status_code=400,
            detail=exc.detail,
        )

    result = await db.room_facilities.set_rooms_facilities(
        room_id=room_id,
        facility_ids=room.facility_ids,
    )

    await db.commit()
    update_room.facility_ids = sorted(result["new_ids"])
    return {"status": "OK", "data": update_room}


@router.patch("/{room_id}", summary="Частично обновить комнату")
async def update_hotel_room_patch(
    db: DBDep,
    hotel_id: int,
    room_id: int,
    room: RoomUpdatePatch,
):
    values = room.model_dump(
        exclude_unset=True,
        exclude={"facility_ids"},
    )
    if values:
        try:
            update_room = await db.rooms.edit(
                room,
                hotel_id=hotel_id,
                id=room_id,
                exclude_unset=True,
                exclude={"facility_ids"},
            )
        except ObjectNotFoundException as exc:
            raise HTTPException(
                status_code=404,
                detail=exc.detail,
            )
    else:
        try:
            update_room = await db.rooms.get_one(
                id=room_id,
                hotel_id=hotel_id,
            )
        except ObjectNotFoundException as exc:
            raise HTTPException(
                status_code=404,
                detail=exc.detail,
            )

    if room.facility_ids is not None:
        result = await db.room_facilities.set_rooms_facilities(
            room_id=room_id,
            facility_ids=room.facility_ids,
        )
        response_ids = result["new_ids"]
    else:
        links = await db.room_facilities.get_all(room_id=room_id)
        response_ids = {link.facility_id for link in links}

    await db.commit()
    update_room.facility_ids = sorted(response_ids)
    return {"status": "OK", "data": update_room}


@router.delete("/{room_id}", summary="Удалить комнату")
async def delete_hotel_room(db: DBDep, hotel_id: int, room_id: int):
    try:
        delete_room = await db.rooms.delete(
            hotel_id=hotel_id,
            id=room_id,
        )
    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail=exc.detail,
        )

    except ObjectMultipleResultsDeleteException as exc:
        raise HTTPException(
            status_code=400,
            detail=exc.detail,
        )
    await db.commit()
    return {"status": "OK", "data": delete_room}
