from src.schemas.facilities import FacilityCreate


async def test_get_facilities(ac):
    response = await ac.get("/facilities/")

    assert response.status_code == 200, response.text
    assert isinstance(response.json(), list)


async def test_create_facility(ac, db):
    response = await ac.post("/facilities/", json={"title": "Facility 1"})

    assert response.status_code == 200

    facility_id = response.json()["facility"]["id"]
    facility = await db.facilities.get_one_or_none(id=facility_id)

    assert facility is not None
    assert response.json()["facility"]["title"] == "Facility 1"


async def test_get_facility_by_id(ac, db):
    facility_data = FacilityCreate(title="Facility 2")
    facility = await db.facilities.add(facility_data)
    await db.commit()

    response = await ac.get(f"/facilities/{facility.id}")

    assert response.status_code == 200, response.text
    assert response.json()["id"] == facility.id
    assert response.json()["title"] == "Facility 2"
