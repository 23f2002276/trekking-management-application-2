from backend.db import get_db


def dashboard_counts():
    db = get_db()
    return {
        "treks": db.execute("SELECT COUNT(*) FROM treks WHERE archived=0").fetchone()[0],
        "users": db.execute("SELECT COUNT(*) FROM users WHERE role='user'").fetchone()[0],
        "staff": db.execute("SELECT COUNT(*) FROM users WHERE role='staff'").fetchone()[0],
        "bookings": db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],
    }


def monthly_activity(start, end):
    db = get_db()
    conducted = db.execute("SELECT COUNT(*) FROM treks WHERE completed_at>=? AND completed_at<?", (start, end)).fetchone()[0]
    participants = db.execute("SELECT COUNT(DISTINCT b.user_id) FROM bookings b JOIN treks t ON t.id=b.trek_id WHERE b.status='Completed' AND t.completed_at>=? AND t.completed_at<?", (start, end)).fetchone()[0]
    popular = [dict(row) for row in db.execute("SELECT t.id,t.name,COUNT(b.id) AS bookings FROM treks t JOIN bookings b ON b.trek_id=t.id WHERE b.created_at>=? AND b.created_at<? AND b.status!='Cancelled' GROUP BY t.id ORDER BY bookings DESC,t.id LIMIT 10", (start, end))]
    return conducted, participants, popular
