from flask import Blueprint, g, jsonify

from backend.schemas.common import payload
from backend.services.shared import auth


blueprint = Blueprint("shared_auth", __name__)


@blueprint.get("/auth/session")
def session_info():
    return jsonify(auth.session_data(g.user))


@blueprint.post("/auth/login")
def login():
    return jsonify(auth.login(payload()))


@blueprint.post("/auth/logout")
def logout():
    return jsonify(auth.logout())
