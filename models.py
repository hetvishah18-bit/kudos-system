import sqlite3
from datetime import datetime
from pathlib import Path

DATABASE_PATH = Path("kudos.db")


def get_connection(db_path=DATABASE_PATH):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database(db_path=DATABASE_PATH):
    connection = get_connection(db_path)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kudos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            recipient_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_visible INTEGER NOT NULL DEFAULT 1,
            moderated_by INTEGER,
            moderated_at TEXT,
            reason_for_moderation TEXT,
            FOREIGN KEY(sender_id) REFERENCES users(id),
            FOREIGN KEY(recipient_id) REFERENCES users(id),
            FOREIGN KEY(moderated_by) REFERENCES users(id)
        )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_kudos_created_at ON kudos(created_at)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_kudos_is_visible ON kudos(is_visible)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_kudos_recipient_id ON kudos(recipient_id)")

    connection.commit()
    seed_users(connection)
    connection.close()


def seed_users(connection):
    users = [
        ("Priya Admin", "priya.admin@datacom.example", 1),
        ("Ava Patel", "ava.patel@datacom.example", 0),
        ("Ben Lee", "ben.lee@datacom.example", 0),
        ("Mia Chen", "mia.chen@datacom.example", 0),
    ]

    for name, email, is_admin in users:
        connection.execute(
            "INSERT OR IGNORE INTO users (name, email, is_admin) VALUES (?, ?, ?)",
            (name, email, is_admin),
        )

    connection.commit()


def list_users(connection):
    return connection.execute(
        "SELECT id, name, email, is_admin FROM users ORDER BY name"
    ).fetchall()


def get_user(connection, user_id):
    return connection.execute(
        "SELECT id, name, email, is_admin FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def validate_kudos(connection, sender_id, recipient_id, message):
    errors = []

    try:
        sender_id = int(sender_id)
        recipient_id = int(recipient_id)
    except (TypeError, ValueError):
        return ["Sender and recipient must be valid users."]

    sender = get_user(connection, sender_id)
    recipient = get_user(connection, recipient_id)

    if sender is None:
        errors.append("Sender does not exist.")

    if recipient is None:
        errors.append("Recipient does not exist.")

    if sender_id == recipient_id:
        errors.append("You cannot give kudos to yourself.")

    if message is None or not message.strip():
        errors.append("Message is required.")
    elif len(message.strip()) > 500:
        errors.append("Message must be 500 characters or fewer.")

    return errors


def create_kudos(connection, sender_id, recipient_id, message):
    errors = validate_kudos(connection, sender_id, recipient_id, message)
    if errors:
        return False, errors

    connection.execute(
        """
        INSERT INTO kudos (sender_id, recipient_id, message, created_at, is_visible)
        VALUES (?, ?, ?, ?, 1)
        """,
        (
            int(sender_id),
            int(recipient_id),
            message.strip(),
            datetime.utcnow().isoformat(),
        ),
    )
    connection.commit()
    return True, []


def get_visible_kudos(connection, limit=20):
    return connection.execute(
        """
        SELECT
            k.id,
            k.message,
            k.created_at,
            sender.name AS sender_name,
            recipient.name AS recipient_name
        FROM kudos k
        JOIN users sender ON sender.id = k.sender_id
        JOIN users recipient ON recipient.id = k.recipient_id
        WHERE k.is_visible = 1
        ORDER BY k.created_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()


def get_all_kudos(connection):
    return connection.execute(
        """
        SELECT
            k.id,
            k.message,
            k.created_at,
            k.is_visible,
            k.reason_for_moderation,
            sender.name AS sender_name,
            recipient.name AS recipient_name
        FROM kudos k
        JOIN users sender ON sender.id = k.sender_id
        JOIN users recipient ON recipient.id = k.recipient_id
        ORDER BY k.created_at DESC
        """
    ).fetchall()


def hide_kudos(connection, kudos_id, admin_id, reason):
    admin = get_user(connection, admin_id)
    if admin is None or not admin["is_admin"]:
        return False, ["Only administrators can moderate kudos."]

    if reason is None or not reason.strip():
        return False, ["A moderation reason is required."]

    result = connection.execute(
        """
        UPDATE kudos
        SET is_visible = 0,
            moderated_by = ?,
            moderated_at = ?,
            reason_for_moderation = ?
        WHERE id = ?
        """,
        (
            int(admin_id),
            datetime.utcnow().isoformat(),
            reason.strip(),
            int(kudos_id),
        ),
    )
    connection.commit()

    if result.rowcount == 0:
        return False, ["Kudos message not found."]

    return True, []


def delete_kudos(connection, kudos_id, admin_id):
    admin = get_user(connection, admin_id)
    if admin is None or not admin["is_admin"]:
        return False, ["Only administrators can delete kudos."]

    result = connection.execute("DELETE FROM kudos WHERE id = ?", (int(kudos_id),))
    connection.commit()

    if result.rowcount == 0:
        return False, ["Kudos message not found."]

    return True, []
