from backend.db import get_db


def create_notification(user_id, message):
    get_db().execute("INSERT INTO notifications(user_id,message) VALUES(?,?)", (user_id, message))


def list_notifications(user_id):
    return get_db().execute("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT 50", (user_id,)).fetchall()


def mark_read(user_id):
    get_db().execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (user_id,))
