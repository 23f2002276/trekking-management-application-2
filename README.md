# Trekking Management Application V2

Trekly manages treks, staff assignments, bookings, and trekking history for administrators, trek staff, and trekkers.

The application uses Flask, Vue 3, Bootstrap, SQLite, Redis, and Celery. SQLite tables and the single admin account are created automatically on first startup.

## Start locally

Run these commands from the project root. You need Python, Bun or npm, and either Docker with Compose or running Redis and Mailpit services.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
cd frontend
bun install
cd ..
.venv/bin/python dev.py
```

Use `npm install` instead of `bun install` if you use npm. The launcher selects Bun when available and otherwise uses npm.

Open the URL printed by the launcher, normally **http://localhost:5173**. It starts Flask, the Vue frontend, a Celery worker, and Celery Beat. It prefers API port 5000 and frontend port 5173 and selects the next available port if either is occupied. Set `API_PORT` and `FRONTEND_PORT` to choose specific ports. It starts Redis and Mailpit through Compose if they are unavailable. Press Ctrl+C to stop the application services and the Compose services started by the launcher. Their data volumes are preserved.

The admin email is `admin@trekly.local`. Read the generated initial password in another terminal:

```bash
cat instance/admin-password.txt
```

Sign in as admin, open Profile, and set your contact details and password. Changing the password makes the initial password file obsolete. Staff accounts are created by admin. Trekkers register themselves. Login determines the role from the account.

The database starts empty apart from the admin. To try a complete flow:

1. Create a staff account under Trekking staff.
2. Create a trek with future dates, assign that staff member, and set its status to Open.
3. Log out and register a trekker account.
4. Book the trek and inspect My bookings.
5. Sign in as the assigned staff member to view participants, change capacity, or mark the trek Started and then Completed.
6. Sign in as the trekker to inspect History and request a CSV export.

## Configuration

The launcher reads optional settings from `backend/.env`. Copy `backend/.env.example` to that path to customize them. A blank `ADMIN_PASSWORD` generates an initial password automatically. Admin settings are used only when creating the database, so changing them does not reset an existing account.

Without the launcher, export the same environment variables before starting each service. For a shell-compatible `.env` file:

```bash
set -a
. backend/.env
set +a
```

`SECRET_KEY` optionally overrides the generated signing key. The default key is stored in `instance/session-secret` and shared by the services. `DATABASE`, `EXPORT_DIR`, and `INSTANCE_PATH` can override local storage paths. `COOKIE_SECURE=true` is available for an HTTPS deployment.

| Setting | Default | Purpose |
| --- | --- | --- |
| `BROKER_URL` | `redis://127.0.0.1:6379/0` | Celery task broker |
| `CACHE_URL` | `redis://127.0.0.1:6379/1` | Trek cache |
| `CACHE_TTL` | `60` | Cache lifetime in seconds |
| `REMINDER_DAYS` | `3` | Upcoming trek reminder window |
| `MAILPIT_HOST` | `127.0.0.1` | Mailpit SMTP host |
| `MAILPIT_SMTP_PORT` | `1025` | Mailpit SMTP port |
| `MAILPIT_UI_URL` | `http://localhost:8025` | Shared Mailpit inbox |
| `DAILY_REMINDER_TIME` | `08:00` | Daily reminder time in Asia/Kolkata |
| `MAIL_FROM` | `trekly@localhost` | Sender address |

## Email in Mailpit

Mailpit is the only mail delivery service. Open **http://localhost:8025** to inspect messages, recipients, and HTML content. No real email account, password, or external mail provider is needed. Mailpit captures messages locally and retains them in its Docker volume. Its [documented local SMTP setup](https://mailpit.axllent.org/docs/configuration/smtp/) uses port 1025 without authentication.

The Admin dashboard and Reports page have two controls:

- **Send daily reminders** sends emails only to active trekkers with booked, upcoming treks within the configured reminder window. Messages include the trek start date, location, and instructions.
- **Send monthly report to Admin** emails only the admin account. Choose a report month to include treks conducted, distinct participants, and popular treks. The default month is the previous month.

Each button queues a Celery job. Recent email jobs display Pending, Running, Completed, or Failed status and the number of messages captured by Mailpit. A completed daily job with zero messages means there were no eligible bookings. Queue and Mailpit connection failures are displayed rather than reported as successful deliveries.

The same implementation runs automatically through Celery Beat. Daily reminders run at `DAILY_REMINDER_TIME` in Asia/Kolkata. The previous month's admin report runs on the first day of each month at 09:00 Asia/Kolkata. Re-running a scheduled period does not duplicate its completed messages. A manual click intentionally starts a new batch for demonstrations; retries within one batch skip recipients already delivered.

Monthly mail is sent only to Admin. Daily mail is sent only to eligible trekkers. Staff receive neither of these emails. All captured messages are visible together in Mailpit, regardless of the account's email address.

## Start services separately

Run each long-running command in its own terminal from the project root:

```bash
docker compose up -d redis mailpit
```

```bash
.venv/bin/python -m flask --app backend:create_app run --host 127.0.0.1 --port 5000
```

```bash
.venv/bin/python -m celery -A backend.worker:celery worker --pool=solo --loglevel=INFO
```

```bash
.venv/bin/python -m celery -A backend.worker:celery beat --loglevel=INFO --schedule instance/celerybeat-schedule
```

```bash
cd frontend
bun run dev
```

Run only one Beat scheduler. Use the Admin dashboard controls to run emails immediately for a demo.

## Application behavior

- Flask sessions use an HttpOnly cookie and CSRF protection. User roles and account status are checked on the server.
- Admin can create and edit treks, assign active staff, manage accounts, inspect all bookings, and read monthly reports.
- Only assigned staff can manage a trek or view its participants. Admin must open a trek before staff can change it.
- Capacity includes existing participants. Available places equal total capacity minus non-cancelled bookings. Staff changes to available places adjust total capacity accordingly.
- Bookings require an upcoming Open trek with active assigned staff. SQLite transactions and a unique booking index prevent overbooking and duplicate active bookings.
- Cancellation releases a place and retains the cancelled record. A user can book again after cancellation.
- Starting a trek prevents cancellations. Completing it updates all active bookings and locks the trek against further edits.
- Removing a trek archives it, cancels active bookings, and preserves completed and cancelled history.
- Inactive and blacklisted accounts cannot sign in. Account updates revoke existing sessions. Password changes revoke other sessions.
- CSV exports run through Celery. Ready files are private to their owner. Completion shows a persistent on-screen notification with a download link, and failures show an alert. Both remain recorded in Notifications, and downloads appear in History. Pending exports time out after ten minutes.
- Cached trek listings have expiry and are invalidated after changes. Booking decisions always use SQLite. Browsing and bookings continue if the cache is unavailable; exports report a queue error if Redis is unavailable.
- Monthly reports count completed treks, distinct participants, and popular treks by non-cancelled bookings made in the selected month.

## Verification

```bash
.venv/bin/python -m unittest discover -s backend/tests -v
```

To include the real Redis cache, separate Celery worker, and Mailpit integration tests:

```bash
docker compose up -d redis mailpit
TREKLY_TEST_REDIS_URL=redis://127.0.0.1:6379/15 TREKLY_TEST_MAILPIT_SMTP_PORT=1025 TREKLY_TEST_MAILPIT_UI_URL=http://127.0.0.1:8025 .venv/bin/python -m unittest discover -s backend/tests -v
```

```bash
cd frontend
bun run test
bun run build
```

Backend tests cover authentication, permissions, blacklisting, capacity, simultaneous bookings, cancellations, historical records, export privacy, notifications, and email jobs. Frontend tests cover API state updates, session expiry, and rendering each role's screens. The integration test launches a separate Celery worker and verifies CSV exports and actual Mailpit delivery for both manual and scheduled emails.

## Project structure

```text
backend/          Flask API with separate models, schemas, services, routes, and jobs
frontend/         Vue screens, API client, shared state, tests
compose.yaml      Redis and Mailpit services with persistent storage
dev.py            Local service launcher
local_services.py Mailpit startup and readiness checks
instance/         Generated database, signing key, and exports
PRD.md            Original project requirements
```

## Backend organization

The same role folders organize models, services, and routes: `admin/`, `staff/`, `trekker/`, and `shared/`. These match this application's roles. The API continues to use `user` as the trekker role value, and the unified users table stores every account type.

```text
backend/
  app.py
  config.py
  db.py
  errors.py
  security.py
  models/
    schema.py
    admin/
    staff/
    trekker/
    shared/
  schemas/
    accounts.py
    common.py
    mailings.py
    treks.py
  services/
    admin/
    staff/
    trekker/
    shared/
  routes/
    admin/
    staff/
    trekker/
    shared/
  jobs/
    exports.py
    mailings.py
    reminders.py
    reports.py
  worker.py
  tests/
```

`app.py` assembles the Flask application. `config.py` loads settings and local secrets. `db.py` manages connections, transactions, and initialization. `models/schema.py` defines the SQLite tables and indexes.

Models contain SQL and data access. Schemas validate input and serialize responses. Services implement booking rules, ownership checks, account management, cache invalidation, exports, and reports. Routes use Flask blueprints to parse HTTP requests and return service results. Shared modules hold operations used by several roles, including authentication, profile editing, notifications, and common trek updates.

Celery task wrappers live in `jobs/` and call the same business services. `jobs/__init__.py` configures the worker and schedule. The application factory, worker entry point, API URLs, database tables, and local startup commands remain compatible with the existing application.
