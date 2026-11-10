from backend.db import transaction
from backend.models.shared import notifications


def notify(user_id, message):
    notifications.create_notification(user_id, message)


def list_notifications(user_id):
    return [dict(row) for row in notifications.list_notifications(user_id)]


def mark_read(user_id):
    with transaction():
        notifications.mark_read(user_id)
