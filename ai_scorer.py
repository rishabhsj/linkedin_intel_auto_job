##> ------ Rishabh Jain : rishabhsj - Feature (AI Job-Match Scorer) ------
'''
modules/ai_scorer.py
Scores each job posting against the candidate profile using OpenAI before applying.
Returns a 0-100 integer score. Jobs below the configured threshold are skipped.
'''

import re

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def build_candidate_profile(personals_dict: dict) -> str:
    '''
    Builds a plain-text candidate profile string from the personals config values.
    Used as context for the AI scorer prompt.
    - `personals_dict`: dict with keys matching config/personals.py fields
    '''
    lines = []
    for label, key in [
        ("Name", "name"), ("Current Role", "current_role"),
        ("Years of Experience", "experience_years"), ("Education", "education"),
        ("Preferred Roles", "preferred_roles"), ("Summary", "profile_summary"),
    ]:
        val = personals_dict.get(key)
        if val:
            lines.append(f"{label}: {val}")
    skills = personals_dict.get("skills")
    if skills:
        if isinstance(skills, list):
            skills = ", ".join(skills)
        lines.append(f"Key Skills: {skills}")
    return "\n".join(lines) if lines else "Candidate profile not configured."


def score_job_match(
    job_title: str,
    job_description: str,
    company_name: str,
    candidate_profile: str,
    openai_api_key: str,
    model: str = "gpt-4o-mini"
) -> int | None:
    '''
    Calls OpenAI to score how well a job matches the candidate profile.
    Returns integer 0-100, or None if the call fails or key is missing.
    - `job_description` is truncated to 2000 chars internally to reduce token cost
    - `model`: gpt-4o-mini is recommended — fast, cheap, accurate enough for scoring
    '''
    if not OPENAI_AVAILABLE:
        print("[AI Scorer] openai package not installed. Run: pip install openai")
        return None
    if not openai_api_key or openai_api_key.strip() in ("", "YOUR_OPENAI_KEY"):
        return None

    desc = (job_description[:2000] + "...") if len(job_description) > 2000 else job_description

    prompt = f"""You are a senior career advisor. Score this job match for the candidate on a scale of 0-100.

CANDIDATE PROFILE:
{candidate_profile}

JOB POSTING:
Title: {job_title}
Company: {company_name}
Description:
{desc}

SCORING GUIDE:
90-100 = Excellent fit (strong skills/experience alignment, right seniority)
70-89  = Good fit (most key requirements met)
50-69  = Partial fit (relevant background but missing some requirements)
30-49  = Weak fit (limited alignment)
0-29   = Poor fit (wrong domain or level)

Reply with ONLY a single integer number between 0 and 100. Nothing else."""

    try:
        client = OpenAI(api_key=openai_api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=5,
            temperature=0
        )
        text = response.choices[0].message.content.strip()
        match = re.search(r'\d+', text)
        if match:
            return max(0, min(100, int(match.group())))
        return None
    except Exception as e:
        print(f"[AI Scorer] OpenAI call failed: {e}")
        return None


def should_apply(score: int | None, threshold: int, enabled: bool) -> tuple[bool, str]:
    '''
    Determines whether to proceed with an application based on AI score.
    Returns (proceed: bool, reason: str).
    - `score`: integer 0-100 or None
    - `threshold`: minimum score from config/settings.py
    - `enabled`: ai_scoring_enabled flag from config/settings.py
    '''
    if not enabled:
        return True, "AI scoring disabled"
    if score is None:
        return True, "AI score unavailable — applying anyway"
    if score >= threshold:
        return True, f"AI score {score}/100 ≥ threshold {threshold}"
    return False, f"AI score {score}/100 < threshold {threshold} — skipping"

##<
