# OWASP Vulnerable Flask Demo

## Purpose

This small Flask application is an educational cybersecurity internship project.
The `vulnerable/` application deliberately demonstrates common OWASP web
application vulnerabilities in a controlled local environment. A corresponding
`secure/` implementation will be created later for comparison.

## Educational disclaimer

This project is for local learning and authorized testing only. Its insecure
behaviors are intentional and must not be copied into a real application.

**Never deploy this application publicly or expose it to an untrusted network.**

## Technology stack

- Python
- Flask
- SQLite
- HTML and Jinja templates

## Project structure

```text
OWASP-Demo/
├── README.md
├── vulnerable/
│   ├── app.py              # Routes and intentional vulnerabilities
│   ├── database.py         # SQLite setup and helpers
│   ├── users.db            # Local demonstration data
│   ├── requirements.txt
│   ├── static/
│   │   └── uploads/        # Intentionally unsafe upload location
│   └── templates/          # Jinja page templates
└── secure/                 # Reserved for the later secure implementation
```

## Run the vulnerable application

From the project root on Windows:

```powershell
.\venv\Scripts\Activate.ps1
Set-Location vulnerable
python app.py
```

Open `http://127.0.0.1:5000/` in a browser. The local database initializes
automatically and adds any missing sample accounts.

If a virtual environment does not yet exist, create one from the project root:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r vulnerable\requirements.txt
```

## Demo credentials

| Username | Password | Name |
| --- | --- | --- |
| `alice` | `alice123` | Alice Johnson |
| `bob` | `bob123` | Bob Smith |
| `charlie` | `charlie123` | Charlie Davis |

Passwords are deliberately stored as plaintext for this demonstration.

## Vulnerabilities and high-level demonstrations

| Vulnerability | Location | High-level demonstration |
| --- | --- | --- |
| SQL Injection | Login | Submit SQL syntax in login fields to alter the concatenated authentication query. |
| Plaintext Password Storage | SQLite `users` table | Inspect the local database and observe readable sample passwords. |
| Reflected XSS | Search | Submit HTML or script markup as a search term and observe it reflected in the response. |
| Stored XSS | Feedback | Save HTML or script markup as feedback, then revisit Feedback to observe it rendered from SQLite. |
| IDOR | Profile | Sign in as one user, then change `/profile?id=` to another sample user ID. |
| Broken Access Control | Admin | Sign in as Bob or Charlie and visit `/admin`; the page is still available. |
| Missing CSRF Protection | Profile update | While signed in, submit a cross-site form POST to `/profile` to change the display name. |
| Unrestricted File Upload | Upload | Upload a harmless file with an otherwise disallowed extension and observe that it is accepted unchanged. |
| Directory Traversal | Download | Request `/download?file=../../app.py` to escape the uploads path and read application source. |
| Weak Session Management | Login/session | Review the known secret, username-only session data, and missing session rotation after login. |
| Debug Mode / Security Misconfiguration | Application startup | Review `app.run(debug=True)` in `app.py`. |
| Hardcoded Secret Key | Application configuration | Review the fixed `demo-secret-key` value in `app.py`. |

The source comments contain the specific harmless demonstration examples. Run
them only against this local application.

## Important safety note

The `vulnerable/` folder is deliberately unsafe. Do not use it as a production
starting point, deploy it publicly, or connect it to real data. The future
`secure/` version will keep the learning features while applying appropriate
security controls.
