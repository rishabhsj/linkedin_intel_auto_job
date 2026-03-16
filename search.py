'''
config/search.py
Job search filters and preferences.
These settings control which jobs are searched for and which are skipped.
'''

# ── SEARCH TERMS ──────────────────────────────────────────────────────────────

# List of job title keywords to search for
search_terms = [
    "Data Engineer",
    "Python Developer",
    "ML Engineer",
    "Data Scientist",
    "Analytics Engineer",
]

# Search location — fills the "City, state, or zip code" box
# Leave empty "" to use LinkedIn's default / your profile location
search_location = "United Kingdom"  # "", "London", "United States", "Remote", etc.

# Randomise the order in which search_terms are processed each run
randomize_search_order = False      # True or False


# ── JOB FILTERS ───────────────────────────────────────────────────────────────

# LinkedIn date posted filter
# Valid values: "Any Time", "Past Month", "Past Week", "Past 24 Hours"
date_posted = "Past Week"

# Experience level filter (leave empty [] to not filter)
# Valid values: "Internship", "Entry level", "Associate", "Mid-Senior level", "Director", "Executive"
experience_levels = ["Associate", "Mid-Senior level"]

# Job type filter (leave empty [] to not filter)
# Valid values: "Full-time", "Part-time", "Contract", "Temporary", "Volunteer", "Internship", "Other"
job_types = ["Full-time"]

# On-site/remote filter (leave empty [] to not filter)
# Valid values: "On-site", "Remote", "Hybrid"
work_location_types = ["Remote", "Hybrid", "On-site"]

# Easy Apply only (True = only jobs with LinkedIn Easy Apply button)
easy_apply_only = True              # True or False


# ── SKIP / BLACKLIST LOGIC ────────────────────────────────────────────────────

# Skip jobs if these words appear in the job TITLE
bad_words = [
    "Senior Principal", "Staff", "Head of", "VP ", "Vice President",
    "Director", "Manager", "C-level", "Intern", "Graduate"
]

# Skip jobs if these words appear in ABOUT COMPANY section
about_company_bad_words = [
    "staffing", "recruiting", "outsourcing", "gambling", "casino"
]

# ALWAYS apply if these words appear in ABOUT COMPANY (overrides bad_words check)
about_company_good_words = []       # e.g. ["Google", "Meta", "Amazon"]

# Skip these specific companies by name
blacklisted_companies = []          # e.g. ["TechCorp Ltd", "BadEmployer Inc"]

# Maximum number of applications per run (set -1 for unlimited)
easy_apply_jobs_limit = 50          # Integer or -1

# Skip jobs where required experience exceeds this value
# Set -1 to apply regardless of required experience
current_experience = 5              # Integer years, or -1
