# Интернет-магазин - бэкенд

Бэкенд интернет-магазина: каталог товаров, категории, отзывы, корзина,
рекламные акции и сервис регистрации/аутентификации пользователей.

Стек: **FastAPI**, **SQLAlchemy**, **Alembic**, **PostgreSQL**, **JWT**.

## Модель данных

- `users` - пользователь: имя, фамилия, логин, пароль (хэш), уровень прав (`user` / `admin`).
- `categories` - категория товара.
- `products` - товар: наименование, описание, цена, рейтинг, категория.
- `reviews` - отзыв: текст, ссылка на пользователя и товар.
- `cart_items` - корзина: товар, пользователь, количество.
- `promotions` - рекламная акция: заголовок, описание, активность.

## API

Аутентификация - JWT (access + refresh), заголовок `Authorization: Bearer <token>`.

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

Контейнер `web` при старте применяет миграции Alembic и поднимает API на
`http://localhost:8000`. Документация Swagger - `http://localhost:8000/docs`.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export DATABASE_URL=postgresql+psycopg2://shop:shop@localhost:5432/shop
alembic upgrade head
uvicorn app.main:app --reload
```

## Миграции

```bash
alembic upgrade head      # применить
alembic downgrade -1      # откатить
```

## Тесты

Тесты используют изолированную БД SQLite в памяти, PostgreSQL не требуется.

```bash
pytest
```
