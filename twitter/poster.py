"""
Twitter Poster - Posts tweets to Twitter/X using Tweepy.
Supports text-only and media-attached tweets.
"""

import time
from typing import Optional
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    TWITTER_API_KEY,
    TWITTER_API_SECRET,
    TWITTER_ACCESS_TOKEN,
    TWITTER_ACCESS_TOKEN_SECRET,
    TWITTER_BEARER_TOKEN
)
from utils.logger import get_logger

logger = get_logger(__name__)


class TwitterPoster:
    """Posts tweets to Twitter/X."""
    
    def __init__(self):
        self.enabled = self._validate_credentials()
        self.client = None
        self.api_v1 = None  # For media uploads (requires v1.1 API)
        self.media_enabled = False
        
        if self.enabled:
            self._init_client()
    
    def _validate_credentials(self) -> bool:
        """Check if Twitter credentials are configured."""
        required = [
            TWITTER_API_KEY,
            TWITTER_API_SECRET,
            TWITTER_ACCESS_TOKEN,
            TWITTER_ACCESS_TOKEN_SECRET
        ]
        
        if not all(required):
            logger.warning("Twitter API credentials not fully configured. Posting disabled.")
            return False
        
        return True
    
    def _init_client(self):
        """Initialize the Tweepy client."""
        try:
            import tweepy
            
            # v2 client for posting tweets
            self.client = tweepy.Client(
                bearer_token=TWITTER_BEARER_TOKEN,
                consumer_key=TWITTER_API_KEY,
                consumer_secret=TWITTER_API_SECRET,
                access_token=TWITTER_ACCESS_TOKEN,
                access_token_secret=TWITTER_ACCESS_TOKEN_SECRET,
                wait_on_rate_limit=True
            )
            
            # v1.1 API for media uploads (requires Basic tier or higher)
            try:
                auth = tweepy.OAuth1UserHandler(
                    TWITTER_API_KEY,
                    TWITTER_API_SECRET,
                    TWITTER_ACCESS_TOKEN,
                    TWITTER_ACCESS_TOKEN_SECRET
                )
                self.api_v1 = tweepy.API(auth)
                self.media_enabled = True
                logger.info("Twitter client initialized with media support")
            except Exception as e:
                logger.warning(f"Media upload not available: {e}")
                self.media_enabled = False
            
            logger.info("Twitter client initialized successfully")
            
        except ImportError:
            logger.error("Tweepy package not installed. Run: pip install tweepy")
            self.enabled = False
        except Exception as e:
            logger.error(f"Error initializing Twitter client: {e}")
            self.enabled = False
    
    def post_tweet(self, text: str, dry_run: bool = False) -> Optional[dict]:
        """
        Post a text-only tweet to Twitter.
        
        Args:
            text: The tweet text to post
            dry_run: If True, don't actually post (for testing)
            
        Returns:
            Tweet data dict if successful, None if failed
        """
        if not text:
            logger.error("Cannot post empty tweet")
            return None
        
        if len(text) > 280:
            logger.error(f"Tweet too long: {len(text)} characters")
            return None
        
        if dry_run:
            logger.info(f"[DRY RUN] Would post tweet ({len(text)} chars): {text}")
            return {"id": "dry_run", "text": text}
        
        if not self.enabled:
            logger.error("Twitter posting is disabled. Check credentials.")
            return None
        
        try:
            response = self.client.create_tweet(text=text)
            
            tweet_id = response.data['id']
            logger.info(f"Tweet posted successfully! ID: {tweet_id}")
            
            return {
                "id": tweet_id,
                "text": text
            }
            
        except Exception as e:
            logger.error(f"Error posting tweet: {e}")
            return None
    
    def post_tweet_with_media(
        self, 
        text: str, 
        media_path: Path, 
        dry_run: bool = False
    ) -> Optional[dict]:
        """
        Post a tweet with an attached image.
        
        Args:
            text: The tweet text to post
            media_path: Path to the image file
            dry_run: If True, don't actually post
            
        Returns:
            Tweet data dict if successful, None if failed
            
        Note:
            Media uploads require Twitter API Basic tier ($100/month) or higher.
            Falls back to text-only if media upload is not available.
        """
        if not text:
            logger.error("Cannot post empty tweet")
            return None
        
        if len(text) > 280:
            logger.error(f"Tweet too long: {len(text)} characters")
            return None
        
        if dry_run:
            logger.info(f"[DRY RUN] Would post tweet with media ({len(text)} chars)")
            logger.info(f"[DRY RUN] Media: {media_path}")
            logger.info(f"[DRY RUN] Tweet: {text}")
            return {"id": "dry_run", "text": text, "media": str(media_path)}
        
        if not self.enabled:
            logger.error("Twitter posting is disabled. Check credentials.")
            return None
        
        # Check if media upload is available
        if not self.media_enabled or not self.api_v1:
            logger.warning("Media upload not available (requires Basic tier). Posting text-only.")
            return self.post_tweet(text, dry_run=False)
        
        try:
            # Upload media using v1.1 API
            if not media_path.exists():
                logger.error(f"Media file not found: {media_path}")
                return self.post_tweet(text, dry_run=False)
            
            media = self.api_v1.media_upload(str(media_path))
            media_id = media.media_id
            
            logger.info(f"Media uploaded successfully. ID: {media_id}")
            
            # Post tweet with media using v2 API
            response = self.client.create_tweet(
                text=text,
                media_ids=[media_id]
            )
            
            tweet_id = response.data['id']
            logger.info(f"Tweet with media posted successfully! ID: {tweet_id}")
            
            return {
                "id": tweet_id,
                "text": text,
                "media_id": media_id
            }
            
        except Exception as e:
            error_msg = str(e).lower()
            
            # Check for common media upload errors
            if "not authorized" in error_msg or "forbidden" in error_msg:
                logger.warning("Media upload not authorized. Falling back to text-only.")
                self.media_enabled = False
                return self.post_tweet(text, dry_run=False)
            
            logger.error(f"Error posting tweet with media: {e}")
            # Fall back to text-only
            return self.post_tweet(text, dry_run=False)
    
    def verify_credentials(self) -> bool:
        """Verify that the Twitter credentials are valid."""
        if not self.enabled:
            return False
        
        try:
            # Try to get the authenticated user
            me = self.client.get_me()
            if me.data:
                logger.info(f"Authenticated as @{me.data.username}")
                return True
            return False
        except Exception as e:
            logger.error(f"Credential verification failed: {e}")
            return False
    
    def get_recent_tweets(self, count: int = 10) -> list:
        """Get recent tweets from the authenticated account."""
        if not self.enabled:
            return []
        
        try:
            me = self.client.get_me()
            if not me.data:
                return []
            
            tweets = self.client.get_users_tweets(
                me.data.id,
                max_results=count,
                tweet_fields=['created_at', 'public_metrics']
            )
            
            if tweets.data:
                return [
                    {
                        "id": t.id,
                        "text": t.text,
                        "created_at": t.created_at,
                        "metrics": t.public_metrics
                    }
                    for t in tweets.data
                ]
            
            return []
            
        except Exception as e:
            logger.error(f"Error fetching recent tweets: {e}")
            return []


if __name__ == "__main__":
    # Test Twitter poster
    poster = TwitterPoster()
    
    print("Twitter Poster Test:")
    print("=" * 40)
    print(f"Enabled: {poster.enabled}")
    print(f"Media enabled: {poster.media_enabled}")
    
    if poster.enabled:
        print("\nVerifying credentials...")
        if poster.verify_credentials():
            print("✓ Credentials valid!")
        else:
            print("✗ Credential verification failed")
    else:
        print("\nTwitter credentials not configured.")
        print("Set the following in your .env file:")
        print("  - TWITTER_API_KEY")
        print("  - TWITTER_API_SECRET")
        print("  - TWITTER_ACCESS_TOKEN")
        print("  - TWITTER_ACCESS_TOKEN_SECRET")
    
    # Test dry run
    print("\n" + "-" * 40)
    print("Testing dry run...")
    result = poster.post_tweet("This is a test tweet 🚀 #test", dry_run=True)
    print(f"Dry run result: {result}")
    
    # Test media dry run
    print("\n" + "-" * 40)
    print("Testing media dry run...")
    from pathlib import Path
    test_path = Path("test_image.jpg")
    result = poster.post_tweet_with_media(
        "Test tweet with image 📸 #test",
        test_path,
        dry_run=True
    )
    print(f"Media dry run result: {result}")
