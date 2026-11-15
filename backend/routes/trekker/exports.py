from flask import Blueprint, g, jsonify, send_file

from backend.security import require_role
from backend.services.trekker import exports


blueprint = Blueprint("trekker_exports", __name__)


@blueprint.post("/exports")
@require_role("user")
def create_export():
    return jsonify(exports.request_export(g.user)), 202


@blueprint.get("/exports")
@require_role("user")
def list_exports():
    return jsonify(exports=exports.list_exports(g.user))


@blueprint.get("/exports/<export_id>/download")
@require_role("user")
def download_export(export_id):
    return send_file(exports.download_path(g.user, export_id), as_attachment=True, download_name="trekking-history.csv", mimetype="text/csv")
