from backend.db import get_db
from backend.models.shared.bookings import BOOKING_QUERY


def list_bookings():
    return get_db().execute(BOOKING_QUERY + " ORDER BY b.id DESC").fetchall()
