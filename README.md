# 🔐 QR Encryptor / Decryptor

## ▶ Watch the tutorial



https://github.com/user-attachments/assets/4b26a294-c0e9-41b0-a0bb-9933cdbafad0



Password-protected QR codes. Anyone can scan the QR, but the text only
decrypts with the **right password**. Wrong password = error, no partial data.

- **Encryption:** AES-256-GCM, key from password via PBKDF2-HMAC-SHA256 (200,000 rounds), random salt + nonce per QR
- **Web version:** open `index.html` — everything runs in your browser, nothing is sent to a server
- **Python CLI:** `qr_crypt.py`

## Python usage
```bash
pip install -r requirements.txt
python qr_crypt.py encrypt "my secret text" -p mypassword -o secret.png
python qr_crypt.py decrypt secret.png -p mypassword
```

## How it works
QR contains `QRE1:` + base64 JSON {salt, nonce, ciphertext}. Without the
password the ciphertext is useless. Keep the password safe — there is no recovery.

MIT License. If this helped you, consider sponsoring ❤️
