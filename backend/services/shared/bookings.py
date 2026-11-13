from backend.db import transaction
from backend.errors import APIError
from backend.models.shared import bookings
from .cache import invalidate_treks
from .notifications import notify
from .treks import get_trek, require_assignment


def cancel_booking(actor, booking_id):
    with transaction(immediate=True):
        booking = bookings.get_booking(booking_id)
        if not booking:
            raise APIError("Booking not found.", 404)
        trek = get_trek(booking["trek_id"])
        if actor["role"] == "user" and booking["user_id"] != actor["id"]:
            raise APIError("You cannot change another user's booking.", 403)
        if actor["role"] == "staff":
            require_assignment(actor, trek)
        if booking["status"] != "Booked" or trek["status"] in ("Started", "Completed"):
            raise APIError("Only bookings for treks that have not started can be cancelled.", 409)
        bookings.cancel_booking(booking_id)
        notify(booking["user_id"], f"Your booking for {trek['name']} has been cancelled.")
    invalidate_treks()
