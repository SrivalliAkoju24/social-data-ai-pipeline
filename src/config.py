"""
config.py — Centralised configuration for the social data AI pipeline.
Copy .env.example → .env and fill in your credentials.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Groq / LLM ───────────────────────────────────────────────────────────────
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama3-8b-8192")

# ── Reddit API ───────────────────────────────────────────────────────────────
# Get credentials at: https://www.reddit.com/prefs/apps
REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT: str = os.getenv("REDDIT_USER_AGENT", "SocialDataAIPipeline/1.0")

# ── Pipeline Settings ────────────────────────────────────────────────────────
DEFAULT_POST_LIMIT: int = int(os.getenv("DEFAULT_POST_LIMIT", "100"))
DEFAULT_MIN_SCORE: int = int(os.getenv("DEFAULT_MIN_SCORE", "10"))
REQUEST_DELAY_SECONDS: float = float(os.getenv("REQUEST_DELAY_SECONDS", "1.0"))


def validate():
    missing = [k for k, v in {
        "GROQ_API_KEY": GROQ_API_KEY,
        "REDDIT_CLIENT_ID": REDDIT_CLIENT_ID,
        "REDDIT_CLIENT_SECRET": REDDIT_CLIENT_SECRET,
    }.items() if not v]
    if missing:
        raise EnvironmentError(
            f"Missing required env vars: {', '.join(missing)}\n"
            "Copy .env.example → .env and fill in your credentials."
        )
