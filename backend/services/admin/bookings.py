from backend.models.admin import bookings


def list_all_bookings():
    return [dict(row) for row in bookings.list_bookings()]
