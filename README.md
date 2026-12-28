# Habit Tracker API

Бэкенд-часть SPA веб-приложения «Трекер полезных привычек» на Django REST Framework.

## Стек

- Python 3.14
- Django 6.1.4, Django REST Framework
- PostgreSQL
- Celery + Redis
- JWT (`djangorestframework-simplejwt`)
- `drf-spectacular` (Swagger/OpenAPI)
- `django-cors-headers`
- `python-dotenv`

## Установка и запуск

1. Клонируйте репозиторий и перейдите в папку проекта.
2. Установите зависимости:

   ```bash
   poetry install
   ```

3. Создайте `.env` на основе `.env.template` и заполните значения:

   ```bash
   cp .env.template .env
   ```

   Укажите `SECRET_KEY`, данные PostgreSQL (`DB_*`), `REDIS_URL`/`CELERY_*`, `TELEGRAM_BOT_TOKEN`.

4. Создайте базу данных `habittracker_db` с кодировкой `UTF8` и локалью `C`:

   ```sql
   CREATE DATABASE habittracker_db WITH ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C' TEMPLATE template0;
   ```

5. Примените миграции:

   ```bash
   poetry run python manage.py migrate
   ```

6. Запустите Redis (локально или через Docker):

   ```bash
   docker run -d -p 6379:6379 --name habittracker-redis redis:7-alpine
   ```

7. Запустите Django:

   ```bash
   poetry run python manage.py runserver
   ```

8. Запустите Celery worker:

   ```bash
   poetry run celery -A config worker -l info -P eventlet
   ```

9. Запустите Celery Beat:

   ```bash
   poetry run celery -A config beat -l info
   ```

## Запуск через Docker Compose

Для запуска всех сервисов проекта (Django, PostgreSQL, Redis, Celery, Celery Beat, Nginx) одной командой:

- Убедитесь, что Docker Desktop запущен.
- Создайте `.env` на основе `.env.template`:

  ```bash
  cp .env.template .env
  ```

- При необходимости укажите свои значения `SECRET_KEY`, `DB_PASSWORD`, `TELEGRAM_BOT_TOKEN`.
- Соберите и запустите контейнеры:

  ```bash
  docker compose up --build -d
  ```

Приложение доступно по адресу: http://localhost/

Swagger UI: http://localhost/api/docs/

OpenAPI схема: http://localhost/api/schema/

### Остановка

```bash
docker compose down
```

## CI/CD и деплой

Workflow `.github/workflows/deploy.yml` запускается при `push` и `pull request`:

- `lint` — проверка стиля кода через `ruff`;
- `test` — запуск тестов (`pytest`) с PostgreSQL и Redis;
- `build` — проверка сборки Docker-образов;
- `deploy` — деплой на сервер по SSH (только для `main` после успешных проверок).

Для деплоя используются GitHub Secrets: `SSH_HOST`, `SSH_USER`, `SSH_KEY`.

На сервере (Ubuntu 24.04) установлены Docker и Docker Compose. Деплой выполняется через `docker compose up --build -d` в директории проекта.

## Эндпоинты

| Метод | URL | Описание | Доступ |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/register/` | Регистрация пользователя | `AllowAny` |
| `POST` | `/api/token/` | Получение JWT-токенов | `AllowAny` |
| `POST` | `/api/token/refresh/` | Обновление access-токена | `AllowAny` |
| `GET` | `/api/habits/` | Список привычек (свои + публичные), пагинация `limit`/`offset` | `IsAuthenticated` |
| `POST` | `/api/habits/` | Создание привычки | `IsAuthenticated` |
| `GET` | `/api/habits/{id}/` | Детали привычки | Владелец или публичная |
| `PUT/PATCH` | `/api/habits/{id}/` | Редактирование привычки | Только владелец |
| `DELETE` | `/api/habits/{id}/` | Удаление привычки | Только владелец |

## Валидаторы

- `duration` ≤ 120 секунд;
- `periodicity` от 1 до 7 дней;
- нельзя одновременно `reward` и `related_habit`;
- `related_habit` — только приятная привычка (`is_pleasant=True`);
- у приятной привычки нет `reward` и `related_habit`.

## Пагинация

`LimitOffsetPagination`: параметры `limit`, `offset`, ответ содержит `count`, `next`, `previous`, `results`. По умолчанию `limit=5`.

## Celery и Telegram

Задача `habits.tasks.send_habit_reminders` запускается по расписанию (каждую минуту) через Celery Beat.

Для привычек, у которых время совпадает с текущим, отправляется сообщение в Telegram через Bot API (`TELEGRAM_BOT_TOKEN`, `telegram_chat_id` пользователя).

## Тесты

```bash
poetry run coverage run -m pytest
poetry run coverage report -m
```

Покрытие — 97%.

## Документация

- Swagger UI: `/api/docs/`
- OpenAPI схема: `/api/schema/`

## Лицензия

MIT
