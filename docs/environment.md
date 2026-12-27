# Настройки окружения

Выполняйте команды из корня проекта, где лежит [docker-compose.yml](../docker-compose.yml). Для запуска в Docker устанавливать Python на компьютер не нужно.

## Файл `.env`

Выполните команду дважды. Первое значение используйте как пароль PostgreSQL, второе сохраните для подписи JWT.

```sh
docker run --rm python:3.11.9 python -c "import secrets; print(secrets.token_hex(32))"
```

Скопируйте настройки в `.env` рядом с `docker-compose.yml` и замените оба значения с префиксом `replace_with_`.

```dotenv
MODE=LOCAL

DB_NAME=hotelbooking
DB_USER=postgres
DB_PASS=replace_with_generated_password
DB_HOST=booking_db
DB_PORT=5432

REDIS_HOST=booking_cache
REDIS_PORT=6379

JWT_SECRET_KEY=replace_with_generated_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Не добавляйте `.env` в Git. Чтобы проверить, что Compose читает конфигурацию, выполните:

```sh
docker compose config --quiet
```

[Перейти к запуску](../README.md#быстрый-запуск) · [Запустить API без контейнера](development.md)

## Подключение к сервисам

| Сервис | Из контейнеров в `MyNetwork` | С вашего компьютера |
| --- | --- | --- |
| FastAPI | `booking_back:8000` | `localhost:8000` |
| PostgreSQL 17 | `booking_db:5432` | `localhost:6432` |
| Redis 7.4 | `booking_cache:6379` | `localhost:7379` |

Для подключения из DBeaver укажите `localhost` и порт `6432`. Имя базы, логин и пароль возьмите из `.env`. В контейнере `localhost` указывает на сам контейнер, поэтому в [настройках API](../src/config.py) для Docker нужны имена `booking_db` и `booking_cache`.

## Если API не отвечает

Проверьте, прошли ли миграции и подключился ли бэкенд к PostgreSQL и Redis:

```sh
docker compose logs --tail 50 booking_backend_service
```
