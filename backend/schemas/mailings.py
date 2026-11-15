import re
from datetime import date, timedelta

from backend.errors import APIError


def mailing_period(data, today):
    kind = data.get("kind")
    if kind not in ("daily", "monthly"):
        raise APIError("Choose daily reminders or monthly emails.")
    if kind == "daily":
        return kind, today.isoformat()
    previous = today.replace(day=1) - timedelta(days=1)
    month = data.get("month", previous.strftime("%Y-%m"))
    if not isinstance(month, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}", month):
        raise APIError("Choose a valid report month.")
    try:
        selected = date.fromisoformat(month + "-01")
    except ValueError:
        raise APIError("Choose a valid report month.") from None
    if selected > today.replace(day=1):
        raise APIError("Monthly emails cannot be sent for a future month.")
    return kind, month
