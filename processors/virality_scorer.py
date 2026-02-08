"""
Virality Scorer - Scores articles based on likelihood of going viral.
"""

import re
from datetime import datetime, timezone, timedelta
from typing import List, Dict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import SCORING_WEIGHTS, TOPIC_SCORES, MEGA_CAP_TICKERS
from data.sp500_tech_companies import get_large_cap_tickers
from utils.logger import get_logger

logger = get_logger(__name__)


class ViralityScorer:
    """Scores articles based on virality potential (0-100)."""
    
    def __init__(self):
        self.weights = SCORING_WEIGHTS
        self.topic_scores = TOPIC_SCORES
        self.mega_caps = set(MEGA_CAP_TICKERS)
        self.large_caps = set(get_large_cap_tickers())
        
        # Compile topic patterns
        self.topic_patterns = self._compile_topic_patterns()
    
    def _compile_topic_patterns(self) -> List[tuple]:
        """Compile regex patterns for topic detection."""
        patterns = []
        for topic, score in self.topic_scores.items():
            # Create flexible pattern for each topic
            pattern = re.compile(rf'\b{re.escape(topic)}\b', re.IGNORECASE)
            patterns.append((pattern, topic, score))
        return patterns
    
    def score_article(self, article) -> int:
        """
        Score an article for virality potential (0-100).
        
        Scoring breakdown:
        - Company importance: 0-25 points
        - Topic relevance: 0-35 points  
        - Recency: 0-20 points
        - Sentiment extremity: 0-10 points
        - Source credibility: 0-10 points
        """
        score = 0
        
        # Get article text for analysis
        text = f"{article.title} {article.summary}".lower()
        
        # 1. Company Weight (0-25 points)
        company_score = self._score_company_importance(article)
        score += company_score
        
        # 2. Topic Weight (0-35 points)
        topic_score = self._score_topic(text)
        score += topic_score
        
        # 3. Recency Score (0-20 points)
        recency_score = self._score_recency(article.published_at)
        score += recency_score
        
        # 4. Sentiment Score (0-10 points)
        sentiment_score = self._score_sentiment(article)
        score += sentiment_score
        
        # 5. Source Credibility (0-10 points)
        source_score = self._score_source(article.source_tier)
        score += source_score
        
        # Cap at 100
        final_score = min(100, score)
        
        logger.debug(
            f"Score breakdown for '{article.title[:40]}...': "
            f"company={company_score}, topic={topic_score}, "
            f"recency={recency_score}, sentiment={sentiment_score}, "
            f"source={source_score} => TOTAL={final_score}"
        )
        
        return final_score
    
    def _score_company_importance(self, article) -> int:
        """Score based on company market cap importance."""
        max_points = self.weights["company_weight_max"]
        
        if not hasattr(article, 'matched_companies') or not article.matched_companies:
            return 0
        
        # Check if any mega-cap is mentioned
        for ticker in article.matched_companies:
            if ticker in self.mega_caps:
                return max_points  # Full points for mega-cap
        
        # Check for large-cap
        for ticker in article.matched_companies:
            if ticker in self.large_caps:
                return int(max_points * 0.7)  # 70% for large-cap
        
        # Mid-cap or smaller
        return int(max_points * 0.4)
    
    def _score_topic(self, text: str) -> int:
        """Score based on topic/event type."""
        max_points = self.weights["topic_weight_max"]
        best_score = 0
        
        # Additional high-impact patterns not in config
        breaking_patterns = [
            (r'\b(breaking|just in|exclusive)\b', 30),
            (r'\b(soar|surge|plunge|crash|tank)\b', 25),
            (r'\b(ban|block|restrict)\b', 28),
            (r'\b(ceo|chief executive)\s+(resign|step down|fire|leave)\b', 30),
            (r'\b(billion|trillion)\s+dollar\b', 20),
            (r'\b(fda|sec|ftc|doj)\b', 28),
            (r'\b(chip|semiconductor)\s+(ban|restriction|export)\b', 32),
            (r'\b(data breach|hack|cyber)\b', 25),
            (r'\b(recall|safety issue)\b', 22),
        ]
        
        # Check config topic patterns
        for pattern, topic, score in self.topic_patterns:
            if pattern.search(text):
                best_score = max(best_score, score)
        
        # Check additional patterns
        for pattern, score in breaking_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                best_score = max(best_score, score)
        
        return min(max_points, best_score)
    
    def _score_recency(self, published_at: datetime) -> int:
        """Score based on how recent the article is."""
        max_points = self.weights["recency_weight_max"]
        
        if not published_at:
            return int(max_points * 0.5)  # Unknown = assume moderately recent
        
        now = datetime.now(timezone.utc)
        
        # Ensure timezone-aware
        if published_at.tzinfo is None:
            published_at = published_at.replace(tzinfo=timezone.utc)
        
        age = now - published_at
        
        if age < timedelta(hours=1):
            return max_points  # Breaking news
        elif age < timedelta(hours=3):
            return int(max_points * 0.8)
        elif age < timedelta(hours=6):
            return int(max_points * 0.6)
        elif age < timedelta(hours=12):
            return int(max_points * 0.4)
        elif age < timedelta(hours=24):
            return int(max_points * 0.2)
        else:
            return 0  # Old news
    
    def _score_sentiment(self, article) -> int:
        """Score based on sentiment extremity."""
        max_points = self.weights["sentiment_weight_max"]
        
        # Use Finnhub sentiment if available
        if hasattr(article, 'sentiment') and article.sentiment is not None:
            # Sentiment is -1 to 1, we want extremity
            extremity = abs(article.sentiment)
            return int(max_points * extremity)
        
        # Try to detect sentiment from text
        text = f"{article.title} {article.summary}".lower()
        
        positive_words = ['surge', 'soar', 'jump', 'breakthrough', 'record', 'boom', 'rally']
        negative_words = ['crash', 'plunge', 'fall', 'layoff', 'lawsuit', 'ban', 'fail', 'crisis']
        
        pos_count = sum(1 for word in positive_words if word in text)
        neg_count = sum(1 for word in negative_words if word in text)
        
        if pos_count >= 2 or neg_count >= 2:
            return max_points
        elif pos_count >= 1 or neg_count >= 1:
            return int(max_points * 0.5)
        
        return 0
    
    def _score_source(self, source_tier: int) -> int:
        """Score based on source credibility."""
        max_points = self.weights["source_weight_max"]
        
        if source_tier == 1:
            return max_points
        elif source_tier == 2:
            return int(max_points * 0.6)
        else:
            return int(max_points * 0.3)
    
    def score_articles(self, articles: List) -> List:
        """Score all articles and add virality_score field."""
        for article in articles:
            article.virality_score = self.score_article(article)
        
        # Sort by score descending
        articles.sort(key=lambda a: a.virality_score, reverse=True)
        
        return articles


if __name__ == "__main__":
    # Test the scorer
    from dataclasses import dataclass, field
    from typing import Optional
    
    @dataclass
    class TestArticle:
        title: str
        summary: str
        source_tier: int
        published_at: Optional[datetime] = None
        sentiment: Optional[float] = None
        matched_companies: List[str] = field(default_factory=list)
        virality_score: int = 0
    
    scorer = ViralityScorer()
    
    test_articles = [
        TestArticle(
            title="BREAKING: Nvidia H100 chips banned from China export",
            summary="US government restricts AI chip exports to China, affecting Nvidia's revenue",
            source_tier=1,
            published_at=datetime.now(timezone.utc) - timedelta(minutes=30),
            matched_companies=["NVDA"]
        ),
        TestArticle(
            title="Apple announces iPhone 17",
            summary="New iPhone features incremental updates",
            source_tier=1,
            published_at=datetime.now(timezone.utc) - timedelta(hours=5),
            matched_companies=["AAPL"]
        ),
        TestArticle(
            title="Small tech company updates software",
            summary="Minor update released",
            source_tier=2,
            published_at=datetime.now(timezone.utc) - timedelta(hours=20),
            matched_companies=["CDW"]
        ),
    ]
    
    print("Virality Scorer Test Results:")
    print("=" * 60)
    
    scorer.score_articles(test_articles)
    
    for article in test_articles:
        print(f"Score {article.virality_score}: {article.title}")
