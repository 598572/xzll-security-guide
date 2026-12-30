#!/usr/bin/env python3
"""
Series 07 Lab: Lightweight Git Secret Guard (Staged pre-commit + Full Commit History Scanner)
Zero third-party dependencies — works in pre-commit hooks and CI gates alongside Gitleaks.
"""
import re
import subprocess
import sys

RULES = [
    ("AlibabaCloud-AccessKeyID", re.compile(r"\bLTAI[0-9A-Za-z]{16,24}\b")),
    ("AWS-AccessKeyID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub-PAT", re.compile(r"\bgh[pousr]_[0-9A-Za-z]{20,}\b")),
    ("PrivateKey-Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Hardcoded-DB-Password", re.compile(r"(?i)(?:password|passwd|secret|access[_-]?key[_-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9!@#$%^&*_+\-=]{12,}['\"]?")),
]


def scan_text(text: str, source: str) -> list[tuple[str, str, int, str]]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if "gitleaks:allow" in line or "sec-allow-demo-placeholder" in line:
            continue
        for rule_name, pattern in RULES:
            m = pattern.search(line)
            if m:
                val = m.group(0)
                masked = val[:8] + "***" + val[-4:] if len(val) > 14 else val[:4] + "***"
                findings.append((rule_name, source, lineno, masked))
    return findings


def scan_staged(repo_dir: str) -> list[tuple[str, str, int, str]]:
    diff = subprocess.check_output(
        ["git", "-C", repo_dir, "diff", "--cached", "-U0", "--no-color"],
        text=True,
        errors="replace",
    )
    findings = []
    cur_file = "<unknown>"
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            cur_file = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            findings.extend(scan_text(line[1:], f"staged:{cur_file}"))
    return findings


def scan_history(repo_dir: str) -> list[tuple[str, str, int, str]]:
    commits = subprocess.check_output(
        ["git", "-C", repo_dir, "rev-list", "--all"],
        text=True,
    ).splitlines()
    findings = []
    for sha in commits:
        patch = subprocess.check_output(
            ["git", "-C", repo_dir, "show", "--no-color", "--format=", sha],
            text=True,
            errors="replace",
        )
        cur_file = "<unknown>"
        for line in patch.splitlines():
            if line.startswith("+++ b/"):
                cur_file = line[6:]
            elif line.startswith("+") and not line.startswith("+++"):
                for r, _, _, masked in scan_text(line[1:], cur_file):
                    findings.append((r, f"commit:{sha[:7]}:{cur_file}", 0, masked))
    return findings


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "--staged"
    repo = sys.argv[2] if len(sys.argv) > 2 else "."
    findings = scan_history(repo) if mode == "--history" else scan_staged(repo)
    if not findings:
        print(f"[PASS] Git 密钥门禁检查通过 ({mode})，未发现高危凭据。")
        return 0
    print(f"[BLOCK] 拦截到 {len(findings)} 处疑似明文密钥/私钥 ({mode})：")
    for rule, src, _, masked in findings:
        print(f"  - [{rule}] 位置={src}  命中片段={masked}")
    print("  -> 处理建议：立即移除硬编码，改用环境变量/KMS/Secrets Manager；若已推送远端必须立刻吊销并轮换凭据！")
    return 1


if __name__ == "__main__":
    sys.exit(main())
