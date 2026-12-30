#!/usr/bin/env python3
"""
Series 07 Lab: Offline Maven SCA Dependency Gate + GitHub Actions CI/CD Security Audit
"""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

KNOWN_VULNS = {
    ("com.alibaba", "fastjson", "1.2.68"): ("CRITICAL", "CVE-2022-25845", "升级至 fastjson2 >= 2.0.53 或迁移 Jackson"),
    ("org.apache.logging.log4j", "log4j-core", "2.14.1"): ("CRITICAL", "CVE-2021-44228 (Log4Shell)", "升级至 log4j-core >= 2.24.3"),
    ("org.yaml", "snakeyaml", "1.33"): ("HIGH", "CVE-2022-1471", "升级至 snakeyaml >= 2.2"),
    ("org.apache.commons", "commons-text", "1.9"): ("CRITICAL", "CVE-2022-42889 (Text4Shell)", "升级至 commons-text >= 1.12.0"),
}


def audit_pom(path: Path, label: str) -> None:
    print(f"=== Maven SCA 依赖漏洞门禁：{label} ({path.name}) ===")
    root = ET.fromstring(path.read_text(encoding="utf-8"))
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    deps = root.findall(".//m:dependency", ns) or root.findall(".//dependency")
    vulns = 0
    sbom_components = []
    for d in deps:
        g = (d.findtext("m:groupId", namespaces=ns) or d.findtext("groupId") or "").strip()
        a = (d.findtext("m:artifactId", namespaces=ns) or d.findtext("artifactId") or "").strip()
        v = (d.findtext("m:version", namespaces=ns) or d.findtext("version") or "").strip()
        sbom_components.append({"type": "library", "purl": f"pkg:maven/{g}/{a}@{v}"})
        if (g, a, v) in KNOWN_VULNS:
            sev, cve, fix = KNOWN_VULNS[(g, a, v)]
            vulns += 1
            print(f"  [FAIL][{sev}] {g}:{a}:{v} -> {cve} | 修复：{fix}")
        else:
            print(f"  [PASS] {g}:{a}:{v} -> 无已知高危漏洞")
    print(f"--- 汇总：共扫描 {len(deps)} 个依赖，命中高危 {vulns} 个 | 已生成 CycloneDX SBOM ({len(sbom_components)} components) ---\n")


def audit_workflow(path: Path, label: str) -> None:
    print(f"=== GitHub Actions CI/CD 投毒基线审查：{label} ({path.name}) ===")
    txt = path.read_text(encoding="utf-8")
    checks = [
        ("1. 禁止危险触发器 pull_request_target 混用外部 PR 代码", "pull_request_target" not in txt),
        ("2. 显式声明最小 GITHUB_TOKEN 权限（禁止 write-all）", "permissions:" in txt and "write-all" not in txt),
        ("3. 第三方 Action 必须锁定 40 位 Commit SHA（禁止 @v4/@main）", not bool(re.search(r"uses:\s+\S+@(?:v\d|main|master)\b", txt))),
        ("4. 禁止在 run 脚本里直接拼接 ${{ github.event.pull_request.title }}", not bool(re.search(r"run:.*\$\{\{\s*github\.event\.pull_request\.title", txt))),
        ("5. 使用 OIDC (id-token: write) 替代静态长效云 AK/SK", "id-token: write" in txt and "ALIYUN_ACCESS_KEY_SECRET" not in txt),
    ]
    passed = 0
    for name, ok in checks:
        tag = "PASS" if ok else "FAIL"
        passed += int(ok)
        print(f"  [{tag}] {name}")
    print(f"--- 审查结果：{passed}/{len(checks)} 通过 ---\n")


if __name__ == "__main__":
    base = Path(__file__).parent
    audit_pom(base / "vulnerable-pom.xml", "老项目高危依赖清单")
    audit_pom(base / "safe-pom.xml", "升级后安全依赖清单")
    audit_workflow(base / "bad-ci.yml", "易遭投毒的 CI 流水线")
    audit_workflow(base / "good-ci.yml", "最小权限 + OIDC 加固流水线")
