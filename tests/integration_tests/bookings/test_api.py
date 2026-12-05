import pytest


@pytest.mark.parametrize(
    "room_id, date_from, date_to, status_code",
    [
        (1, "2026-12-12", "2026-12-21", 200),
        (1, "2026-12-13", "2026-12-22", 200),
        (1, "2026-12-14", "2026-12-23", 200),
        (1, "2026-12-15", "2026-12-24", 200),
        (1, "2026-12-16", "2026-12-25", 200),
        (1, "2026-12-17", "2026-12-26", 409),
        (1, "2026-12-28", "2027-01-05", 200),
    ],
)
async def test_add_booking(
    room_id,
    date_from,
    date_to,
    status_code,
    authenticated_ac,
    db,
):
    response = await authenticated_ac.post(
        "/bookings/",
        json={
            "room_id": room_id,
            "date_from": date_from,
            "date_to": date_to,
        },
    )

    assert response.status_code == status_code
    if status_code == 200:
        res = response.json()
        assert isinstance(res, dict)
        assert res["status"] == "OK"
        assert "booking" in res


@pytest.fixture(scope="function")
async def delete_all_bookings(db):
    await db.bookings.delete_bulk()
    await db.commit()


@pytest.mark.parametrize(
    "room_id, date_from, date_to, booked_rooms",
    [
        (1, "2027-03-01", "2027-03-04", 1),
        (1, "2027-03-01", "2027-03-04", 2),
        (1, "2027-03-01", "2027-03-04", 3),
    ],
)
async def test_add_and_get_bookings(
    room_id, date_from, date_to, booked_rooms, authenticated_ac, delete_all_bookings
):
    for _ in range(booked_rooms):
        response = await authenticated_ac.post(
            "/bookings/",
            json={
                "room_id": room_id,
                "date_from": date_from,
                "date_to": date_to,
            },
        )
        assert response.status_code == 200
        assert response.json()["status"] == "OK"

    response = await authenticated_ac.get("/bookings/me")
    assert response.status_code == 200
    assert len(response.json()) == booked_rooms
