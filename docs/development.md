# Локальная разработка

Сначала создайте [файл `.env`](environment.md) и внешнюю сеть из [инструкции по запуску](../README.md#быстрый-запуск). PostgreSQL и Redis останутся в Docker, а FastAPI и Celery запустим в PowerShell.

Для этого варианта нужен Python 3.11. Если приложение запущено в Docker, остановите контейнеры с Python, чтобы освободить порт 8000 и не запускать два планировщика.

```powershell
docker compose stop booking_backend_service booking_celery_worker_service booking_celery_beat_service
docker compose up -d booking_db_service booking_cache_service
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

В каждом терминале с Python активируйте окружение и задайте адреса на время сеанса. Сам файл `.env` оставьте без изменений.

```powershell
.\venv\Scripts\Activate.ps1
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "6432"
$env:REDIS_HOST = "127.0.0.1"
$env:REDIS_PORT = "7379"
```

В первом терминале примените миграции и запустите API:

```powershell
python -m alembic upgrade head
python src/main.py
```

Запустите воркер во втором терминале. Для задач по расписанию откройте третий терминал и запустите в нём Beat:

```powershell
python -m celery -A src.tasks.celery_app:celery_instance worker --pool=solo -l INFO
python -m celery -A src.tasks.celery_app:celery_instance beat -l INFO
```

Для обработки изображений запускайте API и воркер из одной папки проекта. Файлы появятся в `src/static/images/` на компьютере.

## Тесты

[Интеграционные тесты](../tests/integration_tests/) вызывают FastAPI через `httpx.AsyncClient` с `ASGITransport` без запуска Uvicorn. Тесты выполняют запросы к PostgreSQL. [Фикстуры](../tests/conftest.py) подменяют методы Redis `get` и `set`, поэтому этот набор тестов не проверяет реальный кеш.

| Сценарий | Что проверяют тесты |
| --- | --- |
| [Вход и выход](../tests/integration_tests/auth/test_api.py) | Токен в теле ответа совпадает с токеном в cookie. Гость видит свой профиль, а после выхода получает `401`. |
| [Бронирования](../tests/integration_tests/bookings/test_api.py) | Доступность номеров, повторное бронирование и число записей в `/bookings/me`. |
| [Работа с БД](../tests/integration_tests/bookings/test_db.py) | Создание, чтение, изменение и удаление брони через репозиторий. |
| [Удобства](../tests/integration_tests/facilities/test_api.py) | Созданную через API запись можно найти в базе и получить по ID. |

> [!WARNING]
> [Фикстура](../tests/conftest.py) удаляет и заново создаёт таблицы перед прогоном. Она проверяет `MODE=TEST`, но не имя базы. **Для тестов нужна отдельная БД.**

При запущенном Compose и `DB_USER=postgres` из примера создайте тестовую БД один раз:

```sh
docker compose exec booking_db_service createdb -U postgres hotelbooking_test
```

Запускайте тесты в отдельном контейнере с явным именем тестовой БД:

```sh
docker compose run --rm --no-deps -e MODE=TEST -e DB_NAME=hotelbooking_test booking_backend_service python -m pytest -q
```

Для запуска вне Docker [pytest.ini](../pytest.ini) читает `.env-test`. Укажите в нём `MODE=TEST`, имя отдельной базы и адреса с компьютера. Сначала проверьте, не переопределяет ли терминал переменные из файла.

## Остановка и повторный запуск

```sh
docker compose down
docker compose up -d
```

После изменения Python-кода пересоберите образы командой `docker compose up -d --build`. Команда `down` сохраняет данные PostgreSQL и изображения. **`docker compose down -v` удалит оба тома вместе с данными.**
