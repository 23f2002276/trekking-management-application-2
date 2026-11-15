from backend.models.shared.users import get_admin
from .reports import report_for_month


def monthly_messages(period):
    admin = get_admin()
    report = report_for_month(period)
    yield {
        "recipient_id": admin["id"], "email": admin["email"],
        "subject": f"Monthly activity report - {period}", "body": report["html"],
        "key": f"admin:{admin['id']}",
        "notification": f"Your monthly activity report for {period} is available in Mailpit.",
    }
