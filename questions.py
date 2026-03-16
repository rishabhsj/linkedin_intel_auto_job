'''
config/questions.py
Pre-configured answers to common application form questions.
The bot matches question labels to these answers automatically.
'''

import os

# ── RESUME PATH ───────────────────────────────────────────────────────────────
# Path to your default resume PDF (relative to project root)
default_resume_path = os.path.join("all resumes", "default", "resume.pdf")


# ── COMMON QUESTION ANSWERS ───────────────────────────────────────────────────

# Years of experience (used for experience-related questions)
years_of_experience = "3"           # String number

# Current or expected salary
current_ctc = ""                    # "50000" — leave empty to skip
expected_ctc = ""                   # "70000" — leave empty to skip

# Notice period in days
notice_period = "0"                 # "0" for immediate, "30" for 30 days

# Cover letter text (used for cover letter textarea fields)
cover_letter = (
    "I am excited to apply for this position. With 3+ years of experience as a "
    "Data Engineer, an MSc in AI and Robotics, and strong expertise in Python, "
    "PySpark, and AWS, I am confident I can bring immediate value to your team. "
    "I look forward to discussing how my skills align with your needs."
)

# Professional summary (used for summary textarea fields)
summary = (
    "Experienced Data Engineer with expertise in building scalable ETL pipelines, "
    "data warehousing, and ML systems. MSc in Artificial Intelligence and Robotics."
)

# Language proficiency
language = "English"
language_proficiency = "Full Professional Proficiency"

# Degree details
degree = "Masters"                  # "Bachelors", "Masters", "PhD", "High School"
gpa = ""                            # Leave empty if not applicable

# Visa / work authorisation
requires_visa_sponsorship = "No"    # "Yes" or "No"
legally_authorized_to_work = "Yes"  # "Yes" or "No"

# Miscellaneous common answers
willing_to_relocate = "No"          # "Yes" or "No"
us_security_clearance = "No"        # "Yes" or "No"
have_own_vehicle = "No"             # "Yes" or "No"
commute_willingness = "Yes"         # "Yes" or "No"
remote_work_proficiency = "Yes"     # "Yes" or "No"

# How did you hear about us?
heard_about_job = "LinkedIn"        # Default answer for source questions


# ── BOT BEHAVIOUR ─────────────────────────────────────────────────────────────

# Pause before submission until you press OK in each application
pause_before_submit = False         # True or False — also in settings.py

# Pause and alert if bot can't answer an unknown question
pause_at_failed_question = True     # True or False — also in settings.py

# If True, previously saved answers will be re-used (faster)
# If False, bot re-evaluates each answer every run
overwrite_previous_answers = False  # True or False
