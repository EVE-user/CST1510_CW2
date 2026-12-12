
"""
users.py - Week 10: everything about users, stored in the database.
Includes password management and two-factor authentication support.
"""

import sqlite3
import bcrypt


# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


# ---- SQL: create, read, update, delete -------------------------------------

def add_user(conn, username, password_hash, password_hint="", role="user"):
    """Insert one user."""
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO users
        (username, password_hash, password_hint, role)
        VALUES (?, ?, ?, ?)
        """,
        (username, password_hash, password_hint, role),
    )
    conn.commit()


def get_user(conn, username):
    """Get one user, including their 2FA information."""

    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, username, password_hash, role,
               password_hint, two_factor_secret, two_factor_enabled
        FROM users
        WHERE username = ?
        """,
        (username.strip(),)
    )
    return cur.fetchone()


def get_all_users(conn):
    """Get users without exposing their 2FA secrets."""

    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, username, password_hash, role, password_hint
        FROM users
        """
    )
    return cur.fetchall()


def update_role(conn, username, new_role):
    """Update one user's role."""

    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET role = ? WHERE username = ?",
        (new_role, username)
    )
    conn.commit()


def reset_password(conn, username, new_password):
    """Update one user's password."""

    username = username.strip()

    if get_user(conn, username) is None:
        return False, "User does not exist."

    if len(new_password) < 8:
        return False, "Password must contain at least 8 characters."

    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (generate_hash(new_password), username)
    )

    conn.commit()
    return True, "Password reset successfully 😄."


def delete_user(conn, username):
    """Delete one user."""

    cur = conn.cursor()
    cur.execute(
        "DELETE FROM users WHERE username = ?",
        (username,)
    )
    conn.commit()


# ---- Two-factor authentication ---------------------------------------------

def save_two_factor_secret(conn, username, secret):
    """Save a user's authenticator secret."""

    cur = conn.cursor()
    cur.execute(
        """
        UPDATE users
        SET two_factor_secret = ?
        WHERE username = ?
        """,
        (secret, username)
    )
    conn.commit()


def enable_two_factor(conn, username):
    """Enable 2FA after successful code verification."""

    cur = conn.cursor()
    cur.execute(
        """
        UPDATE users
        SET two_factor_enabled = 1
        WHERE username = ?
        AND two_factor_secret IS NOT NULL
        """,
        (username,)
    )
    conn.commit()


def disable_two_factor(conn, username):
    """Disable 2FA and remove the stored secret."""

    cur = conn.cursor()
    cur.execute(
        """
        UPDATE users
        SET two_factor_secret = NULL,
            two_factor_enabled = 0
        WHERE username = ?
        """,
        (username,)
    )
    conn.commit()


def get_two_factor_secret(conn, username):
    """Retrieve a user's authenticator secret."""

    user = get_user(conn, username)

    if user is not None:
        return user[5]

    return None


def is_two_factor_enabled(conn, username):
    """Check whether 2FA is enabled for a user."""

    user = get_user(conn, username)

    if user is not None:
        return bool(user[6])

    return False


# ---- register and log in ---------------------------------------------------

def ensure_password_hint_column(conn):
    """Ensure the users table has a password_hint column."""

    cur = conn.cursor()

    try:
        cur.execute(
            "ALTER TABLE users ADD COLUMN password_hint TEXT"
        )
    except sqlite3.OperationalError:
        pass

    conn.commit()


def register_user(conn, username, password, password_hint):
    """Register a new user."""

    ensure_password_hint_column(conn)

    username = username.strip()
    password_hint = password_hint.strip()

    if username == "":
        return False, "Username cannot be empty."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    try:
        add_user(
            conn,
            username,
            generate_hash(password),
            password_hint
        )
    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Check username and password."""

    user = get_user(conn, username)

    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"

    return False, "Wrong username or password."


def migrate_users_file(conn, path):
    """Copy users from the Week 9 users.txt into the database."""

    if not path.exists():
        return 0

    added = 0

    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)

            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1

    return added


# TWO-FACTOR AUTHENTICATION FUNCTIONS

def save_two_factor_secret(conn, username, secret):
    """Save the user's authenticator secret."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET two_factor_secret = ? WHERE username = ?",
        (secret, username)
    )
    conn.commit()


def enable_two_factor(conn, username):
    """Enable two-factor authentication."""
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE users
        SET two_factor_enabled = 1
        WHERE username = ? AND two_factor_secret IS NOT NULL
        """,
        (username,)
    )
    conn.commit()


def disable_two_factor(conn, username):
    """Disable two-factor authentication and remove the secret."""
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE users
        SET two_factor_enabled = 0,
            two_factor_secret = NULL
        WHERE username = ?
        """,
        (username,)
    )
    conn.commit()


def get_two_factor_secret(conn, username):
    """Get the user's authenticator secret."""
    user = get_user(conn, username)

    if user is None:
        return None

    return user[5]


def is_two_factor_enabled(conn, username):
    """Check whether two-factor authentication is enabled."""
    user = get_user(conn, username)

    if user is None:
        return False

    return bool(user[6])
