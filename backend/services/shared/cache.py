import hashlib
import json

from flask import current_app
from redis import Redis
from redis.exceptions import RedisError

from backend.models.shared.treks import list_public_treks
from backend.schemas.treks import trek_dict


def redis_client():
    return Redis.from_url(current_app.config["CACHE_URL"], socket_connect_timeout=0.3, socket_timeout=0.3)


def cache_prefix():
    namespace = hashlib.sha256(str(current_app.config["DATABASE"]).encode()).hexdigest()[:16]
    return f"trekly:{namespace}:treks"


def invalidate_treks():
    try:
        redis_client().incr(cache_prefix() + ":version")
    except RedisError:
        pass


def public_treks():
    cache = None
    key = None
    try:
        cache = redis_client()
        version = cache.get(cache_prefix() + ":version") or b"0"
        key = cache_prefix() + ":" + version.decode()
        cached = cache.get(key)
        if cached:
            return json.loads(cached)
    except RedisError:
        cache = None
    rows = list_public_treks()
    result = [trek_dict(row) for row in rows]
    if cache is not None:
        try:
            cache.setex(key, current_app.config["CACHE_TTL"], json.dumps(result))
        except RedisError:
            pass
    return result
