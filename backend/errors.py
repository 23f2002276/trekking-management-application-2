import sqlite3

from flask import current_app, jsonify
from werkzeug.exceptions import HTTPException

from .db import get_db


class APIError(Exception):
    def __init__(self, message, status=400):
        self.message = message
        self.status = status


def api_error(error):
    get_db().rollback()
    return jsonify(error=error.message), error.status


def integrity_error(error):
    get_db().rollback()
    return jsonify(error="This record conflicts with existing data. Check the email or booking."), 409


def database_error(error):
    get_db().rollback()
    current_app.logger.exception("Database operation failed")
    return jsonify(error="The database is busy. Please retry."), 503


def http_error(error):
    return jsonify(error=error.description), error.code


def register_error_handlers(app):
    app.register_error_handler(APIError, api_error)
    app.register_error_handler(sqlite3.IntegrityError, integrity_error)
    app.register_error_handler(sqlite3.OperationalError, database_error)
    app.register_error_handler(HTTPException, http_error)
