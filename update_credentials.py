import sqlite3
from werkzeug.security import generate_password_hash

def update_user_credentials(email, new_password):
    """Update user password based on email"""
    conn = sqlite3.connect('c:/Users/HP/OneDrive/Desktop/Python Project/Rock Paper Scissor Game/game.db')
    cursor = conn.cursor()
    
    # Generate new hash
    new_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
    
    # Update password
    cursor.execute("UPDATE users SET password_hash = ? WHERE email = ?", (new_hash, email))
    
    if cursor.rowcount > 0:
        conn.commit()
        print(f"✓ Updated password for {email}")
        result = True
    else:
        print(f"✗ User not found: {email}")
        result = False
    
    conn.close()
    return result

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) >= 3:
        email = sys.argv[1]
        password = sys.argv[2]
        update_user_credentials(email, password)
        
        # Show all users after update
        conn = sqlite3.connect('c:/Users/HP/OneDrive/Desktop/Python Project/Rock Paper Scissor Game/game.db')
        cursor = conn.cursor()
        

        
cursor.execute("SELECT id, username, email FROM users")
users_list=cursor.fetchall()

print("\nAll Users:")
for u in users_list:
   print(f"ID:{u[0]}, Username:{u[1]}, Email:{u[2]}")
conn.close() 
else:       
   print("Usage: python update_credentials.py <email> <new_password>")
