"""Account and database helpers for Flower Guide.

Passwords are stored as PBKDF2-HMAC-SHA256 hashes with unique random salts.
The database is local SQLite, suitable for the current project prototype.
"""

from pathlib import Path
import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timezone, date

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "flower_guide.db"
PBKDF2_ITERATIONS = 310_000


def _connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create the account and garden tables if they do not exist."""
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS plants (
                plant_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                flower_name TEXT NOT NULL,
                nickname TEXT,
                date_added TEXT NOT NULL,
                notes TEXT DEFAULT '',
                image_path TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_plants_user_id ON plants(user_id)"
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS plant_care (
                plant_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                watering_interval_days INTEGER NOT NULL DEFAULT 3,
                last_watered TEXT,
                sunlight TEXT NOT NULL DEFAULT 'Not sure',
                soil_type TEXT NOT NULL DEFAULT 'Not sure',
                fertilizer_interval_days INTEGER NOT NULL DEFAULT 30,
                last_fertilized TEXT,
                care_notes TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL,
                FOREIGN KEY (plant_id) REFERENCES plants(plant_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            )
            """
        )


def _hash_password(password: str, salt: bytes | None = None):
    if salt is None:
        salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return salt.hex(), digest.hex()


def create_user(username: str, email: str, password: str):
    """Create a user. Returns (success, message, user_dict_or_none)."""
    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters.", None
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return False, "Please enter a valid email address.", None
    if len(password) < 8:
        return False, "Password must contain at least 8 characters.", None

    salt_hex, password_hash = _hash_password(password)
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with _connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO users (username, email, password_hash, password_salt, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (username, email, password_hash, salt_hex, created_at),
            )
            user_id = cursor.lastrowid
        return True, "Your account has been created successfully.", {
            "user_id": user_id,
            "username": username,
            "email": email,
        }
    except sqlite3.IntegrityError:
        return False, "This username or email is already registered.", None


def authenticate_user(email: str, password: str):
    """Return a public user record if credentials are valid, otherwise None."""
    email = email.strip().lower()
    with _connect() as connection:
        row = connection.execute(
            "SELECT user_id, username, email, password_hash, password_salt FROM users WHERE email = ?",
            (email,),
        ).fetchone()

    if row is None:
        return None

    salt = bytes.fromhex(row["password_salt"])
    _, candidate_hash = _hash_password(password, salt)
    if not hmac.compare_digest(candidate_hash, row["password_hash"]):
        return None

    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "email": row["email"],
    }


def add_plant(user_id: int, flower_name: str, image_path: str | None = None, notes: str = ""):
    """Save a recognized flower to the garden belonging to user_id."""
    now = datetime.now(timezone.utc).isoformat()
    today = date.today().isoformat()
    with _connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO plants (user_id, flower_name, nickname, date_added, notes,
                                image_path, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (int(user_id), flower_name.strip(), "", today, notes.strip(), image_path, now, now),
        )
        return cursor.lastrowid


def get_user_plants(user_id: int):
    """Return only the plants owned by the signed-in user."""
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT plant_id, user_id, flower_name, nickname, date_added, notes,
                   image_path, created_at, updated_at
            FROM plants
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (int(user_id),),
        ).fetchall()
    return [dict(row) for row in rows]


def delete_plant(user_id: int, plant_id: int):
    """Delete a plant only if it belongs to the signed-in user."""
    with _connect() as connection:
        row = connection.execute(
            "SELECT image_path FROM plants WHERE plant_id = ? AND user_id = ?",
            (int(plant_id), int(user_id)),
        ).fetchone()
        if row is None:
            return None
        connection.execute(
            "DELETE FROM plants WHERE plant_id = ? AND user_id = ?",
            (int(plant_id), int(user_id)),
        )
    return row["image_path"]


def get_plant_care(user_id: int, plant_id: int):
    """Return care settings only when the plant belongs to this user."""
    with _connect() as connection:
        row = connection.execute(
            "SELECT pc.* FROM plant_care pc JOIN plants p ON p.plant_id = pc.plant_id "
            "WHERE pc.plant_id = ? AND pc.user_id = ? AND p.user_id = ?",
            (int(plant_id), int(user_id), int(user_id)),
        ).fetchone()
    return dict(row) if row else None


def save_plant_care(
    user_id: int, plant_id: int, *, watering_interval_days: int,
    last_watered: str, sunlight: str, soil_type: str,
    fertilizer_interval_days: int, last_fertilized: str, care_notes: str = "",
):
    """Insert or update care settings for a plant owned by the given user."""
    if not 1 <= int(watering_interval_days) <= 60:
        raise ValueError("Watering interval must be between 1 and 60 days.")
    if not 0 <= int(fertilizer_interval_days) <= 365:
        raise ValueError("Fertilizer interval must be between 0 and 365 days.")
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as connection:
        owned = connection.execute(
            "SELECT 1 FROM plants WHERE plant_id = ? AND user_id = ?",
            (int(plant_id), int(user_id)),
        ).fetchone()
        if not owned:
            raise ValueError("Plant does not belong to this user.")
        connection.execute(
            """
            INSERT INTO plant_care (
                plant_id, user_id, watering_interval_days, last_watered,
                sunlight, soil_type, fertilizer_interval_days, last_fertilized,
                care_notes, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(plant_id) DO UPDATE SET
                user_id=excluded.user_id,
                watering_interval_days=excluded.watering_interval_days,
                last_watered=excluded.last_watered,
                sunlight=excluded.sunlight,
                soil_type=excluded.soil_type,
                fertilizer_interval_days=excluded.fertilizer_interval_days,
                last_fertilized=excluded.last_fertilized,
                care_notes=excluded.care_notes,
                updated_at=excluded.updated_at
            """,
            (int(plant_id), int(user_id), int(watering_interval_days), last_watered,
             sunlight, soil_type, int(fertilizer_interval_days), last_fertilized,
             care_notes.strip(), now),
        )


def mark_plant_watered(user_id: int, plant_id: int):
    """Record today's watering date for a plant owned by the user."""
    today = date.today().isoformat()
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as connection:
        owned = connection.execute(
            "SELECT 1 FROM plants WHERE plant_id = ? AND user_id = ?",
            (int(plant_id), int(user_id)),
        ).fetchone()
        if not owned:
            raise ValueError("Plant does not belong to this user.")
        connection.execute(
            """INSERT INTO plant_care (plant_id, user_id, last_watered, updated_at)
               VALUES (?, ?, ?, ?)
               ON CONFLICT(plant_id) DO UPDATE SET
               last_watered=excluded.last_watered, updated_at=excluded.updated_at""",
            (int(plant_id), int(user_id), today, now),
        )


def mark_plant_fertilized(user_id: int, plant_id: int):
    """Record today's fertilizing date for a plant owned by the user."""
    today = date.today().isoformat()
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as connection:
        owned = connection.execute(
            "SELECT 1 FROM plants WHERE plant_id = ? AND user_id = ?",
            (int(plant_id), int(user_id)),
        ).fetchone()
        if not owned:
            raise ValueError("Plant does not belong to this user.")
        connection.execute(
            """INSERT INTO plant_care (plant_id, user_id, last_fertilized, updated_at)
               VALUES (?, ?, ?, ?)
               ON CONFLICT(plant_id) DO UPDATE SET
               last_fertilized=excluded.last_fertilized, updated_at=excluded.updated_at""",
            (int(plant_id), int(user_id), today, now),
        )
