from backend.db import get_db
from backend.models.shared.treks import TREK_QUERY


def list_treks():
    return get_db().execute(TREK_QUERY + " ORDER BY t.archived,t.start_date DESC").fetchall()


def create_trek(values):
    cursor = get_db().execute("INSERT INTO treks(name,location,difficulty,duration,total_slots,staff_id,status,start_date,end_date,instructions) VALUES(?,?,?,?,?,?,?,?,?,?)", values)
    return cursor.lastrowid


def archive_trek(trek_id):
    get_db().execute("UPDATE treks SET archived=1,status=CASE WHEN status='Completed' THEN status ELSE 'Closed' END WHERE id=?", (trek_id,))
