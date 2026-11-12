from flask import Blueprint, g, jsonify

from backend.schemas.common import payload
from backend.security import require_role
from backend.services.trekker.bookings import book_trek


blueprint = Blueprint("trekker_bookings", __name__)


@blueprint.post("/bookings")
@require_role("user")
def create_booking():
    return jsonify(booking=book_trek(g.user, payload())), 201
