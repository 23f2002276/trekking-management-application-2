from backend.db import get_db


def get_export(export_id, user_id=None):
    query = "SELECT * FROM exports WHERE id=?"
    parameters = (export_id,)
    if user_id is not None:
        query += " AND user_id=?"
        parameters += (user_id,)
    return get_db().execute(query, parameters).fetchone()


def recent_pending_export(user_id):
    return get_db().execute("SELECT id FROM exports WHERE user_id=? AND status='Pending' AND created_at>strftime('%Y-%m-%dT%H:%M:%SZ','now','-10 minutes')", (user_id,)).fetchone()


def create_export(export_id, user_id):
    get_db().execute("INSERT INTO exports(id,user_id) VALUES(?,?)", (export_id, user_id))


def update_status(export_id, status, error=None):
    get_db().execute("UPDATE exports SET status=?,error=? WHERE id=?", (status, error, export_id))


def expire_pending_exports(user_id):
    get_db().execute("UPDATE exports SET status='Failed',error='Export timed out. Please retry.' WHERE user_id=? AND status='Pending' AND created_at<strftime('%Y-%m-%dT%H:%M:%SZ','now','-10 minutes')", (user_id,))


def list_exports(user_id):
    return get_db().execute("SELECT * FROM exports WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,)).fetchall()
