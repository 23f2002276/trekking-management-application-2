from flask import Blueprint, jsonify

from backend.schemas.common import payload
from backend.security import require_role
from backend.services.admin import treks


blueprint = Blueprint("admin_treks", __name__)


@blueprint.post("/treks")
@require_role("admin")
def create_trek():
    return jsonify(trek=treks.create_trek(payload())), 201


@blueprint.delete("/treks/<int:trek_id>")
@require_role("admin")
def archive_trek(trek_id):
    treks.archive_trek(trek_id)
    return jsonify(message="Trek archived. Historical records are preserved.")
