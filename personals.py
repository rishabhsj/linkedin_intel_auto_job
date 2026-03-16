'''
config/personals.py
Your personal details for auto-filling application forms.
Original fields preserved. New AI profile fields added at the bottom.
'''

# ── ORIGINAL FIELDS ───────────────────────────────────────────────────────────

first_name = "Rishabh"              # String
last_name = "Jain"                  # String
name = "Rishabh Jain"              # Full name

phone_number = ""                   # Include country code: "+44 7700 900000"
current_city = "London"             # "London", "New York", etc.
state = ""                          # State or county
zipcode = ""                        # Postal/zip code
country = "United Kingdom"          # "United Kingdom", "United States", etc.

linkedin_profile = "https://www.linkedin.com/in/rishabhsj23"
website = "https://github.com/rishabhsj"
github = "https://github.com/rishabhsj"

years_of_experience = "3"           # String number
current_employer = ""               # Most recent employer name
notice_period = "0"                 # Notice period in weeks/days as string

# Equal Employment Opportunity fields (used on US applications)
ethnicity = ""                      # "Decline to self-identify" or specific value
gender = ""                         # "Male", "Female", "Decline to self-identify"
disability_status = ""              # "No, I don't have a disability"
veteran_status = ""                 # "I am not a protected veteran"


# ── NEW: AI SCORER CANDIDATE PROFILE ─────────────────────────────────────────
# Used ONLY by the AI job-match scorer. NOT submitted to job applications.
# Fill these in accurately for the best scoring quality.

current_role = "Data Engineer"
education = "MSc Artificial Intelligence and Robotics, University of Hertfordshire (2021)"
experience_years = 3                # Integer

skills = [
    "Python", "PySpark", "Apache Spark", "SQL", "AWS", "Databricks",
    "ETL Pipelines", "Data Warehousing", "Azure", "Machine Learning",
    "NLP", "Tableau", "Java", "REST APIs", "Postman", "Git"
]

preferred_roles = "Data Engineer, Data Scientist, ML Engineer, Python Developer, Analytics Engineer"

profile_summary = (
    "Data Engineer with 3+ years of experience building scalable ETL pipelines "
    "using PySpark, AWS, and Databricks. MSc in AI and Robotics. Strong Python "
    "background across data engineering, ML, and automation. "
    "Actively seeking data engineering, ML engineering, or senior Python roles."
)
