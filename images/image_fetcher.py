"""
Image Fetcher - Downloads and manages images for tweet attachments.
Uses Unsplash API and Wikimedia Commons for copyright-safe images.
"""

import os
import requests
import hashlib
import tempfile
from pathlib import Path
from typing import Optional, Tuple
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from images.company_assets import (
    get_company_logo, 
    get_company_ceo_image, 
    get_topic_image,
    get_fallback_image,
    TOPIC_IMAGES
)
from utils.logger import get_logger

logger = get_logger(__name__)

# Unsplash API (optional - works without API key for direct URLs)
UNSPLASH_API_KEY = os.getenv("UNSPLASH_API_KEY", "")

# Cache directory for downloaded images
CACHE_DIR = Path(__file__).parent.parent / "data" / "image_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


class ImageFetcher:
    """Fetches and caches images for tweet attachments."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "TechNewsBot/1.0"
        })
    
    def _get_cache_path(self, url: str) -> Path:
        """Generate cache file path for a URL."""
        url_hash = hashlib.md5(url.encode()).hexdigest()
        return CACHE_DIR / f"{url_hash}.jpg"
    
    def _download_image(self, url: str) -> Optional[Path]:
        """Download image to cache and return local path."""
        cache_path = self._get_cache_path(url)
        
        # Return cached version if exists
        if cache_path.exists():
            logger.debug(f"Using cached image: {cache_path}")
            return cache_path
        
        try:
            response = self.session.get(url, timeout=15, stream=True)
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get("content-type", "")
            if not any(img_type in content_type for img_type in ["image/", "application/octet-stream"]):
                logger.warning(f"Not an image: {content_type}")
                return None
            
            # Download to cache
            with open(cache_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Downloaded image to: {cache_path}")
            return cache_path
            
        except Exception as e:
            logger.error(f"Failed to download image from {url}: {e}")
            return None
    
    def get_image_for_article(self, article) -> Optional[Path]:
        """
        Get the best image for an article.
        Returns local file path to downloaded image.
        
        Priority:
        1. Company logo (if single company mentioned)
        2. CEO photo (if CEO-related news)
        3. Topic-specific image
        4. Generic fallback
        """
        image_url = None
        
        # Check for company-specific image
        tickers = getattr(article, 'matched_companies', []) or []
        
        if len(tickers) == 1:
            ticker = tickers[0]
            
            # Check if CEO-related news
            title_lower = (article.title or "").lower()
            ceo_keywords = ["ceo", "chief executive", "resign", "step down", "hire", "appoint"]
            
            if any(kw in title_lower for kw in ceo_keywords):
                ceo_image = get_company_ceo_image(ticker)
                if ceo_image:
                    image_url = ceo_image
                    logger.debug(f"Using CEO image for {ticker}")
            
            # Fallback to company logo
            if not image_url:
                logo = get_company_logo(ticker)
                if logo:
                    image_url = logo
                    logger.debug(f"Using company logo for {ticker}")
        
        # Try topic-specific image
        if not image_url:
            text = f"{article.title} {article.summary}".lower()
            for topic in TOPIC_IMAGES.keys():
                if topic in text:
                    image_url = get_topic_image(topic)
                    logger.debug(f"Using topic image for: {topic}")
                    break
        
        # Fallback to generic tech image
        if not image_url:
            # Use hash of title to get consistent but varied fallback
            title_hash = hash(article.title) % 5
            image_url = get_fallback_image(title_hash)
            logger.debug("Using fallback image")
        
        # Download the image
        if image_url:
            return self._download_image(image_url)
        
        return None
    
    def get_image_for_topic(self, topic: str) -> Optional[Path]:
        """Get an image for a specific topic."""
        image_url = get_topic_image(topic)
        if image_url:
            return self._download_image(image_url)
        return None
    
    def clear_cache(self):
        """Clear the image cache directory."""
        for file in CACHE_DIR.glob("*.jpg"):
            try:
                file.unlink()
            except Exception as e:
                logger.error(f"Failed to delete {file}: {e}")
        logger.info("Image cache cleared")


if __name__ == "__main__":
    # Test the image fetcher
    from dataclasses import dataclass, field
    from typing import List
    
    @dataclass
    class TestArticle:
        title: str
        summary: str
        matched_companies: List[str] = field(default_factory=list)
    
    fetcher = ImageFetcher()
    
    test_cases = [
        TestArticle(
            title="Nvidia CEO Jensen Huang announces new AI chip",
            summary="Nvidia unveils next-gen GPU",
            matched_companies=["NVDA"]
        ),
        TestArticle(
            title="Apple stock surges on strong earnings",
            summary="iPhone sales beat expectations",
            matched_companies=["AAPL"]
        ),
        TestArticle(
            title="New cybersecurity threat discovered",
            summary="Hackers target tech companies",
            matched_companies=[]
        ),
    ]
    
    print("Testing Image Fetcher:")
    print("=" * 50)
    
    for article in test_cases:
        print(f"\nArticle: {article.title[:40]}...")
        image_path = fetcher.get_image_for_article(article)
        if image_path:
            print(f"  ✓ Image downloaded: {image_path}")
        else:
            print("  ✗ No image found")
