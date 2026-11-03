import os
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4


def local_secret(path):
    if not path.exists():
        temporary = path.with_name(f".{path.name}-{uuid4().hex}")
        try:
            with os.fdopen(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as file:
                file.write(secrets.token_urlsafe(32))
            os.link(temporary, path)
        except FileExistsError:
            pass
        finally:
            temporary.unlink(missing_ok=True)
    return path.read_text().strip()


def configure_app(app, test_config=None):
    settings = test_config or {}
    instance = Path(settings.get("INSTANCE_PATH", os.environ.get("INSTANCE_PATH", app.instance_path)))
    instance.mkdir(parents=True, exist_ok=True)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or local_secret(instance / "session-secret"),
        DATABASE=os.environ.get("DATABASE", str(instance / "trekly.sqlite3")),
        ADMIN_EMAIL=os.environ.get("ADMIN_EMAIL", "admin@trekly.local"),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD") or settings.get("ADMIN_PASSWORD") or local_secret(instance / "admin-password.txt"),
        ADMIN_PASSWORD_FILE=str(instance / "admin-password.txt"),
        CACHE_URL=os.environ.get("CACHE_URL", "redis://127.0.0.1:6379/1"),
        CACHE_TTL=int(os.environ.get("CACHE_TTL", "60")),
        BROKER_URL=os.environ.get("BROKER_URL", "redis://127.0.0.1:6379/0"),
        TASK_QUEUE=os.environ.get("TASK_QUEUE", "celery"),
        EXPORT_DIR=os.environ.get("EXPORT_DIR", str(instance / "exports")),
        MAIL_FROM=os.environ.get("MAIL_FROM", "trekly@localhost"),
        MAILPIT_HOST=os.environ.get("MAILPIT_HOST", "127.0.0.1"),
        MAILPIT_SMTP_PORT=int(os.environ.get("MAILPIT_SMTP_PORT", "1025")),
        MAILPIT_UI_URL=os.environ.get("MAILPIT_UI_URL", "http://localhost:8025"),
        DAILY_REMINDER_TIME=os.environ.get("DAILY_REMINDER_TIME", "08:00"),
        JOB_TIMEZONE="Asia/Kolkata",
        REMINDER_DAYS=int(os.environ.get("REMINDER_DAYS", "3")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
        MAX_CONTENT_LENGTH=65536,
    )
    app.config.update(settings)
    for key in ("DATABASE", "EXPORT_DIR"):
        app.config[key] = str(Path(app.config[key]).resolve())
    reminder_time = datetime.strptime(app.config["DAILY_REMINDER_TIME"], "%H:%M")
    app.config["REMINDER_HOUR"] = reminder_time.hour
    app.config["REMINDER_MINUTE"] = reminder_time.minute
    app.config["DAILY_REMINDER_TIME"] = reminder_time.strftime("%H:%M")
