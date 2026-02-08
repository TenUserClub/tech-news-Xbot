"""
RSS Feed Fetcher for tech news.
Fetches and parses news from multiple RSS feeds.
"""

import feedparser
from datetime import datetime, timezone
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import RSS_FEEDS
from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class Article:
    """Standardized article format."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int  # 1 = top tier, 2 = second tier
    published_at: Optional[datetime]
    
    def to_dict(self) -> Dict:
        return asdict(self)


class RSSFetcher:
    """Fetches news articles from RSS feeds."""
    
    def __init__(self, feeds: List[Dict] = None):
        self.feeds = feeds or RSS_FEEDS
    
    def fetch_feed(self, feed_info: Dict) -> List[Article]:
        """Fetch articles from a single RSS feed."""
        articles = []
        feed_name = feed_info["name"]
        feed_url = feed_info["url"]
        feed_tier = feed_info.get("tier", 2)
        
        try:
            logger.debug(f"Fetching RSS feed: {feed_name}")
            feed = feedparser.parse(feed_url)
            
            if feed.bozo and feed.bozo_exception:
                logger.warning(f"Feed parsing issue for {feed_name}: {feed.bozo_exception}")
            
            for entry in feed.entries[:20]:  # Limit to 20 most recent per feed
                try:
                    # Parse published date
                    published_at = None
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        published_at = datetime(*entry.updated_parsed[:6], tzinfo=timezone.utc)
                    
                    # Get summary/description
                    summary = ""
                    if hasattr(entry, 'summary'):
                        summary = entry.summary
                    elif hasattr(entry, 'description'):
                        summary = entry.description
                    
                    # Clean HTML from summary
                    summary = self._clean_html(summary)
                    
                    # Truncate summary if too long
                    if len(summary) > 500:
                        summary = summary[:500] + "..."
                    
                    article = Article(
                        title=entry.get('title', '').strip(),
                        summary=summary.strip(),
                        url=entry.get('link', ''),
                        source_name=feed_name,
                        source_tier=feed_tier,
                        published_at=published_at
                    )
                    
                    if article.title and article.url:
                        articles.append(article)
                        
                except Exception as e:
                    logger.error(f"Error parsing entry from {feed_name}: {e}")
                    continue
            
            logger.info(f"Fetched {len(articles)} articles from {feed_name}")
            
        except Exception as e:
            logger.error(f"Error fetching feed {feed_name}: {e}")
        
        return articles
    
    def fetch_all(self) -> List[Article]:
        """Fetch articles from all configured RSS feeds."""
        all_articles = []
        
        for feed_info in self.feeds:
            articles = self.fetch_feed(feed_info)
            all_articles.extend(articles)
            # Small delay between feeds to be respectful
            time.sleep(0.5)
        
        logger.info(f"Total articles fetched from RSS: {len(all_articles)}")
        return all_articles
    
    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text."""
        if not text:
            return ""
        
        # Simple HTML tag removal
        import re
        clean = re.compile('<.*?>')
        text = re.sub(clean, '', text)
        
        # Decode common HTML entities
        text = text.replace('&amp;', '&')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        text = text.replace('&quot;', '"')
        text = text.replace('&#39;', "'")
        text = text.replace('&nbsp;', ' ')
        
        # Clean up whitespace
        text = ' '.join(text.split())
        
        return text


if __name__ == "__main__":
    # Test the RSS fetcher
    fetcher = RSSFetcher()
    articles = fetcher.fetch_all()
    
    print(f"\n{'='*60}")
    print(f"Fetched {len(articles)} total articles")
    print(f"{'='*60}\n")
    
    for i, article in enumerate(articles[:10], 1):
        print(f"{i}. [{article.source_name}] {article.title}")
        print(f"   URL: {article.url}")
        print(f"   Published: {article.published_at}")
        print()
