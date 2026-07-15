# database.py
# SQLite setup for the Student Registry project.
import sqlite3
from werkzeug.security import generate_password_hash

DB_NAME = "students.db"

# ---------------------------------------------------------------
# Fixed set of 10 accounts, seeded automatically the first time the
# app runs. There is no public "create account" anymore - only these
# users (or ones you add here yourself) can log in.
#
# EDIT THESE before your first run if you want different
# usernames/passwords. Each user should tell people their own
# username + password to log in.
# ---------------------------------------------------------------
DEFAULT_USERS = [
    {"username": "salman", "phone": "9677874550", "email": "salman@gmail.com", "password": "Student@123"},
    {"username": "user1", "phone": "9000000001", "email": "user1@gmail.com", "password": "Student@123"},
    {"username": "user2", "phone": "9000000002", "email": "user2@gmail.com", "password": "Student@123"},
    {"username": "user3", "phone": "9000000003", "email": "user3@gmail.com", "password": "Student@123"},
    {"username": "user4", "phone": "9000000004", "email": "user4@gmail.com", "password": "Student@123"},
    {"username": "user5", "phone": "9000000005", "email": "user5@gmail.com", "password": "Student@123"},
    {"username": "user6", "phone": "9000000006", "email": "user6@gmail.com", "password": "Student@123"},
    {"username": "user7", "phone": "9000000007", "email": "user7@gmail.com", "password": "Student@123"},
    {"username": "user8", "phone": "9000000008", "email": "user8@gmail.com", "password": "Student@123"},
    {"username": "user9", "phone": "9000000009", "email": "user9@gmail.com", "password": "Student@123"},
   
]


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    # users table -> login / forgot password (admin-managed, fixed accounts)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL,
            otp_code TEXT,
            otp_expires_at TEXT
        )
        """
    )

    # students table -> the actual registry data
    # each row is tied to the user (user_id) who added it, so users only
    # ever see the students they themselves created.
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            roll_number TEXT NOT NULL,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            UNIQUE (user_id, roll_number)
        )
        """
    )

    # seed the 10 default accounts only once (if the table is empty)
    existing_count = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing_count == 0:
        for u in DEFAULT_USERS:
            cur.execute(
                "INSERT INTO users (username, phone, email, password) VALUES (?, ?, ?, ?)",
                (u["username"], u["phone"], u["email"], generate_password_hash(u["password"])),
            )

    conn.commit()
    conn.close()
