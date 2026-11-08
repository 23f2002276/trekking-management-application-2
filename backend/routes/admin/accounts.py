from flask import Blueprint, jsonify, request

from backend.schemas.common import payload
from backend.security import require_role
from backend.services.admin import accounts


blueprint = Blueprint("admin_accounts", __name__)


@blueprint.get("/people")
@require_role("admin")
def list_accounts():
    return jsonify(people=accounts.list_accounts(request.args))


@blueprint.post("/people")
@require_role("admin")
def create_staff():
    return jsonify(user=accounts.create_staff(payload())), 201


@blueprint.patch("/people/<int:user_id>")
@require_role("admin")
def update_account(user_id):
    return jsonify(user=accounts.update_account(user_id, payload()))
