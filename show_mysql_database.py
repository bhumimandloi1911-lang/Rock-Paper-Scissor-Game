import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'R@bhumi#11',
    'database': 'RockPaperScissor_game'
}

def show_mysql_data():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Get all users
        print("=" * 70)
        print("📊 USERS TABLE")
        print("=" * 70)
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        print(f"{'ID':<5} {'Username':<20} {'Email':<35}")
        print("-" * 70)
        for user in users:
            print(f"{user[0]:<5} {user[1]:<20} {user[2]:<35}")
        
        # Get all customers
        print("\n" + "=" * 70)
        print("📊 CUSTOMERS TABLE")
        print("=" * 70)
        cursor.execute("SELECT * FROM customers")
        customers = cursor.fetchall()
        print(f"{'ID':<5} {'User ID':<10} {'Name':<20} {'Phone':<15} {'Created At'}")
        print("-" * 70)
        if customers:
            for customer in customers:
                print(f"{customer[0]:<5} {customer[1]:<10} {customer[2]:<20} {customer[3]:<15} {customer[4]}")
        else:
            print("No customers found")
        
        # Get all games
        print("\n" + "=" * 70)
        print("📊 GAMES TABLE")
        print("=" * 70)
        cursor.execute("SELECT * FROM games ORDER BY id DESC")
        games = cursor.fetchall()
        print(f"{'ID':<5} {'User ID':<8} {'User Choice':<12} {'Computer Choice':<15} {'Result':<20} {'Timestamp'}")
        print("-" * 90)
        for game in games:
            print(f"{game[0]:<5} {game[1]:<8} {game[2]:<12} {game[3]:<15} {game[4]:<20} {game[5]}")
        
        # Get user activities
        print("\n" + "=" * 70)
        print("📊 USER ACTIVITIES TABLE")
        print("=" * 70)
        cursor.execute("SELECT * FROM user_activities ORDER BY id DESC")
        activities = cursor.fetchall()
        print(f"{'ID':<5} {'User ID':<8} {'Activity Type':<20} {'Details':<20} {'Timestamp'}")
        print("-" * 80)
        for activity in activities:
            details = activity[3] if activity[3] else "None"
            print(f"{activity[0]:<5} {activity[1]:<8} {activity[2]:<20} {str(details):<20} {activity[4]}")
        
        # Get multiplayer games
        print("\n" + "=" * 70)
        print("📊 MULTIPLAYER GAMES TABLE")
        print("=" * 70)
        cursor.execute("SELECT * FROM multiplayer_games ORDER BY id DESC")
        multi_games = cursor.fetchall()
        print(f"{'ID':<5} {'Game ID':<40} {'Player1':<10} {'Player2':<10} {'P1 Choice':<12} {'P2 Choice':<12} {'Winner ID':<10}")
        print("-" * 110)
        for mg in multi_games:
            print(f"{mg[0]:<5} {mg[1]:<40} {mg[2]:<10} {mg[3]:<10} {str(mg[4]):<12} {str(mg[5]):<12} {str(mg[6]):<10}")
        
        conn.close()
        print("\n" + "=" * 70)
        print("✅ Successfully connected to MySQL database!")
        print("Database: RockPaperScissor_game")
        print("=" * 70)
        
    except mysql.connector.Error as e:
        print(f"❌ Error connecting to MySQL: {e}")

if __name__ == "__main__":
    show_mysql_data()
