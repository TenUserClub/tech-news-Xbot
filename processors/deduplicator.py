"""
Deduplicator - Prevents posting duplicate or very similar content.
"""

import re
from typing import List, Set
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.database import is_article_seen, mark_article_seen
from utils.logger import get_logger

logger = get_logger(__name__)


class Deduplicator:
    """Prevents duplicate content from being posted."""
    
    def __init__(self):
        self.session_seen_urls: Set[str] = set()
        self.session_seen_titles: Set[str] = set()
    
    def _normalize_title(self, title: str) -> str:
        """Normalize title for comparison."""
        if not title:
            return ""
        # Lowercase, remove punctuation, extra spaces
        normalized = title.lower()
        normalized = re.sub(r'[^\w\s]', '', normalized)
        normalized = ' '.join(normalized.split())
        return normalized
    
    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        """Calculate Jaccard similarity between two texts."""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def is_duplicate(self, article) -> bool:
        """
        Check if article is a duplicate.
        Returns True if duplicate, False if unique.
        """
        url = article.url
        title = article.title
        
        # Check URL in database
        if is_article_seen(url):
            logger.debug(f"Duplicate (DB URL): {title[:50]}...")
            return True
        
        # Check URL in session
        if url in self.session_seen_urls:
            logger.debug(f"Duplicate (session URL): {title[:50]}...")
            return True
        
        # Check title similarity against session
        normalized_title = self._normalize_title(title)
        
        for seen_title in self.session_seen_titles:
            similarity = self._jaccard_similarity(normalized_title, seen_title)
            if similarity > 0.7:  # 70% similarity threshold
                logger.debug(f"Duplicate (similar title, {similarity:.2f}): {title[:50]}...")
                return True
        
        return False
    
    def mark_seen(self, article):
        """Mark an article as seen."""
        url = article.url
        title = article.title
        source_name = getattr(article, 'source_name', 'Unknown')
        
        # Add to database
        mark_article_seen(url, title, source_name)
        
        # Add to session
        self.session_seen_urls.add(url)
        self.session_seen_titles.add(self._normalize_title(title))
    
    def filter_duplicates(self, articles: List) -> List:
        """
        Filter out duplicate articles.
        Returns list of unique articles.
        """
        unique = []
        
        for article in articles:
            if not self.is_duplicate(article):
                unique.append(article)
                # Mark as seen in session (not DB yet - that happens after posting)
                self.session_seen_urls.add(article.url)
                self.session_seen_titles.add(self._normalize_title(article.title))
        
        filtered_count = len(articles) - len(unique)
        if filtered_count > 0:
            logger.info(f"Filtered out {filtered_count} duplicate articles")
        
        logger.info(f"Unique articles after deduplication: {len(unique)}")
        return unique
    
    def clear_session(self):
        """Clear session-level tracking (useful between runs)."""
        self.session_seen_urls.clear()
        self.session_seen_titles.clear()


if __name__ == "__main__":
    # Test deduplication
    from dataclasses import dataclass
    
    @dataclass
    class TestArticle:
        title: str
        url: str
        source_name: str = "Test"
    
    dedup = Deduplicator()
    
    test_articles = [
        TestArticle("Apple announces new iPhone 16", "https://example.com/1"),
        TestArticle("Apple announces new iPhone 16 Pro", "https://example.com/2"),  # Similar
        TestArticle("Apple Announces New iPhone 16!", "https://example.com/3"),  # Very similar
        TestArticle("Microsoft launches Windows 12", "https://example.com/4"),  # Different
        TestArticle("Microsoft launches Windows 12", "https://example.com/4"),  # Exact duplicate
    ]
    
    print("Deduplication Test Results:")
    print("=" * 60)
    
    unique = dedup.filter_duplicates(test_articles)
    
    print(f"\nOriginal: {len(test_articles)} articles")
    print(f"After dedup: {len(unique)} articles")
    print("\nUnique articles:")
    for article in unique:
        print(f"  - {article.title}")
