Проект: сервис авторизации на FastAPI с JWT, PostgreSQL, миграциями Alembic, тестами (pytest) и простой веб-страницей.

Эндпоинты
- POST `/api/auth/register` — `{ "email", "password" }`
- POST `/api/auth/login` — форма: `username=email`, `password`
- POST `/api/auth/refresh` — `{ "refresh_token" }`
- POST `/api/auth/change-password` — Bearer access; `{ "old_password", "new_password" }`
- POST `/api/auth/forgot-password` — `{ "email" }` (в DEV возвращает `reset_token`)
- POST `/api/auth/reset-password` — `{ "token", "new_password" }`


Запуск (Docker)
1) Поднять контейнеры
```bash
docker compose up -d --build
```
2) Применить миграции
```bash
docker compose exec backend alembic upgrade head
```
3) Прогнать тесты
```bash
docker compose exec backend python -m pytest -q
```

### Переменные окружения
- `DATABASE_URL` (пример: `postgresql+psycopg://app:app@db:5432/app`)
- `JWT_SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES` (по умолчанию 15)
- `REFRESH_TOKEN_EXPIRE_MINUTES` (по умолчанию 10080)



