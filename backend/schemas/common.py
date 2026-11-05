from flask import request

from backend.errors import APIError


def payload():
    result = request.get_json(silent=True)
    if not isinstance(result, dict):
        raise APIError("A JSON object is required.")
    return result


def text_field(data, key, maximum=200, required=True):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value.strip()) > maximum:
        raise APIError(f"Invalid {key.replace('_', ' ')}.")
    value = value.strip()
    if any(ord(character) < 32 and (key != "instructions" or character not in "\n\t") or ord(character) == 127 for character in value):
        raise APIError(f"Invalid {key.replace('_', ' ')}.")
    if required and not value:
        raise APIError(f"{key.replace('_', ' ').capitalize()} is required.")
    return value


def integer(value, label, minimum=1, maximum=10000):
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise APIError(f"{label} must be a whole number.")
    try:
        result = int(value)
    except (ValueError, TypeError):
        raise APIError(f"Invalid {label}.") from None
    if not minimum <= result <= maximum:
        raise APIError(f"{label} must be between {minimum} and {maximum}.")
    return result
