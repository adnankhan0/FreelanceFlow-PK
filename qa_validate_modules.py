"""
QA validation runner for FreelanceFlow PK AI modules.

Runs one deterministic-ish live test per module and validates the structured
JSON returned by utils.ai_helper. This file intentionally does not print API
keys or environment values.
"""
import json
import re

from utils.ai_helper import (
    draft_contract,
    generate_proposal,
    get_rate_advice,
    optimize_profile,
)


USER_PROFILE = {
    "name": "Ayesha Khan",
    "domain": "React and Django full-stack development",
    "experience_level": "Intermediate",
    "current_rate_usd": 18,
    "platforms_active": ["Upwork", "Fiverr"],
    "top_3_skills": ["React", "Django REST Framework", "PostgreSQL"],
    "language_preference": "English",
}

JOB_DESCRIPTION = """
We need a developer to build a responsive dashboard for a Lahore-based logistics
startup. The app should include role-based login, shipment tracking, CSV import,
PostgreSQL reporting tables, and a clean React UI. We already have wireframes in
Figma and need the first milestone delivered in 10 days.
"""

PROJECT_DETAILS = {
    "title": "Logistics Dashboard MVP",
    "description": "Responsive React/Django dashboard with role-based login, shipment tracking, CSV import, reporting tables, and deployment support.",
    "type": "Web Development",
    "rate": 1200,
    "rate_type": "Fixed Price",
    "estimated_hours": None,
    "total_value": 1200,
    "payment_terms": "50% upfront, 50% on completion",
    "revision_count": 2,
    "start_date": "2026-05-04",
    "duration_days": 20,
}


def has_generic_phrase(text):
    phrases = [
        "i am writing to express my interest",
        "dear hiring manager",
        "i am a perfect fit",
        "i can do this job",
        "looking forward to hearing from you",
    ]
    lowered = text.lower()
    return any(phrase in lowered for phrase in phrases)


def module_report(module_name, status, issues, suggestions):
    return {
        "module_name": module_name,
        "status": status,
        "issues": issues,
        "suggestions": suggestions,
    }


def validate_proposal():
    issues = []
    suggestions = []
    expected_fields = {"opening", "body", "closing", "cta"}

    try:
        result = generate_proposal(USER_PROFILE, JOB_DESCRIPTION)
    except Exception as exc:
        return module_report("Proposal Generator", "FAIL", [f"API/runtime failure: {exc}"], ["Fix provider configuration or retry handling."])

    missing = expected_fields - result.keys()
    if missing:
        issues.append(f"Missing fields: {sorted(missing)}")

    proposal = "\n\n".join(
        str(result.get(field, "")).strip() for field in ("opening", "body", "closing", "cta") if result.get(field)
    )

    if not isinstance(proposal, str) or len(proposal.split()) < 40:
        issues.append("Proposal is too short or not a string.")
    if len(proposal.split()) >= 180:
        issues.append("Proposal is not under 180 words.")
    if has_generic_phrase(proposal):
        issues.append("Proposal includes generic proposal phrasing.")

    job_markers = ["dashboard", "logistics", "role-based", "shipment", "csv", "postgresql", "figma", "10 days"]
    referenced = sum(1 for marker in job_markers if marker in proposal.lower())
    if referenced < 2:
        issues.append("Proposal content does not clearly reference at least 2 details from the test job.")

    if "intermediate" in proposal.lower() and "expert" in proposal.lower():
        issues.append("Tone may overclaim expertise for an intermediate profile.")

    if issues:
        suggestions.append("Strengthen prompt constraints around concrete job-detail references and non-generic openings.")
    return module_report("Proposal Generator", "FAIL" if issues else "PASS", issues, suggestions)


def validate_rate():
    issues = []
    suggestions = []
    expected_fields = {"minimum_rate", "recommended_rate", "maximum_rate", "pricing_strategy", "justification", "negotiation_tips", "risks"}

    try:
        result = get_rate_advice(
            USER_PROFILE,
            "Hourly Rate",
            client_budget="$20-$35/hour",
            market_context="React Django freelancers with intermediate experience commonly quote $20-$35/hour for dashboard MVP work.",
        )
    except Exception as exc:
        return module_report("Rate Advisor", "FAIL", [f"API/runtime failure: {exc}"], ["Fix provider configuration or retry handling."])

    missing = expected_fields - result.keys()
    if missing:
        issues.append(f"Missing fields: {sorted(missing)}")

    try:
        min_rate = float(result.get("minimum_rate"))
        rec_rate = float(result.get("recommended_rate"))
        max_rate = float(result.get("maximum_rate"))
    except (TypeError, ValueError):
        issues.append("Rate fields are not numeric.")
        min_rate = rec_rate = max_rate = 0

    if rec_rate <= USER_PROFILE["current_rate_usd"]:
        issues.append("recommended_rate is not greater than current_rate.")
    if not (min_rate <= rec_rate <= max_rate):
        issues.append("Rate band is not ordered as minimum <= recommended <= maximum.")
    if not (15 <= min_rate <= 40 and 18 < rec_rate <= 55 and rec_rate <= max_rate <= 75):
        issues.append("Rate values are outside realistic bounds for the test profile.")
    if not result.get("justification") or not isinstance(result.get("justification"), list):
        issues.append("Missing justification list.")
    if not result.get("negotiation_tips") or not isinstance(result.get("negotiation_tips"), list):
        issues.append("Missing negotiation tips list.")

    if issues:
        suggestions.append("Clamp or post-validate rate bands against profile level and current rate before rendering.")
    return module_report("Rate Advisor", "FAIL" if issues else "PASS", issues, suggestions)


def validate_contract():
    issues = []
    suggestions = []
    expected_fields = {"contract"}
    required_contract_fields = {
        "parties",
        "scope_of_work",
        "deliverables_timeline",
        "payment_terms",
        "revision_policy",
        "intellectual_property",
        "dispute_resolution",
    }

    try:
        result = draft_contract(PROJECT_DETAILS, USER_PROFILE)
    except Exception as exc:
        return module_report("Contract Drafter", "FAIL", [f"API/runtime failure: {exc}"], ["Fix provider configuration or retry handling."])

    missing = expected_fields - result.keys()
    if missing:
        issues.append(f"Missing fields: {sorted(missing)}")

    contract = result.get("contract", {})
    if not isinstance(contract, dict):
        issues.append("Contract field is not an object.")
        contract = {}

    missing_contract_fields = required_contract_fields - contract.keys()
    if missing_contract_fields:
        issues.append(f"Contract missing required fields: {sorted(missing_contract_fields)}")

    empty_contract_fields = [key for key in required_contract_fields if not str(contract.get(key, "")).strip()]
    if empty_contract_fields:
        issues.append(f"Contract has empty required fields: {sorted(empty_contract_fields)}")

    freelancer_protection_markers = ["upfront", "late", "revision", "scope", "payment", "acceptance"]
    headings_and_body = " ".join(str(value) for value in contract.values()).lower()
    protection_hits = sum(1 for marker in freelancer_protection_markers if marker in headings_and_body)
    if protection_hits < 4:
        issues.append("Contract does not strongly protect freelancer payment/scope/revision interests.")

    if issues:
        suggestions.append("Keep exact contract schema and add post-generation checks for all seven required fields.")
    return module_report("Contract Drafter", "FAIL" if issues else "PASS", issues, suggestions)


def validate_profile():
    issues = []
    suggestions = []
    expected_fields = {"optimized_title", "optimized_bio", "keyword_list", "improvement_notes"}

    try:
        result = optimize_profile(
            "React developer building dashboards and APIs.",
            USER_PROFILE["domain"],
            "Upwork",
            user_profile=USER_PROFILE,
        )
    except Exception as exc:
        return module_report("Profile Optimizer", "FAIL", [f"API/runtime failure: {exc}"], ["Fix provider configuration or retry handling."])

    missing = expected_fields - result.keys()
    if missing:
        issues.append(f"Missing fields: {sorted(missing)}")

    combined_bio = result.get("optimized_bio", "").lower()
    value_markers = ["dashboard", "api", "react", "django", "business", "delivery", "reporting", "performance"]
    if sum(1 for marker in value_markers if marker in combined_bio) < 2:
        issues.append("Profile does not include a strong domain-specific value proposition.")

    keywords = result.get("keyword_list", [])
    if not isinstance(keywords, list) or len(keywords) < 5:
        issues.append("Profile has fewer than 5 keywords.")

    notes = result.get("improvement_notes", [])
    if not isinstance(notes, list) or len(notes) != 3:
        issues.append("Profile does not include exactly 3 improvement notes.")

    if issues:
        suggestions.append("Enforce exact count for improvement_notes and include measurable client outcome language.")
    return module_report("Profile Optimizer", "FAIL" if issues else "PASS", issues, suggestions)


def main():
    reports = [
        validate_proposal(),
        validate_rate(),
        validate_contract(),
        validate_profile(),
    ]
    print(json.dumps({"combined_report": reports}, indent=2))


if __name__ == "__main__":
    main()
