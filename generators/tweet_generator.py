"""
Tweet Generator - Creates engaging, viral tweets from news articles using AI.
Supports OpenAI, Anthropic Claude, and local Ollama.
"""

import re
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import LLM_PROVIDER, OPENAI_API_KEY, ANTHROPIC_API_KEY, GROQ_API_KEY, GEMINI_API_KEY, OLLAMA_MODEL
from utils.logger import get_logger

logger = get_logger(__name__)


# Tweet generation prompt template
TWEET_PROMPT = """You are running a popular tech news Twitter account focused on S&P 500 tech companies. Your tweets are known for being sharp, insightful, and viral.

Generate a single tweet about this news that will get high engagement.

NEWS HEADLINE: {title}

NEWS SUMMARY: {summary}

COMPANY: {companies}

STRICT RULES:
1. Tweet MUST be between 220-260 characters (this is critical!)
2. Start with a strong hook - use 🚨 for truly breaking/major news, or a bold statement
3. Add perspective and analysis, not just facts - tell readers WHY this matters
4. Use 1-2 relevant emojis strategically (not more)
5. Include 2-3 hashtags (#AI #TechNews #Nvidia #Apple #Stocks etc.)
6. Sound like a tech-savvy human, never robotic or templated
7. For negative stories: add context and implications
8. For positive stories: add excitement and market context
9. NEVER use: "just in", "breaking" (unless truly breaking), "Just", "So" to start

EXAMPLES OF PERFECT TWEETS (study the tone and length):

"🚨 Nvidia could take a serious hit. New US export restrictions may block advanced AI chip sales to China. This isn't just political — it's a revenue threat. #NVDA #AI #TechNews"

"Apple quietly buying AI startups again. That usually means something big is coming. Cupertino doesn't acquire unless they're building the next major feature. 📱 #Apple #AI"

"Google's Gemini just triggered another backlash. The AI race is now as much about trust as performance. Reputation matters in enterprise deals. 🤔 #Google #AI #Tech"

"Microsoft fires 10,000 employees amid restructuring. The 'efficiency' era continues. Wall Street might cheer, but innovation takes a hit. #MSFT #Tech #Layoffs"

Now generate ONE tweet for the news above. Output ONLY the tweet text, nothing else:"""


class TweetGenerator:
    """Generates viral tweets from news articles using AI."""
    
    def __init__(self):
        self.provider = LLM_PROVIDER.lower()
        self._validate_config()
    
    def _validate_config(self):
        """Validate that the chosen provider is configured."""
        if self.provider == "gemini" and not GEMINI_API_KEY:
            logger.warning("Gemini API key not set. Tweet generation will fail.")
        elif self.provider == "gemini":
            logger.info("Using Google Gemini (free tier)")
        elif self.provider == "groq" and not GROQ_API_KEY:
            logger.warning("Groq API key not set. Tweet generation will fail.")
        elif self.provider == "groq":
            logger.info("Using Groq (free tier)")
        elif self.provider == "openai" and not OPENAI_API_KEY:
            logger.warning("OpenAI API key not set. Tweet generation will fail.")
        elif self.provider == "anthropic" and not ANTHROPIC_API_KEY:
            logger.warning("Anthropic API key not set. Tweet generation will fail.")
        elif self.provider == "ollama":
            logger.info(f"Using Ollama with model: {OLLAMA_MODEL}")
    
    def generate_tweet(self, article) -> Optional[str]:
        """Generate a tweet for the given article."""
        # Build the prompt
        companies = ", ".join(getattr(article, 'matched_companies', []) or ['Tech'])
        
        prompt = TWEET_PROMPT.format(
            title=article.title,
            summary=article.summary[:500] if article.summary else "No additional details.",
            companies=companies
        )
        
        try:
            if self.provider == "gemini":
                tweet = self._generate_gemini(prompt)
            elif self.provider == "groq":
                tweet = self._generate_groq(prompt)
            elif self.provider == "openai":
                tweet = self._generate_openai(prompt)
            elif self.provider == "anthropic":
                tweet = self._generate_anthropic(prompt)
            elif self.provider == "ollama":
                tweet = self._generate_ollama(prompt)
            else:
                logger.error(f"Unknown LLM provider: {self.provider}")
                return None
            
            if tweet:
                # Clean and validate the tweet
                tweet = self._clean_tweet(tweet)
                
                if len(tweet) > 280:
                    logger.warning(f"Tweet too long ({len(tweet)} chars), truncating")
                    tweet = self._truncate_tweet(tweet)
                
                return tweet
            
        except Exception as e:
            logger.error(f"Error generating tweet: {e}")
            return None
        
        return None
    
    def _generate_gemini(self, prompt: str) -> Optional[str]:
        """Generate using Google Gemini API (free tier)."""
        import requests
        
        # Current Gemini model names (as of 2026)
        models_to_try = [
            "gemini-3-flash",
            "gemini-2.5-flash",
            "gemini-2.5-flash-lite"
        ]
        
        last_error = None
        for model in models_to_try:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                response = requests.post(
                    url,
                    headers={
                        "Content-Type": "application/json",
                        "X-goog-api-key": GEMINI_API_KEY
                    },
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {
                            "temperature": 0.8,
                            "maxOutputTokens": 150
                        }
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
                    logger.info(f"Gemini: Generated tweet using {model}")
                    return text
                elif response.status_code == 404:
                    last_error = f"Model {model} not found"
                    continue
                else:
                    last_error = f"{model}: HTTP {response.status_code} - {response.text[:200]}"
                    logger.warning(f"Gemini API error: {last_error}")
                    continue
                    
            except Exception as e:
                last_error = f"{model}: {str(e)}"
                continue
        
        logger.error(f"All Gemini models failed. Last error: {last_error}")
        logger.error(f"API Key configured: {'Yes' if GEMINI_API_KEY else 'No'}")
        return None
    
    def _generate_groq(self, prompt: str) -> Optional[str]:
        """Generate using Groq API (free tier)."""
        try:
            import requests
            
            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.3-70b-versatile",  # Free, fast model
                    "messages": [
                        {"role": "system", "content": "You are a viral tech news Twitter account. Output only the tweet text."},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 150,
                    "temperature": 0.8
                },
                timeout=30
            )
            response.raise_for_status()
            
            return response.json()["choices"][0]["message"]["content"].strip()
            
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return None
    
    def _generate_openai(self, prompt: str) -> Optional[str]:
        """Generate using OpenAI API."""
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=OPENAI_API_KEY)
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",  # Cost-effective model
                messages=[
                    {"role": "system", "content": "You are a viral tech news Twitter account. Output only the tweet text."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=100,
                temperature=0.8
            )
            
            return response.choices[0].message.content.strip()
            
        except ImportError:
            logger.error("OpenAI package not installed. Run: pip install openai")
            return None
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return None
    
    def _generate_anthropic(self, prompt: str) -> Optional[str]:
        """Generate using Anthropic Claude API."""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            
            response = client.messages.create(
                model="claude-3-haiku-20240307",  # Fast, cost-effective model
                max_tokens=100,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            return response.content[0].text.strip()
            
        except ImportError:
            logger.error("Anthropic package not installed. Run: pip install anthropic")
            return None
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return None
    
    def _generate_ollama(self, prompt: str) -> Optional[str]:
        """Generate using local Ollama."""
        try:
            import requests
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.8,
                        "num_predict": 100
                    }
                },
                timeout=30
            )
            response.raise_for_status()
            
            return response.json().get("response", "").strip()
            
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            return None
    
    def _clean_tweet(self, tweet: str) -> str:
        """Clean up the generated tweet."""
        # Remove quotes if the model wrapped the tweet in them
        tweet = tweet.strip('"\'')
        
        # Remove any "Tweet:" or similar prefixes
        tweet = re.sub(r'^(Tweet|Output|Here\'s?\s*(the\s+)?tweet)[:\s]*', '', tweet, flags=re.IGNORECASE)
        
        # Clean up extra whitespace
        tweet = ' '.join(tweet.split())
        
        return tweet
    
    def _truncate_tweet(self, tweet: str, max_length: int = 280) -> str:
        """Truncate tweet to fit within character limit."""
        if len(tweet) <= max_length:
            return tweet
        
        # Try to preserve hashtags
        hashtags = re.findall(r'#\w+', tweet)
        hashtag_text = ' ' + ' '.join(hashtags[-3:]) if hashtags else ''
        
        # Calculate available space for main text
        available = max_length - len(hashtag_text) - 3  # -3 for "..."
        
        # Find a good break point
        main_text = tweet[:available].rsplit(' ', 1)[0]
        
        return main_text + '...' + hashtag_text


if __name__ == "__main__":
    # Test tweet generation
    from dataclasses import dataclass, field
    from typing import List
    
    @dataclass
    class TestArticle:
        title: str
        summary: str
        matched_companies: List[str] = field(default_factory=list)
    
    generator = TweetGenerator()
    
    test_article = TestArticle(
        title="Nvidia stock surges 15% after record AI chip demand",
        summary="Nvidia reported quarterly earnings that beat estimates, with data center revenue up 200% year over year driven by unprecedented AI chip demand.",
        matched_companies=["NVDA"]
    )
    
    print(f"Provider: {generator.provider}")
    print(f"\nGenerating tweet for: {test_article.title}")
    print("-" * 60)
    
    tweet = generator.generate_tweet(test_article)
    
    if tweet:
        print(f"\nGenerated tweet ({len(tweet)} chars):")
        print(tweet)
    else:
        print("\nFailed to generate tweet. Check API configuration.")
