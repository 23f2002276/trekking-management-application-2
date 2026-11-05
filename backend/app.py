from flask import Flask

from .config import configure_app
from .db import init_db
from .errors import register_error_handlers
from .jobs import make_celery
from .routes import register_routes
from .security import register_security


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    configure_app(app, test_config)
    init_db(app)
    register_error_handlers(app)
    register_security(app)
    app.extensions["celery"] = make_celery(app)
    register_routes(app)
    return app
