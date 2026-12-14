# Интернет-магазин - бэкенд

Асинхронный бэкенд интернет-магазина: каталог товаров, категории, отзывы,
корзина, рекламные акции и сервис регистрации/аутентификации пользователей.

Стек: **FastAPI** (асинхронные эндпоинты), **Pydantic**, **SQLAlchemy (async)**,
**Alembic**, **PostgreSQL** (asyncpg), **JWT**, **PyTest**, **Docker Compose**.

## Структура проекта

```
app/
  api/        # HTTP-слой: маршруты (routers/) и зависимости (deps.py)
  core/       # конфигурация и безопасность (JWT, хэширование паролей)
  db/         # декларативная база и асинхронная сессия
  models/     # ORM-модели SQLAlchemy
  schemas/    # Pydantic-схемы запросов и ответов
  services/   # бизнес-логика
  main.py     # точка входа FastAPI
alembic/      # миграции БД
tests/        # функциональные тесты эндпоинтов
examples/     # End-to-End тест (сквозной сценарий покупки)
```

## Модель данных

Модель приведена к 3-й нормальной форме.

- `users` - пользователь: имя, фамилия, логин, хэш пароля, уровень прав (`user` / `admin`).
- `categories` - категория товара.
- `products` - товар: наименование, описание, цена, рейтинг, категория.
- `reviews` - отзыв: текст, ссылка на пользователя и товар.
- `cart_items` - корзина: товар, пользователь, количество.
- `promotions` - рекламная акция: заголовок, описание, активность.

## API

Все эндпоинты асинхронные и выполнены в стиле REST (CRUD). Аутентификация - JWT
(access + refresh), заголовок `Authorization: Bearer <token>`. Защита от
SQL-инъекций обеспечивается параметризованными запросами SQLAlchemy ORM.

### Регистрация и аутентификация
- `POST /auth/register` - регистрация.
- `POST /auth/login` - аутентификация (выдаёт access и refresh токены).
- `POST /auth/refresh` - обновление access-токена по refresh-токену.
- `POST /auth/change-password` - смена пароля.
- `GET  /auth/me` - текущий пользователь.

### Категории
- `GET    /categories` - список.
- `POST   /categories` - создание (admin).
- `DELETE /categories/{id}` - удаление (admin).

### Товары
- `GET    /products` - список с фильтрами (`category_id`, `min_price`, `max_price`, `min_rating`) и пагинацией (`limit`, `offset`).
- `GET    /products/{id}` - карточка товара.
- `POST   /products` - добавление (admin).
- `PATCH  /products/{id}` - редактирование (admin).
- `DELETE /products/{id}` - удаление (admin).
- `GET    /products/{id}/reviews` - отзывы по товару (пагинация).
- `POST   /products/{id}/reviews` - добавить отзыв (авторизация).

### Корзина
- `GET    /cart` - содержимое корзины с общей стоимостью, фильтром по `category_id` и пагинацией.
- `POST   /cart` - добавить товар.
- `PATCH  /cart/{id}` - изменить количество.
- `DELETE /cart/{id}` - удалить позицию.

### Рекламные акции
- `GET    /promotions` - список с фильтром по `is_active` и пагинацией.
- `GET    /promotions/{id}` - акция.
- `POST   /promotions` - создание (admin).
- `PATCH  /promotions/{id}` - редактирование (admin).
- `DELETE /promotions/{id}` - удаление (admin).

## Запуск через Docker Compose

```bash
docker compose up --build
```

При первом запуске контейнер `db` автоматически создаёт локальную базу данных
PostgreSQL, а контейнер `web` применяет миграции Alembic и поднимает API на
`http://localhost:8000`. Документация Swagger - `http://localhost:8000/docs`.

## Локальный запуск без Docker

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export DATABASE_URL=postgresql+asyncpg://shop:shop@localhost:5432/shop
alembic upgrade head
uvicorn app.main:app --reload
```

## Миграции

```bash
alembic upgrade head      # применить
alembic downgrade -1      # откатить
```

## Тесты

Тесты используют изолированную БД SQLite в памяти (aiosqlite), PostgreSQL не
требуется. Покрыты все эндпоинты, валидация, бизнес-логика и граничные условия;
в каталоге `examples/` - сквозной End-to-End тест.

```bash
pytest
```
