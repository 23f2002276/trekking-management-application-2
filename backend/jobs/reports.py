import smtplib

from celery import shared_task

from backend.services.admin.mailings import run_scheduled


@shared_task(name="trekly.monthly_report", autoretry_for=(OSError, smtplib.SMTPException), retry_backoff=True, max_retries=3)
def monthly_report():
    return run_scheduled("monthly")
