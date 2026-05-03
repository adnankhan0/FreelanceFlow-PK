# FreelanceFlow PK 🇵🇰

An AI-powered web application for Pakistani freelancers on Upwork and Fiverr. Generate proposals, get competitive rates, draft contracts, and optimize profiles—all powered by Claude AI.

## 🎯 Project Overview

**FreelanceFlow PK** is a Streamlit-based platform designed to help Pakistan's 1.5M+ active freelancers:

- **Write Personalized Proposals** - AI-generated, customized proposals based on job descriptions
- **Get Competitive Rates** - Market-aware rate recommendations using real-time data
- **Draft Professional Contracts** - Auto-generated contracts with standard terms and protections
- **Optimize Profiles** - Improve your Upwork/Fiverr profiles for better visibility and conversions

## 🚀 Key Features

### 1. **Proposal Generator**
- Input job description (copy-paste or URL)
- AI generates personalized, compelling proposals
- References job-specific details
- Adapts tone based on experience level
- Saves proposals for future reference

### 2. **Rate Advisor**
- Get min/recommended/max rate ranges
- Market research with real-time data
- Negotiation tips by experience level
- Visual rate band display
- Track last used rates

### 3. **Contract Drafter**
- Professional contract templates
- Customizable terms and conditions
- Automatic contract generation
- Download as .docx or .txt
- Includes payment terms, revisions, IP clauses

### 4. **Profile Optimizer**
- Title and bio optimization
- SEO-focused keywords
- Platform-specific suggestions (Upwork/Fiverr)
- Before/after comparison
- Conversion optimization tips

### 5. **Persistent User Profiles**
- One-time onboarding
- Auto-loads on return visits
- Stores domain, skills, experience, rates
- Learns from past proposals
- Zero re-entry for returning users

## 📋 Tech Stack

- **Frontend:** Streamlit
- **Backend:** Python
- **AI/LLM:** Claude API (Anthropic)
- **Search/Data:** Tavily Search API
- **Database:** SQLite
- **Document Generation:** python-docx

## 📦 Installation

### Prerequisites
- Python 3.8+
- Pip or Poetry

### Setup

1. **Clone/Navigate to project:**
```bash
cd d:\Development\Hackathon
```

2. **Create virtual environment (optional but recommended):**
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
# Copy example file
copy .env.example .env

# Edit .env and add your API keys:
CLAUDE_API_KEY=your_anthropic_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

Get API keys:
- [Claude API](https://console.anthropic.com/)
- [Tavily Search API](https://tavily.com/)

5. **Run the application:**
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 📁 Project Structure

```
FreelanceFlow_PK/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration and constants
├── database.py                 # SQLite operations
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
├── modules/                   # Feature modules
│   ├── __init__.py
│   ├── proposal_generator.py  # Proposal generation module
│   ├── rate_advisor.py        # Rate recommendation module
│   ├── contract_drafter.py    # Contract generation module
│   └── profile_optimizer.py   # Profile optimization module
├── utils/                     # Utility modules
│   ├── __init__.py
│   ├── ai_helper.py          # Claude API integration
│   └── search_helper.py       # Tavily search integration
└── data/                      # Data storage
    └── freelanceflow.db       # SQLite database (auto-created)
```

## 🎮 Usage

### First-Time User
1. Open the app
2. Fill in onboarding form (name, domain, experience, skills, rate, platforms)
3. Profile is saved automatically
4. Access all 4 modules immediately

### Returning User
1. Open the app
2. Profile loads automatically (no re-entry needed)
3. All modules auto-populate with your context
4. Welcome banner shows your profile summary

### Using Each Module

#### Proposal Generator
1. Paste job description or provide URL
2. Add optional custom notes
3. Click "Generate Proposal"
4. Review and download

#### Rate Advisor
1. Select job type (Hourly/Fixed)
2. Optionally enter client budget
3. Click "Get Rate Recommendation"
4. Review rate band and negotiation tips

#### Contract Drafter
1. Fill in project details
2. Enter payment terms and revision count
3. Click "Generate Contract"
4. Download as .docx or .txt

#### Profile Optimizer
1. Select platform (Upwork/Fiverr)
2. Enter your domain
3. Choose to optimize existing or generate new profile
4. Review recommendations
5. Download optimization guide

## 💡 Demo Scenario (2 minutes)

1. **Onboard as new user:**
   - Name: Bilal
   - Domain: React Developer
   - Experience: Intermediate
   - Rate: $15/hr
   - Skills: React, Node.js, MongoDB

2. **Generate Proposal:**
   - Paste sample Upwork React job
   - Generate in <20 seconds
   - Show customization

3. **Get Rate Advice:**
   - Click Rate Advisor
   - Get $18-25/hr recommendation
   - Show market research

4. **Create Contract:**
   - Fill project details
   - Generate professional contract
   - Download .docx

5. **Test Persistence:**
   - Close and reopen app
   - Show instant profile load
   - Zero re-entry

6. **Conclude:**
   - "This is what Pakistan's 1.5M freelancers need"

## 📊 Success Metrics

- **Scale Impact:** 1.5M+ Pakistani freelancers addressable market
- **Value:** 5% adoption = 75,000 professionals
- **Differentiation:** Only tool that remembers users across sessions
- **Demo Impact:** Real Upwork job → proposal + rate + contract in 30 seconds

## 🔐 Security & Privacy

- API keys stored in `.env` (not committed)
- SQLite local database (no cloud sync)
- User data never sent to third parties
- `.gitignore` prevents accidental commits

## 🛣️ Development Roadmap (Post-Hackathon)

- [ ] User authentication/login system
- [ ] Multi-user cloud sync
- [ ] Payment processing
- [ ] Direct Upwork/Fiverr API integration
- [ ] Email delivery of proposals
- [ ] Win-rate analytics
- [ ] Mobile app
- [ ] Voice input/output
- [ ] Proposal templates library

## 🤝 Contributing

This is a hackathon project. Contributions welcome!

## 📄 License

MIT License - See LICENSE file for details

## 👥 Team

Built for the **Pak Angels Generative AI Hackathon 2026**

## 📞 Support

For issues or questions, please create an issue in the repository.

---

**Made with ❤️ for Pakistan's freelancers** 🇵🇰
