"""
AI Helper - provider-safe LLM interactions for FreelanceFlow PK.

Supports Anthropic, Gemini, OpenRouter, and Groq using the keys already allowed by the
project. Every public function returns a normalized dictionary so Streamlit
modules can render reliably instead of scraping prose.
"""
import json
import re
import requests
from anthropic import Anthropic
from config import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_MODEL,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GROQ_API_KEY,
    GROQ_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
    RATE_RANGES,
)


class AIServiceError(RuntimeError):
    """Raised when no configured LLM provider can return a usable response."""


BANNED_PROPOSAL_PHRASES = [
    "i am interested",
    "i would love",
    "i am excited",
    "dear hiring manager",
    "perfect fit",
    "looking forward to hearing from you",
]

CONTRACT_FIELDS = {
    "parties",
    "scope_of_work",
    "deliverables_timeline",
    "payment_terms",
    "revision_policy",
    "intellectual_property",
    "dispute_resolution",
}


def _profile_context(user_profile):
    skills = user_profile.get("top_3_skills") or []
    platforms = user_profile.get("platforms_active") or []
    return {
        "name": user_profile.get("name", "Freelancer"),
        "domain": user_profile.get("domain", "Freelancing"),
        "experience_level": user_profile.get("experience_level", "Intermediate"),
        "current_rate_usd": user_profile.get("current_rate_usd", 15),
        "skills": ", ".join(skills),
        "platforms": ", ".join(platforms) or "Upwork/Fiverr",
        "language_preference": user_profile.get("language_preference", "English"),
    }


def _json_instruction(schema_description):
    return f"""
Return only valid JSON. Do not wrap it in markdown.
Use this exact shape:
{schema_description}
"""


def _extract_json(text):
    if not text:
        raise AIServiceError("Empty AI response.")

    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        raise


def _call_anthropic(prompt):
    if not ANTHROPIC_API_KEY:
        raise AIServiceError("Anthropic API key is not configured.")

    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=1600,
        temperature=0.3,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def _call_gemini(prompt):
    if not GEMINI_API_KEY:
        raise AIServiceError("Gemini API key is not configured.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    response = requests.post(
        url,
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 1600},
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _call_groq(prompt):
    if not GROQ_API_KEY:
        raise AIServiceError("Groq API key is not configured.")

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": GROQ_MODEL,
            "temperature": 0.3,
            "max_tokens": 1600,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def _call_openrouter(prompt):
    if not OPENROUTER_API_KEY:
        raise AIServiceError("OpenRouter API key is not configured.")

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8501",
            "X-Title": "FreelanceFlow PK",
        },
        json={
            "model": OPENROUTER_MODEL,
            "temperature": 0.3,
            "max_tokens": 1600,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def _call_llm_json(prompt):
    errors = []
    for provider_call in (_call_gemini, _call_openrouter, _call_anthropic, _call_groq):
        try:
            return _extract_json(provider_call(prompt))
        except Exception as exc:
            errors.append(f"{provider_call.__name__}: {exc}")

    raise AIServiceError("No configured AI provider succeeded. " + " | ".join(errors))


def _retry_json(prompt, validator, max_attempts=3):
    """Generate JSON and retry with validation feedback before returning."""
    validation_errors = []
    current_prompt = prompt
    for attempt in range(max_attempts):
        result = _call_llm_json(current_prompt)
        validation_errors = validator(result)
        if not validation_errors:
            return result

        current_prompt = (
            prompt
            + "\n\nThe previous JSON failed validation. Fix these issues and return ONLY corrected JSON:\n"
            + "\n".join(f"- {error}" for error in validation_errors)
        )

    raise AIServiceError("AI output failed validation after retries: " + "; ".join(validation_errors))


def _text_from_fields(result, fields):
    return " ".join(str(result.get(field, "")) for field in fields).strip()


def _contains_banned_phrase(text):
    lowered = text.lower()
    return any(phrase in lowered for phrase in BANNED_PROPOSAL_PHRASES)


def _extract_job_terms(job_description):
    stop_words = {
        "with", "from", "that", "this", "need", "needs", "should", "include",
        "already", "have", "first", "based", "clean", "using", "will", "your",
    }
    terms = []
    for token in re.findall(r"[A-Za-z][A-Za-z0-9+-]{3,}", job_description.lower()):
        if token not in stop_words and token not in terms:
            terms.append(token)
    return terms


def _validate_proposal_result(result, user_profile, job_description):
    errors = []
    required = {"opening", "body", "closing", "cta"}
    missing = required - set(result.keys())
    if missing:
        errors.append(f"Missing required fields: {sorted(missing)}")

    proposal_text = _text_from_fields(result, ("opening", "body", "closing", "cta"))
    if not proposal_text:
        errors.append("Proposal text is empty.")
    if len(proposal_text.split()) >= 180:
        errors.append("Proposal must be under 180 words.")
    if _contains_banned_phrase(proposal_text):
        errors.append("Proposal contains banned generic phrasing.")

    job_terms = _extract_job_terms(job_description)
    referenced_terms = [term for term in job_terms if term in proposal_text.lower()]
    if len(referenced_terms) < 2:
        errors.append("Proposal must reference at least 2 specific job-description details.")

    skills = [skill.lower() for skill in user_profile.get("top_3_skills", [])]
    if not any(skill and skill in proposal_text.lower() for skill in skills):
        errors.append("Proposal must connect job details to at least one user skill.")

    return errors


def _validate_rate_result(result, user_profile):
    errors = []
    required = {"minimum_rate", "recommended_rate", "maximum_rate", "pricing_strategy", "justification", "negotiation_tips", "risks"}
    missing = required - set(result.keys())
    if missing:
        errors.append(f"Missing required fields: {sorted(missing)}")

    try:
        min_rate = float(result.get("minimum_rate"))
        rec_rate = float(result.get("recommended_rate"))
        max_rate = float(result.get("maximum_rate"))
        current_rate = float(user_profile.get("current_rate_usd", 0))
    except (TypeError, ValueError):
        return errors + ["Rate fields must be numeric."]

    if rec_rate <= current_rate:
        errors.append("recommended_rate must be greater than current_rate.")
    if not min_rate <= rec_rate <= max_rate:
        errors.append("Rates must be ordered minimum_rate <= recommended_rate <= maximum_rate.")
    if min_rate <= 0 or max_rate > 300:
        errors.append("Rates must be realistic USD values.")
    if not isinstance(result.get("justification"), list) or not result.get("justification"):
        errors.append("justification must be a non-empty list.")
    if not isinstance(result.get("negotiation_tips"), list) or not result.get("negotiation_tips"):
        errors.append("negotiation_tips must be a non-empty list.")

    return errors


def _validate_contract_result(result):
    errors = []
    contract = result.get("contract")
    if not isinstance(contract, dict):
        return ["contract must be an object."]

    missing = CONTRACT_FIELDS - set(contract.keys())
    if missing:
        errors.append(f"Missing contract fields: {sorted(missing)}")
    empty = [field for field in CONTRACT_FIELDS if not str(contract.get(field, "")).strip()]
    if empty:
        errors.append(f"Empty contract fields: {sorted(empty)}")

    protection_text = " ".join(str(value) for value in contract.values()).lower()
    for marker in ("payment", "revision", "scope"):
        if marker not in protection_text:
            errors.append(f"Contract must include freelancer protection around {marker}.")

    return errors


def _validate_profile_result(result):
    errors = []
    required = {"optimized_title", "optimized_bio", "keyword_list", "improvement_notes"}
    missing = required - set(result.keys())
    if missing:
        errors.append(f"Missing required fields: {sorted(missing)}")

    if not str(result.get("optimized_title", "")).strip():
        errors.append("optimized_title cannot be empty.")
    if not str(result.get("optimized_bio", "")).strip():
        errors.append("optimized_bio cannot be empty.")

    keywords = result.get("keyword_list")
    if not isinstance(keywords, list) or len(keywords) < 5:
        errors.append("keyword_list must contain at least 5 items.")

    notes = result.get("improvement_notes")
    if not isinstance(notes, list) or len(notes) != 3:
        errors.append("improvement_notes must contain exactly 3 items.")

    return errors


def generate_proposal(user_profile, job_description):
    """Generate a personalized proposal as structured JSON."""
    profile = _profile_context(user_profile)
    tone_map = {
        "Beginner": "clear, eager, and credible without overclaiming",
        "Intermediate": "confident, practical, and delivery-focused",
        "Advanced": "strategic, specific, and consultative",
        "Expert": "authoritative, concise, and outcome-driven",
    }
    tone = tone_map.get(profile["experience_level"], "professional")

    prompt = f"""
You are generating a job proposal for a Pakistan-based freelancer.

Freelancer profile:
- Name: {profile["name"]}
- Domain: {profile["domain"]}
- Experience: {profile["experience_level"]}
- Skills: {profile["skills"]}
- Platforms: {profile["platforms"]}
- Rate: ${profile["current_rate_usd"]}/hour
- Preferred language: {profile["language_preference"]}

Job description:
{job_description}

STRICT RULES:
- DO NOT use generic phrases like "I am interested", "I would love to", "I am excited",
  "dear hiring manager", "perfect fit", or "looking forward to hearing from you".
- MUST reference at least 2 specific details from the job description.
- MUST connect those details to the freelancer's skills.
- Keep the total proposal under 180 words.
- Tone must match this experience level: {profile["experience_level"]}.
- Use a {tone} tone.

FAIL CONDITIONS:
- Generic opening or closing.
- No job-specific references.
- Missing connection between job details and freelancer skills.

Return ONLY JSON:
{{
  "opening": "string",
  "body": "string",
  "closing": "string",
  "cta": "string"
}}
"""
    return _retry_json(prompt, lambda result: _validate_proposal_result(result, user_profile, job_description))


def get_rate_advice(user_profile, job_type, client_budget="", market_context=""):
    """Get structured rate recommendations based on profile and market context."""
    profile = _profile_context(user_profile)
    fallback_range = RATE_RANGES.get(profile["experience_level"], RATE_RANGES["Intermediate"])

    prompt = f"""
You are a rate advisor for Pakistan-based freelancers selling on global platforms.

Freelancer profile:
- Domain: {profile["domain"]}
- Experience: {profile["experience_level"]}
- Skills: {profile["skills"]}
- Current rate: ${profile["current_rate_usd"]}/hour
- Job type: {job_type}
- Client budget: {client_budget or "Not provided"}

Market context from live search if available:
{market_context or "Live search unavailable. Use conservative platform-market assumptions."}

Recommend rates in USD. Account for Pakistani freelancer positioning, platform
competition, experience level, client budget, and value-based negotiation.
Use these local fallback anchors only if live context is weak:
min {fallback_range["min"]}, recommended {fallback_range["recommended"]}, max {fallback_range["max"]}.

FAIL CONDITIONS:
- recommended_rate is less than or equal to the freelancer's current rate.
- justification is missing or vague.
- negotiation_tips is missing.
- rates are not numeric or not ordered.

{_json_instruction('{"minimum_rate": number, "recommended_rate": number, "maximum_rate": number, "pricing_strategy": "string", "justification": ["string"], "negotiation_tips": ["string"], "risks": ["string"]}')}
"""
    return _retry_json(prompt, lambda result: _validate_rate_result(result, user_profile))


def draft_contract(project_details, user_profile):
    """Draft a professional contract as structured JSON."""
    profile = _profile_context(user_profile)

    prompt = f"""
Generate a freelance contract for a Pakistan-based freelancer working with a
local or international client. This is not legal advice; keep wording practical,
professional, balanced, and demo-ready.

Freelancer:
- Name: {profile["name"]}
- Domain: {profile["domain"]}

Project:
{json.dumps(project_details, indent=2)}

STRICT REQUIREMENTS:
You MUST include ALL sections:
1. Parties
2. Scope of Work
3. Deliverables & Timeline
4. Payment Terms
5. Revision Policy
6. Intellectual Property
7. Dispute Resolution

FAIL if any section is missing.
Each section must protect the freelancer through clear scope boundaries, payment
timing, revision limits, ownership transfer conditions, and dispute handling.

Return ONLY JSON:
{{
  "contract": {{
    "parties": "string",
    "scope_of_work": "string",
    "deliverables_timeline": "string",
    "payment_terms": "string",
    "revision_policy": "string",
    "intellectual_property": "string",
    "dispute_resolution": "string"
  }}
}}
"""
    return _retry_json(prompt, _validate_contract_result)


def optimize_profile(current_bio, domain, platform, user_profile=None):
    """Optimize a freelancer profile as structured JSON."""
    profile = _profile_context(user_profile or {})

    prompt = f"""
You optimize freelancer profiles for better search visibility and client trust.

Target platform: {platform}
Domain: {domain}
Experience: {profile["experience_level"]}
Skills: {profile["skills"]}
Current rate: ${profile["current_rate_usd"]}/hour
Current title/bio: {current_bio or "Generate from scratch using the profile context."}

STRICT RULES:
- optimized_title must be under 60 characters.
- optimized_bio must include a strong client-facing value proposition.
- keyword_list must contain at least 5 relevant platform search keywords.
- improvement_notes must contain EXACTLY 3 items.
- Avoid generic claims like "hardworking", "passionate", or "detail-oriented"
  unless tied to a concrete client outcome.

FAIL CONDITIONS:
- Missing any required field.
- Fewer than 5 keywords.
- improvement_notes count is not exactly 3.

{_json_instruction('{"optimized_title": "string", "optimized_bio": "string", "keyword_list": ["string"], "improvement_notes": ["string"]}')}
"""
    return _retry_json(prompt, _validate_profile_result)
