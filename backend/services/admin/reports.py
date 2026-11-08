from datetime import date
from html import escape

from backend.errors import APIError
from backend.models.admin import reports


def dashboard():
    return reports.dashboard_counts()


def report_for_month(month):
    try:
        selected = date.fromisoformat(month + "-01")
    except ValueError:
        raise APIError("Choose a valid month.") from None
    return monthly_report(selected.year, selected.month)


def monthly_report(year, month):
    start = f"{year:04d}-{month:02d}-01"
    end = f"{year + (month == 12):04d}-{month % 12 + 1:02d}-01"
    conducted, participants, popular = reports.monthly_activity(start, end)
    rows = "".join(f"<tr><td>{escape(row['name'])}</td><td>{row['bookings']}</td></tr>" for row in popular)
    body = f"<h1>Trekking activity for {year:04d}-{month:02d}</h1><p>Treks conducted: {conducted}</p><p>Users participated: {participants}</p><h2>Popular treks by bookings made this month</h2><table><tr><th>Trek</th><th>Bookings</th></tr>{rows}</table>"
    return {"month": f"{year:04d}-{month:02d}", "treks_conducted": conducted, "users_participated": participants, "popular_treks": popular, "html": body}

