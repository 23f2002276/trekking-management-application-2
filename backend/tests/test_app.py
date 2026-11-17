import csv
import io
import os
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

from backend import create_app
from backend.db import get_db
from backend.services.admin.reports import monthly_report
from backend.services.shared.cache import cache_prefix, redis_client
from backend.tests.mailing_cases import MailingCases


class ApplicationTests(MailingCases, unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "INSTANCE_PATH": self.root,
            "DATABASE": str(self.root / "test.sqlite3"),
            "ADMIN_EMAIL": "admin@example.com",
            "ADMIN_PASSWORD": "AdminPassword123",
            "CACHE_URL": "redis://127.0.0.1:1/1",
            "BROKER_URL": "memory://",
            "TASK_ALWAYS_EAGER": True,
            "EXPORT_DIR": str(self.root / "exports"),
        })
        self.messages = []
        self.smtp_patch = patch("backend.services.shared.mail.smtplib.SMTP")
        self.smtp = self.smtp_patch.start()
        self.addCleanup(self.smtp_patch.stop)
        self.smtp.return_value.__enter__.return_value.send_message.side_effect = self.messages.append
        self.admin = self.app.test_client()
        self.login(self.admin, "admin@example.com", "AdminPassword123")
        self.staff = self.request(self.admin, "POST", "/api/people", {"name": "Staff", "email": "staff@example.com", "contact": "9876543210", "password": "StaffPassword123"}).json["user"]
        self.staff_client = self.app.test_client()
        self.login(self.staff_client, "staff@example.com", "StaffPassword123")
        self.user_client = self.user("user@example.com")

    def tearDown(self):
        self.temporary.cleanup()

    def request(self, client, method, path, data=None):
        csrf = client.get("/api/auth/session").json["csrf"]
        return client.open(path, method=method, json=data, headers={"X-CSRF-Token": csrf})

    def login(self, client, email, password="UserPassword123"):
        response = self.request(client, "POST", "/api/auth/login", {"email": email, "password": password})
        self.assertEqual(response.status_code, 200, response.json)
        return response.json["user"]

    def user(self, email):
        client = self.app.test_client()
        response = self.request(client, "POST", "/api/auth/register", {"name": "Trekker", "email": email, "contact": "9876543210", "password": "UserPassword123", "role": "admin"})
        self.assertEqual(response.status_code, 201, response.json)
        self.assertEqual(self.login(client, email)["role"], "user")
        return client

    def trek(self, **overrides):
        start = date.today() + timedelta(days=2)
        data = {"name": "Mountain Trail", "location": "Himachal", "difficulty": "Moderate", "total_slots": 2, "staff_id": self.staff["id"], "status": "Open", "start_date": start.isoformat(), "end_date": (start + timedelta(days=3)).isoformat(), "instructions": "Meet at the trailhead at 7 AM."}
        data.update(overrides)
        response = self.request(self.admin, "POST", "/api/treks", data)
        self.assertEqual(response.status_code, 201, response.json)
        return response.json["trek"]

    def book(self, client, trek):
        return self.request(client, "POST", "/api/bookings", {"trek_id": trek["id"]})

    def test_authentication_csrf_and_single_admin(self):
        anonymous = self.app.test_client()
        self.assertEqual(anonymous.get("/api/treks").status_code, 401)
        self.assertEqual(anonymous.post("/api/auth/login", json={}).status_code, 403)
        response = self.request(anonymous, "POST", "/api/auth/login", {"email": "admin@example.com", "password": "wrong"})
        self.assertEqual(response.status_code, 401)
        with self.app.app_context():
            db = get_db()
            self.assertEqual(db.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0], 1)
            self.assertNotIn("UserPassword123", db.execute("SELECT password_hash FROM users WHERE role='user'").fetchone()[0])
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO users(name,email,password_hash,role) VALUES('Other','other@example.com','hash','admin')")
        self.request(self.admin, "POST", "/api/auth/logout")
        self.assertEqual(self.admin.get("/api/dashboard").status_code, 401)

    def test_registration_validation_and_email_uniqueness(self):
        for email, password, contact in [("bad", "12345678", "9876543210"), ("valid@example.com", "short", "9876543210"), ("valid@example.com", "12345678", "bad")]:
            response = self.request(self.admin, "POST", "/api/auth/register", {"name": "Test", "email": email, "password": password, "contact": contact})
            self.assertEqual(response.status_code, 400)
        response = self.request(self.admin, "POST", "/api/auth/register", {"name": "Duplicate", "email": "USER@EXAMPLE.COM", "password": "Password123", "contact": "9876543210"})
        self.assertEqual(response.status_code, 409)

    def test_account_status_revokes_existing_sessions(self):
        user_id = self.user_client.get("/api/auth/session").json["user"]["id"]
        for status in ("Blacklisted", "Inactive"):
            self.assertEqual(self.request(self.admin, "PATCH", f"/api/people/{user_id}", {"status": status}).status_code, 200)
            self.assertIsNone(self.user_client.get("/api/auth/session").json["user"])
            response = self.request(self.user_client, "POST", "/api/auth/login", {"email": "user@example.com", "password": "UserPassword123"})
            self.assertEqual(response.status_code, 403)
            self.request(self.admin, "PATCH", f"/api/people/{user_id}", {"status": "Active"})
            self.login(self.user_client, "user@example.com")

    def test_only_admin_can_manage_people_and_create_treks(self):
        for client in (self.staff_client, self.user_client):
            self.assertEqual(client.get("/api/people").status_code, 403)
            self.assertEqual(self.request(client, "POST", "/api/people", {}).status_code, 403)
            self.assertEqual(self.request(client, "POST", "/api/treks", {}).status_code, 403)
        self.assertEqual(self.request(self.admin, "PATCH", "/api/people/1", {"status": "Blacklisted"}).status_code, 404)

    def test_trek_crud_filtering_and_staff_assignment(self):
        trek = self.trek()
        self.trek(name="Pending trek", status="Pending")
        self.trek(name="Approved trek", status="Approved", difficulty="Easy")
        self.assertEqual(len(self.user_client.get("/api/treks").json["treks"]), 2)
        self.assertEqual(len(self.user_client.get("/api/treks?difficulty=Moderate&search=mountain&location=Himachal&duration=4").json["treks"]), 1)
        self.assertEqual(self.user_client.get("/api/treks?duration=1").json["treks"], [])
        self.assertEqual(self.user_client.get("/api/treks?duration=bad").status_code, 400)
        response = self.request(self.admin, "PATCH", f"/api/treks/{trek['id']}", {"name": "Changed"})
        self.assertEqual(response.json["trek"]["name"], "Changed")
        self.assertEqual(response.json["trek"]["duration"], 4)
        self.assertEqual(self.staff_client.get("/api/treks").json["treks"][0]["staff_id"], self.staff["id"])

    def test_trek_validation(self):
        trek = self.trek()
        for data in ({"end_date": "2000-01-01"}, {"total_slots": -1}, {"total_slots": 1.5}, {"status": "Invalid"}, {"staff_id": 9999}, {"staff_id": None}, {"start_date": "bad"}):
            self.assertEqual(self.request(self.admin, "PATCH", f"/api/treks/{trek['id']}", data).status_code, 400)
        self.book(self.user_client, trek)
        self.assertEqual(self.request(self.admin, "PATCH", f"/api/treks/{trek['id']}", {"total_slots": 0}).status_code, 400)
        self.book(self.user("capacity@example.com"), trek)
        self.assertEqual(self.request(self.staff_client, "PATCH", f"/api/treks/{trek['id']}", {"total_slots": 1}).status_code, 400)

    def test_staff_can_only_manage_assigned_treks(self):
        other = self.request(self.admin, "POST", "/api/people", {"name": "Other Staff", "email": "otherstaff@example.com", "contact": "9876543210", "password": "StaffPassword123"}).json["user"]
        trek = self.trek(staff_id=other["id"])
        path = f"/api/treks/{trek['id']}"
        self.assertEqual(self.staff_client.get(path + "/participants").status_code, 403)
        self.assertEqual(self.request(self.staff_client, "PATCH", path, {"status": "Closed"}).status_code, 403)
        self.assertEqual(self.staff_client.get("/api/treks").json["treks"], [])
        self.request(self.admin, "PATCH", path, {"staff_id": self.staff["id"]})
        self.assertEqual(self.request(self.staff_client, "PATCH", path, {"name": "Forbidden"}).status_code, 403)
        self.assertEqual(self.request(self.staff_client, "PATCH", path, {"status": "Closed", "total_slots": 3}).status_code, 200)
        self.assertEqual(self.staff_client.get(path + "/participants").status_code, 200)
        self.assertEqual(self.user_client.get(path + "/participants").status_code, 403)

    def test_bookings_prevent_duplicates_and_overbooking(self):
        trek = self.trek(total_slots=1)
        self.assertEqual(self.book(self.user_client, trek).status_code, 201)
        self.assertEqual(self.book(self.user_client, trek).status_code, 409)
        other = self.user("other@example.com")
        self.assertEqual(self.book(other, trek).status_code, 409)
        self.assertEqual(self.user_client.get("/api/treks").json["treks"][0]["slots"], 0)
        self.assertEqual(self.admin.get("/api/dashboard").json["counts"]["bookings"], 1)
        self.assertEqual(self.staff_client.get("/api/dashboard").json["counts"]["participants"], 1)

    def test_simultaneous_bookings_cannot_overbook(self):
        trek = self.trek(total_slots=1)
        clients = [self.user_client, self.user("racer@example.com")]
        tokens = [client.get("/api/auth/session").json["csrf"] for client in clients]
        def attempt(index):
            return clients[index].post("/api/bookings", json={"trek_id": trek["id"]}, headers={"X-CSRF-Token": tokens[index]}).status_code
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(attempt, range(2)))
        self.assertEqual(sorted(results), [201, 409])
        self.assertEqual(len(self.admin.get("/api/bookings").json["bookings"]), 1)

    def test_only_open_upcoming_treks_accept_bookings(self):
        for status in ("Pending", "Approved", "Closed"):
            self.assertEqual(self.book(self.user_client, self.trek(status=status)).status_code, 409)
        trek = self.trek()
        self.request(self.staff_client, "PATCH", f"/api/treks/{trek['id']}", {"status": "Started"})
        self.assertEqual(self.book(self.user_client, trek).status_code, 409)
        active_trek = self.trek()
        self.request(self.admin, "PATCH", f"/api/people/{self.staff['id']}", {"status": "Inactive"})
        self.assertEqual(self.book(self.user_client, active_trek).status_code, 409)
        other = self.trek(status="Closed", staff_id=None)
        self.assertEqual(self.book(self.user_client, other).status_code, 409)

    def test_cancellation_restores_places_and_preserves_history(self):
        trek = self.trek(total_slots=1)
        booking = self.book(self.user_client, trek).json["booking"]
        other = self.user("other@example.com")
        self.assertEqual(other.get("/api/bookings").json["bookings"], [])
        self.assertEqual(self.request(other, "PATCH", f"/api/bookings/{booking['id']}/cancel").status_code, 403)
        self.assertEqual(self.request(self.user_client, "PATCH", f"/api/bookings/{booking['id']}/cancel").status_code, 200)
        self.assertEqual(self.user_client.get("/api/treks").json["treks"][0]["slots"], 1)
        self.assertEqual(self.book(self.user_client, trek).status_code, 201)
        self.assertEqual(len(self.user_client.get("/api/bookings").json["bookings"]), 2)

    def test_completion_updates_history_and_locks_trek(self):
        trek = self.trek()
        booking = self.book(self.user_client, trek).json["booking"]
        path = f"/api/treks/{trek['id']}"
        self.assertEqual(self.request(self.staff_client, "PATCH", path, {"status": "Started"}).status_code, 200)
        self.assertEqual(self.request(self.user_client, "PATCH", f"/api/bookings/{booking['id']}/cancel").status_code, 409)
        self.assertEqual(self.request(self.staff_client, "PATCH", path, {"status": "Open"}).status_code, 400)
        self.assertEqual(self.request(self.staff_client, "PATCH", path, {"status": "Completed"}).status_code, 200)
        self.assertEqual(self.user_client.get("/api/bookings").json["bookings"][0]["status"], "Completed")
        self.assertEqual(self.request(self.admin, "PATCH", path, {"status": "Open"}).status_code, 409)
        report = self.admin.get(f"/api/reports/monthly?month={date.today():%Y-%m}").json["report"]
        self.assertEqual((report["treks_conducted"], report["users_participated"]), (1, 1))

    def test_archive_cancels_active_bookings_and_retains_history(self):
        trek = self.trek()
        self.book(self.user_client, trek)
        self.assertEqual(self.request(self.admin, "DELETE", f"/api/treks/{trek['id']}").status_code, 200)
        self.assertEqual(self.user_client.get("/api/treks").json["treks"], [])
        self.assertEqual(self.user_client.get("/api/bookings").json["bookings"][0]["status"], "Cancelled")
        self.assertEqual(self.admin.get("/api/treks").json["treks"][0]["archived"], 1)
        self.assertEqual(self.book(self.user_client, trek).status_code, 409)

    def test_profile_changes_require_current_password(self):
        profile = {"name": "Updated Name", "email": "updated@example.com", "contact": "9876543210"}
        self.assertEqual(self.request(self.user_client, "PATCH", "/api/profile", profile).status_code, 400)
        profile["current_password"] = "wrong"
        self.assertEqual(self.request(self.user_client, "PATCH", "/api/profile", profile).status_code, 403)
        profile.update(current_password="UserPassword123", password="NewPassword123")
        self.assertEqual(self.request(self.user_client, "PATCH", "/api/profile", profile).status_code, 200)
        self.assertEqual(self.user_client.get("/api/auth/session").json["user"]["name"], "Updated Name")
        other = self.app.test_client()
        self.login(other, "updated@example.com", "NewPassword123")

    def test_password_change_revokes_other_sessions(self):
        other = self.app.test_client()
        self.login(other, "user@example.com")
        profile = {"name": "Trekker", "email": "user@example.com", "contact": "9876543210", "current_password": "UserPassword123", "password": "NewPassword123"}
        self.assertEqual(self.request(self.user_client, "PATCH", "/api/profile", profile).status_code, 200)
        self.assertIsNone(other.get("/api/auth/session").json["user"])
        self.assertIsNotNone(self.user_client.get("/api/auth/session").json["user"])

    def test_passwords_preserve_surrounding_spaces(self):
        profile = {"name": "Trekker", "email": "user@example.com", "contact": "9876543210", "current_password": "UserPassword123", "password": " SpacedPassword123 "}
        self.assertEqual(self.request(self.user_client, "PATCH", "/api/profile", profile).status_code, 200)
        profile.update(current_password=" SpacedPassword123 ", password="NewPassword123")
        self.assertEqual(self.request(self.user_client, "PATCH", "/api/profile", profile).status_code, 200)

    def test_control_characters_cannot_break_mail_headers(self):
        trek = self.trek()
        self.assertEqual(self.request(self.admin, "PATCH", f"/api/treks/{trek['id']}", {"name": "Trail\nInjected: header"}).status_code, 400)

    def test_csv_export_is_private_and_notifies_owner(self):
        trek = self.trek(name="=SUM(1,2)")
        self.book(self.user_client, trek)
        response = self.request(self.user_client, "POST", "/api/exports")
        self.assertEqual(response.status_code, 202, response.json)
        export_id = response.json["id"]
        self.assertEqual(self.user_client.get("/api/exports").json["exports"][0]["status"], "Ready")
        download = self.user_client.get(f"/api/exports/{export_id}/download")
        self.assertEqual(download.status_code, 200)
        rows = list(csv.reader(io.StringIO(download.data.decode("utf-8-sig"))))
        self.assertEqual(rows[1][2], "'=SUM(1,2)")
        download.close()
        other = self.user("other@example.com")
        self.assertEqual(other.get(f"/api/exports/{export_id}/download").status_code, 404)
        notifications = self.user_client.get("/api/notifications").json["notifications"]
        self.assertTrue(any("CSV is ready" in row["message"] for row in notifications))
        self.assertEqual(self.request(self.admin, "POST", "/api/exports").status_code, 403)

    def test_export_queue_failure_is_reported(self):
        with patch.object(self.app.extensions["celery"], "signature", side_effect=ConnectionError("Unavailable")), self.assertLogs(self.app.logger, level="ERROR"):
            self.assertEqual(self.request(self.user_client, "POST", "/api/exports").status_code, 503)
        self.assertEqual(self.user_client.get("/api/exports").json["exports"][0]["status"], "Failed")

    def test_scheduled_mailpit_messages_are_idempotent(self):
        trek = self.trek()
        self.book(self.user_client, trek)
        celery = self.app.extensions["celery"]
        self.assertEqual(celery.tasks["trekly.daily_reminders"].apply().get(), 1)
        self.assertEqual(celery.tasks["trekly.daily_reminders"].apply().get(), 0)
        celery.tasks["trekly.monthly_report"].apply().get()
        celery.tasks["trekly.monthly_report"].apply().get()
        self.assertEqual(len(self.messages), 2)
        self.assertEqual({message["To"] for message in self.messages}, {"user@example.com", "admin@example.com"})
        subjects = " ".join(str(message["Subject"]) for message in self.messages)
        self.assertIn("Daily reminder", subjects)
        self.assertIn("Monthly activity report", subjects)
        connection = self.smtp.return_value.__enter__.return_value
        connection.login.assert_not_called()
        connection.starttls.assert_not_called()

    def test_reports_are_private_and_escape_trek_names(self):
        self.book(self.user_client, self.trek(name="<script>alert(1)</script>"))
        self.assertEqual(self.user_client.get("/api/reports/monthly").status_code, 403)
        self.assertEqual(self.admin.get("/api/reports/monthly?month=invalid").status_code, 400)
        with self.app.app_context():
            report = monthly_report(date.today().year, date.today().month)
        self.assertIn("&lt;script&gt;", report["html"])
        self.assertNotIn("<script>", report["html"])

    def test_notifications_are_scoped_to_owner(self):
        self.book(self.user_client, self.trek())
        self.assertEqual(self.admin.get("/api/notifications").json["notifications"], [])
        self.assertTrue(self.user_client.get("/api/notifications").json["notifications"])
        self.request(self.user_client, "PATCH", "/api/notifications/read")
        self.assertTrue(all(row["is_read"] for row in self.user_client.get("/api/notifications").json["notifications"]))

    def test_redis_outage_does_not_break_booking(self):
        trek = self.trek()
        self.assertEqual(self.user_client.get("/api/treks").status_code, 200)
        self.assertEqual(self.book(self.user_client, trek).status_code, 201)

    @unittest.skipUnless(os.environ.get("TREKLY_TEST_REDIS_URL"), "Set TREKLY_TEST_REDIS_URL to test real caching")
    def test_real_redis_cache_expiry_and_invalidation(self):
        self.app.config["CACHE_URL"] = os.environ["TREKLY_TEST_REDIS_URL"]
        trek = self.trek()
        self.user_client.get("/api/treks")
        with self.app.app_context():
            cache = redis_client()
            prefix = cache_prefix()
            keys = list(cache.scan_iter(prefix + ":*"))
            self.assertTrue(any(0 < cache.ttl(key) <= 60 for key in keys))
        self.book(self.user_client, trek)
        self.assertEqual(self.user_client.get("/api/treks").json["treks"][0]["slots"], 1)
        self.request(self.admin, "DELETE", f"/api/treks/{trek['id']}")
        self.assertEqual(self.user_client.get("/api/treks").json["treks"], [])
        with self.app.app_context():
            keys = list(redis_client().scan_iter(cache_prefix() + ":*"))
            if keys:
                redis_client().delete(*keys)


if __name__ == "__main__":
    unittest.main()
