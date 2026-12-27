# Первая бронь

[Запустите проект](../README.md#быстрый-запуск) и дождитесь, пока откроется [Swagger UI](http://localhost:8000/docs).

В отеле `Forest` остался один номер `Standard`. Гость бронирует его с 10 по 13 июля 2030 года. Посмотрим, как изменится выдача и сможет ли следующий гость заехать 13 июля.

| Действие | Ответ API |
| --- | --- |
| Найти номер с 10 по 13 июля | В списке один `Standard` |
| Забронировать три ночи по 3500 | `200 OK`, поле `booking.total_cost` равно `10500` |
| Повторить бронь на те же даты | `409 Conflict` |
| Снова запросить свободные номера на эти даты | `[]` |
| Посмотреть свои брони | Одна запись в `GET /bookings/me` |
| Найти номер с 13 по 14 июля | `Standard` снова доступен |

## Запуск примера

Можно запускать пример повторно: скрипт берёт ID из ответов API. После каждого запуска в PostgreSQL останутся записи о новом госте, отеле, номере и брони.

Откройте Python внутри запущенного контейнера бэкенда:

```sh
docker compose exec booking_backend_service python -q
```

Вставьте код в консоль Python. Библиотека `httpx` уже есть в образе. При входе API ставит cookie с флагом `Secure`. Для локальной проверки по HTTP скрипт берёт токен из ответа `/auth/login` и передаёт его в заголовке `Cookie`.

```python
from uuid import uuid4

import httpx

client = httpx.Client(base_url="http://127.0.0.1:8000", timeout=15)
guest = {"email": f"guest-{uuid4().hex[:8]}@example.com", "password": uuid4().hex}
client.post("/auth/register", json=guest).raise_for_status()
token = client.post("/auth/login", json=guest).raise_for_status().json()["access_token"]
client.headers["Cookie"] = f"access_token={token}"

hotel = {"title": "Forest", "location": "Kazan"}
hotel_id = client.post("/hotels/", json=hotel).raise_for_status().json()["data"]["id"]
path = f"/hotels/{hotel_id}/rooms/"
room = {"title": "Standard", "price": 3500, "quantity": 1}
room_id = client.post(path, json=room).raise_for_status().json()["data"]["id"]

dates = {"date_from": "2030-07-10", "date_to": "2030-07-13"}
print("Before:", client.get(path, params=dates).raise_for_status().json())
payload = {"room_id": room_id, **dates}
res = client.post("/bookings/", json=payload).raise_for_status()
print("Total:", res.json()["booking"]["total_cost"])
print("Repeat:", client.post("/bookings/", json=payload).status_code)
print("After:", client.get(path, params=dates).raise_for_status().json())
print("My bookings:", client.get("/bookings/me").raise_for_status().json())
```

Для проверки заезда 13 июля выполните в той же сессии:

```python
next_dates = {"date_from": "2030-07-13", "date_to": "2030-07-14"}
print(client.get(path, params=next_dates).raise_for_status().json())
client.close()
exit()
```

## Поиск после бронирования

[Найти отели в Казани с 13 по 16 июля](http://localhost:8000/hotels/?date_from=2030-07-13&date_to=2030-07-16&substring=Kazan&page=1&per_page=10). После запуска примера на пустой базе в выдаче появится `Forest`.

Фильтр `substring` ищет в названии и адресе без учёта регистра. Обе даты обязательны. Если гость указал для выезда день заезда или более раннюю дату, поиск вернёт `422`.

В списках с пагинацией `page` начинается с 1, `per_page` принимает значения от 5 до 30. По умолчанию API возвращает первые 10 записей.

## Как изменить удобства номера

Передайте в `PATCH` только те поля, которые хотите изменить. Если у номера уже есть удобства с ID 1, 2 и 3, результат зависит от тела запроса:

| Тело запроса | Удобства после изменения |
| --- | --- |
| `{"price": 4000}` | Сохранятся 1, 2 и 3 |
| `{"facility_ids": []}` | Список станет пустым |
| `{"facility_ids": [1, 3, 4]}` | Останутся 1 и 3, добавится 4, если такое удобство есть в базе |

## Когда обновится список удобств

[Сервис удобств](../src/services/facilities.py) проверяет Redis по ключу `facilities:page:1:per_page:10`. Если ключа нет, сервис читает страницу из PostgreSQL и сохраняет её в Redis на 10 секунд. Поэтому после добавления удобства список может обновиться с задержкой.

## Обработка изображений

В Swagger UI отправьте PNG или JPEG через `POST /images/`. Бэкенд сохранит оригинал под уникальным именем в томе `booking-images`. Этот том доступен и бэкенду, и воркеру. [Воркер](../src/tasks/tasks.py) получит путь через Redis и создаст три JPEG-копии с сохранением пропорций.

```sh
docker compose logs --tail 30 booking_celery_worker_service
docker compose exec booking_backend_service ls -lh /app/src/static/images
```

Рядом с оригиналом появятся файлы с суффиксами `_1000.jpg`, `_500.jpg` и `_200.jpg`. Число обозначает ширину в пикселях. API пока не связывает фотографию с конкретным отелем.
