from datetime import date

from src.schemas.bookings import BookingAdd


async def test_bookings_crud(db):
    user_id = (await db.users.get_all())[0].id
    room_id = (await db.rooms.get_all())[0].id

    # Добавление
    booking_data = BookingAdd(
        room_id=room_id,
        user_id=user_id,
        date_from=date(year=2026, month=12, day=12),
        date_to=date(year=2027, month=1, day=1),
        price=1000,
    )
    created_booking = await db.bookings.add(booking_data)
    assert created_booking

    # Получение
    retrieved_booking = await db.bookings.get_one_or_none(id=created_booking.id)
    assert retrieved_booking

    # Изменение
    updated_data = BookingAdd(
        room_id=room_id,
        user_id=user_id,
        date_from=date(year=2026, month=12, day=12),
        date_to=date(year=2027, month=1, day=8),
        price=25000,
    )
    updated_booking = await db.bookings.edit(
        updated_data,
        id=created_booking.id,
    )

    # Проверка изменения
    updated_booking = await db.bookings.get_one_or_none(
        id=created_booking.id,
    )
    assert updated_booking.price == 25000

    # Удаление
    await db.bookings.delete(
        id=created_booking.id,
    )
    deleted_booking = await db.bookings.get_one_or_none(
        id=created_booking.id,
    )

    assert deleted_booking is None
