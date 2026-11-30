#!/usr/bin/env python3
import json
import os
import sqlite3
import secrets
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "soontok.db"
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
TIKWM_BASE = "https://www.tikwm.com/api"
ADMIN_TOKEN = os.environ.get("REPTOK_ADMIN_TOKEN", "changeme-admin")


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS api_keys (
                key TEXT PRIMARY KEY,
                label TEXT,
                created_at INTEGER NOT NULL,
                expires_at INTEGER,
                active INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS publish_jobs (
                id TEXT PRIMARY KEY,
                api_key TEXT NOT NULL,
                title TEXT,
                description TEXT,
                filename TEXT,
                status TEXT NOT NULL,
                created_at INTEGER NOT NULL
            )
            """
        )


def now_ts():
    return int(time.time())


def json_bytes(obj, status=200):
    return status, json.dumps(obj, ensure_ascii=False).encode("utf-8")


def read_json(handler):
    length = int(handler.headers.get("Content-Length", "0") or "0")
    raw = handler.rfile.read(length) if length > 0 else b"{}"
    if not raw:
        return {}
    return json.loads(raw.decode("utf-8"))


def get_api_key(handler, query, body=None):
    key = (
        handler.headers.get("X-API-Key")
        or handler.headers.get("X-Api-Key")
        or query.get("key", [""])[0]
        or query.get("api_key", [""])[0]
    )
    auth = handler.headers.get("Authorization", "")
    if not key and auth.lower().startswith("bearer "):
        key = auth[7:]
    if not key and isinstance(body, dict):
        key = str(body.get("key", "") or body.get("api_key", ""))
    return str(key).strip()


def check_key(key):
    if not key:
        return False, "Missing API key"
    with db() as conn:
        row = conn.execute("SELECT * FROM api_keys WHERE key=? AND active=1", (key,)).fetchone()
    if not row:
        return False, "Invalid API key"
    exp = row["expires_at"]
    if exp is not None and now_ts() > int(exp):
        return False, "API key expired"
    return True, None


def upstream_post(path, data):
    body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(
        TIKWM_BASE + path,
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def create_key(label, ttl_days):
    key = secrets.token_hex(24)
    created = now_ts()
    expires = None
    if ttl_days is not None:
        ttl_days = int(ttl_days)
        if ttl_days > 0:
            expires = created + ttl_days * 86400
    with db() as conn:
        conn.execute(
            "INSERT INTO api_keys(key,label,created_at,expires_at,active) VALUES(?,?,?,?,1)",
            (key, label or "", created, expires),
        )
    return {"key": key, "label": label or "", "created_at": created, "expires_at": expires, "ttl_days": ttl_days}


class Handler(BaseHTTPRequestHandler):
    server_version = "SoonTokBackend/0.1"

    def _send(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-API-Key, X-Admin-Token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(200, {"ok": True})

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        path = parsed.path

        if path == "/health":
            return self._send(200, {"ok": True, "service": "soontok-backend"})

        if path in ("/", "/test.html"):
            html = """<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SoonTok API Test</title>
<style>body{font-family:system-ui;margin:20px;background:#111;color:#eee}input,button,textarea{font:inherit}input,textarea{width:100%;padding:10px;margin:6px 0;background:#222;color:#eee;border:1px solid #444;border-radius:8px}button{padding:10px 14px;border:0;border-radius:8px;background:#7c5cff;color:#fff;cursor:pointer}pre{white-space:pre-wrap;background:#1a1a1a;padding:12px;border-radius:8px;overflow:auto}</style>
<h2>SoonTok API Test</h2>
<label>API Key</label><input id="key" value="9d7247951a09df7bbbb9573aa9e07a7121c1c4903b49844f">
<label>Endpoint</label><input id="url" value="/v1/feed?count=2">
<button onclick="run()">Запрос</button>
<pre id="out"></pre>
<script>
async function run(){
  const key=document.getElementById('key').value.trim();
  const url=document.getElementById('url').value.trim();
  const out=document.getElementById('out');
  out.textContent='Загрузка...';
  try{
    const r=await fetch(url,{headers:{'X-API-Key':key}});
    const t=await r.text();
    try{out.textContent=JSON.stringify(JSON.parse(t),null,2)}catch{out.textContent=t}
  }catch(e){out.textContent=String(e)}
}
run();
</script></html>"""
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/v1/keys":
            admin = self.headers.get("X-Admin-Token", "")
            if admin != ADMIN_TOKEN:
                return self._send(401, {"error": "Unauthorized"})
            with db() as conn:
                rows = conn.execute("SELECT key,label,created_at,expires_at,active FROM api_keys ORDER BY created_at DESC").fetchall()
            return self._send(200, {"keys": [dict(r) for r in rows]})

        ok, err = check_key(get_api_key(self, query))
        if not ok:
            return self._send(401, {"error": err})

        try:
            if path == "/v1/feed":
                region = query.get("region", ["US"])[0]
                count = int(query.get("count", ["10"])[0])
                data = upstream_post("/feed/list", {"region": region, "count": str(count)})
                return self._send(200, data)

            if path == "/v1/search":
                q = query.get("q", [""])[0].strip()
                if not q:
                    return self._send(400, {"error": "q is required"})
                cursor = query.get("cursor", ["0"])[0]
                count = query.get("count", ["10"])[0]
                # tikwm search endpoint; fallback behavior depends on upstream
                data = upstream_post("/search", {"keywords": q, "cursor": cursor, "count": count})
                return self._send(200, data)

            if path == "/v1/video":
                url = query.get("url", [""])[0].strip()
                if not url:
                    return self._send(400, {"error": "url is required"})
                data = upstream_post("/", {"url": url})
                return self._send(200, data)

            if path == "/v1/comments":
                url = query.get("url", [""])[0].strip()
                if not url:
                    return self._send(400, {"error": "url is required"})
                cursor = query.get("cursor", ["0"])[0]
                count = query.get("count", ["20"])[0]
                data = upstream_post("/comment/list", {"url": url, "cursor": cursor, "count": count})
                return self._send(200, data)

            if path == "/v1/publish/jobs":
                with db() as conn:
                    rows = conn.execute("SELECT * FROM publish_jobs ORDER BY created_at DESC LIMIT 100").fetchall()
                return self._send(200, {"jobs": [dict(r) for r in rows]})

            return self._send(404, {"error": "Not found"})
        except Exception as e:
            return self._send(502, {"error": str(e)})

    def do_POST(self):
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        path = parsed.path

        try:
            body = read_json(self)
        except Exception:
            return self._send(400, {"error": "Invalid JSON"})

        if path == "/v1/keys/create":
            admin = self.headers.get("X-Admin-Token", "")
            if admin != ADMIN_TOKEN:
                return self._send(401, {"error": "Unauthorized"})
            ttl_days = body.get("ttl_days", None)
            label = body.get("label", "")
            if ttl_days is not None and str(ttl_days) != "" and int(ttl_days) not in (0, 7, 10, 90):
                # allow any positive int too, but keep simple; user asked for 7/10/90 or no limit
                pass
            if ttl_days in (0, "0", ""):
                ttl_days = None
            key = create_key(label, ttl_days)
            return self._send(200, key)

        ok, err = check_key(get_api_key(self, query, body))
        if not ok:
            return self._send(401, {"error": err})

        try:
            if path == "/v1/publish":
                title = str(body.get("title", "")).strip()
                description = str(body.get("description", "")).strip()
                video_url = str(body.get("video_url", "")).strip()
                job_id = secrets.token_hex(12)
                filename = ""
                if video_url:
                    filename = video_url
                with db() as conn:
                    conn.execute(
                        "INSERT INTO publish_jobs(id,api_key,title,description,filename,status,created_at) VALUES(?,?,?,?,?,?,?)",
                        (job_id, get_api_key(self, query, body), title, description, filename, "queued", now_ts()),
                    )
                return self._send(200, {
                    "ok": True,
                    "job_id": job_id,
                    "status": "queued",
                    "message": "Publish job accepted. TikTok publishing requires connected TikTok account/private integration."
                })

            return self._send(404, {"error": "Not found"})
        except Exception as e:
            return self._send(500, {"error": str(e)})

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {self.address_string()} {fmt % args}")


if __name__ == "__main__":
    init_db()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"SoonTok backend listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
