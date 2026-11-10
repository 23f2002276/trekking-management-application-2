from backend.db import get_db
from backend.models.shared.treks import TREK_QUERY


def list_assigned_treks(staff_id):
    return get_db().execute(TREK_QUERY + " WHERE t.staff_id=? AND t.archived=0 ORDER BY t.start_date", (staff_id,)).fetchall()


def dashboard_counts(staff_id):
    db = get_db()
    counts = dict(db.execute("SELECT COUNT(*) AS treks,COALESCE(SUM(status='Started'),0) AS ongoing FROM treks WHERE staff_id=? AND archived=0", (staff_id,)).fetchone())
    counts["participants"] = db.execute("SELECT COUNT(*) FROM bookings b JOIN treks t ON t.id=b.trek_id WHERE t.staff_id=? AND t.archived=0 AND b.status!='Cancelled'", (staff_id,)).fetchone()[0]
    return counts
