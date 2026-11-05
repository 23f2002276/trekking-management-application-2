import secrets

from flask import current_app, session
from werkzeug.security import check_password_hash, generate_password_hash

from backend.errors import APIError
from backend.models.shared import users
from backend.schemas.accounts import public_user
from backend.schemas.common import text_field


def session_data(user):
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return {"user": public_user(user) if user else None, "csrf": session["csrf"]}


def login(data):
    email = text_field(data, "email", 254).lower()
    password = data.get("password", "")
    if not isinstance(password, str) or len(password) > 128:
        raise APIError("Invalid email or password.", 401)
    user = users.find_by_email(email)
    dummy_hash = current_app.extensions.get("dummy_hash")
    if dummy_hash is None:
        dummy_hash = generate_password_hash(secrets.token_urlsafe(32))
        current_app.extensions["dummy_hash"] = dummy_hash
    valid = check_password_hash(user["password_hash"] if user else dummy_hash, password)
    if not user or not valid:
        raise APIError("Invalid email or password.", 401)
    if user["status"] != "Active":
        raise APIError("This account is inactive or blacklisted. Contact the administrator.", 403)
    session.clear()
    session.permanent = True
    session.update(user_id=user["id"], version=user["session_version"], csrf=secrets.token_urlsafe(32))
    return session_data(user)


def logout():
    session.clear()
    session["csrf"] = secrets.token_urlsafe(32)
    return {"csrf": session["csrf"]}
