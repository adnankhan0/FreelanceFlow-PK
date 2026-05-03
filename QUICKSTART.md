# 🚀 QUICK START REFERENCE

## ⚡ Get Running in 3 Steps

### Step 1: Configure Environment
```bash
cd d:\Development\Hackathon
copy .env.example .env
```
Then edit `.env` and add your API keys:
```
ANTHROPIC_API_KEY=sk-ant-...
# or GEMINI_API_KEY=...
# or OPENROUTER_API_KEY=...
# or GROQ_API_KEY=...

# Optional model overrides:
GEMINI_MODEL=gemini-2.0-flash
OPENROUTER_MODEL=google/gemini-2.0-flash-001

# Optional live search:
TAVILY_API_KEY=tvly-...
```

### Step 2: Activate Virtual Environment
```bash
.\.venv\Scripts\Activate
```

### Step 3: Run the App
```bash
streamlit run app.py
```

Opens at: **http://localhost:8501**

---

## 📚 Project Structure at a Glance

```
FreelanceFlow_PK/
├── app.py                    ← START HERE
├── config.py                 ← Configuration
├── database.py               ← Data management
├── modules/                  ← 4 Feature modules
│   ├── proposal_generator.py
│   ├── rate_advisor.py
│   ├── contract_drafter.py
│   └── profile_optimizer.py
└── utils/                    ← API integrations
    ├── ai_helper.py          (Claude API)
    └── search_helper.py      (Tavily Search)
```

---

## 📦 What's Installed

All required packages are ready:
- ✅ Streamlit 1.57.0
- ✅ Anthropic 0.97.0 (Claude API)
- ✅ Python-DOCX 1.2.0
- ✅ Tavily-Python 0.7.24
- ✅ Python-DOTENV 1.2.2
- ✅ Requests 2.32.0

---

## 🧪 Testing the Installation

```bash
# Check Python
python --version

# Check Streamlit
streamlit --version

# Test imports
python -c "from anthropic import Anthropic; print('✓ Claude OK')"
python -c "from tavily import TavilyClient; print('✓ Tavily OK')"
python -c "from docx import Document; print('✓ DOCX OK')"
```

---

## 🎯 4 Core Features

| Feature | File | Status |
|---------|------|--------|
| 📝 Proposal Generator | `proposal_generator.py` | ✅ Ready |
| 💰 Rate Advisor | `rate_advisor.py` | ✅ Ready |
| 📋 Contract Drafter | `contract_drafter.py` | ✅ Ready |
| 🎯 Profile Optimizer | `profile_optimizer.py` | ✅ Ready |

---

## 🐛 Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| "ModuleNotFoundError" | Activate venv: `.\.venv\Scripts\Activate` |
| "API key not found" | Add to .env and ensure it's in project root |
| Streamlit not found | Reinstall: `pip install streamlit` |
| Database error | Delete `data/freelanceflow.db` and re-run |

---

## 📖 Documentation

- **SETUP_COMPLETE.md** - Detailed setup guide
- **DEVELOPMENT_ROADMAP.md** - Testing & development plan
- **README.md** - Full project documentation

---

## 🎮 Development Workflow

1. **Setup** (✅ Done) - All dependencies installed
2. **Testing** (🔄 Next) - Test each module
3. **Integration** - Connect modules together
4. **Polish** - UI/UX refinement
5. **Demo** - Prepare for presentation

---

## 📞 Quick Commands

```bash
# Run app
streamlit run app.py

# Install dependencies
pip install -r requirements.txt

# Check installed packages
pip list

# Deactivate virtual environment
deactivate

# View requirements
cat requirements.txt

# List project files
dir

# Initialize database
python -c "from database import init_database; init_database()"
```

---

## ✨ You're Ready!

All setup is complete. The project is ready for:
- ✅ Development
- ✅ Testing
- ✅ Demo preparation

**Next:** Add your API keys and run `streamlit run app.py`

---

**For detailed info:** See SETUP_COMPLETE.md or DEVELOPMENT_ROADMAP.md
