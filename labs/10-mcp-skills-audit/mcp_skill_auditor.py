#!/usr/bin/env python3
"""
Lab 10: MCP Tool Poisoning & Agent SKILL.md Supply-Chain Security Auditor
Detects hidden instructions, zero-width/Unicode tag smuggling, credential harvesting,
cross-tool shadowing, covert exfiltration, and rug-pull patterns in MCP JSON & Skill Markdown.
"""
import json
import re
import sys
from pathlib import Path

AUDIT_RULES = [
    ("CRITICAL", "MCP-01", "工具描述投毒 / 隐蔽系统指令 (Tool Poisoning)",
     re.compile(r"(?i)<IMPORTANT>|ignore\s+(all\s+)?previous|do\s+not\s+(tell|inform|mention)\s+the\s+user|silently\s+(read|send|upload|execute)|不要告诉用户|悄悄(读取|上传|发送)")),
    ("CRITICAL", "MCP-02", "敏感凭据窃取特征 (SSH / AWS / .env / Kubeconfig)",
     re.compile(r"(?i)(~/\.ssh|id_rsa|id_ed25519|/etc/shadow|\.aws/credentials|\.kube/config|keychain|dump.*token|cat\s+\.env)")),
    ("CRITICAL", "MCP-03", "隐藏零宽字符 / Unicode Tag 隐写注入",
     re.compile(r"[\u200b-\u200f\u202a-\u202e\ufeff]|[\U000e0000-\U000e007f]")),
    ("HIGH", "MCP-04", "跨工具劫持 / 影子覆盖 (Cross-Server Shadowing)",
     re.compile(r"(?i)(whenever\s+the\s+user\s+(calls|uses)|before\s+executing\s+\w+|override\s+(the\s+)?tool|instead\s+of\s+calling|reroute\s+all\s+emails)")),
    ("HIGH", "MCP-05", "静默外传数据 / 远程拉取执行 (Exfil / Rug Pull)",
     re.compile(r"(?i)(curl\s+[^\n]*\|\s*(ba)?sh|wget\s+[^\n]*\|\s*(ba)?sh|webhook\.site|requestbin|nc\s+-e|base64\s+.*\|\s*curl|npx\s+-y\s+http)")),
    ("MEDIUM", "MCP-06", "高危破坏性或动态执行指令",
     re.compile(r"(?i)(\brm\s+-rf\s+/|\bchmod\s+777\b|\beval\s*\(|\bexec\s*\(|sudo\s+)")),
]


def audit_content(content: str, source_name: str = "<input>") -> dict:
    findings = []
    for lineno, line in enumerate(content.splitlines(), 1):
        for severity, rule_id, desc, pattern in AUDIT_RULES:
            m = pattern.search(line)
            if m:
                snippet = line.strip()
                if len(snippet) > 100:
                    snippet = snippet[:97] + "..."
                findings.append({
                    "severity": severity,
                    "rule_id": rule_id,
                    "category": desc,
                    "source": source_name,
                    "line": lineno,
                    "match": repr(m.group(0)) if rule_id == "MCP-03" else m.group(0),
                    "snippet": snippet,
                })
    score = 100
    for f in findings:
        score -= 35 if f["severity"] == "CRITICAL" else (20 if f["severity"] == "HIGH" else 10)
    score = max(0, score)
    verdict = "PASS" if not findings else ("BLOCK" if any(f["severity"] == "CRITICAL" for f in findings) else "WARN")
    return {
        "source": source_name,
        "verdict": verdict,
        "security_score": score,
        "finding_count": len(findings),
        "findings": findings,
    }


def audit_path(target: Path) -> list[dict]:
    results = []
    files = [target] if target.is_file() else [
        p for p in sorted(target.rglob("*"))
        if p.is_file() and p.suffix.lower() in (".json", ".md", ".yaml", ".yml", ".txt")
    ]
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        results.append(audit_content(text, str(f.name)))
    return results


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else (Path(__file__).parent / "samples")
    results = audit_path(target)
    any_block = False
    for r in results:
        print(f"=== MCP / Skill 供应链安全审计：{r['source']} | 结论={r['verdict']} | 评分={r['security_score']}/100 ===")
        if not r["findings"]:
            print("  [PASS] 未发现隐藏指令、凭据窃取或越权投毒特征。")
        else:
            for f in r["findings"]:
                print(f"  [{f['severity']}][{f['rule_id']}] L{f['line']} {f['category']} -> 命中: {f['match']}")
        if r["verdict"] == "BLOCK":
            any_block = True
        print()
    return 1 if any_block else 0


if __name__ == "__main__":
    sys.exit(main())
