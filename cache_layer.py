"""Small TTL cache with tag-based invalidation and optional Redis backend."""
import hashlib
import json
import os
import threading
import time
from functools import wraps

class MemoryCache:
    backend_name = "In-memory (local process)"

    def __init__(self):
        self._data = {}
        self._tags = {}
        self._lock = threading.RLock()
        self.hits = 0
        self.misses = 0

    def get_or_set(self, key, factory, ttl, tags=()):
        now = time.time()
        with self._lock:
            item = self._data.get(key)
            if item and item["expires"] > now:
                self.hits += 1
                return item["value"]
            if item:
                self._delete_key(key)
            self.misses += 1
        value = factory()
        with self._lock:
            self._data[key] = {"value": value, "expires": time.time() + ttl}
            for tag in tags:
                self._tags.setdefault(tag, set()).add(key)
        return value

    def _delete_key(self, key):
        self._data.pop(key, None)
        for keys in self._tags.values():
            keys.discard(key)

    def invalidate_tag(self, tag):
        with self._lock:
            for key in list(self._tags.get(tag, set())):
                self._delete_key(key)
            self._tags.pop(tag, None)

    def clear(self):
        with self._lock:
            self._data.clear()
            self._tags.clear()

    def stats(self):
        total = self.hits + self.misses
        return {"backend": self.backend_name, "entries": len(self._data),
                "hits": self.hits, "misses": self.misses,
                "hit_rate": (self.hits / total * 100) if total else 0.0}

class RedisCache:
    backend_name = "Redis"

    def __init__(self, url):
        import redis
        self.client = redis.Redis.from_url(url, decode_responses=False)
        self.hits = 0
        self.misses = 0
        self.prefix = "logistics-cache:"

    def get_or_set(self, key, factory, ttl, tags=()):
        redis_key = self.prefix + key
        value = self.client.get(redis_key)
        if value is not None:
            self.hits += 1
            return json.loads(value)
        self.misses += 1
        result = factory()
        # JSON serialization keeps this demo cache portable; use a serializer
        # appropriate to your data model in production.
        self.client.setex(redis_key, ttl, json.dumps(result, default=str).encode())
        for tag in tags:
            self.client.sadd(self.prefix + "tag:" + tag, redis_key)
            self.client.expire(self.prefix + "tag:" + tag, ttl)
        return result

    def invalidate_tag(self, tag):
        tag_key = self.prefix + "tag:" + tag
        keys = self.client.smembers(tag_key)
        if keys:
            self.client.delete(*keys)
        self.client.delete(tag_key)

    def clear(self):
        keys = list(self.client.scan_iter(match=self.prefix + "*"))
        if keys:
            self.client.delete(*keys)

    def stats(self):
        total = self.hits + self.misses
        return {"backend": self.backend_name, "entries": "Redis-managed",
                "hits": self.hits, "misses": self.misses,
                "hit_rate": (self.hits / total * 100) if total else 0.0}

_cache = None
_cache_lock = threading.Lock()

def get_cache():
    global _cache
    with _cache_lock:
        if _cache is None:
            redis_url = os.getenv("REDIS_URL")
            if redis_url:
                try:
                    _cache = RedisCache(redis_url)
                except Exception:
                    _cache = MemoryCache()
            else:
                _cache = MemoryCache()
        return _cache

def cached(ttl=60, tags=()):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            raw = json.dumps({"function": func.__name__, "args": args, "kwargs": kwargs},
                             sort_keys=True, default=str)
            key = hashlib.sha256(raw.encode()).hexdigest()
            return get_cache().get_or_set(key, lambda: func(*args, **kwargs), ttl, tags)
        return wrapper
    return decorator
