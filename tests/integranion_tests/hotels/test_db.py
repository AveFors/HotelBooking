from src.database import async_session_maker_null_pool
from src.schemas.hotels import HotelCreate
from src.utils.db_manager import DBManager


async def test_add_hotel():
    hotel = HotelCreate(title="Hotel 5 stars", location="Сочи")
    async with DBManager(session_factory=async_session_maker_null_pool) as db:
        await db.hotels.add(hotel)
        await db.commit()
