import json

from src.api.dependencies import Pagination
from src.exceptions import FacilityNotFoundException, ObjectNotFoundException
from src.init_redis import redis
from src.schemas.facilities import FacilityCreate, FacilityResponse
from src.services.base import BaseService


class FacilitiesService(BaseService):
    async def get_facilities(self, pagination: Pagination) -> list[FacilityResponse]:
        cache_key = f"facilities:page:{pagination.page}:per_page:{pagination.per_page}"
        facilities_in_cache = await redis.get(
            cache_key,
        )
        if facilities_in_cache is None:
            facilities = await self.db.facilities.get_all_by_pagination(
                limit=pagination.per_page,
                offset=pagination.per_page * (pagination.page - 1),
            )
            dict_facilities = [facility.model_dump() for facility in facilities]
            facilities_for_cache = json.dumps(dict_facilities)
            await redis.set(
                cache_key,
                facilities_for_cache,
                expire=10,
            )
            return facilities
        else:
            returning_cached_facilities = json.loads(facilities_in_cache)

            return returning_cached_facilities

    async def get_facility_by_id(
        self,
        facility_id: int,
    ) -> FacilityResponse:
        try:
            return await self.db.facilities.get_one(id=facility_id)
        except ObjectNotFoundException:
            raise FacilityNotFoundException

    async def create_facility(
        self,
        schema: FacilityCreate,
    ) -> FacilityResponse:
        facility = await self.db.facilities.add(schema)
        await self.db.commit()
        return facility
