from backend.db import transaction
from backend.errors import APIError
from backend.models.admin import treks
from backend.schemas.treks import trek_dict
from backend.models.shared import bookings
from backend.services.shared.cache import invalidate_treks
from backend.services.shared.notifications import notify
from backend.services.shared import treks as shared_treks


def list_treks(filters):
    return shared_treks.filter_treks([trek_dict(row) for row in treks.list_treks()], filters)


def create_trek(data):
    if data.get("status") in ("Started", "Completed"):
        raise APIError("New treks must be pending, approved, open, or closed.")
    values = shared_treks.validate_trek(data)
    with transaction():
        trek_id = treks.create_trek(values)
    invalidate_treks()
    return shared_treks.get_trek(trek_id)


def update_trek(actor, trek_id, data):
    return shared_treks.update_trek(actor, trek_id, data)


def archive_trek(trek_id):
    with transaction(immediate=True):
        trek = shared_treks.get_trek(trek_id)
        if trek["archived"]:
            raise APIError("Trek is already archived.", 409)
        for booking in bookings.list_by_status(trek_id, "Booked"):
            notify(booking["user_id"], f"Your booking for {trek['name']} was cancelled because the trek was removed.")
        bookings.cancel_trek_bookings(trek_id)
        treks.archive_trek(trek_id)
    invalidate_treks()
