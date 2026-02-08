"""
News Aggregator - Combines all news fetchers into a unified stream.
"""

from datetime import datetime, timezone, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, field
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from fetchers.rss_fetcher import RSSFetcher, Article
from fetchers.finnhub_fetcher import FinnhubFetcher, FinnhubArticle
from fetchers.reddit_fetcher import RedditFetcher
from fetchers.hackernews_fetcher import HackerNewsFetcher
from fetchers.google_news_fetcher import GoogleNewsFetcher
from fetchers.yahoo_finance_fetcher import YahooFinanceFetcher
from fetchers.sec_fetcher import SECFetcher
from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class UnifiedArticle:
    """Unified article format from all sources."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int  # 1 = top tier, 2 = second tier, 3 = third tier
    published_at: Optional[datetime]
    sentiment: Optional[float] = None
    related_tickers: List[str] = field(default_factory=list)
    matched_companies: List[str] = field(default_factory=list)  # Filled by company filter
    virality_score: int = 0  # Filled by virality scorer
    engagement_score: int = 0  # Reddit/HN score if available


class NewsAggregator:
    """Aggregates news from all sources into a unified stream."""
    
    def __init__(self):
        # Core fetchers (always enabled)
        self.rss_fetcher = RSSFetcher()
        self.finnhub_fetcher = FinnhubFetcher()
        
        # New fetchers
        self.reddit_fetcher = RedditFetcher()
        self.hackernews_fetcher = HackerNewsFetcher()
        self.google_news_fetcher = GoogleNewsFetcher()
        self.yahoo_finance_fetcher = YahooFinanceFetcher()
        self.sec_fetcher = SECFetcher()
    
    def fetch_all(self) -> List[UnifiedArticle]:
        """Fetch and combine news from all sources."""
        all_articles = []
        
        # 1. Fetch from RSS feeds (core tech publications)
        logger.info("Fetching from RSS feeds...")
        try:
            rss_articles = self.rss_fetcher.fetch_all()
            for article in rss_articles:
                unified = UnifiedArticle(
                    title=article.title,
                    summary=article.summary,
                    url=article.url,
                    source_name=article.source_name,
                    source_tier=article.source_tier,
                    published_at=article.published_at,
                    sentiment=None,
                    related_tickers=[]
                )
                all_articles.append(unified)
            logger.info(f"  → RSS: {len(rss_articles)} articles")
        except Exception as e:
            logger.error(f"RSS fetch failed: {e}")
        
        # 2. Fetch from Finnhub (if enabled)
        if self.finnhub_fetcher.enabled:
            logger.info("Fetching from Finnhub API...")
            try:
                market_news = self.finnhub_fetcher.fetch_market_news("technology")
                for article in market_news:
                    unified = UnifiedArticle(
                        title=article.title,
                        summary=article.summary,
                        url=article.url,
                        source_name=article.source_name,
                        source_tier=article.source_tier,
                        published_at=article.published_at,
                        sentiment=article.sentiment,
                        related_tickers=article.related_tickers or []
                    )
                    all_articles.append(unified)
                
                mega_cap_news = self.finnhub_fetcher.fetch_mega_cap_news()
                for article in mega_cap_news:
                    unified = UnifiedArticle(
                        title=article.title,
                        summary=article.summary,
                        url=article.url,
                        source_name=article.source_name,
                        source_tier=article.source_tier,
                        published_at=article.published_at,
                        sentiment=article.sentiment,
                        related_tickers=article.related_tickers or []
                    )
                    all_articles.append(unified)
                logger.info(f"  → Finnhub: {len(market_news) + len(mega_cap_news)} articles")
            except Exception as e:
                logger.error(f"Finnhub fetch failed: {e}")
        
        # 3. Fetch from Reddit
        logger.info("Fetching from Reddit...")
        try:
            reddit_articles = self.reddit_fetcher.fetch_all()
            for article in reddit_articles:
                unified = UnifiedArticle(
                    title=article.title,
                    summary=article.summary,
                    url=article.url,
                    source_name=article.source_name,
                    source_tier=article.source_tier,
                    published_at=article.published_at,
                    engagement_score=article.reddit_score
                )
                all_articles.append(unified)
            logger.info(f"  → Reddit: {len(reddit_articles)} articles")
        except Exception as e:
            logger.error(f"Reddit fetch failed: {e}")
        
        # 4. Fetch from Hacker News
        logger.info("Fetching from Hacker News...")
        try:
            hn_articles = self.hackernews_fetcher.fetch_all()
            for article in hn_articles:
                unified = UnifiedArticle(
                    title=article.title,
                    summary=article.summary,
                    url=article.url,
                    source_name=article.source_name,
                    source_tier=article.source_tier,
                    published_at=article.published_at,
                    engagement_score=article.hn_score
                )
                all_articles.append(unified)
            logger.info(f"  → Hacker News: {len(hn_articles)} articles")
        except Exception as e:
            logger.error(f"Hacker News fetch failed: {e}")
        
        # 5. Fetch from Google News
        logger.info("Fetching from Google News...")
        try:
            google_articles = self.google_news_fetcher.fetch_all()
            for article in google_articles:
                unified = UnifiedArticle(
                    title=article.title,
                    summary=article.summary,
                    url=article.url,
                    source_name=article.source_name,
                    source_tier=article.source_tier,
                    published_at=article.published_at
                )
                all_articles.append(unified)
            logger.info(f"  → Google News: {len(google_articles)} articles")
        except Exception as e:
            logger.error(f"Google News fetch failed: {e}")
        
        # 6. Fetch from Yahoo Finance
        logger.info("Fetching from Yahoo Finance...")
        try:
            yahoo_articles = self.yahoo_finance_fetcher.fetch_all()
            for article in yahoo_articles:
                unified = UnifiedArticle(
                    title=article.title,
                    summary=article.summary,
                    url=article.url,
                    source_name=article.source_name,
                    source_tier=article.source_tier,
                    published_at=article.published_at,
                    related_tickers=[article.related_ticker] if article.related_ticker else []
                )
                all_articles.append(unified)
            logger.info(f"  → Yahoo Finance: {len(yahoo_articles)} articles")
        except Exception as e:
            logger.error(f"Yahoo Finance fetch failed: {e}")
        
        # 7. Fetch from SEC EDGAR
        logger.info("Fetching from SEC EDGAR...")
        try:
            sec_articles = self.sec_fetcher.fetch_all()
            for article in sec_articles:
                unified = UnifiedArticle(
                    title=article.title,
                    summary=article.summary,
                    url=article.url,
                    source_name=article.source_name,
                    source_tier=article.source_tier,
                    published_at=article.published_at
                )
                all_articles.append(unified)
            logger.info(f"  → SEC EDGAR: {len(sec_articles)} articles")
        except Exception as e:
            logger.error(f"SEC EDGAR fetch failed: {e}")
        
        # Remove duplicates by URL and similar titles
        seen_urls = set()
        seen_titles = set()
        unique_articles = []
        
        for article in all_articles:
            url_key = article.url.lower().rstrip('/')
            title_key = article.title.lower()[:50]
            
            if url_key not in seen_urls and title_key not in seen_titles:
                seen_urls.add(url_key)
                seen_titles.add(title_key)
                unique_articles.append(article)
        
        logger.info(f"Total unique articles aggregated: {len(unique_articles)}")
        return unique_articles
    
    def fetch_recent(self, hours: int = 6) -> List[UnifiedArticle]:
        """Fetch only articles from the last N hours."""
        all_articles = self.fetch_all()
        
        cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
        
        recent = []
        for article in all_articles:
            if article.published_at:
                # Ensure timezone-aware comparison
                pub_time = article.published_at
                if pub_time.tzinfo is None:
                    pub_time = pub_time.replace(tzinfo=timezone.utc)
                
                if pub_time >= cutoff_time:
                    recent.append(article)
            else:
                # Include articles without publish date (assume recent)
                recent.append(article)
        
        logger.info(f"Recent articles (last {hours}h): {len(recent)}")
        return recent


if __name__ == "__main__":
    # Test the aggregator
    aggregator = NewsAggregator()
    articles = aggregator.fetch_all()
    
    print(f"\n{'='*60}")
    print(f"Aggregated {len(articles)} unique articles")
    print(f"{'='*60}\n")
    
    for i, article in enumerate(articles[:20], 1):
        print(f"{i}. [{article.source_name}] {article.title[:60]}...")
        if article.related_tickers:
            print(f"   Tickers: {', '.join(article.related_tickers)}")
        if article.engagement_score:
            print(f"   Engagement: {article.engagement_score}")
        print()
