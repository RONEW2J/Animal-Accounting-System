# Animal Accounting System

Реализация техзадания на Python (FastAPI + SQLAlchemy) с frontend на React.

## Реализовано

1. Структура данных: `animaltype`, `breed`, `animal`, `weighting`, `users`, `activation_tokens`.
2. CRUD для всех основных таблиц.
3. Роли:
	 - `admin`:
		 - доступ ко всем данным,
		 - просмотр пользователей,
		 - включение/отключение пользователей.
	 - `user`:
		 - доступ к `animaltype`, `breed`, `animal`,
		 - в `weighting` видит и изменяет только свои записи.
4. Регистрация/активация:
	 - уникальные `username` и `email`,
	 - после регистрации пользователь неактивен,
	 - выдается ссылка активации,
	 - после перехода по ссылке пользователь активируется.
5. API для всей системы.
6. Frontend (React + Vite) для работы с API.

## Backend

### Стек

- FastAPI
- SQLAlchemy 2.x (async)
- PostgreSQL (по умолчанию)
- JWT аутентификация

### Запуск

Из директории `backend`:

```bash
uv sync
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Для локального запуска нужен PostgreSQL на `localhost:5432` с БД `shop`.

### Запуск через Docker Compose

Из директории `backend`:

```bash
docker compose up --build
```

После запуска:

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432` (user/password: `user/password`, db: `shop`)

API документация:

- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Дефолтный админ

Создается автоматически при старте (если не существует):

- username: `admin`
- password: `admin123`
- email: `admin@example.com`

Можно переопределить через `.env`:

- `DEFAULT_ADMIN_USERNAME`
- `DEFAULT_ADMIN_PASSWORD`
- `DEFAULT_ADMIN_EMAIL`

### Полезные переменные `.env`

- `DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/animal-pg`
- `DATABASE_URL_SYNC=postgresql+psycopg2://user:password@localhost:5432/animal-pg`
- `JWT_SECRET_KEY=FASLFKASLFASKF`
- `BACKEND_BASE_URL=http://localhost:8000`
- `SEED_MOCK_ON_STARTUP=false`

### Мок-данные

- Автозаполнение при старте можно включить через `SEED_MOCK_ON_STARTUP=true`.
- Для ручного заполнения есть admin endpoint: `POST /api/admin/seed-mock`.

## Frontend

Frontend находится в соседней папке `../frontend`.

Запуск:

```bash
cd ../frontend
npm install
npm run dev
```

По умолчанию frontend работает с API `http://localhost:8000/api`.

Можно изменить через переменную окружения:

- `VITE_API_URL`

## Основные эндпоинты

Аутентификация:

- `POST /api/auth/register`
- `GET /api/auth/activate/{token}`
- `POST /api/auth/login`
- `GET /api/auth/me`

Пользователи (только admin):

- `GET /api/admin/users`
- `PATCH /api/admin/users/{user_id}/toggle`

CRUD:

- `animaltype`: `/api/animal-types`
- `breed`: `/api/breeds`
- `animal`: `/api/animals`
- `weighting`: `/api/weightings`

## Бизнес-ограничения

- `animal.inventory_number` уникален.
- Для `weighting` уникальна пара `(animal_id, weighting_date)`.
- Для `weighting` пользователь с ролью `user` работает только со своими записями.
