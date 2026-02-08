"""
Scheduler - Runs the bot autonomously on a schedule.
"""

import schedule
import time
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from main import TechNewsTweetBot
from utils.logger import get_logger

logger = get_logger('scheduler')


def run_bot_job():
    """Job that runs the bot."""
    logger.info("=" * 60)
    logger.info(f"Scheduled run starting at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        bot = TechNewsTweetBot(dry_run=False, verbose=False)
        stats = bot.run(max_tweets=3)  # Conservative per-run limit
        
        logger.info(f"Run complete: {stats['tweets_posted']} tweets posted")
        
    except Exception as e:
        logger.error(f"Scheduled run failed: {e}")


def is_market_hours() -> bool:
    """
    Check if we're in US market hours (9am-6pm EST).
    More frequent checks during market hours.
    """
    now = datetime.now()
    hour = now.hour
    
    # Rough EST adjustment for different timezones
    # You may want to use pytz for accurate timezone handling
    
    # Assuming system is in a timezone where 9:30-16:00 is roughly market hours
    return 9 <= hour <= 18


def main():
    """Run the scheduler."""
    logger.info("Starting S&P 500 Tech News Bot Scheduler")
    logger.info("=" * 60)
    
    # Schedule jobs
    # Run every 30 minutes during active hours
    schedule.every(30).minutes.do(run_bot_job)
    
    logger.info("Scheduled: Every 30 minutes")
    
    # Run immediately on start
    logger.info("Running initial job...")
    run_bot_job()
    
    logger.info("\nScheduler running. Press Ctrl+C to stop.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        logger.info("\nScheduler stopped by user.")
        print("\nScheduler stopped.")


if __name__ == "__main__":
    main()
