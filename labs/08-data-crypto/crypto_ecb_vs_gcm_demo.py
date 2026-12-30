#!/usr/bin/env python3
"""
Series 08 Lab 2: AES-ECB Pattern Leakage vs AES-256-GCM Authenticated Encryption & Tamper Detection
"""
import os
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = os.urandom(32)

print("=== 1. 反面教材：AES-ECB 相同明文块暴露完全相同的密文块 ===")
# 两个完全一样的 16 字节明文块（模拟固定前缀或重复余额字段）
pt = b"AMOUNT:00000100|" * 2
enc_ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
ct_ecb = enc_ecb.update(pt) + enc_ecb.finalize()
b1, b2 = ct_ecb[:16].hex(), ct_ecb[16:].hex()
print(f"  明文块 1 == 明文块 2 -> 密文块 1: {b1}")
print(f"                          密文块 2: {b2}")
print(f"  [RISK] 密文块完全一致？{b1 == b2}（攻击者无需密钥即可对比统计、甚至调换密文块！）")

print("\n=== 2. 正面推荐：AES-256-GCM 认证加密（随机 96-bit Nonce + AAD 绑定业务 ID） ===")
aesgcm = AESGCM(key)
aad = b"order_id=ORD20261226"
n1, n2 = os.urandom(12), os.urandom(12)
c1 = aesgcm.encrypt(n1, b"AMOUNT:00000100|", aad)
c2 = aesgcm.encrypt(n2, b"AMOUNT:00000100|", aad)
print(f"  同一明文加密第 1 次 (hex前32): {c1.hex()[:32]}... (nonce={n1.hex()})")
print(f"  同一明文加密第 2 次 (hex前32): {c2.hex()[:32]}... (nonce={n2.hex()})")
print(f"  [PASS] 密文是否完全不同？{c1 != c2} | 正常解密={aesgcm.decrypt(n1, c1, aad).decode()}")

print("\n=== 3. 篡改密文 1 个比特 / 换绑订单 AAD -> GCM 认证标签立刻拦截 ===")
tampered = bytearray(c1)
tampered[0] ^= 0x01
for label, payload, check_aad in [
    ("密文被翻转 1 bit", bytes(tampered), aad),
    ("密文被挪用到其他订单 (AAD 不匹配)", c1, b"order_id=ORD99999999"),
]:
    try:
        aesgcm.decrypt(n1, payload, check_aad)
        print(f"  [FAIL] {label} 未拦截！")
    except InvalidTag:
        print(f"  [BLOCK] {label} -> 触发 InvalidTag 拒绝解密！")
