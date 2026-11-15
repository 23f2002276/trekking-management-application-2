from celery import shared_task

from backend.services.trekker.exports import generate_export


@shared_task(name="trekly.export_history")
def export_history(export_id):
    return generate_export(export_id)
