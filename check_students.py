import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

print("Registered students:")

cursor.execute("SELECT id, name, username FROM students")

students = cursor.fetchall()

for student in students:
    print(student)

print("\nRegistered admins:")

cursor.execute("SELECT id, username FROM admins")

admins = cursor.fetchall()

for admin in admins:
    print(admin)

conn.close()