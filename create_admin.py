import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
""")

username = "admin"
password = "Admin@123"

hashed_password = generate_password_hash(password)

try:
    cursor.execute(
        "INSERT INTO admins (username, password) VALUES (?, ?)",
        (username, hashed_password)
    )

    conn.commit()
    print("Admin account created successfully!")

except sqlite3.IntegrityError:
    print("Admin account already exists!")

conn.close()