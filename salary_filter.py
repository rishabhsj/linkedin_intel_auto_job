##> ------ Rishabh Jain : rishabhsj - Feature (Salary Intelligence Filter) ------
'''
modules/salary_filter.py
Extracts salary information from job posting text using regex patterns,
normalises to annual figures, and checks against the configured range.
'''

import re


SALARY_RANGE_RE = [
    # £40,000 - £60,000  |  $80k–$120k  |  €50,000 to €70,000
    r'[\$£€₹]\s*(\d[\d,]*\.?\d*)\s*[kK]?\s*[-–—to]+\s*[\$£€₹]?\s*(\d[\d,]*\.?\d*)\s*[kK]?',
    # USD 40000 to 60000
    r'(?:USD|GBP|EUR|INR|CAD)\s*(\d[\d,]*)\s*[kK]?\s*[-–—to]+\s*(\d[\d,]*)\s*[kK]?',
    # up to £80,000  |  up to $100k
    r'up\s+to\s+[\$£€₹]?\s*(\d[\d,]*\.?\d*)\s*[kK]?',
    # from £50,000
    r'from\s+[\$£€₹]?\s*(\d[\d,]*\.?\d*)\s*[kK]?',
    # 40000 - 60000 (plain numbers near salary keyword context)
    r'\b(\d{4,6})\s*[-–]\s*(\d{4,6})\b',
]

PERIOD_RE = {
    'hourly':  r'\b(?:per\s*hour|/\s*hr?|hourly|p\.?h\.?)\b',
    'daily':   r'\b(?:per\s*day|/\s*day|daily|p\.?d\.?)\b',
    'monthly': r'\b(?:per\s*month|/\s*month|monthly|p\.?m\.?)\b',
    'annual':  r'\b(?:per\s*(?:year|annum)|/\s*year|annual(?:ly)?|yearly|p\.?a\.?)\b',
}

ANNUAL_MULTIPLIER = {'hourly': 2080, 'daily': 260, 'monthly': 12, 'annual': 1}


def _parse_number(s: str, text_has_k: bool = False) -> float | None:
    '''
    Converts a salary string like "80,000", "80.5", or "80" (with k context) to float.
    Returns None if parsing fails.
    '''
    s = s.replace(",", "").strip()
    try:
        val = float(s)
        if val < 1000 and text_has_k:
            val *= 1000
        return val
    except ValueError:
        return None


def extract_salary(text: str) -> dict | None:
    '''
    Scans job description text for salary information.
    Returns a dict: {min, max, period, annual_min, annual_max, raw_text}
    Returns None if no salary information is found.
    '''
    if not text:
        return None

    tl = text.lower()
    has_k = bool(re.search(r'\d\s*[kK]\b', text))

    # Detect pay period (default annual)
    period = 'annual'
    for p_name, p_re in PERIOD_RE.items():
        if re.search(p_re, tl):
            period = p_name
            break

    mult = ANNUAL_MULTIPLIER[period]

    for pattern in SALARY_RANGE_RE:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if not matches:
            continue
        match = matches[0]

        if isinstance(match, tuple) and len(match) == 2 and match[0] and match[1]:
            lo = _parse_number(match[0], has_k)
            hi = _parse_number(match[1], has_k)
            if lo and hi and hi > lo:
                return {
                    "min": lo, "max": hi, "period": period,
                    "annual_min": lo * mult, "annual_max": hi * mult,
                    "raw_text": f"{lo:,.0f}–{hi:,.0f} {period}"
                }

        elif isinstance(match, str) and match:
            val = _parse_number(match, has_k)
            if val:
                return {
                    "min": None, "max": val, "period": period,
                    "annual_min": None, "annual_max": val * mult,
                    "raw_text": f"up to {val:,.0f} {period}"
                }

    return None


def is_salary_in_range(
    salary_data: dict | None,
    min_salary: int,
    max_salary: int,
    enabled: bool
) -> tuple[bool, str]:
    '''
    Checks if a job's extracted salary falls within the configured range.
    Returns (passes: bool, reason: str).
    - `min_salary`: minimum annual salary from config/settings.py
    - `max_salary`: maximum annual salary; -1 means no upper limit
    - `enabled`: enable_salary_filter flag from config/settings.py
    If no salary info is found, the job always passes (we don't want to miss unlisted-salary roles).
    '''
    if not enabled:
        return True, "Salary filter disabled"
    if salary_data is None:
        return True, "No salary found in posting — applying anyway"

    annual_min = salary_data.get("annual_min")
    annual_max = salary_data.get("annual_max")
    raw = salary_data.get("raw_text", "unknown")

    job_low = annual_min if annual_min else annual_max
    job_high = annual_max if annual_max else annual_min

    if job_high is not None and job_high < min_salary:
        return False, f"Salary too low: {raw} (max {job_high:,.0f} < required {min_salary:,})"

    if max_salary != -1 and job_low is not None and job_low > max_salary:
        return False, f"Salary too high: {raw} (min {job_low:,.0f} > configured max {max_salary:,})"

    ceiling = "unlimited" if max_salary == -1 else f"{max_salary:,}"
    return True, f"Salary {raw} within range ({min_salary:,}–{ceiling})"

##<
