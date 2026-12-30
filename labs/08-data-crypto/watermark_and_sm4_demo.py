#!/usr/bin/env python3
"""
Series 08 Lab 4: Zero-Width Character Blind Watermark Forensics + Scrypt Password KDF + OpenSSL SM3/SM4
"""
import hashlib
import os
import subprocess

ZW0, ZW1 = "\u200b", "\u200c"


def embed_watermark(visible_text: str, emp_id: str) -> str:
    bits = "".join(f"{b:08b}" for b in emp_id.encode("utf-8"))
    zw = "".join(ZW1 if bit == "1" else ZW0 for bit in bits)
    return visible_text[:4] + zw + visible_text[4:]


def extract_watermark(leaked_text: str) -> str:
    bits = "".join("1" if ch == ZW1 else "0" for ch in leaked_text if ch in (ZW0, ZW1))
    raw = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - (len(bits) % 8), 8))
    return raw.decode("utf-8", errors="replace")


print("=== 1. 零宽字符隐蔽水印注入与泄露文本反解溯源 ===")
origin = "2026年Q4大客户营收汇总：华北区 4,820 万元，华东区 6,150 万元。"
watermarked = embed_watermark(origin, "emp_8842")
print(f"  原始正文（肉眼）: {origin} (字符数={len(origin)})")
print(f"  带水印文（肉眼）: {watermarked} (字符数={len(watermarked)})")
print(f"  [TRACE] 从外泄复制文本反解出泄密操作员 ID -> {extract_watermark(watermarked)}")

print("\n=== 2. 口令存储对比：明文 MD5（禁止）vs 随机盐 Scrypt 慢哈希（推荐） ===")
pwd = b"DemoUserPass!2026"
salt = os.urandom(16)
dk = hashlib.scrypt(pwd, salt=salt, n=16384, r=8, p=1, dklen=32)
print(f"  [BAD ] 无盐 MD5   : {hashlib.md5(pwd).hexdigest()}（彩虹表/GPU 秒破）")
print(f"  [PASS] Scrypt KDF : $scrypt$n=16384,r=8,p=1${salt.hex()}${dk.hex()[:32]}...")

print("\n=== 3. 国密合规真机实测（OpenSSL 3.6 原生 SM3 杂凑 + SM4-CBC 加解密） ===")
msg = b"XZLL-GM-SM4-2026"
sm3_hex = subprocess.check_output(["openssl", "dgst", "-sm3"], input=msg).decode().strip()
sm4_key = "0123456789abcdeffedcba9876543210"
sm4_iv = "aabbccddeeff00112233445566778899"
ct_b64 = subprocess.check_output(
    ["openssl", "enc", "-sm4-cbc", "-K", sm4_key, "-iv", sm4_iv, "-base64", "-A"],
    input=msg,
).decode().strip()
pt_back = subprocess.check_output(
    ["openssl", "enc", "-sm4-cbc", "-d", "-K", sm4_key, "-iv", sm4_iv, "-base64", "-A"],
    input=ct_b64.encode(),
).decode().strip()
print(f"  SM3 杂凑摘要 : {sm3_hex}")
print(f"  SM4-CBC 密文 : {ct_b64}")
print(f"  SM4-CBC 解密 : {pt_back} (校验一致={pt_back == msg.decode()})")
