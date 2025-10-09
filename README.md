# Smaug DnD Auction Game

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

