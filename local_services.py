import shutil
import smtplib
import subprocess
from urllib.error import URLError
from urllib.request import urlopen


def mailpit_ready(host, smtp_port, ui_url):
    try:
        with smtplib.SMTP(host, smtp_port, timeout=1) as smtp:
            smtp.noop()
        with urlopen(ui_url.rstrip("/") + "/readyz", timeout=1) as response:
            return response.status == 200
    except (OSError, smtplib.SMTPException, URLError):
        return False


def ensure_mailpit(settings, stopped):
    host = settings["MAILPIT_HOST"]
    port = settings["MAILPIT_SMTP_PORT"]
    url = settings["MAILPIT_UI_URL"]
    if mailpit_ready(host, port, url):
        return False
    if not shutil.which("docker"):
        raise RuntimeError("Start Mailpit on ports 1025 and 8025, or install Docker with Compose.")
    subprocess.run(["docker", "compose", "up", "-d", "mailpit"], check=True)
    for attempt in range(30):
        if mailpit_ready(host, port, url):
            return True
        if stopped.wait(0.5):
            break
    subprocess.run(["docker", "compose", "stop", "mailpit"], check=False)
    raise RuntimeError("Mailpit did not become ready. Check its ports and docker compose logs mailpit.")
