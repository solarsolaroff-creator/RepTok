#!/usr/bin/env python3
import json, os, sqlite3, secrets, time, hashlib, base64, mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from pathlib import Path

NAME="SoonTok API"
PORT=int(os.environ.get("PORT", "8080"))
ROOT=Path(__file__).resolve().parent
DB=ROOT/"data.db"
UPLOADS=ROOT/"uploads"
UPLOADS.mkdir(exist_ok=True)

def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init_db():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE,username TEXT,password_hash TEXT,salt TEXT,token TEXT,created_at INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS videos(id TEXT PRIMARY KEY,user_id TEXT,username TEXT,title TEXT,description TEXT,video_url TEXT,created_at INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS comments(id TEXT PRIMARY KEY,video_id TEXT,user_id TEXT,username TEXT,text TEXT,created_at INTEGER)")

def now(): return int(time.time())
def send(h,status,obj,ctype="application/json; charset=utf-8"):
    b=obj if isinstance(obj,(bytes,bytearray)) else json.dumps(obj,ensure_ascii=False).encode()
    h.send_response(status)
    h.send_header("Content-Type",ctype); h.send_header("Content-Length",str(len(b)))
    h.send_header("Access-Control-Allow-Origin","*")
    h.send_header("Access-Control-Allow-Headers","Content-Type, Authorization")
    h.send_header("Access-Control-Allow-Methods","GET,POST,OPTIONS")
    h.end_headers(); h.wfile.write(b)
def read_json(h):
    n=int(h.headers.get("Content-Length","0") or 0); raw=h.rfile.read(n) if n else b"{}"; return json.loads(raw.decode() or "{}")
def hash_pw(p,s=None): s=s or secrets.token_hex(16); return hashlib.pbkdf2_hmac("sha256",p.encode(),s.encode(),120000).hex(),s
def current_user(h):
    a=h.headers.get("Authorization","")
    if not a.lower().startswith("bearer "): return None
    t=a[7:].strip()
    with db() as c: r=c.execute("SELECT id,email,username FROM users WHERE token=?",(t,)).fetchone()
    return dict(r) if r else None

class H(BaseHTTPRequestHandler):
    def do_OPTIONS(self): send(self,200,{"ok":True})
    def do_GET(self):
        p=urlsplit(self.path); path=p.path; q=parse_qs(p.query)
        if path=="/health": return send(self,200,{"ok":True,"name":NAME})
        if path.startswith("/uploads/"):
            f=(UPLOADS/path.rsplit("/",1)[-1]).resolve()
            if not f.exists(): return send(self,404,{"error":"Not found"})
            data=f.read_bytes(); ctype=mimetypes.guess_type(str(f))[0] or "application/octet-stream"
            return send(self,200,data,ctype)
        if path=="/v1/auth/me":
            u=current_user(self); return send(self,200,{"user":u}) if u else send(self,401,{"error":"Unauthorized"})
        if path=="/v1/feed":
            with db() as c: rows=c.execute("SELECT * FROM videos ORDER BY created_at DESC LIMIT 50").fetchall()
            return send(self,200,{"videos":[dict(r) for r in rows]})
        if path=="/v1/my/videos":
            u=current_user(self)
            if not u: return send(self,401,{"error":"Unauthorized"})
            with db() as c: rows=c.execute("SELECT * FROM videos WHERE user_id=? ORDER BY created_at DESC",(u["id"],)).fetchall()
            return send(self,200,{"videos":[dict(r) for r in rows]})
        if path=="/v1/search":
            term=(q.get("q",[""])[0] or "").lower()
            with db() as c: rows=c.execute("SELECT * FROM videos ORDER BY created_at DESC LIMIT 200").fetchall()
            items=[dict(r) for r in rows if term in (r["title"] or "").lower() or term in (r["description"] or "").lower()]
            return send(self,200,{"videos":items})
        if path=="/v1/comments":
            vid=q.get("video_id",[""])[0]
            with db() as c: rows=c.execute("SELECT * FROM comments WHERE video_id=? ORDER BY created_at DESC",(vid,)).fetchall()
            return send(self,200,{"comments":[dict(r) for r in rows]})
        return send(self,404,{"error":"Not found"})
    def do_POST(self):
        path=urlsplit(self.path).path
        try: b=read_json(self)
        except Exception: return send(self,400,{"error":"Invalid JSON"})
        if path=="/v1/auth/register":
            email=(b.get("email") or "").strip().lower(); pw=b.get("password") or ""; username=(b.get("username") or email.split("@")[0]).strip()
            if not email or "@" not in email or len(pw)<6: return send(self,400,{"error":"Invalid email/password"})
            ph,s=hash_pw(pw); uid=secrets.token_hex(12); tok=secrets.token_urlsafe(32)
            try:
                with db() as c: c.execute("INSERT INTO users(id,email,username,password_hash,salt,token,created_at) VALUES(?,?,?,?,?,?,?)",(uid,email,username,ph,s,tok,now()))
            except sqlite3.IntegrityError: return send(self,409,{"error":"Email exists"})
            return send(self,200,{"token":tok,"user":{"id":uid,"email":email,"username":username}})
        if path=="/v1/auth/login":
            email=(b.get("email") or "").strip().lower(); pw=b.get("password") or ""
            with db() as c: r=c.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
            if not r: return send(self,401,{"error":"Invalid credentials"})
            ph,_=hash_pw(pw,r["salt"])
            if not secrets.compare_digest(ph,r["password_hash"]): return send(self,401,{"error":"Invalid credentials"})
            tok=secrets.token_urlsafe(32)
            with db() as c: c.execute("UPDATE users SET token=? WHERE id=?",(tok,r["id"]))
            return send(self,200,{"token":tok,"user":{"id":r["id"],"email":r["email"],"username":r["username"]}})
        if path=="/v1/upload":
            data=b.get("video_base64") or ""
            if "," in data: data=data.split(",",1)[1]
            if not data: return send(self,400,{"error":"video_base64 required"})
            raw=base64.b64decode(data); name=secrets.token_hex(8)+".mp4"; (UPLOADS/name).write_bytes(raw)
            return send(self,200,{"ok":True,"video_url":"/uploads/"+name})
        if path=="/v1/publish":
            u=current_user(self) if True else None
            video_url=(b.get("video_url") or "").strip()
            if not video_url: return send(self,400,{"error":"video_url required"})
            vid=secrets.token_hex(12)
            item={"id":vid,"user_id":(u["id"] if u else ""),"username":(u["username"] if u else b.get("username","guest")),"title":b.get("title",""),"description":b.get("description",""),"video_url":video_url,"created_at":now()}
            with db() as c: c.execute("INSERT INTO videos(id,user_id,username,title,description,video_url,created_at) VALUES(?,?,?,?,?,?,?)",(item["id"],item["user_id"],item["username"],item["title"],item["description"],item["video_url"],item["created_at"]))
            return send(self,200,{"ok":True,"video":item})
        if path=="/v1/comments":
            u=current_user(self) if True else None
            vid=b.get("video_id",""); text=(b.get("text") or "").strip()
            if not vid or not text: return send(self,400,{"error":"video_id and text required"})
            cid=secrets.token_hex(10)
            with db() as c: c.execute("INSERT INTO comments(id,video_id,user_id,username,text,created_at) VALUES(?,?,?,?,?,?)",(cid,vid,(u["id"] if u else ""),(u["username"] if u else "guest"),text,now()))
            return send(self,200,{"ok":True,"id":cid})
        return send(self,404,{"error":"Not found"})

if __name__=="__main__":
    init_db()
    s=ThreadingHTTPServer(("0.0.0.0",PORT),H)
    print(f"{NAME} listening on 0.0.0.0:{PORT}")
    s.serve_forever()
