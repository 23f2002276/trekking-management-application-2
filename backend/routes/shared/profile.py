from flask import Blueprint, g, jsonify

from backend.schemas.common import payload
from backend.security import require_role
from backend.services.shared.profile import update_profile


blueprint = Blueprint("shared_profile", __name__)


@blueprint.patch("/profile")
@require_role()
def profile():
    return jsonify(user=update_profile(g.user, payload()))
