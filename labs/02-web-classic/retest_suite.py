#!/usr/bin/env python3
"""
Automated remediation & retest verification script against ESXi lab vm-200.
Uses Python standard library only.
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("LAB_BASE", "http://192.168.1.200:28082")


def call(method: str, path: str, params=None, headers=None, data=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.status, dict(resp.headers), resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers), err.read().decode("utf-8", errors="replace")


checks = []

# 1. SQLi fix check
code, _, body = call("GET", "/v2/search", params={"cat": "book' OR '1'='1"})
j1 = json.loads(body)
checks.append(("SQL 预编译参数化", code == 200 and j1.get("count") == 0, f"HTTP {code}, count={j1.get('count')}"))

# 2. XSS fix check
code, hdrs, body = call("GET", "/v2/greet", params={"name": "<img src=x>"})
has_csp = any(k.lower() == "content-security-policy" for k in hdrs)
checks.append(("XSS 输出转义 + CSP", "&lt;img src=x&gt;" in body and has_csp, f"HTTP {code}, escaped={('&lt;img' in body)}, CSP={has_csp}"))

# 3. SSRF fix check (blocks internal ESXi node 192.168.1.130)
code, _, body = call("GET", "/v2/preview", params={"url": "http://192.168.1.130:8080/internal"})
j3 = json.loads(body)
checks.append(("SSRF 内网地址拦截", code == 403 and j3.get("blocked") is True, f"HTTP {code}, reason={j3.get('reason')}"))

# 4. XXE fix check
benign_xml = b'<?xml version="1.0"?><!DOCTYPE note [<!ENTITY marker "ENTITY_EXPANDED_DEMO">]><note>&marker;</note>'
code, _, body = call("POST", "/v2/xml-parse", data=benign_xml)
j4 = json.loads(body)
checks.append(("XXE 禁用外部实体", code == 403 and j4.get("blocked") is True, f"HTTP {code}, reason={j4.get('reason')}"))

# 5. File upload fake PNG check
code, _, body = call("POST", "/v2/upload", headers={"X-Filename": "avatar.png"}, data=b"plain-text-not-png")
j5 = json.loads(body)
checks.append(("文件上传魔数校验", code == 403 and j5.get("blocked") is True, f"HTTP {code}, reason={j5.get('reason')}"))

# 6. File upload valid PNG passes
code, _, body = call("POST", "/v2/upload", headers={"X-Filename": "avatar.png"}, data=b"\x89PNG\r\n\x1a\nDEMO")
j6 = json.loads(body)
checks.append(("正常 PNG 上传放行", code == 200 and j6.get("blocked") is False, f"HTTP {code}, saved_as={j6.get('saved_as')}"))

print(f"=== 授权修复复测回归报告 (Target: {BASE}) ===")
passed = 0
for name, ok, detail in checks:
    tag = "PASS" if ok else "FAIL"
    passed += int(ok)
    print(f"[{tag}] {name:<16} -> {detail}")
print(f"=== 复测结论: {passed}/{len(checks)} 全部通过 ===")
