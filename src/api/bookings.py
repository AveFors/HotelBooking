from fastapi import APIRouter, HTTPException

from src.api.dependencies import DBDep, PaginationDep, UserIdDep
from src.exceptions import ObjectNotFoundException, RoomUnvailableError
from src.schemas.bookings import BookingAdd, BookingCreate, BookingResponse

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.post("/", summary="Создание бронирования")
async def create_booking(
    user_id: UserIdDep,
    booking: BookingCreate,
    db: DBDep,
) -> dict:
    try:
        room = await db.rooms.get_one(id=booking.room_id)
    except ObjectNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail="Комната не найдена.",
        )

    booking_data = BookingAdd(
        **booking.model_dump(),
        user_id=user_id,
        price=room.price,
    )
    try:
        added_booking = await db.bookings.add_booking(
            hotel_id=room.hotel_id,
            booking=booking_data,
        )
    except RoomUnvailableError as exc:
        raise HTTPException(
            status_code=409,
            detail=exc.detail,
        )
    await db.commit()

    return {"status": "OK", "booking": added_booking}


@router.get("/", summary="Получение всех бронирований")
async def get_all_bookings(
    db: DBDep,
    pagination: PaginationDep,
) -> list[BookingResponse]:
    return await db.bookings.get_all_by_pagination(
        limit=pagination.per_page,
        offset=(pagination.per_page * (pagination.page - 1)),
    )


@router.get("/me", summary="Получение своих бронирований")
async def get_all_my_bookings(
    db: DBDep,
    user_id: UserIdDep,
    pagination: PaginationDep,
) -> list[BookingResponse]:
    return await db.bookings.get_all_by_pagination(
        limit=pagination.per_page,
        offset=(pagination.per_page * (pagination.page - 1)),
        user_id=user_id,
    )
