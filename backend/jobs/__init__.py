from celery import Celery, Task
from celery.schedules import crontab

from . import exports, mailings, reminders, reports


def make_celery(app):
    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery = Celery(app.name, task_cls=FlaskTask)
    celery.config_from_object({
        "broker_url": app.config["BROKER_URL"],
        "broker_connection_retry_on_startup": True,
        "broker_transport_options": {"socket_connect_timeout": 1, "socket_timeout": 1, "max_retries": 0},
        "task_serializer": "json",
        "accept_content": ["json"],
        "task_ignore_result": True,
        "task_default_queue": app.config["TASK_QUEUE"],
        "timezone": app.config["JOB_TIMEZONE"],
        "task_always_eager": app.config.get("TASK_ALWAYS_EAGER", False),
        "task_eager_propagates": True,
        "beat_schedule": {
            "daily-reminders": {"task": "trekly.daily_reminders", "schedule": crontab(hour=app.config["REMINDER_HOUR"], minute=app.config["REMINDER_MINUTE"])},
            "monthly-report": {"task": "trekly.monthly_report", "schedule": crontab(day_of_month=1, hour=9, minute=0)},
        },
    })
    celery.set_default()
    return celery
