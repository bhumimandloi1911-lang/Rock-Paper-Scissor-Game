import sqlite3
from werkzeug.security import generate_password_hash

# Change password for specific email
email = "Hrajput@gmail.com"  # CHANGE THIS EMAIL
new_password = "test123"       # CHANGE THIS PASSWORD

# Connect and update
conn = sqlite3.connect('c:/Users/HP/OneDrive/Desktop/Python Project/Rock Paper Scissor Game/game.db')
cursor = conn.cursor()

new_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
cursor.execute("UPDATE users SET password_hash = ? WHERE email = ?", (new_hash, email))
conn.commit()

print(f"Password updated for: {email}")
print(f"New password: {new_password}")

# Show all users
cursor.execute("SELECT id, username, email FROM users")
users = cursor.fetchall()
print("\nAll Users:")
for u in users:
    print(f"  ID: {u[0]}, Username: {u[1]}, Email: {u[2]}")

conn.close()
