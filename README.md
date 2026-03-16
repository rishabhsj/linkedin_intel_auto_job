# 🚀 LinkedIntel — Smart LinkedIn Job Auto-Applier

> An AI-enhanced LinkedIn Easy Apply bot that automates your job search — scrapes listings, scores jobs with AI, filters by salary, answers application forms, and applies to 100+ jobs per hour.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-Automation-43B02A?style=flat&logo=selenium&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?style=flat&logo=openai&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Dashboard-000000?style=flat&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-AGPL--3.0-blue?style=flat)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat)

---

> ⚠️ **Attribution:** This project is a fork of [Auto_job_applier_linkedIn](https://github.com/GodsScion/Auto_job_applier_linkedIn) by [GodsScion](https://github.com/GodsScion). Full credit to the original author. This fork adds 6 significant new features on top of the original.

---

## 📌 What is LinkedIntel?

LinkedIntel automates the LinkedIn Easy Apply process end-to-end. It logs into LinkedIn, searches jobs based on your configured keywords, runs each posting through a set of smart filters — including an **AI match scorer** and a **salary range filter** — and applies to qualifying jobs automatically. Every application is stored in a **SQLite database** and visualised in an **analytics dashboard**. You also get **Slack/Discord notifications** and a **daily email digest**.

---

## ✨ Features

### Original (from GodsScion)
- LinkedIn Easy Apply automation — 100+ applications/hour
- Stealth mode with undetected ChromeDriver (avoids bot detection)
- Smart form-filling — text, radio, select, checkbox, textarea, file upload
- Company blacklist / keyword bad-words filter
- OpenAI integration for resume tailoring and cover letters
- Configurable search filters — date posted, experience level, job type, remote/hybrid/on-site

### 🆕 New in This Fork (LinkedIntel)

| # | Feature | File |
|---|---|---|
| 1 | **AI Job-Match Scorer** — GPT-4o-mini scores each job 0–100 against your profile before applying | `modules/ai_scorer.py` |
| 2 | **Analytics Dashboard** — Chart.js charts: daily trend, status breakdown, top companies, top titles | `templates/dashboard/analytics.html` |
| 3 | **Daily Email Digest** — Rich HTML summary email sent automatically at a scheduled time | `modules/notifier.py` |
| 4 | **Slack & Discord Webhooks** — Real-time notification per application attempt | `modules/notifier.py` |
| 5 | **SQLite Application History** — Replaces CSV logs; enables filtering, analytics, duplicate guard | `modules/db_handler.py` |
| 6 | **Salary Intelligence Filter** — Extracts and validates salary ranges from job descriptions | `modules/salary_filter.py` |

---

## 📁 Project Structure

```
linkedintel/
│
├── runAiBot.py                   ← Main bot entry point
├── app.py                        ← Flask dashboard server
├── requirements.txt
├── .gitignore
│
├── config/
│   ├── personals.py              ← Your name, location, skills (edit this first)
│   ├── questions.py              ← Application Q&A answers + resume path
│   ├── search.py                 ← Job search keywords, filters, blacklists
│   ├── secrets.py                ← LinkedIn login + OpenAI key (⚠ never commit)
│   └── settings.py               ← Bot behaviour + all 6 new feature toggles
│
├── modules/
│   ├── db_handler.py             ← SQLite CRUD, stats, duplicate guard   [Feature 5]
│   ├── ai_scorer.py              ← OpenAI job-match scoring              [Feature 1]
│   ├── salary_filter.py          ← Salary extraction & range check       [Feature 6]
│   └── notifier.py               ← Slack/Discord webhooks + email digest [Features 3 & 4]
│
├── templates/
│   └── dashboard/
│       ├── index.html            ← Application history table             [Feature 2]
│       └── analytics.html        ← Chart.js analytics page               [Feature 2]
│
├── setup/
│   ├── windows-setup.bat         ← One-click Windows setup
│   └── mac-linux-setup.sh        ← Mac/Linux setup script
│
└── all resumes/
    └── default/
        └── resume.pdf            ← Put your resume here
```

---

## ⚙️ Installation

### Step 1 — Clone

```bash
git clone https://github.com/rishabhsj/linkedintel.git
cd linkedintel
```

### Step 2 — Install Dependencies

**Windows** (easiest — auto-installs everything):
```
Double-click setup/windows-setup.bat
```

**Mac / Linux:**
```bash
bash setup/mac-linux-setup.sh
```

**Manual (any OS):**
```bash
pip install -r requirements.txt
```

### Step 3 — Add Your Resume

Place your resume PDF at:
```
all resumes/default/resume.pdf
```

---

## 🔧 Configuration

Edit these 5 files in the `/config` folder before running:

### `config/secrets.py` ← Start here
```python
linkedin_email    = "your@email.com"
linkedin_password = "yourpassword"
openai_api_key    = "sk-..."        # Optional — needed for AI scoring
```

### `config/personals.py`
Your name, phone, location, and **AI profile** (skills, role, education — used by the AI scorer).

### `config/search.py`
```python
search_terms    = ["Data Engineer", "Python Developer", "ML Engineer"]
search_location = "United Kingdom"
date_posted     = "Past Week"
experience_levels = ["Associate", "Mid-Senior level"]
```

### `config/questions.py`
Pre-set answers to common application questions — years of experience, notice period, cover letter text, visa status, etc. Also set `default_resume_path` here.

### `config/settings.py`
Bot behaviour settings plus toggles for all 6 new features:

```python
# Feature 1 — AI Scorer
enable_ai_scoring    = True
ai_match_threshold   = 65          # Skip jobs scoring below this

# Feature 3 — Email Digest
enable_email_digest  = True
digest_recipient_email = "you@email.com"
digest_sender_email    = "sender@gmail.com"
digest_sender_password = "xxxx xxxx xxxx xxxx"   # Gmail App Password
digest_send_time       = "18:00"

# Feature 4 — Webhooks
enable_slack_notifications   = True
slack_webhook_url            = "https://hooks.slack.com/services/..."
enable_discord_notifications = True
discord_webhook_url          = "https://discord.com/api/webhooks/..."

# Feature 6 — Salary Filter
enable_salary_filter = True
min_salary           = 40000       # Annual, in your local currency
max_salary           = -1          # -1 = no upper limit
```

---

## 🚀 Running

```bash
# Run the bot
python runAiBot.py

# Run the dashboard (in a separate terminal)
python app.py
# Open: http://localhost:5000
```

---

## 📊 Dashboard

The Flask dashboard has two pages:

**`/` — History**
Full sortable/filterable table of all applications. Filter by status (applied / skipped / failed) or search by job title / company name.

**`/analytics` — Analytics**
Four Chart.js charts:
- 📅 Applications per day (line chart, last 14 days)
- 🥧 Status breakdown — Applied / Skipped / Failed (doughnut)
- 🏢 Top 10 companies applied to (horizontal bar)
- 💼 Top 10 job titles targeted (horizontal bar)

Plus stat cards: total applied, skipped, failed, average AI score, all-time total.

---

## 🧠 How Each New Feature Works

### Feature 1 — AI Job-Match Scorer
Before applying to any job, the bot sends the job description + your candidate profile (from `config/personals.py`) to OpenAI. The model returns a score from 0–100. Jobs below `ai_match_threshold` are automatically skipped and logged as "skipped" in the database.

Uses `gpt-4o-mini` by default — fast and cheap (fractions of a cent per call).

### Feature 2 — Analytics Dashboard
The Flask app reads from the SQLite database via REST API endpoints (`/api/stats`, `/api/applications`, `/api/today`) and renders them as Chart.js visualisations in the browser.

### Feature 3 — Daily Email Digest
A background thread runs `schedule.every().day.at("18:00")`. At that time it queries the database for today's applications, builds an HTML email with a summary table, and sends it via SMTP/TLS (Gmail by default).

For Gmail: generate an App Password at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).

### Feature 4 — Slack & Discord Webhooks
After every application attempt, `send_notification()` fires a formatted message to Slack (Block Kit) and/or Discord (embed). Controlled by `notification_level`: `"all"`, `"applied"`, or `"failed"`.

### Feature 5 — SQLite Database
Replaces the original CSV log with a proper SQLite database (`applied_jobs.db`). Stores job title, company, location, URL, date, status, AI score, salary info, and notes. Includes a duplicate guard — the bot skips jobs it has already applied to in previous sessions.

### Feature 6 — Salary Intelligence Filter
Scans each job description with regex patterns for salary ranges like `£40,000–£60,000`, `$80k–$120k`, `€50,000 per year`. Normalises hourly/daily/monthly rates to annual equivalents, then checks against `min_salary` / `max_salary`. Jobs with no salary listed are never skipped (you don't want to miss good roles with hidden compensation).

---

## 🗺️ Roadmap

- [ ] Multi-platform support — Indeed, Glassdoor Easy Apply
- [ ] Resume version manager — auto-select best resume variant per job type
- [ ] Docker container — run headlessly on a VPS 24/7
- [ ] Telegram bot integration — control the bot from your phone
- [ ] GPT-4 Vision — parse image-based job postings

---

## 📜 Disclaimer

**This tool is for educational purposes only.** By using this software you acknowledge:
- You are solely responsible for complying with [LinkedIn's Terms of Service](https://www.linkedin.com/legal/user-agreement)
- The authors bear no liability for account bans, legal consequences, or any damages
- Use ethically — configure filters carefully so you only apply to relevant roles
- Usage is entirely at your own risk

---

## ⚖️ License

GNU Affero General Public License v3.0 (AGPL-3.0)

Original work © 2024 Sai Vignesh Golla.
Fork additions © 2024 Rishabh Jain.

See [LICENSE](LICENSE) for full details.

---

## 👨‍💻 Author

**Rishabh Jain** — Fork author & feature contributor  
Data Engineer | MSc AI & Robotics — University of Hertfordshire  
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/rishabhsj23)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/rishabhsj)

**Original author:** [Sai Vignesh Golla (GodsScion)](https://github.com/GodsScion/Auto_job_applier_linkedIn)

---

*If this helped your job hunt, drop a ⭐ — it takes 2 seconds and means a lot!*
