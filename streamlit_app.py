#!/usr/bin/env python3
"""
Sports Prediction Engine Dashboard
Streamlit web interface for monitoring BET/NO BET decisions
Uses Supabase for persistent data storage
"""

import streamlit as st
import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from supabase import create_client, Client

# Supabase configuration
SUPABASE_URL = "https://taoopweaxhvhsfypbwlq.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRhb29wd2VheGh2aHNmeXBid2xxIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzEzODc2NjMsImV4cCI6MjA4Njk2MzY2M30.dJz_Ur1MtAZoWnnEKkYuWQ9UCAuhTPXTAYs4PsbgleY"

# Initialize Supabase client
@st.cache_resource
def get_supabase_client():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

# Page config
st.set_page_config(
    page_title="Sports Prediction Dashboard",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
    }
    .bet-yes {
        color: #28a745;
        font-weight: bold;
    }
    .bet-no {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def load_bankroll():
    """Load current bankroll from Supabase"""
    try:
        supabase = get_supabase_client()
        response = supabase.table('bankroll_history').select('*').order('timestamp', desc=True).limit(1).execute()
        if response.data:
            return response.data[0]
        return {"bankroll": 1000, "total_bets": 0, "total_profit": 0}
    except Exception as e:
        st.error(f"Error loading bankroll: {e}")
        return {"bankroll": 1000, "total_bets": 0, "total_profit": 0}

def load_bet_alerts():
    """Load all BET alerts from Supabase"""
    try:
        supabase = get_supabase_client()
        response = supabase.table('bet_alerts').select('*').order('sent_at', desc=True).execute()
        if response.data:
            return pd.DataFrame(response.data)
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading bet alerts: {e}")
        return pd.DataFrame()

def load_bet_results():
    """Load bet results from Supabase"""
    try:
        supabase = get_supabase_client()
        response = supabase.table('bet_results').select('*').order('created_at', desc=True).execute()
        if response.data:
            return pd.DataFrame(response.data)
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading bet results: {e}")
        return pd.DataFrame()

def load_bankroll_history():
    """Load bankroll history from Supabase"""
    try:
        supabase = get_supabase_client()
        response = supabase.table('bankroll_history').select('*').order('timestamp').execute()
        if response.data:
            return pd.DataFrame(response.data)
        return pd.DataFrame()
    except Exception as e:
        return pd.DataFrame()

# Sidebar
st.sidebar.title("⚽ Sports Prediction Dashboard")
st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio(
    "Navigation",
    ["Overview", "BET History", "Bankroll", "System Info"]
)

st.sidebar.markdown("---")
st.sidebar.info("""
**System Status:** Active
- Database: Supabase
- Storage: Persistent
- Updates: Real-time
""")

# Main content
if page == "Overview":
    st.markdown('<p class="main-header">Dashboard Overview</p>', unsafe_allow_html=True)
    
    # Load data
    bankroll = load_bankroll()
    alerts_df = load_bet_alerts()
    results_df = load_bet_results()
    
    # Calculate metrics
    total_bets = len(alerts_df)
    wins = len(results_df[results_df['won'] == True]) if not results_df.empty else 0
    win_rate = (wins / len(results_df) * 100) if len(results_df) > 0 else 0
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Current Bankroll",
            value=f"${bankroll.get('bankroll', 1000):,.2f}",
            delta=f"${bankroll.get('total_profit', 0):+.2f}"
        )
    
    with col2:
        st.metric(
            label="📊 Total BETS Placed",
            value=total_bets
        )
    
    with col3:
        st.metric(
            label="🏆 Win Rate",
            value=f"{win_rate:.1f}%"
        )
    
    with col4:
        st.metric(
            label="✅ Wins / ❌ Losses",
            value=f"{wins} / {len(results_df) - wins}" if not results_df.empty else "0 / 0"
        )
    
    st.markdown("---")
    
    # Recent activity
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Recent BET Alerts")
        if not alerts_df.empty:
            recent = alerts_df.head(10)[['sent_at', 'home_team', 'away_team', 'bet_on', 'odds', 'status']]
            st.dataframe(recent, use_container_width=True)
        else:
            st.info("No BET alerts yet. Waiting for matches.")
    
    with col2:
        st.subheader("📊 System Activity")
        activity_data = {
            'Metric': ['Total BETS', 'Wins', 'Losses', 'Pending'],
            'Count': [total_bets, wins, len(results_df) - wins, total_bets - len(results_df)]
        }
        activity_df = pd.DataFrame(activity_data)
        st.dataframe(activity_df, use_container_width=True)

elif page == "BET History":
    st.header("📜 BET History")
    
    alerts_df = load_bet_alerts()
    results_df = load_bet_results()
    
    if not alerts_df.empty:
        # Filters
        col1, col2 = st.columns(2)
        with col1:
            team_filter = st.text_input("Filter by team:")
        with col2:
            status_filter = st.selectbox("Status:", ["All", "pending", "won", "lost"])
        
        # Filter data
        filtered_df = alerts_df.copy()
        if team_filter:
            filtered_df = filtered_df[
                filtered_df['home_team'].str.contains(team_filter, case=False) |
                filtered_df['away_team'].str.contains(team_filter, case=False)
            ]
        
        # Display all bets
        st.subheader("All BET Recommendations")
        
        for idx, row in filtered_df.iterrows():
            with st.expander(f"{row['home_team']} vs {row['away_team']} - {row['sent_at'][:10] if row['sent_at'] else 'Unknown'}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Match:** {row['home_team']} vs {row['away_team']}")
                    st.write(f"**BET ON:** {row['bet_on']}")
                with col2:
                    st.write(f"**Odds:** {row['odds']}")
                    st.write(f"**Status:** {row['status']}")
                with col3:
                    st.write(f"**Sent:** {row['sent_at'][:16] if row['sent_at'] else 'Unknown'}")
                st.write(f"**Reasoning:** {row['reasoning']}")
    else:
        st.info("No BET history yet. The system will start placing bets once matches are analyzed.")

elif page == "Bankroll":
    st.header("💰 Bankroll Tracker")
    
    bankroll = load_bankroll()
    history_df = load_bankroll_history()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Current Bankroll", f"${bankroll.get('bankroll', 1000):,.2f}")
    with col2:
        st.metric("Total Bets", bankroll.get('total_bets', 0))
    with col3:
        st.metric("Total Profit", f"${bankroll.get('total_profit', 0):+.2f}")
    
    # Bankroll history chart
    if not history_df.empty:
        st.subheader("Bankroll Over Time")
        st.line_chart(history_df.set_index('timestamp')['bankroll'])
    else:
        st.info("No bankroll history yet. Starting from $1,000.")

elif page == "System Info":
    st.header("ℹ️ System Information")
    
    st.subheader("System Configuration")
    
    info_data = {
        'Setting': [
            'System Version',
            'Database',
            'Max Odds',
            'Betting Mode',
            'Upset Assessment',
            'ALMA Status'
        ],
        'Value': [
            'v4.1',
            'Supabase (PostgreSQL)',
            '≤ 2.0 (Favorites only)',
            'BET/NO BET (Binary)',
            'Conservative (ANY doubt = NO BET)',
            'DISABLED (learning phase)'
        ]
    }
    
    info_df = pd.DataFrame(info_data)
    st.table(info_df)
    
    st.subheader("Supabase Configuration")
    st.code(f"""
Supabase URL: {SUPABASE_URL}
Status: Connected
Tables: bet_alerts, bet_results, bankroll_history
    """)

# Footer
st.markdown("---")
st.caption(f"Last updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
