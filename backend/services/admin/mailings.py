from uuid import uuid4

from flask import current_app

from backend.db import transaction
from backend.errors import APIError
from backend.models.admin import mailings
from backend.models.shared.users import get_admin
from backend.schemas.mailings import mailing_period
from backend.services.shared.calendar import today
from backend.services.shared.mail import check_mailpit
from .mail_delivery import fail_batch, process_batch


def list_mailings():
    with transaction():
        mailings.expire_batches()
    return {
        "batches": [dict(row) for row in mailings.list_batches()],
        "mailpit_url": current_app.config["MAILPIT_UI_URL"],
        "reminder_days": current_app.config["REMINDER_DAYS"],
        "daily_time": current_app.config["DAILY_REMINDER_TIME"],
        "timezone": current_app.config["JOB_TIMEZONE"],
    }


def request_mailing(actor, data):
    kind, period = mailing_period(data, today())
    batch_id = uuid4().hex
    with transaction(immediate=True):
        if mailings.active_batch(kind, period):
            raise APIError("An email batch for this period is already being prepared.", 409)
        mailings.create_batch(batch_id, kind, period, "Manual", actor["id"])
    try:
        check_mailpit()
    except Exception:
        error = "Mailpit is unavailable. Start Mailpit and try again."
        fail_batch(batch_id, error)
        raise APIError(error, 503) from None
    try:
        current_app.extensions["celery"].signature("trekly.email_batch", args=[batch_id]).apply_async(task_id=batch_id, retry=False)
    except Exception:
        existing = mailings.get_batch(batch_id)
        error = existing["error"] or "The background service is unavailable. Start Redis and the Celery worker, then retry."
        fail_batch(batch_id, error)
        raise APIError(error, 503) from None
    return dict(mailings.get_batch(batch_id))


def run_scheduled(kind):
    kind, period = mailing_period({"kind": kind}, today())
    with transaction(immediate=True):
        batch = mailings.scheduled_batch(kind, period)
        if not batch:
            if mailings.active_batch(kind, period):
                return 0
            batch_id = uuid4().hex
            mailings.create_batch(batch_id, kind, period, "Scheduled", get_admin()["id"])
        else:
            if batch["status"] == "Completed":
                return 0
            batch_id = batch["id"]
    return process_batch(batch_id)
