from backend.db import get_db


def get_user(user_id):
    return get_db().execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()


def find_by_email(email):
    return get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()


def get_admin():
    return get_db().execute("SELECT * FROM users WHERE role='admin'").fetchone()


def seed_admin(db, email, password_hash):
    if not db.execute("SELECT id FROM users WHERE role='admin'").fetchone():
        db.execute("INSERT INTO users(name,email,password_hash,role) SELECT ?,?,?,'admin' WHERE NOT EXISTS(SELECT 1 FROM users WHERE role='admin')", ("Admin", email, password_hash))


def create_user(name, email, contact, password_hash, role):
    cursor = get_db().execute("INSERT INTO users(name,email,contact,password_hash,role) VALUES(?,?,?,?,?)", (name, email, contact, password_hash, role))
    return cursor.lastrowid


def update_profile(user_id, name, email, contact):
    get_db().execute("UPDATE users SET name=?,email=?,contact=? WHERE id=?", (name, email, contact, user_id))


def update_password(user_id, password_hash, revoke_sessions=False):
    get_db().execute("UPDATE users SET password_hash=?,session_version=session_version+? WHERE id=?", (password_hash, int(revoke_sessions), user_id))
