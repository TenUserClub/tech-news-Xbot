"""
S&P 500 Technology Companies Database.

This module contains a comprehensive list of S&P 500 companies in the technology sector,
including Information Technology, tech-focused Communication Services, and tech-focused
Consumer Discretionary companies.
"""

# Each company has: ticker, name, aliases (alternative names/keywords)
SP500_TECH_COMPANIES = [
    # ============================================
    # MEGA-CAP TECH (Highest virality priority)
    # ============================================
    {
        "ticker": "AAPL",
        "name": "Apple",
        "aliases": ["Apple Inc", "iPhone", "iPad", "MacBook", "iOS", "Tim Cook", "Apple Watch", "Vision Pro"],
        "sector": "Information Technology",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "MSFT",
        "name": "Microsoft",
        "aliases": ["Microsoft Corp", "Windows", "Azure", "Xbox", "Satya Nadella", "Office 365", "Copilot", "LinkedIn"],
        "sector": "Information Technology",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "NVDA",
        "name": "Nvidia",
        "aliases": ["NVIDIA", "Nvidia Corp", "GeForce", "Jensen Huang", "CUDA", "H100", "A100", "Blackwell"],
        "sector": "Information Technology",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "GOOGL",
        "name": "Alphabet",
        "aliases": ["Google", "GOOG", "YouTube", "Android", "Sundar Pichai", "Gemini", "Waymo", "DeepMind", "Google Cloud"],
        "sector": "Communication Services",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "AMZN",
        "name": "Amazon",
        "aliases": ["Amazon.com", "AWS", "Amazon Web Services", "Andy Jassy", "Jeff Bezos", "Prime", "Alexa"],
        "sector": "Consumer Discretionary",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "META",
        "name": "Meta",
        "aliases": ["Meta Platforms", "Facebook", "Instagram", "WhatsApp", "Mark Zuckerberg", "Threads", "Oculus", "Quest"],
        "sector": "Communication Services",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "TSLA",
        "name": "Tesla",
        "aliases": ["Tesla Inc", "Elon Musk", "Cybertruck", "Model S", "Model 3", "Model Y", "Autopilot", "FSD"],
        "sector": "Consumer Discretionary",
        "market_cap_tier": "mega"
    },
    
    # ============================================
    # LARGE-CAP SEMICONDUCTORS
    # ============================================
    {
        "ticker": "AVGO",
        "name": "Broadcom",
        "aliases": ["Broadcom Inc", "VMware"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "AMD",
        "name": "AMD",
        "aliases": ["Advanced Micro Devices", "Lisa Su", "Ryzen", "EPYC", "Radeon"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "INTC",
        "name": "Intel",
        "aliases": ["Intel Corp", "Pat Gelsinger", "Core", "Xeon", "Intel Foundry"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "QCOM",
        "name": "Qualcomm",
        "aliases": ["Qualcomm Inc", "Snapdragon"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "TXN",
        "name": "Texas Instruments",
        "aliases": ["TI", "Texas Instruments Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "MU",
        "name": "Micron",
        "aliases": ["Micron Technology"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "LRCX",
        "name": "Lam Research",
        "aliases": ["Lam Research Corp"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "AMAT",
        "name": "Applied Materials",
        "aliases": ["Applied Materials Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "KLAC",
        "name": "KLA Corporation",
        "aliases": ["KLA", "KLA Corp"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ADI",
        "name": "Analog Devices",
        "aliases": ["Analog Devices Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "MCHP",
        "name": "Microchip Technology",
        "aliases": ["Microchip"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "NXPI",
        "name": "NXP Semiconductors",
        "aliases": ["NXP"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ON",
        "name": "ON Semiconductor",
        "aliases": ["onsemi"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    
    # ============================================
    # ENTERPRISE SOFTWARE
    # ============================================
    {
        "ticker": "CRM",
        "name": "Salesforce",
        "aliases": ["Salesforce Inc", "Marc Benioff", "Slack"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ORCL",
        "name": "Oracle",
        "aliases": ["Oracle Corp", "Larry Ellison", "OCI"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ADBE",
        "name": "Adobe",
        "aliases": ["Adobe Inc", "Photoshop", "Creative Cloud", "Figma"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "NOW",
        "name": "ServiceNow",
        "aliases": ["ServiceNow Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "INTU",
        "name": "Intuit",
        "aliases": ["Intuit Inc", "TurboTax", "QuickBooks", "Mailchimp", "Credit Karma"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "PLTR",
        "name": "Palantir",
        "aliases": ["Palantir Technologies", "Alex Karp"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "PANW",
        "name": "Palo Alto Networks",
        "aliases": ["Palo Alto"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "CRWD",
        "name": "CrowdStrike",
        "aliases": ["CrowdStrike Holdings"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "SNOW",
        "name": "Snowflake",
        "aliases": ["Snowflake Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "WDAY",
        "name": "Workday",
        "aliases": ["Workday Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ADSK",
        "name": "Autodesk",
        "aliases": ["Autodesk Inc", "AutoCAD"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "CDNS",
        "name": "Cadence Design Systems",
        "aliases": ["Cadence"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "SNPS",
        "name": "Synopsys",
        "aliases": ["Synopsys Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ANSS",
        "name": "ANSYS",
        "aliases": ["Ansys Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    
    # ============================================
    # IT SERVICES & CONSULTING
    # ============================================
    {
        "ticker": "IBM",
        "name": "IBM",
        "aliases": ["International Business Machines", "Arvind Krishna", "Red Hat", "Watson"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ACN",
        "name": "Accenture",
        "aliases": ["Accenture PLC"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "CSCO",
        "name": "Cisco",
        "aliases": ["Cisco Systems", "Webex", "Splunk"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "CTSH",
        "name": "Cognizant",
        "aliases": ["Cognizant Technology Solutions"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "EPAM",
        "name": "EPAM Systems",
        "aliases": ["EPAM"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    
    # ============================================
    # HARDWARE & EQUIPMENT
    # ============================================
    {
        "ticker": "DELL",
        "name": "Dell Technologies",
        "aliases": ["Dell", "Michael Dell"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "HPQ",
        "name": "HP Inc",
        "aliases": ["HP", "Hewlett-Packard"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "HPE",
        "name": "Hewlett Packard Enterprise",
        "aliases": ["HPE"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "ANET",
        "name": "Arista Networks",
        "aliases": ["Arista"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "GLW",
        "name": "Corning",
        "aliases": ["Corning Inc", "Gorilla Glass"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "APH",
        "name": "Amphenol",
        "aliases": ["Amphenol Corp"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "JBL",
        "name": "Jabil",
        "aliases": ["Jabil Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "TEL",
        "name": "TE Connectivity",
        "aliases": ["TE Connectivity Ltd"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    
    # ============================================
    # NETWORKING & CYBERSECURITY
    # ============================================
    {
        "ticker": "FTNT",
        "name": "Fortinet",
        "aliases": ["Fortinet Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "ZS",
        "name": "Zscaler",
        "aliases": ["Zscaler Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "OKTA",
        "name": "Okta",
        "aliases": ["Okta Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "NET",
        "name": "Cloudflare",
        "aliases": ["Cloudflare Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "AKAM",
        "name": "Akamai",
        "aliases": ["Akamai Technologies"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "JNPR",
        "name": "Juniper Networks",
        "aliases": ["Juniper"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "FFIV",
        "name": "F5",
        "aliases": ["F5 Inc", "F5 Networks"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    
    # ============================================
    # FINTECH & PAYMENTS
    # ============================================
    {
        "ticker": "V",
        "name": "Visa",
        "aliases": ["Visa Inc"],
        "sector": "Financials",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "MA",
        "name": "Mastercard",
        "aliases": ["Mastercard Inc"],
        "sector": "Financials",
        "market_cap_tier": "mega"
    },
    {
        "ticker": "PYPL",
        "name": "PayPal",
        "aliases": ["PayPal Holdings", "Venmo"],
        "sector": "Financials",
        "market_cap_tier": "large"
    },
    {
        "ticker": "SQ",
        "name": "Block",
        "aliases": ["Block Inc", "Square", "Cash App", "Jack Dorsey"],
        "sector": "Financials",
        "market_cap_tier": "large"
    },
    {
        "ticker": "FICO",
        "name": "Fair Isaac",
        "aliases": ["FICO", "Fair Isaac Corp"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "FIS",
        "name": "Fidelity National",
        "aliases": ["FIS", "Fidelity National Information Services"],
        "sector": "Financials",
        "market_cap_tier": "large"
    },
    {
        "ticker": "GPN",
        "name": "Global Payments",
        "aliases": ["Global Payments Inc"],
        "sector": "Financials",
        "market_cap_tier": "large"
    },
    
    # ============================================
    # COMMUNICATION SERVICES (Tech-focused)
    # ============================================
    {
        "ticker": "NFLX",
        "name": "Netflix",
        "aliases": ["Netflix Inc", "Reed Hastings", "Ted Sarandos"],
        "sector": "Communication Services",
        "market_cap_tier": "large"
    },
    {
        "ticker": "DIS",
        "name": "Disney",
        "aliases": ["Walt Disney", "Disney+", "Hulu", "Bob Iger"],
        "sector": "Communication Services",
        "market_cap_tier": "large"
    },
    {
        "ticker": "CMCSA",
        "name": "Comcast",
        "aliases": ["Comcast Corp", "NBCUniversal", "Peacock"],
        "sector": "Communication Services",
        "market_cap_tier": "large"
    },
    {
        "ticker": "T",
        "name": "AT&T",
        "aliases": ["AT&T Inc"],
        "sector": "Communication Services",
        "market_cap_tier": "large"
    },
    {
        "ticker": "VZ",
        "name": "Verizon",
        "aliases": ["Verizon Communications"],
        "sector": "Communication Services",
        "market_cap_tier": "large"
    },
    {
        "ticker": "TMUS",
        "name": "T-Mobile",
        "aliases": ["T-Mobile US"],
        "sector": "Communication Services",
        "market_cap_tier": "large"
    },
    
    # ============================================
    # OTHER SOFTWARE & TECH
    # ============================================
    {
        "ticker": "ORCL",
        "name": "Oracle",
        "aliases": ["Oracle Corp", "Larry Ellison"],
        "sector": "Information Technology",
        "market_cap_tier": "large"
    },
    {
        "ticker": "CDW",
        "name": "CDW",
        "aliases": ["CDW Corp"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "IT",
        "name": "Gartner",
        "aliases": ["Gartner Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "KEYS",
        "name": "Keysight Technologies",
        "aliases": ["Keysight"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "GDDY",
        "name": "GoDaddy",
        "aliases": ["GoDaddy Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "GEN",
        "name": "Gen Digital",
        "aliases": ["Gen Digital Inc", "Norton", "NortonLifeLock", "Avast"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "FSLR",
        "name": "First Solar",
        "aliases": ["First Solar Inc"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
    {
        "ticker": "ENPH",
        "name": "Enphase Energy",
        "aliases": ["Enphase"],
        "sector": "Information Technology",
        "market_cap_tier": "mid"
    },
]

def get_all_companies():
    """Return all S&P 500 tech companies."""
    return SP500_TECH_COMPANIES

def get_company_by_ticker(ticker: str):
    """Get company info by ticker symbol."""
    ticker = ticker.upper()
    for company in SP500_TECH_COMPANIES:
        if company["ticker"] == ticker:
            return company
        if ticker in company.get("aliases", []):
            return company
    return None

def get_all_search_terms():
    """Get all company names, tickers, and aliases for text matching."""
    terms = {}
    for company in SP500_TECH_COMPANIES:
        ticker = company["ticker"]
        # Add ticker
        terms[ticker.lower()] = ticker
        # Add company name
        terms[company["name"].lower()] = ticker
        # Add aliases
        for alias in company.get("aliases", []):
            terms[alias.lower()] = ticker
    return terms

def get_mega_cap_tickers():
    """Get list of mega-cap company tickers (highest priority)."""
    return [c["ticker"] for c in SP500_TECH_COMPANIES if c.get("market_cap_tier") == "mega"]

def get_large_cap_tickers():
    """Get list of large-cap company tickers."""
    return [c["ticker"] for c in SP500_TECH_COMPANIES if c.get("market_cap_tier") == "large"]
