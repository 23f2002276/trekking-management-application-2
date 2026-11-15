import smtplib

from flask import current_app

from backend.db import transaction
from backend.models.admin import mailings
from backend.models.shared.mail import delivered_in_batch
from backend.services.shared.mail import check_mailpit, deliver_mail
from backend.services.shared.notifications import notify
from backend.services.trekker.reminders import reminder_messages
from .monthly_mail import monthly_messages


def fail_batch(batch_id, error):
    with transaction():
        mailings.finish_batch(batch_id, "Failed", delivered_in_batch(batch_id), error)


def process_batch(batch_id):
    with transaction(immediate=True):
        batch = mailings.get_batch(batch_id)
        if not batch or not mailings.claim_batch(batch_id):
            return batch["sent_count"] if batch else 0
    try:
        check_mailpit()
        messages = reminder_messages(batch["period"]) if batch["kind"] == "daily" else monthly_messages(batch["period"])
        for message in messages:
            key = f"mailpit:batch:{batch_id}:{message['key']}"
            if deliver_mail(message["email"], message["subject"], message["body"], key):
                with transaction():
                    mailings.update_progress(batch_id, delivered_in_batch(batch_id))
                    notify(message["recipient_id"], message["notification"])
        count = delivered_in_batch(batch_id)
        with transaction():
            mailings.finish_batch(batch_id, "Completed", count)
            if batch["requested_by"]:
                notify(batch["requested_by"], f"{batch['kind'].capitalize()} emails finished: {count} messages captured in Mailpit.")
        return count
    except (OSError, smtplib.SMTPException):
        fail_batch(batch_id, "Mailpit is unavailable. Start Mailpit and send this batch again.")
        raise
    except Exception:
        fail_batch(batch_id, "The email job failed. Please send it again.")
        current_app.logger.exception("Email batch failed")
        raise
