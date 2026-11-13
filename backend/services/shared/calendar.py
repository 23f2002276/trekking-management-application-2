from datetime import datetime
from zoneinfo import ZoneInfo

from flask import current_app


def today():
    return datetime.now(ZoneInfo(current_app.config["JOB_TIMEZONE"])).date()
