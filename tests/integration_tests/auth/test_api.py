import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app


@pytest.fixture(scope="function")
async def fresh_ac():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="https://test") as fresh_ac:
        yield fresh_ac


@pytest.mark.parametrize(
    "email, password",
    [
        ("vanyaskvortz@mail.ru", "3344"),
        ("kseniakodush@gmail.ru", "5678"),
    ],
)
async def test_auth_flow(
    email,
    password,
    fresh_ac,
):
    # Регистрация
    response_create_user = await fresh_ac.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )
    assert response_create_user.status_code == 200, response_create_user.text
    assert response_create_user.json()["status"] == "OK"

    # Аутентификация
    response_after_login = await fresh_ac.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )
    assert response_after_login.status_code == 200, response_after_login.text
    assert "access_token" in response_after_login.json()
    assert response_after_login.cookies
    assert "access_token" in response_after_login.cookies

    cookies_access_token = response_after_login.cookies["access_token"]

    assert response_after_login.json()["access_token"] == cookies_access_token

    # ПРОФИЛЬ
    profile = (await fresh_ac.get("/auth/me")).json()

    assert isinstance(profile["user_id"], int)
    assert isinstance(profile["email"], str)
    assert profile["email"] == email
    assert "password" not in profile
    assert "hashed_password" not in profile

    # Логаут
    await fresh_ac.post("/auth/logout")

    assert "access_token" not in fresh_ac.cookies

    # Проверка логаута
    response_after_logout = await fresh_ac.get("/auth/me")
    assert response_after_logout.status_code == 401, response_after_logout.text
