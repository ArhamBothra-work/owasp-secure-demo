import os
import secrets
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

from database import (
    get_connection,
    get_feedback,
    initialize_database,
    save_feedback,
    verify_password,
)


app = Flask(__name__)

# SECRET_KEY is loaded from the environment so it isn't checked into source
# control. If it's not set (e.g. first local run), fall back to a randomly
# generated key. That fallback is fine for a demo process, but it means
# sessions won't survive a restart -- set SECRET_KEY explicitly for anything
# that needs to persist sessions across app restarts.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

# Secure session cookie settings.
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,   # JS can't read the cookie
    SESSION_COOKIE_SAMESITE="Lax",  # mitigates CSRF on top-level navigations
    SESSION_COOKIE_SECURE=os.environ.get("FLASK_ENV") == "production",
)
# Note: SESSION_COOKIE_SECURE only actually protects you once the app is
# served over HTTPS. It's tied to FLASK_ENV here so local http:// testing
# still works; set FLASK_ENV=production (behind HTTPS) for real deployments.

UPLOAD_DIRECTORY = Path(app.root_path) / "static" / "uploads"
DEMO_SEARCH_ITEMS = [
    "Flask learning guide",
    "OWASP Top 10 overview",
    "SQLite practice notes",
]

ALLOWED_UPLOAD_EXTENSIONS = {"png", "jpg", "jpeg", "pdf", "txt"}

# Simple hardcoded admin allowlist for this demo, so the users table schema
# doesn't need to change. In a real app this would be a column/role table.
ADMIN_USERNAMES = {"alice"}

# Create the local demonstration data whenever the application starts.
initialize_database()
UPLOAD_DIRECTORY.mkdir(exist_ok=True)


def get_current_user():
    """Look up the signed-in user from the only value stored in the session."""
    username = session.get("username")
    if not username:
        return None

    connection = get_connection()
    user = connection.execute(
        "SELECT id, username, full_name FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    connection.close()
    return user


def login_required(view):
    """Redirect visitors to the login page when they are not signed in."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    """Reject any signed-in user who isn't in the admin allowlist."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        current_user = get_current_user()
        if current_user is None:
            session.clear()
            return redirect(url_for("login"))
        if current_user["username"] not in ADMIN_USERNAMES:
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view


# --- CSRF protection -------------------------------------------------------
# Lightweight token-based CSRF protection (no extra dependency). A per-session
# token is generated once, exposed to templates as csrf_token(), and every
# state-changing POST route must include it as a hidden field named
# "csrf_token". Add this to every <form method="post"> in the templates:
#
#   <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">

def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = get_csrf_token


def csrf_protect(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if request.method == "POST":
            submitted_token = request.form.get("csrf_token", "")
            expected_token = session.get("csrf_token", "")
            if not submitted_token or not secrets.compare_digest(
                submitted_token, expected_token
            ):
                abort(400, description="Invalid or missing CSRF token.")
        return view(*args, **kwargs)

    return wrapped_view


@app.after_request
def set_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "img-src 'self' data:;"
    )
    return response


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
@csrf_protect
def login():
    error_message = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template(
                "login.html", error_message="Please enter a username and password."
            )

        connection = get_connection()
        user = connection.execute(
            "SELECT id, username, full_name, password FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        connection.close()

        if user and verify_password(password, user["password"]):
            # Regenerate the session on login: drop any pre-login session
            # data (and its CSRF token) before establishing the new one, so a
            # session fixed before authentication can't be reused afterward.
            session.clear()
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

        error_message = "Invalid username or password."

    return render_template("login.html", error_message=error_message)


@app.route("/dashboard")
@login_required
def dashboard():
    user = get_current_user()
    if user is None:
        session.clear()
        return redirect(url_for("login"))

    return render_template("dashboard.html", full_name=user["full_name"])


@app.route("/search")
def search():
    # Jinja autoescapes variables by default, so as long as search.html
    # renders search_term/results with plain {{ }} (no |safe filter and no
    # {% autoescape false %} block), reflected XSS here is already
    # neutralized by the template engine. Worth double-checking search.html
    # directly, since that's outside this file.
    search_term = request.args.get("query", "").strip()
    results = []

    if search_term:
        lowercase_term = search_term.lower()
        results = [
            item for item in DEMO_SEARCH_ITEMS if lowercase_term in item.lower()
        ]

    return render_template("search.html", search_term=search_term, results=results)


@app.route("/feedback", methods=["GET", "POST"])
@login_required
@csrf_protect
def feedback():
    current_user = get_current_user()
    if current_user is None:
        session.clear()
        return redirect(url_for("login"))

    error_message = None

    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            save_feedback(current_user["id"], message)
            return redirect(url_for("feedback", submitted="1"))
        error_message = "Please enter feedback before submitting."

    feedback_items = get_feedback()
    return render_template(
        "feedback.html",
        error_message=error_message,
        feedback_items=feedback_items,
        submitted=request.args.get("submitted") == "1",
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
@csrf_protect
def profile():
    current_user = get_current_user()
    if current_user is None:
        session.clear()
        return redirect(url_for("login"))

    requested_user_id = request.args.get("id", current_user["id"], type=int)

    if requested_user_id is None:
        abort(404)

    # IDOR fix: a user may only view their own profile unless they're an
    # admin. Admins can still look up others via ?id=.
    is_admin = current_user["username"] in ADMIN_USERNAMES
    if requested_user_id != current_user["id"] and not is_admin:
        abort(403)

    error_message = None

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()

        if full_name:
            connection = get_connection()
            connection.execute(
                "UPDATE users SET full_name = ? WHERE id = ?",
                (full_name, current_user["id"]),
            )
            connection.commit()
            connection.close()
            return redirect(url_for("profile"))

        error_message = "Please enter a display name."

    connection = get_connection()
    user = connection.execute(
        "SELECT id, username, full_name FROM users WHERE id = ?",
        (requested_user_id,),
    ).fetchone()
    connection.close()

    if user is None:
        session.clear()
        return redirect(url_for("login"))

    return render_template("profile.html", user=user, error_message=error_message)


@app.route("/upload", methods=["GET", "POST"])
@login_required
@csrf_protect
def upload():
    error_message = None

    if request.method == "POST":
        uploaded_file = request.files.get("file")

        if uploaded_file is None or uploaded_file.filename == "":
            error_message = "Please choose a file to upload."
        else:
            filename = secure_filename(uploaded_file.filename)
            extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

            if not filename or extension not in ALLOWED_UPLOAD_EXTENSIONS:
                error_message = (
                    "Unsupported file type. Allowed types: "
                    + ", ".join(sorted(ALLOWED_UPLOAD_EXTENSIONS))
                )
            else:
                uploaded_file.save(UPLOAD_DIRECTORY / filename)
                return redirect(url_for("upload", uploaded=filename))

    return render_template(
        "upload.html",
        error_message=error_message,
        uploaded_filename=request.args.get("uploaded"),
    )


@app.route("/download")
def download():
    requested_file = request.args.get("file", "")

    # Prevent directory traversal: resolve the final path and confirm it's
    # still inside UPLOAD_DIRECTORY before serving it. secure_filename also
    # strips path separators from the name itself as a first line of defense.
    safe_name = secure_filename(requested_file)
    if not safe_name:
        abort(404)

    candidate_path = (UPLOAD_DIRECTORY / safe_name).resolve()
    upload_root = UPLOAD_DIRECTORY.resolve()

    if upload_root not in candidate_path.parents and candidate_path != upload_root:
        abort(404)
    if not candidate_path.is_file():
        abort(404)

    return send_file(candidate_path)


@app.route("/admin")
@admin_required
def admin():
    return render_template("admin.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=False)