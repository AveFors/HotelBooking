from services.rooms import RoomsService
from src.api.dependencies import Pagination
from src.schemas.bookings import BookingAdd, BookingCreate, BookingResponse
from src.services.base import BaseService


class BookingsService(BaseService):
    async def create_booking(
        self,
        user_id: int,
        booking: BookingCreate,
    ) -> BookingResponse:
        room = await RoomsService(self.db).get_room_with_check(
            room_id=booking.room_id,
        )

        booking_data = BookingAdd(
            **booking.model_dump(),
            user_id=user_id,
            price=room.price,
        )

        added_booking = await self.db.bookings.add_booking(
            hotel_id=room.hotel_id,
            booking=booking_data,
        )

        await self.db.commit()

        return added_booking

    async def get_all_bookings(
        self,
        pagination: Pagination,
    ) -> list[BookingResponse]:
        return await self.db.bookings.get_all_by_pagination(
            limit=pagination.per_page,
            offset=(pagination.per_page * (pagination.page - 1)),
        )

    async def get_all_my_bookings(
        self,
        user_id: int,
        pagination: Pagination,
    ) -> list[BookingResponse]:
        return await self.db.bookings.get_all_by_pagination(
            limit=pagination.per_page,
            offset=(pagination.per_page * (pagination.page - 1)),
            user_id=user_id,
        )
