from flask import Blueprint, g, jsonify, request

from backend.schemas.common import payload
from backend.security import require_role
from backend.services.admin import treks as admin_treks
from backend.services.staff import treks as staff_treks
from backend.services.trekker import treks as trekker_treks


blueprint = Blueprint("shared_treks", __name__)


@blueprint.get("/treks")
@require_role()
def list_treks():
    if g.user["role"] == "admin":
        result = admin_treks.list_treks(request.args)
    elif g.user["role"] == "staff":
        result = staff_treks.list_treks(g.user, request.args)
    else:
        result = trekker_treks.list_treks(request.args)
    return jsonify(treks=result)


@blueprint.patch("/treks/<int:trek_id>")
@require_role("admin", "staff")
def update_trek(trek_id):
    service = admin_treks if g.user["role"] == "admin" else staff_treks
    return jsonify(trek=service.update_trek(g.user, trek_id, payload()))
