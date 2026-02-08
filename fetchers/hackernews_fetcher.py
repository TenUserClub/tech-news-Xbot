"""
Hacker News Fetcher - Fetches top tech stories from Hacker News.
Uses the official HN Firebase API.
"""

import requests
from datetime import datetime, timezone
from typing import List, Optional
from dataclasses import dataclass
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger

logger = get_logger(__name__)


# HN API endpoints
HN_API_BASE = "https://hacker-news.firebaseio.com/v0"
HN_TOP_STORIES = f"{HN_API_BASE}/topstories.json"
HN_BEST_STORIES = f"{HN_API_BASE}/beststories.json"
HN_ITEM = f"{HN_API_BASE}/item"

# Minimum score threshold
MIN_SCORE = 50


@dataclass
class HNArticle:
    """Article format for Hacker News stories."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int
    published_at: Optional[datetime]
    hn_score: int = 0
    hn_comments: int = 0


class HackerNewsFetcher:
    """Fetches top stories from Hacker News."""
    
    def __init__(self):
        self.session = requests.Session()
    
    def _fetch_item(self, item_id: int) -> Optional[dict]:
        """Fetch a single HN item by ID."""
        try:
            response = self.session.get(
                f"{HN_ITEM}/{item_id}.json",
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.debug(f"Error fetching HN item {item_id}: {e}")
            return None
    
    def _fetch_story_ids(self, endpoint: str, limit: int = 50) -> List[int]:
        """Fetch story IDs from an endpoint."""
        try:
            response = self.session.get(endpoint, timeout=10)
            response.raise_for_status()
            story_ids = response.json()
            return story_ids[:limit]
        except Exception as e:
            logger.error(f"Error fetching HN story IDs: {e}")
            return []
    
    def fetch_all(self) -> List[HNArticle]:
        """Fetch top and best stories from Hacker News."""
        articles = []
        
        # Get story IDs from both top and best
        top_ids = self._fetch_story_ids(HN_TOP_STORIES, limit=30)
        best_ids = self._fetch_story_ids(HN_BEST_STORIES, limit=20)
        
        # Combine and deduplicate
        all_ids = list(dict.fromkeys(top_ids + best_ids))[:40]
        
        logger.info(f"Fetching {len(all_ids)} Hacker News stories...")
        
        # Fetch items in parallel for speed
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_id = {
                executor.submit(self._fetch_item, item_id): item_id 
                for item_id in all_ids
            }
            
            for future in as_completed(future_to_id):
                item = future.result()
                
                if not item:
                    continue
                
                # Skip non-story items
                if item.get("type") != "story":
                    continue
                
                # Skip low-score items
                score = item.get("score", 0)
                if score < MIN_SCORE:
                    continue
                
                # Skip items without URLs (Ask HN, Show HN without links)
                url = item.get("url", "")
                if not url:
                    # Use HN discussion page as URL for text posts
                    url = f"https://news.ycombinator.com/item?id={item.get('id')}"
                
                created_at = datetime.fromtimestamp(
                    item.get("time", 0),
                    tz=timezone.utc
                )
                
                article = HNArticle(
                    title=item.get("title", ""),
                    summary=item.get("title", ""),  # HN doesn't have summaries
                    url=url,
                    source_name="Hacker News",
                    source_tier=2,  # High quality tech discussion
                    published_at=created_at,
                    hn_score=score,
                    hn_comments=item.get("descendants", 0)
                )
                articles.append(article)
        
        # Sort by score
        articles.sort(key=lambda x: x.hn_score, reverse=True)
        
        logger.info(f"Hacker News: Fetched {len(articles)} articles")
        return articles


if __name__ == "__main__":
    # Test the fetcher
    fetcher = HackerNewsFetcher()
    articles = fetcher.fetch_all()
    
    print(f"\n{'='*60}")
    print(f"Fetched {len(articles)} Hacker News articles")
    print(f"{'='*60}\n")
    
    for i, article in enumerate(articles[:15], 1):
        print(f"{i}. [HN ↑{article.hn_score}] {article.title[:60]}...")
        print(f"   {article.url[:50]}...")
        print()
