import sqlite3

# Connect to the database
conn = sqlite3.connect('c:/Users/HP/OneDrive/Desktop/Python Project/Rock Paper Scissor Game/game.db')
cursor = conn.cursor()

# Update password for the user
new_hash = 'pbkdf2:sha256:1000000$pUgOd2lUUHeSxPq7$b520786bd55d185a7de1353ae85687947553bbbab5797f2477acb713990fed4e'
cursor.execute("UPDATE users SET password_hash = ? WHERE email = ?", (new_hash, 'bhumigo2005@gmail.com'))

conn.commit()
print('Password updated successfully')

# Verify
cursor.execute("SELECT username, email FROM users WHERE email = ?", ('bhumigo2005@gmail.com',))
print(cursor.fetchall())

conn.close()
