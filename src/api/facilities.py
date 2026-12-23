from typing import Annotated

from fastapi import APIRouter, Body, HTTPException

from exceptions import FacilityNotFoundException
from services.facilities import FacilitiesService
from src.api.dependencies import DBDep, PaginationDep
from src.schemas.facilities import FacilityCreate, FacilityResponse

router = APIRouter(prefix="/facilities", tags=["Удобства"])


@router.get("/")
async def get_facilities(
    db: DBDep,
    pagination: PaginationDep,
) -> list[FacilityResponse]:
    return await FacilitiesService(db).get_facilities(
        pagination=pagination,
    )


@router.get("/{facility_id}")
async def get_facility_by_id(
    facility_id: int,
    db: DBDep,
):
    try:
        return await FacilitiesService(db).get_facility_by_id(
            facility_id=facility_id,
        )
    except FacilityNotFoundException as exc:
        raise HTTPException(
            status_code=404,
            detail=exc.detail,
        )


@router.post("/")
async def create_facility(
    db: DBDep,
    schema: Annotated[FacilityCreate, Body()],
):
    facility = await FacilitiesService(db).create_facility(schema=schema)
    return {"status": "OK", "facility": facility}
