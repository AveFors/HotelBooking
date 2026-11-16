import pytest
from pathlib import Path
from httpx import ASGITransport, AsyncClient
import json

from src.schemas.hotels import HotelCreate
from src.schemas.rooms import RoomAdd
from src.config import settings
from src.database import Base, engine_null_pool
from src.models import *
from src.main import app
from src.database import async_session_maker_null_pool
from src.utils.db_manager import DBManager


TESTS_DIR = Path(__file__).parent.resolve()


@pytest.fixture(scope="session", autouse=True)
def check_test_mode():
    assert settings.MODE == "TEST"


@pytest.fixture(scope="function")
async def db():
    async with DBManager(
        session_factory=async_session_maker_null_pool,
    ) as db:
        yield db


@pytest.fixture(scope="session")
async def ac():
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.fixture(scope="session", autouse=True)
async def setup_database(check_test_mode):
    async with engine_null_pool.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    with open(
        file=TESTS_DIR / "mock_hotels.json",
        encoding="utf-8",
    ) as file:
        hotels_data = json.load(file)

    with open(
        file=TESTS_DIR / "mock_rooms.json",
        encoding="utf-8",
    ) as file:
        rooms_data = json.load(file)

    hotels = [HotelCreate.model_validate(hotel) for hotel in hotels_data]
    rooms = [RoomAdd.model_validate(room) for room in rooms_data]

    async with DBManager(
        session_factory=async_session_maker_null_pool,
    ) as db:
        await db.hotels.add_bulk(hotels)
        await db.rooms.add_bulk(rooms)
        await db.commit()


@pytest.fixture(scope="session", autouse=True)
async def register_user(setup_database):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post(
            url="/auth/register",
            json={
                "email": "kot@pet.com",
                "password": "1234",
            },
        )
