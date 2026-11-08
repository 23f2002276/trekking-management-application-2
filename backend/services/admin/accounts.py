from werkzeug.security import generate_password_hash

from backend.db import transaction
from backend.errors import APIError
from backend.models.admin import accounts
from backend.models.shared import users
from backend.schemas.accounts import account_fields, public_user
from backend.services.shared.cache import invalidate_treks


def list_accounts(filters):
    role = filters.get("role", "user")
    if role not in ("staff", "user"):
        raise APIError("Invalid account role.")
    search = filters.get("search", "").lower()
    return [public_user(row) for row in accounts.list_accounts(role) if search in f"{row['name']} {row['email']} {row['contact']}".lower()]


def create_staff(data):
    name, email, contact, password = account_fields(data)
    with transaction():
        user_id = users.create_user(name, email, contact, generate_password_hash(password), "staff")
    return public_user(users.get_user(user_id))


def update_account(user_id, data):
    with transaction():
        user = accounts.get_managed_account(user_id)
        if not user:
            raise APIError("Account not found.", 404)
        status = data.get("status", user["status"])
        if status not in ("Active", "Inactive", "Blacklisted"):
            raise APIError("Invalid account status.")
        name, email, contact, password = account_fields({**dict(user), **data}, False)
        accounts.update_account(user_id, name, email, contact, status)
        if password:
            users.update_password(user_id, generate_password_hash(password))
    invalidate_treks()
    return public_user(users.get_user(user_id))
