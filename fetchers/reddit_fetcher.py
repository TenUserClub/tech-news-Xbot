"""
Reddit Fetcher - Fetches tech news from relevant subreddits.
Uses Reddit's public JSON API (no OAuth required for read-only public data).
"""

import requests
from datetime import datetime, timezone
from typing import List, Optional
from dataclasses import dataclass, field
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger

logger = get_logger(__name__)


# Subreddits to monitor for tech company news
TECH_SUBREDDITS = [
    "technology",
    "stocks",
    "investing", 
    "apple",
    "nvidia",
    "startups",
    "wallstreetbets",
    "tech",
    "hardware",
    "AMD_Stock",
    "google",
    "microsoft",
]

# Minimum upvote threshold to filter noise
MIN_UPVOTES = 100


@dataclass
class RedditPost:
    """Represents a Reddit post."""
    title: str
    url: str
    selftext: str
    subreddit: str
    score: int
    num_comments: int
    created_utc: datetime
    permalink: str
    is_self: bool


@dataclass
class RedditArticle:
    """Article format for integration with news aggregator."""
    title: str
    summary: str
    url: str
    source_name: str
    source_tier: int
    published_at: Optional[datetime]
    reddit_score: int = 0
    reddit_comments: int = 0


class RedditFetcher:
    """Fetches news from Reddit's public JSON API."""
    
    def __init__(self):
        self.base_url = "https://www.reddit.com"
        self.headers = {
            "User-Agent": "TechNewsBot/1.0 (by /u/technewsbot)"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def _fetch_subreddit(self, subreddit: str, sort: str = "hot", limit: int = 25) -> List[RedditPost]:
        """Fetch posts from a subreddit."""
        url = f"{self.base_url}/r/{subreddit}/{sort}.json"
        params = {"limit": limit}
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            posts = []
            
            for child in data.get("data", {}).get("children", []):
                post_data = child.get("data", {})
                
                # Skip stickied posts (usually mod announcements)
                if post_data.get("stickied"):
                    continue
                
                # Skip posts below upvote threshold
                score = post_data.get("score", 0)
                if score < MIN_UPVOTES:
                    continue
                
                created_utc = datetime.fromtimestamp(
                    post_data.get("created_utc", 0),
                    tz=timezone.utc
                )
                
                # Get the actual URL (for link posts) or Reddit permalink
                post_url = post_data.get("url", "")
                is_self = post_data.get("is_self", False)
                
                if is_self:
                    # Self post - use Reddit permalink
                    post_url = f"{self.base_url}{post_data.get('permalink', '')}"
                
                post = RedditPost(
                    title=post_data.get("title", ""),
                    url=post_url,
                    selftext=post_data.get("selftext", "")[:500],  # Limit length
                    subreddit=subreddit,
                    score=score,
                    num_comments=post_data.get("num_comments", 0),
                    created_utc=created_utc,
                    permalink=f"{self.base_url}{post_data.get('permalink', '')}",
                    is_self=is_self
                )
                posts.append(post)
            
            logger.debug(f"Fetched {len(posts)} posts from r/{subreddit}")
            return posts
            
        except requests.RequestException as e:
            logger.error(f"Error fetching r/{subreddit}: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching r/{subreddit}: {e}")
            return []
    
    def fetch_all(self) -> List[RedditArticle]:
        """Fetch from all configured subreddits."""
        all_articles = []
        
        for subreddit in TECH_SUBREDDITS:
            posts = self._fetch_subreddit(subreddit, sort="hot", limit=15)
            
            for post in posts:
                # Determine source tier based on subreddit
                # High-quality discussion subreddits get higher tier
                if subreddit in ["technology", "stocks", "investing"]:
                    tier = 2
                else:
                    tier = 3
                
                # Build summary from selftext or just use title
                summary = post.selftext if post.selftext else post.title
                
                article = RedditArticle(
                    title=post.title,
                    summary=summary,
                    url=post.url,
                    source_name=f"Reddit r/{post.subreddit}",
                    source_tier=tier,
                    published_at=post.created_utc,
                    reddit_score=post.score,
                    reddit_comments=post.num_comments
                )
                all_articles.append(article)
            
            # Rate limiting - be nice to Reddit
            time.sleep(0.5)
        
        # Sort by score (engagement indicator)
        all_articles.sort(key=lambda x: x.reddit_score, reverse=True)
        
        logger.info(f"Reddit: Fetched {len(all_articles)} articles from {len(TECH_SUBREDDITS)} subreddits")
        return all_articles


if __name__ == "__main__":
    # Test the fetcher
    fetcher = RedditFetcher()
    articles = fetcher.fetch_all()
    
    print(f"\n{'='*60}")
    print(f"Fetched {len(articles)} Reddit articles")
    print(f"{'='*60}\n")
    
    for i, article in enumerate(articles[:15], 1):
        print(f"{i}. [{article.source_name}] (↑{article.reddit_score})")
        print(f"   {article.title[:70]}...")
        print()
