from datetime import date

from src.api.dependencies import Pagination
from src.exceptions import HotelNotFoundException, ObjectNotFoundException
from src.schemas.hotels import (
    HotelCreate,
    HotelResponse,
    HotelUpdatePatch,
    HotelUpdatePUT,
)
from src.services.base import BaseService


class HotelsService(BaseService):
    async def get_filtered_by_time(
        self,
        pagination: Pagination,
        date_from: date,
        date_to: date,
        substring: str | None = None,
    ) -> list[HotelResponse]:
        return await self.db.hotels.get_filtered_by_time(
            limit=pagination.per_page,
            offset=pagination.per_page * (pagination.page - 1),
            substring=substring,
            date_from=date_from,
            date_to=date_to,
        )

    async def get_hotel_by_id(
        self,
        hotel_id: int,
    ) -> HotelResponse:
        return await self.db.hotels.get_one(id=hotel_id)

    async def create_hotel(
        self,
        hotel: HotelCreate,
    ) -> HotelResponse:
        hotel = await self.db.hotels.add(schema=hotel)
        await self.db.commit()
        return hotel

    async def update_put_hotel(
        self,
        hotel_id: int,
        hotel: HotelUpdatePUT,
    ) -> HotelResponse:
        hotel = await self.db.hotels.edit(
            schema=hotel,
            id=hotel_id,
        )
        await self.db.commit()
        return hotel

    async def update_patch_hotel(
        self,
        hotel_id: int,
        hotel: HotelUpdatePatch,
    ) -> HotelResponse:
        hotel = await self.db.hotels.edit(
            schema=hotel,
            id=hotel_id,
            exclude_none=True,
            exclude_unset=True,
        )
        await self.db.commit()
        return hotel

    async def delete_hotel(
        self,
        hotel_id: int,
    ) -> HotelResponse:
        hotel = await self.db.hotels.delete(id=hotel_id)
        await self.db.commit()
        return hotel

    async def check_hotel(self, hotel_id: int) -> None:
        try:
            await self.db.hotels.get_one(id=hotel_id)
        except ObjectNotFoundException as exc:
            raise HotelNotFoundException from exc
