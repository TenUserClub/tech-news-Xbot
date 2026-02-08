"""
SEC Fetcher - Fetches SEC press releases and 8-K filings from EDGAR.
Focuses on material events from S&P 500 tech companies.
"""

import requests
from datetime import datetime, timezone, timedelta
from typing import List, Optional
from dataclasses import dataclass
import feedparser
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import MEGA_CAP_TICKERS
from utils.logger import get_logger

logger = get_logger(__name__)


# SEC EDGAR RSS feeds
SEC_PRESS_RELEASES = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=8-K&company=&dateb=&owner=include&count=40&output=atom"

# CIK numbers for major tech companies (needed for company-specific queries)
TECH_CIKS = {
    "AAPL": "0000320193",
    "MSFT": "0000789019",
    "GOOGL": "0001652044",
    "AMZN": "0001018724",
    "META": "0001326801",
    "NVDA": "0001045810",
    "TSLA": "0001318605",
    "AMD": "0000002488",
    "INTC": "0000050863",
    "CRM": "0001108524",
    "ADBE": "0000796343",
    "ORCL": "0001341439",
    "CSCO": "0000858877",
    "AVGO": "0001730168",
}


@dataclass
class SECArticle:
    """Article format for SEC filings."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int
    published_at: Optional[datetime]
    filing_type: str = ""
    company_cik: str = ""


class SECFetcher:
    """Fetches SEC press releases and 8-K filings."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "TechNewsBot research@example.com",
            "Accept": "application/atom+xml"
        })
    
    def _fetch_company_filings(self, ticker: str, cik: str, limit: int = 5) -> List[SECArticle]:
        """Fetch recent filings for a specific company."""
        # SEC EDGAR company filings feed
        url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=8-K&dateb=&owner=include&count={limit}&output=atom"
        
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            articles = []
            
            for entry in feed.entries[:limit]:
                title = entry.get("title", "")
                link = entry.get("link", "")
                
                # Parse date
                published = None
                if entry.get("updated"):
                    try:
                        published = datetime.fromisoformat(
                            entry.get("updated").replace("Z", "+00:00")
                        )
                    except:
                        pass
                
                summary = entry.get("summary", "")
                
                # Extract filing type from title
                filing_type = "8-K"
                if "10-K" in title:
                    filing_type = "10-K"
                elif "10-Q" in title:
                    filing_type = "10-Q"
                
                article = SECArticle(
                    title=f"{ticker}: {title}",
                    summary=summary or title,
                    url=link,
                    source_name=f"SEC EDGAR ({ticker})",
                    source_tier=1,  # Official regulatory filings
                    published_at=published,
                    filing_type=filing_type,
                    company_cik=cik
                )
                articles.append(article)
            
            return articles
            
        except Exception as e:
            logger.debug(f"Error fetching SEC filings for {ticker}: {e}")
            return []
    
    def fetch_all(self) -> List[SECArticle]:
        """Fetch recent 8-K filings from monitored tech companies."""
        all_articles = []
        
        for ticker, cik in TECH_CIKS.items():
            articles = self._fetch_company_filings(ticker, cik, limit=3)
            all_articles.extend(articles)
            
            # Rate limiting - SEC is strict about this
            time.sleep(0.5)
        
        # Filter for recent filings only (last 7 days)
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        recent_articles = []
        
        for article in all_articles:
            if article.published_at:
                if article.published_at.tzinfo is None:
                    article.published_at = article.published_at.replace(tzinfo=timezone.utc)
                if article.published_at >= cutoff:
                    recent_articles.append(article)
            else:
                # Include if no date (assume recent)
                recent_articles.append(article)
        
        logger.info(f"SEC EDGAR: Fetched {len(recent_articles)} recent filings from {len(TECH_CIKS)} companies")
        return recent_articles


if __name__ == "__main__":
    # Test the fetcher
    fetcher = SECFetcher()
    articles = fetcher.fetch_all()
    
    print(f"\n{'='*60}")
    print(f"Fetched {len(articles)} SEC filings")
    print(f"{'='*60}\n")
    
    for i, article in enumerate(articles[:10], 1):
        print(f"{i}. [{article.filing_type}] {article.title[:60]}...")
        if article.published_at:
            print(f"   Filed: {article.published_at.strftime('%Y-%m-%d')}")
        print()
