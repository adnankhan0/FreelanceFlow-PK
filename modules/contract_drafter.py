"""
Module 3 - Contract Drafter for FreelanceFlow PK
"""
from html import escape
import streamlit as st
from utils.ai_helper import draft_contract
from docx import Document
from io import BytesIO
from datetime import datetime


def _contract_to_markdown(contract, fallback_title):
    section_labels = {
        "parties": "Parties",
        "scope_of_work": "Scope of Work",
        "deliverables_timeline": "Deliverables & Timeline",
        "payment_terms": "Payment Terms",
        "revision_policy": "Revision Policy",
        "intellectual_property": "Intellectual Property",
        "dispute_resolution": "Dispute Resolution",
    }
    contract_body = contract.get("contract", contract)
    text = f"# {fallback_title}\n\n"
    for key, label in section_labels.items():
        text += f"## {label}\n{contract_body.get(key, '')}\n\n"
    return text.strip()


def _render_contract_preview(contract):
    section_labels = {
        "parties": "Parties",
        "scope_of_work": "Scope of Work",
        "deliverables_timeline": "Deliverables & Timeline",
        "payment_terms": "Payment Terms",
        "revision_policy": "Revision Policy",
        "intellectual_property": "Intellectual Property",
        "dispute_resolution": "Dispute Resolution",
    }
    default_expanded = {"parties", "scope_of_work", "deliverables_timeline", "payment_terms", "revision_policy"}
    contract_body = contract.get("contract", contract)

    for key, label in section_labels.items():
        body = contract_body.get(key, "")
        with st.expander(label, expanded=key in default_expanded):
            st.markdown(
                f'<div class="ff-result-text">{escape(str(body))}</div>',
                unsafe_allow_html=True,
            )


def render():
    """Render Contract Drafter module."""
    st.header("Contract Drafter")
    st.markdown("Generate professional, fair contracts for your freelance projects in seconds.")

    st.subheader("Project Details")
    col1, col2 = st.columns([1, 1])

    with col1:
        project_title = st.text_input("Project Title:", placeholder="e.g., E-commerce Website Development")
    with col2:
        project_type = st.selectbox(
            "Project Type:",
            ["Web Development", "App Development", "Design", "Content Writing", "Consulting", "Other"],
        )

    project_description = st.text_area(
        "Project Description:",
        height=120,
        placeholder="Brief description of what needs to be delivered...",
    )

    st.divider()
    st.subheader("Payment & Terms")

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        rate_type = st.selectbox("Rate Type:", ["Hourly", "Fixed Price"])
    with col2:
        agreed_rate = st.number_input(
            "Agreed Rate (USD):",
            min_value=0.0,
            step=100.0,
            value=float(st.session_state.get("user_data", {}).get("current_rate_usd", 0)),
        )
    with col3:
        if rate_type == "Hourly":
            estimated_hours = st.number_input("Estimated Hours:", min_value=1, step=1, value=40)
            total_value = agreed_rate * estimated_hours
        else:
            estimated_hours = None
            total_value = agreed_rate

    col1, col2 = st.columns([1, 1])
    with col1:
        payment_terms = st.selectbox(
            "Payment Terms:",
            [
                "50% upfront, 50% on completion",
                "30% upfront, 70% on completion",
                "Full payment upfront",
                "Full payment on completion",
                "Milestone-based payments",
                "Custom",
            ],
        )
    with col2:
        revision_count = st.number_input("Number of Revisions Included:", min_value=0, step=1, value=2)

    col1, col2 = st.columns([1, 1])
    with col1:
        start_date = st.date_input("Project Start Date:", value=datetime.now())
    with col2:
        duration_days = st.number_input("Project Duration (days):", min_value=1, step=1, value=30)

    st.divider()
    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button("Generate Contract", use_container_width=True, type="primary"):
            if not project_title or not project_description:
                st.error("Please fill in project title and description.")
            else:
                with st.spinner("Generating professional contract..."):
                    try:
                        project_details = {
                            "title": project_title,
                            "description": project_description,
                            "type": project_type,
                            "rate": agreed_rate,
                            "rate_type": rate_type,
                            "estimated_hours": estimated_hours,
                            "total_value": total_value,
                            "payment_terms": payment_terms,
                            "revision_count": revision_count,
                            "start_date": start_date.isoformat(),
                            "duration_days": duration_days,
                        }

                        contract = draft_contract(project_details, st.session_state.get("user_data"))
                        contract_text = _contract_to_markdown(contract, project_title)

                        st.success("Contract generated successfully.")
                        st.markdown("### Your Contract:")
                        _render_contract_preview(contract)

                        st.info(
                            f"**Contract Value:** ${total_value:,.2f} USD\n\n"
                            f"**Duration:** {duration_days} days\n\n"
                            f"**Payment Terms:** {payment_terms}"
                        )

                        st.markdown("### Download Contract:")
                        st.markdown('<div class="ff-action-row"></div>', unsafe_allow_html=True)
                        col1, col2 = st.columns(2)
                        with col1:
                            st.download_button(
                                label="Download as Text",
                                data=contract_text,
                                file_name=f"contract_{project_title.replace(' ', '_')}.txt",
                                mime="text/plain",
                            )
                        with col2:
                            doc = Document()
                            doc.add_heading(f"Contract: {project_title}", 0)
                            for line in contract_text.splitlines():
                                doc.add_paragraph(line)
                            docx_buffer = BytesIO()
                            doc.save(docx_buffer)
                            docx_buffer.seek(0)
                            st.download_button(
                                label="Download as Word",
                                data=docx_buffer.getvalue(),
                                file_name=f"contract_{project_title.replace(' ', '_')}.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            )
                    except Exception as e:
                        st.error(f"Error generating contract: {str(e)}")

    with col2:
        if st.button("Clear Form", use_container_width=True):
            st.rerun()
