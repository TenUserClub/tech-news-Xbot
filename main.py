"""
S&P 500 Tech News Twitter Bot - Main Entry Point

This script orchestrates the entire news→tweet pipeline:
1. Fetch news from RSS feeds and Finnhub API
2. Filter for S&P 500 tech companies
3. Deduplicate articles
4. Score for virality potential
5. Generate tweets for high-scoring articles
6. Post to Twitter (respecting rate limits)
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import VIRALITY_THRESHOLD
from fetchers.news_aggregator import NewsAggregator
from processors.company_filter import CompanyFilter
from processors.deduplicator import Deduplicator
from processors.virality_scorer import ViralityScorer
from generators.tweet_generator import TweetGenerator
from twitter.rate_limiter import RateLimiter
from twitter.poster import TwitterPoster
from images.image_fetcher import ImageFetcher
from data.database import add_posted_tweet, mark_article_seen
from utils.logger import get_logger

logger = get_logger('main')


class TechNewsTweetBot:
    """Main bot orchestrator."""
    
    def __init__(self, dry_run: bool = False, verbose: bool = False):
        self.dry_run = dry_run
        self.verbose = verbose
        
        # Initialize all components
        logger.info("Initializing Tech News Tweet Bot...")
        self.news_aggregator = NewsAggregator()
        self.company_filter = CompanyFilter()
        self.deduplicator = Deduplicator()
        self.virality_scorer = ViralityScorer()
        self.tweet_generator = TweetGenerator()
        self.rate_limiter = RateLimiter()
        self.twitter_poster = TwitterPoster()
        self.image_fetcher = ImageFetcher()
        
        logger.info("All components initialized")
    
    def run(self, max_tweets: int = None) -> dict:
        """
        Run the full pipeline.
        
        Args:
            max_tweets: Maximum tweets to post in this run (default: use rate limiter)
            
        Returns:
            Summary dict with stats
        """
        stats = {
            "articles_fetched": 0,
            "articles_filtered": 0,
            "articles_after_dedup": 0,
            "articles_above_threshold": 0,
            "tweets_generated": 0,
            "tweets_posted": 0,
            "errors": []
        }
        
        try:
            # Check rate limits first
            if not self.rate_limiter.can_post() and not self.dry_run:
                logger.warning("Rate limit reached. Cannot post more tweets.")
                return stats
            
            remaining_today = self.rate_limiter.get_remaining_today()
            if max_tweets is None:
                max_tweets = min(5, remaining_today)  # Limit per run
            else:
                max_tweets = min(max_tweets, remaining_today)
            
            logger.info(f"Starting pipeline (max {max_tweets} tweets, dry_run={self.dry_run})")
            
            # Step 1: Fetch news
            logger.info("Step 1: Fetching news...")
            articles = self.news_aggregator.fetch_all()
            stats["articles_fetched"] = len(articles)
            logger.info(f"  → Fetched {len(articles)} articles")
            
            if not articles:
                logger.warning("No articles fetched. Exiting.")
                return stats
            
            # Step 2: Filter for S&P 500 tech companies
            logger.info("Step 2: Filtering for S&P 500 tech companies...")
            articles = self.company_filter.filter_articles(articles)
            stats["articles_filtered"] = len(articles)
            logger.info(f"  → {len(articles)} articles match S&P 500 tech companies")
            
            if not articles:
                logger.warning("No articles match S&P 500 tech companies. Exiting.")
                return stats
            
            # Step 3: Deduplicate
            logger.info("Step 3: Deduplicating articles...")
            articles = self.deduplicator.filter_duplicates(articles)
            stats["articles_after_dedup"] = len(articles)
            logger.info(f"  → {len(articles)} unique articles")
            
            if not articles:
                logger.warning("All articles were duplicates. Exiting.")
                return stats
            
            # Step 4: Score for virality
            logger.info("Step 4: Scoring articles for virality...")
            articles = self.virality_scorer.score_articles(articles)
            
            # Get adjusted threshold (higher if running low on quota)
            threshold = self.rate_limiter.get_adjusted_threshold(VIRALITY_THRESHOLD)
            
            high_scoring = [a for a in articles if a.virality_score >= threshold]
            stats["articles_above_threshold"] = len(high_scoring)
            logger.info(f"  → {len(high_scoring)} articles above threshold ({threshold})")
            
            if self.verbose:
                logger.info("Top articles by virality score:")
                for i, article in enumerate(articles[:10], 1):
                    logger.info(f"  {i}. [{article.virality_score}] {article.title[:60]}...")
            
            if not high_scoring:
                logger.info("No articles above virality threshold. Exiting.")
                return stats
            
            # Step 5 & 6: Generate tweets and post
            logger.info(f"Step 5-6: Generating and posting tweets...")
            
            posted_count = 0
            for article in high_scoring[:max_tweets]:
                try:
                    # Generate tweet
                    tweet_text = self.tweet_generator.generate_tweet(article)
                    
                    if not tweet_text:
                        logger.warning(f"Failed to generate tweet for: {article.title[:40]}...")
                        continue
                    
                    stats["tweets_generated"] += 1
                    
                    # Try to get an image for the tweet
                    image_path = None
                    try:
                        image_path = self.image_fetcher.get_image_for_article(article)
                        if image_path:
                            logger.debug(f"Got image for tweet: {image_path}")
                    except Exception as e:
                        logger.debug(f"Could not fetch image: {e}")
                    
                    # Post tweet (with or without image)
                    # Currently disabled media to test text-only
                    result = self.twitter_poster.post_tweet(tweet_text, dry_run=self.dry_run)
                    
                    if result:
                        stats["tweets_posted"] += 1
                        posted_count += 1
                        
                        # Record in database
                        if not self.dry_run:
                            self.rate_limiter.record_post()
                            add_posted_tweet(
                                tweet_text=tweet_text,
                                source_url=article.url,
                                source_title=article.title,
                                company_tickers=article.matched_companies,
                                virality_score=article.virality_score
                            )
                            mark_article_seen(article.url, article.title, article.source_name)
                        
                        logger.info(f"✓ Posted tweet for: {article.title[:40]}...")
                        
                        if self.verbose:
                            logger.info(f"  Tweet: {tweet_text}")
                    else:
                        logger.warning(f"Failed to post tweet for: {article.title[:40]}...")
                        
                except Exception as e:
                    logger.error(f"Error processing article: {e}")
                    stats["errors"].append(str(e))
            
            # Summary
            logger.info("-" * 60)
            logger.info("Pipeline complete!")
            logger.info(f"  Articles fetched: {stats['articles_fetched']}")
            logger.info(f"  After company filter: {stats['articles_filtered']}")
            logger.info(f"  After dedup: {stats['articles_after_dedup']}")
            logger.info(f"  Above threshold: {stats['articles_above_threshold']}")
            logger.info(f"  Tweets generated: {stats['tweets_generated']}")
            logger.info(f"  Tweets posted: {stats['tweets_posted']}")
            
            # Show rate limit status
            status = self.rate_limiter.get_status()
            logger.info(f"  Rate limit today: {status['today']['used']}/{status['today']['limit']}")
            logger.info(f"  Rate limit month: {status['month']['used']}/{status['month']['limit']}")
            
        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            stats["errors"].append(str(e))
            raise
        
        return stats


def run_cycle(dry_run: bool = False, verbose: bool = False, max_tweets: int = None):
    """
    Run a single bot cycle without CLI argument parsing.
    
    This is used by the web server to trigger the bot.
    """
    bot = TechNewsTweetBot(dry_run=dry_run, verbose=verbose)
    return bot.run(max_tweets=max_tweets)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="S&P 500 Tech News Twitter Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                  # Run once with default settings
  python main.py --dry-run        # Test without posting
  python main.py --max-tweets 3   # Post at most 3 tweets
  python main.py -v               # Verbose output
        """
    )
    
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='Run without actually posting tweets'
    )
    parser.add_argument(
        '--max-tweets', '-m',
        type=int,
        default=None,
        help='Maximum tweets to post in this run'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show detailed output'
    )
    parser.add_argument(
        '--test-post',
        action='store_true',
        help='Post a single test tweet to verify credentials'
    )
    
    args = parser.parse_args()
    
    # Test post mode
    if args.test_post:
        print("Testing Twitter credentials...")
        poster = TwitterPoster()
        if poster.enabled and poster.verify_credentials():
            print("✓ Credentials valid!")
            test_tweet = "🔧 Bot test tweet - please ignore! #test"
            result = poster.post_tweet(test_tweet, dry_run=args.dry_run)
            if result:
                print(f"✓ Test tweet {'would be ' if args.dry_run else ''}posted successfully!")
            else:
                print("✗ Failed to post test tweet")
        else:
            print("✗ Twitter credentials not valid")
        return
    
    # Run the bot
    bot = TechNewsTweetBot(dry_run=args.dry_run, verbose=args.verbose)
    stats = bot.run(max_tweets=args.max_tweets)
    
    if stats["errors"]:
        print(f"\n⚠ Completed with {len(stats['errors'])} errors")
        sys.exit(1)
    else:
        print(f"\n✓ Completed successfully ({stats['tweets_posted']} tweets posted)")


if __name__ == "__main__":
    main()
