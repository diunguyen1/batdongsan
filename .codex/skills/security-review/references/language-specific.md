# Language-Specific Security Gotchas

## Python

### Dangerous functions — tránh dùng với user input

```python
# ❌ eval() / exec() — Remote Code Execution
eval(user_input)
exec(user_input)
compile(user_input, '<string>', 'exec')

# ❌ __import__ / importlib với user input
module = __import__(user_input)

# ❌ pickle với untrusted data
import pickle
obj = pickle.loads(user_data)  # RCE

# ❌ yaml.load (không safe)
import yaml
data = yaml.load(user_input)  # Dùng yaml.safe_load

# ❌ subprocess với shell=True
subprocess.run(user_input, shell=True)  # OS injection

# ❌ open() với user-controlled path (không validate)
open(user_path, 'r')

# ❌ requests với unvalidated URL
requests.get(user_url)  # SSRF
```

### Python-specific gotchas

```python
# ❌ Mutable default argument
def add_item(item, lst=[]):
    lst.append(item)    # lst được share giữa các lần gọi!
    return lst

# ❌ assert bị strip ở production với -O flag
assert user.is_admin(), "Not authorized"  # Bị bỏ qua với python -O!
# ✅
if not user.is_admin():
    raise PermissionError("Not authorized")

# ❌ Timing attack trong password comparison
if stored_password == provided_password:  # Regular comparison → timing leak
# ✅
import hmac
if hmac.compare_digest(stored_password, provided_password):  # Constant time

# ❌ Weak random
import random
token = random.randint(100000, 999999)  # Predictable
# ✅
import secrets
token = secrets.randbelow(1000000)
```

---

## JavaScript / TypeScript

### Dangerous patterns

```javascript
// ❌ eval() và variants
eval(userInput);
new Function(userInput)();
setTimeout(userInput, 1000);   // String form = eval
setInterval(userInput, 1000);

// ❌ innerHTML / document.write
element.innerHTML = userInput;
document.write(userInput);

// ❌ prototype pollution
function merge(target, source) {
    for (let key in source) {
        target[key] = source[key];  // Attack: source = {"__proto__": {"admin": true}}
    }
}
// ✅ Check hasOwnProperty
if (source.hasOwnProperty(key) && key !== '__proto__' && key !== 'constructor') {
    target[key] = source[key];
}

// ❌ Regular Expression Denial of Service (ReDoS)
const regex = /^(a+)+$/;
regex.test("a".repeat(50) + "!");  // Catastrophic backtracking → hang

// ❌ Insecure randomness
Math.random()  // Không cryptographically secure
// ✅
crypto.randomBytes(32)                    // Node.js
crypto.getRandomValues(new Uint8Array(32)) // Browser
```

### Node.js specific

```javascript
// ❌ Path traversal
const file = path.join(__dirname, req.params.file);
fs.readFile(file, ...)  // Attack: ../../../etc/passwd

// ✅
const base = path.resolve(__dirname, 'public');
const target = path.resolve(base, req.params.file);
if (!target.startsWith(base + path.sep)) {
    return res.status(403).send('Forbidden');
}

// ❌ Command injection
const { exec } = require('child_process');
exec(`ffmpeg -i ${filename} output.mp4`);  // Shell injection

// ✅
const { execFile } = require('child_process');
execFile('ffmpeg', ['-i', filename, 'output.mp4']);  // Args array, no shell

// ❌ CORS tất cả
app.use(cors());  // Allow * by default

// ❌ npm install --save unknownpackage
// Kiểm tra: npm audit, snyk test, packge reputation
```

### TypeScript gotchas

```typescript
// ❌ Type assertion bỏ qua validation
const data = JSON.parse(userInput) as UserData;  // No runtime check!
// ✅ Validate với Zod
import { z } from 'zod';
const UserSchema = z.object({ name: z.string(), age: z.number().min(0).max(150) });
const data = UserSchema.parse(JSON.parse(userInput));  // Throws if invalid

// ❌ any type tắt type checking
function process(data: any) { ... }
// ✅ unknown + type guard
function process(data: unknown) {
    if (typeof data !== 'object' || data === null) throw new Error('Invalid');
    ...
}
```

---

## Java

```java
// ❌ SQL Injection
String query = "SELECT * FROM users WHERE id = " + userId;
Statement stmt = conn.createStatement();
stmt.executeQuery(query);

// ✅ PreparedStatement
PreparedStatement stmt = conn.prepareStatement(
    "SELECT * FROM users WHERE id = ?"
);
stmt.setInt(1, userId);

// ❌ XML External Entity (XXE)
DocumentBuilderFactory factory = DocumentBuilderFactory.newInstance();
DocumentBuilder builder = factory.newDocumentBuilder();
// Default config → vulnerable to XXE
// ✅ Disable external entities
factory.setFeature("http://xml.org/sax/features/external-general-entities", false);
factory.setFeature("http://xml.org/sax/features/external-parameter-entities", false);
factory.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd", false);

// ❌ Insecure deserialization
ObjectInputStream ois = new ObjectInputStream(socket.getInputStream());
Object obj = ois.readObject();  // Gadget chain → RCE

// ✅ Whitelist deserializable classes
class SafeObjectInputStream extends ObjectInputStream {
    private static final Set<String> ALLOWED_CLASSES = Set.of(
        "com.myapp.SafeClass1", "com.myapp.SafeClass2"
    );
    @Override
    protected Class<?> resolveClass(ObjectStreamClass desc) throws IOException, ClassNotFoundException {
        if (!ALLOWED_CLASSES.contains(desc.getName())) {
            throw new InvalidClassException("Unauthorized deserialization", desc.getName());
        }
        return super.resolveClass(desc);
    }
}

// ❌ Hardcoded credentials
private static final String DB_PASSWORD = "admin123";

// ✅ Environment variables hoặc secrets manager
String dbPassword = System.getenv("DB_PASSWORD");
```

---

## PHP

### PHP là ngôn ngữ có nhiều security pitfalls nhất

```php
// ❌ SQL Injection — PHP cũ
$query = "SELECT * FROM users WHERE id = " . $_GET['id'];
mysql_query($query);  // mysql_* deprecated và unsafe

// ✅ PDO với prepared statements
$stmt = $pdo->prepare("SELECT * FROM users WHERE id = ?");
$stmt->execute([$_GET['id']]);

// ❌ Remote Code Execution
eval($_POST['code']);
system($_GET['cmd']);
passthru($_GET['input']);
exec($_POST['command']);
shell_exec($_GET['cmd']);

// ❌ File inclusion
include($_GET['page'] . '.php');  // LFI/RFI
// Attack: page=../../../../etc/passwd%00
// ✅
$allowed_pages = ['home', 'about', 'contact'];
if (in_array($_GET['page'], $allowed_pages)) {
    include($_GET['page'] . '.php');
}

// ❌ Type juggling (PHP-specific!)
if ($_POST['password'] == true) { ... }  // Loose comparison!
// "0e12345" == "0e98765" → true (scientific notation)
// ✅ Strict comparison
if ($_POST['password'] === $stored_password) { ... }

// ❌ extract() với user input
extract($_POST);  // Tạo variables từ POST data!

// ❌ Disable functions không được set
// php.ini: disable_functions = system, exec, passthru, shell_exec, popen
```

---

## SQL (Database-level security)

```sql
-- ❌ App user có quá nhiều quyền
GRANT ALL PRIVILEGES ON *.* TO 'app_user'@'%';

-- ✅ Principle of least privilege
GRANT SELECT, INSERT, UPDATE ON myapp.* TO 'app_user'@'localhost';
-- Read-only user cho reporting
GRANT SELECT ON myapp.* TO 'report_user'@'localhost';

-- ❌ Stored procedure không validate input
CREATE PROCEDURE get_user(p_id VARCHAR(100))
BEGIN
    SET @query = CONCAT('SELECT * FROM users WHERE id = ', p_id);
    PREPARE stmt FROM @query;
    EXECUTE stmt;  -- Dynamic SQL = SQL injection!
END;

-- ✅ Parameterized stored procedure
CREATE PROCEDURE get_user(p_id INT)
BEGIN
    SELECT * FROM users WHERE id = p_id;  -- Direct param, no dynamic SQL
END;

-- Audit logging
CREATE TABLE audit_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(50),
    table_name VARCHAR(50),
    record_id INT,
    old_values JSON,
    new_values JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
