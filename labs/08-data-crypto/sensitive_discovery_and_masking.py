#!/usr/bin/env python3
"""
Series 08 Lab 1: Sensitive Data Auto-Discovery (GB 11643 ID Card + Luhn Card + Mobile)
& Role-Based API/Log Dynamic Masking
"""
import json
import re

ID_WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
ID_CHECK = "10X98765432"


def is_valid_cn_id(s: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dX]", s):
        return False
    total = sum(int(s[i]) * ID_WEIGHTS[i] for i in range(17))
    return ID_CHECK[total % 11] == s[17]


def is_valid_luhn(s: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", s):
        return False
    digits = [int(c) for c in reversed(s)]
    checksum = 0
    for idx, d in enumerate(digits):
        if idx % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def classify_field(field: str, val: str) -> str:
    if is_valid_cn_id(val):
        return "L3-敏感(身份证·校验位通过)"
    if re.fullmatch(r"1[3-9]\d{9}", val):
        return "L3-敏感(手机号)"
    if is_valid_luhn(val):
        return "L4-核心(银行卡·Luhn通过)"
    return "L2-内部(普通业务单号/文本·排除误报)"


def mask_value(kind: str, val: str, role: str) -> str:
    if role == "AUDIT_APPROVED":
        return val
    if "身份证" in kind:
        return val[:6] + "********" + val[-4:]
    if "手机号" in kind:
        return val[:3] + "****" + val[-4:]
    if "银行卡" in kind:
        return val[:4] + " **** **** " + val[-4:]
    return val


def sanitize_log(line: str) -> str:
    line = re.sub(r"\b(1[3-9]\d)\d{4}(\d{4})\b", r"\1****\2", line)
    line = re.sub(
        r"\b\d{17}[\dX]\b",
        lambda m: (m.group(0)[:6] + "********" + m.group(0)[-4:]) if is_valid_cn_id(m.group(0)) else m.group(0),
        line,
    )
    return line


if __name__ == "__main__":
    # 100% synthetic mathematically-valid test values (not real people)
    sample = {
        "order_no": "202612260001884291",       # 18 位订单号，不满足身份证校验位
        "id_card": "110105199001010010",        # 合法校验位模拟身份证号
        "phone": "13800138000",                 # 模拟测试手机号
        "bank_card": "6222021001123456789",     # 合法 Luhn 模拟银行卡号
    }
    print("=== 1. 敏感数据自动识别与分级（正则 + 国标校验位 / Luhn 算法去误报） ===")
    classified = {}
    for k, v in sample.items():
        level = classify_field(k, v)
        classified[k] = (level, v)
        print(f"  字段={k:<10} 值={v:<20} -> {level}")

    print("\n=== 2. API 动态脱敏对比（普通客服角色 CUSTOMER_SERVICE） ===")
    masked_resp = {k: mask_value(lvl, v, "CUSTOMER_SERVICE") for k, (lvl, v) in classified.items()}
    print(" ", json.dumps(masked_resp, ensure_ascii=False))

    print("\n=== 3. 日志网关拦截器自动脱敏（防明文 PII 落盘进 ELK） ===")
    raw_log = "INFO OrderController - user phone=13800138000 id=110105199001010010 order=202612260001884291 paid OK"
    print("  原始日志:", raw_log)
    print("  脱敏落盘:", sanitize_log(raw_log))
