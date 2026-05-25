import sqlite3
import random
import uuid
from datetime import datetime, timedelta

DATABASE = 'game.db'

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def seed_leaderboard():
    with get_db() as db:
        # Get all users
        users = db.execute('SELECT * FROM users').fetchall()
        
        # Ensure we have at least 4 users
        if len(users) < 4:
            print(f"Found only {len(users)} users. Creating additional test users...")
            test_users = [
                ('ChampionPro', 'champion@test.com'),
                ('SecondPlace', 'second@test.com'),
                ('ThirdPlayer', 'third@test.com'),
                ('RookieGamer', 'rookie@test.com'),
            ]
            for username, email in test_users:
                try:
                    db.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                               (username, email, 'dummy'))
                except:
                    pass  # User might already exist
            db.commit()
            users = db.execute('SELECT * FROM users').fetchall()
        
        print(f"Found {len(users)} users")
        
        # Clear existing multiplayer games for fresh start
        db.execute('DELETE FROM multiplayer_games')
        db.commit()
        
        # Create multiplayer games between users
        game_count = 0
        
        # Create games for leaderboard data - using modulo to handle any number of users
        game_scenarios = [
            # User 0 (Champion) wins more
            (0, 1, 'rock', 'scissors'),  # Champion wins
            (0, 2, 'paper', 'rock'),    # Champion wins
            (0, 3, 'scissors', 'paper'), # Champion wins
            (0, 1, 'paper', 'rock'),    # Champion wins
            (0, 2, 'rock', 'scissors'), # Champion wins
            (0, 3, 'rock', 'scissors'), # Champion wins
            (0, 1, 'paper', 'scissors'),# Second wins
            # User 1 (Second) has some wins
            (1, 0, 'paper', 'rock'),    # Second wins
            (1, 2, 'scissors', 'paper'), # Second wins
            (1, 3, 'rock', 'scissors'), # Second wins
            (1, 0, 'rock', 'paper'),    # Champion wins
            (1, 2, 'paper', 'scissors'), # Third wins
            (1, 3, 'scissors', 'rock'), # Champion wins
            # User 2 (Third) has fewer wins
            (2, 0, 'paper', 'rock'),   # Third wins
            (2, 1, 'scissors', 'paper'),# Third wins
            (2, 3, 'rock', 'scissors'), # Third wins
            (2, 0, 'rock', 'paper'),   # Champion wins
            (2, 1, 'rock', 'rock'),     # Tie
            (2, 3, 'paper', 'scissors'),# Fourth wins
            # User 3 (Fourth) has few wins
            (3, 0, 'paper', 'rock'),    # Fourth wins
            (3, 1, 'scissors', 'paper'),# Fourth wins
            (3, 2, 'rock', 'scissors'), # Fourth wins
            (3, 0, 'rock', 'rock'),     # Tie
            (3, 1, 'paper', 'scissors'),# Second wins
        ]
        
        for idx1, idx2, p1_choice, p2_choice in game_scenarios:
            # Handle case where we don't have enough users
            if idx1 >= len(users) or idx2 >= len(users):
                continue
                
            player1_id = users[idx1]['id']
            player2_id = users[idx2]['id']
            
            game_id = str(uuid.uuid4())
            
            # Determine winner
            if (p1_choice == 'rock' and p2_choice == 'scissors') or \
               (p1_choice == 'paper' and p2_choice == 'rock') or \
               (p1_choice == 'scissors' and p2_choice == 'paper'):
                winner_id = player1_id
            elif (p2_choice == 'rock' and p1_choice == 'scissors') or \
                 (p2_choice == 'paper' and p1_choice == 'rock') or \
                 (p2_choice == 'scissors' and p1_choice == 'paper'):
                winner_id = player2_id
            else:
                winner_id = None  # Tie
            
            # Random timestamp within last 7 days
            days_ago = random.randint(0, 7)
            timestamp = datetime.now() - timedelta(days=days_ago)
            
            db.execute('''INSERT INTO multiplayer_games 
                         (game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id, timestamp) 
                         VALUES (?, ?, ?, ?, ?, ?, ?)''',
                       (game_id, player1_id, player2_id, p1_choice, p2_choice, winner_id, timestamp))
            game_count += 1
        
        db.commit()
        print(f"Created {game_count} multiplayer games for leaderboard!")
        
        # Show current leaderboard
        print("\n--- Current Leaderboard ---")
        rows = db.execute('''
            SELECT u.username, u.email,
                   COUNT(m.winner_id) as wins,
                   COUNT(DISTINCT CASE WHEN m.player1_id = u.id OR m.player2_id = u.id THEN m.id END) as total_games,
                   MAX(m.timestamp) as last_played
            FROM users u
            LEFT JOIN multiplayer_games m ON u.id = m.player1_id OR u.id = m.player2_id
            GROUP BY u.id
            ORDER BY wins DESC
            LIMIT 10
        ''').fetchall()
        
        for i, row in enumerate(rows, 1):
            print(f"{i}. {row['username']} - {row['wins']} wins, {row['total_games']} games")

if __name__ == '__main__':
    seed_leaderboard()
