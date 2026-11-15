import smtplib

from celery import shared_task

from backend.services.admin.mailings import run_scheduled


@shared_task(name="trekly.daily_reminders", autoretry_for=(OSError, smtplib.SMTPException), retry_backoff=True, max_retries=3)
def daily_reminders():
    return run_scheduled("daily")
