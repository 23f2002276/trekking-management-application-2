from flask import Blueprint, jsonify

from backend.schemas.common import payload
from backend.services.trekker.accounts import register


blueprint = Blueprint("trekker_accounts", __name__)


@blueprint.post("/auth/register")
def register_account():
    register(payload())
    return jsonify(message="Account created. Please sign in."), 201
