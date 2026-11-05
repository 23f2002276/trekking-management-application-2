import hmac
from functools import wraps

from flask import g, request, session

from .errors import APIError
from .models.shared.users import get_user


def require_role(*roles):
    def decorator(function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            if g.user is None:
                raise APIError("Please sign in.", 401)
            if roles and g.user["role"] not in roles:
                raise APIError("You do not have access to this action.", 403)
            return function(*args, **kwargs)
        return wrapped
    return decorator


def load_user():
    g.user = None
    if not request.path.startswith("/api/"):
        return None
    user_id = session.get("user_id")
    if user_id:
        user = get_user(user_id)
        if user and user["status"] == "Active" and user["session_version"] == session.get("version"):
            g.user = user
        else:
            session.clear()
    if request.method in ("POST", "PATCH", "PUT", "DELETE"):
        expected = session.get("csrf", "")
        actual = request.headers.get("X-CSRF-Token", "")
        if not expected or not hmac.compare_digest(expected, actual):
            raise APIError("Your session expired. Refresh the page and try again.", 403)


def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def register_security(app):
    app.before_request(load_user)
    app.after_request(security_headers)
