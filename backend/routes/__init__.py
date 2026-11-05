from .admin import accounts, mailings, reports, treks
from .shared import auth, bookings, dashboard, notifications, profile
from .shared import treks as shared_treks
from .staff import treks as staff_treks
from .trekker import accounts as trekker_accounts
from .trekker import bookings as trekker_bookings
from .trekker import exports


def register_routes(app):
    modules = (
        accounts, mailings, reports, treks, auth, bookings, dashboard, notifications,
        profile, shared_treks, staff_treks, trekker_accounts, trekker_bookings, exports,
    )
    for module in modules:
        app.register_blueprint(module.blueprint, url_prefix="/api")
