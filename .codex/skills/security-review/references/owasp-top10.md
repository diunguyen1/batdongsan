# OWASP Top 10 — 2021 Reference

## Khi nào đọc file này

Load khi cần đánh giá sâu hơn về một vulnerability category cụ thể, hoặc
khi cần attack scenario để explain rủi ro cho team.

---

## A01 — Broken Access Control (Phổ biến nhất)

**Nguyên nhân:** Server không verify user có quyền thực hiện action hay không.

### Attack scenarios

**IDOR (Insecure Direct Object Reference):**
```
GET /api/orders/1234       ← order của user A
GET /api/orders/1235       ← user A thay ID → xem order của user B ✓
```

**Privilege escalation:**
```
POST /api/user/update
{"role": "admin"}          ← User thường tự set role = admin
```

**Missing function-level access control:**
```
GET /admin/users           ← Không check role, chỉ hide button trên UI
```

### Detection checklist
- [ ] Thay đổi ID trong URL/body → có xem được data của user khác?
- [ ] Thay `role=user` thành `role=admin` trong request
- [ ] Xóa JWT token → vẫn access được không?
- [ ] HTTP method khác (GET→PUT→DELETE) vẫn work không?

### Fixes
```python
# 1. Always filter by owner
records = Record.query.filter_by(id=record_id, owner_id=current_user.id)

# 2. Use authorization library
from flask_principal import Permission, RoleNeed
admin_permission = Permission(RoleNeed('admin'))

@app.route('/admin')
@admin_permission.require(http_exception=403)
def admin_panel(): ...

# 3. Attribute-based access control
def can_access_order(user, order):
    return (
        user.id == order.user_id
        or user.role == 'admin'
        or (user.role == 'support' and order.status == 'disputed')
    )
```

---

## A02 — Cryptographic Failures

**Nguyên nhân:** Dữ liệu nhạy cảm truyền/lưu không được mã hóa hoặc dùng
thuật toán yếu.

### Attack scenarios

**Downgrade attack:**
```
Attacker intercept HTTPS → downgrade → HTTP (nếu không có HSTS)
```

**Rainbow table attack:**
```
Database leaked: password = md5("password123") = "482c811da5d5b4bc6d497ffa98491e38"
Attacker tra rainbow table → plaintext trong giây
```

**Hardcoded secret:**
```python
SECRET_KEY = "mysecretkey"  # Ai có source code → có secret
```

### Algorithms — Nên và không nên

| Mục đích | ❌ Không dùng | ✅ Dùng |
|----------|--------------|---------|
| Hash password | MD5, SHA-1, SHA-256 (raw) | bcrypt, Argon2id, scrypt |
| Symmetric encrypt | DES, 3DES, RC4, ECB mode | AES-256-GCM, ChaCha20-Poly1305 |
| Asymmetric | RSA-1024, DSA | RSA-2048+, ECDSA P-256, Ed25519 |
| TLS | SSLv2/3, TLS 1.0/1.1 | TLS 1.2+ (prefer 1.3) |
| HMAC | MD5-HMAC | HMAC-SHA256, HMAC-SHA512 |
| Random | random.random(), Math.random() | secrets module, crypto.getRandomValues() |

```python
# ✅ Secure random token
import secrets
token = secrets.token_urlsafe(32)  # 256-bit entropy
otp = secrets.randbelow(1000000)   # 6-digit OTP

# ✅ AES-GCM encryption
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
key = AESGCM.generate_key(bit_length=256)
aesgcm = AESGCM(key)
nonce = secrets.token_bytes(12)  # 96-bit nonce
ciphertext = aesgcm.encrypt(nonce, plaintext, associated_data)
```

---

## A03 — Injection

**Scope rộng hơn SQL:** SQL, NoSQL, OS command, LDAP, XML, SSTI, Log injection.

### OS Command Injection

```python
# ❌ Vulnerable
import os, subprocess
filename = request.args.get('file')
os.system(f"convert {filename} output.pdf")          # Shell injection
subprocess.run(f"ping {host}", shell=True)           # shell=True là red flag

# Attack: file = "image.jpg; rm -rf /"

# ✅ Dùng list args, không shell=True
subprocess.run(["convert", filename, "output.pdf"], shell=False)
subprocess.run(["ping", "-c", "4", host], shell=False)

# ✅ Validate input nghiêm ngặt
import re
if not re.match(r'^[a-zA-Z0-9_.-]+$', filename):
    abort(400)
```

### NoSQL Injection (MongoDB)

```javascript
// ❌ Vulnerable
db.users.find({ username: req.body.username, password: req.body.password })
// Attack: username = { $gt: "" } → match mọi user

// ✅ Validate type và sanitize
const { username, password } = req.body;
if (typeof username !== 'string' || typeof password !== 'string') {
    return res.status(400).json({ error: 'Invalid input' });
}
db.users.find({ username: username, password: password })

// ✅ Dùng Mongoose với schema validation
const UserSchema = new Schema({
    username: { type: String, required: true },
    password: { type: String, required: true }
});
```

### SSTI — Server-Side Template Injection

```python
# ❌ Vulnerable — Jinja2
from flask import render_template_string
@app.route('/greet')
def greet():
    name = request.args.get('name')
    return render_template_string(f"Hello {name}!")
    # Attack: name = {{7*7}} → renders "Hello 49!"
    # Attack: name = {{config.SECRET_KEY}} → expose secret!
    # Attack: name = {{''.__class__.__mro__[1].__subclasses__()}} → RCE

# ✅ Dùng render_template với file template
@app.route('/greet')
def greet():
    name = request.args.get('name')
    return render_template('greet.html', name=name)  # Jinja2 auto-escape
```

### Log Injection

```python
# ❌ Vulnerable
username = request.args.get('username')
logger.info(f"User logged in: {username}")
# Attack: username = "admin\nINFO: Fake admin login from legitimate_ip"
# → Poison log file

# ✅ Sanitize log input
import re
safe_username = re.sub(r'[\r\n\t]', '_', username)
logger.info(f"User logged in: {safe_username}")

# Hoặc dùng structured logging
logger.info("User logged in", extra={"username": username})  # Auto-escape
```

---

## A04 — Insecure Design

### Rate Limiting

```python
# Flask-Limiter
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(app, key_func=get_remote_address)

@app.route('/api/login', methods=['POST'])
@limiter.limit("5 per minute")          # 5 attempts/min
@limiter.limit("20 per hour")           # 20 attempts/hour
def login(): ...

@app.route('/api/forgot-password', methods=['POST'])
@limiter.limit("3 per hour")            # Brute-force OTP
def forgot_password(): ...

# Express.js
const rateLimit = require('express-rate-limit');
const loginLimiter = rateLimit({
    windowMs: 15 * 60 * 1000,  // 15 minutes
    max: 10,                     // 10 requests
    message: 'Too many login attempts'
});
app.post('/api/login', loginLimiter, loginHandler);
```

### Account Lockout

```python
MAX_ATTEMPTS = 5
LOCKOUT_DURATION = 15 * 60  # 15 minutes

def login(username, password):
    user = User.query.filter_by(username=username).first()
    if not user:
        return False

    # Check lockout
    if user.locked_until and user.locked_until > datetime.utcnow():
        raise AccountLockedException(f"Account locked until {user.locked_until}")

    if check_password(password, user.password_hash):
        user.failed_attempts = 0
        db.session.commit()
        return True
    else:
        user.failed_attempts += 1
        if user.failed_attempts >= MAX_ATTEMPTS:
            user.locked_until = datetime.utcnow() + timedelta(seconds=LOCKOUT_DURATION)
        db.session.commit()
        return False
```

---

## A05 — Security Misconfiguration

### Production checklist

```python
# ❌ Debug mode ở production
app.run(debug=True)  # Expose interactive debugger → RCE!

# ✅
app.run(debug=os.getenv('FLASK_DEBUG', 'false').lower() == 'true')

# ❌ Verbose error messages
@app.errorhandler(500)
def server_error(e):
    return str(e), 500  # Expose stack trace!

# ✅ Generic error messages
@app.errorhandler(500)
def server_error(e):
    logger.error(f"Internal error: {e}", exc_info=True)  # Log chi tiết
    return jsonify({"error": "Internal server error"}), 500  # Generic to user

# ❌ Default credentials
DB_PASSWORD = "admin"
ADMIN_PASSWORD = "password"

# ❌ Unnecessary HTTP methods
# Disable OPTIONS, TRACE trừ khi cần
```

### CORS misconfiguration

```python
# ❌ Vulnerable — allow all origins
from flask_cors import CORS
CORS(app, origins="*", supports_credentials=True)
# Credentials + wildcard = attacker site có thể make authenticated requests

# ✅ Explicit whitelist
CORS(app,
    origins=["https://app.yoursite.com", "https://admin.yoursite.com"],
    supports_credentials=True
)

# ❌ Reflect Origin header blindly
Access-Control-Allow-Origin: {request.headers['Origin']}  # Always mirrors!

# ✅ Validate against whitelist
ALLOWED_ORIGINS = {'https://app.yoursite.com'}
origin = request.headers.get('Origin')
if origin in ALLOWED_ORIGINS:
    response.headers['Access-Control-Allow-Origin'] = origin
```

---

## A07 — Authentication Failures

### Session Management

```python
# ❌ Session fixation
# Server không regenerate session ID sau khi login
session['user_id'] = user.id  # Dùng session ID cũ trước login

# ✅ Regenerate session sau login
session.clear()  # Clear old session
session['user_id'] = user.id  # New session ID tự động

# ❌ Session không expire
SESSION_COOKIE_SECCURE = False   # Typo thường gặp!
PERMANENT_SESSION_LIFETIME = timedelta(days=365)  # Quá dài

# ✅
SESSION_COOKIE_SECURE = True          # HTTPS only
SESSION_COOKIE_HTTPONLY = True        # No JS access
SESSION_COOKIE_SAMESITE = 'Strict'   # CSRF protection
PERMANENT_SESSION_LIFETIME = timedelta(hours=24)

# ✅ Logout invalidate server-side session
@app.route('/logout')
def logout():
    session_id = session.get('session_id')
    redis_client.delete(f"session:{session_id}")  # Server-side invalidation
    session.clear()
    return redirect('/')
```

---

## A10 — SSRF

### Cloud metadata endpoints cần block

```python
# Các IP/domain nguy hiểm cần block:
BLOCKED_HOSTS = {
    '169.254.169.254',   # AWS/GCP/Azure metadata
    'metadata.google.internal',
    '100.100.100.200',   # Alibaba Cloud metadata
    'localhost',
    '127.0.0.1',
    '0.0.0.0',
    '::1',               # IPv6 loopback
}

BLOCKED_RANGES = [
    '10.0.0.0/8',        # Private
    '172.16.0.0/12',     # Private
    '192.168.0.0/16',    # Private
    '169.254.0.0/16',    # Link-local
    'fc00::/7',          # IPv6 private
]

import ipaddress, socket

def is_safe_url(url):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        return False

    hostname = parsed.hostname
    if hostname in BLOCKED_HOSTS:
        return False

    try:
        ip = ipaddress.ip_address(socket.gethostbyname(hostname))
        for blocked_range in BLOCKED_RANGES:
            if ip in ipaddress.ip_network(blocked_range):
                return False
    except Exception:
        return False

    return True
```

---

## CWE Top 10 Quick Reference

| CWE | Tên | OWASP Category |
|-----|-----|----------------|
| CWE-79 | XSS | A03 Injection |
| CWE-89 | SQL Injection | A03 Injection |
| CWE-20 | Improper Input Validation | A03 Injection |
| CWE-125 | Out-of-bounds Read | A04 Insecure Design |
| CWE-78 | OS Command Injection | A03 Injection |
| CWE-416 | Use After Free | A04 Insecure Design |
| CWE-22 | Path Traversal | A01 Broken Access Control |
| CWE-352 | CSRF | A01 Broken Access Control |
| CWE-434 | Unrestricted Upload | A04 Insecure Design |
| CWE-476 | NULL Pointer Dereference | A04 Insecure Design |
