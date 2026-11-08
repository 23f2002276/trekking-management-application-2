from flask import Blueprint, g, jsonify

from backend.security import require_role
from backend.services.admin import reports
from backend.services.staff import treks
from backend.services.trekker import bookings


blueprint = Blueprint("shared_dashboard", __name__)


@blueprint.get("/dashboard")
@require_role()
def dashboard():
    if g.user["role"] == "admin":
        counts = reports.dashboard()
    elif g.user["role"] == "staff":
        counts = treks.dashboard(g.user)
    else:
        counts = bookings.dashboard(g.user)
    return jsonify(counts=counts)
