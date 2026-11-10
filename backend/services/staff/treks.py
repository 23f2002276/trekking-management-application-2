from backend.errors import APIError
from backend.models.shared import bookings
from backend.models.staff import treks
from backend.schemas.treks import trek_dict
from backend.services.shared import treks as shared_treks


def list_treks(actor, filters):
    rows = [trek_dict(row) for row in treks.list_assigned_treks(actor["id"])]
    return shared_treks.filter_treks(rows, filters)


def validate_changes(trek, data):
    if set(data) - {"total_slots", "status"}:
        raise APIError("Staff can update capacity and trek status only.", 403)
    if data.get("status", trek["status"]) not in ("Open", "Closed", "Started", "Completed") or trek["status"] in ("Pending", "Approved"):
        raise APIError("An administrator must open this trek first.", 403)


def update_trek(actor, trek_id, data):
    return shared_treks.update_trek(actor, trek_id, data, validate_changes)


def list_participants(actor, trek_id):
    trek = shared_treks.get_trek(trek_id)
    shared_treks.require_assignment(actor, trek)
    return [dict(row) for row in bookings.list_participants(trek_id)]


def dashboard(actor):
    return treks.dashboard_counts(actor["id"])
