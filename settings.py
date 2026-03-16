'''
config/settings.py
LinkedIntel Bot Settings
Original settings are preserved unchanged.
New feature toggles are clearly marked with section headers.
'''

# ── ORIGINAL SETTINGS ─────────────────────────────────────────────────────────

# Run bot minimised/in background
run_in_background = False           # True or False

# Keep screen awake while bot is running
keep_screen_awake = True            # True or False

# Use undetected-chromedriver (no manual ChromeDriver install needed)
stealth_mode = True                 # True or False

# Pause before clicking the final Submit button on each application
pause_before_submit = False         # True or False

# Pause if bot can't answer an unknown application question
pause_at_failed_question = True     # True or False

# Random click delay range [min_seconds, max_seconds] — mimics human behaviour
click_gap = [1, 3]                  # List of 2 numbers, e.g. [1, 3]

# Follow the company automatically when submitting application
follow_company = False              # True or False

# Safe mode: slower but more stable — recommended for first run
safe_mode = False                   # True or False

# Overwrite previously saved question answers in the database
overwrite_previous_answers = False  # True or False

# Stop cycling through date filters once 24hr is reached
stop_date_cycle_at_24hr = False     # True or False


# ── FEATURE 1: AI JOB-MATCH SCORER ───────────────────────────────────────────
# Scores each job (0-100) against your candidate profile before applying.
# Jobs below ai_match_threshold are automatically skipped.
# Requires openai_api_key to be set in config/secrets.py

enable_ai_scoring = False           # True or False
ai_match_threshold = 65             # Integer 0-100. Recommended range: 55-75
ai_scoring_model = "gpt-4o-mini"   # "gpt-4o-mini" (fast/cheap), "gpt-4o" (accurate)


# ── FEATURE 3: DAILY EMAIL DIGEST ─────────────────────────────────────────────
# Sends a summary email at a scheduled time each day.
# For Gmail: generate an App Password at myaccount.google.com/apppasswords

enable_email_digest = False         # True or False
digest_recipient_email = ""         # "your@email.com"
digest_sender_email = ""            # "sender@gmail.com"
digest_sender_password = ""         # Gmail App Password (NOT your login password)
digest_send_time = "18:00"         # "HH:MM" 24-hour, e.g. "18:00" for 6pm
digest_smtp_server = "smtp.gmail.com"   # Change for Outlook: "smtp.office365.com"
digest_smtp_port = 587              # 587 for TLS (recommended)


# ── FEATURE 4: SLACK & DISCORD NOTIFICATIONS ──────────────────────────────────
# Sends a message after each application attempt via webhook.

enable_slack_notifications = False  # True or False
slack_webhook_url = ""              # "https://hooks.slack.com/services/T.../B.../..."

enable_discord_notifications = False  # True or False
discord_webhook_url = ""            # "https://discord.com/api/webhooks/..."

# Which events to notify: "all" | "applied" | "failed"
notification_level = "applied"      # "all", "applied", "failed"


# ── FEATURE 6: SALARY INTELLIGENCE FILTER ─────────────────────────────────────
# Parses salary from job description and skips out-of-range roles.
# Jobs with no salary info are never skipped (don't miss unlisted roles).

enable_salary_filter = False        # True or False
min_salary = 35000                  # Annual minimum in your local currency
max_salary = -1                     # Annual maximum; -1 = no upper limit
