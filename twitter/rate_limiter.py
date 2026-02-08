"""
Rate Limiter - Tracks and enforces Twitter API rate limits.
Ensures we stay within 500 tweets/month limit.
"""

from datetime import date, datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import MAX_TWEETS_PER_DAY, MAX_TWEETS_PER_MONTH
from data.database import get_tweets_count_today, get_tweets_count_month, increment_daily_count
from utils.logger import get_logger

logger = get_logger(__name__)


class RateLimiter:
    """Manages Twitter API rate limiting."""
    
    def __init__(self, max_daily: int = None, max_monthly: int = None):
        self.max_daily = max_daily or MAX_TWEETS_PER_DAY
        self.max_monthly = max_monthly or MAX_TWEETS_PER_MONTH
    
    def get_status(self) -> dict:
        """Get current rate limit status."""
        today_count = get_tweets_count_today()
        month_count = get_tweets_count_month()
        
        return {
            "today": {
                "used": today_count,
                "limit": self.max_daily,
                "remaining": max(0, self.max_daily - today_count)
            },
            "month": {
                "used": month_count,
                "limit": self.max_monthly,
                "remaining": max(0, self.max_monthly - month_count)
            }
        }
    
    def can_post(self) -> bool:
        """Check if we can post another tweet."""
        status = self.get_status()
        
        if status["today"]["remaining"] <= 0:
            logger.warning(f"Daily limit reached: {status['today']['used']}/{self.max_daily}")
            return False
        
        if status["month"]["remaining"] <= 0:
            logger.warning(f"Monthly limit reached: {status['month']['used']}/{self.max_monthly}")
            return False
        
        return True
    
    def record_post(self):
        """Record that a tweet was posted."""
        increment_daily_count()
        logger.debug("Recorded tweet post")
    
    def get_remaining_today(self) -> int:
        """Get remaining tweets allowed today."""
        return self.get_status()["today"]["remaining"]
    
    def get_remaining_month(self) -> int:
        """Get remaining tweets allowed this month."""
        return self.get_status()["month"]["remaining"]
    
    def should_be_conservative(self) -> bool:
        """
        Check if we should be more selective about posting.
        Returns True if we're running low on monthly quota.
        """
        status = self.get_status()
        month_remaining = status["month"]["remaining"]
        
        # Get days remaining in month
        today = date.today()
        if today.month == 12:
            next_month = date(today.year + 1, 1, 1)
        else:
            next_month = date(today.year, today.month + 1, 1)
        
        days_remaining = (next_month - today).days
        
        if days_remaining == 0:
            days_remaining = 1
        
        # Calculate ideal daily budget
        ideal_daily_budget = month_remaining / days_remaining
        
        # Be conservative if we're below ideal pace
        if ideal_daily_budget < self.max_daily * 0.5:
            logger.info(f"Being conservative: {month_remaining} tweets remaining for {days_remaining} days")
            return True
        
        return False
    
    def get_adjusted_threshold(self, base_threshold: int = 70) -> int:
        """
        Get an adjusted virality threshold based on remaining quota.
        Higher threshold = more selective.
        """
        if self.should_be_conservative():
            # Increase threshold when running low
            return min(90, base_threshold + 10)
        return base_threshold


if __name__ == "__main__":
    # Test rate limiter
    limiter = RateLimiter()
    
    print("Rate Limit Status:")
    print("=" * 40)
    
    status = limiter.get_status()
    
    print(f"Today:  {status['today']['used']}/{status['today']['limit']} "
          f"({status['today']['remaining']} remaining)")
    print(f"Month:  {status['month']['used']}/{status['month']['limit']} "
          f"({status['month']['remaining']} remaining)")
    print(f"\nCan post: {limiter.can_post()}")
    print(f"Should be conservative: {limiter.should_be_conservative()}")
    print(f"Adjusted threshold: {limiter.get_adjusted_threshold()}")
