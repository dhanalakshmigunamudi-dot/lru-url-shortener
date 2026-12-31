from flask import Flask, jsonify, request, redirect, send_from_directory
from shortener import URLShortener

app = Flask(__name__, static_folder="static")
svc = URLShortener(cache_size=3)


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.post("/api/shorten")
def shorten():
    url = (request.get_json(silent=True) or {}).get("url", "")
    try:
        code = svc.shorten(url)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(code=code, short_url=request.host_url + code, url=url)


@app.get("/api/resolve/<code>")
def resolve(code):
    url, status, evicted = svc.resolve(code)
    if url is None:
        return jsonify(error="Code not found"), 404
    return jsonify(code=code, url=url, status=status, evicted=evicted)


@app.get("/api/stats")
def stats():
    return jsonify(svc.stats())


@app.get("/<code>")
def go(code):
    url, _, _ = svc.resolve(code)
    return redirect(url) if url else (jsonify(error="Code not found"), 404)


if __name__ == "__main__":
    app.run(debug=True)
