"""
Database module for the S&P 500 Tech News Twitter Bot.
Handles SQLite storage for posted tweets, seen articles, and rate limiting.
"""

import sqlite3
import hashlib
from datetime import datetime, date
from pathlib import Path
from typing import Optional, List, Dict
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import DB_PATH


def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize the database with required tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Table for posted tweets
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posted_tweets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tweet_text TEXT NOT NULL,
            source_url TEXT,
            source_title TEXT,
            company_tickers TEXT,
            virality_score INTEGER,
            posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Table for seen articles (deduplication)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS seen_articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url_hash TEXT UNIQUE NOT NULL,
            title TEXT,
            source_name TEXT,
            seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Table for rate limit tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rate_limits (
            date TEXT PRIMARY KEY,
            tweets_posted INTEGER DEFAULT 0
        )
    """)
    
    conn.commit()
    conn.close()


def hash_url(url: str) -> str:
    """Generate a hash for a URL."""
    return hashlib.md5(url.encode()).hexdigest()


# ============================================
# Posted Tweets Functions
# ============================================

def add_posted_tweet(
    tweet_text: str,
    source_url: str,
    source_title: str,
    company_tickers: List[str],
    virality_score: int
) -> int:
    """Record a posted tweet. Returns the tweet ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO posted_tweets (tweet_text, source_url, source_title, company_tickers, virality_score)
        VALUES (?, ?, ?, ?, ?)
    """, (tweet_text, source_url, source_title, ",".join(company_tickers), virality_score))
    
    tweet_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return tweet_id


def get_recent_tweets(limit: int = 50) -> List[Dict]:
    """Get the most recent posted tweets."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM posted_tweets
        ORDER BY posted_at DESC
        LIMIT ?
    """, (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_tweets_count_today() -> int:
    """Get the number of tweets posted today."""
    conn = get_connection()
    cursor = conn.cursor()
    
    today = date.today().isoformat()
    cursor.execute("""
        SELECT tweets_posted FROM rate_limits WHERE date = ?
    """, (today,))
    
    row = cursor.fetchone()
    conn.close()
    return row["tweets_posted"] if row else 0


def get_tweets_count_month() -> int:
    """Get the number of tweets posted this month."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get first day of current month
    today = date.today()
    first_of_month = today.replace(day=1).isoformat()
    
    cursor.execute("""
        SELECT SUM(tweets_posted) as total FROM rate_limits
        WHERE date >= ?
    """, (first_of_month,))
    
    row = cursor.fetchone()
    conn.close()
    return row["total"] if row and row["total"] else 0


# ============================================
# Rate Limiting Functions
# ============================================

def increment_daily_count():
    """Increment the daily tweet count."""
    conn = get_connection()
    cursor = conn.cursor()
    
    today = date.today().isoformat()
    cursor.execute("""
        INSERT INTO rate_limits (date, tweets_posted)
        VALUES (?, 1)
        ON CONFLICT(date) DO UPDATE SET tweets_posted = tweets_posted + 1
    """, (today,))
    
    conn.commit()
    conn.close()


# ============================================
# Seen Articles Functions (Deduplication)
# ============================================

def is_article_seen(url: str) -> bool:
    """Check if an article URL has already been seen."""
    conn = get_connection()
    cursor = conn.cursor()
    
    url_hash = hash_url(url)
    cursor.execute("""
        SELECT id FROM seen_articles WHERE url_hash = ?
    """, (url_hash,))
    
    row = cursor.fetchone()
    conn.close()
    return row is not None


def mark_article_seen(url: str, title: str, source_name: str):
    """Mark an article as seen."""
    conn = get_connection()
    cursor = conn.cursor()
    
    url_hash = hash_url(url)
    try:
        cursor.execute("""
            INSERT INTO seen_articles (url_hash, title, source_name)
            VALUES (?, ?, ?)
        """, (url_hash, title, source_name))
        conn.commit()
    except sqlite3.IntegrityError:
        # Already exists
        pass
    finally:
        conn.close()


def get_seen_articles_count() -> int:
    """Get the total number of seen articles."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as count FROM seen_articles")
    row = cursor.fetchone()
    conn.close()
    return row["count"] if row else 0


# Initialize database on import
init_database()
