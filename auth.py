import hashlib
import secrets
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "users.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                mobile TEXT UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def _normalize_email(email):
    return email.strip().lower()


def _normalize_mobile(mobile):
    digits = "".join(character for character in mobile if character.isdigit())
    return digits


def _password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"), 120000)
    return f"{salt}${digest.hex()}"


def _password_matches(password, stored_hash):
    try:
        salt, expected = stored_hash.split("$", 1)
    except (AttributeError, ValueError):
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"), 120000).hex()
    return secrets.compare_digest(actual, expected)


def create_user(name, email, mobile, password):
    name = name.strip()
    email = _normalize_email(email)
    mobile = _normalize_mobile(mobile)

    if not name:
        return False, "Please enter your name."
    if not email and not mobile:
        return False, "Enter at least an email address or mobile number."
    if email and "@" not in email:
        return False, "Please enter a valid email address."
    if mobile and (len(mobile) < 10 or len(mobile) > 15):
        return False, "Please enter a valid mobile number."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    try:
        with get_connection() as connection:
            connection.execute(
                "INSERT INTO users (name, email, mobile, password_hash) VALUES (?, ?, ?, ?)",
                (name, email or None, mobile or None, _password_hash(password)),
            )
        return True, "Account created successfully. Please log in."
    except sqlite3.IntegrityError:
        return False, "An account with this email or mobile number already exists."


def authenticate(identifier, password):
    identifier = identifier.strip()
    normalized_email = _normalize_email(identifier)
    normalized_mobile = _normalize_mobile(identifier)

    with get_connection() as connection:
        if "@" in normalized_email:
            user = connection.execute(
                "SELECT * FROM users WHERE email = ?", (normalized_email,)
            ).fetchone()
        elif normalized_mobile:
            user = connection.execute(
                "SELECT * FROM users WHERE mobile = ?", (normalized_mobile,)
            ).fetchone()
        else:
            user = None

    if user and _password_matches(password, user["password_hash"]):
        return True, dict(user)
    return False, None
