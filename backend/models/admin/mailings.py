from backend.db import get_db


def create_batch(batch_id, kind, period, source, requested_by):
    get_db().execute("INSERT INTO email_batches(id,kind,period,source,requested_by) VALUES(?,?,?,?,?)", (batch_id, kind, period, source, requested_by))


def get_batch(batch_id):
    return get_db().execute("SELECT * FROM email_batches WHERE id=?", (batch_id,)).fetchone()


def scheduled_batch(kind, period):
    return get_db().execute("SELECT * FROM email_batches WHERE kind=? AND period=? AND source='Scheduled'", (kind, period)).fetchone()


def active_batch(kind, period):
    return get_db().execute("SELECT id FROM email_batches WHERE kind=? AND period=? AND status IN ('Pending','Running')", (kind, period)).fetchone()


def list_batches():
    return get_db().execute("SELECT * FROM email_batches ORDER BY created_at DESC,rowid DESC LIMIT 20").fetchall()


def claim_batch(batch_id):
    cursor = get_db().execute("UPDATE email_batches SET status='Running',error=NULL,finished_at=NULL WHERE id=? AND status IN ('Pending','Failed')", (batch_id,))
    return cursor.rowcount == 1


def update_progress(batch_id, count):
    get_db().execute("UPDATE email_batches SET sent_count=? WHERE id=?", (count, batch_id))


def finish_batch(batch_id, status, count, error=None):
    get_db().execute("UPDATE email_batches SET status=?,sent_count=?,error=?,finished_at=strftime('%Y-%m-%dT%H:%M:%SZ','now') WHERE id=?", (status, count, error, batch_id))


def expire_batches():
    get_db().execute("UPDATE email_batches SET status='Failed',error='The email job timed out. Please send it again.' WHERE status IN ('Pending','Running') AND created_at<strftime('%Y-%m-%dT%H:%M:%SZ','now','-10 minutes')")

