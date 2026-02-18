# Sports Prediction Dashboard

Streamlit dashboard for monitoring BET/NO BET decisions from the Sports Prediction Engine.

## Features

- 📊 **Overview** - Bankroll, win rate, recent bets
- 📜 **BET History** - All BET recommendations with filters
- 💰 **Bankroll Tracker** - Current balance, charts, history
- ℹ️ **System Info** - Configuration details

## Deployment

### Streamlit Cloud

1. Push this repo to GitHub
2. Go to https://share.streamlit.io
3. Connect your GitHub account
4. Select this repository
5. Set main file: `streamlit_app.py`
6. Click "Deploy"

Your dashboard will be live at: `https://your-app-name.streamlit.app`

## Data Source

This dashboard connects to **Supabase** for real-time data:
- BET alerts are pushed automatically when predictions are made
- Bankroll updates in real-time
- No local database needed

## Required Tables in Supabase

```sql
CREATE TABLE bet_alerts (
    id SERIAL PRIMARY KEY,
    match_id TEXT,
    home_team TEXT,
    away_team TEXT,
    bet_on TEXT,
    odds REAL,
    reasoning TEXT,
    sent_at TIMESTAMP DEFAULT NOW(),
    status TEXT DEFAULT 'pending'
);

CREATE TABLE bet_results (
    id SERIAL PRIMARY KEY,
    match_id TEXT,
    alert_id INTEGER,
    won BOOLEAN,
    home_score INTEGER,
    away_score INTEGER,
    score TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE bankroll_history (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT NOW(),
    bankroll REAL,
    total_bets INTEGER,
    total_profit REAL
);
```
