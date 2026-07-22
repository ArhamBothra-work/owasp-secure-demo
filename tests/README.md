# OWASP Vulnerable Demo - Automated Verification Suite

This directory contains an automated test suite that verifies all intentional vulnerabilities in the Flask OWASP Demo application.

## Overview

The verification suite tests 11 different vulnerability categories:

1. **SQL Injection** - Authentication bypass via unsanitized user input
2. **Reflected XSS** - Unescaped search query reflected in response
3. **Stored XSS** - Malicious feedback payload stored and rendered
4. **IDOR** - Access another user's profile without authorization
5. **Broken Access Control** - Any authenticated user can access admin panel
6. **CSRF** - Profile updates accepted without CSRF token
7. **Unrestricted File Upload** - HTML files accepted without validation
8. **Directory Traversal** - Path traversal to read files outside upload directory
9. **Hardcoded Secret Key** - Weak, hardcoded session secret in source code
10. **Debug Mode** - Flask debug mode enabled in production
11. **Plaintext Passwords** - User passwords stored unencrypted in database

## Requirements

- Python 3.6+
- `requests` library
- Flask server running on `http://127.0.0.1:5000`

Install dependencies:
```bash
pip install requests
```

## Usage

1. Start the Flask OWASP Demo application:
```bash
cd vulnerable
python app.py
```

2. In another terminal, run the verification suite:
```bash
python tests/vulnerability_suite.py
```

Or make it executable:
```bash
chmod +x tests/vulnerability_suite.py
./tests/vulnerability_suite.py
```

## Output

The test suite will print:
- ✅ PASS for each successfully demonstrated vulnerability
- ❌ FAIL if a vulnerability is not found or tests encounter errors
- A detailed summary at the end showing total passes and failures

Example output:
```
======================================================================
OWASP VULNERABLE DEMO - AUTOMATED VERIFICATION SUITE
======================================================================

Target Server: http://127.0.0.1:5000
App Directory: .../vulnerable

Starting vulnerability tests...

✅ PASS | SQL Injection Authentication Bypass
      Details: Payload: ' OR '1'='1 | Response URL: http://127.0.0.1:5000/dashboard

✅ PASS | Reflected XSS Payload Unescaped
      Details: Payload in response unescaped: True

...

======================================================================
VULNERABILITY VERIFICATION SUITE - SUMMARY
======================================================================

Total Tests: 11
✅ Passed: 11
❌ Failed: 0

🎯 All vulnerabilities successfully demonstrated!

Detailed Results:
----------------------------------------------------------------------
✅ PASS | SQL Injection Authentication Bypass
✅ PASS | Reflected XSS Payload Unescaped
...
======================================================================
```

## Test Details

### Test 1: SQL Injection Authentication Bypass
- **Payload**: `' OR '1'='1` as username
- **Expected**: Login accepted despite invalid password
- **Verification**: Successful redirect to dashboard

### Test 2: Reflected XSS Payload Unescaped
- **Payload**: `<script>alert('Reflected XSS')</script>` in search query
- **Expected**: Payload appears unescaped in response
- **Verification**: `<script>` tag found, not `&lt;script&gt;`

### Test 3: Stored XSS Payload Persisted and Rendered
- **Payload**: `<img src=x onerror='alert("Stored XSS")'>` in feedback
- **Expected**: Payload stored in database and rendered on page load
- **Verification**: Payload found unescaped in subsequent page views

### Test 4: IDOR - Access Another User's Profile
- **Action**: Access `/profile?id=2` while logged in as user id=1
- **Expected**: Successfully view another user's profile details
- **Verification**: Bob's profile visible without authorization

### Test 5: Broken Access Control - Admin Access
- **Action**: Access `/admin` as regular authenticated user
- **Expected**: Admin page accessible without role verification
- **Verification**: Admin content displayed

### Test 6: CSRF - Missing CSRF Token Protection
- **Action**: POST to `/profile` without CSRF token
- **Expected**: Request accepted and processed
- **Verification**: Form has no CSRF token field and update succeeds

### Test 7: Unrestricted File Upload - HTML File
- **Action**: Upload `malicious.html` with executable content
- **Expected**: File accepted and stored without validation
- **Verification**: Upload successful, filename in response

### Test 8: Directory Traversal - Read app.py
- **Payload**: `../../app.py` as file parameter
- **Expected**: File contents returned from outside upload directory
- **Verification**: Python source code and Flask markers found

### Test 9: Hardcoded Secret Key in Source
- **Check**: Source code inspection of `app.py`
- **Expected**: Hardcoded weak secret key present
- **Verification**: `secret_key = "demo-secret-key"` found in source

### Test 10: Debug Mode Enabled
- **Check**: Source code inspection of `app.py`
- **Expected**: Flask debug mode explicitly enabled
- **Verification**: `app.run(debug=True)` found in source

### Test 11: Plaintext Passwords in Database
- **Check**: Direct SQLite database inspection
- **Expected**: User passwords stored as plaintext
- **Verification**: Password field contains readable plaintext string

## Notes

- Tests are designed to be non-destructive and educational
- All tests continue running even if one fails
- No modifications are made to the application or database
- Some tests may need the Flask server to be freshly started
- Database assertions may fail if database has been heavily modified

## Exit Codes

- **0**: All tests passed (all vulnerabilities demonstrated)
- **1**: One or more tests failed (vulnerabilities not found)

## For Educational Use Only

This suite is designed for educational purposes only. Do not use it to attack
systems you don't own or have permission to test. These vulnerabilities are
intentionally left in place in this demo application for learning purposes.
