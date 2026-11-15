from flask import Blueprint, g, jsonify

from backend.security import require_role
from backend.services.shared import notifications


blueprint = Blueprint("shared_notifications", __name__)


@blueprint.get("/notifications")
@require_role()
def list_notifications():
    return jsonify(notifications=notifications.list_notifications(g.user["id"]))


@blueprint.patch("/notifications/read")
@require_role()
def mark_read():
    notifications.mark_read(g.user["id"])
    return jsonify(message="Notifications marked as read.")
