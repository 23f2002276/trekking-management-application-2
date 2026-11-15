from backend.db import get_db


def was_delivered(key):
    return get_db().execute("SELECT key FROM deliveries WHERE key=?", (key,)).fetchone() is not None


def record_delivery(key):
    get_db().execute("INSERT OR IGNORE INTO deliveries(key) VALUES(?)", (key,))


def delivered_in_batch(batch_id):
    return get_db().execute("SELECT COUNT(*) FROM deliveries WHERE key LIKE ?", (f"mailpit:batch:{batch_id}:%",)).fetchone()[0]


def remove_legacy_deliveries(db):
    db.execute("DELETE FROM deliveries WHERE key NOT LIKE 'mailpit:%'")
