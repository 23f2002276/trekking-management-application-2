import re

from backend.errors import APIError
from .common import text_field


def account_fields(data, password_required=True):
    name = text_field(data, "name", 100)
    email = text_field(data, "email", 254).lower()
    contact = text_field(data, "contact", 25)
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise APIError("Enter a valid email address.")
    if not re.fullmatch(r"\+?[0-9 ()-]{7,25}", contact):
        raise APIError("Enter a valid contact number.")
    password = data.get("password", "")
    if not isinstance(password, str) or (password_required or password) and not 8 <= len(password) <= 128:
        raise APIError("Password must contain 8 to 128 characters.")
    return name, email, contact, password


def public_user(row):
    return {key: row[key] for key in ("id", "name", "email", "contact", "role", "status")}
