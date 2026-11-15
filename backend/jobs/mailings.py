from celery import shared_task

from backend.services.admin.mail_delivery import process_batch


@shared_task(name="trekly.email_batch")
def email_batch(batch_id):
    return process_batch(batch_id)
