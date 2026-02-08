# Twitter Tech News Bot

Automated Twitter bot that monitors breaking news about S&P 500 tech companies and posts high-engagement tweets.

## Features

- 📰 **Multi-source news aggregation**: Reddit, Hacker News, Google News, Yahoo Finance, SEC filings
- 🎯 **Virality scoring**: Prioritizes market-moving, controversial, or breakthrough news
- 🤖 **AI-powered tweets**: Generates engaging 220-260 character tweets
- ⏰ **Autonomous operation**: Runs 24/7, targeting 8-12 quality tweets/day
- 🔄 **Deduplication**: Avoids posting duplicate stories

## Quick Start

### 1. Get API Keys (Both Free!)

| Service | Get From |
|---------|----------|
| **Twitter/X** | [developer.twitter.com](https://developer.twitter.com) |
| **Google Gemini** | [aistudio.google.com](https://aistudio.google.com) → Get API Key |

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
copy .env.example .env
```

Edit `.env` with your keys:
```env
TWITTER_API_KEY=your_key
TWITTER_API_SECRET=your_secret
TWITTER_ACCESS_TOKEN=your_token
TWITTER_ACCESS_TOKEN_SECRET=your_token_secret
TWITTER_BEARER_TOKEN=your_bearer

LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_key

# For Render deployment - generate with: python -c "import secrets; print(secrets.token_urlsafe(32))"
CRON_SECRET=your_random_token
```

### 4. Run Locally

**Test without posting:**
```bash
python main.py --dry-run --verbose
```

**Run once:**
```bash
python main.py
```

**Run continuously (local):**
```bash
python scheduler.py
```

## Deploy to Render (Free Tier)

### Step 1: Push to GitHub

### Step 2: Create Web Service
1. Go to [render.com](https://render.com) → **New +** → **Web Service**
2. Connect your repo
3. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn web_server:app --bind 0.0.0.0:$PORT`
   - **Instance Type**: Free

### Step 3: Add Environment Variables
Add these in Render's Environment tab:
- `TWITTER_API_KEY`
- `TWITTER_API_SECRET`
- `TWITTER_ACCESS_TOKEN`
- `TWITTER_ACCESS_TOKEN_SECRET`
- `TWITTER_BEARER_TOKEN`
- `LLM_PROVIDER` = `gemini`
- `GEMINI_API_KEY`
- `CRON_SECRET` (your generated token)

### Step 4: Set Up Cron Trigger
1. Go to [cron-job.org](https://cron-job.org) (free)
2. Create a job pointing to: `https://your-app.onrender.com/run?token=YOUR_CRON_SECRET`
3. Set schedule: Every 30-60 minutes

## Configuration

Edit `config.py` to adjust:

| Setting | Default | Description |
|---------|---------|-------------|
| `VIRALITY_THRESHOLD` | 70 | Minimum score to post |
| `MAX_TWEETS_PER_DAY` | 12 | Daily tweet limit |
| `MAX_TWEETS_PER_MONTH` | 500 | Monthly limit (X free tier) |

## Project Structure

```
├── fetchers/          # News source fetchers
├── processors/        # Virality scoring
├── generators/        # AI tweet generation
├── twitter/           # Twitter API integration
├── data/              # SQLite database
├── web_server.py      # Flask server for Render
├── main.py            # Main pipeline
└── scheduler.py       # Local 24/7 scheduler
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | Health check |
| `GET /run?token=XXX` | Trigger bot cycle (requires CRON_SECRET) |
| `GET /status` | Check if bot is running |

## Logs

Logs are stored in `logs/` with daily rotation. On Render, view logs in the dashboard.

## How It Works

```
cron-job.org ──(every 30 min)──► Render Web Service ──► Bot Cycle
                                        │
                    ┌───────────────────┼───────────────────┐
                    ▼                   ▼                   ▼
              Fetch News          Score & Rank        Generate Tweet
            (5+ sources)          (Virality)          (Gemini AI)
                                                           │
                                                           ▼
                                                    Post to Twitter
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "CRON_SECRET not configured" | Add `CRON_SECRET` to Render environment variables |
| "Unauthorized" on /run | Check your token matches `CRON_SECRET` exactly |
| Bot not posting | Check Render logs for errors; verify Twitter API keys |
| "Rate limit reached" | Normal - bot respects daily/monthly limits |

## Cost Summary

| Service | Cost |
|---------|------|
| Render (Free tier) | $0 |
| cron-job.org | $0 |
| Twitter API (Free tier) | $0 |
| Gemini API (Free tier) | $0 |
| **Total** | **$0/month** |

## License

MIT
