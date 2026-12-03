#!/usr/bin/env python3
import base64
import hashlib
import json
import mimetypes
import os
import secrets
import sqlite3
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "soontok.db"
UPLOAD_DIR = DATA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
TIKWM_BASE = "https://www.tikwm.com/api"
ADMIN_TOKEN = os.environ.get("SOONTOK_ADMIN_TOKEN", os.environ.get("REPTOK_ADMIN_TOKEN", "changeme-admin"))


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                key TEXT PRIMARY KEY,
                label TEXT,
                created_at INTEGER NOT NULL,
                expires_at INTEGER,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                username TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                token TEXT UNIQUE,
                created_at INTEGER NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                username TEXT,
                title TEXT,
                description TEXT,
                video_url TEXT,
                cover_url TEXT,
                region TEXT,
                created_at INTEGER NOT NULL,
                likes INTEGER DEFAULT 0,
                comments INTEGER DEFAULT 0,
                shares INTEGER DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS publish_jobs (
                id TEXT PRIMARY KEY,
                api_key TEXT,
                user_id TEXT,
                title TEXT,
                description TEXT,
                filename TEXT,
                status TEXT NOT NULL,
                created_at INTEGER NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id TEXT PRIMARY KEY,
                video_id TEXT NOT NULL,
                user_id TEXT,
                username TEXT,
                avatar TEXT,
                text TEXT,
                created_at INTEGER NOT NULL
            )
        """)
        try:
            conn.execute("ALTER TABLE users ADD COLUMN tiktok_open_id TEXT")
        except Exception:
            pass


def now_ts():
    return int(time.time())


def json_body(handler):
    length = int(handler.headers.get("Content-Length", "0") or "0")
    raw = handler.rfile.read(length) if length > 0 else b"{}"
    if not raw:
        return {}
    return json.loads(raw.decode("utf-8"))


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120000)
    return dk.hex(), salt


def verify_password(password, password_hash, salt):
    dk, _ = hash_password(password, salt)
    return secrets.compare_digest(dk, password_hash)


def make_token():
    return secrets.token_urlsafe(32)


def get_api_key(handler, query, body=None):
    key = (
        handler.headers.get("X-API-Key")
        or handler.headers.get("X-Api-Key")
        or query.get("key", [""])[0]
        or query.get("api_key", [""])[0]
    )
    auth = handler.headers.get("Authorization", "")
    if not key and auth.lower().startswith("bearer "):
        # could be user token or api key; api key check handled separately
        pass
    if not key and isinstance(body, dict):
        key = str(body.get("key", "") or body.get("api_key", ""))
    return str(key).strip()


def get_bearer(handler):
    auth = handler.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return ""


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


def current_user(handler):
    token = get_bearer(handler)
    if not token:
        return None
    with db() as conn:
        row = conn.execute("SELECT id,email,username,created_at FROM users WHERE token=?", (token,)).fetchone()
    return dict(row) if row else None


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
    if ttl_days is not None and str(ttl_days) != "" and int(ttl_days) > 0:
        expires = created + int(ttl_days) * 86400
    with db() as conn:
        conn.execute("INSERT INTO api_keys(key,label,created_at,expires_at,active) VALUES(?,?,?,?,1)", (key, label or "", created, expires))
    return {"key": key, "label": label or "", "created_at": created, "expires_at": expires, "ttl_days": ttl_days}


def video_row_to_item(r, base_url):
    video_url = r["video_url"] or ""
    if video_url.startswith("/uploads/"):
        video_url = base_url.rstrip("/") + video_url
    cover = r["cover_url"] or ""
    if cover.startswith("/uploads/"):
        cover = base_url.rstrip("/") + cover
    return {
        "video_id": r["id"],
        "id": r["id"],
        "title": r["description"] or r["title"] or "",
        "cover": cover,
        "play": video_url,
        "author": {"unique_id": r["username"] or "soontok", "nickname": r["username"] or "SoonTok", "avatar": ""},
        "digg_count": r["likes"] or 0,
        "comment_count": r["comments"] or 0,
        "share_count": r["shares"] or 0,
        "region": r["region"] or "",
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "SoonTokBackend/0.2"

    def _base_url(self):
        host = self.headers.get("Host", "127.0.0.1:8080")
        return f"http://{host}"

    def _send(self, status, obj, content_type="application/json; charset=utf-8"):
        body = obj if isinstance(obj, (bytes, bytearray)) else json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-API-Key, X-Admin-Token, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: Path):
        if not file_path.exists() or not file_path.is_file():
            return self._send(404, {"error": "Not found"})
        ctype = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self._send(200, {"ok": True})

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        path = parsed.path

        if path == "/health":
            return self._send(200, {"ok": True, "service": "soontok-backend", "version": "0.2"})

        if path.startswith("/uploads/"):
            name = path.rsplit("/", 1)[-1]
            return self._send_file((UPLOAD_DIR / name).resolve())

        if path in ("/", "/test.html"):
            html = """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SoonTok API</title>
<style>body{font-family:system-ui;margin:20px;background:#111;color:#eee}input,button{font:inherit;padding:10px;margin:6px 0;border-radius:8px;border:1px solid #444}input{width:100%;background:#222;color:#eee}button{background:#7c5cff;color:#fff;border:0;cursor:pointer}pre{white-space:pre-wrap;background:#1a1a1a;padding:12px;border-radius:8px}</style>
<h2>SoonTok API</h2>
<p>Endpoints: /health, /v1/auth/register, /v1/auth/login, /v1/auth/me, /v1/feed, /v1/search, /v1/publish, /v1/my/videos</p>
<label>API Key</label><input id="key" value="">
<label>GET endpoint</label><input id="url" value="/v1/feed?count=5">
<button onclick="run()">Запрос</button><pre id="out"></pre>
<script>
async function run(){const key=document.getElementById('key').value.trim();const url=document.getElementById('url').value.trim();const out=document.getElementById('out');out.textContent='...';
try{const r=await fetch(url,{headers:key?{'X-API-Key':key}:{}});const t=await r.text();try{out.textContent=JSON.stringify(JSON.parse(t),null,2)}catch{out.textContent=t}}catch(e){out.textContent=String(e)}}
</script></html>"""
            return self._send(200, html.encode("utf-8"), "text/html; charset=utf-8")

        if path == "/v1/keys":
            admin = self.headers.get("X-Admin-Token", "")
            if admin != ADMIN_TOKEN:
                return self._send(401, {"error": "Unauthorized"})
            with db() as conn:
                rows = conn.execute("SELECT key,label,created_at,expires_at,active FROM api_keys ORDER BY created_at DESC").fetchall()
            return self._send(200, {"keys": [dict(r) for r in rows]})

        # Auth endpoints that don't require API key
        if path == "/v1/auth/me":
            u = current_user(self)
            if not u:
                return self._send(401, {"error": "Unauthorized"})
            return self._send(200, {"user": u})

        # Public/user feed: allow without API key? keep API key for TikWM proxy endpoints for compatibility
        if path == "/v1/community/feed":
            with db() as conn:
                rows = conn.execute("SELECT * FROM videos ORDER BY created_at DESC LIMIT 50").fetchall()
            items = [video_row_to_item(r, self._base_url()) for r in rows]
            return self._send(200, {"code": 0, "data": items})

        ok, err = check_key(get_api_key(self, query))
        if not ok:
            # also allow user bearer token for some endpoints
            if not current_user(self):
                return self._send(401, {"error": err})

        try:
            if path == "/v1/feed":
                region = query.get("region", ["US"])[0]
                count = int(query.get("count", ["10"])[0])
                data = upstream_post("/feed/list", {"region": region, "count": str(count)})
                # merge own community videos at top
                try:
                    with db() as conn:
                        rows = conn.execute("SELECT * FROM videos ORDER BY created_at DESC LIMIT 20").fetchall()
                    own = [video_row_to_item(r, self._base_url()) for r in rows]
                    if isinstance(data, dict) and isinstance(data.get("data"), list):
                        data["data"] = own + data["data"]
                    elif isinstance(data, dict) and isinstance(data.get("data"), dict) and isinstance(data["data"].get("videos"), list):
                        data["data"]["videos"] = own + data["data"]["videos"]
                except Exception:
                    pass
                return self._send(200, data)

            if path == "/v1/search":
                q = query.get("q", [""])[0].strip()
                if not q:
                    return self._send(400, {"error": "q is required"})
                cursor = query.get("cursor", ["0"])[0]
                count = query.get("count", ["10"])[0]
                data = upstream_post("/search", {"keywords": q, "cursor": cursor, "count": count})
                return self._send(200, data)

            if path == "/v1/search/users":
                q = query.get("q", [""])[0].strip()
                if not q:
                    return self._send(400, {"error": "q is required"})
                cursor = query.get("cursor", ["0"])[0]
                count = query.get("count", ["20"])[0]
                data = upstream_post("/user/search", {"keywords": q, "cursor": cursor, "count": count})
                return self._send(200, data)

            if path == "/v1/video":
                url = query.get("url", [""])[0].strip()
                if not url:
                    return self._send(400, {"error": "url is required"})
                data = upstream_post("/", {"url": url})
                return self._send(200, data)

            if path == "/v1/comments":
                url = query.get("url", [""])[0].strip()
                video_id = query.get("video_id", [""])[0].strip()
                if not video_id and url:
                    # extract id from .../video/<id>
                    video_id = url.rstrip("/").split("/")[-1].split("?")[0]
                local = []
                if video_id:
                    with db() as conn:
                        rows = conn.execute("SELECT * FROM comments WHERE video_id=? ORDER BY created_at DESC LIMIT 50", (video_id,)).fetchall()
                    for r in rows:
                        local.append({
                            "id": r["id"],
                            "text": r["text"] or "",
                            "digg_count": 0,
                            "user": {"id": r["user_id"] or "", "unique_id": r["username"] or "user", "nickname": r["username"] or "User", "avatar": r["avatar"] or ""},
                        })
                data = {"code": 0, "data": {"comments": local}}
                if url:
                    try:
                        upstream = upstream_post("/comment/list", {"url": url, "cursor": query.get("cursor", ["0"])[0], "count": query.get("count", ["20"])[0]})
                        if isinstance(upstream, dict) and upstream.get("code") == 0:
                            ucomments = ((upstream.get("data") or {}).get("comments") or [])
                            data["data"]["comments"] = local + list(ucomments)
                        elif not local:
                            data = upstream
                    except Exception:
                        pass
                return self._send(200, data)

            if path == "/v1/my/videos":
                u = current_user(self)
                if not u:
                    return self._send(401, {"error": "Unauthorized"})
                with db() as conn:
                    rows = conn.execute("SELECT * FROM videos WHERE user_id=? ORDER BY created_at DESC", (u["id"],)).fetchall()
                return self._send(200, {"videos": [video_row_to_item(r, self._base_url()) for r in rows]})

            if path == "/v1/publish/jobs":
                with db() as conn:
                    rows = conn.execute("SELECT * FROM publish_jobs ORDER BY created_at DESC LIMIT 100").fetchall()
                return self._send(200, {"jobs": [dict(r) for r in rows]})

            return self._send(404, {"error": "Not found"})
        except Exception as e:
            return self._send(502, {"error": str(e)})

    def _read_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        return self.rfile.read(length) if length > 0 else b""

    def _parse_multipart(self, raw, content_type):
        # very small multipart parser for file uploads
        m = content_type.split("boundary=")
        if len(m) < 2:
            return {}, {}
        boundary = m[1].strip().strip('"').encode()
        parts = raw.split(b"--" + boundary)
        fields = {}
        files = {}
        for part in parts:
            if not part or part in (b"--\r\n", b"--"):
                continue
            if part.startswith(b"\r\n"):
                part = part[2:]
            if part.endswith(b"\r\n"):
                part = part[:-2]
            if b"\r\n\r\n" not in part:
                continue
            head, data = part.split(b"\r\n\r\n", 1)
            head_text = head.decode("utf-8", errors="ignore")
            name = ""
            filename = ""
            for seg in head_text.split(";"):
                seg = seg.strip()
                if seg.startswith("name="):
                    name = seg.split("=",1)[1].strip('"')
                if seg.startswith("filename="):
                    filename = seg.split("=",1)[1].strip('"')
            if filename:
                files[name] = {"filename": filename, "data": data}
            else:
                fields[name] = data.decode("utf-8", errors="ignore")
        return fields, files

    def do_POST(self):
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        path = parsed.path
        ctype = self.headers.get("Content-Type", "")

        try:
            if "multipart/form-data" in ctype:
                raw = self._read_body()
                fields, files = self._parse_multipart(raw, ctype)
                body = fields
            else:
                raw = self._read_body()
                body = json.loads(raw.decode("utf-8")) if raw else {}
                files = {}
        except Exception:
            return self._send(400, {"error": "Invalid request body"})

        if path == "/v1/keys/create":
            admin = self.headers.get("X-Admin-Token", "")
            if admin != ADMIN_TOKEN:
                return self._send(401, {"error": "Unauthorized"})
            ttl_days = body.get("ttl_days", None)
            if ttl_days in (0, "0", ""):
                ttl_days = None
            key = create_key(str(body.get("label", "")), ttl_days)
            return self._send(200, key)

        # Auth
        if path == "/v1/auth/register":
            email = str(body.get("email", "")).strip().lower()
            username = str(body.get("username", "")).strip() or email.split("@")[0]
            password = str(body.get("password", ""))
            if not email or "@" not in email or len(password) < 6:
                return self._send(400, {"error": "Invalid email or password (min 6 chars)"})
            pw_hash, salt = hash_password(password)
            uid = secrets.token_hex(12)
            token = make_token()
            try:
                with db() as conn:
                    conn.execute("INSERT INTO users(id,email,username,password_hash,salt,token,created_at) VALUES(?,?,?,?,?,?,?)",
                                 (uid, email, username, pw_hash, salt, token, now_ts()))
            except sqlite3.IntegrityError:
                return self._send(409, {"error": "Email already registered"})
            return self._send(200, {"token": token, "user": {"id": uid, "email": email, "username": username}})

        if path == "/v1/auth/login":
            email = str(body.get("email", "")).strip().lower()
            password = str(body.get("password", ""))
            with db() as conn:
                row = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
            if not row or not verify_password(password, row["password_hash"], row["salt"]):
                return self._send(401, {"error": "Invalid credentials"})
            token = make_token()
            with db() as conn:
                conn.execute("UPDATE users SET token=? WHERE id=?", (token, row["id"]))
            return self._send(200, {"token": token, "user": {"id": row["id"], "email": row["email"], "username": row["username"]}})

        if path == "/v1/auth/tiktok":
            code = str(body.get("code", "")).strip()
            redirect_uri = str(body.get("redirect_uri", "")).strip() or os.environ.get("TIKTOK_REDIRECT_URI", "").strip()
            client_key = os.environ.get("TIKTOK_CLIENT_KEY", "").strip()
            client_secret = os.environ.get("TIKTOK_CLIENT_SECRET", "").strip()
            if not code:
                return self._send(400, {"error": "code is required"})
            if not client_key or not client_secret or not redirect_uri:
                return self._send(500, {"error": "TikTok OAuth is not configured on server (TIKTOK_CLIENT_KEY/SECRET/REDIRECT_URI)"})
            token_data = urllib.parse.urlencode({
                "client_key": client_key,
                "client_secret": client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": redirect_uri,
            }).encode()
            token_req = urllib.request.Request("https://open.tiktokapis.com/v2/oauth/token/", data=token_data, headers={"Content-Type": "application/x-www-form-urlencoded"})
            try:
                with urllib.request.urlopen(token_req, timeout=20) as resp:
                    token_json = json.loads(resp.read().decode())
            except Exception as e:
                return self._send(400, {"error": f"Token exchange failed: {e}"})
            access = token_json.get("access_token") or ""
            open_id = token_json.get("open_id") or ""
            if not access:
                return self._send(400, {"error": "TikTok token exchange failed", "detail": token_json})
            # fetch user info
            display_name = "TikTok User"
            avatar = ""
            try:
                info_url = "https://open.tiktokapis.com/v2/user/info/?fields=open_id,union_id,avatar_url,display_name"
                info_req = urllib.request.Request(info_url, headers={"Authorization": f"Bearer {access}"})
                with urllib.request.urlopen(info_req, timeout=20) as resp:
                    info_json = json.loads(resp.read().decode())
                u = (((info_json or {}).get("data") or {}).get("user") or {})
                display_name = str(u.get("display_name") or display_name)
                avatar = str(u.get("avatar_url") or "")
                open_id = str(u.get("open_id") or open_id)
            except Exception:
                pass
            if not open_id:
                return self._send(400, {"error": "TikTok open_id missing"})
            with db() as conn:
                row = conn.execute("SELECT * FROM users WHERE tiktok_open_id=?", (open_id,)).fetchone()
                token = make_token()
                if row:
                    conn.execute("UPDATE users SET token=?, username=? WHERE id=?", (token, display_name or row["username"], row["id"]))
                    uid = row["id"]
                    email = row["email"]
                    username = display_name or row["username"]
                else:
                    uid = secrets.token_hex(12)
                    email = f"tiktok_{open_id}@soontok.local"
                    username = display_name or f"tiktok_{open_id[:8]}"
                    pw_hash, salt = hash_password(secrets.token_hex(16))
                    conn.execute("INSERT INTO users(id,email,username,password_hash,salt,token,created_at,tiktok_open_id) VALUES(?,?,?,?,?,?,?,?)",
                                 (uid, email, username, pw_hash, salt, token, now_ts(), open_id))
            return self._send(200, {"token": token, "user": {"id": uid, "email": email, "username": username, "avatar": avatar, "provider": "tiktok"}})

        # Protected endpoints: allow API key or user bearer
        ok, err = check_key(get_api_key(self, query, body))
        user = current_user(self)
        if not ok and not user:
            return self._send(401, {"error": err})

        try:
            if path == "/v1/upload":
                f = files.get("video") or files.get("file")
                if not f and body.get("video_base64"):
                    b64 = str(body.get("video_base64"))
                    if "," in b64: b64 = b64.split(",",1)[1]
                    data = base64.b64decode(b64)
                    fname = str(body.get("filename") or f"upload_{secrets.token_hex(8)}.mp4")
                    f = {"filename": fname, "data": data}
                if not f:
                    return self._send(400, {"error": "No video file"})
                ext = os.path.splitext(f["filename"])[1] or ".mp4"
                name = f"{secrets.token_hex(12)}{ext}"
                (UPLOAD_DIR / name).write_bytes(f["data"])
                url = f"/uploads/{name}"
                return self._send(200, {"ok": True, "url": url, "full_url": self._base_url().rstrip("/") + url})

            if path == "/v1/publish":
                title = str(body.get("title", "")).strip()
                description = str(body.get("description", "")).strip()
                video_url = str(body.get("video_url", "")).strip()
                cover_url = str(body.get("cover_url", "")).strip()
                region = str(body.get("region", "")).strip()
                if not video_url:
                    return self._send(400, {"error": "video_url is required"})
                vid = secrets.token_hex(12)
                username = user["username"] if user else str(body.get("username", "soontok"))
                uid = user["id"] if user else None
                with db() as conn:
                    conn.execute("INSERT INTO videos(id,user_id,username,title,description,video_url,cover_url,region,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
                                 (vid, uid, username, title, description, video_url, cover_url, region, now_ts()))
                    job_id = secrets.token_hex(12)
                    conn.execute("INSERT INTO publish_jobs(id,api_key,user_id,title,description,filename,status,created_at) VALUES(?,?,?,?,?,?,?,?)",
                                 (job_id, get_api_key(self, query, body), uid, title, description, video_url, "published", now_ts()))
                item = {"video_id": vid, "id": vid, "title": description or title, "play": video_url, "cover": cover_url,
                        "author": {"unique_id": username, "nickname": username, "avatar": ""},
                        "digg_count": 0, "comment_count": 0, "share_count": 0, "region": region}
                return self._send(200, {"ok": True, "status": "published", "job_id": job_id, "video": item})

            if path == "/v1/comments":
                text = str(body.get("text", "")).strip()
                video_id = str(body.get("video_id", "")).strip()
                url = str(body.get("url", "")).strip()
                if not video_id and url:
                    video_id = url.rstrip("/").split("/")[-1].split("?")[0]
                if not video_id or not text:
                    return self._send(400, {"error": "video_id/url and text required"})
                username = user["username"] if user else str(body.get("username", "guest"))
                uid = user["id"] if user else None
                cid = secrets.token_hex(10)
                with db() as conn:
                    conn.execute("INSERT INTO comments(id,video_id,user_id,username,avatar,text,created_at) VALUES(?,?,?,?,?,?,?)",
                                 (cid, video_id, uid, username, "", text, now_ts()))
                return self._send(200, {"ok": True, "comment": {"id": cid, "video_id": video_id, "text": text, "user": {"unique_id": username, "nickname": username, "avatar": ""}, "digg_count": 0}})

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
