from backend.db import get_db


TREK_QUERY = """
SELECT t.*, s.name AS staff_name,
    (SELECT COUNT(*) FROM bookings b WHERE b.trek_id=t.id AND b.status!='Cancelled') AS participants
FROM treks t LEFT JOIN users s ON s.id=t.staff_id
"""


def get_trek(trek_id):
    return get_db().execute(TREK_QUERY + " WHERE t.id=?", (trek_id,)).fetchone()


def list_public_treks():
    return get_db().execute(TREK_QUERY + " WHERE t.archived=0 AND t.status IN ('Approved','Open') ORDER BY t.start_date,t.id").fetchall()


def update_trek(trek_id, values):
    get_db().execute("UPDATE treks SET name=?,location=?,difficulty=?,duration=?,total_slots=?,staff_id=?,status=?,start_date=?,end_date=?,instructions=? WHERE id=?", (*values, trek_id))


def complete_trek(trek_id, completed_at):
    get_db().execute("UPDATE treks SET completed_at=? WHERE id=?", (completed_at, trek_id))
