"""
Company Filter - Filters articles to only those mentioning S&P 500 tech companies.
"""

import re
from typing import List, Set, Tuple
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.sp500_tech_companies import get_all_search_terms, get_company_by_ticker
from utils.logger import get_logger

logger = get_logger(__name__)


class CompanyFilter:
    """Filters articles to only those mentioning S&P 500 tech companies."""
    
    def __init__(self):
        # Get all search terms (lowercase -> ticker mapping)
        self.search_terms = get_all_search_terms()
        
        # Compile regex patterns for more accurate matching
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for company matching."""
        self.patterns = {}
        
        for term, ticker in self.search_terms.items():
            # Create word-boundary pattern for each term
            # Escape special regex characters
            escaped_term = re.escape(term)
            # Use word boundaries for most terms
            pattern = rf'\b{escaped_term}\b'
            self.patterns[term] = (re.compile(pattern, re.IGNORECASE), ticker)
    
    def find_companies(self, text: str) -> List[str]:
        """
        Find all mentioned S&P 500 tech companies in text.
        Returns list of unique ticker symbols.
        """
        if not text:
            return []
        
        found_tickers: Set[str] = set()
        text_lower = text.lower()
        
        # Quick check - only search if any term might be present
        for term, (pattern, ticker) in self.patterns.items():
            if term in text_lower:
                if pattern.search(text):
                    found_tickers.add(ticker)
        
        return list(found_tickers)
    
    def filter_articles(self, articles: List) -> List:
        """
        Filter articles to only those mentioning S&P 500 tech companies.
        Also adds matched_companies field to each article.
        """
        filtered = []
        
        for article in articles:
            # Combine title and summary for searching
            search_text = f"{article.title} {article.summary}"
            
            # Also check related_tickers if present
            if hasattr(article, 'related_tickers') and article.related_tickers:
                for ticker in article.related_tickers:
                    if get_company_by_ticker(ticker):
                        search_text += f" {ticker}"
            
            # Find mentioned companies
            companies = self.find_companies(search_text)
            
            if companies:
                article.matched_companies = companies
                filtered.append(article)
                logger.debug(f"Article matches companies {companies}: {article.title[:50]}...")
        
        logger.info(f"Filtered {len(articles)} articles to {len(filtered)} with S&P 500 tech companies")
        return filtered
    
    def get_company_count(self, articles: List) -> dict:
        """Get count of articles per company."""
        counts = {}
        for article in articles:
            if hasattr(article, 'matched_companies'):
                for ticker in article.matched_companies:
                    counts[ticker] = counts.get(ticker, 0) + 1
        return counts


if __name__ == "__main__":
    # Test the company filter
    filter = CompanyFilter()
    
    # Test cases
    test_texts = [
        "Apple announces new iPhone 16 with AI features",
        "Nvidia's H100 chips see massive demand from AI companies",
        "Microsoft and OpenAI partnership deepens",
        "Random news about weather",
        "Tesla Cybertruck production ramps up, says Elon Musk",
        "Google faces antitrust lawsuit from DOJ",
        "Amazon AWS announces new cloud services",
        "AMD Ryzen processors challenge Intel Core",
    ]
    
    print("Company Filter Test Results:")
    print("=" * 60)
    
    for text in test_texts:
        companies = filter.find_companies(text)
        if companies:
            print(f"✓ Found {companies}: {text[:50]}...")
        else:
            print(f"✗ No match: {text[:50]}...")
