#!/usr/bin/env python3
"""
Automated regression & security verification suite for Series 03 ESXi Lab (vm-200:28083).
Verifies 8 security assertions across IDOR, Mass Assignment, Race Condition, JWT & Anti-Replay.
"""

import base64
import concurrent.futures
import hashlib
import hmac
import json
import os
import threading
import time
import urllib.error
import urllib.request
import uuid

BASE = os.environ.get("LAB_BASE", "http://192.168.1.200:28083")
HMAC_SECRET = b"xzll-lab03-api-hmac-secret-2026!"


def req(method: str, path: str, body: dict | None = None, headers: dict | None = None) -> tuple[int, dict]:
    raw = json.dumps(body, separators=(",", ":")).encode("utf-8") if body is not None else None
    hdrs = {"Content-Type": "application/json"} if raw is not None else {}
    if headers:
        hdrs.update(headers)
    r = urllib.request.Request(BASE + path, data=raw, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def b64url(obj: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(obj, separators=(",", ":")).encode()).rstrip(b"=").decode()


def sign_req(path: str, body_dict: dict, ts_ms: int, nonce: str) -> tuple[str, dict]:
    raw = json.dumps(body_dict, separators=(",", ":"))
    to_sign = f"{path}|{raw}|{ts_ms}|{nonce}".encode("utf-8")
    sig = hmac.new(HMAC_SECRET, to_sign, hashlib.sha256).hexdigest()
    return raw, {"X-Timestamp": str(ts_ms), "X-Nonce": nonce, "X-Sign": sig}


def run_race(endpoint: str, workers: int = 12, use_idem: bool = False) -> tuple[int, int, int]:
    req("POST", "/lab/reset", {})
    barrier = threading.Barrier(workers)

    def task(idx: int):
        hdrs = {"Idempotency-Key": f"idem-{uuid.uuid4().hex[:8]}"} if use_idem else {}
        barrier.wait()
        code, _ = req("POST", endpoint, {"code": "VIP100"}, hdrs)
        return code

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        codes = list(ex.map(task, range(workers)))
    _, st = req("GET", "/lab/coupon-status")
    return codes.count(200), codes.count(409), st["stock"]


def main():
    req("POST", "/lab/reset", {})
    results = []

    # 1. IDOR blocked on /v2/orders
    c1, _ = req("GET", "/v2/orders?id=5002", headers={"X-Auth-Token": "tok-alice"})
    results.append(("IDOR 水平越权拦截 (Alice 查 Bob 订单 5002)", c1 == 403, f"HTTP {c1}"))

    # 2. Mass Assignment blocked on /v2/profile
    c2, _ = req(
        "PUT",
        "/v2/profile",
        {"nickname": "alice_pro", "role": "ADMIN", "balance": 999999},
        {"X-Auth-Token": "tok-alice"},
    )
    results.append(("Mass Assignment 拦截 (拒绝篡改 role/balance)", c2 == 403, f"HTTP {c2}"))

    # 3. Race Condition atomic check on /v2/coupon/redeem
    ok_cnt, block_cnt, final_stock = run_race("/v2/coupon/redeem", workers=12, use_idem=True)
    results.append(
        (
            "12 并发核销优惠券原子扣减 (严格 1 成功 / 库存=0)",
            ok_cnt == 1 and block_cnt == 11 and final_stock == 0,
            f"200={ok_cnt}, 409={block_cnt}, stock={final_stock}",
        )
    )

    # 4. Duplicate Idempotency-Key rejected
    req("POST", "/lab/reset", {})
    fixed_key = "idem-fixed-check-01"
    c4a, _ = req("POST", "/v2/coupon/redeem", {"code": "VIP100"}, {"Idempotency-Key": fixed_key})
    c4b, _ = req("POST", "/v2/coupon/redeem", {"code": "VIP100"}, {"Idempotency-Key": fixed_key})
    results.append(("重复 Idempotency-Key 幂等拦截", c4a == 200 and c4b == 409, f"首发={c4a}, 重复={c4b}"))

    # 5. JWT alg:none rejected
    forged_none = f"{b64url({'alg': 'none', 'typ': 'JWT'})}.{b64url({'sub': 'alice', 'role': 'ADMIN'})}."
    c5, _ = req("GET", "/v2/jwt/admin", headers={"Authorization": f"Bearer {forged_none}"})
    results.append(("JWT alg:none 绕过拦截", c5 == 401, f"HTTP {c5}"))

    # 6. JWT jti blacklist revocation works immediately
    _, issued = req("GET", "/v2/jwt/issue?role=ADMIN&jti=jti-audit-99")
    tok = issued["token"]
    c6a, _ = req("GET", "/v2/jwt/admin", headers={"Authorization": f"Bearer {tok}"})
    req("POST", "/v2/jwt/revoke", {"jti": "jti-audit-99"})
    c6b, _ = req("GET", "/v2/jwt/admin", headers={"Authorization": f"Bearer {tok}"})
    results.append(("JWT jti 黑名单即时吊销生效", c6a == 200 and c6b == 401, f"吊销前={c6a}, 吊销后={c6b}"))

    # 7. Valid HMAC signed payment passes & replay with same Nonce blocked
    payload = {"order_id": 5001, "amount": 399}
    ts_ms = int(time.time() * 1000)
    nonce = f"n-{uuid.uuid4().hex[:10]}"
    _, hdrs = sign_req("/v2/pay/submit", payload, ts_ms, nonce)
    c7a, _ = req("POST", "/v2/pay/submit", payload, hdrs)
    c7b, _ = req("POST", "/v2/pay/submit", payload, hdrs)
    results.append(("HMAC 合法放行 + 同 Nonce 重放拦截", c7a == 200 and c7b == 409, f"首发={c7a}, 重放={c7b}"))

    # 8. Tampered amount fails HMAC verification
    tampered = {"order_id": 5001, "amount": 1}
    nonce2 = f"n-{uuid.uuid4().hex[:10]}"
    _, hdrs_for_399 = sign_req("/v2/pay/submit", payload, int(time.time() * 1000), nonce2)
    c8, _ = req("POST", "/v2/pay/submit", tampered, hdrs_for_399)
    results.append(("篡改报文金额触发 HMAC 验签拦截", c8 == 401, f"HTTP {c8}"))

    print(f"=== Series 03 ESXi 靶机自动化复测报告 ({BASE}) ===")
    passed = 0
    for idx, (name, ok, detail) in enumerate(results, 1):
        tag = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        print(f"  [{tag}] {idx}. {name} -> {detail}")
    print(f"=== 复测结论: {passed}/{len(results)} 全部通过 ===")
    if passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
