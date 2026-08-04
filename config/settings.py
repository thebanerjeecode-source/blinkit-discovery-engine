import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"


def _resolve_groq_api_key() -> str:
    """Prefer Streamlit Cloud secrets, then environment / .env."""
    try:
        import streamlit as st

        if hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
            return str(st.secrets["GROQ_API_KEY"])
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "")


# Groq API Configuration
GROQ_API_KEY = _resolve_groq_api_key()
GROQ_MODEL = "llama-3.3-70b-versatile"

# Target Brand & Category Settings
TARGET_APP_NAME = "Blinkit"
GOOGLE_PLAY_APP_ID = "com.grofers.customerapp"
APPLE_APP_STORE_ID = "com.grofers.customerapp"
APPLE_APP_STORE_NAME = "blinkit-grocery-in-10-minutes"

# Sampling & Limits
DEFAULT_REVIEWS_PER_SOURCE = 10000
REDDIT_SUBREDDITS = ["india", "bangalore", "quickcommerce", "delhi", "mumbai"]

# Ensure paths exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
