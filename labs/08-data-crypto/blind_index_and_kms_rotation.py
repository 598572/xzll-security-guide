#!/usr/bin/env python3
"""
Series 08 Lab 3: Encrypted Search via HMAC-SHA256 Blind Index + Envelope Encryption & KMS Key Rotation (v1 -> v2)
"""
import base64
import hashlib
import hmac
import os
import sqlite3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# 模拟 KMS 主密钥（KEK 永不离开 KMS）与数据密钥版本（DEK v1 / v2）
KMS_KEK = os.urandom(32)
BLIND_PEPPER = os.urandom(32)  # 盲索引独立密钥，与加密 DEK 隔离

def kms_generate_dek() -> tuple[bytes, bytes]:
    dek_plain = os.urandom(32)
    nonce = os.urandom(12)
    dek_encrypted = nonce + AESGCM(KMS_KEK).encrypt(nonce, dek_plain, b"kms-envelope")
    return dek_plain, dek_encrypted

def kms_decrypt_dek(dek_encrypted: bytes) -> bytes:
    return AESGCM(KMS_KEK).decrypt(dek_encrypted[:12], dek_encrypted[12:], b"kms-envelope")

dek_v1_plain, dek_v1_wrapped = kms_generate_dek()
dek_v2_plain, dek_v2_wrapped = kms_generate_dek()
DEK_STORE = {"v1": dek_v1_wrapped, "v2": dek_v2_wrapped}

def blind_index(phone: str) -> str:
    return hmac.new(BLIND_PEPPER, phone.encode(), hashlib.sha256).hexdigest()[:32]

def encrypt_field(plain: str, key_ver: str, aad: str) -> str:
    dek = kms_decrypt_dek(DEK_STORE[key_ver])
    nonce = os.urandom(12)
    ct = AESGCM(dek).encrypt(nonce, plain.encode(), aad.encode())
    return f"{key_ver}:{base64.b64encode(nonce + ct).decode()}"

def decrypt_field(stored: str, aad: str) -> str:
    key_ver, b64 = stored.split(":", 1)
    raw = base64.b64decode(b64)
    dek = kms_decrypt_dek(DEK_STORE[key_ver])
    return AESGCM(dek).decrypt(raw[:12], raw[12:], aad.encode()).decode()

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE t_user (uid TEXT PRIMARY KEY, phone_cipher TEXT, phone_bidx TEXT)")
conn.execute("CREATE INDEX idx_phone_bidx ON t_user(phone_bidx)")

# 1. 老数据用 v1 写入，新数据轮转后用 v2 写入
conn.execute("INSERT INTO t_user VALUES (?, ?, ?)", ("U1001", encrypt_field("13800138000", "v1", "U1001"), blind_index("13800138000")))
conn.execute("INSERT INTO t_user VALUES (?, ?, ?)", ("U1002", encrypt_field("13900139000", "v2", "U1002"), blind_index("13900139000")))

print("=== 1. 模拟脱库 SELECT *：数据库里完全看不到任何明文手机号 ===")
for row in conn.execute("SELECT uid, substr(phone_cipher,1,28)||'...', phone_bidx FROM t_user"):
    print(f"  uid={row[0]} | phone_cipher={row[1]} | phone_bidx={row[2]}")

print("\n=== 2. 密态精准检索（WHERE phone_bidx = HMAC(13800138000)）走 B+ 树索引 ===")
target_bidx = blind_index("13800138000")
uid, cipher = conn.execute("SELECT uid, phone_cipher FROM t_user WHERE phone_bidx = ?", (target_bidx,)).fetchone()
print(f"  [HIT] 命中用户 uid={uid} | 密文版本={cipher.split(':')[0]} | KMS 解密还原={decrypt_field(cipher, uid)}")

print("\n=== 3. KMS 密钥版本无停机平滑轮转（后台把 v1 重加密为 v2，业务不中断） ===")
old_ver = cipher.split(":")[0]
new_cipher = encrypt_field(decrypt_field(cipher, uid), "v2", uid)
conn.execute("UPDATE t_user SET phone_cipher = ? WHERE uid = ?", (new_cipher, uid))
_, updated = conn.execute("SELECT uid, phone_cipher FROM t_user WHERE uid = ?", (uid,)).fetchone()
print(f"  [PASS] 用户 {uid} 密文已从 {old_ver} 平滑轮转为 {updated.split(':')[0]} | 校验解密={decrypt_field(updated, uid)}")
