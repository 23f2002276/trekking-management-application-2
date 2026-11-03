from backend.db import get_db


BOOKING_QUERY = """
SELECT b.*, u.name AS user_name, u.email, u.contact, t.name AS trek_name,
    t.location, t.start_date, t.end_date, t.status AS trek_status, t.archived,
    t.instructions, t.completed_at
FROM bookings b JOIN users u ON b.user_id=u.id JOIN treks t ON b.trek_id=t.id
"""


def get_booking(booking_id):
    return get_db().execute(BOOKING_QUERY + " WHERE b.id=?", (booking_id,)).fetchone()


def list_participants(trek_id):
    return get_db().execute(BOOKING_QUERY + " WHERE b.trek_id=? ORDER BY b.id DESC", (trek_id,)).fetchall()


def list_by_status(trek_id, status):
    return get_db().execute("SELECT user_id FROM bookings WHERE trek_id=? AND status=?", (trek_id, status)).fetchall()


def cancel_booking(booking_id):
    get_db().execute("UPDATE bookings SET status='Cancelled' WHERE id=?", (booking_id,))


def complete_trek_bookings(trek_id):
    get_db().execute("UPDATE bookings SET status='Completed' WHERE trek_id=? AND status='Booked'", (trek_id,))


def cancel_trek_bookings(trek_id):
    get_db().execute("UPDATE bookings SET status='Cancelled' WHERE trek_id=? AND status='Booked'", (trek_id,))


def upcoming_bookings(start, end):
    return get_db().execute(BOOKING_QUERY + " WHERE b.status='Booked' AND u.role='user' AND u.status='Active' AND t.archived=0 AND t.status IN ('Open','Closed') AND t.start_date>=? AND t.start_date<=?", (start, end)).fetchall()
