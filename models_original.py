import sqlite3
import os

DATABASE = 'game.db'

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with get_db() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            user_choice TEXT NOT NULL,
            computer_choice TEXT NOT NULL,
            result TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS multiplayer_games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT NOT NULL,
            player1_id INTEGER NOT NULL,
            player2_id INTEGER NOT NULL,
            player1_choice TEXT,
            player2_choice TEXT,
            winner_id INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (player1_id) REFERENCES users (id),
            FOREIGN KEY (player2_id) REFERENCES users (id),
            FOREIGN KEY (winner_id) REFERENCES users (id)
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS user_activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            activity_type TEXT NOT NULL,
            details TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''')

def create_user(username, email, password_hash):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                       (username, email, password_hash))
        db.commit()
        return cursor.lastrowid

def get_user_by_email(email):
    with get_db() as db:
        return db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()

def get_user_by_id(user_id):
    with get_db() as db:
        return db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()

def save_game(user_id, user_choice, computer_choice, result):
    with get_db() as db:
        db.execute('INSERT INTO games (user_id, user_choice, computer_choice, result) VALUES (?, ?, ?, ?)',
                   (user_id, user_choice, computer_choice, result))

def get_user_games(user_id):
    with get_db() as db:
        return db.execute('SELECT * FROM games WHERE user_id = ? ORDER BY timestamp DESC', (user_id,)).fetchall()

def get_user_stats(user_id):
    with get_db() as db:
        games = db.execute('SELECT result FROM games WHERE user_id = ?', (user_id,)).fetchall()
        wins = sum(1 for g in games if g['result'] == 'You Win! 🎉')
        losses = sum(1 for g in games if g['result'] == 'Computer Wins! 💻')
        ties = sum(1 for g in games if g['result'] == "It's a Tie!")
        return {'wins': wins, 'losses': losses, 'ties': ties, 'total': len(games)}

def save_multiplayer_game(game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id):
    with get_db() as db:
        db.execute('INSERT INTO multiplayer_games (game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id) VALUES (?, ?, ?, ?, ?, ?)',
                   (game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id))

def get_leaderboard():
    with get_db() as db:
        rows = db.execute('''
            SELECT u.id,
                   u.username,
                   u.email,
                   COUNT(CASE WHEN m.winner_id = u.id THEN 1 END) as wins,
                   COUNT(DISTINCT CASE WHEN m.player1_id = u.id OR m.player2_id = u.id THEN m.id END) as total_games,
                   SUM(CASE WHEN m.player1_id = u.id AND m.player1_choice = m.player2_choice THEN 1 
                           WHEN m.player2_id = u.id AND m.player1_choice = m.player2_choice THEN 1 
                           ELSE 0 END) as ties,
                   MAX(m.timestamp) as last_played
            FROM users u
            LEFT JOIN multiplayer_games m ON u.id = m.player1_id OR u.id = m.player2_id
            GROUP BY u.id
            ORDER BY wins DESC
            LIMIT 10
        ''').fetchall()
        
        # Convert Row objects to dictionaries and calculate losses
        result = []
        for row in rows:
            row_dict = dict(row)
            # Calculate losses = total games - wins - ties
            row_dict['losses'] = row_dict['total_games'] - row_dict['wins'] - (row_dict['ties'] or 0)
            result.append(row_dict)
        
        return result

def save_user_activity(user_id, activity_type, details=None):
    with get_db() as db:
        db.execute('INSERT INTO user_activities (user_id, activity_type, details) VALUES (?, ?, ?)',
                   (user_id, activity_type, details))

def get_user_activities(user_id):
    with get_db() as db:
        return db.execute('SELECT * FROM user_activities WHERE user_id = ? ORDER BY timestamp DESC', (user_id,)).fetchall()

def save_customer(user_id, name, phone):
    with get_db() as db:
        db.execute('INSERT INTO customers (user_id, name, phone) VALUES (?, ?, ?)',
                   (user_id, name, phone))

def get_customer_by_user_id(user_id):
    with get_db() as db:
        return db.execute('SELECT * FROM customers WHERE user_id = ?', (user_id,)).fetchone()

def update_user_password(email, new_password_hash):
    with get_db() as db:
        db.execute('UPDATE users SET password_hash = ? WHERE email = ?', (new_password_hash, email))
        db.commit()
