from datetime import date

from backend.errors import APIError
from .common import integer, text_field


def trek_fields(data, existing=None):
    values = dict(existing or {})
    values.update(data)
    name = text_field(values, "name", 150)
    location = text_field(values, "location", 150)
    instructions = text_field(values, "instructions", 4000, False)
    difficulty = values.get("difficulty")
    status = values.get("status", "Pending")
    if difficulty not in ("Easy", "Moderate", "Hard") or status not in ("Pending", "Approved", "Open", "Closed", "Started", "Completed"):
        raise APIError("Invalid difficulty or trek status.")
    try:
        start = date.fromisoformat(values.get("start_date", ""))
        end = date.fromisoformat(values.get("end_date", ""))
    except (ValueError, TypeError):
        raise APIError("Valid start and end dates are required.") from None
    duration = (end - start).days + 1
    if not 1 <= duration <= 365:
        raise APIError("Trek dates must span 1 to 365 days.")
    total = integer(values.get("total_slots"), "Total slots")
    staff_id = values.get("staff_id")
    staff_id = integer(staff_id, "Staff ID", maximum=2147483647) if staff_id not in (None, "") else None
    return name, location, difficulty, duration, total, staff_id, status, start.isoformat(), end.isoformat(), instructions


def trek_dict(row):
    result = dict(row)
    result["slots"] = result["total_slots"] - result["participants"]
    return result
