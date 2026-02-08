"""
Yahoo Finance Fetcher - Fetches company-specific news from Yahoo Finance RSS.
"""

import feedparser
import requests
from datetime import datetime, timezone
from typing import List, Optional
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import MEGA_CAP_TICKERS
from utils.logger import get_logger

logger = get_logger(__name__)


# Yahoo Finance RSS URL template
YAHOO_RSS_TEMPLATE = "https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US"

# Tickers to monitor (mega-caps + other important S&P 500 tech)
MONITORED_TICKERS = MEGA_CAP_TICKERS + [
    "AMD", "INTC", "AVGO", "CRM", "ADBE", "ORCL", "CSCO", 
    "QCOM", "TXN", "NOW", "INTU", "IBM", "MU", "AMAT"
]


@dataclass
class YahooFinanceArticle:
    """Article format for Yahoo Finance stories."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int
    published_at: Optional[datetime]
    related_ticker: str = ""


class YahooFinanceFetcher:
    """Fetches news from Yahoo Finance RSS feeds."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse RSS date string to datetime."""
        if not date_str:
            return None
        try:
            return parsedate_to_datetime(date_str)
        except Exception:
            return None
    
    def _fetch_ticker(self, ticker: str, limit: int = 5) -> List[YahooFinanceArticle]:
        """Fetch news for a specific ticker."""
        url = YAHOO_RSS_TEMPLATE.format(ticker=ticker)
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            articles = []
            
            for entry in feed.entries[:limit]:
                title = entry.get("title", "")
                link = entry.get("link", "")
                published = self._parse_date(entry.get("published", ""))
                summary = entry.get("summary", entry.get("description", ""))
                
                # Clean HTML from summary
                if summary:
                    import re
                    summary = re.sub(r'<[^>]+>', '', summary)[:500]
                
                article = YahooFinanceArticle(
                    title=title,
                    summary=summary or title,
                    url=link,
                    source_name=f"Yahoo Finance ({ticker})",
                    source_tier=1,  # High quality financial news
                    published_at=published,
                    related_ticker=ticker
                )
                articles.append(article)
            
            return articles
            
        except Exception as e:
            logger.debug(f"Error fetching Yahoo Finance for {ticker}: {e}")
            return []
    
    def fetch_all(self) -> List[YahooFinanceArticle]:
        """Fetch news for all monitored tickers."""
        all_articles = []
        seen_titles = set()
        
        for ticker in MONITORED_TICKERS:
            articles = self._fetch_ticker(ticker, limit=3)
            
            for article in articles:
                # Deduplicate by title
                title_key = article.title.lower()[:50]
                if title_key not in seen_titles:
                    seen_titles.add(title_key)
                    all_articles.append(article)
            
            # Rate limiting
            time.sleep(0.2)
        
        logger.info(f"Yahoo Finance: Fetched {len(all_articles)} articles for {len(MONITORED_TICKERS)} tickers")
        return all_articles


if __name__ == "__main__":
    # Test the fetcher
    fetcher = YahooFinanceFetcher()
    articles = fetcher.fetch_all()
    
    print(f"\n{'='*60}")
    print(f"Fetched {len(articles)} Yahoo Finance articles")
    print(f"{'='*60}\n")
    
    for i, article in enumerate(articles[:15], 1):
        print(f"{i}. [{article.related_ticker}] {article.title[:60]}...")
        print()
