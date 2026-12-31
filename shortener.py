import hashlib
from urllib.parse import urlparse
from lru_cache import LRUCache

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _base62(num, length):
    s = ""
    for _ in range(length):
        num, r = divmod(num, 62)
        s += ALPHABET[r]
    return s


class URLShortener:
    """Hashing (SHA-256 -> base62) + LRU cache in front of the main store."""

    CODE_LEN = 7

    def __init__(self, cache_size=3):
        self.db = {}          # code -> long url (source of truth)
        self.reverse = {}     # long url -> code (dedupe)
        self.cache = LRUCache(cache_size)
        self.hits = self.misses = 0

    @staticmethod
    def valid(url):
        p = urlparse(url)
        return p.scheme in ("http", "https") and bool(p.netloc)

    def _make_code(self, url):
        salt = 0
        while True:
            digest = hashlib.sha256(f"{url}#{salt}".encode()).hexdigest()
            code = _base62(int(digest, 16), self.CODE_LEN)
            if code not in self.db:       # collision -> re-hash with salt
                return code
            salt += 1

    def shorten(self, url):
        url = url.strip()
        if not self.valid(url):
            raise ValueError("Invalid URL (must start with http:// or https://)")
        if url in self.reverse:
            return self.reverse[url]
        code = self._make_code(url)
        self.db[code] = url
        self.reverse[url] = code
        return code

    def resolve(self, code):
        """Returns (url, 'HIT'|'MISS'|None, evicted_code|None)."""
        url = self.cache.get(code)
        if url is not None:
            self.hits += 1
            return url, "HIT", None
        url = self.db.get(code)
        if url is None:
            return None, None, None
        self.misses += 1
        evicted = self.cache.put(code, url)
        return url, "MISS", evicted

    def stats(self):
        total = self.hits + self.misses
        return {
            "urls": len(self.db),
            "capacity": self.cache.capacity,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": round(100 * self.hits / total, 1) if total else 0,
            "cache": [{"code": k, "url": v} for k, v in self.cache.items()],
        }
