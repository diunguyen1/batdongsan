# Cryptography & Authentication Reference

## Password Hashing — So sánh thuật toán

| Algorithm | Tunable? | Memory-hard? | Khuyến nghị |
|-----------|----------|--------------|-------------|
| MD5 | ❌ | ❌ | ❌ Không dùng |
| SHA-256 (raw) | ❌ | ❌ | ❌ Không dùng |
| bcrypt | ✅ (cost) | ❌ | ✅ OK |
| scrypt | ✅ | ✅ | ✅ Tốt |
| **Argon2id** | ✅ | ✅ | ✅ **Tốt nhất** |
| PBKDF2 | ✅ (iter) | ❌ | ✅ OK (FIPS compliant) |

### Argon2id recommended parameters (2024)

```python
from argon2 import PasswordHasher

# OWASP recommended minimum:
ph = PasswordHasher(
    time_cost=3,        # iterations
    memory_cost=65536,  # 64 MB
    parallelism=4,      # threads
    hash_len=32,        # output length
    salt_len=16         # salt length
)
hashed = ph.hash(password)
ph.verify(hashed, password)
ph.check_needs_rehash(hashed)  # Rehash nếu params thay đổi
```

---

## Encryption — Symmetric

### AES-GCM (Authenticated Encryption — khuyến nghị)

```python
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import secrets

# Encrypt
key = AESGCM.generate_key(bit_length=256)  # 256-bit key
aesgcm = AESGCM(key)
nonce = secrets.token_bytes(12)  # 96-bit nonce — KHÔNG tái sử dụng!
ciphertext = aesgcm.encrypt(nonce, plaintext_bytes, associated_data=None)
# Lưu: nonce + ciphertext (nonce không cần secret)

# Decrypt
plaintext = aesgcm.decrypt(nonce, ciphertext, associated_data=None)
```

### ❌ Không dùng ECB mode

```python
# ❌ ECB — patterns trong plaintext lộ ra trong ciphertext
from Crypto.Cipher import AES
cipher = AES.new(key, AES.MODE_ECB)  # Bad!

# ✅ GCM (authenticated) hoặc CBC với HMAC
```

### Fernet (đơn giản, đủ dùng cho most cases)

```python
from cryptography.fernet import Fernet, MultiFernet

# Tạo và lưu key (chỉ 1 lần, lưu vào secret manager)
key = Fernet.generate_key()

f = Fernet(key)
token = f.encrypt(data)   # Encrypt
data = f.decrypt(token)   # Decrypt (raises if tampered)

# Key rotation với MultiFernet
f = MultiFernet([Fernet(new_key), Fernet(old_key)])
# Encrypt với new_key, decrypt thử new_key trước rồi old_key
```

---

## TLS / HTTPS

### TLS configuration (server-side)

```nginx
# Nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384;
ssl_prefer_server_ciphers off;  # TLS 1.3 ignores this anyway
ssl_session_cache shared:SSL:10m;
ssl_session_timeout 1d;
ssl_session_tickets off;  # Forward secrecy

# HSTS
add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
```

### Client-side — Verify certificates

```python
# ✅ Default: verify=True
import requests
response = requests.get('https://api.example.com', verify=True)

# ❌ KHÔNG TẮT verification
response = requests.get('https://api.example.com', verify=False)  # MitM risk!

# ✅ Custom CA cert
response = requests.get('https://internal.api', verify='/path/to/ca-cert.pem')

# Node.js
const https = require('https');
// ❌
process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';  // KHÔNG làm thế này!
```

---

## JWT — Đầy đủ Best Practices

### Signing algorithms

| Algorithm | Type | Key | Dùng khi |
|-----------|------|-----|----------|
| HS256 | HMAC | Symmetric | Internal service, cùng secret |
| RS256 | RSA | Asymmetric pair | Multiple services verify |
| ES256 | ECDSA | Asymmetric pair | Mobile apps (smaller token) |
| **none** | ❌ | - | **KHÔNG BAO GIỜ chấp nhận** |

### Python — jose library (tốt nhất)

```python
from jose import jwt, JWTError
from datetime import datetime, timedelta

SECRET_KEY = os.getenv("JWT_SECRET")  # Từ env, không hardcode
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE = timedelta(minutes=30)

def create_token(user_id: int, role: str) -> str:
    payload = {
        "sub": str(user_id),       # Subject
        "role": role,
        "iat": datetime.utcnow(),  # Issued at
        "exp": datetime.utcnow() + ACCESS_TOKEN_EXPIRE,  # Expiry
        "jti": secrets.token_hex(16),  # JWT ID — prevent replay
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],   # Explicit list — phòng algorithm confusion
            options={"verify_exp": True, "verify_iat": True}
        )
        # Additional checks
        if not payload.get("sub"):
            raise JWTError("Missing subject")
        return payload
    except JWTError as e:
        raise UnauthorizedException(str(e))
```

### JWT storage

```
❌ localStorage  → XSS có thể đọc được
❌ sessionStorage → XSS có thể đọc được
✅ httpOnly cookie → JS không đọc được (XSS safe)
               → Cần SameSite để chống CSRF
```

### Token refresh pattern

```
Access token:  short-lived (15-30 min), stored in memory/cookie
Refresh token: long-lived (7-30 days), stored in httpOnly cookie

Flow:
1. Login → server trả access_token + refresh_token
2. Request → gửi access_token
3. Access_token expire → gửi refresh_token → server trả access_token mới
4. Logout → invalidate refresh_token ở server (blacklist trong Redis)
```

---

## OAuth 2.0 / OpenID Connect — Common Mistakes

```python
# ❌ Không validate state parameter (CSRF on OAuth)
@app.route('/callback')
def callback():
    code = request.args.get('code')
    # Không check state! → CSRF attack

# ✅ Validate state
@app.route('/login')
def login():
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state
    return redirect(oauth.authorization_url(state=state))

@app.route('/callback')
def callback():
    if request.args.get('state') != session.pop('oauth_state', None):
        abort(403, "Invalid state")
    code = request.args.get('code')
    ...

# ❌ Dùng access token làm identity proof
user_id = decode(access_token)['sub']  # Access token không guarantee identity

# ✅ Dùng ID token (OIDC) hoặc userinfo endpoint
id_token = oauth.fetch_token(...)['id_token']
claims = oauth.parse_id_token(id_token)  # Validated, signed by provider
user_id = claims['sub']
```

---

## Secrets Management

### Thứ tự ưu tiên (tốt → kém)

```
1. ✅ Cloud secret manager   → AWS Secrets Manager, GCP Secret Manager, Azure Key Vault
2. ✅ HashiCorp Vault        → Self-hosted, powerful, audit logs
3. ✅ Environment variables  → Từ CI/CD secrets, không hardcode
4. ✅ .env file (local only) → Trong .gitignore, không commit
5. ❌ Config file committed  → Không bao giờ
6. ❌ Hardcoded in source    → Không bao giờ
```

### Detect secrets trong code — trước khi commit

```bash
# truffleHog — scan git history
trufflehog git file://./my-repo --only-verified

# gitleaks — fast, configurable
gitleaks detect --source . --verbose

# detect-secrets — baseline và CI
detect-secrets scan > .secrets.baseline
detect-secrets audit .secrets.baseline

# Pre-commit hook
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.4.0
    hooks:
      - id: detect-secrets
```

### Rotate secrets — quy trình

```
1. Tạo secret mới (chưa thay thế)
2. Update ứng dụng để accept CẢ HAI (old + new)
3. Deploy update
4. Revoke secret cũ
5. Update ứng dụng remove old secret
6. Deploy lần cuối
```
