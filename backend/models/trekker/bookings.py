from backend.db import get_db
from backend.models.shared.bookings import BOOKING_QUERY


def list_user_bookings(user_id):
    return get_db().execute(BOOKING_QUERY + " WHERE b.user_id=? ORDER BY b.id DESC", (user_id,)).fetchall()


def has_booking(user_id, trek_id):
    return get_db().execute("SELECT id FROM bookings WHERE user_id=? AND trek_id=? AND status!='Cancelled'", (user_id, trek_id)).fetchone() is not None


def create_booking(user_id, trek_id):
    cursor = get_db().execute("INSERT INTO bookings(user_id,trek_id) VALUES(?,?)", (user_id, trek_id))
    return cursor.lastrowid


def dashboard_counts(user_id):
    return dict(get_db().execute("SELECT COALESCE(SUM(status='Booked'),0) AS booked,COALESCE(SUM(status='Completed'),0) AS completed FROM bookings WHERE user_id=?", (user_id,)).fetchone())
