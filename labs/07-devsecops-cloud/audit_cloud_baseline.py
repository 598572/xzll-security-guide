#!/usr/bin/env python3
"""
Series 07 Lab: Public Cloud Configuration Security Baseline Audit (OSS/S3 + IAM/RAM + SecurityGroup)
"""
import json
from pathlib import Path

SENSITIVE_PORTS = {22, 3306, 5432, 6379, 9200, 27017}


def audit_cloud(cfg_path: Path, label: str) -> None:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    print(f"=== 公有云安全基线体检：{label} ({cfg_path.name}) ===")

    bucket = cfg["object_storage"]
    iam = cfg["iam_policy"]
    ak = cfg["access_key"]
    sg_rules = cfg["security_group_ingress"]
    audit = cfg["audit_logging"]

    wildcard_admin = any(
        s.get("Effect") == "Allow"
        and ("*" in s.get("Action", []) or s.get("Action") == "*")
        and ("*" in s.get("Resource", []) or s.get("Resource") == "*")
        for s in iam.get("Statement", [])
    )
    exposed_ports = sorted({
        r["port"] for r in sg_rules
        if r.get("cidr") in ("0.0.0.0/0", "::/0") and r.get("port") in SENSITIVE_PORTS
    })

    checks = [
        ("1. 存储桶 ACL 禁止公共读写（必须 private）", bucket.get("acl") == "private", f"当前 ACL={bucket.get('acl')}"),
        ("2. 存储桶开启 Block Public Access 公共访问总开关", bucket.get("block_public_access") is True, f"BlockPublicAccess={bucket.get('block_public_access')}"),
        ("3. 存储桶开启服务端加密（SSE-KMS）与强制 HTTPS", bucket.get("sse_kms") is True and bucket.get("https_only") is True, f"KMS={bucket.get('sse_kms')}, HTTPS={bucket.get('https_only')}"),
        ("4. 禁止给业务 IAM/RAM 账号授予 Action:* + Resource:* 超管权限", not wildcard_admin, "存在全通配超管策略" if wildcard_admin else "已收窄到单桶前缀"),
        ("5. 主账号/运维账号开启 MFA 且禁止使用永久根 AK", ak.get("root_ak_disabled") is True and ak.get("mfa_enabled") is True, f"RootAK禁用={ak.get('root_ak_disabled')}, MFA={ak.get('mfa_enabled')}"),
        ("6. 业务访问优先使用 STS 短期令牌（或 AK 轮换周期 <= 90 天）", ak.get("use_sts_role") is True or ak.get("age_days", 999) <= 90, f"STS={ak.get('use_sts_role')}, AK账龄={ak.get('age_days')}天"),
        ("7. 云安全组禁止对 0.0.0.0/0 暴露 22/3306/6379/9200 等管理与数据端口", not exposed_ports, f"暴露高危端口={exposed_ports}" if exposed_ports else "全部限内网/堡垒机白名单"),
        ("8. 开启 ActionTrail/CloudTrail 操作审计并异地防篡改留存 >= 180 天", audit.get("enabled") is True and audit.get("retention_days", 0) >= 180, f"开启={audit.get('enabled')}, 留存={audit.get('retention_days')}天"),
    ]

    passed = 0
    for title, ok, detail in checks:
        passed += int(ok)
        print(f"  [{'PASS' if ok else 'FAIL'}] {title} -> {detail}")
    print(f"=== 体检结果：{passed}/{len(checks)} 通过 ===\n")


if __name__ == "__main__":
    base = Path(__file__).parent
    audit_cloud(base / "bad-cloud-config.json", "典型裸奔云账号配置")
    audit_cloud(base / "good-cloud-config.json", "最小权限加固后配置")
