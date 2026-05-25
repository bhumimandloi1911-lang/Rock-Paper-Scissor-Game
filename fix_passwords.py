import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

# Connect to database
conn = sqlite3.connect('c:/Users/HP/OneDrive/Desktop/Python Project/Rock Paper Scissor Game/game.db')
cursor = conn.cursor()

# Get all users
cursor.execute("SELECT id, username, email, password_hash FROM users")
users = cursor.fetchall()

print("Current users and their password hashes:")
for user in users:
    user_id, username, email, password_hash = user
    print(f"\nUser ID: {user_id}")
    print(f"Username: {username}")
    print(f"Email: {email}")
    print(f"Current hash: {password_hash[:50]}...")

# Try to update user 2 (Harsh Rajput) password to 'test123' using pbkdf2:sha256
new_password = 'test123'
new_hash = generate_password_hash(new_password, method='pbkdf2:sha256')

cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, 2))
conn.commit()

print(f"\n\nUpdated password for user ID 2 to: {new_password}")
print(f"New hash: {new_hash}")

# Verify
cursor.execute("SELECT id, username, email, password_hash FROM users WHERE id = 2")
user = cursor.fetchone()
print(f"\nVerification - User 2: {user}")

conn.close()
