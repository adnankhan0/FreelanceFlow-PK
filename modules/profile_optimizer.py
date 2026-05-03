"""
Module 4 - Profile Optimizer for FreelanceFlow PK
"""
from html import escape
import streamlit as st
from utils.ai_helper import optimize_profile


def _optimization_to_text(optimization):
    lines = [
        f"Optimized Title: {optimization.get('optimized_title', '')}",
        f"Optimized Bio: {optimization.get('optimized_bio', '')}",
        "",
        "Keyword List:",
        ", ".join(optimization.get("keyword_list", [])),
        "",
        "Improvement Notes:",
        "\n".join(f"- {item}" for item in optimization.get("improvement_notes", [])),
    ]
    return "\n".join(lines)


def _render_keyword_chips(keywords):
    chips = "".join(f'<span class="ff-chip">{escape(str(keyword))}</span>' for keyword in keywords)
    st.markdown(chips, unsafe_allow_html=True)


def _render_improvement_notes(notes):
    for index, item in enumerate(notes, 1):
        st.markdown(
            f"""
            <div class="ff-panel">
                <div class="ff-section-label">Note {index}</div>
                <div class="ff-result-text">{escape(str(item))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render():
    """Render Profile Optimizer module."""
    st.header("Profile Optimizer")
    st.markdown("Optimize your Upwork/Fiverr profile to attract more clients and higher-paying projects.")

    user_data = st.session_state.get("user_data", {})
    col1, col2 = st.columns([1, 1])

    with col1:
        platform = st.selectbox("Which platform are you optimizing?", ["Upwork", "Fiverr", "Freelancer", "Multiple"])
    with col2:
        domain = st.text_input(
            "Your Domain/Expertise:",
            value=user_data.get("domain", ""),
            placeholder="e.g., Web Development, UI/UX Design",
        )

    st.divider()
    profile_option = st.radio(
        "What would you like to do?",
        ["Optimize Existing Title & Bio", "Generate from Scratch"],
        horizontal=True,
    )

    current_bio = None
    if profile_option == "Optimize Existing Title & Bio":
        st.subheader("Your Current Profile")
        col1, col2 = st.columns([1, 1])
        with col1:
            current_title = st.text_input(
                "Your Current Title (60 chars max):",
                placeholder="e.g., Full Stack Web Developer",
            )
        with col2:
            st.number_input(
                "Your Current Rate (USD/hour):",
                value=float(user_data.get("current_rate_usd", 0)),
                min_value=0.0,
            )

        current_description = st.text_area(
            "Your Current Bio/Description:",
            height=100,
            placeholder="Your current profile description or tagline...",
        )
        current_bio = f"Title: {current_title}\nBio: {current_description}"
    else:
        st.info("We'll generate a profile from scratch based on your expertise and experience level.")

    st.divider()

    if st.button("Optimize My Profile", use_container_width=True, type="primary"):
        if not domain:
            st.error("Please enter your domain/expertise.")
        else:
            with st.spinner("Optimizing your profile..."):
                try:
                    optimization = optimize_profile(
                        current_bio,
                        domain,
                        platform,
                        user_profile=user_data,
                    )

                    st.success("Profile optimization complete.")
                    st.markdown("### Optimization Results:")
                    st.markdown(
                        f"""
                        <div class="ff-panel ff-panel-strong">
                            <div class="ff-section-label">Optimized Title</div>
                            <div class="ff-result-text"><strong>{escape(str(optimization.get('optimized_title', '')))}</strong></div>
                        </div>
                        <div class="ff-panel">
                            <div class="ff-section-label">Optimized Bio</div>
                            <div class="ff-result-text">{escape(str(optimization.get('optimized_bio', '')))}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    if optimization.get("keyword_list"):
                        st.markdown("### Keywords:")
                        _render_keyword_chips(optimization["keyword_list"])

                    if optimization.get("improvement_notes"):
                        st.markdown("### Improvement Notes:")
                        _render_improvement_notes(optimization["improvement_notes"])

                    st.markdown('<div class="ff-action-row"></div>', unsafe_allow_html=True)
                    st.download_button(
                        label="Download Optimization Guide",
                        data=_optimization_to_text(optimization),
                        file_name=f"profile_optimization_{domain.replace(' ', '_')}.txt",
                        mime="text/plain",
                    )
                except Exception as e:
                    st.error(f"Error optimizing profile: {str(e)}")

    st.divider()
    st.markdown("### Profile Optimization Tips:")
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(
            """
            **For Upwork:**
            - Use keywords your clients search for
            - Highlight your unique value proposition
            - Include certifications and badges
            - Keep hourly rate competitive
            """
        )
    with col2:
        st.markdown(
            """
            **For Fiverr:**
            - Use descriptive gig titles
            - Add rich keywords in description
            - Use portfolio images effectively
            - Price competitively for market
            """
        )

    st.info(
        f"**Current Profile:**\n\n"
        f"- Domain: {user_data.get('domain', 'N/A')}\n"
        f"- Rate: ${user_data.get('current_rate_usd', 'N/A')}/hour\n"
        f"- Experience: {user_data.get('experience_level', 'N/A')}"
    )
