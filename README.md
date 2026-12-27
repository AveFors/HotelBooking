# HotelBooking

![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![SQLAlchemy 2](https://img.shields.io/badge/SQLAlchemy-2.0-B3261E?logo=sqlalchemy&logoColor=white)
![PostgreSQL 17](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Redis 7.4](https://img.shields.io/badge/Redis-7.4-B82521?logo=redis&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?logo=celery&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-1769AA?logo=docker&logoColor=white)

**Асинхронный REST API для поиска отелей и бронирования номеров.** При создании брони клиент передаёт `room_id` и даты поездки. Сервер определяет гостя по JWT, проверяет доступность номера и фиксирует цену за ночь.

[Технические решения](#технические-решения) · [Архитектура](#архитектура) · [База данных](#схема-бд) · [Запуск](#быстрый-запуск) · [Пример брони](docs/examples.md) · [Тесты](#тесты) · [Ограничения](#ограничения)

## Технические решения

| Задача | Реализация |
| :--- | :--- |
| [Поиск свободных номеров](src/repositories/utils.py) | Два CTE считают брони на выбранные даты и вычитают их из количества номеров. Поиск отелей, выдача номеров и создание брони используют один и тот же подзапрос. |
| [Стоимость проживания](src/models/bookings.py) | Бронь хранит цену за ночь. Гибридное свойство `total_cost` вычисляет стоимость за весь срок проживания в Python и SQL. |
| [Обновление удобств](src/repositories/facilities.py) | При смене `[1, 2, 3]` на `[1, 3, 4]` репозиторий удаляет только связь с `2` и добавляет связь с `4`. Остальные строки не меняются. |
| [Загрузка удобств](src/repositories/rooms.py) | `selectinload` получает удобства для всей страницы номеров сразу. Так API избегает отдельного запроса для каждого номера (N+1). |
| [Транзакции](src/utils/db_manager.py) | `DBManager` передаёт репозиториям одну `AsyncSession`. [Сервис](src/services/rooms.py) сохраняет номер и его удобства в одной транзакции. При ошибке менеджер откатывает изменения. |
| [Аутентификация](src/services/auth.py) | Сервис хеширует пароли с помощью bcrypt. [API](src/api/auth.py) устанавливает JWT в cookie с флагами `HttpOnly` и `Secure`. |
| [Последний свободный номер](tests/integration_tests/bookings/test_api.py) | Тест создаёт пять броней на пересекающиеся даты. Шестой запрос получает `409 Conflict`, а на другие даты API принимает бронь. |

## Архитектура

[Docker Compose](docker-compose.yml) запускает пять сервисов. FastAPI обрабатывает запросы, а Celery выполняет фоновые задачи. При загрузке фотографии API передаёт воркеру через Redis только путь к файлу. Оригинал остаётся в общем томе.

```mermaid
flowchart LR
    Client["Клиент"] --> API["FastAPI"]
    API -->|SQLAlchemy| PG[(PostgreSQL)]
    API <-->|Кеш и очередь| R[(Redis)]
    Beat["Celery Beat"] -->|По расписанию| R
    R -->|Задачи| W["Celery Worker"]
    W -->|Заезды| PG
    API -->|Оригиналы| V[(booking-images)]
    W <-->|Фотографии| V
```

## Схема БД

```mermaid
erDiagram
    direction LR
    hotels ||--o{ rooms : "hotel_id"
    rooms ||--o{ bookings : "room_id"
    bookings }o--|| users : "user_id"
    rooms ||--o{ rooms_facilities : "room_id"
    rooms_facilities }o--|| facilities : "facility_id"
```

В `rooms` одна запись соответствует **типу номера**, например «Стандарт». Если в отеле пять таких номеров, у записи будет `quantity = 5`. Каждая бронь занимает один из них.

Связь номеров и удобств устроена через `rooms_facilities`. Ограничение `UNIQUE (room_id, facility_id)` не позволяет дважды добавить одно и то же удобство к типу номера.

[Модели SQLAlchemy](src/models/) · [Миграции Alembic](src/migrations/versions/)

## Как проходит `POST /bookings/`

1. [Роутер](src/api/bookings.py) принимает даты и ID номера. [Зависимость FastAPI](src/api/dependencies.py) получает ID гостя из JWT в cookie `access_token`.

2. [BookingsService](src/services/bookings.py) берёт цену из карточки номера. Клиент не может указать свою цену в запросе.

3. [Репозиторий](src/repositories/bookings.py) проверяет доступность. Если свободных номеров нет, роутер переводит исключение в `409 Conflict`. Иначе PostgreSQL возвращает запись через `INSERT … RETURNING`.

4. [Маппер](src/repositories/mappers/) преобразует ORM-объект в схему ответа Pydantic. Сервис фиксирует транзакцию, а API возвращает бронь.

## Доступность на выбранные даты

Дата выезда не входит в период проживания. Гость может заехать 13 июля, даже если в этот день другой гость выезжает. Условие пересечения дат в [запросе на SQLAlchemy](src/repositories/utils.py):

```sql
WHERE bookings.date_from < :date_to
  AND bookings.date_to > :date_from
```

Первый CTE группирует брони по `room_id`. Второй через `LEFT JOIN` сохраняет в выдаче и типы номеров без броней. Для них `COALESCE` подставляет ноль вместо `NULL`.

[Поиск отелей](src/repositories/hotels.py) оставляет отель в выдаче, если доступен хотя бы один тип номера. Перед записью брони API проверяет доступность ещё раз: за время поиска другой гость мог занять последний номер.

## Кеш и фоновые задачи

- [Redis](src/services/facilities.py) кеширует страницы списка удобств на 10 секунд. Номер и размер страницы входят в ключ.
- [Celery Worker](src/tasks/tasks.py) создаёт из оригинала три JPEG-копии шириной 1000, 500 и 200 пикселей.
- [Celery Beat](src/tasks/celery_app.py) каждые 5 секунд ставит в очередь задачу подсчёта заездов на сегодня. Воркер берёт дату по московскому времени и пишет результат в лог.

## Быстрый запуск

Нужны Docker с Linux-контейнерами и Compose v2. Создайте `.env` по [примеру настроек](docs/environment.md) в корне проекта.

Если внешняя сеть `MyNetwork` уже существует, пропустите первую команду.

```sh
docker network create MyNetwork
docker compose up --build -d
docker compose ps
```

При запуске бэкенд применит миграции Alembic. На новой базе список отелей пуст.

**[Swagger UI](http://localhost:8000/docs)** · [Пример бронирования](docs/examples.md) · [Локальная разработка](docs/development.md)

В примере гость бронирует последний номер на три ночи. Повторный запрос возвращает `409`, а заезд в день выезда остаётся доступным.

## Тесты

[Интеграционные тесты](tests/integration_tests/) отправляют запросы в FastAPI через HTTPX и работают с базой PostgreSQL. [Фикстуры](tests/conftest.py) подменяют обращения к кешу Redis.

- [Вход и выход](tests/integration_tests/auth/test_api.py): после выхода запрос профиля возвращает `401`.
- [Бронирования](tests/integration_tests/bookings/test_api.py): число броней в ответе `/bookings/me` совпадает с числом успешных запросов.
- [Репозиторий](tests/integration_tests/bookings/test_db.py): создание, чтение, изменение и удаление брони.

> [!WARNING]
> Фикстура пересоздаёт таблицы перед прогоном. [Запускайте тесты в отдельной БД](docs/development.md#тесты).

## Ограничения

- **Одновременные запросы.** Проверка и запись идут отдельными запросами. Два гостя могут забронировать последний номер одновременно.
- **Поиск на несколько ночей.** Две последовательные брони за период учитываются как два занятых номера, даже если в каждую ночь занят только один.
- **Права доступа.** Список всех броней открыт без авторизации. При изменении отеля или номера API не проверяет владельца. Для демонстрации используйте вымышленные данные.
