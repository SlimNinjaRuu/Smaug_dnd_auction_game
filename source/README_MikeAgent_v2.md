## Run MikeAgent_v2 <3

### 1) Install & start the server
pip install dnd_auction_game
uvicorn dnd_auction_game.server:app --port 8000

### 2) Start my agents (custom + baseline)
python -m runners.run_mike_agent_v2

### 3) Play a match (new terminal)
python -m dnd_auction_game.play 12
# Then open http://127.0.0.1:8000 to observe bids & leaderboard.

### Strategy (MikeAgent_v2)
- Expected-value pricing of dice (+ mild variance penalty)
- Opponent-aware clearing price prediction from previous round
- Bank-aware pacing: reserves gold early; ramps aggression late
- Allocates bids across top-N auctions by value/price



## Run my custom agent (MikeAgent_v2)

1) Create venv & install
python -m venv .venv
.\.venv\Scripts\activate
pip install dnd_auction_game

2) Start server (default port expected by play.py)
uvicorn dnd_auction_game.server:app --port 8095

3) Start my agents (custom + baseline)
python -m source.runners

4) Run a 12-round match (new terminal)
python -m dnd_auction_game.play 12

5) Watch the UI
http://127.0.0.1:8095/
