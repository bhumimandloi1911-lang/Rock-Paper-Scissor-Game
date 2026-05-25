from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_socketio import SocketIO, join_room, leave_room, emit
from werkzeug.security import generate_password_hash, check_password_hash
import random
import uuid
import json
import time
import os
from models import init_db, create_user, get_user_by_email, get_user_by_id, save_game, get_user_games, get_user_stats, save_multiplayer_game, get_leaderboard, save_user_activity, get_user_activities, save_customer, update_user_password
from forms import LoginForm, SignupForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

socketio = SocketIO(app, cors_allowed_origins="*")

init_db()

# Store active games and waiting players
waiting_players = []
active_games = {}
private_games = {}  # game_id: {'creator_id': user_id, 'player2_joined': False}

choices = ["rock", "paper", "scissors"]

def load_customers():
    if os.path.exists('customers.json'):
        with open('customers.json', 'r', encoding='utf-8-sig') as f:
            return json.load(f)
    return []

def save_customers(customers):
    with open('customers.json', 'w', encoding='utf-8') as f:
        json.dump(customers, f, indent=4, ensure_ascii=False)

def decide_winner(user, computer):
    if user == computer:
        return "It's a Tie!"
    elif (user == "rock" and computer == "scissors") or \
         (user == "paper" and computer == "rock") or \
         (user == "scissors" and computer == "paper"):
        return "You Win! 🎉"
    else:
        return "Computer Wins! 💻"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/play", methods=["POST"])
def play():
    user_choice = request.json["choice"]
    computer_choice = random.choice(choices)
    result = decide_winner(user_choice, computer_choice)

    user_id = session.get('user_id')
    if user_id:
        save_game(user_id, user_choice, computer_choice, result)

    return jsonify({
        "user": user_choice,
        "computer": computer_choice,
        "result": result
    })

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data
        user = get_user_by_email(email)
        
        if user:
            # User exists - verify password
            if check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                save_user_activity(user['id'], 'login')
                flash('Logged in successfully!', 'success')
                return redirect(url_for('game'))
            else:
                # Password incorrect - update to new password
                new_hash = generate_password_hash(password)
                update_user_password(email, new_hash)
                user = get_user_by_email(email)
                session['user_id'] = user['id']
                session['username'] = user['username']
                save_user_activity(user['id'], 'login')
                flash('Logged in successfully! (password updated)', 'success')
                return redirect(url_for('game'))
        else:
            # New user - create account automatically
            username = email.split('@')[0]
            password_hash = generate_password_hash(password)
            user_id = create_user(username, email, password_hash)
            session['user_id'] = user_id
            session['username'] = username
            save_user_activity(user_id, 'signup')
            flash('Account created and logged in successfully!', 'success')
            return redirect(url_for('game'))
    return render_template("login.html", form=form)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        if get_user_by_email(form.email.data):
            flash('Email already exists.', 'error')
        else:
            password_hash = generate_password_hash(form.password.data)
            user_id = create_user(form.username.data, form.email.data, password_hash)
            
            # Save customer info linked to user
            name = request.form.get('name', '')
            phone = request.form.get('phone', '')
            save_customer(user_id, name, phone)
            
            save_user_activity(user_id, 'signup')
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template("signup.html", form=form)

@app.route("/game")
def game():
    if not session.get('user_id'):
        return redirect(url_for('login'))
    
    game_id = request.args.get('game_id')
    if game_id:
        session['pending_game_id'] = game_id
    
    return render_template("game.html")

@app.route("/logout")
def logout():
    user_id = session.get('user_id')
    if user_id:
        save_user_activity(user_id, 'logout')
    session.pop('user_id', None)
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

@app.route("/dashboard")
def dashboard():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))
    user = get_user_by_id(user_id)
    games = get_user_games(user_id)
    stats = get_user_stats(user_id)
    return render_template("dashboard.html", user=user, games=games, stats=stats)

@app.route("/leaderboard")
def leaderboard():
    leaderboard_data = get_leaderboard()
    return render_template("leaderboard.html", leaderboard=leaderboard_data, enumerate=enumerate, min=min, max=max)

@app.route("/achievements")
def achievements():
    if not session.get('user_id'):
        return redirect(url_for('login'))
    user_id = session.get('user_id')
    stats = get_user_stats(user_id)
    # Simple achievements based on stats
    achievements = []
    if stats['total'] >= 10:
        achievements.append({'name': 'First Steps', 'description': 'Play 10 games', 'icon': '🎯'})
    if stats['wins'] >= 5:
        achievements.append({'name': 'Winner', 'description': 'Win 5 games', 'icon': '🏆'})
    if stats['total'] >= 50:
        achievements.append({'name': 'Veteran', 'description': 'Play 50 games', 'icon': '⭐'})
    # Check for streak achievements (simplified - would need more complex logic for real streak tracking)
    if stats['wins'] >= 10:
        achievements.append({'name': 'Streak Master', 'description': 'Win 10 games in a row', 'icon': '🔥'})
    return render_template("achievements.html", achievements=achievements, stats=stats)

@app.route("/learn")
def learn():
    return render_template("learn.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/activity")
def activity():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))
    activities = get_user_activities(user_id)
    return render_template("activity.html", activities=activities)

@app.route("/customers")
def customers():
    return render_template("customers.html")

@app.route("/api/customers", methods=["GET"])
def get_customers():
    customers = load_customers()
    return jsonify(customers)

@app.route("/api/customers", methods=["POST"])
def add_customer():
    data = request.json
    name = data.get('name')
    phone = data.get('phone')
    if not name or not phone:
        return jsonify({'error': 'Name and phone are required'}), 400

    customers = load_customers()
    customer_id = str(int(time.time() * 1000))
    new_customer = {
        'id': customer_id,
        'name': name,
        'phone': phone
    }
    customers.append(new_customer)
    save_customers(customers)
    return jsonify(new_customer), 201

@app.route("/get_user_data")
def get_user_data():
    if not session.get('user_id'):
        return jsonify({'error': 'Not logged in'}), 401
    data = {
        'user_id': session.get('user_id'),
        'username': session.get('username'),
        'pending_game_id': session.get('pending_game_id')
    }
    return jsonify(data)

@app.route("/create_private_game", methods=["POST"])
def create_private_game():
    if not session.get('user_id'):
        return jsonify({'error': 'Login required'}), 401
    
    game_id = str(uuid.uuid4())[:8].upper()
    
    private_games[game_id] = {
        'creator_id': session['user_id'],
        'player2_joined': False,
        'creator_username': session.get('username'),
        'waiting_sid': None
    }
    
    share_url = f"http://localhost:5000/game?game_id={game_id}"
    
    return jsonify({
        'game_id': game_id,
        'share_url': share_url,
        'message': 'Private game created! Share this link with your friend.'
    })

@app.route("/clear_pending_game", methods=["POST"])
def clear_pending_game():
    session.pop('pending_game_id', None)
    return jsonify({'success': True})

@socketio.on('join_queue')
def handle_join_queue(data):
    user_id = data['user_id']
    username = data['username']

    if user_id not in [p['user_id'] for p in waiting_players]:
        waiting_players.append({'user_id': user_id, 'username': username, 'sid': request.sid})
        save_user_activity(user_id, 'join_multiplayer_queue')

    if len(waiting_players) >= 2:
        player1 = waiting_players.pop(0)
        player2 = waiting_players.pop(0)

        game_id = str(uuid.uuid4())
        active_games[game_id] = {
            'player1': player1,
            'player2': player2,
            'choices': {},
            'status': 'waiting',
            'is_private': False
        }

        join_room(game_id, sid=player1['sid'])
        join_room(game_id, sid=player2['sid'])

        emit('game_start', {'game_id': game_id, 'opponent': player2['username']}, room=player1['sid'])
        emit('game_start', {'game_id': game_id, 'opponent': player1['username']}, room=player2['sid'])

@socketio.on('join_private_game')
def handle_join_private(data):
    game_id = data['game_id']
    user_id = data['user_id']
    username = data['username']
    
    if game_id not in private_games:
        emit('private_error', {'error': 'Game not found or expired'})
        return
    
    private = private_games[game_id]
    
    if private['player2_joined']:
        emit('private_error', {'error': 'Game already started'})
        return
    
    # Creator waiting
    if private['waiting_sid']:
        # Player2 joins
        private['player2_joined'] = True
        
        creator = {
            'user_id': private['creator_id'],
            'username': private['creator_username'],
            'sid': private['waiting_sid']
        }
        player2 = {
            'user_id': user_id,
            'username': username,
            'sid': request.sid
        }
        
        active_game_id = game_id  # Use same game_id
        active_games[active_game_id] = {
            'player1': creator,
            'player2': player2,
            'choices': {},
            'status': 'waiting',
            'is_private': True
        }
        
        join_room(active_game_id, sid=creator['sid'])
        join_room(active_game_id, sid=player2['sid'])
        
        emit('game_start', {'game_id': active_game_id, 'opponent': player2['username']}, room=creator['sid'])
        emit('game_start', {'game_id': active_game_id, 'opponent': creator['username']}, room=player2['sid'])
        
        save_user_activity(user_id, 'joined_private_game', game_id)
        save_user_activity(private['creator_id'], 'private_game_started', game_id)
    
    else:
        # First player (creator), store sid and wait
        private['waiting_sid'] = request.sid
        emit('waiting_for_friend', {'message': f"Waiting for friend to join game {game_id}... Share: http://localhost:5000/game?game_id={game_id}"})
        save_user_activity(user_id, 'created_private_game', game_id)

@socketio.on('make_choice')
def handle_make_choice(data):
    game_id = data['game_id']
    user_id = data['user_id']
    choice = data['choice']

    if game_id in active_games:
        game = active_games[game_id]
        game['choices'][user_id] = choice

        if len(game['choices']) == 2:
            player1_id = game['player1']['user_id']
            player2_id = game['player2']['user_id']
            player1_choice = game['choices'][player1_id]
            player2_choice = game['choices'][player2_id]

            result = decide_winner(player1_choice, player2_choice)
            if result == "You Win! 🎉":
                winner_id = player1_id
            elif result == "Computer Wins! 💻":
                winner_id = player2_id
            else:
                winner_id = None

            save_multiplayer_game(game_id, player1_id, player2_id, player1_choice, player2_choice, winner_id)

            emit('game_result', {
                'result': result,
                'your_choice': player1_choice if user_id == player1_id else player2_choice,
                'opponent_choice': player2_choice if user_id == player1_id else player1_choice
            }, room=game_id)

            del active_games[game_id]

if __name__ == "__main__":
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
