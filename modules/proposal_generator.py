"""
Module 1 - Proposal Generator for FreelanceFlow PK
"""
from html import escape
import streamlit as st
from utils.ai_helper import generate_proposal
from utils.search_helper import fetch_job_description
from database import save_proposal, get_past_proposals


def _render_proposal_result(result):
    sections = [
        ("Opening", result.get("opening", "")),
        ("Body", result.get("body", "")),
        ("Closing", result.get("closing", "")),
        ("CTA", result.get("cta", "")),
    ]
    for label, text in sections:
        if not text:
            continue
        strength_class = " ff-panel-strong" if label == "CTA" else ""
        st.markdown(
            f"""
            <div class="ff-panel{strength_class}">
                <div class="ff-section-label">{escape(label)}</div>
                <div class="ff-result-text">{escape(text)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render():
    """Render Proposal Generator module."""
    st.header("Proposal Generator")
    st.markdown("Transform job descriptions into compelling, personalized proposals that stand out.")

    if "proposal_job_description" not in st.session_state:
        st.session_state.proposal_job_description = ""

    input_method = st.radio(
        "How would you like to provide the job description?",
        ["Paste Job Description", "Provide URL", "View Past Proposals"],
        horizontal=True,
    )

    if input_method == "Paste Job Description":
        st.session_state.proposal_job_description = st.text_area(
            "Paste the job description here:",
            height=220,
            value=st.session_state.proposal_job_description,
            placeholder="Copy and paste the complete job description from Upwork/Fiverr...",
        )

    elif input_method == "Provide URL":
        job_url = st.text_input("Enter the job posting URL:", placeholder="https://www.upwork.com/jobs/...")

        if st.button("Fetch Job Description"):
            if not job_url:
                st.error("Please enter a job URL first.")
            else:
                with st.spinner("Fetching job description..."):
                    st.session_state.proposal_job_description = fetch_job_description(job_url)
                st.success("Job context fetched.")

        if st.session_state.proposal_job_description:
            st.text_area(
                "Job Description:",
                value=st.session_state.proposal_job_description,
                height=160,
                disabled=True,
            )

    else:
        st.subheader("Your Past Proposals")
        past_proposals = get_past_proposals(st.session_state.get("user_id"))
        if past_proposals:
            for i, proposal in enumerate(past_proposals, 1):
                with st.expander(f"Proposal {i} - {proposal.get('created_at', 'Unknown date')}"):
                    st.write(proposal.get("text"))
        else:
            st.info("No past proposals yet. Generate your first one!")
        return

    custom_notes = st.text_area(
        "Any custom notes or additional context? (optional)",
        height=100,
        placeholder="E.g., focus on React expertise or emphasize quick turnaround.",
    )

    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button("Generate Proposal", use_container_width=True, type="primary"):
            job_description = st.session_state.proposal_job_description.strip()
            if not job_description:
                st.error("Please provide a job description first.")
            else:
                with st.spinner("Generating personalized proposal..."):
                    try:
                        full_context = job_description
                        if custom_notes:
                            full_context += f"\n\nCustom notes: {custom_notes}"

                        result = generate_proposal(st.session_state.get("user_data"), full_context)
                        proposal_parts = [
                            result.get("opening", ""),
                            result.get("body", ""),
                            result.get("closing", ""),
                            result.get("cta", ""),
                        ]
                        proposal = "\n\n".join(part.strip() for part in proposal_parts if part and part.strip())
                        if not proposal and result.get("proposal"):
                            proposal = result.get("proposal", "").strip()
                        if not proposal:
                            raise ValueError("AI response did not include a proposal.")

                        save_proposal(st.session_state.get("user_id"), proposal)

                        st.success("Proposal generated successfully.")
                        st.markdown("### Your Proposal:")
                        _render_proposal_result(result)

                        st.markdown('<div class="ff-action-row"></div>', unsafe_allow_html=True)
                        st.download_button(
                            label="Download as Text",
                            data=proposal,
                            file_name="proposal.txt",
                            mime="text/plain",
                        )
                    except Exception as e:
                        st.error(f"Error generating proposal: {str(e)}")

    with col2:
        if st.button("Clear", use_container_width=True):
            st.session_state.proposal_job_description = ""
            st.rerun()

    with col3:
        if st.button("Copy to Clipboard", use_container_width=True):
            st.info("Select the proposal text above and copy it.")
