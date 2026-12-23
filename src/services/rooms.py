from datetime import date

from src.api.dependencies import Pagination
from src.exceptions import (
    ObjectNotFoundException,
    RoomNotFoundException,
)
from src.schemas.facilities import RoomFacilityCreate
from src.schemas.rooms import (
    RoomAdd,
    RoomCreate,
    RoomResponse,
    RoomUpdatePatch,
    RoomUpdatePUT,
    RoomWithRels,
)
from src.services.base import BaseService
from src.services.hotels import HotelsService


class RoomsService(BaseService):
    async def get_room_with_check(
        self,
        room_id: int,
    ) -> RoomResponse:
        try:
            return await self.db.rooms.get_one(
                id=room_id,
            )
        except ObjectNotFoundException as exc:
            raise RoomNotFoundException from exc

    async def get_room_by_id(self, hotel_id: int, room_id: int) -> RoomWithRels:
        try:
            return await self.db.rooms.get_one_with_rels(
                hotel_id=hotel_id,
                id=room_id,
            )
        except ObjectNotFoundException as exc:
            raise RoomNotFoundException from exc

    async def get_filtered_by_time(
        self,
        hotel_id: int,
        pagination: Pagination,
        date_from: date,
        date_to: date,
    ) -> list[RoomWithRels]:
        return await self.db.rooms.get_filtered_by_time(
            limit=pagination.per_page,
            offset=pagination.per_page * (pagination.page - 1),
            hotel_id=hotel_id,
            date_from=date_from,
            date_to=date_to,
        )

    async def create_room(self, hotel_id: int, room: RoomCreate) -> RoomResponse:
        await HotelsService(self.db).check_hotel(hotel_id)
        new_room = RoomAdd(
            hotel_id=hotel_id,
            **room.model_dump(exclude={"facility_ids"}),
        )
        created_room = await self.db.rooms.add(schema=new_room)
        rooms_facilities = [
            RoomFacilityCreate(room_id=created_room.id, facility_id=f_id)
            for f_id in (room.facility_ids or [])
        ]
        await self.db.room_facilities.add_bulk(rooms_facilities)
        await self.db.commit()
        return created_room

    async def update_room(
        self,
        hotel_id: int,
        room_id: int,
        room: RoomUpdatePUT | RoomUpdatePatch,
    ) -> RoomResponse:
        await HotelsService(self.db).check_hotel(hotel_id)
        partial = isinstance(room, RoomUpdatePatch)
        try:
            # если PUT, или пользователь передал хотя бы одно поле комнаты, помимо удобств
            if not partial or room.model_fields_set - {"facility_ids"}:
                updated_room = await self.db.rooms.edit(
                    schema=room,
                    hotel_id=hotel_id,
                    id=room_id,
                    exclude_unset=partial,
                    exclude={"facility_ids"},
                )
            else:
                updated_room = await self.db.rooms.get_one(
                    id=room_id,
                    hotel_id=hotel_id,
                )

        except ObjectNotFoundException as exc:
            raise RoomNotFoundException from exc

        # отдельная обработка удобств
        if room.facility_ids is not None:
            result = await self.db.room_facilities.set_rooms_facilities(
                room_id=room_id,
                facility_ids=room.facility_ids,
            )
            response_ids = result["new_ids"]
        else:
            links = await self.db.room_facilities.get_all(room_id=room_id)
            response_ids = {link.facility_id for link in links}

        await self.db.commit()
        updated_room.facility_ids = sorted(response_ids)
        return updated_room

    async def delete_room(self, hotel_id: int, room_id: int) -> RoomResponse:
        try:
            deleted_room = await self.db.rooms.delete(hotel_id=hotel_id, id=room_id)
        except ObjectNotFoundException as exc:
            raise RoomNotFoundException from exc

        await self.db.commit()
        return deleted_room
