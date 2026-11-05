from werkzeug.security import generate_password_hash

from backend.db import transaction
from backend.models.shared.users import create_user
from backend.schemas.accounts import account_fields


def register(data):
    name, email, contact, password = account_fields(data)
    with transaction():
        create_user(name, email, contact, generate_password_hash(password), "user")
