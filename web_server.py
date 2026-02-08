"""
Secure Web Server for Cron-triggered Bot Execution

This creates a simple web server that:
1. Serves a health check endpoint (/)
2. Runs the bot when triggered (/run) with valid secret token
3. Keeps the service alive on Render's free tier
"""

import os
import sys
import threading
from pathlib import Path
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from main import run_cycle
from utils.logger import get_logger

logger = get_logger(__name__)

app = Flask(__name__)

# Secret token for authenticating cron requests
# Generate a random one: python -c "import secrets; print(secrets.token_urlsafe(32))"
CRON_SECRET = os.getenv("CRON_SECRET", "")

# Track if bot is currently running to prevent overlap
bot_running = False
bot_lock = threading.Lock()


@app.route("/")
def health():
    """Health check endpoint - keeps service alive."""
    return jsonify({
        "status": "healthy",
        "service": "twitter-tech-bot",
        "message": "Bot is ready. Use /run with valid token to trigger."
    })


@app.route("/run", methods=["POST", "GET"])
def trigger_run():
    """
    Trigger a bot run cycle.
    
    Security: Requires valid CRON_SECRET token in header or query param.
    
    Usage:
    - POST /run with header: Authorization: Bearer <token>
    - GET /run?token=<token>
    """
    global bot_running
    
    # Validate secret token
    token = None
    
    # Check Authorization header first
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
    
    # Fall back to query parameter
    if not token:
        token = request.args.get("token", "")
    
    # Validate token
    if not CRON_SECRET:
        return jsonify({
            "error": "CRON_SECRET not configured",
            "message": "Set CRON_SECRET environment variable"
        }), 500
    
    if token != CRON_SECRET:
        logger.warning(f"Unauthorized run attempt from {request.remote_addr}")
        return jsonify({
            "error": "Unauthorized",
            "message": "Invalid or missing token"
        }), 401
    
    # Check if already running
    with bot_lock:
        if bot_running:
            return jsonify({
                "status": "busy",
                "message": "Bot is already running a cycle"
            }), 429
        bot_running = True
    
    try:
        # Run bot in background thread to avoid timeout
        def run_bot():
            global bot_running
            try:
                logger.info("Starting bot cycle via web trigger")
                run_cycle()
                logger.info("Bot cycle completed")
            except Exception as e:
                logger.error(f"Bot cycle failed: {e}")
            finally:
                with bot_lock:
                    bot_running = False
        
        thread = threading.Thread(target=run_bot, daemon=True)
        thread.start()
        
        return jsonify({
            "status": "started",
            "message": "Bot cycle started in background"
        })
        
    except Exception as e:
        with bot_lock:
            bot_running = False
        logger.error(f"Failed to start bot: {e}")
        return jsonify({
            "error": "Failed to start bot",
            "message": str(e)
        }), 500


@app.route("/status")
def status():
    """Check if bot is currently running."""
    return jsonify({
        "running": bot_running,
        "message": "Bot is currently processing" if bot_running else "Bot is idle"
    })


if __name__ == "__main__":
    port = int(os.getenv("PORT", 10000))
    logger.info(f"Starting web server on port {port}")
    
    # Production: use gunicorn
    # Development: use Flask's built-in server
    app.run(host="0.0.0.0", port=port, debug=False)
