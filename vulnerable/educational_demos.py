"""
Educational Demonstration Helpers for OWASP Vulnerable Demo

This module provides functions to create realistic, educational demonstrations
of security vulnerabilities without making the application actually malicious.

All demonstrations are fictional and designed for learning purposes only.
"""

# Fictional company data for educational demonstrations
FICTIONAL_COMPANY_DATA = {
    "company_name": "Acme Corporation",
    "database_version": "SQLite 3.42.0",
    "admin_email": "admin@acme.local",
    "employees": [
        {"id": 1, "name": "Alice Johnson", "dept": "Engineering", "salary_grade": "Senior"},
        {"id": 2, "name": "Bob Smith", "dept": "Finance", "salary_grade": "Manager"},
        {"id": 3, "name": "Charlie Brown", "dept": "HR", "salary_grade": "Director"},
        {"id": 4, "name": "Diana Martinez", "dept": "Operations", "salary_grade": "Staff"},
        {"id": 5, "name": "Eve Wilson", "dept": "Security", "salary_grade": "Senior"},
    ],
    "internal_files": {
        "config.json": "Database credentials, API keys, and internal settings",
        "payroll_2024.csv": "Employee compensation and benefits data",
        "employee_records.db": "Complete employee personnel records and history",
        "incident_reports.txt": "Security and compliance incident documentation",
        "backup_keys.pem": "System backup and encryption keys",
    },
    "sensitive_records": [
        {"emp_id": 1, "full_name": "Alice Johnson", "ssn_partial": "***-**-1234", "salary": "Confidential"},
        {"emp_id": 2, "full_name": "Bob Smith", "ssn_partial": "***-**-5678", "salary": "Confidential"},
        {"emp_id": 3, "full_name": "Charlie Brown", "ssn_partial": "***-**-9012", "salary": "Confidential"},
    ]
}


def get_sql_injection_admin_dashboard():
    """Generate a fictional admin dashboard showing SQL injection impact."""
    return {
        "title": "Admin Database Dashboard",
        "message": "This page demonstrates what an attacker could access via SQL Injection.",
        "data": FICTIONAL_COMPANY_DATA["employees"],
        "database_info": {
            "version": FICTIONAL_COMPANY_DATA["database_version"],
            "tables": ["users", "employees", "payroll", "incidents", "confidential_data"],
            "records_exposed": len(FICTIONAL_COMPANY_DATA["employees"]) * 100,
        }
    }


def get_xss_compromise_screen():
    """Generate an educational 'Website Compromised' screen for XSS demonstration."""
    return {
        "title": "Website Compromised - Educational Demonstration",
        "message": "This page has been defaced to demonstrate the impact of XSS vulnerabilities.",
        "impacts": [
            "User data could be stolen (passwords, sessions, personal information)",
            "Malware could be injected into the page",
            "The page could redirect to phishing sites",
            "Site functionality could be completely broken",
            "Trust in the website would be permanently damaged",
        ],
        "recommendation": "Always escape user input and use Content Security Policy headers.",
    }


def get_csrf_unauthorized_change():
    """Generate a demonstration of unauthorized CSRF changes."""
    return {
        "title": "Unauthorized Change Detected - CSRF Demonstration",
        "message": "This demonstrates how CSRF attacks can make changes on your behalf without consent.",
        "changes_made": [
            {"field": "Profile Name", "from": "Original Name", "to": "HACKED by CSRF"},
            {"field": "Email", "from": "user@company.com", "to": "attacker@evil.com"},
            {"field": "Bio", "from": "Normal bio", "to": "Redirects to malicious site"},
        ],
        "risk": "Without CSRF protection, attackers can change your settings, transfer funds, or perform any action you can perform.",
        "protection": "Modern apps use CSRF tokens to verify requests come from legitimate sources.",
    }


def get_file_upload_phishing_demo():
    """Generate a phishing demonstration page."""
    return {
        "title": "File Upload Vulnerability - Phishing Demonstration",
        "warning": "This is an EDUCATIONAL SIMULATION showing how uploaded files can be exploited.",
        "scenario": "An attacker uploads an HTML file that looks like a login page",
        "impact": [
            "Users could be tricked into entering credentials on the fake page",
            "The attacker captures the credentials and gains account access",
            "Sensitive data can be exfiltrated from the user's browser",
            "Malware can be distributed to visiting users",
        ],
        "best_practices": [
            "Validate file types on both client and server side",
            "Store uploads outside the web root",
            "Sanitize filenames and prevent script execution",
            "Implement file size limits",
            "Use antivirus scanning for uploaded files",
        ],
    }


def get_directory_traversal_files():
    """Generate fictional files that could be accessed via directory traversal."""
    return {
        "title": "Directory Traversal - Unauthorized File Access",
        "message": "These fictional files demonstrate what an attacker could access.",
        "files": FICTIONAL_COMPANY_DATA["internal_files"],
        "risk": "Without proper path validation, attackers can read any file the web server has access to.",
        "impact": [
            "Database credentials exposed",
            "Employee information compromised",
            "Configuration files revealing system architecture",
            "Backup keys allowing restoration of systems",
            "Incident reports showing security weaknesses",
        ],
    }


def get_idor_unauthorized_profiles():
    """Generate unauthorized user profiles accessible via IDOR."""
    return {
        "title": "IDOR - Unauthorized Profile Access",
        "message": "These profiles should only be accessible to their owners, but IDOR allows access.",
        "profiles": FICTIONAL_COMPANY_DATA["employees"],
        "risk": "Without authorization checks, attackers can view and modify any user's profile.",
    }


def get_broken_access_control_dashboard():
    """Generate a realistic admin dashboard for Broken Access Control demonstration."""
    return {
        "title": "Admin Control Panel",
        "warning": "EDUCATIONAL DEMONSTRATION: Any authenticated user can access this admin panel.",
        "message": "In a real system, only administrators should see this data.",
        "sections": {
            "employee_records": {
                "title": "Employee Database",
                "count": len(FICTIONAL_COMPANY_DATA["employees"]),
                "data": FICTIONAL_COMPANY_DATA["employees"],
            },
            "system_info": {
                "title": "System Information",
                "data": {
                    "app_version": "1.0.0-vulnerable",
                    "database": "SQLite 3.42.0",
                    "debug_mode": "ENABLED",
                    "session_timeout": "Never",
                    "password_hashing": "None (Plaintext)",
                }
            },
            "recent_activity": {
                "title": "System Activity Log",
                "data": [
                    {"timestamp": "2024-01-15 10:30", "user": "alice", "action": "Logged in"},
                    {"timestamp": "2024-01-15 10:35", "user": "bob", "action": "Viewed employee records"},
                    {"timestamp": "2024-01-15 10:40", "user": "charlie", "action": "Modified settings"},
                ]
            }
        }
    }
