#!/usr/bin/env python3
"""
Isolated educational Web Business-Logic & AuthZ/AuthN security lab for ESXi (vm-200).
Uses Python 3 standard library only (zero third-party dependencies).
Compares vulnerable (/v1/*) vs hardened (/v2/*) endpoints side-by-side:
  1. IDOR & Mass Assignment (AuthZ)
  2. Concurrent Race Condition & Idempotency-Key (Coupon Redeem)
  3. JWT alg:none bypass, strict HS256 allowlist & jti revocation
  4. HMAC-SHA256 Request Signing + Timestamp + One-Time Nonce Anti-Replay
"""

import base64
import hashlib
import hmac
import json
import os
import socket
import sqlite3
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("LAB_HOST", "0.0.0.0")
PORT = int(os.environ.get("LAB_PORT", "28083"))

JWT_SECRET = b"xzll-lab03-strong-hs256-secret-key-2026!"
HMAC_SECRET = b"xzll-lab03-api-hmac-secret-2026!"
ISSUER = "https://auth.okim.internal"
AUDIENCE = "okim-api"

# Simulated login tokens for IDOR / Mass Assignment demos
SESSION_TOKENS = {
    "tok-alice": {"user_id": 1001, "username": "alice", "tenant_id": "tenant-A", "role": "USER"},
    "tok-bob": {"user_id": 1002, "username": "bob", "tenant_id": "tenant-A", "role": "USER"},
    "tok-admin": {"user_id": 9001, "username": "secadmin", "tenant_id": "tenant-A", "role": "ADMIN"},
}

DB_LOCK = threading.Lock()
REVOKED_JTIS: set[str] = set()
USED_NONCES: dict[str, float] = {}
USED_IDEMPOTENCY: set[str] = set()


def b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def b64url_decode(seg: str) -> bytes:
    pad = "=" * (-len(seg) % 4)
    return base64.urlsafe_b64decode(seg + pad)


def sign_jwt_hs256(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h_b64 = b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_b64 = b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    sig = hmac.new(JWT_SECRET, signing_input, hashlib.sha256).digest()
    return f"{h_b64}.{p_b64}.{b64url_encode(sig)}"


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, nickname TEXT, tenant_id TEXT, role TEXT, balance INTEGER)"
    )
    cur.executemany(
        "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)",
        [
            (1001, "alice", "爱丽丝", "tenant-A", "USER", 100),
            (1002, "bob", "鲍勃", "tenant-A", "USER", 500),
            (2001, "carol", "卡罗尔", "tenant-B", "USER", 999),
        ],
    )
    cur.execute(
        "CREATE TABLE orders (id INTEGER PRIMARY KEY, owner_id INTEGER, tenant_id TEXT, item TEXT, amount INTEGER, status TEXT)"
    )
    cur.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)",
        [
            (5001, 1001, "tenant-A", "机械键盘 K8", 399, "PAID"),
            (5002, 1002, "tenant-A", "企业大单-核心采购", 89000, "PAID"),
            (5003, 2001, "tenant-B", "B租户机密合同单", 120000, "PAID"),
        ],
    )
    cur.execute(
        "CREATE TABLE coupons (code TEXT PRIMARY KEY, stock INTEGER, discount INTEGER)"
    )
    cur.execute("INSERT INTO coupons VALUES ('VIP100', 1, 100)")
    conn.commit()
    return conn


DB = init_db()


def reset_lab_state():
    with DB_LOCK:
        DB.execute("UPDATE users SET nickname='爱丽丝', role='USER', balance=100 WHERE id=1001")
        DB.execute("UPDATE coupons SET stock=1 WHERE code='VIP100'")
        DB.commit()
        USED_NONCES.clear()
        USED_IDEMPOTENCY.clear()
        REVOKED_JTIS.clear()


class Lab03Handler(BaseHTTPRequestHandler):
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

    def current_user(self):
        tok = self.headers.get("X-Auth-Token", "")
        return SESSION_TOKENS.get(tok)

    def read_json_body(self) -> tuple[bytes, dict]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            data = {}
        return raw, data

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/health":
            return self.send_json(
                200,
                {
                    "status": "ok",
                    "lab": "xzll-web-logic-lab-03",
                    "host": socket.gethostname(),
                    "bind": f"{HOST}:{PORT}",
                    "endpoints": [
                        "GET  /v1/orders?id=...  vs  /v2/orders?id=... (IDOR)",
                        "PUT  /v1/profile        vs  /v2/profile (Mass Assignment)",
                        "POST /v1/coupon/redeem  vs  /v2/coupon/redeem (Race Condition)",
                        "GET  /v1/jwt/admin      vs  /v2/jwt/admin (JWT alg:none & jti)",
                        "POST /v1/pay/submit     vs  /v2/pay/submit (HMAC + Nonce)",
                    ],
                },
            )

        # 1. IDOR demo: missing ownership/tenant check vs strict WHERE owner_id & tenant_id
        if parsed.path in ("/v1/orders", "/v2/orders"):
            user = self.current_user()
            if not user:
                return self.send_json(401, {"error": "未登录，请携带 X-Auth-Token"})
            oid = int(qs.get("id", ["0"])[0])
            with DB_LOCK:
                if parsed.path == "/v1/orders":
                    row = DB.execute(
                        "SELECT id, owner_id, tenant_id, item, amount, status FROM orders WHERE id = ?",
                        (oid,),
                    ).fetchone()
                    if not row:
                        return self.send_json(404, {"version": "v1-unsafe", "error": "订单不存在"})
                    return self.send_json(
                        200,
                        {
                            "version": "v1-unsafe",
                            "warning": "仅校验了登录态，未校验订单归属人与租户！",
                            "caller": user["username"],
                            "order": {
                                "id": row[0],
                                "owner_id": row[1],
                                "tenant_id": row[2],
                                "item": row[3],
                                "amount": row[4],
                                "status": row[5],
                            },
                        },
                    )
                else:
                    row = DB.execute(
                        "SELECT id, owner_id, tenant_id, item, amount, status FROM orders WHERE id = ? AND owner_id = ? AND tenant_id = ?",
                        (oid, user["user_id"], user["tenant_id"]),
                    ).fetchone()
                    if not row:
                        return self.send_json(
                            403,
                            {
                                "version": "v2-hardened",
                                "blocked": True,
                                "reason": f"拒绝越权访问：订单 {oid} 不属于当前用户 {user['username']} ({user['tenant_id']})",
                            },
                        )
                    return self.send_json(
                        200,
                        {
                            "version": "v2-hardened",
                            "order": {
                                "id": row[0],
                                "owner_id": row[1],
                                "tenant_id": row[2],
                                "item": row[3],
                                "amount": row[4],
                                "status": row[5],
                            },
                        },
                    )

        # 3. JWT demo: issue legitimate demo token
        if parsed.path == "/v2/jwt/issue":
            role = qs.get("role", ["ADMIN"])[0]
            jti = qs.get("jti", [f"jti-{int(time.time())}"])[0]
            now = int(time.time())
            tok = sign_jwt_hs256(
                {
                    "sub": "secadmin",
                    "role": role,
                    "iss": ISSUER,
                    "aud": AUDIENCE,
                    "jti": jti,
                    "iat": now,
                    "exp": now + 900,
                }
            )
            return self.send_json(200, {"token": tok, "jti": jti})

        # 3. JWT verification demo
        if parsed.path in ("/v1/jwt/admin", "/v2/jwt/admin"):
            auth = self.headers.get("Authorization", "")
            if not auth.startswith("Bearer "):
                return self.send_json(401, {"error": "缺少 Bearer Token"})
            token = auth[7:].strip()
            parts = token.split(".")
            if len(parts) != 3:
                return self.send_json(401, {"error": "JWT 格式非法"})
            try:
                header = json.loads(b64url_decode(parts[0]).decode("utf-8"))
                payload = json.loads(b64url_decode(parts[1]).decode("utf-8"))
            except Exception:
                return self.send_json(401, {"error": "JWT Base64 解析失败"})

            alg = str(header.get("alg", ""))

            if parsed.path == "/v1/jwt/admin":
                # Vulnerable: blindly trusts alg header including "none"
                if alg.lower() != "none":
                    expected = b64url_encode(
                        hmac.new(JWT_SECRET, f"{parts[0]}.{parts[1]}".encode("ascii"), hashlib.sha256).digest()
                    )
                    if not hmac.compare_digest(expected, parts[2]):
                        return self.send_json(401, {"version": "v1-unsafe", "error": "签名失败"})
                if payload.get("role") == "ADMIN":
                    return self.send_json(
                        200,
                        {
                            "version": "v1-unsafe",
                            "warning": f"服务端盲信 Header alg={alg}，已放行伪造超管请求！",
                            "sub": payload.get("sub"),
                            "role": payload.get("role"),
                        },
                    )
                return self.send_json(403, {"version": "v1-unsafe", "error": "非管理员"})

            # Hardened /v2/jwt/admin: strict HS256 allowlist + exp/iss/aud + Redis/memory jti blacklist
            if alg != "HS256":
                return self.send_json(
                    401,
                    {"version": "v2-hardened", "blocked": True, "reason": f"拒绝非法签名算法 alg={alg}（仅允许 HS256）"},
                )
            expected = b64url_encode(
                hmac.new(JWT_SECRET, f"{parts[0]}.{parts[1]}".encode("ascii"), hashlib.sha256).digest()
            )
            if not hmac.compare_digest(expected, parts[2]):
                return self.send_json(
                    401, {"version": "v2-hardened", "blocked": True, "reason": "JWT 签名校验失败"}
                )
            now = int(time.time())
            if payload.get("exp", 0) < now - 30:
                return self.send_json(401, {"version": "v2-hardened", "blocked": True, "reason": "令牌已过期"})
            if payload.get("iss") != ISSUER or payload.get("aud") != AUDIENCE:
                return self.send_json(
                    401, {"version": "v2-hardened", "blocked": True, "reason": "iss 或 aud 不匹配"}
                )
            jti = payload.get("jti", "")
            with DB_LOCK:
                if not jti or jti in REVOKED_JTIS:
                    return self.send_json(
                        401,
                        {"version": "v2-hardened", "blocked": True, "reason": f"令牌已被吊销（jti={jti} 命中黑名单）"},
                    )
            if payload.get("role") != "ADMIN":
                return self.send_json(403, {"version": "v2-hardened", "blocked": True, "reason": "权限不足"})
            return self.send_json(
                200,
                {
                    "version": "v2-hardened",
                    "verified": True,
                    "sub": payload.get("sub"),
                    "role": payload.get("role"),
                    "jti": jti,
                },
            )

        if parsed.path == "/lab/coupon-status":
            with DB_LOCK:
                row = DB.execute("SELECT code, stock, discount FROM coupons WHERE code='VIP100'").fetchone()
            return self.send_json(200, {"code": row[0], "stock": row[1], "discount": row[2]})

        return self.send_json(404, {"error": "Not Found"})

    def do_PUT(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("/v1/profile", "/v2/profile"):
            user = self.current_user()
            if not user:
                return self.send_json(401, {"error": "未登录"})
            _, data = self.read_json_body()
            with DB_LOCK:
                if parsed.path == "/v1/profile":
                    # Vulnerable Mass Assignment: blindly writes role & balance from request body
                    nickname = data.get("nickname", user["username"])
                    role = data.get("role", user["role"])
                    balance = int(data.get("balance", 100))
                    DB.execute(
                        "UPDATE users SET nickname=?, role=?, balance=? WHERE id=?",
                        (nickname, role, balance, user["user_id"]),
                    )
                    DB.commit()
                    row = DB.execute(
                        "SELECT id, username, nickname, role, balance FROM users WHERE id=?", (user["user_id"],)
                    ).fetchone()
                    return self.send_json(
                        200,
                        {
                            "version": "v1-unsafe",
                            "warning": "发生 Mass Assignment 批量赋值！非法字段 role/balance 已写入数据库",
                            "user": {
                                "id": row[0],
                                "username": row[1],
                                "nickname": row[2],
                                "role": row[3],
                                "balance": row[4],
                            },
                        },
                    )
                else:
                    # Hardened: strict DTO allowlist (only nickname allowed)
                    forbidden = [k for k in data.keys() if k not in ("nickname",)]
                    if forbidden:
                        return self.send_json(
                            403,
                            {
                                "version": "v2-hardened",
                                "blocked": True,
                                "reason": f"DTO 白名单拦截非法修改字段: {forbidden}",
                            },
                        )
                    nickname = str(data.get("nickname", "爱丽丝"))[:32]
                    DB.execute("UPDATE users SET nickname=? WHERE id=?", (nickname, user["user_id"]))
                    DB.commit()
                    row = DB.execute(
                        "SELECT id, username, nickname, role, balance FROM users WHERE id=?", (user["user_id"],)
                    ).fetchone()
                    return self.send_json(
                        200,
                        {
                            "version": "v2-hardened",
                            "user": {
                                "id": row[0],
                                "username": row[1],
                                "nickname": row[2],
                                "role": row[3],
                                "balance": row[4],
                            },
                        },
                    )
        return self.send_json(404, {"error": "Not Found"})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        raw, data = self.read_json_body()

        if parsed.path == "/lab/reset":
            reset_lab_state()
            return self.send_json(200, {"reset": True, "coupon_stock": 1})

        # 2. Race Condition demo: check-then-act without lock vs atomic conditional UPDATE + Idempotency-Key
        if parsed.path == "/v1/coupon/redeem":
            code = data.get("code", "VIP100")
            with DB_LOCK:
                row = DB.execute("SELECT stock FROM coupons WHERE code=?", (code,)).fetchone()
            stock = row[0] if row else 0
            if stock <= 0:
                return self.send_json(409, {"version": "v1-unsafe", "redeemed": False, "reason": "库存已空"})
            # Deliberate race window simulating RPC / business check outside transaction lock
            time.sleep(0.08)
            with DB_LOCK:
                DB.execute("UPDATE coupons SET stock = stock - 1 WHERE code=?", (code,))
                DB.commit()
                new_stock = DB.execute("SELECT stock FROM coupons WHERE code=?", (code,)).fetchone()[0]
            return self.send_json(
                200,
                {"version": "v1-unsafe", "redeemed": True, "remaining_stock": new_stock},
            )

        if parsed.path == "/v2/coupon/redeem":
            code = data.get("code", "VIP100")
            idem_key = self.headers.get("Idempotency-Key", "").strip()
            if not idem_key:
                return self.send_json(
                    400, {"version": "v2-hardened", "blocked": True, "reason": "缺少 Idempotency-Key 幂等头"}
                )
            with DB_LOCK:
                if idem_key in USED_IDEMPOTENCY:
                    return self.send_json(
                        409,
                        {"version": "v2-hardened", "blocked": True, "reason": f"重复幂等键被拦截: {idem_key}"},
                    )
                USED_IDEMPOTENCY.add(idem_key)
                cur = DB.execute(
                    "UPDATE coupons SET stock = stock - 1 WHERE code = ? AND stock > 0", (code,)
                )
                DB.commit()
                if cur.rowcount != 1:
                    return self.send_json(
                        409,
                        {"version": "v2-hardened", "blocked": True, "reason": "原子条件扣减失败：优惠券库存不足"},
                    )
                new_stock = DB.execute("SELECT stock FROM coupons WHERE code=?", (code,)).fetchone()[0]
            return self.send_json(
                200,
                {
                    "version": "v2-hardened",
                    "redeemed": True,
                    "idempotency_key": idem_key,
                    "remaining_stock": new_stock,
                },
            )

        # 3. Revoke JWT jti
        if parsed.path == "/v2/jwt/revoke":
            jti = data.get("jti", "")
            with DB_LOCK:
                if jti:
                    REVOKED_JTIS.add(jti)
            return self.send_json(200, {"revoked": True, "jti": jti})

        # 4. Signed payload + Timestamp + One-Time Nonce anti-replay
        if parsed.path == "/v1/pay/submit":
            return self.send_json(
                200,
                {
                    "version": "v1-unsafe",
                    "warning": "无签名无防重放，已按前端传入金额受理！",
                    "order_id": data.get("order_id"),
                    "accepted_amount": data.get("amount"),
                },
            )

        if parsed.path == "/v2/pay/submit":
            ts_str = self.headers.get("X-Timestamp", "")
            nonce = self.headers.get("X-Nonce", "")
            client_sign = self.headers.get("X-Sign", "")
            if not (ts_str and nonce and client_sign):
                return self.send_json(
                    401,
                    {"version": "v2-hardened", "blocked": True, "reason": "缺少 X-Timestamp / X-Nonce / X-Sign"},
                )
            try:
                ts_ms = int(ts_str)
            except ValueError:
                return self.send_json(401, {"version": "v2-hardened", "blocked": True, "reason": "时间戳格式非法"})
            now_ms = int(time.time() * 1000)
            if abs(now_ms - ts_ms) > 60_000:
                return self.send_json(
                    401, {"version": "v2-hardened", "blocked": True, "reason": "请求时间戳超出 ±60s 允许窗口"}
                )
            with DB_LOCK:
                if nonce in USED_NONCES:
                    return self.send_json(
                        409,
                        {"version": "v2-hardened", "blocked": True, "reason": f"检测到重复 Nonce 重放攻击: {nonce}"},
                    )
                USED_NONCES[nonce] = time.time()

            body_str = raw.decode("utf-8")
            to_sign = f"{parsed.path}|{body_str}|{ts_str}|{nonce}".encode("utf-8")
            expected = hmac.new(HMAC_SECRET, to_sign, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, client_sign.lower()):
                return self.send_json(
                    401,
                    {"version": "v2-hardened", "blocked": True, "reason": "HMAC-SHA256 验签失败（报文疑似被篡改）"},
                )
            # Server-side price verification against DB
            oid = data.get("order_id")
            with DB_LOCK:
                row = DB.execute("SELECT amount FROM orders WHERE id=?", (oid,)).fetchone()
            if not row or row[0] != data.get("amount"):
                return self.send_json(
                    400,
                    {
                        "version": "v2-hardened",
                        "blocked": True,
                        "reason": f"服务端金额核对失败：应付 {row[0] if row else '未知'}，传入 {data.get('amount')}",
                    },
                )
            return self.send_json(
                200,
                {
                    "version": "v2-hardened",
                    "verified": True,
                    "order_id": oid,
                    "paid_amount": row[0],
                    "nonce": nonce,
                },
            )

        return self.send_json(404, {"error": "Not Found"})


class LargeQueueThreadingHTTPServer(ThreadingHTTPServer):
    request_queue_size = 64
    allow_reuse_address = True


if __name__ == "__main__":
    server = LargeQueueThreadingHTTPServer((HOST, PORT), Lab03Handler)
    print(f"[Lab-03] ESXi 业务逻辑靶机已启动 -> http://{HOST}:{PORT} (host={socket.gethostname()})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
