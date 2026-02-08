"""
Company Assets - Static mapping of company tickers to logo/image URLs.
Uses only copyright-safe sources (Wikimedia Commons, official press kits).
"""

# Company logo URLs from Wikimedia Commons and official sources
# All images are public domain or Creative Commons licensed
COMPANY_LOGOS = {
    # Mega caps
    "AAPL": {
        "name": "Apple",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/f/fa/Apple_logo_black.svg",
        "ceo": "Tim Cook",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/e/e1/Tim_Cook_%282017%2C_cropped%29.jpg"
    },
    "MSFT": {
        "name": "Microsoft",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/9/96/Microsoft_logo_%282012%29.svg",
        "ceo": "Satya Nadella",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/7/78/Satya_Nadella.jpg"
    },
    "GOOGL": {
        "name": "Google/Alphabet",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg",
        "ceo": "Sundar Pichai",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/d/d6/Sundar_Pichai-cropped.jpg"
    },
    "GOOG": {
        "name": "Google/Alphabet",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg",
        "ceo": "Sundar Pichai",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/d/d6/Sundar_Pichai-cropped.jpg"
    },
    "AMZN": {
        "name": "Amazon",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg",
        "ceo": "Andy Jassy",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/5/5a/Andy_Jassy.jpg"
    },
    "META": {
        "name": "Meta",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg",
        "ceo": "Mark Zuckerberg",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/1/18/Mark_Zuckerberg_F8_2019_Keynote_%2832830578717%29.jpg"
    },
    "NVDA": {
        "name": "Nvidia",
        "logo": "https://upload.wikimedia.org/wikipedia/en/a/a4/Nvidia_logo_2006.svg",
        "ceo": "Jensen Huang",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/4/43/Jensen_Huang_CEO_of_Nvidia_2023.jpg"
    },
    "TSLA": {
        "name": "Tesla",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/e/e8/Tesla_logo.png",
        "ceo": "Elon Musk",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/3/34/Elon_Musk_Royal_Society_%28crop2%29.jpg"
    },
    # Large caps
    "AMD": {
        "name": "AMD",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/7/7c/AMD_Logo.svg",
        "ceo": "Lisa Su",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/6/65/Lisa_Su_2017.jpg"
    },
    "INTC": {
        "name": "Intel",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/7/7d/Intel_logo_%282006-2020%29.svg",
        "ceo": "Pat Gelsinger",
        "ceo_image": None
    },
    "AVGO": {
        "name": "Broadcom",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/8/80/Broadcom_Ltd_Logo.svg",
        "ceo": "Hock Tan",
        "ceo_image": None
    },
    "CRM": {
        "name": "Salesforce",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/f/f9/Salesforce.com_logo.svg",
        "ceo": "Marc Benioff",
        "ceo_image": "https://upload.wikimedia.org/wikipedia/commons/9/9e/Marc_Benioff_at_TechCrunch_Disrupt_San_Francisco_2013.jpg"
    },
    "ADBE": {
        "name": "Adobe",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/8/8d/Adobe_Corporate_Logo.svg",
        "ceo": "Shantanu Narayen",
        "ceo_image": None
    },
    "ORCL": {
        "name": "Oracle",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/5/50/Oracle_logo.svg",
        "ceo": "Safra Catz",
        "ceo_image": None
    },
    "CSCO": {
        "name": "Cisco",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/0/08/Cisco_logo_blue_2016.svg",
        "ceo": "Chuck Robbins",
        "ceo_image": None
    },
    "QCOM": {
        "name": "Qualcomm",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/3/33/Qualcomm-Logo.svg",
        "ceo": "Cristiano Amon",
        "ceo_image": None
    },
}

# Generic tech-related images for fallback (all from Unsplash, CC0)
FALLBACK_IMAGES = [
    "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800",  # Circuit board
    "https://images.unsplash.com/photo-1488590528505-98d2b5aba04b?w=800",  # Laptop code
    "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=800",  # Data matrix
    "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=800",  # Cybersecurity
    "https://images.unsplash.com/photo-1535378620166-273708d44e4c?w=800",  # AI robot
]

# Topic-specific images
TOPIC_IMAGES = {
    "ai": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800",
    "chip": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800",
    "semiconductor": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800",
    "cybersecurity": "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=800",
    "cloud": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=800",
    "stock": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800",
    "earnings": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800",
    "layoff": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?w=800",
}


def get_company_logo(ticker: str) -> str:
    """Get company logo URL for a ticker."""
    if ticker in COMPANY_LOGOS:
        return COMPANY_LOGOS[ticker]["logo"]
    return None


def get_company_ceo_image(ticker: str) -> str:
    """Get CEO image URL for a ticker."""
    if ticker in COMPANY_LOGOS:
        return COMPANY_LOGOS[ticker].get("ceo_image")
    return None


def get_company_name(ticker: str) -> str:
    """Get company name for a ticker."""
    if ticker in COMPANY_LOGOS:
        return COMPANY_LOGOS[ticker]["name"]
    return ticker


def get_topic_image(topic: str) -> str:
    """Get a topic-specific image URL."""
    topic_lower = topic.lower()
    for key, url in TOPIC_IMAGES.items():
        if key in topic_lower:
            return url
    return None


def get_fallback_image(index: int = 0) -> str:
    """Get a generic tech fallback image."""
    return FALLBACK_IMAGES[index % len(FALLBACK_IMAGES)]
