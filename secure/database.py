"""Database helpers for the intentionally vulnerable OWASP demo."""

import sqlite3
from pathlib import Path
import bcrypt


DATABASE_PATH = Path(__file__).with_name("users.db")

def hash_password(password):
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


def verify_password(password, hashed_password):
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


def get_connection():
    """Return a connection to this application's local SQLite database."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the users table and add sample accounts for local demonstrations."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )

    sample_users = [
        ("alice", hash_password("alice123"), "Alice Johnson"),
        ("bob", hash_password("bob123"), "Bob Smith"),
        ("charlie", hash_password("charlie123"), "Charlie Davis"),
    ]

    for username, password, full_name in sample_users:
        # Passwords are hashed with bcrypt via hash_password() above before
        # being stored, so the "password" column never holds plaintext.
        cursor.execute(
            "DELETE FROM users WHERE username = ?",
            (username,),
        )

        cursor.execute(
            """
            INSERT INTO users (username, password, full_name)
            VALUES (?, ?, ?)
            """,
            (username, password, full_name),
        )

    connection.commit()
    connection.close()


def save_feedback(user_id, message):
    """Save one feedback message using a parameterized query."""
    connection = get_connection()
    connection.execute(
        "INSERT INTO feedback (user_id, message) VALUES (?, ?)",
        (user_id, message),
    )
    connection.commit()
    connection.close()


def get_feedback():
    """Return feedback with the name of the user who submitted it."""
    connection = get_connection()
    feedback_items = connection.execute(
        """
        SELECT feedback.message, feedback.created_at, users.full_name
        FROM feedback
        JOIN users ON feedback.user_id = users.id
        ORDER BY feedback.id DESC
        """
    ).fetchall()
    connection.close()
    return feedback_items