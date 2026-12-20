#!/usr/bin/env python3
"""QR Encryptor / Decryptor — password-protected QR codes.
Encrypt text with a password (AES-256-GCM, PBKDF2-HMAC-SHA256 200k rounds),
save as QR PNG. Decrypt from QR image + password. Wrong password = error.
Usage:
  python qr_crypt.py encrypt "secret text" -p mypassword -o secret.png
  python qr_crypt.py decrypt secret.png -p mypassword
"""
import argparse, base64, hashlib, json, os, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def _key(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000, dklen=32)

def encrypt_text(text, password):
    salt, nonce = os.urandom(16), os.urandom(12)
    ct = AESGCM(_key(password, salt)).encrypt(nonce, text.encode(), None)
    payload = {"app": "qr-encryptor", "v": 1,
               "salt": base64.b64encode(salt).decode(),
               "nonce": base64.b64encode(nonce).decode(),
               "data": base64.b64encode(ct).decode()}
    return "QRE1:" + base64.b64encode(json.dumps(payload).encode()).decode()

def decrypt_payload(payload_str, password):
    if not payload_str.startswith("QRE1:"):
        raise ValueError("Not an encrypted QR (missing QRE1 header)")
    p = json.loads(base64.b64decode(payload_str[5:]))
    salt = base64.b64decode(p["salt"]); nonce = base64.b64decode(p["nonce"])
    ct = base64.b64decode(p["data"])
    try:
        return AESGCM(_key(password, salt)).decrypt(nonce, ct, None).decode()
    except Exception:
        raise ValueError("Wrong password — decryption failed")

def main():
    ap = argparse.ArgumentParser(description="Password-protected QR codes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("encrypt"); e.add_argument("text"); e.add_argument("-p", "--password", required=True); e.add_argument("-o", "--out", default="secret-qr.png")
    d = sub.add_parser("decrypt"); d.add_argument("image"); d.add_argument("-p", "--password", required=True)
    a = ap.parse_args()
    if a.cmd == "encrypt":
        import segno
        payload = encrypt_text(a.text, a.password)
        segno.make(payload, error="m").save(a.out, scale=8, border=2)
        print(f"Saved {a.out} ({len(payload)} chars in QR)")
    else:
        import cv2
        img = cv2.imread(a.image)
        data, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
        if not data:
            sys.exit("No QR found in image")
        print(decrypt_payload(data, a.password))

if __name__ == "__main__":
    main()
