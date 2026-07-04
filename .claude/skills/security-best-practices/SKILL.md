---
name: security-best-practices
description: |
  Security review checklist based on OWASP Top 10. Identify common 
  vulnerabilities, authentication/authorization issues, and data protection 
  concerns. Use this in parallel with code-review-checklist.
---

# Security Best Practices

## Overview

Security is not optional. Use this checklist to identify common vulnerabilities 
following OWASP (Open Web Application Security Project) standards.

## OWASP Top 10 Checks (2023)

### 1️⃣ Broken Access Control

**What to check:**
- Are there role-based access controls (RBAC) implemented?
- Can users access resources they shouldn't?
- Are permission checks done server-side (not client-side)?

**Code to look for (❌ BAD):**
```python
# Client-side permission check (user can bypass)
if current_user.role == "admin":
    delete_user(user_id)  # ❌ Not checked server-side

# No access control at all
@app.route("/users/<user_id>")
def get_user(user_id):
    return database.get_user(user_id)  # ❌ Anyone can access any user
```

**Better approach (✅ GOOD):**
```python
from functools import wraps

def require_admin(f):
    """Decorator to verify admin role server-side"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin:  # Server-side check
            return {"error": "Unauthorized"}, 403
        return f(*args, **kwargs)
    return decorated

@app.route("/users/<user_id>", methods=["DELETE"])
@require_admin
def delete_user(user_id):
    return database.delete_user(user_id)  # Only admins can call
```

**Checklist:**
- [ ] Authorization checks happen server-side
- [ ] Users cannot bypass permissions via URL manipulation
- [ ] API endpoints validate user has permission
- [ ] Admin functions require admin role

---

### 2️⃣ Cryptographic Failures

**What to check:**
- Are passwords hashed (not stored in plaintext)?
- Is sensitive data encrypted in transit (HTTPS)?
- Are API keys/secrets NOT hardcoded?

**Code to look for (❌ BAD):**
```python
# ❌ Password in plaintext
database.save_password(username, password)

# ❌ API key hardcoded
API_KEY = "sk_live_12345abcde"

# ❌ Secrets in environment file that's committed
SECRET_KEY = "my-super-secret-key"  # In .env file (git tracked)

# ❌ Unencrypted sensitive data
user_ssn = "123-45-6789"  # Stored as-is in database
```

**Better approach (✅ GOOD):**
```python
from werkzeug.security import generate_password_hash, check_password_hash
import os
from cryptography.fernet import Fernet

# Password hashing
hashed = generate_password_hash(password, method='pbkdf2:sha256')
if check_password_hash(hashed, provided_password):
    authenticate_user()

# API key from environment (not hardcoded)
API_KEY = os.environ.get("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable not set")

# Encrypt sensitive data
cipher = Fernet(encryption_key)
encrypted_ssn = cipher.encrypt(ssn.encode())
```

**Checklist:**
- [ ] Passwords hashed with strong algorithm (bcrypt, scrypt, Argon2)
- [ ] No hardcoded API keys, secrets, or credentials
- [ ] Secrets loaded from environment variables only
- [ ] Sensitive data encrypted at rest
- [ ] HTTPS enforced (not HTTP)
- [ ] No sensitive data in logs

---

### 3️⃣ Injection (SQL Injection, Command Injection, etc.)

**What to check:**
- Are database queries parameterized?
- Is user input validated before use?
- Are OS commands constructed safely?

**Code to look for (❌ BAD):**
```python
# ❌ SQL Injection vulnerability
user_id = request.args.get("id")
query = f"SELECT * FROM users WHERE id = {user_id}"
result = database.execute(query)

# ❌ Command injection vulnerability
filename = request.args.get("file")
os.system(f"cat {filename}")

# ❌ No input validation
email = request.json["email"]
database.save_user(email)  # What if it's not a valid email?
```

**Better approach (✅ GOOD):**
```python
# Parameterized queries (prevents SQL injection)
result = database.execute(
    "SELECT * FROM users WHERE id = ?",
    [user_id]
)

# Use subprocess safely (not os.system)
import subprocess
result = subprocess.run(
    ["cat", filename],  # Arguments as list, not string
    capture_output=True,
    check=True
)

# Validate input
import re
email = request.json.get("email", "").strip()
if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
    return {"error": "Invalid email"}, 400
database.save_user(email)
```

**Checklist:**
- [ ] All database queries use parameterized queries
- [ ] User input validated and sanitized
- [ ] No string concatenation in SQL queries
- [ ] Shell commands use subprocess (not os.system)
- [ ] File paths validated (no path traversal)

---

### 4️⃣ Insecure Design

**What to check:**
- Are there missing authentication requirements?
- Is rate limiting implemented?
- Are critical operations protected?

**Code to look for (❌ BAD):**
```python
# ❌ No rate limiting on login (brute force possible)
@app.route("/login", methods=["POST"])
def login():
    return authenticate(request.json)

# ❌ No CSRF protection
@app.route("/transfer", methods=["POST"])
def transfer_money():
    amount = request.json["amount"]
    transfer(amount)  # No CSRF token check
```

**Better approach (✅ GOOD):**
```python
from flask_limiter import Limiter

limiter = Limiter(app)

# Rate limit on login (max 5 attempts per hour)
@app.route("/login", methods=["POST"])
@limiter.limit("5 per hour")
def login():
    return authenticate(request.json)

# CSRF protection
from flask_wtf.csrf import csrf_protect

@app.route("/transfer", methods=["POST"])
@csrf_protect
def transfer_money():
    amount = request.json["amount"]
    transfer(amount)  # CSRF token validated automatically
```

**Checklist:**
- [ ] Authentication required for sensitive operations
- [ ] Rate limiting on auth endpoints (login, password reset)
- [ ] CSRF protection on state-changing operations
- [ ] Account lockout after failed attempts
- [ ] Sensitive operations require additional verification

---

### 5️⃣ Broken Authentication

**What to check:**
- Are passwords sufficiently complex?
- Is MFA (multi-factor authentication) offered?
- Are sessions managed securely?
- Is password reset secure?

**Code to look for (❌ BAD):**
```python
# ❌ Weak password requirements
if len(password) < 4:  # Way too short
    return "Password OK"

# ❌ Credentials sent in URL
return redirect(f"/callback?token={auth_token}")

# ❌ Session tokens not secure
session_token = user_id  # Easily guessable
request.session["token"] = session_token

# ❌ Password reset without verification
@app.route("/reset-password/<user_id>")
def reset_password(user_id):
    return database.reset_password(user_id)  # No email verification
```

**Better approach (✅ GOOD):**
```python
# Strong password requirements
PASSWORD_REGEX = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{12,}$"
if not re.match(PASSWORD_REGEX, password):
    return "Password must be 12+ chars with upper, lower, number, special char", 400

# Use secure headers, not URL params
response = redirect("/callback")
response.set_cookie("auth_token", auth_token, httponly=True, secure=True)
return response

# Cryptographically secure session tokens
import secrets
session_token = secrets.token_urlsafe(32)  # Unguessable
request.session["token"] = session_token

# Password reset with email verification
@app.route("/reset-password-request", methods=["POST"])
def reset_password_request():
    email = request.json["email"]
    token = secrets.token_urlsafe(32)
    save_reset_token(email, token)  # Store temporarily
    send_reset_email(email, token)  # User must click link
    return "Check your email"
```

**Checklist:**
- [ ] Password policy enforced (8+ chars, mix of types, not common)
- [ ] Passwords compared securely (timing-safe comparison)
- [ ] Session tokens are cryptographically random
- [ ] Tokens don't expire too quickly (but have max lifetime)
- [ ] Password reset requires email verification
- [ ] Sensitive data never in URLs
- [ ] Cookies marked as HttpOnly and Secure

---

### 6️⃣ Sensitive Data Exposure

**What to check:**
- Is PII (personally identifiable information) protected?
- Are error messages generic (don't leak info)?
- Are debug/stack traces exposed?

**Code to look for (❌ BAD):**
```python
# ❌ Error messages leak information
try:
    user = database.get_user(user_id)
except Exception as e:
    return f"Error: {e}"  # Exposes database structure

# ❌ Detailed stack trace in production
@app.errorhandler(500)
def handle_error(e):
    return str(e), 500  # Shows full traceback

# ❌ Logging sensitive data
logger.info(f"User {email} logged in with password {password}")

# ❌ PII in responses
return {
    "user": {
        "name": user.name,
        "email": user.email,
        "ssn": user.ssn,  # ❌ Sensitive
        "ip_address": user.ip_address  # ❌ Sensitive
    }
}
```

**Better approach (✅ GOOD):**
```python
# Generic error messages in production
try:
    user = database.get_user(user_id)
except Exception as e:
    logger.error(f"Database error: {e}")  # Log details
    return "An error occurred. Please try again.", 500  # Generic message

# Custom error handler
@app.errorhandler(500)
def handle_error(e):
    logger.exception(e)  # Log exception
    return "Internal server error", 500  # Generic response

# Don't log sensitive data
logger.info(f"User {email} logged in")  # Never log password

# Only return necessary data
return {
    "user": {
        "id": user.id,
        "name": user.name,
        "email": user.email
        # ❌ Don't include: ssn, passwords, credit cards, etc.
    }
}
```

**Checklist:**
- [ ] PII not logged
- [ ] Error messages are generic in production
- [ ] Stack traces not exposed to users
- [ ] Debug mode disabled in production
- [ ] Sensitive fields masked in responses
- [ ] API responses don't include unnecessary data

---

## Quick Reference: What NOT to Do

| ❌ BAD | ✅ FIX |
|--------|--------|
| Plaintext passwords | Hash with bcrypt/Argon2 |
| Hardcoded secrets | Load from environment variables |
| String concatenation in SQL | Use parameterized queries |
| `os.system(user_input)` | Use `subprocess` with list args |
| No authentication | Require auth for sensitive operations |
| No rate limiting | Limit login/reset attempts |
| Detailed error messages | Return generic messages |
| Logging sensitive data | Only log safe info |

## Testing Security

When reviewing, look for security tests:

```python
# Good: Security test
def test_sql_injection_prevented():
    """Verify SQL injection is prevented"""
    malicious_input = "1; DROP TABLE users--"
    result = get_user(malicious_input)
    assert result is None  # Should not work
    assert User.count() > 0  # Table still exists
```

## Resources

- OWASP Top 10 2023: https://owasp.org/www-project-top-ten/
- OWASP Cheat Sheets: https://cheatsheetseries.owasp.org/
- CWE Top 25: https://cwe.mitre.org/top25/
