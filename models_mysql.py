import mysql.connector
from mysql.connector import Error

# MySQL Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'R@bhumi#11',
    'database': 'RockPaperScissor_game'
}

def get_db():
    db = mysql.connector.connect(**DB_CONFIG)
    db.autocommit = True
    return db

def get_db_connection():
    """Create a connection without specifying database (for initial setup)"""
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='R@bhumi#11'
    )

def init_db():
    """Initialize database and tables"""
    try:
        # First connect without database to create it if needed
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS RockPaperScissor_game")
        cursor.close()
        conn.close()
        
        # Now connect to the database and create tables
        with get_db() as db:
            cursor = db.cursor()
            
            cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL
            )''')
            
            cursor.execute('''CREATE TABLE IF NOT EXISTS games (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                user_choice VARCHAR(20) NOT NULL,
                computer_choice VARCHAR(20) NOT NULL,
                result VARCHAR(50) NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )''')
            
            cursor.execute('''CREATE TABLE IF NOT EXISTS multiplayer_games (
                id INT AUTO_INCREMENT PRIMARY KEY,
                game_id VARCHAR(50) NOT NULL,
                player1_id INT NOT NULL,
                player2_id INT NOT NULL,
                player1_choice VARCHAR(20),
                player2_choice VARCHAR(20),
                winner_id INT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (player1_id) REFERENCES users (id),
                FOREIGN KEY (player2_id) REFERENCES users (id),
                FOREIGN KEY (winner_id) REFERENCES users (id)
            )''')
            
            cursor.execute('''CREATE TABLE IF NOT EXISTS user_activities (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                activity_type VARCHAR(50) NOT NULL,
                details TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )''')
            
            # Drop and recreate customers table to ensure correct schema
            cursor.execute('DROP TABLE IF EXISTS customers')
            
            cursor.execute('''CREATE TABLE customers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )''')
            
    except Error as e:
        print(f"Error initializing database: {e}")
        raise

def create_user(username, email, password_hash):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)',
                       (username, email, password_hash))
        return cursor.lastrowid

def get_user_by_email(email):
    with get_db() as db:
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        return cursor.fetchone()

def get_user_by_id(user_id):
    with get_db() as db:
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
        return cursor.fetchone()

def save_game(user_id, user_choice, computer_choice, result):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('INSERT INTO games (user_id, user_choice, computer_choice, result) VALUES (%s, %s, %s, %s)',
                       (user_id, user_choice, computer_choice, result))

def get_user_games(user_id):
    with get_db() as db:
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT * FROM games WHERE user_id = %s ORDER BY timestamp DESC', (user_id,))
        return cursor.fetchall()

def get_user_stats(user_id):
    with get_db() as db:
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT result FROM games WHERE user_id = %s', (user_id,))
        games = cursor.fetchall()
        wins = sum(1 for g in games if g['result'] == 'You Win! 🎉')
        losses = sum(1 for g in games if g['result'] == 'Computer Wins! 💻')
        ties = sum(1 for g in games if g['result'] == "It's a Tie!")
        return {'wins': wins, 'losses': losses, 'ties': ties, 'total': len(games)}

def save_multiplayer_game(game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('INSERT INTO multiplayer_games (game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id) VALUES (%s, %s, %s, %s, %s, %s)',
                       (game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id))

def get_leaderboard():
    with get_db() as db:
        cursor = db.cursor(dictionary=True)
        # Get combined stats from both single player and multiplayer games
        cursor.execute('''
            SELECT 
                u.id,
                u.username,
                u.email,
                COALESCE(multiplayer_wins.wins, 0) + COALESCE(singleplayer_wins.wins, 0) as wins,
                COALESCE(multiplayer_wins.total_games, 0) + COALESCE(singleplayer_wins.total_games, 0) as total_games,
                GREATEST(COALESCE(multiplayer_wins.last_played, '1970-01-01'), COALESCE(singleplayer_wins.last_played, '1970-01-01')) as last_played
            FROM users u
            LEFT JOIN (
                SELECT 
                    player1_id as user_id,
                    COUNT(winner_id) as wins,
                    COUNT(*) as total_games,
                    MAX(timestamp) as last_played
                FROM multiplayer_games
                GROUP BY player1_id
                UNION ALL
                SELECT 
                    player2_id as user_id,
                    COUNT(winner_id) as wins,
                    COUNT(*) as total_games,
                    MAX(timestamp) as last_played
                FROM multiplayer_games
                GROUP BY player2_id
            ) multiplayer_wins ON u.id = multiplayer_wins.user_id
            LEFT JOIN (
                SELECT 
                    user_id,
                    SUM(CASE WHEN result = 'You Win! 🎉' THEN 1 ELSE 0 END) as wins,
                    COUNT(*) as total_games,
                    MAX(timestamp) as last_played
                FROM games
                GROUP BY user_id
            ) singleplayer_wins ON u.id = singleplayer_wins.user_id
            GROUP BY u.id
            ORDER BY wins DESC, total_games DESC
            LIMIT 10
        ''')
        return cursor.fetchall()

def save_user_activity(user_id, activity_type, details=None):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('INSERT INTO user_activities (user_id, activity_type, details) VALUES (%s, %s, %s)',
                       (user_id, activity_type, details))

def get_user_activities(user_id):
    with get_db() as db:
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT * FROM user_activities WHERE user_id = %s ORDER BY timestamp DESC', (user_id,))
        return cursor.fetchall()

def save_customer(user_id, name, phone):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('INSERT INTO customers (user_id, name, phone) VALUES (%s, %s, %s)',
                       (user_id, name, phone))

def get_customer_by_user_id(user_id):
    with get_db() as db:
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT * FROM customers WHERE user_id = %s', (user_id,))
        return cursor.fetchone()

def update_user_password(email, new_password_hash):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('UPDATE users SET password_hash = %s WHERE email = %s', (new_password_hash, email))
        db.commit()
