from flask import Blueprint, g, jsonify

from backend.security import require_role
from backend.services.admin.bookings import list_all_bookings
from backend.services.shared import bookings
from backend.services.trekker import bookings as trekker_bookings


blueprint = Blueprint("shared_bookings", __name__)


@blueprint.get("/bookings")
@require_role("admin", "user")
def list_bookings():
    rows = list_all_bookings() if g.user["role"] == "admin" else trekker_bookings.list_bookings(g.user)
    return jsonify(bookings=rows)


@blueprint.patch("/bookings/<int:booking_id>/cancel")
@require_role()
def cancel_booking(booking_id):
    bookings.cancel_booking(g.user, booking_id)
    return jsonify(message="Booking cancelled.")
