"""
FreelanceFlow PK - Main Streamlit Application
AI-powered platform for Pakistani freelancers
"""
import streamlit as st
import uuid
from datetime import datetime
from config import APP_NAME, APP_VERSION, EXPERIENCE_LEVELS, PLATFORMS, LANGUAGES
from database import get_latest_user, create_user, update_user, increment_session_count, init_database
from modules import proposal_generator, rate_advisor, contract_drafter, profile_optimizer

# Initialize database
init_database()

# Page configuration
st.set_page_config(
    page_title=APP_NAME,
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main { padding-top: 1.5rem; }
    .block-container { max-width: 1180px; padding-top: 2rem; }
    .stMetric {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .ff-muted { color: #64748b; font-size: 0.95rem; }
    .ff-panel {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 0.5rem;
        padding: 1rem 1.1rem;
        margin: 0.75rem 0;
    }
    .ff-panel-strong {
        background: #f8fafc;
        border-left: 4px solid #2563eb;
    }
    .ff-section-label {
        color: #334155;
        font-weight: 700;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        margin-bottom: 0.35rem;
    }
    .ff-result-text {
        color: #0f172a;
        line-height: 1.65;
        font-size: 1rem;
    }
    .ff-chip {
        display: inline-block;
        background: #eef2ff;
        color: #3730a3;
        border: 1px solid #c7d2fe;
        border-radius: 999px;
        padding: 0.25rem 0.65rem;
        margin: 0.2rem 0.25rem 0.2rem 0;
        font-size: 0.9rem;
        font-weight: 600;
    }
    .ff-action-row {
        border-top: 1px solid #e2e8f0;
        padding-top: 0.75rem;
        margin-top: 0.75rem;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session():
    """Initialize session state and user profile"""
    if "signed_out" not in st.session_state:
        st.session_state.signed_out = False
    if "current_module" not in st.session_state:
        st.session_state.current_module = None
    if "session_counted" not in st.session_state:
        st.session_state.session_counted = False
    if "user_id" not in st.session_state or "user_data" not in st.session_state:
        latest_user = None if st.session_state.signed_out else get_latest_user()
        st.session_state.user_data = latest_user
        st.session_state.user_id = latest_user.get("user_id") if latest_user else None

def show_onboarding():
    """Show onboarding flow for new users"""
    st.markdown(f"# 🎉 Welcome to {APP_NAME}")

    st.markdown("""
    An AI-powered platform for Pakistani freelancers to:
    - Write personalized proposals
    - Get competitive rate recommendations
    - Draft professional contracts
    - Optimize your profile for Upwork/Fiverr
    """)

    st.divider()

    st.markdown("### Let's Get Started!")

    # Onboarding form
    with st.form("onboarding_form"):
        col1, col2 = st.columns([1, 1])

        with col1:
            name = st.text_input(
                "Your Name (First & Last)",
                placeholder="e.g., Bilal Khan"
            )
            domain = st.text_input(
                "Your Domain/Expertise",
                placeholder="e.g., React Developer, Graphic Designer"
            )
            experience = st.selectbox(
                "Experience Level",
                EXPERIENCE_LEVELS
            )

        with col2:
            current_rate = st.number_input(
                "Current Hourly Rate (USD)",
                min_value=1.0,
                step=1.0,
                value=15.0
            )
            platforms = st.multiselect(
                "Platforms You Use",
                PLATFORMS,
                default=["Upwork"]
            )
            language_pref = st.selectbox(
                "Language Preference",
                LANGUAGES
            )

        skills = st.text_input(
            "Top 3 Skills (comma-separated)",
            placeholder="e.g., React, Node.js, MongoDB"
        )

        submit = st.form_submit_button("✨ Start Using FreelanceFlow", type="primary", use_container_width=True)

        if submit:
            if not all([name, domain, experience, skills]):
                st.error("Please fill in all required fields!")
            else:
                # Create user profile
                user_id = str(uuid.uuid4())[:8]
                user_data = {
                    "user_id": user_id,
                    "name": name,
                    "domain": domain,
                    "experience_level": experience,
                    "current_rate_usd": current_rate,
                    "platforms_active": platforms,
                    "top_3_skills": [s.strip() for s in skills.split(",") if s.strip()],
                    "language_preference": language_pref
                }

                try:
                    create_user(user_data)
                    st.session_state.user_id = user_id
                    st.session_state.user_data = user_data
                    st.session_state.signed_out = False
                    st.success("✅ Profile created! Redirecting to dashboard...")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error creating profile: {str(e)}")

def show_dashboard():
    """Show main dashboard with module selection"""
    user_data = st.session_state.user_data

    # Welcome banner
    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown(f"""
        # 👋 Welcome back, **{user_data.get('name')}**!

        **{user_data.get('domain')}** • **{user_data.get('experience_level')}** • **${user_data.get('current_rate_usd')}/hr**
        """)

    with col2:
        if st.button("⚙️ Edit Profile", use_container_width=True):
            st.session_state.show_edit_profile = True

    st.divider()

    # Show edit profile if clicked
    if st.session_state.get("show_edit_profile"):
        with st.expander("Edit Your Profile", expanded=True):
            col1, col2 = st.columns([1, 1])

            with col1:
                new_name = st.text_input("Name:", value=user_data.get("name"))
                new_domain = st.text_input("Domain:", value=user_data.get("domain"))
                new_experience = st.selectbox("Experience Level:", EXPERIENCE_LEVELS,
                                            index=EXPERIENCE_LEVELS.index(user_data.get("experience_level")))

            with col2:
                new_rate = st.number_input("Current Rate (USD):",
                                         value=float(user_data.get("current_rate_usd", 0)))
                new_platforms = st.multiselect("Platforms:", PLATFORMS,
                                            default=user_data.get("platforms_active"))
                new_language = st.selectbox("Language Preference:", LANGUAGES,
                                          index=LANGUAGES.index(user_data.get("language_preference", "English")))

            new_skills = st.text_input("Top 3 Skills (comma-separated):",
                                      value=", ".join(user_data.get("top_3_skills", [])))

            if st.button("💾 Save Changes"):
                update_data = {
                    "name": new_name,
                    "domain": new_domain,
                    "experience_level": new_experience,
                    "current_rate_usd": new_rate,
                    "platforms_active": new_platforms,
                    "top_3_skills": [s.strip() for s in new_skills.split(",") if s.strip()],
                    "language_preference": new_language
                }
                update_user(st.session_state.user_id, update_data)
                st.session_state.user_data = {**user_data, **update_data}
                st.success("✅ Profile updated!")
                st.session_state.show_edit_profile = False
                st.rerun()

    st.markdown("### 🚀 Quick Start - Choose a Module:")

    # Module selection
    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button(
            "📝 **Proposal Generator**\nWrite personalized proposals",
            use_container_width=True,
            key="proposal_btn"
        ):
            st.session_state.current_module = "proposal_generator"

    with col2:
        if st.button(
            "💰 **Rate Advisor**\nGet competitive rates",
            use_container_width=True,
            key="rate_btn"
        ):
            st.session_state.current_module = "rate_advisor"

    col3, col4 = st.columns([1, 1])

    with col3:
        if st.button(
            "📋 **Contract Drafter**\nGenerate professional contracts",
            use_container_width=True,
            key="contract_btn"
        ):
            st.session_state.current_module = "contract_drafter"

    with col4:
        if st.button(
            "🎯 **Profile Optimizer**\nOptimize your profile",
            use_container_width=True,
            key="profile_btn"
        ):
            st.session_state.current_module = "profile_optimizer"

    st.divider()

    # Statistics
    st.markdown("### 📊 Your Stats:")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Sessions", user_data.get("total_sessions", 0))

    with col2:
        st.metric("Current Rate", f"${user_data.get('current_rate_usd')}/hr")

    with col3:
        st.metric("Last Used Rate", f"${user_data.get('last_used_rate', 'N/A')}")

    # Footer
    st.divider()
    st.markdown(f"""
    **FreelanceFlow PK v{APP_VERSION}** |
    Made for Pakistan's 1.5M+ freelancers 🇵🇰
    """)

def main():
    """Main application"""
    initialize_session()

    # Sidebar
    with st.sidebar:
        st.markdown(f"# {APP_NAME}")
        st.markdown("v" + APP_VERSION)

        if st.session_state.user_id:
            st.markdown("---")

            # Session info
            user = st.session_state.user_data
            st.markdown(f"""
            **{user.get('name')}**

            {user.get('domain')} • {user.get('experience_level')}
            """)

            st.divider()

            # Navigation
            if st.button("🏠 Home", use_container_width=True):
                st.session_state.current_module = None
                st.rerun()

            if st.session_state.get("current_module") == "proposal_generator":
                st.button("📝 Proposal Generator", use_container_width=True, disabled=True)
            else:
                if st.button("📝 Proposal Generator", use_container_width=True):
                    st.session_state.current_module = "proposal_generator"

            if st.session_state.get("current_module") == "rate_advisor":
                st.button("💰 Rate Advisor", use_container_width=True, disabled=True)
            else:
                if st.button("💰 Rate Advisor", use_container_width=True):
                    st.session_state.current_module = "rate_advisor"

            if st.session_state.get("current_module") == "contract_drafter":
                st.button("📋 Contract Drafter", use_container_width=True, disabled=True)
            else:
                if st.button("📋 Contract Drafter", use_container_width=True):
                    st.session_state.current_module = "contract_drafter"

            if st.session_state.get("current_module") == "profile_optimizer":
                st.button("🎯 Profile Optimizer", use_container_width=True, disabled=True)
            else:
                if st.button("🎯 Profile Optimizer", use_container_width=True):
                    st.session_state.current_module = "profile_optimizer"

            st.divider()

            if st.button("🚪 Sign Out", use_container_width=True):
                st.session_state.user_id = None
                st.session_state.user_data = None
                st.session_state.current_module = None
                st.session_state.session_counted = False
                st.session_state.signed_out = True
                st.rerun()

        st.divider()
        st.markdown("""
        ### 💡 About FreelanceFlow PK

        An AI-powered platform for Pakistani freelancers to:
        - Write better proposals
        - Set competitive rates
        - Create professional contracts
        - Optimize their profiles

        **Made with ❤️ for Pakistan's freelancers**
        """)

    # Main content
    if not st.session_state.user_id:
        show_onboarding()
    else:
        if not st.session_state.session_counted:
            increment_session_count(st.session_state.user_id)
            st.session_state.user_data = get_latest_user()
            st.session_state.session_counted = True

        current_module = st.session_state.get("current_module")

        if not current_module or current_module == "home":
            show_dashboard()
        elif current_module == "proposal_generator":
            proposal_generator.render()
        elif current_module == "rate_advisor":
            rate_advisor.render()
        elif current_module == "contract_drafter":
            contract_drafter.render()
        elif current_module == "profile_optimizer":
            profile_optimizer.render()

if __name__ == "__main__":
    main()
