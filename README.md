# Smaug DnD Auction Game

What it is: a tiny framework for simulating a D&D-flavored auction where multiple AI agents bid on items to maximize points/value. The project fits your “Smaug auction” brief: build an agent, plug it into the arena, and see who wins.

What’s in the repo right now

source/ — the game code (agents, auction house, and a script to run a local match). (The directory is present on GitHub.) 
GitHub

Typical files you’ll find/need here:

run_local.py — runs a local match; creates the auction, registers agents, and prints/logs results. (You already ran a similar script and saw output like “MikeAgent bids 25 for Shiny Gem…”, which matches this role.)

auction_house.py — controls rounds, credits each player with gold per round, reveals items, collects bids, resolves winners, and updates scores.

agents.py — defines the Agent interface (e.g., bid(self, items, gold, history) -> dict) and one or more baseline agents (Random/Greedy/Threshold) you can extend.

items.py or inline item helpers — generates per-round items with hidden or public values.

auction_house_log_1.jsonln — example JSON Lines log of one run; each line holds a single event/round (great for analysis/plots later). 
GitHub

check_env.py — quick sanity check for Python environment. 
GitHub

requirements.txt — dependencies (kept small; pure-Python focus). 
GitHub

Typical flow when you run run_local.py:

Setup: Create an AuctionHouse with game settings (players, rounds, gold per round, items per round).

Register agents: Instantiate baseline agents (e.g., RandomAgent, MikeAgent) and optionally your custom agent.

Per round:

The house reveals a set of items (each with an intrinsic value/points).

Each agent gets the same info (items, their current gold, and past history) and returns a bid dictionary like {item_id: amount, ...} (or chooses not to bid).

The house resolves winners (usually highest/valid bid within gold), deducts gold, and awards item value to the winner’s score.

Logging: The engine writes one JSON object per step/round to the .jsonln file.

Results: Print standings; optionally plot or analyze logs later.

This matches the “Smaug Auction Game” milestone you’ve been given (pure Python, simple numpy ok; build your own agent and battle) and the story context in your slides.







> Build an auction-house bot and battle others for hoard-domination. 🐲

This repo contains a tiny Python framework to simulate multi-agent auctions:
each round, players receive gold, see a set of items, submit bids, and the
auction house resolves winners and scores. Your job: implement a smarter agent.

- Context & brief (class slides): “Multiverse Smaug Superiority – Auction House Game.”  
  *Tools: raw Python (numpy optional).*  
- Repo structure and current files are visible on GitHub.  
- Example JSONL log is included for analysis.

## Features

- **Deterministic game loop** with per-round gold and multiple items
- **Pluggable agents** (extend a base `Agent` class and override `bid(...)`)
- **JSON Lines logging** for easy post-run analytics
- **Zero heavy deps**; quick to run locally

## Repo structure

