from src.schemas.hotels import HotelCreate


async def test_add_hotel(db):
    hotel = HotelCreate(title="Hotel 5 stars", location="Сочи")
    await db.hotels.add(hotel)
    await db.commit()
