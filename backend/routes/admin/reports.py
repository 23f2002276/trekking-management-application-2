from datetime import date

from flask import Blueprint, jsonify, request

from backend.security import require_role
from backend.services.admin.reports import report_for_month


blueprint = Blueprint("admin_reports", __name__)


@blueprint.get("/reports/monthly")
@require_role("admin")
def monthly_report():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    return jsonify(report=report_for_month(month))
