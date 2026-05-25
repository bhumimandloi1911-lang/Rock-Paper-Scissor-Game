import sqlite3

conn = sqlite3.connect('c:/Users/HP/OneDrive/Desktop/Python Project/Rock Paper Scissor Game/game.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tables:", tables)

# Get all users
cursor.execute("SELECT * FROM users")
users = cursor.fetchall()
print("\nUsers:")
for user in users:
    print(user)

# Get all games (limit 10)
cursor.execute("SELECT * FROM games LIMIT 10")
games = cursor.fetchall()
print("\nGames:")
for game in games:
    print(game)

# Get all user_activities (limit 10)
cursor.execute("SELECT * FROM user_activities LIMIT 10")
activities = cursor.fetchall()
print("\nUser Activities:")
for activity in activities:
    print(activity)

conn.close()
