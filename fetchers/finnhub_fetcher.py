"""
Finnhub API Fetcher for company-specific news.
Uses Finnhub's free tier for news with sentiment analysis.
"""

import requests
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional
from dataclasses import dataclass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import FINNHUB_API_KEY, MEGA_CAP_TICKERS
from utils.logger import get_logger

logger = get_logger(__name__)

# Finnhub API base URL
FINNHUB_BASE_URL = "https://finnhub.io/api/v1"


@dataclass
class FinnhubArticle:
    """Article from Finnhub API."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int
    published_at: Optional[datetime]
    sentiment: Optional[float] = None  # -1 to 1
    related_tickers: List[str] = None
    
    def __post_init__(self):
        if self.related_tickers is None:
            self.related_tickers = []


class FinnhubFetcher:
    """Fetches news from Finnhub API."""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or FINNHUB_API_KEY
        self.enabled = bool(self.api_key)
        
        if not self.enabled:
            logger.warning("Finnhub API key not configured. Finnhub fetcher disabled.")
    
    def fetch_company_news(self, ticker: str, days_back: int = 1) -> List[FinnhubArticle]:
        """Fetch news for a specific company ticker."""
        if not self.enabled:
            return []
        
        articles = []
        
        try:
            # Calculate date range
            end_date = datetime.now().strftime("%Y-%m-%d")
            start_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
            
            url = f"{FINNHUB_BASE_URL}/company-news"
            params = {
                "symbol": ticker,
                "from": start_date,
                "to": end_date,
                "token": self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            news_items = response.json()
            
            for item in news_items[:10]:  # Limit per ticker
                try:
                    published_at = None
                    if item.get("datetime"):
                        published_at = datetime.fromtimestamp(item["datetime"], tz=timezone.utc)
                    
                    article = FinnhubArticle(
                        title=item.get("headline", ""),
                        summary=item.get("summary", ""),
                        url=item.get("url", ""),
                        source_name=item.get("source", "Finnhub"),
                        source_tier=1,  # Finnhub sources are usually high quality
                        published_at=published_at,
                        sentiment=item.get("sentiment"),
                        related_tickers=[ticker]
                    )
                    
                    if article.title and article.url:
                        articles.append(article)
                        
                except Exception as e:
                    logger.error(f"Error parsing Finnhub article: {e}")
                    continue
            
            logger.debug(f"Fetched {len(articles)} articles for {ticker} from Finnhub")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Finnhub news for {ticker}: {e}")
        except Exception as e:
            logger.error(f"Unexpected error fetching Finnhub news: {e}")
        
        return articles
    
    def fetch_market_news(self, category: str = "technology") -> List[FinnhubArticle]:
        """Fetch general market news by category."""
        if not self.enabled:
            return []
        
        articles = []
        
        try:
            url = f"{FINNHUB_BASE_URL}/news"
            params = {
                "category": category,
                "token": self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            news_items = response.json()
            
            for item in news_items[:20]:
                try:
                    published_at = None
                    if item.get("datetime"):
                        published_at = datetime.fromtimestamp(item["datetime"], tz=timezone.utc)
                    
                    article = FinnhubArticle(
                        title=item.get("headline", ""),
                        summary=item.get("summary", ""),
                        url=item.get("url", ""),
                        source_name=item.get("source", "Finnhub"),
                        source_tier=1,
                        published_at=published_at,
                        sentiment=item.get("sentiment"),
                        related_tickers=item.get("related", "").split(",") if item.get("related") else []
                    )
                    
                    if article.title and article.url:
                        articles.append(article)
                        
                except Exception as e:
                    logger.error(f"Error parsing Finnhub market news: {e}")
                    continue
            
            logger.info(f"Fetched {len(articles)} articles from Finnhub market news")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Finnhub market news: {e}")
        except Exception as e:
            logger.error(f"Unexpected error fetching market news: {e}")
        
        return articles
    
    def fetch_mega_cap_news(self) -> List[FinnhubArticle]:
        """Fetch news for all mega-cap tech companies."""
        if not self.enabled:
            return []
        
        all_articles = []
        
        for ticker in MEGA_CAP_TICKERS:
            articles = self.fetch_company_news(ticker)
            all_articles.extend(articles)
        
        logger.info(f"Total articles fetched from Finnhub for mega-caps: {len(all_articles)}")
        return all_articles


if __name__ == "__main__":
    # Test the Finnhub fetcher
    fetcher = FinnhubFetcher()
    
    if fetcher.enabled:
        # Test company news
        print("Testing company news for NVDA...")
        articles = fetcher.fetch_company_news("NVDA")
        print(f"Fetched {len(articles)} articles for NVDA\n")
        
        for article in articles[:5]:
            print(f"- {article.title}")
            print(f"  Source: {article.source_name}")
            print(f"  Sentiment: {article.sentiment}")
            print()
    else:
        print("Finnhub API key not configured. Set FINNHUB_API_KEY in .env file.")
