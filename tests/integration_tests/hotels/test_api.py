async def test_get_hotels(ac):
    response = await ac.get(
        "/hotels/",
        params={
            "date_from": "2026-12-12",
            "date_to": "2027-01-01",
        },
    )
    assert response.status_code == 200
