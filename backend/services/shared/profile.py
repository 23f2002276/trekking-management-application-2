from flask import session
from werkzeug.security import check_password_hash, generate_password_hash

from backend.db import transaction
from backend.errors import APIError
from backend.models.shared import users
from backend.schemas.accounts import account_fields, public_user
from .cache import invalidate_treks


def update_profile(actor, data):
    name, email, contact, password = account_fields(data, False)
    if password or email != actor["email"]:
        current_password = data.get("current_password", "")
        if not isinstance(current_password, str) or not current_password or len(current_password) > 128:
            raise APIError("Current password is required.")
        if not check_password_hash(actor["password_hash"], current_password):
            raise APIError("Current password is incorrect.", 403)
    with transaction():
        users.update_profile(actor["id"], name, email, contact)
        if password:
            users.update_password(actor["id"], generate_password_hash(password), revoke_sessions=True)
    if password:
        session["version"] = actor["session_version"] + 1
    invalidate_treks()
    return public_user(users.get_user(actor["id"]))
