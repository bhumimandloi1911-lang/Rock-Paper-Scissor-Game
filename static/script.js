const socket = io();
let currentGameMode = 'single';
let currentGameId = null;
let userId = null;
let username = null;

// Initialize user data from session
fetch('/get_user_data')
    .then(response => response.json())
    .then(data => {
        userId = data.user_id;
        username = data.username;
        if (data.pending_game_id) {
            joinPrivateGame(data.pending_game_id);
        }
    })
    .catch(error => console.error('Error getting user data:', error));

function createPrivateGame() {
    fetch('/create_private_game', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            alert(`Private game created! Share this link: ${data.share_url}`);
            navigator.clipboard.writeText(data.share_url).then(() => {
                console.log('Link copied to clipboard');
            });
        })
        .catch(error => console.error('Error:', error));
}

function joinPrivateGame(gameId) {
    document.getElementById('waitingRoom').innerHTML = '<h2>Joining private game...</h2><div class="spinner"></div>';
    document.getElementById('waitingRoom').classList.remove('hidden');
    document.getElementById('gameRoom').classList.add('hidden');
    
    socket.emit('join_private_game', { game_id: gameId, user_id: userId, username: username });
}

function quickMatch() {
    joinQueue();
}

function setGameMode(mode) {
    currentGameMode = mode;
    document.getElementById('singlePlayerBtn').classList.toggle('active', mode === 'single');
    document.getElementById('multiPlayerBtn').classList.toggle('active', mode === 'multi');
    document.getElementById('singlePlayerMode').classList.toggle('hidden', mode !== 'single');
    document.getElementById('multiPlayerMode').classList.toggle('hidden', mode !== 'multi');
}

function playGame(choice) {
    if (currentGameMode === 'single') {
        fetch("/play", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ choice: choice })
        })
        .then(response => response.json())
        .then(data => {
            document.getElementById("userChoice").innerText =
                "You chose: " + data.user;
            document.getElementById("computerChoice").innerText =
                "Computer chose: " + data.computer;
            document.getElementById("gameResult").innerText =
                data.result;
        });
    }
}

function joinQueue() {
    document.getElementById('waitingRoom').classList.remove('hidden');
    document.getElementById('gameRoom').classList.add('hidden');

    socket.emit('join_queue', { user_id: userId, username: username });
}

function makeMultiChoice(choice) {
    if (currentGameId) {
        socket.emit('make_choice', { game_id: currentGameId, user_id: userId, choice: choice });
    }
}

socket.on('game_start', function(data) {
    currentGameId = data.game_id;
    document.getElementById('waitingRoom').classList.add('hidden');
    document.getElementById('gameRoom').classList.remove('hidden');
    document.getElementById('opponentName').textContent = data.opponent;
});

socket.on('game_result', function(data) {
    document.getElementById('yourChoice').textContent = data.your_choice;
    document.getElementById('opponentChoice').textContent = data.opponent_choice;
    document.getElementById('multiGameResult').textContent = data.result;

    // Reset for next game
    setTimeout(() => {
        setGameMode('single');
        currentGameId = null;
    }, 3000);
});

socket.on('private_error', function(data) {
    alert('Error: ' + data.error);
    setGameMode('single');
});

socket.on('waiting_for_friend', function(data) {
    document.getElementById('waitingRoom').innerHTML = `
        <h2>Waiting for Friend...</h2>
        <div class="spinner"></div>
        <p>${data.message}</p>
        <button onclick="setGameMode('single')">Cancel</button>
    `;
});

// Add some animations and interactivity to login/signup forms
function joinById() {
    const gameIdInput = document.getElementById('gameIdInput');
    let gameId = gameIdInput.value.trim();
    
    // Extract game ID from link if pasted
    const match = gameId.match(/game_id=([A-Z0-9]+)/);
    if (match) {
        gameId = match[1];
    }
    
    if (gameId) {
        joinPrivateGame(gameId);
        gameIdInput.value = '';
    }
}

// Show multiplayer controls when multi tab selected
document.getElementById('multiPlayerBtn').addEventListener('click', function() {
    setTimeout(() => {
        document.querySelector('.multiplayer-controls').classList.remove('hidden');
    }, 100);
});

document.addEventListener('DOMContentLoaded', function() {
    // Add floating animation to form elements
    const formGroups = document.querySelectorAll('.form-group');
    formGroups.forEach((group, index) => {
        group.style.animationDelay = `${index * 0.1}s`;
        group.classList.add('animate-in');
    });

    // Add click animation to buttons
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            this.classList.add('clicked');
            setTimeout(() => {
                this.classList.remove('clicked');
            }, 200);
        });
    });

    // Add input focus effects
    const inputs = document.querySelectorAll('.form-control');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        input.addEventListener('blur', function() {
            this.parentElement.classList.remove('focused');
        });
    });

    // Game page animations
    if (document.querySelector('.game-container')) {
        // Add click animations to game buttons
        const gameButtons = document.querySelectorAll('.buttons button');
        gameButtons.forEach(button => {
            button.addEventListener('click', function() {
                this.classList.add('clicked');
                setTimeout(() => {
                    this.classList.remove('clicked');
                }, 300);
            });
        });

        // Animate result display
        const resultElement = document.querySelector('.result');
        if (resultElement) {
            const observer = new MutationObserver(function(mutations) {
                mutations.forEach(function(mutation) {
                    if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                        resultElement.style.animation = 'none';
                        setTimeout(() => {
                            resultElement.style.animation = 'resultFadeIn 0.5s ease-out';
                        }, 10);
                    }
                });
            });
            observer.observe(resultElement, { childList: true, subtree: true });
        }
    }

    // Leaderboard animations
    if (document.querySelector('.leaderboard-table')) {
        // Stagger row animations on page load
        const rows = document.querySelectorAll('.leaderboard-table tbody tr');
        rows.forEach((row, index) => {
            row.style.animationDelay = `${(index + 1) * 0.1}s`;
        });
    }
});
