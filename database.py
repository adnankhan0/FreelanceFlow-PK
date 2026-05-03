"""
Database operations for FreelanceFlow PK
Manages SQLite database for user profiles and data persistence
"""
import sqlite3
import os
from datetime import datetime
import json
from config import DATABASE_PATH

LIST_FIELDS = {"platforms_active", "top_3_skills"}

def _safe_json_loads(value, default):
    """Load JSON from SQLite without crashing on legacy malformed values."""
    if value in (None, ""):
        return default
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return default

def _normalize_user(user):
    """Convert SQLite rows into app-friendly Python values."""
    if not user:
        return None
    data = dict(user)
    data["platforms_active"] = _safe_json_loads(data.get("platforms_active"), [])
    data["top_3_skills"] = _safe_json_loads(data.get("top_3_skills"), [])
    data["past_proposals"] = _safe_json_loads(data.get("past_proposals"), [])
    return data

def init_database():
    """Initialize database with required tables"""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Create users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        domain TEXT NOT NULL,
        experience_level TEXT NOT NULL,
        current_rate_usd REAL,
        platforms_active TEXT,
        top_3_skills TEXT,
        language_preference TEXT DEFAULT 'English',
        past_proposals TEXT DEFAULT '[]',
        last_used_rate REAL,
        total_sessions INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

def get_user(user_id):
    """Fetch user profile by user_id"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()

    return _normalize_user(user)

def get_latest_user():
    """Fetch the most recently updated profile for returning local users."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM users
    ORDER BY updated_at DESC, created_at DESC
    LIMIT 1
    """)
    user = cursor.fetchone()
    conn.close()

    return _normalize_user(user)

def create_user(user_data):
    """Create new user profile"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    user_id = user_data.get("user_id")
    name = user_data.get("name")
    domain = user_data.get("domain")
    experience_level = user_data.get("experience_level")
    current_rate_usd = user_data.get("current_rate_usd")
    platforms_active = json.dumps(user_data.get("platforms_active", []))
    top_3_skills = json.dumps(user_data.get("top_3_skills", []))
    language_preference = user_data.get("language_preference", "English")

    cursor.execute("""
    INSERT INTO users
    (user_id, name, domain, experience_level, current_rate_usd, platforms_active,
     top_3_skills, language_preference, total_sessions)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, name, domain, experience_level, current_rate_usd, platforms_active,
          top_3_skills, language_preference, 1))

    conn.commit()
    conn.close()

def update_user(user_id, updates):
    """Update user profile"""
    if not updates:
        return

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    normalized_updates = {}
    for key, value in updates.items():
        if key in LIST_FIELDS and not isinstance(value, str):
            normalized_updates[key] = json.dumps(value)
        else:
            normalized_updates[key] = value

    # Build dynamic UPDATE query
    set_clause = ", ".join([f"{key} = ?" for key in normalized_updates.keys()])
    values = list(normalized_updates.values())
    values.append(user_id)

    cursor.execute(f"""
    UPDATE users
    SET {set_clause}, updated_at = CURRENT_TIMESTAMP
    WHERE user_id = ?
    """, values)

    conn.commit()
    conn.close()

def save_proposal(user_id, proposal_text):
    """Save generated proposal to user's history (keep last 5)"""
    user = get_user(user_id)
    if not user:
        return

    past_proposals = _safe_json_loads(user.get("past_proposals"), [])

    # Add new proposal with timestamp
    proposal_entry = {
        "text": proposal_text,
        "created_at": datetime.now().isoformat()
    }
    past_proposals.insert(0, proposal_entry)

    # Keep only last 5 proposals
    past_proposals = past_proposals[:5]

    update_user(user_id, {"past_proposals": json.dumps(past_proposals)})

def get_past_proposals(user_id):
    """Get user's past proposals"""
    user = get_user(user_id)
    if not user:
        return []

    return _safe_json_loads(user.get("past_proposals"), [])

def increment_session_count(user_id):
    """Increment session counter for user"""
    user = get_user(user_id)
    if user:
        new_count = user.get("total_sessions", 0) + 1
        update_user(user_id, {"total_sessions": new_count})

# Initialize database on import
if not os.path.exists(DATABASE_PATH):
    init_database()
