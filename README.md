# DispatchCore

**An asynchronous notification delivery backend built with FastAPI, PostgreSQL, and SQLAlchemy 2.0.**

DispatchCore provides a REST API for accepting, persisting, and delivering email notifications. It includes retry handling, delivery status tracking, atomic notification claiming, and periodic recovery of interrupted jobs.

## Features

- **REST API:** Create and retrieve notification records.
- **Async database operations:** SQLAlchemy 2.0 with PostgreSQL and AsyncIO.
- **Email delivery:** SMTP-based email integration using `aiosmtplib`.
- **Background processing:** Notification delivery runs independently of the HTTP request lifecycle using FastAPI BackgroundTasks.
- **Retry mechanism:** Up to 5 delivery attempts with exponential backoff.
- **Delivery tracking:** Tracks notification status and attempt count.
- **Atomic job claiming:** Prevents multiple workers from claiming the same pending notification concurrently.
- **Stale job recovery:** Periodically identifies notifications stuck in processing and returns them to the pending state.
- **Lifecycle management:** Starts and stops the recovery worker through FastAPI lifespan events.
- **Database migrations:** Alembic manages schema changes.

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| API Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.0 |
| Database Driver | asyncpg |
| Validation | Pydantic v2 |
| Migrations | Alembic |
| Email | aiosmtplib |
| Async Processing | AsyncIO, BackgroundTasks |
| Configuration | python-dotenv |

## Architecture

```text
Client
  |
  v
FastAPI Notification API
  |
  v
Notification Service
  |
  v
Notification Repository
  |
  v
PostgreSQL
  |
  v
Background Delivery Task
  |
  v
Email Adapter (SMTP)
  |
  v
Delivery Status Update
```

A separate periodic recovery worker checks for notifications that remain in the processing state beyond the configured timeout.

## Notification Lifecycle

```text
pending
   |
   v
processing
   |
   +---- Email delivered ----> sent
   |
   +---- Delivery failed
              |
              v
        Retry with backoff
              |
              +---- Attempts remaining
              |          |
              |          v
              |       processing
              |
              +---- Maximum attempts reached
                         |
                         v
                       failed
```

If a notification remains in `processing` for more than five minutes, the recovery worker resets it to `pending` so it can be retried.

## Retry Strategy

DispatchCore allows a maximum of **5 delivery attempts**.

It uses exponential backoff between failed attempts:

| Retry | Delay |
|---|---:|
| 1st retry | 1 second |
| 2nd retry | 2 seconds |
| 3rd retry | 4 seconds |
| 4th retry | 8 seconds |

After the fifth failed attempt, the notification is marked as `failed`.

## Recovery Mechanism

The recovery worker:

1. Runs periodically every 60 seconds.
2. Finds notifications stuck in `processing` for more than five minutes.
3. Resets their status to `pending`.
4. Clears the processing timestamp.
5. Schedules them for delivery again.

Notification claiming uses an atomic database update to avoid concurrent workers claiming the same pending record.

## Project Structure

```text
DispatchCore/
├── app/
│   ├── adapters/
│   │   └── email_adapter.py
│   ├── api/
│   │   └── routes/
│   │       └── notifications.py
│   ├── repositories/
│   │   └── notification_repository.py
│   ├── services/
│   │   └── notification_service.py
│   ├── tasks/
│   │   ├── notification_tasks.py
│   │   └── recovery_worker.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── base.py
├── migrations/
│   └── versions/
├── main.py
├── alembic.ini
├── requirements.txt
├── .gitignore
└── README.md
```

## Configuration

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/dispatchcore_db

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_SENDER=your_email@gmail.com
```

Use a Gmail App Password for SMTP authentication.

Never commit your `.env` file or expose SMTP credentials.

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/AnshSharma16/DispatchCore.git
cd DispatchCore
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your `.env` file and PostgreSQL database.

Apply database migrations:

```bash
alembic upgrade head
```

Start the application:

```bash
uvicorn main:app --reload
```

## API Documentation

Once the application is running:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health Check: `http://127.0.0.1:8000/health`

## Current Development Status

Implemented and verified:

- Notification creation and persistence.
- Asynchronous email delivery.
- SMTP failure handling.
- Five-attempt retry mechanism.
- Exponential backoff.
- Notification status and attempt tracking.
- Atomic notification claiming.
- Stale processing job recovery.
- Periodic recovery worker integrated with application lifespan.
- Recovery and retry behavior verified against PostgreSQL.

## Future Improvements

- Automated test coverage for delivery and recovery workflows.
- Delivery task tracking and graceful shutdown management.
- Improved classification of transient and permanent SMTP errors.
- Additional notification channels such as SMS and webhooks.
- Production-grade distributed task processing.

## License

MIT License. See [LICENSE](LICENSE).