from datetime import date, timedelta
from unittest.mock import patch

from backend.db import get_db


class MailingCases:
    def test_only_admin_can_trigger_or_view_email_jobs(self):
        for client in (self.user_client, self.staff_client):
            self.assertEqual(client.get("/api/mailings").status_code, 403)
            self.assertEqual(self.request(client, "POST", "/api/mailings", {"kind": "monthly"}).status_code, 403)

    def test_monthly_button_sends_only_to_admin(self):
        trek = self.trek()
        self.book(self.user_client, trek)
        self.request(self.staff_client, "PATCH", f"/api/treks/{trek['id']}", {"status": "Completed"})
        response = self.request(self.admin, "POST", "/api/mailings", {"kind": "monthly", "month": date.today().strftime("%Y-%m")})
        self.assertEqual(response.status_code, 202, response.json)
        self.assertEqual(response.json["batch"]["status"], "Completed")
        self.assertEqual(len(self.messages), 1)
        message = self.messages[0]
        self.assertEqual(message["To"], "admin@example.com")
        self.assertIn("Monthly activity report", message["Subject"])
        html = message.get_body(preferencelist=("html",)).get_content()
        self.assertIn("Treks conducted: 1", html)
        self.assertIn("Users participated: 1", html)
        self.assertIn(trek["name"], html)
        batches = self.admin.get("/api/mailings").json
        self.assertEqual(batches["batches"][0]["sent_count"], 1)
        self.assertEqual(batches["batches"][0]["source"], "Manual")
        self.assertEqual(batches["mailpit_url"], "http://localhost:8025")

    def test_daily_button_targets_only_upcoming_active_trekkers(self):
        trek = self.trek()
        self.book(self.user_client, trek)
        other = self.user("far@example.com")
        start = date.today() + timedelta(days=20)
        far = self.trek(name="Far trail", start_date=start.isoformat(), end_date=start.isoformat())
        self.book(other, far)
        response = self.request(self.admin, "POST", "/api/mailings", {"kind": "daily"})
        self.assertEqual(response.status_code, 202, response.json)
        self.assertEqual(len(self.messages), 1)
        message = self.messages[0]
        self.assertEqual(message["To"], "user@example.com")
        html = message.get_body(preferencelist=("html",)).get_content()
        self.assertIn(trek["start_date"], html)
        self.assertIn("Meet at the trailhead at 7 AM.", html)
        self.assertNotIn("Far trail", html)

    def test_daily_mail_excludes_cancelled_and_blacklisted_accounts(self):
        trek = self.trek()
        booking = self.book(self.user_client, trek).json["booking"]
        self.request(self.user_client, "PATCH", f"/api/bookings/{booking['id']}/cancel")
        self.request(self.admin, "POST", "/api/mailings", {"kind": "daily"})
        self.assertEqual(self.messages, [])
        self.book(self.user_client, trek)
        user_id = self.user_client.get("/api/auth/session").json["user"]["id"]
        self.request(self.admin, "PATCH", f"/api/people/{user_id}", {"status": "Blacklisted"})
        self.request(self.admin, "POST", "/api/mailings", {"kind": "daily"})
        self.assertEqual(self.messages, [])

    def test_invalid_month_and_future_month_are_rejected(self):
        for data in ({"kind": "other"}, {"kind": "monthly", "month": "invalid"}, {"kind": "monthly", "month": "9999-01"}, {"kind": "monthly", "month": None}):
            self.assertEqual(self.request(self.admin, "POST", "/api/mailings", data).status_code, 400)
        self.assertEqual(self.admin.get("/api/mailings").json["batches"], [])

    def test_pending_email_batch_prevents_double_submission(self):
        with patch.object(self.app.extensions["celery"], "signature"):
            self.assertEqual(self.request(self.admin, "POST", "/api/mailings", {"kind": "daily"}).status_code, 202)
            self.assertEqual(self.request(self.admin, "POST", "/api/mailings", {"kind": "daily"}).status_code, 409)

    def test_mailpit_failure_is_visible_without_fallback(self):
        self.book(self.user_client, self.trek())
        smtp = self.smtp.return_value.__enter__.return_value
        smtp.send_message.side_effect = ConnectionRefusedError("Mailpit stopped")
        response = self.request(self.admin, "POST", "/api/mailings", {"kind": "daily"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("Mailpit", response.json["error"])
        batch = self.admin.get("/api/mailings").json["batches"][0]
        self.assertEqual(batch["status"], "Failed")
        self.assertEqual(batch["sent_count"], 0)
        with self.app.app_context():
            self.assertEqual(get_db().execute("SELECT COUNT(*) FROM deliveries").fetchone()[0], 0)

    def test_mail_queue_failure_is_visible(self):
        with patch.object(self.app.extensions["celery"], "signature", side_effect=ConnectionError("Redis stopped")):
            response = self.request(self.admin, "POST", "/api/mailings", {"kind": "monthly"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("background service", response.json["error"])
        self.assertEqual(self.admin.get("/api/mailings").json["batches"][0]["status"], "Failed")

    def test_retry_of_partially_delivered_batch_does_not_duplicate_messages(self):
        trek = self.trek()
        self.book(self.user_client, trek)
        other = self.user("second@example.com")
        self.book(other, trek)
        def partial_send(message):
            if self.messages:
                raise ConnectionRefusedError("Mailpit interrupted")
            self.messages.append(message)
        smtp = self.smtp.return_value.__enter__.return_value
        smtp.send_message.side_effect = partial_send
        self.assertEqual(self.request(self.admin, "POST", "/api/mailings", {"kind": "daily"}).status_code, 503)
        batch = self.admin.get("/api/mailings").json["batches"][0]
        self.assertEqual(batch["sent_count"], 1)
        smtp.send_message.side_effect = self.messages.append
        self.app.extensions["celery"].tasks["trekly.email_batch"].apply(args=[batch["id"]]).get()
        self.assertEqual(len(self.messages), 2)
        self.assertEqual(self.admin.get("/api/mailings").json["batches"][0]["status"], "Completed")

    def test_schedule_uses_configured_daily_time_and_first_of_month(self):
        schedule = self.app.extensions["celery"].conf.beat_schedule
        self.assertEqual(schedule["daily-reminders"]["schedule"].hour, {8})
        self.assertEqual(schedule["daily-reminders"]["schedule"].minute, {0})
        self.assertEqual(schedule["monthly-report"]["schedule"].day_of_month, {1})
