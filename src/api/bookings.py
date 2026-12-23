from fastapi import APIRouter, HTTPException

from services.bookings import BookingsService
from src.api.dependencies import DBDep, PaginationDep, UserIdDep
from src.exceptions import RoomNotFoundException, RoomUnvailableError
from src.schemas.bookings import BookingCreate, BookingResponse

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.post("/", summary="Создание бронирования")
async def create_booking(
    user_id: UserIdDep,
    booking: BookingCreate,
    db: DBDep,
) -> dict:
    try:
        booking = await BookingsService(db).create_booking(
            user_id=user_id,
            booking=booking,
        )
    except RoomNotFoundException as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc
    except RoomUnvailableError as exc:
        raise HTTPException(status_code=409, detail=exc.detail) from exc

    return {"status": "OK", "booking": booking}


@router.get("/", summary="Получение всех бронирований")
async def get_all_bookings(
    db: DBDep,
    pagination: PaginationDep,
) -> list[BookingResponse]:
    return await BookingsService(db).get_all_bookings(
        pagination=pagination,
    )


@router.get("/me", summary="Получение своих бронирований")
async def get_all_my_bookings(
    db: DBDep,
    user_id: UserIdDep,
    pagination: PaginationDep,
) -> list[BookingResponse]:
    return await BookingsService(db).get_all_my_bookings(
        user_id=user_id,
        pagination=pagination,
    )
