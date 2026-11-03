import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from flask import current_app, g
from werkzeug.security import generate_password_hash

from .models.schema import SCHEMA


def connect(path):
    db = sqlite3.connect(path, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA busy_timeout = 15000")
    return db


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@contextmanager
def transaction(immediate=False):
    db = get_db()
    db.execute("BEGIN IMMEDIATE" if immediate else "BEGIN")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise


def init_db(app):
    from .models.shared.users import seed_admin
    from .models.shared.mail import remove_legacy_deliveries
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("PRAGMA journal_mode = WAL")
        db.executescript(SCHEMA)
        remove_legacy_deliveries(db)
        seed_admin(db, app.config["ADMIN_EMAIL"], generate_password_hash(app.config["ADMIN_PASSWORD"]))
        db.commit()
    app.teardown_appcontext(close_db)
