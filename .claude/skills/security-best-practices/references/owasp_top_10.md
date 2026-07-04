# OWASP Top 10 - 2023 Reference

Source: https://owasp.org/www-project-top-ten/

## A01: Broken Access Control (moved up from #5)

**Description:** Restrictions on what authenticated users can do are not enforced.

**Attack vectors:**
- Accessing another user's account by modifying URL parameters
- Elevating privileges (acting as admin without being one)
- Accessing API without authentication
- CORS misconfiguration allowing unauthorized access

**Prevention:**
- Deny by default (whitelist, not blacklist)
- Implement access control once, reuse throughout
- Log access failures and alert on repeated failures
- Rate limit API access

---

## A02: Cryptographic Failures (was Sensitive Data Exposure)

**Description:** Failures related to cryptography that often lead to data exposure.

**Common failures:**
- Data transmitted in cleartext (HTTP, FTP, SMTP)
- Weak/outdated crypto algorithms (MD5, SHA1, RC4)
- Hardcoded passwords or cryptographic keys
- Missing encryption for sensitive data at rest

**Prevention:**
- Classify data by sensitivity
- Don't store sensitive data unnecessarily
- Encrypt all sensitive data at rest
- Use strong, up-to-date algorithms (AES-256, RSA-2048+)
- Never use legacy protocols (SSL, TLS < 1.2)

---

## A03: Injection

**Description:** User-supplied data sent to interpreter as part of a command or query.

**Types:**
- SQL Injection
- NoSQL Injection
- OS Command Injection
- LDAP Injection
- XPath Injection
- HTML/Script Injection (XSS)

**Prevention:**
- Use parameterized queries / prepared statements
- Use safe APIs that avoid interpreter entirely
- Validate and sanitize all input server-side
- Use LIMIT to prevent mass data disclosure on SQL injection

---

## A04: Insecure Design

**Description:** Missing or ineffective control design — not an implementation bug.

**Examples:**
- Password recovery using "security questions"
- No rate limiting on brute-force-able endpoints
- Storing credit card data when not needed
- No separation of privileged vs. regular users

**Prevention:**
- Use threat modeling for authentication, access control, business logic
- Write secure design patterns and use them
- Integrate security requirements into user stories
- Consider abuse cases alongside use cases

---

## A05: Security Misconfiguration

**Description:** Missing appropriate security hardening across any part of the stack.

**Common issues:**
- Default credentials unchanged
- Unnecessary features enabled (ports, services, pages, accounts)
- Error handling reveals stack traces
- Latest security patches not applied
- Security headers missing (CORS, CSP, HSTS)

**Prevention:**
- Minimal platform — remove unused features
- Review and update configurations as part of patch management
- Segmented architecture for good separation
- Send security directives to clients (security headers)

---

## A06: Vulnerable and Outdated Components

**Description:** Using components with known vulnerabilities.

**Examples:**
- Not knowing versions of components used
- Not scanning for vulnerabilities regularly
- Not upgrading underlying platforms, frameworks, dependencies

**Prevention:**
- Remove unused dependencies, features, files
- Continuously inventory component versions
- Monitor CVE and NVD for vulnerabilities
- Use tools: OWASP Dependency Check, Snyk, npm audit, Safety (Python)

---

## A07: Identification and Authentication Failures (was Broken Authentication)

**Description:** Confirmation of user identity, authentication, and session management issues.

**Common failures:**
- Permits brute force or credential stuffing attacks
- Permits default, weak, or well-known passwords
- Uses weak credential recovery (knowledge-based answers)
- Uses plain text, encrypted, or weakly hashed passwords
- Missing or ineffective multi-factor authentication
- Session IDs exposed in URL
- Session IDs not rotated after login

**Prevention:**
- Implement MFA where possible
- Do not ship/deploy with default credentials
- Implement weak-password checks against top 10,000 passwords list
- Align password length, complexity, and rotation with NIST 800-63b
- Limit/delay failed login attempts, log all failures

---

## A08: Software and Data Integrity Failures

**Description:** Code and infrastructure that does not protect against integrity violations.

**Examples:**
- Application relies on plugins from untrusted sources
- Insecure CI/CD pipeline
- Auto-update without integrity verification
- Insecure deserialization

**Prevention:**
- Use digital signatures to verify software/data integrity
- Ensure libraries and dependencies come from trusted repos
- Ensure CI/CD pipeline has proper segregation, configuration, and access control
- Don't send unsigned/unencrypted serialized data to untrusted clients

---

## A09: Security Logging and Monitoring Failures

**Description:** Insufficient logging and monitoring enables attackers to stay undetected.

**What should be logged:**
- All authentication events (success and failure)
- Access control failures
- Input validation failures
- Application errors
- High-value transactions

**What NOT to log:**
- Passwords or credentials
- PII (names, emails, SSN) — use user IDs instead
- Session tokens
- Credit card numbers

**Prevention:**
- Ensure logs include context (user, IP, timestamp, what happened)
- Use log management solution (ELK, Splunk, etc.)
- Set up alerts for suspicious activity
- Establish incident response and recovery plan

---

## A10: Server-Side Request Forgery (SSRF)

**Description:** Flaws occur when a web app fetches a remote resource without validating the URL.

**Attack vectors:**
- Access internal services behind firewalls (AWS metadata service)
- Scan internal network
- Read local files via file:// protocol
- Access cloud provider metadata endpoints

**Example:**
```
# Vulnerable: user controls the URL
url = request.args.get('url')
response = requests.get(url)  # Attacker uses: http://169.254.169.254/latest/meta-data/

# Fixed: whitelist allowed domains
ALLOWED_DOMAINS = ['api.trustedservice.com', 'cdn.example.com']
parsed = urlparse(url)
if parsed.netloc not in ALLOWED_DOMAINS:
    return error("Domain not allowed")
```

**Prevention:**
- Sanitize and validate all client-supplied input data
- Enforce URL schema, port, and destination with allowlist
- Don't send raw responses to clients
- Disable HTTP redirections

---

## Quick Reference Card

| # | Name | Key Prevention |
|---|------|----------------|
| A01 | Broken Access Control | Deny by default, server-side checks |
| A02 | Cryptographic Failures | Encrypt sensitive data, use modern algorithms |
| A03 | Injection | Parameterized queries, input validation |
| A04 | Insecure Design | Threat modeling, secure design patterns |
| A05 | Security Misconfiguration | Minimal platform, security headers |
| A06 | Vulnerable Components | Dependency scanning, keep updated |
| A07 | Auth Failures | MFA, strong passwords, session management |
| A08 | Integrity Failures | Digital signatures, secure CI/CD |
| A09 | Logging Failures | Log auth events, set up alerts |
| A10 | SSRF | URL allowlists, block internal IP ranges |
