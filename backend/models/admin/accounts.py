from backend.db import get_db


def list_accounts(role):
    return get_db().execute("SELECT * FROM users WHERE role=? ORDER BY id DESC", (role,)).fetchall()


def get_managed_account(user_id):
    return get_db().execute("SELECT * FROM users WHERE id=? AND role!='admin'", (user_id,)).fetchone()


def update_account(user_id, name, email, contact, status):
    get_db().execute("UPDATE users SET name=?,email=?,contact=?,status=?,session_version=session_version+1 WHERE id=?", (name, email, contact, status, user_id))
