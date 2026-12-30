#!/usr/bin/env python3
"""
Isolated educational Web security demo server for user's own ESXi lab (vm-200).
Uses Python 3 standard library only (zero third-party installs needed).
Demonstrates vulnerable (/v1/*) vs hardened (/v2/*) endpoints side-by-side.
"""

import html
import ipaddress
import json
import os
import re
import socket
import sqlite3
import urllib.parse
import xml.dom.minidom
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("LAB_HOST", "0.0.0.0")
PORT = int(os.environ.get("LAB_PORT", "28082"))

ALLOWED_EXTS = {".png", ".jpg", ".jpeg"}
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT, price INTEGER, visible INTEGER)"
    )
    cur.executemany(
        "INSERT INTO products (name, category, price, visible) VALUES (?, ?, ?, ?)",
        [
            ("机械键盘 K8", "hardware", 399, 1),
            ("安全开发手册", "book", 89, 1),
            ("内部未发布新品草案", "internal", 9999, 0),
        ],
    )
    conn.commit()
    return conn


DB = init_db()


def is_safe_public_url(raw_url: str) -> tuple[bool, str]:
    parsed = urllib.parse.urlparse(raw_url)
    if parsed.scheme not in ("http", "https"):
        return False, "仅允许 http/https 协议"
    if not parsed.hostname:
        return False, "缺少有效主机名"
    try:
        infos = socket.getaddrinfo(parsed.hostname, parsed.port or 80, type=socket.SOCK_STREAM)
    except socket.gaierror:
        return False, "域名解析失败"
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
        ):
            return False, f"拦截内网/保留地址: {ip}"
    return True, "URL 校验通过"


class LabHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def send_json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, code: int, text: str, csp: bool = False):
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        if csp:
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/health":
            return self.send_json(
                200,
                {
                    "status": "ok",
                    "lab": "xzll-web-sec-lab-02",
                    "host": socket.gethostname(),
                    "bind": f"{HOST}:{PORT}",
                    "endpoints": [
                        "/v1/search?cat=...",
                        "/v2/search?cat=...",
                        "/v1/greet?name=...",
                        "/v2/greet?name=...",
                        "/v1/preview?url=...",
                        "/v2/preview?url=...",
                        "/v1/xml-parse (POST)",
                        "/v2/xml-parse (POST)",
                        "/v1/upload (POST)",
                        "/v2/upload (POST)",
                    ],
                },
            )

        # 1. SQLi demo: string concatenation vs parameterized query
        if parsed.path == "/v1/search":
            cat = qs.get("cat", [""])[0]
            sql = f"SELECT id, name, category, price FROM products WHERE visible = 1 AND category = '{cat}'"
            try:
                rows = DB.execute(sql).fetchall()
                return self.send_json(200, {"version": "v1-unsafe", "executed_sql": sql, "count": len(rows), "items": rows})
            except Exception as exc:
                return self.send_json(500, {"version": "v1-unsafe", "error": str(exc)})

        if parsed.path == "/v2/search":
            cat = qs.get("cat", [""])[0]
            sql = "SELECT id, name, category, price FROM products WHERE visible = 1 AND category = ?"
            rows = DB.execute(sql, (cat,)).fetchall()
            return self.send_json(200, {"version": "v2-parameterized", "count": len(rows), "items": rows})

        # 2. XSS demo: raw reflection vs HTML escaping + CSP
        if parsed.path == "/v1/greet":
            name = qs.get("name", ["guest"])[0]
            return self.send_html(200, f"<div>Hello, {name}</div>", csp=False)

        if parsed.path == "/v2/greet":
            name = qs.get("name", ["guest"])[0]
            safe_name = html.escape(name, quote=True)
            return self.send_html(200, f"<div>Hello, {safe_name}</div>", csp=True)

        # 3. SSRF demo: unchecked URL vs IP-range allowlist check
        if parsed.path == "/v1/preview":
            url = qs.get("url", [""])[0]
            return self.send_json(
                200,
                {
                    "version": "v1-unsafe",
                    "warning": "服务端未校验目标地址，已接受内网地址请求",
                    "requested_url": url,
                    "simulated_fetch": "ACCEPTED_WITHOUT_IP_CHECK",
                },
            )

        if parsed.path == "/v2/preview":
            url = qs.get("url", [""])[0]
            ok, msg = is_safe_public_url(url)
            if not ok:
                return self.send_json(403, {"version": "v2-hardened", "blocked": True, "reason": msg})
            return self.send_json(200, {"version": "v2-hardened", "blocked": False, "reason": msg})

        return self.send_json(404, {"error": "Not Found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)

        # 4. XXE demo: default minidom entity expansion vs DOCTYPE/ENTITY blocked
        if self.path == "/v1/xml-parse":
            try:
                doc = xml.dom.minidom.parseString(raw)
                text = "".join(
                    node.data for node in doc.documentElement.childNodes if node.nodeType == node.TEXT_NODE
                ).strip()
                return self.send_json(200, {"version": "v1-unsafe", "parsed_text": text})
            except Exception as exc:
                return self.send_json(400, {"version": "v1-unsafe", "error": str(exc)})

        if self.path == "/v2/xml-parse":
            if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
                return self.send_json(403, {"version": "v2-hardened", "blocked": True, "reason": "已禁用 DOCTYPE 与外部实体声明"})
            try:
                doc = xml.dom.minidom.parseString(raw)
                text = "".join(
                    node.data for node in doc.documentElement.childNodes if node.nodeType == node.TEXT_NODE
                ).strip()
                return self.send_json(200, {"version": "v2-hardened", "parsed_text": text})
            except Exception as exc:
                return self.send_json(400, {"version": "v2-hardened", "error": str(exc)})

        # 5. File upload demo: substring check vs extension allowlist + magic bytes + random name
        if self.path == "/v1/upload":
            filename = self.headers.get("X-Filename", "unknown.bin")
            if ".png" in filename.lower():
                return self.send_json(
                    200,
                    {
                        "version": "v1-unsafe",
                        "saved_as": f"/uploads/{filename}",
                        "warning": "仅用子串检查且保留原文件名，未校验真实文件头",
                    },
                )
            return self.send_json(400, {"version": "v1-unsafe", "error": "仅支持 png"})

        if self.path == "/v2/upload":
            filename = os.path.basename(self.headers.get("X-Filename", ""))
            _, ext = os.path.splitext(filename.lower())
            if ext not in ALLOWED_EXTS:
                return self.send_json(403, {"version": "v2-hardened", "blocked": True, "reason": f"不允许的扩展名: {ext}"})
            if not (raw.startswith(PNG_MAGIC) or raw.startswith(JPEG_MAGIC)):
                return self.send_json(403, {"version": "v2-hardened", "blocked": True, "reason": "文件头魔数与图片格式不符"})
            safe_id = re.sub(r"[^a-f0-9]", "", os.urandom(8).hex())
            return self.send_json(
                200,
                {
                    "version": "v2-hardened",
                    "blocked": False,
                    "saved_as": f"oss://static-bucket/{safe_id}{ext}",
                },
            )

        return self.send_json(404, {"error": "Not Found"})


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), LabHandler)
    print(f"[Lab] ESXi 靶机已启动 -> http://{HOST}:{PORT} (host={socket.gethostname()})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
