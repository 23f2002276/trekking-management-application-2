import os
import re
import shutil
import signal
import socket
import subprocess
import sys
from pathlib import Path
from threading import Event

from redis import Redis
from redis.exceptions import RedisError

from local_services import ensure_mailpit


ROOT = Path(__file__).resolve().parent


def load_environment():
    path = ROOT / "backend" / ".env"
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        key, separator, value = line.partition("=")
        key = key.strip()
        if separator and re.fullmatch(r"[A-Z][A-Z0-9_]*", key):
            os.environ.setdefault(key, value.strip().strip("\"'"))


def available_port(setting, preferred):
    candidates = [int(os.environ[setting])] if os.environ.get(setting) else range(preferred, preferred + 20)
    for port in candidates:
        try:
            with socket.socket() as connection:
                connection.bind(("127.0.0.1", port))
            return port
        except OSError:
            continue
    raise RuntimeError(f"No free port for {setting}. Set {setting} to an available port.")


def main():
    os.chdir(ROOT)
    load_environment()
    stopped = Event()
    processes = []
    redis_started = False
    mailpit_started = False
    signal.signal(signal.SIGINT, lambda *_: stopped.set())
    signal.signal(signal.SIGTERM, lambda *_: stopped.set())
    redis = Redis.from_url(os.environ.get("BROKER_URL", "redis://127.0.0.1:6379/0"), socket_connect_timeout=1, socket_timeout=1)
    try:
        api_port = available_port("API_PORT", 5000)
        frontend_port = available_port("FRONTEND_PORT", 5173)
        os.environ["API_PORT"] = str(api_port)
        frontend = ["bun", "run", "dev", "--host", "127.0.0.1", "--port", str(frontend_port), "--strictPort"] if shutil.which("bun") else ["npm", "run", "dev", "--", "--host", "127.0.0.1", "--port", str(frontend_port), "--strictPort"]
        try:
            redis.ping()
        except RedisError:
            if not shutil.which("docker"):
                raise RuntimeError("Start Redis on port 6379, or install Docker with Compose.") from None
            subprocess.run(["docker", "compose", "up", "-d", "redis"], check=True)
            redis_started = True
            for attempt in range(30):
                try:
                    redis.ping()
                    break
                except RedisError:
                    if stopped.wait(0.5):
                        return 0
            else:
                raise RuntimeError("Redis did not become ready. Check BROKER_URL and docker compose logs redis.")
        if not (ROOT / "frontend" / "node_modules").is_dir():
            raise RuntimeError("Install frontend dependencies with: cd frontend && bun install")
        from backend import create_app
        app = create_app()
        mailpit_started = ensure_mailpit(app.config, stopped)
        password_path = app.config["ADMIN_PASSWORD_FILE"]
        print(f"Trekly: http://localhost:{frontend_port}", flush=True)
        print(f"Mailpit inbox: {app.config['MAILPIT_UI_URL']}", flush=True)
        print(f"Admin email: {app.config['ADMIN_EMAIL']}", flush=True)
        if not os.environ.get("ADMIN_PASSWORD"):
            print(f"Initial admin password file: {password_path}", flush=True)
        commands = [
            ([sys.executable, "-m", "flask", "--app", "backend:create_app", "run", "--host", "127.0.0.1", "--port", str(api_port)], ROOT),
            ([sys.executable, "-m", "celery", "-A", "backend.worker:celery", "worker", "--pool=solo", "--loglevel=INFO"], ROOT),
            ([sys.executable, "-m", "celery", "-A", "backend.worker:celery", "beat", "--loglevel=INFO", "--schedule", str(Path(app.config["DATABASE"]).parent / "celerybeat-schedule")], ROOT),
            (frontend, ROOT / "frontend"),
        ]
        for command, directory in commands:
            processes.append(subprocess.Popen(command, cwd=directory, start_new_session=True))
        while not stopped.wait(0.5):
            for process in processes:
                if process.poll() is not None:
                    raise RuntimeError(f"A service exited with code {process.returncode}. Check its output above.")
        return 0
    except (RuntimeError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        return 1
    finally:
        for process in processes:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        redis.close()
        if redis_started:
            subprocess.run(["docker", "compose", "stop", "redis"], cwd=ROOT, check=False)
        if mailpit_started:
            subprocess.run(["docker", "compose", "stop", "mailpit"], cwd=ROOT, check=False)


if __name__ == "__main__":
    sys.exit(main())
