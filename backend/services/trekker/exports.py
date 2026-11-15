import csv
import os
from pathlib import Path
from uuid import uuid4

from flask import current_app

from backend.db import transaction
from backend.errors import APIError
from backend.models.trekker import bookings, exports
from backend.services.shared.notifications import notify


def request_export(actor):
    if exports.recent_pending_export(actor["id"]):
        raise APIError("An export is already being prepared.", 409)
    export_id = uuid4().hex
    with transaction():
        exports.create_export(export_id, actor["id"])
    try:
        current_app.extensions["celery"].signature("trekly.export_history", args=[export_id]).apply_async(task_id=export_id, retry=False)
    except Exception:
        with transaction():
            exports.update_status(export_id, "Failed", "Background service unavailable. Please retry.")
        current_app.logger.exception("Export could not be queued")
        raise APIError("The background service is unavailable. Start Redis and the Celery worker, then retry.", 503) from None
    return {"id": export_id, "status": "Pending"}


def list_exports(actor):
    with transaction():
        exports.expire_pending_exports(actor["id"])
    return [dict(row) for row in exports.list_exports(actor["id"])]


def download_path(actor, export_id):
    row = exports.get_export(export_id, actor["id"])
    if not row:
        raise APIError("Export not found.", 404)
    path = Path(current_app.config["EXPORT_DIR"]) / f"{row['id']}.csv"
    if row["status"] != "Ready" or not path.is_file():
        raise APIError("This export is not ready. Please request a new export if the file is missing.", 409)
    return path


def csv_cell(value):
    value = str(value)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def generate_export(export_id):
    export = exports.get_export(export_id)
    if not export or export["status"] != "Pending":
        return
    folder = Path(current_app.config["EXPORT_DIR"])
    temporary = folder / f"{export_id}.tmp"
    try:
        folder.mkdir(parents=True, exist_ok=True)
        rows = bookings.list_user_bookings(export["user_id"])
        with temporary.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["User ID", "Booking ID", "Trek Name", "Location", "Booking Status", "Booking Date", "Start Date", "End Date"])
            for row in rows:
                writer.writerow([csv_cell(row[key]) for key in ("user_id", "id", "trek_name", "location", "status", "created_at", "start_date", "end_date")])
        os.replace(temporary, folder / f"{export_id}.csv")
        with transaction():
            exports.update_status(export_id, "Ready")
            notify(export["user_id"], "Your booking history CSV is ready. Download it from trekking history.")
    except Exception:
        temporary.unlink(missing_ok=True)
        with transaction():
            exports.update_status(export_id, "Failed", "The export failed. Please retry.")
            notify(export["user_id"], "Your booking history export failed. Please retry from trekking history.")
        raise
