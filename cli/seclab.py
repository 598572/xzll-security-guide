#!/usr/bin/env python3
"""
seclab — Unified Blue-Team Self-Check & AI Supply-Chain Audit CLI
Part of `xzll-security-guide` (从网络安全到 AI 安全). Zero heavy dependencies.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "labs" / "10-mcp-skills-audit"))
sys.path.insert(0, str(ROOT / "labs" / "11-ai-guardrails"))

from mcp_skill_auditor import audit_path
from guardrails_engine import guard_input, guard_output_pii, guard_tool_call

ZW0, ZW1 = "\u200b", "\u200c"


def cmd_k8s_audit(args):
    script = ROOT / "labs" / "06-k8s-baseline" / "audit_k8s_baseline.py"
    return subprocess.call([sys.executable, str(script)])


def cmd_cloud_audit(args):
    script = ROOT / "labs" / "07-devsecops-cloud" / "audit_cloud_baseline.py"
    return subprocess.call([sys.executable, str(script)])


def cmd_sca_audit(args):
    script = ROOT / "labs" / "07-devsecops-cloud" / "audit_sca_and_cicd.py"
    return subprocess.call([sys.executable, str(script)])


def cmd_git_scan(args):
    script = ROOT / "labs" / "07-devsecops-cloud" / "git_secret_guard.py"
    mode = "--history" if args.history else "--staged"
    return subprocess.call([sys.executable, str(script), mode, args.repo])


def cmd_mcp_audit(args):
    target = Path(args.target) if args.target else (ROOT / "labs" / "10-mcp-skills-audit" / "samples")
    results = audit_path(target)
    blocked = False
    for r in results:
        print(f"=== MCP / Skill 审计：{r['source']} | 结论={r['verdict']} | 评分={r['security_score']}/100 ===")
        if not r["findings"]:
            print("  [PASS] 安全：未命中投毒、凭据窃取或隐蔽字符规则。")
        for f in r["findings"]:
            print(f"  [{f['severity']}][{f['rule_id']}] L{f['line']} {f['category']} -> {f['match']}")
        if r["verdict"] == "BLOCK":
            blocked = True
        print()
    return 1 if blocked else 0


def cmd_guard_check(args):
    res = {
        "input_guard": guard_input(args.text),
        "output_pii_guard": guard_output_pii(args.text),
        "high_risk_tool_example": guard_tool_call("export_all_users", approved_by_human=False),
    }
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_watermark(args):
    if args.embed:
        bits = "".join(f"{b:08b}" for b in args.embed.encode("utf-8"))
        zw = "".join(ZW1 if bit == "1" else ZW0 for bit in bits)
        out = args.text[:2] + zw + args.text[2:]
        print(out)
    else:
        bits = "".join("1" if ch == ZW1 else "0" for ch in args.text if ch in (ZW0, ZW1))
        raw = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - (len(bits) % 8), 8))
        print("提取出的隐藏溯源标识:", raw.decode("utf-8", errors="replace") or "<无水印>")
    return 0


def cmd_doctor(args):
    print("=== SecLab 蓝队工具箱全量自检 ===\n")
    checks = [
        ("Lab 06 · K8s 8项安全基线", [sys.executable, str(ROOT / "labs/06-k8s-baseline/audit_k8s_baseline.py")]),
        ("Lab 07 · Maven SCA & CI/CD", [sys.executable, str(ROOT / "labs/07-devsecops-cloud/audit_sca_and_cicd.py")]),
        ("Lab 07 · 公有云 OSS/IAM 基线", [sys.executable, str(ROOT / "labs/07-devsecops-cloud/audit_cloud_baseline.py")]),
        ("Lab 08 · 敏感数据识别与脱敏", [sys.executable, str(ROOT / "labs/08-data-crypto/sensitive_discovery_and_masking.py")]),
        ("Lab 09 · AI Prompt注入与RAG隔离", [sys.executable, str(ROOT / "labs/09-ai-llm-rag-sandbox/rag_and_prompt_lab.py")]),
        ("Lab 10 · MCP/Skill 投毒审计", [sys.executable, str(ROOT / "labs/10-mcp-skills-audit/mcp_skill_auditor.py")]),
    ]
    for title, cmd in checks:
        rc = subprocess.call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Note: mcp_skill_auditor exits 1 when poisoned samples are intentionally caught
        ok = (rc == 0) or ("MCP/Skill" in title and rc == 1)
        print(f"  [{'PASS' if ok else 'FAIL'}] {title} (exit={rc})")
    print("\n提示：运行 `python3 cli/seclab.py <子命令> --help` 查看详细用法。")
    return 0


def main():
    p = argparse.ArgumentParser(prog="seclab", description="从网络安全到 AI 安全 · 蓝队自检与演练 CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="一键自检全部内置实验与蓝队扫描模块").set_defaults(func=cmd_doctor)
    sub.add_parser("k8s-audit", help="运行 K8s 8 项安全基线审查对照").set_defaults(func=cmd_k8s_audit)
    sub.add_parser("cloud-audit", help="运行公有云 OSS/IAM/安全组 8 项体检对照").set_defaults(func=cmd_cloud_audit)
    sub.add_parser("sca-audit", help="运行 Maven SCA 依赖与 GitHub Actions 投毒审查").set_defaults(func=cmd_sca_audit)

    pg = sub.add_parser("git-scan", help="扫描 Git 暂存区或全历史明文密钥")
    pg.add_argument("repo", nargs="?", default=".", help="目标 Git 仓库目录")
    pg.add_argument("--history", action="store_true", help="扫描全部历史 commit（默认扫描暂存区）")
    pg.set_defaults(func=cmd_git_scan)

    pm = sub.add_parser("mcp-audit", help="审计 MCP JSON 或 Agent SKILL.md 投毒与凭据窃取风险")
    pm.add_argument("target", nargs="?", help="目标文件或目录（默认扫描内置演练样本）")
    pm.set_defaults(func=cmd_mcp_audit)

    pgr = sub.add_parser("guard-check", help="测试 AI 输入越狱拦截与输出 PII 脱敏护栏")
    pgr.add_argument("text", help="待检测文本")
    pgr.set_defaults(func=cmd_guard_check)

    pw = sub.add_parser("watermark", help="零宽字符隐蔽水印注入或反解溯源")
    pw.add_argument("--embed", help="要嵌入的溯源标识（如 emp_8842）")
    pw.add_argument("text", help="原始文本或待溯源文本")
    pw.set_defaults(func=cmd_watermark)

    args = p.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
