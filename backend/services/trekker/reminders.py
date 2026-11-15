from datetime import date, timedelta
from html import escape

from flask import current_app

from backend.models.shared.bookings import upcoming_bookings


def reminder_messages(period):
    start = date.fromisoformat(period)
    until = start + timedelta(days=current_app.config["REMINDER_DAYS"])
    for row in upcoming_bookings(start.isoformat(), until.isoformat()):
        body = f"<h1>Daily trek reminder</h1><p>Hello {escape(row['user_name'])},</p><p>Your trek <strong>{escape(row['trek_name'])}</strong> starts on {row['start_date']} in {escape(row['location'])}.</p><h2>Instructions</h2><p style='white-space:pre-line'>{escape(row['instructions']) or 'Your guide will provide meeting details.'}</p>"
        yield {
            "recipient_id": row["user_id"], "email": row["email"], "subject": f"Daily reminder: {row['trek_name']}",
            "body": body, "key": f"booking:{row['id']}",
            "notification": f"Reminder: {row['trek_name']} starts on {row['start_date']}. {row['instructions']}",
        }
