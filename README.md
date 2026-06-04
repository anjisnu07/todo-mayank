# Todo Application API

Enterprise-grade task management REST API built with **Django 5 + DRF**.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | Django 5.0 + Django REST Framework 3.15 |
| Auth | JWT (simplejwt) — access + refresh + blacklist |
| Passwords | bcrypt (BCryptSHA256PasswordHasher) |
| Task Queue | Celery 5 + Redis |
| Filtering | django-filter |
| API Docs | drf-spectacular (Swagger UI + ReDoc) |
| Database | SQLite (dev) / PostgreSQL (prod) |

---

## Features

- **User Management** — register, JWT login/logout, bcrypt passwords, role-based (Staff / Admin / Superuser)
- **Task CRUD** — create, update, soft-delete with title, description, priority, status, due date
- **RBAC** — staff see only own tasks; admin/superuser see all tasks across the system
- **Search & Filter** — full-text search, filter by status/priority/date, sort by priority weight or date
- **Notifications** — Celery-driven emails: due-date reminders, daily digest, overdue alerts, completion ACKs

---

## Quick Start

```bash
python setup_dev.py
python manage.py runserver
```

**Full instructions → [SETUP.md](SETUP.md)**

---

## Key URLs (server running on port 8000)

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/api/schema/swagger-ui/ | Interactive API docs |
| http://127.0.0.1:8000/api/schema/redoc/ | ReDoc documentation |
| http://127.0.0.1:8000/admin/ | Django admin panel |

---

## API Base

```
/api/v1/auth/     — register, login, logout, change-password
/api/v1/users/    — profile, user management
/api/v1/tasks/    — task CRUD with search, filter, sort
```

Password rules: min 8 chars, 1 uppercase, 1 lowercase, 1 digit.
