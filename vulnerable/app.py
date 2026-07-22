from functools import wraps
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, send_file, session, url_for

from database import get_connection, get_feedback, initialize_database, save_feedback


app = Flask(__name__)
# INTENTIONALLY WEAK FOR AN EDUCATIONAL OWASP DEMONSTRATION: this known,
# hardcoded secret key is not appropriate for real sessions. The secure
# version will use a strong secret key and secure cookie settings.
app.secret_key = "demo-secret-key"
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

UPLOAD_DIRECTORY = Path(app.root_path) / "static" / "uploads"
DEMO_SEARCH_ITEMS = [
    "Flask learning guide",
    "OWASP Top 10 overview",
    "SQLite practice notes",
]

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


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error_message = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        connection = get_connection()

        # INTENTIONALLY VULNERABLE: user input is joined directly into the SQL
        # query. An attacker can alter the meaning of this query with SQL
        # syntax. Real applications must use parameterized queries instead.
        query = (
            "SELECT id, username, full_name FROM users "
            "WHERE username = '" + username + "' "
            "AND password = '" + password + "'"
        )
        user = connection.execute(query).fetchone()
        connection.close()

        if user:
            # INTENTIONALLY WEAK: the existing session is not regenerated or
            # rotated after login. The session keeps only a username and has
            # no expiration, idle timeout, or additional cookie protections.
            # The secure version will regenerate the session after login, use
            # a strong secret key, and configure secure cookie settings.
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
    # INTENTIONALLY VULNERABLE FOR EDUCATIONAL PURPOSES: the search query is
    # sent to the template and reflected into the page without output escaping.
    # Reflected XSS occurs when a request value is returned in an HTML response
    # and the browser treats attacker-supplied content as executable markup.
    # Harmless demonstration payload: <script>alert('Reflected XSS')</script>
    # The secure version will properly escape untrusted user input.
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
def feedback():
    # Stored XSS is intentionally demonstrated in feedback.html, where saved
    # feedback is rendered as raw HTML after it is retrieved from SQLite.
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
def profile():
    # INTENTIONALLY VULNERABLE FOR AN EDUCATIONAL OWASP DEMONSTRATION:
    # IDOR (Insecure Direct Object Reference) happens when an application uses
    # a user-controlled object identifier without checking authorization.
    # Any signed-in user can change ?id= in the URL and read another profile.
    # Real applications must verify ownership or permissions before returning
    # data for a requested object. The secure version will perform that check.
    current_user = get_current_user()
    if current_user is None:
        session.clear()
        return redirect(url_for("login"))

    requested_user_id = request.args.get("id", current_user["id"], type=int)

    if requested_user_id is None:
        abort(404)

    error_message = None

    if request.method == "POST":
        # INTENTIONALLY VULNERABLE FOR AN EDUCATIONAL OWASP DEMONSTRATION:
        # CSRF (Cross-Site Request Forgery) tricks a signed-in user's browser
        # into submitting a state-changing request from another website. Forms
        # that change data need CSRF protection, but this route has no token
        # and does not validate the request origin or referer. The secure
        # version will use CSRF tokens and proper request validation.
        # Harmless external-site example:
        # <form action="http://127.0.0.1:5000/profile" method="post">
        #   <input name="full_name" value="Changed by CSRF demonstration">
        # </form><script>document.forms[0].submit()</script>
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
def upload():
    # INTENTIONALLY VULNERABLE FOR AN EDUCATIONAL OWASP DEMONSTRATION:
    # An Unrestricted File Upload vulnerability occurs when an application
    # accepts arbitrary user-supplied files without validating their type or
    # safely handling their names. Dangerous examples include shell.php,
    # malware.exe, and test.html. The secure version will validate file type,
    # sanitize filenames, generate safe filenames, and store uploads securely.
    error_message = None

    if request.method == "POST":
        uploaded_file = request.files.get("file")

        if uploaded_file is None or uploaded_file.filename == "":
            error_message = "Please choose a file to upload."
        else:
            # INTENTIONALLY INSECURE: the exact client-supplied filename is
            # used directly, with no extension validation or sanitization.
            uploaded_file.save(UPLOAD_DIRECTORY / uploaded_file.filename)
            return redirect(url_for("upload", uploaded=uploaded_file.filename))

    return render_template(
        "upload.html",
        error_message=error_message,
        uploaded_filename=request.args.get("uploaded"),
    )


@app.route("/download")
def download():
    # INTENTIONALLY VULNERABLE FOR AN EDUCATIONAL OWASP DEMONSTRATION:
    # Directory Traversal occurs when an application trusts a user-supplied
    # path and allows ../ segments to escape the intended directory. Trusting
    # this path is dangerous because it can expose application files or other
    # readable local files. Example educational payloads: ../../app.py and
    # ../../database.py. The secure version will restrict downloads to an
    # approved directory, normalize paths, and prevent path traversal.
    requested_file = request.args.get("file", "")

    # INTENTIONALLY INSECURE: no validation confirms the final path stays
    # inside static/uploads before Flask opens the user-supplied path.
    file_path = UPLOAD_DIRECTORY / requested_file
    return send_file(file_path)


@app.route("/admin")
@login_required
def admin():
    # INTENTIONALLY VULNERABLE FOR AN EDUCATIONAL OWASP DEMONSTRATION:
    # Broken Access Control occurs when an application does not enforce the
    # permissions required for a protected action or resource. This route lets
    # every authenticated user access administrative functionality, even when
    # they are not an administrator. The secure version will implement proper
    # role-based authorization before returning the admin page.
    return render_template("admin.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    # INTENTIONALLY INSECURE: debug mode exposes detailed error information.
    # It is enabled only for this local educational demonstration.
    app.run(debug=True)
