from flask import Blueprint, g, jsonify

from backend.schemas.common import payload
from backend.security import require_role
from backend.services.admin import mailings


blueprint = Blueprint("admin_mailings", __name__)


@blueprint.get("/mailings")
@require_role("admin")
def list_mailings():
    return jsonify(mailings.list_mailings())


@blueprint.post("/mailings")
@require_role("admin")
def send_mailing():
    return jsonify(batch=mailings.request_mailing(g.user, payload())), 202
