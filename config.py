"""
Configuration settings for the S&P 500 Tech News Twitter Bot.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
DB_PATH = DATA_DIR / "bot.db"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Twitter/X API Configuration
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
TWITTER_ACCESS_TOKEN_SECRET = os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")

# LLM Configuration
# Providers: "gemini" (free), "groq" (free), "openai", "anthropic", or "ollama" (local)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")  # Default to free Gemini
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")  # Free tier: 30 req/min
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")  # Free tier: 60 req/min
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

# Finnhub API
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")

# Unsplash API (for fallback images)
UNSPLASH_API_KEY = os.getenv("UNSPLASH_API_KEY", "")

# Rate Limiting
MAX_TWEETS_PER_MONTH = 500  # X API free tier limit
MAX_TWEETS_PER_DAY = 12     # Target: 8-12 high-quality tweets per day
VIRALITY_THRESHOLD = 70     # Minimum score to post (0-100)

# Tweet Generation Settings
TWEET_MIN_CHARS = 220       # Preferred minimum tweet length
TWEET_MAX_CHARS = 260       # Preferred maximum tweet length (leave room for engagement)

# News Fetching
NEWS_FETCH_INTERVAL_MINUTES = 30  # How often to check for news
RSS_FEEDS = [
    {"name": "TechCrunch", "url": "https://techcrunch.com/feed/", "tier": 1},
    {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml", "tier": 1},
    {"name": "Wired", "url": "https://www.wired.com/feed/rss", "tier": 1},
    {"name": "Ars Technica", "url": "https://feeds.arstechnica.com/arstechnica/index", "tier": 1},
    {"name": "CNBC Tech", "url": "https://www.cnbc.com/id/19854910/device/rss/rss.html", "tier": 1},
    {"name": "Reuters Tech", "url": "https://www.reutersagency.com/feed/?taxonomy=best-topics&post_type=best&best-topics=tech", "tier": 1},
    {"name": "Engadget", "url": "https://www.engadget.com/rss.xml", "tier": 2},
    {"name": "VentureBeat", "url": "https://venturebeat.com/feed/", "tier": 2},
    {"name": "ZDNet", "url": "https://www.zdnet.com/news/rss.xml", "tier": 2},
]

# Virality Scoring Weights
SCORING_WEIGHTS = {
    "company_weight_max": 25,      # Max points for company importance
    "topic_weight_max": 35,        # Max points for topic type
    "recency_weight_max": 20,      # Max points for recency
    "sentiment_weight_max": 10,    # Max points for sentiment extremity
    "source_weight_max": 10,       # Max points for source credibility
}

# High-priority topics and their scores
TOPIC_SCORES = {
    "regulation": 35,
    "government": 35,
    "antitrust": 35,
    "export control": 35,
    "china ban": 35,
    "earnings": 30,
    "ai breakthrough": 30,
    "artificial intelligence": 28,
    "layoffs": 28,
    "job cuts": 28,
    "restructuring": 25,
    "acquisition": 25,
    "merger": 25,
    "cybersecurity": 25,
    "data breach": 25,
    "product launch": 20,
    "legal": 20,
    "lawsuit": 20,
    "hardware": 18,
    "partnership": 18,
    "stock": 15,
    "ipo": 15,
}

# Mega-cap companies (get highest company weight)
MEGA_CAP_TICKERS = ["AAPL", "MSFT", "NVDA", "GOOGL", "GOOG", "AMZN", "META", "TSLA"]
