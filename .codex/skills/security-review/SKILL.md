---
name: security-review
description: >
  Security audit and vulnerability scanning for code. Use this skill when asked to:
  security review, security audit, find vulnerabilities, check for SQL injection,
  XSS, CSRF, injection attacks, authentication issues, authorization bypass, insecure
  deserialization, broken access control, sensitive data exposure, security testing,
  pentest, OWASP, CVE, exploit, harden code, secure coding, input validation,
  sanitization, encryption issues, or "is this code safe?". Also trigger when
  code handles: user input, database queries, file uploads, authentication, sessions,
  API keys, passwords, payment data, or external HTTP requests.
---

# Security Review

Rà soát bảo mật toàn diện theo OWASP Top 10 và SANS CWE Top 25.
**Treat mọi user input như dữ liệu độc hại cho đến khi được validate.**

## Khi nào dùng

- Security audit trước khi deploy production
- Code xử lý user input, database, file upload, auth
- "Code này có an toàn không?"
- Pentest / vulnerability assessment
- Compliance review (PCI-DSS, HIPAA, GDPR)

## Khi KHÔNG dùng

- Code review thuần về readability/performance (dùng code-review skill)
- Infrastructure security (servers, network — khác domain)

## Severity Levels

| Level | Ký hiệu | Hành động |
|-------|---------|-----------|
| Critical | 🔴 | Không deploy — phải fix ngay |
| High | 🟠 | Fix trước sprint tiếp |
| Medium | 🟡 | Fix trong roadmap |
| Low | 🟢 | Best practice, nên fix |
| Info | ℹ️ | Hardening tip |

---

## OWASP Top 10 — Checklist đầy đủ

Chi tiết với code examples trong `references/`:
- `owasp-top10.md` — 10 vulnerability categories + detect patterns + fixes
- `language-specific.md` — Python, JS/TS, Java, PHP, SQL gotchas
- `crypto-and-auth.md` — Encryption, hashing, JWT, session management

### Quick checklist (scan nhanh)

```
A01 Broken Access Control
[ ] Authorization check trước MỌI resource access?
[ ] User chỉ xem/sửa data của mình?
[ ] IDOR — ID trong URL có bị manipulate được không?
[ ] Admin endpoints có restrict đúng không?

A02 Cryptographic Failures
[ ] Sensitive data có được encrypt at rest và in transit?
[ ] Dùng HTTPS everywhere?
[ ] Không dùng MD5/SHA1 để hash password?
[ ] Secrets không hardcode trong source code?

A03 Injection (SQL, NoSQL, OS, LDAP, SSTI)
[ ] Tất cả queries dùng parameterized/prepared statements?
[ ] Input được validate và sanitize trước khi dùng?
[ ] ORM được dùng đúng cách (không raw string concat)?
[ ] Template engine escape output?

A04 Insecure Design
[ ] Rate limiting trên sensitive endpoints?
[ ] Anti-brute-force trên login?
[ ] Business logic không bị bypass?

A05 Security Misconfiguration
[ ] Default credentials đã đổi?
[ ] Debug mode tắt ở production?
[ ] Error messages không expose stack trace ra user?
[ ] Unnecessary features/ports/services disabled?

A06 Vulnerable Components
[ ] Dependencies có CVE đã biết? (chạy npm audit / pip-audit)
[ ] Versions được pin cụ thể?

A07 Authentication Failures
[ ] Password có đủ mạnh (min 12 chars, complexity)?
[ ] Brute force protection (lockout, captcha, rate limit)?
[ ] MFA cho admin accounts?
[ ] Session timeout hợp lý?
[ ] Logout thực sự invalidate session?

A08 Data Integrity Failures
[ ] Deserialization input từ untrusted source?
[ ] CI/CD pipeline có integrity check?
[ ] Signed package/update?

A09 Logging & Monitoring
[ ] Security events được log (login, access denied, errors)?
[ ] Logs không chứa sensitive data (passwords, tokens)?
[ ] Alerting cho suspicious activity?

A10 SSRF (Server-Side Request Forgery)
[ ] URL do user cung cấp có được validate domain/IP?
[ ] Internal network không accessible từ user-controlled URL?
```

---

## Injection Attacks — Chi tiết & Fixes

### SQL Injection

**Detect patterns:**
```python
# ❌ Vulnerable — string concatenation
query = "SELECT * FROM users WHERE id = " + user_id
query = f"SELECT * FROM users WHERE name = '{name}'"
cursor.execute("DELETE FROM logs WHERE date < '" + date + "'")

# ❌ Vulnerable — f-string với ORM raw
User.objects.raw(f"SELECT * FROM users WHERE email = '{email}'")
```

**Fix:**
```python
# ✅ Parameterized query — Python/psycopg2
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
cursor.execute("SELECT * FROM users WHERE name = %s AND age > %s", (name, age))

# ✅ ORM — Django
User.objects.filter(email=email)
User.objects.filter(name__contains=search_term)  # Safe

# ✅ SQLAlchemy
session.query(User).filter(User.email == email).first()
stmt = select(User).where(User.id == user_id)

# ✅ Node.js / mysql2
connection.query('SELECT * FROM users WHERE id = ?', [userId])

# ✅ Java / PreparedStatement
PreparedStatement stmt = conn.prepareStatement(
    "SELECT * FROM users WHERE id = ?"
);
stmt.setInt(1, userId);
```

**Blind SQL Injection detect:**
```sql
-- Thử inject vào input field:
1' AND SLEEP(5)--       -- Time-based: nếu response chậm 5s → vulnerable
1' AND 1=1--            -- Boolean-based: nếu khác với 1' AND 1=2--  → vulnerable
```

---

### XSS — Cross-Site Scripting

**Ba loại XSS:**

| Loại | Mô tả | Nguy hiểm |
|------|-------|-----------|
| Reflected | Input phản chiếu ngay trong response | Medium |
| Stored | Input lưu vào DB, hiển thị cho user khác | High |
| DOM-based | JavaScript client-side xử lý unsafe | High |

**Detect patterns:**
```javascript
// ❌ Vulnerable
element.innerHTML = userInput;
document.write(userInput);
eval(userInput);
element.innerHTML = `<div>${req.query.name}</div>`;

// ❌ Server-side template (Python/Jinja2)
return f"<div>Hello {name}</div>"
render_template_string(f"<h1>{title}</h1>")  # Never use template_string with user input
```

**Fix:**
```javascript
// ✅ Text content (safe — tự động escape)
element.textContent = userInput;
element.innerText = userInput;

// ✅ Nếu cần render HTML: dùng DOMPurify
import DOMPurify from 'dompurify';
element.innerHTML = DOMPurify.sanitize(userInput);

// ✅ React tự escape by default
return <div>{userInput}</div>  // Safe
// ⚠️ dangerouslySetInnerHTML — chỉ dùng với sanitized content
return <div dangerouslySetInnerHTML={{__html: DOMPurify.sanitize(html)}} />

// ✅ Server-side — escape output
// Python
from markupsafe import escape
return f"<div>{escape(name)}</div>"

// Node.js
const he = require('he');
const safe = he.encode(userInput);
```

**CSP Header (defense in depth):**
```
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none';
```

---

### CSRF — Cross-Site Request Forgery

**Detect:**
```python
# ❌ State-changing endpoint không có CSRF protection
@app.route('/transfer', methods=['POST'])
def transfer():
    amount = request.form['amount']
    to_account = request.form['to']
    do_transfer(amount, to_account)  # Ai cũng POST được từ site khác!
```

**Fix:**
```python
# ✅ Django — tự động với {% csrf_token %}
# ✅ Flask — dùng Flask-WTF
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect(app)

# ✅ Express.js — dùng csurf hoặc check Origin header
const csrf = require('csurf');
app.use(csrf());

# ✅ SameSite cookie attribute
Set-Cookie: session=abc; SameSite=Strict; Secure; HttpOnly

# ✅ Double submit cookie pattern (stateless)
# Generate random token → set as cookie + hidden form field
# Server verify hai giá trị match
```

---

### Path Traversal / Directory Traversal

**Detect:**
```python
# ❌ Vulnerable
filename = request.args.get('file')
with open(f'/var/www/uploads/{filename}', 'r') as f:
    return f.read()
# Attack: ?file=../../etc/passwd

# ❌ Vulnerable
import os
path = os.path.join(base_dir, user_input)
```

**Fix:**
```python
# ✅ Validate và normalize path
import os

def safe_open(base_dir, filename):
    # Canonicalize path
    safe_path = os.path.realpath(os.path.join(base_dir, filename))
    # Verify nằm trong base_dir
    if not safe_path.startswith(os.path.realpath(base_dir)):
        raise ValueError("Path traversal detected")
    return safe_path

# ✅ Whitelist filenames
ALLOWED_FILES = {'report.pdf', 'template.docx'}
if filename not in ALLOWED_FILES:
    abort(403)

# ✅ Dùng werkzeug secure_filename (Flask)
from werkzeug.utils import secure_filename
safe_name = secure_filename(filename)  # Loại bỏ ../.. và ký tự nguy hiểm
```

---

### SSRF — Server-Side Request Forgery

**Detect:**
```python
# ❌ Vulnerable — user control URL
url = request.args.get('url')
response = requests.get(url)  # Attack: url=http://169.254.169.254/latest/meta-data/
return response.text

# ❌ Vulnerable — webhook URL không validate
webhook_url = user_settings['webhook_url']
requests.post(webhook_url, json=payload)
```

**Fix:**
```python
# ✅ Whitelist domains
import urllib.parse

ALLOWED_HOSTS = {'api.partner.com', 'webhook.trusted.com'}

def safe_request(url):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        raise ValueError("Invalid scheme")
    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Host not allowed: {parsed.hostname}")
    # Block private IPs
    import ipaddress
    try:
        ip = ipaddress.ip_address(parsed.hostname)
        if ip.is_private or ip.is_loopback or ip.is_link_local:
            raise ValueError("Private IP blocked")
    except ValueError:
        pass  # Hostname, not IP — OK
    return requests.get(url, timeout=5)
```

---

### Insecure Deserialization

**Detect:**
```python
# ❌ Vulnerable — pickle từ untrusted source
import pickle
data = pickle.loads(user_input)  # RCE risk!

# ❌ Vulnerable — YAML unsafe load
import yaml
data = yaml.load(user_input)  # Dùng yaml.safe_load thay vì

# ❌ Java — ObjectInputStream từ network
ObjectInputStream ois = new ObjectInputStream(socket.getInputStream());
Object obj = ois.readObject();  # Deserialization gadget chain attack
```

**Fix:**
```python
# ✅ Dùng JSON thay vì pickle
import json
data = json.loads(user_input)  # Safe — chỉ parse primitives

# ✅ YAML safe load
data = yaml.safe_load(user_input)

# ✅ Validate schema sau khi deserialize
from pydantic import BaseModel
class UserData(BaseModel):
    name: str
    age: int
data = UserData(**json.loads(user_input))  # Validate types và constraints
```

---

## Authentication & Authorization

### Password Handling

```python
# ❌ KHÔNG BAO GIỜ
import hashlib
hashed = hashlib.md5(password.encode()).hexdigest()   # Quá yếu
hashed = hashlib.sha1(password.encode()).hexdigest()  # Quá yếu
hashed = hashlib.sha256(password.encode()).hexdigest() # Không có salt/work factor

# ✅ Dùng bcrypt / argon2 / scrypt
import bcrypt
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))
# Verify
bcrypt.checkpw(password.encode(), hashed)

# ✅ Argon2 (khuyến nghị nhất hiện tại)
from argon2 import PasswordHasher
ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)
hashed = ph.hash(password)
ph.verify(hashed, password)

# ✅ Django — tự động dùng PBKDF2
from django.contrib.auth.hashers import make_password, check_password
```

### JWT — Lỗi thường gặp

```python
# ❌ Algorithm confusion attack
# Không specify algorithm → attacker có thể dùng 'none'
jwt.decode(token, secret)  # Vulnerable

# ❌ Weak secret
jwt.encode(payload, "secret", algorithm="HS256")
jwt.encode(payload, "password", algorithm="HS256")

# ✅ Luôn specify algorithm
jwt.decode(token, secret, algorithms=["HS256"])  # Explicit algorithm list

# ✅ Validate tất cả claims
jwt.decode(
    token, secret,
    algorithms=["HS256"],
    options={
        "verify_exp": True,      # Check expiration
        "verify_iat": True,      # Check issued at
        "require": ["exp", "iat", "sub"]  # Require essential claims
    }
)

# ❌ Lưu JWT sensitive data trong localStorage (XSS risk)
# ✅ Dùng httpOnly cookie
Set-Cookie: token=...; HttpOnly; Secure; SameSite=Strict
```

### Broken Access Control / IDOR

```python
# ❌ Vulnerable — IDOR (Insecure Direct Object Reference)
@app.route('/api/invoice/<int:invoice_id>')
def get_invoice(invoice_id):
    invoice = Invoice.query.get(invoice_id)
    return jsonify(invoice.to_dict())
    # User có thể thay invoice_id để xem invoice của người khác!

# ✅ Luôn filter theo current user
@app.route('/api/invoice/<int:invoice_id>')
@login_required
def get_invoice(invoice_id):
    invoice = Invoice.query.filter_by(
        id=invoice_id,
        user_id=current_user.id  # Chỉ trả về của user hiện tại
    ).first_or_404()
    return jsonify(invoice.to_dict())

# ✅ Dùng UUID thay vì sequential ID (harder to guess)
import uuid
invoice_id = str(uuid.uuid4())  # Thay vì 1, 2, 3...
```

---

## Sensitive Data Exposure

```python
# ❌ Log sensitive data
logger.info(f"User login: email={email}, password={password}")
logger.debug(f"Payment: card={card_number}, cvv={cvv}")
print(f"API call with key: {api_key}")

# ✅ Mask sensitive fields
logger.info(f"User login: email={email}")
logger.debug(f"Payment: card=****{card_number[-4:]}")

# ❌ Return sensitive data trong response
return jsonify(user.__dict__)  # Có thể include password_hash, token, etc.

# ✅ Whitelist fields được return
return jsonify({
    'id': user.id,
    'email': user.email,
    'name': user.name
    # Không include: password_hash, reset_token, admin_notes
})

# ❌ Store sensitive data plaintext
db.execute("INSERT INTO users (email, ssn) VALUES (?, ?)", (email, ssn))

# ✅ Encrypt sensitive fields at rest
from cryptography.fernet import Fernet
key = Fernet.generate_key()  # Store key in secret manager, NOT database
f = Fernet(key)
encrypted_ssn = f.encrypt(ssn.encode())
db.execute("INSERT INTO users (email, ssn_encrypted) VALUES (?, ?)", (email, encrypted_ssn))
```

---

## File Upload Security

```python
# ❌ Vulnerable
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    file.save(f'/var/www/uploads/{file.filename}')  # Path traversal + RCE risk!

# ✅ Đầy đủ validation
import os, magic
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}
ALLOWED_MIMETYPES = {'image/png', 'image/jpeg', 'image/gif', 'application/pdf'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@app.route('/upload', methods=['POST'])
@login_required
def upload():
    file = request.files['file']

    # 1. Validate filename
    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        abort(400, "File type not allowed")

    # 2. Validate MIME type (đọc từ file content, không phải từ header!)
    content = file.read(1024)
    mime = magic.from_buffer(content, mime=True)
    file.seek(0)
    if mime not in ALLOWED_MIMETYPES:
        abort(400, "Invalid file content")

    # 3. Validate size
    file.seek(0, 2)  # Seek to end
    if file.tell() > MAX_FILE_SIZE:
        abort(400, "File too large")
    file.seek(0)

    # 4. Lưu với random tên (không theo tên user cung cấp)
    import uuid
    safe_name = f"{uuid.uuid4()}.{ext}"

    # 5. Lưu NGOÀI webroot (không serve trực tiếp)
    upload_path = os.path.join('/var/uploads_private', safe_name)
    file.save(upload_path)

    # 6. Serve qua endpoint có auth, không expose path
    return jsonify({'file_id': safe_name})
```

---

## Dependency Scanning

```bash
# Python
pip install pip-audit
pip-audit                          # Scan tất cả packages
pip-audit -r requirements.txt     # Scan từ requirements file
pip-audit --fix                    # Auto-fix nếu có version an toàn hơn

# Node.js
npm audit
npm audit fix
npx better-npm-audit audit --level high  # Chỉ show high/critical

# Ruby
bundle audit check --update

# Java — OWASP Dependency Check
mvn org.owasp:dependency-check-maven:check

# Docker image scanning
docker scout cves myimage:latest
trivy image myimage:latest
```

---

## Security Headers

```python
# Flask — flask-talisman
from flask_talisman import Talisman
Talisman(app,
    content_security_policy={
        'default-src': "'self'",
        'script-src': ["'self'", 'cdn.trusted.com'],
        'object-src': "'none'",
    },
    strict_transport_security=True,
    strict_transport_security_max_age=31536000,
    x_content_type_options=True,
    x_frame_options='DENY',
    referrer_policy='strict-origin-when-cross-origin'
)

# Express.js — helmet
const helmet = require('helmet');
app.use(helmet());
app.use(helmet.contentSecurityPolicy({
    directives: {
        defaultSrc: ["'self'"],
        scriptSrc: ["'self'"],
        objectSrc: ["'none'"],
    }
}));
```

---

## Output Format — Security Review

```markdown
## Security Review: [Tên module/file]

### Executive Summary
[1-2 câu: overall risk level + critical findings count]

**Phân bổ:** 🔴 X Critical | 🟠 X High | 🟡 X Medium | 🟢 X Low

---

### 🔴 Critical

**[CWE-89] SQL Injection — Line 42**
```python
# Vulnerable code
query = "SELECT * FROM users WHERE id = " + user_id
```
**Rủi ro:** Attacker có thể đọc/xóa toàn bộ database, bypass authentication.
**Fix:**
```python
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
```
**References:** [OWASP A03](https://owasp.org/Top10/A03_2021-Injection/)

---

### 🟠 High

[Tương tự format]

---

### Điểm tốt
[Security practices đang làm đúng — quan trọng để team tiếp tục duy trì]

### Đề xuất hardening thêm
[Defense-in-depth suggestions không phải vulnerabilities]
```
