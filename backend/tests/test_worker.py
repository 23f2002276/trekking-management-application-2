import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4
from urllib.request import urlopen

from backend import create_app


@unittest.skipUnless(all(os.environ.get(key) for key in ("TREKLY_TEST_REDIS_URL", "TREKLY_TEST_MAILPIT_SMTP_PORT", "TREKLY_TEST_MAILPIT_UI_URL")), "Set Redis and Mailpit integration test settings")
class WorkerTests(unittest.TestCase):
    def test_real_worker_exports_and_delivers_scheduled_mail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            token = uuid4().hex
            queue = "test-" + token
            admin_email = f"admin-{token}@example.com"
            trekker_email = f"trekker-{token}@example.com"
            staff_email = f"staff-{token}@example.com"
            environment = {
                **os.environ,
                "INSTANCE_PATH": str(root),
                "DATABASE": str(root / "worker.sqlite3"),
                "EXPORT_DIR": str(root / "exports"),
                "ADMIN_EMAIL": admin_email,
                "ADMIN_PASSWORD": "AdminPassword123",
                "BROKER_URL": os.environ["TREKLY_TEST_REDIS_URL"],
                "CACHE_URL": os.environ["TREKLY_TEST_REDIS_URL"],
                "TASK_QUEUE": queue,
                "MAILPIT_HOST": "127.0.0.1",
                "MAILPIT_SMTP_PORT": os.environ["TREKLY_TEST_MAILPIT_SMTP_PORT"],
                "MAILPIT_UI_URL": os.environ["TREKLY_TEST_MAILPIT_UI_URL"],
            }
            app = create_app({"TESTING": True, "INSTANCE_PATH": root, "DATABASE": environment["DATABASE"], "EXPORT_DIR": environment["EXPORT_DIR"], "ADMIN_EMAIL": environment["ADMIN_EMAIL"], "ADMIN_PASSWORD": environment["ADMIN_PASSWORD"], "BROKER_URL": environment["BROKER_URL"], "CACHE_URL": environment["CACHE_URL"], "TASK_QUEUE": queue, "MAILPIT_HOST": "127.0.0.1", "MAILPIT_SMTP_PORT": int(environment["MAILPIT_SMTP_PORT"]), "MAILPIT_UI_URL": environment["MAILPIT_UI_URL"]})
            with (root / "worker.log").open("w+") as output:
                worker = subprocess.Popen([sys.executable, "-m", "celery", "-A", "backend.worker:celery", "worker", "--pool=solo", "--loglevel=WARNING", "--queues", queue, "--hostname", queue + "@%h"], env=environment, stdout=output, stderr=subprocess.STDOUT)
                try:
                    client = app.test_client()
                    def request(method, path, body=None):
                        token = client.get("/api/auth/session").json["csrf"]
                        result = client.open(path, method=method, json=body, headers={"X-CSRF-Token": token})
                        self.assertLess(result.status_code, 300, result.json)
                        return result.json
                    request("POST", "/api/auth/login", {"email": admin_email, "password": "AdminPassword123"})
                    staff = request("POST", "/api/people", {"name": "Staff", "email": staff_email, "contact": "9876543210", "password": "StaffPassword123"})["user"]
                    start = date.today() + timedelta(days=1)
                    trek = request("POST", "/api/treks", {"name": "Worker Trail", "location": "Nepal", "difficulty": "Easy", "total_slots": 2, "staff_id": staff["id"], "status": "Open", "start_date": start.isoformat(), "end_date": start.isoformat()})["trek"]
                    request("POST", "/api/auth/logout")
                    request("POST", "/api/auth/register", {"name": "Trekker", "email": trekker_email, "contact": "9876543210", "password": "UserPassword123"})
                    request("POST", "/api/auth/login", {"email": trekker_email, "password": "UserPassword123"})
                    request("POST", "/api/bookings", {"trek_id": trek["id"]})
                    export = request("POST", "/api/exports")
                    request("POST", "/api/auth/logout")
                    request("POST", "/api/auth/login", {"email": admin_email, "password": "AdminPassword123"})
                    request("POST", "/api/mailings", {"kind": "daily"})
                    request("POST", "/api/mailings", {"kind": "monthly"})
                    celery = app.extensions["celery"]
                    celery.send_task("trekly.daily_reminders", queue=queue)
                    celery.send_task("trekly.monthly_report", queue=queue)
                    deadline = time.monotonic() + 25
                    while time.monotonic() < deadline:
                        batches = client.get("/api/mailings").json["batches"]
                        with urlopen(environment["MAILPIT_UI_URL"] + "/api/v1/messages?limit=100", timeout=2) as response:
                            messages = json.load(response)["messages"]
                        mails = [message for message in messages if any(token in recipient["Address"] for recipient in message["To"])]
                        if len(mails) == 4 and len(batches) == 4 and all(batch["status"] == "Completed" for batch in batches):
                            break
                        if worker.poll() is not None:
                            break
                        time.sleep(0.1)
                    output.flush()
                    output.seek(0)
                    log = output.read()
                    self.assertEqual(len(mails), 4, log)
                    recipients = [recipient["Address"] for message in mails for recipient in message["To"]]
                    self.assertEqual(recipients.count(admin_email), 2)
                    self.assertEqual(recipients.count(trekker_email), 2)
                    self.assertNotIn(staff_email, recipients)
                    for message in mails:
                        with urlopen(environment["MAILPIT_UI_URL"] + f"/api/v1/message/{message['ID']}", timeout=2) as response:
                            delivered = json.load(response)
                        if message["Subject"].startswith("Daily"):
                            self.assertIn("Worker Trail", delivered["HTML"])
                            self.assertIn(start.isoformat(), delivered["HTML"])
                        else:
                            self.assertIn("Treks conducted", delivered["HTML"])
                            self.assertIn("Users participated", delivered["HTML"])
                            self.assertIn("Popular treks", delivered["HTML"])
                    request("POST", "/api/auth/logout")
                    request("POST", "/api/auth/login", {"email": trekker_email, "password": "UserPassword123"})
                    self.assertEqual(client.get("/api/exports").json["exports"][0]["status"], "Ready")
                    download = client.get(f"/api/exports/{export['id']}/download")
                    self.assertEqual(download.status_code, 200)
                    self.assertIn(b"Worker Trail", download.data)
                    download.close()
                finally:
                    worker.terminate()
                    try:
                        worker.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        worker.kill()
                        worker.wait()
                    celery = app.extensions["celery"]
                    with celery.connection_for_write() as connection:
                        connection.default_channel.queue_delete(queue)
                    celery.close()
