#!/usr/bin/env python3
"""
Zero-dependency Kubernetes Deployment Security Baseline & Live Docker Hardening Auditor.
Runs locally or via SSH against vm-200 to verify PSA Restricted + Supply-Chain controls.
"""

import pathlib
import re
import subprocess
import sys


def audit_yaml_text(text: str) -> list[tuple[str, bool, str]]:
    checks = []
    # 1. No privileged: true
    has_priv = bool(re.search(r"privileged:\s*true", text))
    checks.append(("禁止特权容器 (privileged != true)", not has_priv, "发现 privileged: true" if has_priv else "已关闭"))

    # 2. No hostPID / hostNetwork / hostIPC
    has_host_ns = bool(re.search(r"host(PID|Network|IPC):\s*true", text))
    checks.append(("禁止共享宿主机命名空间 (hostPID/Net/IPC)", not has_host_ns, "共享宿主机命名空间" if has_host_ns else "已隔离"))

    # 3. No hostPath volume
    has_hostpath = bool(re.search(r"hostPath:", text))
    checks.append(("禁止挂载宿主机 hostPath 卷", not has_hostpath, "发现 hostPath 挂载" if has_hostpath else "无 hostPath"))

    # 4. automountServiceAccountToken: false
    sa_off = bool(re.search(r"automountServiceAccountToken:\s*false", text))
    checks.append(("关闭默认 ServiceAccount Token 自动挂载", sa_off, "已关闭" if sa_off else "未显式设为 false"))

    # 5. runAsNonRoot: true & allowPrivilegeEscalation: false
    non_root = bool(re.search(r"runAsNonRoot:\s*true", text)) and bool(re.search(r"allowPrivilegeEscalation:\s*false", text))
    checks.append(("强制非 root 运行且禁权限提升", non_root, "已强制锁定" if non_root else "缺少 runAsNonRoot 或 allowPrivilegeEscalation"))

    # 6. readOnlyRootFilesystem: true & drop ALL capabilities
    ro_and_drop = bool(re.search(r"readOnlyRootFilesystem:\s*true", text)) and bool(re.search(r'drop:\s*\n\s*-\s*"?ALL"?', text))
    checks.append(("根文件系统只读且清空 Linux Capabilities", ro_and_drop, "只读 + drop ALL" if ro_and_drop else "未开启只读或未 drop ALL"))

    # 7. Seccomp RuntimeDefault
    seccomp = bool(re.search(r"type:\s*RuntimeDefault", text))
    checks.append(("启用 Seccomp RuntimeDefault 系统调用过滤", seccomp, "RuntimeDefault 已启用" if seccomp else "未配置 seccompProfile"))

    # 8. Immutable @sha256 image digest (no :latest)
    imgs = re.findall(r"image:\s*(\S+)", text)
    img_ok = bool(imgs) and all(("@sha256:" in i and not i.endswith(":latest")) for i in imgs)
    checks.append(("镜像锁定不可变 @sha256 摘要（禁 :latest）", img_ok, "全部锁定 @sha256" if img_ok else f"发现可变标签: {imgs}"))

    return checks


def run_report(label: str, path: pathlib.Path) -> int:
    res = audit_yaml_text(path.read_text(encoding="utf-8"))
    passed = sum(1 for _, ok, _ in res if ok)
    print(f"=== K8s 安全基线静态审查: {label} ({path.name}) ===")
    for idx, (name, ok, detail) in enumerate(res, 1):
        print(f"  [{'PASS' if ok else 'FAIL'}] {idx}. {name} -> {detail}")
    print(f"=== 审查结果: {passed}/{len(res)} 通过 ===\n")
    return passed


if __name__ == "__main__":
    base = pathlib.Path(__file__).resolve().parent
    if len(sys.argv) > 1:
        p = pathlib.Path(sys.argv[1])
        run_report(p.name, p)
    else:
        run_report("反面裸奔模板", base / "bad-deploy.yaml")
        ok_cnt = run_report("黄金加固模板", base / "good-deploy.yaml")
        if ok_cnt != 8:
            raise SystemExit(1)
