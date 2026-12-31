# LRU-Cache-Backed URL Shortener (Python, Flask)

Concepts: hashing (SHA-256 → base62), LRU cache (hash map + doubly linked list), OOP.

## Run
    pip install -r requirements.txt
    python app.py        # open http://127.0.0.1:5000

## Files
- lru_cache.py – LRUCache (O(1) get/put)
- shortener.py – URLShortener (hash, collision handling, cache lookup)
- app.py – Flask API (/api/shorten, /api/resolve/<code>, /api/stats, /<code> redirect)
- static/index.html – frontend demo showing cache state, hits/misses, evictions
