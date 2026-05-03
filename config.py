"""
Configuration and constants for FreelanceFlow PK
"""
import os
from dotenv import load_dotenv

# Load local environment variables (for local dev only)
load_dotenv()

# -----------------------------
# SAFE SECRET LOADER (IMPORTANT)
# -----------------------------
def get_secret(key: str):
    """
    Priority:
    1. Streamlit Secrets (production)
    2. Environment variables (.env for local)
    """
    try:
        import streamlit as st
        if hasattr(st, "secrets") and key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass

    return os.getenv(key)


# -----------------------------
# API KEYS (FIXED)
# -----------------------------
ANTHROPIC_API_KEY = get_secret("ANTHROPIC_API_KEY") or get_secret("CLAUDE_API_KEY")

GEMINI_API_KEY = get_secret("GEMINI_API_KEY") or get_secret("GOOGLE_API_KEY")

GROQ_API_KEY = get_secret("GROQ_API_KEY")

OPENROUTER_API_KEY = get_secret("OPENROUTER_API_KEY") or get_secret("OPEN_API_KEY")

TAVILY_API_KEY = get_secret("TAVILY_API_KEY")


# -----------------------------
# MODEL DEFAULTS
# -----------------------------
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "google/gemini-2.0-flash-001")

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")

ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")


# -----------------------------
# PROVIDER AVAILABILITY FLAGS
# -----------------------------
AVAILABLE_PROVIDERS = {
    "gemini": bool(GEMINI_API_KEY),
    "groq": bool(GROQ_API_KEY),
    "openrouter": bool(OPENROUTER_API_KEY),
    "anthropic": bool(ANTHROPIC_API_KEY),
}


# -----------------------------
# DATABASE
# -----------------------------
DATABASE_PATH = os.path.join(
    os.path.dirname(__file__),
    "data",
    "freelanceflow.db"
)


# -----------------------------
# APP CONSTANTS
# -----------------------------
APP_NAME = "FreelanceFlow PK"
APP_VERSION = "1.0.0"


# -----------------------------
# EXPERIENCE LEVELS
# -----------------------------
EXPERIENCE_LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]


# -----------------------------
# PLATFORMS
# -----------------------------
PLATFORMS = ["Upwork", "Fiverr", "Freelancer", "Other"]


# -----------------------------
# LANGUAGES
# -----------------------------
LANGUAGES = ["English", "Roman Urdu"]


# -----------------------------
# RATE RANGES (USD)
# -----------------------------
RATE_RANGES = {
    "Beginner": {"min": 5, "recommended": 10, "max": 15},
    "Intermediate": {"min": 15, "recommended": 25, "max": 40},
    "Advanced": {"min": 30, "recommended": 50, "max": 75},
    "Expert": {"min": 50, "recommended": 100, "max": 200},
}


# -----------------------------
# MODULES
# -----------------------------
MODULES = {
    "proposal_generator": "Proposal Generator",
    "rate_advisor": "Rate Advisor",
    "contract_drafter": "Contract Drafter",
    "profile_optimizer": "Profile Optimizer",
}
