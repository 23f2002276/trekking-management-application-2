from datetime import date, datetime, timezone

from backend.db import transaction
from backend.errors import APIError
from backend.models.shared import bookings, treks, users
from backend.schemas.common import integer
from backend.schemas.treks import trek_dict, trek_fields
from .cache import invalidate_treks
from .notifications import notify


def get_trek(trek_id):
    row = treks.get_trek(trek_id)
    if row is None:
        raise APIError("Trek not found.", 404)
    return trek_dict(row)


def require_assignment(actor, trek):
    if actor["role"] != "admin" and trek["staff_id"] != actor["id"]:
        raise APIError("Only the assigned staff member can manage this trek.", 403)


def filter_treks(rows, filters, upcoming=False):
    search = filters.get("search", "").lower()
    difficulty = filters.get("difficulty", "")
    location = filters.get("location", "").lower()
    duration = filters.get("duration", "")
    days = integer(duration, "Duration", maximum=365) if duration else None
    today = date.today().isoformat()
    return [t for t in rows if search in f"{t['name']} {t['location']}".lower() and (not difficulty or t["difficulty"] == difficulty) and (not location or location in t["location"].lower()) and (days is None or t["duration"] <= days) and (not upcoming or t["start_date"] >= today)]


def validate_trek(data, existing=None):
    values = trek_fields(data, existing)
    total, staff_id, status, start = values[4:8]
    if staff_id is not None:
        staff = users.get_user(staff_id)
        if not staff or staff["role"] != "staff" or staff["status"] != "Active":
            if not existing or staff_id != existing["staff_id"] or status in ("Open", "Started"):
                raise APIError("Assign an active staff account.")
    if status in ("Open", "Started") and not staff_id:
        raise APIError("Assign staff before opening or starting a trek.")
    if existing and total < existing["participants"]:
        raise APIError("Capacity cannot be lower than the registered participant count.")
    if existing and existing["status"] == "Completed" and status != "Completed":
        raise APIError("Completed treks cannot be reopened.")
    if status == "Open" and start < date.today().isoformat():
        raise APIError("An open trek cannot have a past start date.")
    return values


def update_trek(actor, trek_id, data, validate_changes=None):
    with transaction(immediate=True):
        trek = get_trek(trek_id)
        require_assignment(actor, trek)
        if trek["archived"]:
            raise APIError("Archived treks cannot be changed.", 409)
        if validate_changes:
            validate_changes(trek, data)
        if trek["status"] == "Completed":
            raise APIError("Completed treks cannot be changed.", 409)
        if trek["status"] == "Started" and data.get("status", "Started") not in ("Started", "Completed"):
            raise APIError("A started trek can only be completed.")
        values = validate_trek(data, trek)
        treks.update_trek(trek_id, values)
        if values[6] == "Completed":
            treks.complete_trek(trek_id, datetime.now(timezone.utc).isoformat())
            bookings.complete_trek_bookings(trek_id)
            for row in bookings.list_by_status(trek_id, "Completed"):
                notify(row["user_id"], f"{trek['name']} is completed. Your trekking history has been updated.")
    invalidate_treks()
    return get_trek(trek_id)
