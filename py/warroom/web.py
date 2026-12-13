"""In-browser API for the GitHub Pages build (run by Pyodide).

The static page calls `handle(method, path, body_json)` instead of fetch(); it routes the
same URLs as app.py onto the same Service, so the browser runs the real engine unchanged.
Saves live in the browser's localStorage: the page stores what /save returns and sends it
back to /api/load.
"""
from __future__ import annotations

import json
import re
from urllib.parse import parse_qs, urlsplit

from .service import Service, ServiceError

SERVICE = Service(max_games=50)

ROUTES = [
    ("GET", r"/api/scenarios", lambda b: SERVICE.scenarios()),
    ("POST", r"/api/games", lambda b: SERVICE.new_game(b.get("scenario"), b.get("prompt"), b.get("seed"), b.get("leader") or "The Leader")),
    ("GET", r"/api/games/(\w+)", lambda b, g: SERVICE.get(g)),
    ("POST", r"/api/games/(\w+)/decide", lambda b, g: SERVICE.decide(g, b.get("option_id"), b.get("order"))),
    ("GET", r"/api/games/(\w+)/newspaper", lambda b, g: SERVICE.newspaper(g, int(b["day"]) if b.get("day") else None)),
    ("GET", r"/api/games/(\w+)/result", lambda b, g: SERVICE.result(g)),
    ("GET", r"/api/games/(\w+)/card\.svg", lambda b, g: SERVICE.card(g)),
    ("POST", r"/api/games/(\w+)/save", lambda b, g: {"save_id": g, "day": SERVICE.export(g)["day"], "data": SERVICE.export(g)}),
    ("POST", r"/api/load", lambda b: SERVICE.load(b)),
]


def handle(method: str, path: str, body_json: str = "") -> str:
    """Returns JSON: {"status": int, "body": <json or svg text>}."""
    url = urlsplit(path)
    body = json.loads(body_json) if body_json else {}
    body.update({k: v[0] for k, v in parse_qs(url.query).items()})
    for m, pattern, fn in ROUTES:
        match = re.fullmatch(pattern, url.path)
        if m == method and match:
            try:
                return json.dumps({"status": 200, "body": fn(body, *match.groups())})
            except ServiceError as e:
                return json.dumps({"status": e.status, "body": {"detail": e.detail}})
            except (TypeError, ValueError) as e:
                return json.dumps({"status": 400, "body": {"detail": str(e)}})
    return json.dumps({"status": 404, "body": {"detail": f"No route for {method} {url.path}"}})
