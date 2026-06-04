# Todo API — Complete Setup & Usage Guide

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Project Structure](#2-project-structure)
3. [One-Command Setup](#3-one-command-setup)
4. [Manual Setup (Step-by-Step)](#4-manual-setup-step-by-step)
5. [Environment Variables](#5-environment-variables)
6. [Running the Server](#6-running-the-server)
7. [Swagger UI — Interactive API Testing](#7-swagger-ui--interactive-api-testing)
8. [Running Celery (Email Notifications)](#8-running-celery-email-notifications)
9. [Django Admin Panel](#9-django-admin-panel)
10. [API Quick Reference](#10-api-quick-reference)
11. [Troubleshooting](#11-troubleshooting)

---

## 1. Prerequisites

| Tool | Minimum Version | Check |
|------|----------------|-------|
| Python | 3.10+ | `python --version` |
| pip | 23+ | `pip --version` |
| Redis *(optional — for Celery)* | 7+ | `redis-cli ping` |

> **Windows:** Download Python from [python.org](https://python.org). Tick **"Add Python to PATH"** during install.  
> **macOS:** `brew install python`  
> **Linux:** `sudo apt install python3 python3-venv`

---

## 2. Project Structure

```
todo_api/
├── manage.py                     ← Django entry point
├── requirements.txt              ← All Python dependencies
├── .env.example                  ← Template for your .env
├── SETUP.md                      ← This file
├── README.md                     ← Quick reference
│
├── config/                       ← Project-level config
│   ├── settings/
│   │   ├── base.py               ← Shared settings (JWT, DRF, Celery…)
│   │   ├── development.py        ← SQLite + console email
│   │   └── production.py        ← PostgreSQL + SMTP + Redis cache
│   ├── urls.py                   ← Root URL routing
│   ├── celery_app.py             ← Celery + beat schedule
│   ├── wsgi.py
│   └── asgi.py
│
└── apps/
    ├── users/                    ← Auth, profiles, roles
    │   ├── models.py             ← Custom User (UUID PK, email login, bcrypt)
    │   ├── managers.py           ← Custom UserManager
    │   ├── serializers.py        ← Register, JWT, change-password
    │   ├── views.py              ← Auth + profile endpoints
    │   ├── permissions.py        ← IsAdminOrSuperuser, IsSuperuser
    │   ├── validators.py         ← PasswordComplexityValidator
    │   ├── exceptions.py         ← Custom error envelope handler
    │   └── urls/
    │       ├── auth.py           ← /api/v1/auth/*
    │       └── users.py          ← /api/v1/users/*
    │
    ├── tasks/                    ← Task CRUD
    │   ├── models.py             ← Task (soft-delete, priority weight)
    │   ├── serializers.py
    │   ├── views.py              ← RBAC-aware list + detail
    │   ├── filters.py            ← django-filter FilterSet
    │   ├── pagination.py         ← StandardResultsPagination
    │   ├── permissions.py        ← IsTaskOwnerOrAdminOrSuperuser
    │   └── urls.py               ← /api/v1/tasks/*
    │
    └── notifications/            ← Async email engine
        ├── tasks.py              ← 4 Celery tasks
        ├── emails.py             ← Email send helpers
        ├── templates/emails/     ← HTML email templates
        └── management/commands/
            └── send_notifications.py ← Manual trigger command
```

---

## 3. One-Command Setup

From inside the `todo_api/` directory:

```bash
python setup_dev.py
```

This single script does **everything** in order:

```
[1/6] Creates .venv virtual environment   (skips if exists)
[2/6] pip install -r requirements.txt     (skips already-installed)
[3/6] Creates .env from .env.example      (skips if exists)
[4/6] makemigrations + migrate            (auto-wipes stale db.sqlite3 if needed)
[5/6] createsuperuser (interactive)       (press Ctrl+C to skip)
[6/6] Prints server start command
```

---

## 4. Manual Setup (Step-by-Step)

Use this if you prefer full control or `setup_dev.py` has issues.

### 4.1 Create & activate virtual environment

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Your prompt will show `(.venv)` when active.

### 4.2 Install dependencies

```bash
pip install -r requirements.txt
```

### 4.3 Create .env

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and set a `SECRET_KEY`:
```
SECRET_KEY=replace-this-with-any-long-random-string-50-chars
```

### 4.4 Generate & apply migrations

```bash
python manage.py makemigrations users tasks
python manage.py migrate
```

### 4.5 Create superuser

```bash
python manage.py createsuperuser
# Prompts for: email, first_name, last_name, password
```

---

## 5. Environment Variables

All variables live in `.env` (copied from `.env.example`).

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `SECRET_KEY` | — | **Yes** | Django secret key — any long random string |
| `DEBUG` | `True` | No | Set `False` in production |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | No | Comma-separated hostnames |
| `DATABASE_URL` | *(SQLite)* | No | PostgreSQL DSN for production |
| `REDIS_URL` | `redis://127.0.0.1:6379/0` | No | Required only for Celery |
| `EMAIL_HOST_USER` | — | No | SMTP username |
| `EMAIL_HOST_PASSWORD` | — | No | SMTP password |
| `DEFAULT_FROM_EMAIL` | `noreply@todoapi.com` | No | Sender address |
| `FRONTEND_URL` | `http://localhost:3000` | No | Used in email links |

> In development, emails print to the **terminal** (console backend). No SMTP setup needed.

---

## 6. Running the Server

```bash
# Activate venv first (if not already active)
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

python manage.py runserver
```

Server starts at: **http://127.0.0.1:8000**

To run on a different port:
```bash
python manage.py runserver 8080
```

---

## 7. Swagger UI — Interactive API Testing

### 7.1 Open Swagger UI

With the server running, open in your browser:

```
http://127.0.0.1:8000/api/schema/swagger-ui/
```

You will see all API endpoints grouped by category.

---

### 7.2 Register a new user

1. Expand **POST** `/api/v1/auth/register/`
2. Click **Try it out**
3. Paste this body:
```json
{
  "email": "jane@example.com",
  "first_name": "Jane",
  "last_name": "Doe",
  "password": "SecurePass1",
  "password_confirm": "SecurePass1"
}
```
4. Click **Execute**
5. You should get `201 Created` with user data

---

### 7.3 Login and get your JWT token

1. Expand **POST** `/api/v1/auth/login/`
2. Click **Try it out**
3. Body:
```json
{
  "email": "jane@example.com",
  "password": "SecurePass1"
}
```
4. Click **Execute**
5. Copy the `access` token from the response:
```json
{
  "success": true,
  "data": {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": { ... }
  }
}
```

---

### 7.4 Authorize all requests

1. Click the **Authorize** button (🔒 lock icon, top-right of Swagger UI)
2. In the **Value** field type:
```
Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```
*(paste your actual access token after "Bearer ")*
3. Click **Authorize** → **Close**

All protected endpoints are now unlocked for your session.

---

### 7.5 Create a task

1. Expand **POST** `/api/v1/tasks/`
2. Click **Try it out**
3. Body:
```json
{
  "title": "Finish the Q3 report",
  "description": "Collect data from all departments",
  "priority": "high",
  "status": "pending",
  "due_date": "2026-06-30T17:00:00Z"
}
```
4. Execute → get `201 Created` with task ID

---

### 7.6 List & filter tasks

1. Expand **GET** `/api/v1/tasks/`
2. Click **Try it out**
3. Fill in optional query params:

| Parameter | Example value | Effect |
|-----------|--------------|--------|
| `search` | `report` | Search title + description |
| `status` | `pending` | Filter by status |
| `priority` | `high` | Filter by priority |
| `ordering` | `-priority_weight` | Sort urgent → low |
| `page_size` | `5` | Results per page |

4. Execute → paginated task list

---

### 7.7 Update a task (mark complete)

1. Copy a task `id` from a previous response
2. Expand **PATCH** `/api/v1/tasks/{id}/`
3. Enter the `id` in the path field
4. Body:
```json
{ "status": "completed" }
```
5. Execute — this also fires a completion email (printed to terminal in dev)

---

### 7.8 Soft-delete a task

1. Expand **DELETE** `/api/v1/tasks/{id}/`
2. Enter the task `id`
3. Execute → task is hidden (soft-deleted, not physically removed)

---

### 7.9 Change password

1. Expand **POST** `/api/v1/auth/change-password/`
2. Body:
```json
{
  "current_password": "SecurePass1",
  "new_password": "NewSecure99!",
  "new_password_confirm": "NewSecure99!"
}
```

---

### 7.10 Logout (blacklist token)

1. Expand **POST** `/api/v1/auth/logout/`
2. Body (use your refresh token):
```json
{ "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." }
```
3. The refresh token is now blacklisted — cannot be reused

---

## 8. Running Celery (Email Notifications)

Celery powers 4 automated email types:

| Email | When | Schedule |
|-------|------|----------|
| Due-date reminder | Task due within 24 h | Every hour |
| Daily digest | All active tasks | Daily 08:00 |
| Overdue alert | Past due date | Every hour at :30 |
| Task completed | Status → completed | Immediately |

### 8.1 Start Redis (required)

```bash
# Docker (easiest)
docker run -d -p 6379:6379 redis:alpine

# Or native install
# Windows: https://redis.io/docs/install/install-redis/install-redis-on-windows/
# macOS:   brew install redis && brew services start redis
# Linux:   sudo apt install redis && sudo systemctl start redis
```

### 8.2 Start Celery worker (new terminal)

```bash
# Activate venv first
celery -A config.celery_app worker --loglevel=info -Q notifications,celery
```

### 8.3 Start Celery beat scheduler (another new terminal)

```bash
celery -A config.celery_app beat --loglevel=info
```

### 8.4 Trigger notifications manually (no Redis needed)

```bash
python manage.py send_notifications --type all

# Individual types:
python manage.py send_notifications --type daily_digest
python manage.py send_notifications --type due_reminders
python manage.py send_notifications --type overdue_alerts
```

> In development, all emails print to the Django terminal window — no SMTP needed.

---

## 9. Django Admin Panel

```
http://127.0.0.1:8000/admin/
```

Login with your superuser credentials.  
From here you can manage users, tasks, and JWT token blacklist entries.

---

## 10. API Quick Reference

### Auth
| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| POST | `/api/v1/auth/register/` | — | Create account |
| POST | `/api/v1/auth/login/` | — | Get JWT tokens |
| POST | `/api/v1/auth/logout/` | Bearer | Blacklist refresh token |
| POST | `/api/v1/auth/token/refresh/` | — | Get new access token |
| POST | `/api/v1/auth/change-password/` | Bearer | Change own password |

### Users
| Method | URL | Role | Description |
|--------|-----|------|-------------|
| GET/PATCH | `/api/v1/users/me/` | Any | Own profile |
| GET | `/api/v1/users/` | admin+ | List all users |
| GET | `/api/v1/users/{id}/` | admin+ | User detail |
| PATCH | `/api/v1/users/{id}/` | superuser | Update role |
| DELETE | `/api/v1/users/{id}/` | superuser | Deactivate user |

### Tasks
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/v1/tasks/` | List tasks (staff = own, admin+ = all) |
| POST | `/api/v1/tasks/` | Create task |
| GET | `/api/v1/tasks/{id}/` | Task detail |
| PATCH | `/api/v1/tasks/{id}/` | Update task |
| DELETE | `/api/v1/tasks/{id}/` | Soft-delete task |

### Task Query Params
```
?search=keyword
?status=pending|in_progress|completed|cancelled
?priority=low|medium|high|urgent
?due_date_after=2026-06-01
?due_date_before=2026-06-30
?ordering=created_at|-created_at|due_date|-due_date|priority_weight|-priority_weight|title|-title
?page=1&page_size=10
```

---

## 11. Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `No module named 'django'` | venv not active | Run `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` |
| `no such table: users` | Migrations not run | `python manage.py makemigrations users tasks && python manage.py migrate` |
| `InconsistentMigrationHistory` | Stale db.sqlite3 | `del db.sqlite3` then `python manage.py migrate` |
| `No installed app with label 'task'` | Typo in command | It's `tasks` (plural), not `task` |
| `pg_config executable not found` | psycopg2 on Python 3.13 | Using SQLite in dev — psycopg2 not needed |
| 401 Unauthorized in Swagger | Token not set | Click 🔒 Authorize → enter `Bearer <token>` |
| 403 Forbidden | Wrong role | Staff can only access own tasks; admin+ for all |
| Emails not sending | No SMTP config | Expected in dev — emails print to terminal |
| Celery task not running | Redis not started | `docker run -d -p 6379:6379 redis:alpine` |
