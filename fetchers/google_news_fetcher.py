"""
Google News Fetcher - Fetches tech news from Google News RSS feeds.
Uses targeted queries for S&P 500 tech companies.
"""

import feedparser
import requests
from datetime import datetime, timezone
from typing import List, Optional
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
import time
import urllib.parse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger

logger = get_logger(__name__)


# Google News RSS base URL
GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"

# Priority search queries for tech companies
SEARCH_QUERIES = [
    # Mega caps - most important
    "Nvidia AI chips",
    "Apple iPhone",
    "Microsoft AI",
    "Google Alphabet",
    "Meta Facebook",
    "Amazon AWS",
    "Tesla stock",
    # Specific high-interest topics
    "AI semiconductor",
    "tech layoffs",
    "tech regulation",
    "antitrust tech",
    "chip export China",
    # Additional major tech
    "AMD chips",
    "Intel semiconductor",
    "Broadcom acquisition",
    "Salesforce earnings",
    "Adobe AI",
    "Oracle cloud",
]


@dataclass
class GoogleNewsArticle:
    """Article format for Google News stories."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int
    published_at: Optional[datetime]


class GoogleNewsFetcher:
    """Fetches news from Google News RSS feeds."""
    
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
    
    def _fetch_query(self, query: str, limit: int = 10) -> List[GoogleNewsArticle]:
        """Fetch news for a specific search query."""
        encoded_query = urllib.parse.quote(query)
        url = f"{GOOGLE_NEWS_RSS}?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            articles = []
            
            for entry in feed.entries[:limit]:
                # Extract actual source from title (Google News format: "Title - Source")
                title = entry.get("title", "")
                source = "Google News"
                
                if " - " in title:
                    parts = title.rsplit(" - ", 1)
                    if len(parts) == 2:
                        title = parts[0]
                        source = parts[1]
                
                # Get the actual article URL (not Google redirect)
                link = entry.get("link", "")
                
                published = self._parse_date(entry.get("published", ""))
                
                # Get summary/description
                summary = entry.get("summary", entry.get("description", ""))
                # Clean HTML from summary
                if summary:
                    import re
                    summary = re.sub(r'<[^>]+>', '', summary)[:500]
                
                article = GoogleNewsArticle(
                    title=title,
                    summary=summary or title,
                    url=link,
                    source_name=f"Google News ({source})",
                    source_tier=2,
                    published_at=published
                )
                articles.append(article)
            
            return articles
            
        except Exception as e:
            logger.error(f"Error fetching Google News for '{query}': {e}")
            return []
    
    def fetch_all(self) -> List[GoogleNewsArticle]:
        """Fetch news from all configured search queries."""
        all_articles = []
        seen_titles = set()
        
        for query in SEARCH_QUERIES:
            articles = self._fetch_query(query, limit=5)
            
            for article in articles:
                # Deduplicate by title similarity
                title_key = article.title.lower()[:50]
                if title_key not in seen_titles:
                    seen_titles.add(title_key)
                    all_articles.append(article)
            
            # Rate limiting
            time.sleep(0.3)
        
        logger.info(f"Google News: Fetched {len(all_articles)} articles from {len(SEARCH_QUERIES)} queries")
        return all_articles


if __name__ == "__main__":
    # Test the fetcher
    fetcher = GoogleNewsFetcher()
    articles = fetcher.fetch_all()
    
    print(f"\n{'='*60}")
    print(f"Fetched {len(articles)} Google News articles")
    print(f"{'='*60}\n")
    
    for i, article in enumerate(articles[:15], 1):
        print(f"{i}. [{article.source_name}]")
        print(f"   {article.title[:70]}...")
        print()
