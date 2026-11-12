from datetime import date

from backend.db import transaction
from backend.errors import APIError
from backend.models.shared import bookings as shared_bookings, users
from backend.models.trekker import bookings
from backend.schemas.common import integer
from backend.services.shared.cache import invalidate_treks
from backend.services.shared.notifications import notify
from backend.services.shared.treks import get_trek


def list_bookings(actor):
    return [dict(row) for row in bookings.list_user_bookings(actor["id"])]


def book_trek(actor, data):
    trek_id = integer(data.get("trek_id"), "Trek ID", maximum=2147483647)
    with transaction(immediate=True):
        trek = get_trek(trek_id)
        if trek["archived"] or trek["status"] != "Open" or trek["start_date"] < date.today().isoformat():
            raise APIError("Bookings are allowed only for upcoming open treks.", 409)
        staff = users.get_user(trek["staff_id"])
        if not staff or staff["status"] != "Active":
            raise APIError("This trek is temporarily unavailable.", 409)
        if bookings.has_booking(actor["id"], trek_id):
            raise APIError("You already have a booking for this trek.", 409)
        if trek["slots"] <= 0:
            raise APIError("This trek is fully booked.", 409)
        booking_id = bookings.create_booking(actor["id"], trek_id)
        notify(actor["id"], f"Your booking for {trek['name']} on {trek['start_date']} is confirmed.")
    invalidate_treks()
    return dict(shared_bookings.get_booking(booking_id))


def dashboard(actor):
    return bookings.dashboard_counts(actor["id"])
