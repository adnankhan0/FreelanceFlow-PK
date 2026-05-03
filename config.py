"""
Configuration and constants for FreelanceFlow PK
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
# Support both the SDK-standard Anthropic name and the original template name.
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY")
CLAUDE_API_KEY = ANTHROPIC_API_KEY
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPEN_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Model defaults. These can be overridden in .env without code changes.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "google/gemini-2.0-flash-001")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")

# Database
DATABASE_PATH = os.path.join(os.path.dirname(__file__), "data", "freelanceflow.db")

# Application constants
APP_NAME = "FreelanceFlow PK"
APP_VERSION = "1.0.0"

# Experience Levels
EXPERIENCE_LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]

# Platforms
PLATFORMS = ["Upwork", "Fiverr", "Freelancer", "Other"]

# Language Options
LANGUAGES = ["English", "Roman Urdu"]

# Rates in USD
RATE_RANGES = {
    "Beginner": {"min": 5, "recommended": 10, "max": 15},
    "Intermediate": {"min": 15, "recommended": 25, "max": 40},
    "Advanced": {"min": 30, "recommended": 50, "max": 75},
    "Expert": {"min": 50, "recommended": 100, "max": 200},
}

# Module Names
MODULES = {
    "proposal_generator": "Proposal Generator",
    "rate_advisor": "Rate Advisor",
    "contract_drafter": "Contract Drafter",
    "profile_optimizer": "Profile Optimizer",
}
