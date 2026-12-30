#!/usr/bin/env python3
"""
Automated regression & security verification suite for Series 04 Nginx Lab (vm-200:28084 & 28443).
Verifies 8 real Nginx security controls against the live nginx:stable container.
"""

import http.client
import json
import os
import ssl
import urllib.error
import urllib.request

HOST = os.environ.get("LAB_HOST", "192.168.1.200")
HTTP_PORT = int(os.environ.get("LAB_HTTP_PORT", "28084"))
HTTPS_PORT = int(os.environ.get("LAB_HTTPS_PORT", "28443"))


def raw_http(method: str, path: str, headers: dict | None = None) -> tuple[int, dict, str]:
    conn = http.client.HTTPConnection(HOST, HTTP_PORT, timeout=5)
    conn.request(method, path, headers=headers or {})
    resp = conn.getresponse()
    body = resp.read().decode("utf-8", errors="replace")
    hdrs = {k.lower(): v for k, v in resp.getheaders()}
    conn.close()
    return resp.status, hdrs, body


def main():
    results = []

    # 1. server_tokens off (no version number in Server header)
    s1, h1, _ = raw_http("GET", "/health")
    srv = h1.get("server", "")
    results.append(("隐藏 Nginx 版本号 (server_tokens off)", s1 == 200 and srv == "nginx", f"Server: {srv}"))

    # 2. Off-by-Slash fixed on /safe-static/
    s2a, _, b2a = raw_http("GET", "/static../secret.env")
    s2b, _, _ = raw_http("GET", "/safe-static../secret.env")
    results.append(
        (
            "Off-by-Slash 目录穿越防护 (/static 泄露 vs /safe-static/ 拦截)",
            s2a == 200 and "DEMO_LAB_SECRET" in b2a and s2b == 404,
            f"/static..={s2a}, /safe-static..={s2b}",
        )
    )

    # 3. add_header inheritance intact on /v2/api-good
    _, h3a, _ = raw_http("GET", "/v1/api-bad")
    _, h3b, _ = raw_http("GET", "/v2/api-good")
    results.append(
        (
            "add_header 继承坑修复 (全量保留 X-Frame-Options/CSP)",
            "x-frame-options" not in h3a and h3b.get("x-frame-options") == "DENY" and "content-security-policy" in h3b,
            f"/v1缺头={('x-frame-options' not in h3a)}, /v2完整={h3b.get('x-frame-options')}",
        )
    )

    # 4. Spoofed X-Forwarded-For blocked on /v2/admin
    s4a, _, _ = raw_http("GET", "/v1/admin", {"X-Forwarded-For": "127.0.0.1"})
    s4b, _, _ = raw_http("GET", "/v2/admin", {"X-Forwarded-For": "127.0.0.1"})
    results.append(("伪造 X-Forwarded-For 绕过拦截 (/v1放行 vs /v2 403)", s4a == 200 and s4b == 403, f"/v1={s4a}, /v2={s4b}"))

    # 5. CRLF injection blocked on /v2/redirect
    s5, _, _ = raw_http("GET", "/v2/redirect/ok%0d%0aSet-Cookie:%20pwned=1")
    results.append(("CRLF 换行编码跳转拦截 (/v2/redirect)", s5 == 400, f"HTTP {s5}"))

    # 6. CC rate limiting triggers 429 on /v2/login
    codes = [raw_http("GET", "/v2/login")[0] for _ in range(10)]
    results.append(("limit_req 防 CC 突发限流生效 (10连发触发 429)", 200 in codes and 429 in codes, f"200={codes.count(200)}, 429={codes.count(429)}"))

    # 7. Sensitive paths blocked (/.git/HEAD, /.env, /actuator/env, /db.sql.bak)
    sens_codes = [raw_http("GET", p)[0] for p in ("/.git/HEAD", "/.env", "/actuator/env", "/db.sql.bak")]
    results.append(("敏感路径与备份文件全量封锁", all(c == 403 for c in sens_codes), f"状态码={sens_codes}"))

    # 8. TLS 1.3 handshake + HSTS header on HTTPS 28443
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    conn = http.client.HTTPSConnection(HOST, HTTPS_PORT, context=ctx, timeout=5)
    conn.request("GET", "/v2/tls-check")
    resp = conn.getresponse()
    tls_body = json.loads(resp.read().decode("utf-8"))
    tls_hdrs = {k.lower(): v for k, v in resp.getheaders()}
    conn.close()
    results.append(
        (
            "HTTPS TLS 1.3 加密与 HSTS 响应头生效",
            resp.status == 200 and tls_body.get("tls") == "TLSv1.3" and "strict-transport-security" in tls_hdrs,
            f"TLS={tls_body.get('tls')}, HSTS=ON",
        )
    )

    print(f"=== Series 04 ESXi Nginx 网关自动化复测报告 ({HOST}:{HTTP_PORT}/{HTTPS_PORT}) ===")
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
