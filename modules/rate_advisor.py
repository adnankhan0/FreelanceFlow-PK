"""
Module 2 - Rate Advisor for FreelanceFlow PK
"""
from html import escape
import streamlit as st
from utils.ai_helper import get_rate_advice
from utils.search_helper import search_market_rates
from database import update_user


def _render_list_panel(title, items, strong=False):
    if not items:
        return
    item_html = "".join(f"<li>{escape(str(item))}</li>" for item in items)
    strength_class = " ff-panel-strong" if strong else ""
    st.markdown(
        f"""
        <div class="ff-panel{strength_class}">
            <div class="ff-section-label">{escape(title)}</div>
            <ul class="ff-result-text">{item_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render():
    """Render Rate Advisor module."""
    st.header("Rate Advisor")
    st.markdown("Get competitive rate recommendations based on your experience, skills, and market context.")

    job_type = st.radio(
        "What type of job is this?",
        ["Hourly Rate", "Fixed Price Project"],
        horizontal=True,
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        client_budget = st.text_input("Client's Budget (optional):", placeholder="e.g., $500-$1000")

    with col2:
        if st.button("Analyze Market", use_container_width=True):
            with st.spinner("Analyzing current market rates..."):
                market_info = search_market_rates(
                    st.session_state.get("user_data", {}).get("domain"),
                    st.session_state.get("user_data", {}).get("experience_level"),
                )
                st.session_state.market_rate_context = market_info
                if market_info:
                    st.info(f"Market Context:\n{market_info}")
                else:
                    st.warning("Live market search is unavailable. Using profile-based fallback anchors.")

    if st.button("Get Rate Recommendation", use_container_width=True, type="primary"):
        with st.spinner("Generating rate advice..."):
            try:
                advice = get_rate_advice(
                    st.session_state.get("user_data"),
                    job_type,
                    client_budget=client_budget,
                    market_context=st.session_state.get("market_rate_context", ""),
                )

                min_rate = float(advice.get("minimum_rate", 0))
                rec_rate = float(advice.get("recommended_rate", 0))
                max_rate = float(advice.get("maximum_rate", 0))

                st.success("Rate advice generated.")
                st.markdown("### Rate Band:")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Minimum", f"${min_rate:.2f}")
                with col2:
                    st.metric("Recommended", f"${rec_rate:.2f}")
                with col3:
                    st.metric("Maximum", f"${max_rate:.2f}")

                if rec_rate:
                    update_user(st.session_state.get("user_id"), {"last_used_rate": rec_rate})
                    st.session_state.user_data["last_used_rate"] = rec_rate

                st.markdown(
                    f"""
                    <div class="ff-panel ff-panel-strong">
                        <div class="ff-section-label">Pricing Strategy</div>
                        <div class="ff-result-text">{escape(str(advice.get('pricing_strategy', '')))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                _render_list_panel("Justification", advice.get("justification", []))
                _render_list_panel("Negotiation Tips", advice.get("negotiation_tips", []), strong=True)
                _render_list_panel("Risks", advice.get("risks", []))

            except Exception as e:
                st.error(f"Error generating rate advice: {str(e)}")

    st.divider()
    st.subheader("Your Rate Profile")
    user_data = st.session_state.get("user_data", {})

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Current Rate", f"${user_data.get('current_rate_usd', 'N/A')}/hour")
    with col2:
        st.metric("Last Used Rate", f"${user_data.get('last_used_rate', 'N/A')}/hour")
    with col3:
        st.metric("Experience Level", user_data.get("experience_level", "N/A"))

    if st.button("Update My Current Rate", use_container_width=True):
        st.session_state.show_rate_update = True

    if st.session_state.get("show_rate_update"):
        new_rate = st.number_input(
            "Enter your new hourly rate (USD):",
            min_value=0.0,
            step=1.0,
            value=float(user_data.get("current_rate_usd", 0)),
        )

        if st.button("Save Rate"):
            update_user(st.session_state.get("user_id"), {"current_rate_usd": new_rate})
            st.session_state.user_data["current_rate_usd"] = new_rate
            st.session_state.show_rate_update = False
            st.success(f"Rate updated to ${new_rate}/hour.")
            st.rerun()
