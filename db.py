from datetime import datetime

import pymysql
import pymysql.cursors
from werkzeug.security import generate_password_hash

from user import User

# ── Configure your MySQL credentials here ──────────────────────────────────
DB_CONFIG = dict(
    host='localhost',
    user='root',
    password='abhay',
    database='chatapp',
    cursorclass=pymysql.cursors.DictCursor,
    charset='utf8mb4',
)
# ───────────────────────────────────────────────────────────────────────────

MESSAGE_FETCH_LIMIT = 3


def get_db():
    """Open a new MySQL connection."""
    return pymysql.connect(**DB_CONFIG)


def init_db():
    """Create database and tables if they don't exist."""
    # Connect without selecting a database first so we can CREATE it
    cfg = {k: v for k, v in DB_CONFIG.items() if k != 'database'}
    cfg['cursorclass'] = pymysql.cursors.DictCursor
    conn = pymysql.connect(**cfg)
    with conn:
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` "
                        f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cur.execute(f"USE `{DB_CONFIG['database']}`")

            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    username VARCHAR(100) PRIMARY KEY,
                    email    VARCHAR(255) NOT NULL,
                    password VARCHAR(255) NOT NULL
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS rooms (
                    id         INT AUTO_INCREMENT PRIMARY KEY,
                    name       VARCHAR(255) NOT NULL,
                    created_by VARCHAR(100) NOT NULL,
                    created_at DATETIME     NOT NULL
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS room_members (
                    room_id       INT          NOT NULL,
                    username      VARCHAR(100) NOT NULL,
                    room_name     VARCHAR(255) NOT NULL,
                    added_by      VARCHAR(100) NOT NULL,
                    added_at      DATETIME     NOT NULL,
                    is_room_admin TINYINT(1)   NOT NULL DEFAULT 0,
                    PRIMARY KEY (room_id, username)
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id         INT AUTO_INCREMENT PRIMARY KEY,
                    room_id    INT          NOT NULL,
                    text       TEXT         NOT NULL,
                    sender     VARCHAR(100) NOT NULL,
                    created_at DATETIME     NOT NULL
                )
            """)
        conn.commit()


# ── User operations ─────────────────────────────────────────────────────────

def save_user(username, email, password):
    password_hash = generate_password_hash(password)
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                (username, email, password_hash)
            )
        conn.commit()


def get_user(username):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE username = %s", (username,))
            row = cur.fetchone()
    if row:
        return User(row['username'], row['email'], row['password'])
    return None


# ── Room operations ──────────────────────────────────────────────────────────

def save_room(room_name, created_by):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO rooms (name, created_by, created_at) VALUES (%s, %s, %s)",
                (room_name, created_by, datetime.now())
            )
            room_id = cur.lastrowid
        conn.commit()
    add_room_member(room_id, room_name, created_by, created_by, is_room_admin=True)
    return room_id


def update_room(room_id, room_name):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE rooms SET name = %s WHERE id = %s", (room_name, room_id))
            cur.execute("UPDATE room_members SET room_name = %s WHERE room_id = %s",
                        (room_name, room_id))
        conn.commit()


def get_room(room_id):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM rooms WHERE id = %s", (room_id,))
            return cur.fetchone()


def get_rooms_for_user(username):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM room_members WHERE username = %s", (username,)
            )
            return cur.fetchall()


# ── Room member operations ───────────────────────────────────────────────────

def add_room_member(room_id, room_name, username, added_by, is_room_admin=False):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO room_members
                   (room_id, username, room_name, added_by, added_at, is_room_admin)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (room_id, username, room_name, added_by, datetime.now(), int(is_room_admin))
            )
        conn.commit()


def add_room_members(room_id, room_name, usernames, added_by):
    if not usernames:
        return
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.executemany(
                """INSERT INTO room_members
                   (room_id, username, room_name, added_by, added_at, is_room_admin)
                   VALUES (%s, %s, %s, %s, %s, 0)""",
                [(room_id, u, room_name, added_by, datetime.now()) for u in usernames]
            )
        conn.commit()


def remove_room_members(room_id, usernames):
    if not usernames:
        return
    conn = get_db()
    placeholders = ','.join(['%s'] * len(usernames))
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                f"DELETE FROM room_members WHERE room_id = %s AND username IN ({placeholders})",
                [room_id] + list(usernames)
            )
        conn.commit()


def get_room_members(room_id):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM room_members WHERE room_id = %s", (room_id,))
            return cur.fetchall()


def is_room_member(room_id, username):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM room_members WHERE room_id = %s AND username = %s",
                (room_id, username)
            )
            return cur.fetchone() is not None


def is_room_admin(room_id, username):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM room_members WHERE room_id = %s AND username = %s "
                "AND is_room_admin = 1",
                (room_id, username)
            )
            return cur.fetchone() is not None


# ── Message operations ───────────────────────────────────────────────────────

def save_message(room_id, text, sender):
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO messages (room_id, text, sender, created_at) VALUES (%s, %s, %s, %s)",
                (room_id, text, sender, datetime.now())
            )
        conn.commit()


def get_messages(room_id, page=0):
    offset = page * MESSAGE_FETCH_LIMIT
    conn = get_db()
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT * FROM messages WHERE room_id = %s
                   ORDER BY id DESC LIMIT %s OFFSET %s""",
                (room_id, MESSAGE_FETCH_LIMIT, offset)
            )
            messages = cur.fetchall()
    for m in messages:
        m['created_at'] = m['created_at'].strftime("%d %b, %H:%M")
    return messages[::-1]
