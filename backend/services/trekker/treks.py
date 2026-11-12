from backend.services.shared.cache import public_treks
from backend.services.shared.treks import filter_treks


def list_treks(filters):
    return filter_treks(public_treks(), filters, upcoming=True)
