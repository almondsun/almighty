"""Local mock of the API, for development: python3 api/server.py"""
import base64
import hashlib
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
CONF = json.loads((HERE / "config.json").read_text())
LOCK = threading.Lock()
COUNT = [0]


def visible(resource):
    batch = json.loads((HERE / "state.json").read_text())["batch"] if (HERE / "state.json").exists() else 1
    res = CONF["resources"][resource]
    rows = [r for r in json.loads((HERE / res["file"]).read_text()) if r.get("_batch", 1) <= batch]
    if res.get("current_state"):
        latest = {}
        for r in rows:
            k = r[res.get("key", "id")]
            if k not in latest or r[res["incremental_field"]] >= latest[k][res["incremental_field"]]:
                latest[k] = r
        rows = list(latest.values())
    return [{k: v for k, v in r.items() if k != "_batch"} for r in rows]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, code, body, headers=None):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        with open(HERE / "requests.log", "a") as f:
            f.write(json.dumps({"path": url.path, "query": q}) + "\n")
        parts = url.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "v1" or parts[1] not in CONF["resources"]:
            return self.send(404, {"error": "not_found"})
        res = CONF["resources"][parts[1]]
        token = res.get("token_sha256")
        auth = self.headers.get("Authorization", "")
        if token and not (auth.startswith("Bearer ") and hashlib.sha256(auth[7:].encode()).hexdigest() == token):
            return self.send(401, {"error": "unauthorized"})
        with LOCK:
            COUNT[0] += 1
            n = COUNT[0]
        every = CONF.get("rate_limit_every")
        if every and n % every == 0:
            return self.send(429, {"error": "rate_limited"}, {"Retry-After": "1"})
        try:
            limit = min(int(q.get("limit", CONF.get("page_size_default", 50))), CONF.get("page_size_max", 100))
            offset = int(base64.urlsafe_b64decode(q["cursor"]).decode()) if "cursor" in q else 0
        except Exception:
            return self.send(400, {"error": "bad_request"})
        rows = visible(parts[1])
        field = res.get("incremental_field")
        if field:
            rows.sort(key=lambda r: (r[field], r[res.get("key", "id")]))
            if "updated_since" in q:
                rows = [r for r in rows if r[field] >= q["updated_since"]]
        else:
            rows.sort(key=lambda r: r[res.get("key", "id")])
        page = rows[offset:offset + limit]
        nxt = offset + limit
        cursor = base64.urlsafe_b64encode(str(nxt).encode()).decode() if nxt < len(rows) else None
        self.send(200, {"data": page, "next_cursor": cursor})


if __name__ == "__main__":
    port = int(os.environ.get("API_PORT", CONF.get("port", 8765)))
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
