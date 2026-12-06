from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import literal, select

from src.exceptions import RoomUnvailableError
from src.models.bookings import BookingsOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import BookingDataMapper
from src.repositories.utils import rooms_ids_for_booking
from src.schemas.bookings import BookingAdd


class BookingsRepository(BaseRepository):
    model = BookingsOrm
    mapper = BookingDataMapper

    async def get_bookings_today(self):
        today = datetime.now(tz=ZoneInfo("Europe/Moscow")).date()
        query = select(BookingsOrm).filter_by(date_from=today)
        result = await self.session.execute(query)
        print(result)
        return [
            self.mapper.map_to_domain_entity(booking)
            for booking in result.scalars().all()
        ]

    async def add_booking(
        self,
        hotel_id: int,
        booking: BookingAdd,
    ):
        available_room_ids = rooms_ids_for_booking(
            hotel_id=hotel_id,
            date_from=booking.date_from,
            date_to=booking.date_to,
        )
        query = select(literal(booking.room_id).in_(available_room_ids))
        result = await self.session.execute(query)

        if not result.scalar_one():
            raise RoomUnvailableError("На выбранные даты нет свободных номеров")
        return await self.add(booking)
