from flask import Blueprint, g, jsonify

from backend.security import require_role
from backend.services.staff.treks import list_participants


blueprint = Blueprint("staff_treks", __name__)


@blueprint.get("/treks/<int:trek_id>/participants")
@require_role("admin", "staff")
def participants(trek_id):
    return jsonify(bookings=list_participants(g.user, trek_id))
