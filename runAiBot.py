'''
LinkedIntel — runAiBot.py
─────────────────────────────────────────────────────────────────────────────
Fork of Auto_job_applier_linkedIn by GodsScion
Original: https://github.com/GodsScion/Auto_job_applier_linkedIn
Fork author: Rishabh Jain (rishabhsj) — github.com/rishabhsj

New features added in this fork:
  1. AI Job-Match Scorer     (modules/ai_scorer.py)
  2. Analytics Dashboard     (app.py + templates/dashboard/)
  3. Daily Email Digest      (modules/notifier.py)
  4. Slack/Discord Webhooks  (modules/notifier.py)
  5. SQLite Application DB   (modules/db_handler.py)
  6. Salary Intelligence Filter (modules/salary_filter.py)

License: GNU Affero General Public License v3.0
─────────────────────────────────────────────────────────────────────────────
'''

# ── STANDARD IMPORTS ──────────────────────────────────────────────────────────
import os
import re
import time
import pyautogui
from random import randint, shuffle
from datetime import datetime

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.common.exceptions import (
    NoSuchElementException, TimeoutException, ElementClickInterceptedException
)

# ── NEW FEATURE IMPORTS ───────────────────────────────────────────────────────
##> ------ Rishabh Jain : rishabhsj - Feature (All 6 new features import) ------
from modules.db_handler import (
    init_db, insert_application, is_already_applied,
    get_stats, get_applications_today, get_all_applications
)
from modules.ai_scorer import build_candidate_profile, score_job_match, should_apply as ai_should_apply
from modules.salary_filter import extract_salary, is_salary_in_range
from modules.notifier import send_notification, start_digest_scheduler
##<

# ── CONFIG IMPORTS ─────────────────────────────────────────────────────────────
from config.personals import (
    first_name, last_name, name, phone_number,
    current_city, state, zipcode, country,
    linkedin_profile, website, github,
    years_of_experience, current_employer, notice_period,
    ethnicity, gender, disability_status, veteran_status,
    # New AI profile fields
    current_role, education, experience_years, skills,
    preferred_roles, profile_summary
)
from config.questions import (
    default_resume_path, cover_letter, summary, language,
    degree, requires_visa_sponsorship, legally_authorized_to_work,
    willing_to_relocate, heard_about_job, overwrite_previous_answers,
    pause_before_submit, pause_at_failed_question
)
from config.search import (
    search_terms, search_location, randomize_search_order,
    date_posted, experience_levels, job_types, work_location_types,
    easy_apply_only, bad_words, about_company_bad_words,
    about_company_good_words, blacklisted_companies,
    easy_apply_jobs_limit, current_experience
)
from config.settings import (
    run_in_background, keep_screen_awake, stealth_mode,
    click_gap, follow_company, safe_mode, stop_date_cycle_at_24hr,
    # Feature 1
    enable_ai_scoring, ai_match_threshold, ai_scoring_model,
    # Feature 3
    enable_email_digest, digest_recipient_email, digest_sender_email,
    digest_sender_password, digest_send_time, digest_smtp_server, digest_smtp_port,
    # Feature 4
    enable_slack_notifications, slack_webhook_url,
    enable_discord_notifications, discord_webhook_url, notification_level,
    # Feature 6
    enable_salary_filter, min_salary, max_salary
)

try:
    from config.secrets import linkedin_email, linkedin_password, openai_api_key
except ImportError:
    linkedin_email = linkedin_password = openai_api_key = ""


# ── GLOBALS ────────────────────────────────────────────────────────────────────
total_applied = 0
total_skipped = 0
total_failed  = 0
run_start_time = datetime.now()

# Built once at startup from personals config
candidate_profile: str = ""

# Per-job state (reset each iteration)
_current_ai_score: int | None = None
_current_salary_info: str = ""


# ── UTILITIES ──────────────────────────────────────────────────────────────────

def print_lg(message: str) -> None:
    '''
    Prints a timestamped log message to stdout.
    - `message`: any string to log
    '''
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {message}")


def random_delay(min_s: float | None = None, max_s: float | None = None) -> None:
    '''
    Sleeps for a random duration between min_s and max_s seconds.
    Defaults to click_gap config values if not specified.
    '''
    lo = min_s if min_s is not None else click_gap[0]
    hi = max_s if max_s is not None else click_gap[1]
    time.sleep(lo + (hi - lo) * (randint(0, 100) / 100))


def safe_find(driver, by: str, value: str, timeout: float = 5.0):
    '''
    Finds a single element with an explicit wait. Returns element or None on timeout.
    - `by`: selenium By locator string
    - `value`: locator value
    - `timeout`: max seconds to wait
    '''
    try:
        return WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
    except TimeoutException:
        return None


def safe_click(driver, element) -> bool:
    '''
    Attempts to click an element, scrolling into view first.
    Returns True on success, False on failure.
    '''
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
        random_delay(0.3, 0.7)
        element.click()
        return True
    except Exception as e:
        print_lg(f"[safe_click] Failed: {e}")
        return False


# ── BROWSER SETUP ─────────────────────────────────────────────────────────────

def create_driver():
    '''
    Creates and returns a Selenium WebDriver instance.
    Uses undetected_chromedriver when stealth_mode is True,
    standard ChromeDriver otherwise.
    '''
    if stealth_mode:
        import undetected_chromedriver as uc
        options = uc.ChromeOptions()
        if run_in_background:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        driver = uc.Chrome(options=options)
    else:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        options = Options()
        if run_in_background:
            options.add_argument("--headless=new")
        driver = webdriver.Chrome(options=options)

    driver.maximize_window()
    return driver


# ── LINKEDIN LOGIN ─────────────────────────────────────────────────────────────

def linkedin_login(driver) -> None:
    '''
    Logs into LinkedIn. Uses saved credentials from secrets.py if provided.
    If credentials are empty, opens the login page and waits for manual login.
    '''
    print_lg("Navigating to LinkedIn...")
    driver.get("https://www.linkedin.com/login")
    random_delay(2, 4)

    if linkedin_email and linkedin_password:
        try:
            email_field = safe_find(driver, By.ID, "username")
            if email_field:
                email_field.send_keys(linkedin_email)
            pwd_field = safe_find(driver, By.ID, "password")
            if pwd_field:
                pwd_field.send_keys(linkedin_password)
                pwd_field.send_keys(Keys.RETURN)
            random_delay(3, 5)
            print_lg("Auto-login attempted.")
        except Exception as e:
            print_lg(f"Auto-login failed: {e}. Please log in manually.")
            input("Press ENTER after logging in manually...")
    else:
        print_lg("No credentials found. Please log in manually in the browser.")
        input("Press ENTER after logging in manually...")

    print_lg("Login complete.")


# ── JOB DESCRIPTION EXTRACTION ────────────────────────────────────────────────

def get_job_description(driver) -> str:
    '''
    Extracts the job description text from the currently open job posting panel.
    Returns empty string if extraction fails.
    '''
    try:
        # Try to expand "See more" if present
        see_more_btns = driver.find_elements(
            By.XPATH, "//button[contains(@aria-label,'See more') or contains(text(),'See more')]"
        )
        for btn in see_more_btns:
            try:
                driver.execute_script("arguments[0].click();", btn)
                random_delay(0.3, 0.6)
            except Exception:
                pass

        desc_el = safe_find(
            driver,
            By.CSS_SELECTOR,
            ".jobs-description__content, .jobs-box__html-content, [class*='description']",
            timeout=4
        )
        return desc_el.text.strip() if desc_el else ""
    except Exception:
        return ""


def get_company_about(driver) -> str:
    '''
    Extracts the About Company section text from the current job panel.
    Returns empty string if not found.
    '''
    try:
        about_el = driver.find_elements(
            By.XPATH,
            "//*[contains(@class,'jobs-company') or contains(@class,'about-company')]"
        )
        return " ".join([el.text for el in about_el]).strip()
    except Exception:
        return ""


# ── PRE-APPLICATION CHECKS (ALL 6 FEATURES) ───────────────────────────────────

##> ------ Rishabh Jain : rishabhsj - Feature (Pre-application feature gate) ------
def pre_apply_checks(
    job_title: str,
    company: str,
    location: str,
    job_url: str,
    job_description: str
) -> tuple[bool, str]:
    '''
    Runs all pre-application checks before attempting to apply to a job.
    Returns (should_apply: bool, reason: str).

    Checks (in order):
      1. Duplicate guard     — skip if already in SQLite database
      2. Bad words filter    — skip if job title contains bad_words
      3. Blacklist check     — skip if company is blacklisted
      4. Salary filter       — skip if salary outside configured range
      5. AI match scorer     — skip if AI score below threshold
    '''
    global _current_ai_score, _current_salary_info
    _current_ai_score = None
    _current_salary_info = ""

    # 1. Duplicate guard (Feature 5)
    if is_already_applied(job_url):
        return False, "Already applied — found in SQLite database"

    # 2. Bad words in title
    title_lower = job_title.lower()
    for word in bad_words:
        if word.lower() in title_lower:
            return False, f"Bad word in title: '{word}'"

    # 3. Company blacklist
    for blacklisted in blacklisted_companies:
        if blacklisted.lower() in company.lower():
            return False, f"Blacklisted company: {company}"

    # 4. Salary filter (Feature 6)
    salary_data = extract_salary(job_description)
    if salary_data:
        _current_salary_info = salary_data.get("raw_text", "")
    passes_salary, salary_reason = is_salary_in_range(
        salary_data, min_salary, max_salary, enable_salary_filter
    )
    if not passes_salary:
        return False, f"Salary filter: {salary_reason}"

    # 5. AI match scorer (Feature 1)
    if enable_ai_scoring and openai_api_key:
        score = score_job_match(
            job_title=job_title,
            job_description=job_description,
            company_name=company,
            candidate_profile=candidate_profile,
            openai_api_key=openai_api_key,
            model=ai_scoring_model
        )
        _current_ai_score = score
        proceed, ai_reason = ai_should_apply(score, ai_match_threshold, enable_ai_scoring)
        print_lg(f"[AI Scorer] {job_title} @ {company} → score={score} | {ai_reason}")
        if not proceed:
            return False, f"AI scorer: {ai_reason}"

    return True, "All checks passed"
##<


# ── RECORD APPLICATION (FEATURE 5 + 4) ───────────────────────────────────────

##> ------ Rishabh Jain : rishabhsj - Feature (Record to SQLite + notify) ------
def record_and_notify(
    job_title: str, company: str, location: str, job_url: str,
    job_id: str = '', resume: str = '', date_listed: str = 'Unknown',
    status: str = 'applied', notes: str = ''
) -> None:
    '''
    Records application to SQLite database and fires webhook notification.
    Call this after every application attempt (applied / skipped / failed).
    Uses module-level _current_ai_score and _current_salary_info set by pre_apply_checks.
    '''
    insert_application(
        job_title=job_title, company=company, location=location,
        job_url=job_url, job_id=job_id, resume=resume, date_listed=date_listed,
        status=status, ai_match_score=_current_ai_score,
        salary_info=_current_salary_info, notes=notes
    )
    send_notification(
        job_title=job_title, company=company, location=location,
        status=status, ai_score=_current_ai_score, job_url=job_url,
        slack_webhook=slack_webhook_url, discord_webhook=discord_webhook_url,
        enable_slack=enable_slack_notifications,
        enable_discord=enable_discord_notifications,
        notification_level=notification_level
    )
##<


# ── EASY APPLY FORM HANDLING ───────────────────────────────────────────────────

def answer_text_question(driver, label: str, input_el) -> str:
    '''
    Answers a text/number input field based on the label content.
    Returns the answer string used.
    - `label`: lowercase question label text
    - `input_el`: the WebElement input field
    '''
    answer = ""

    if any(w in label for w in ['first name', 'given name']):
        answer = first_name
    elif any(w in label for w in ['last name', 'family name', 'surname']):
        answer = last_name
    elif 'full name' in label or 'your name' in label:
        answer = name
    elif 'phone' in label or 'mobile' in label:
        answer = phone_number
    elif 'city' in label or 'location' in label:
        answer = current_city
    elif 'state' in label or 'province' in label:
        answer = state
    elif 'zip' in label or 'postal' in label:
        answer = zipcode
    elif 'country' in label:
        answer = country
    elif any(w in label for w in ['linkedin', 'profile url']):
        answer = linkedin_profile
    elif any(w in label for w in ['website', 'portfolio', 'personal url']):
        answer = website
    elif 'github' in label:
        answer = github
    elif any(w in label for w in ['year', 'experience', 'how long']):
        answer = str(years_of_experience)
    elif any(w in label for w in ['notice', 'availability', 'start date']):
        answer = str(notice_period)
    elif any(w in label for w in ['salary', 'compensation', 'ctc', 'pay']):
        answer = "0"
    elif any(w in label for w in ['cover letter']):
        answer = cover_letter
    elif 'summary' in label:
        answer = summary
    elif any(w in label for w in ['hear about', 'come across', 'source']):
        answer = heard_about_job

    if answer:
        try:
            input_el.clear()
            input_el.send_keys(answer)
            random_delay(0.2, 0.5)
        except Exception:
            pass

    return answer


def handle_easy_apply_form(driver) -> bool:
    '''
    Iterates through all pages of the Easy Apply modal, answering form fields,
    and clicking Next/Review/Submit as appropriate.
    Returns True when application is submitted, False on failure.
    '''
    max_pages = 10
    for page in range(max_pages):
        random_delay(1, 2)

        # Fill all visible text/number inputs
        inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='number'], input[type='tel'], input[type='email'], textarea")
        for inp in inputs:
            try:
                label_el = driver.find_element(
                    By.XPATH,
                    f"//label[@for='{inp.get_attribute('id')}']"
                ) if inp.get_attribute('id') else None
                label_text = label_el.text.lower().strip() if label_el else ""
                if label_text:
                    answer_text_question(driver, label_text, inp)
            except Exception:
                pass

        # Handle select dropdowns
        selects = driver.find_elements(By.CSS_SELECTOR, "select")
        for sel in selects:
            try:
                s = Select(sel)
                opts = [o.text for o in s.options if o.text.strip() and o.text != "Select an option"]
                if opts:
                    # Prefer "No", "None", or last option as safe default
                    pref = next((o for o in opts if o.lower() in ('no', 'none', 'n/a', 'not applicable')), opts[-1])
                    s.select_by_visible_text(pref)
                    random_delay(0.2, 0.4)
            except Exception:
                pass

        # Handle radio buttons
        radio_groups = {}
        for radio in driver.find_elements(By.CSS_SELECTOR, "input[type='radio']"):
            name_attr = radio.get_attribute("name") or ""
            if name_attr not in radio_groups:
                radio_groups[name_attr] = []
            radio_groups[name_attr].append(radio)

        for group_radios in radio_groups.values():
            try:
                if not any(r.is_selected() for r in group_radios):
                    safe_click(driver, group_radios[0])
            except Exception:
                pass

        # Handle checkboxes (acknowledgements)
        for chk in driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']"):
            try:
                if not chk.is_selected():
                    safe_click(driver, chk)
            except Exception:
                pass

        # Upload resume if file input is present
        if default_resume_path and os.path.exists(default_resume_path):
            for file_input in driver.find_elements(By.CSS_SELECTOR, "input[type='file']"):
                try:
                    file_input.send_keys(os.path.abspath(default_resume_path))
                    random_delay(1, 2)
                except Exception:
                    pass

        random_delay(0.5, 1)

        # Look for Submit button first
        submit_btn = None
        try:
            submit_btn = driver.find_element(
                By.XPATH,
                "//button[contains(@aria-label,'Submit application') or contains(text(),'Submit application')]"
            )
        except NoSuchElementException:
            pass

        if submit_btn:
            if pause_before_submit:
                pyautogui.alert(
                    "LinkedIntel: Review application before submitting.\n\nClick OK to submit.",
                    "Pause Before Submit", "Submit"
                )
            safe_click(driver, submit_btn)
            random_delay(2, 3)
            print_lg("  → Application submitted ✅")
            return True

        # Look for Next / Continue / Review button
        next_btn = None
        for xpath in [
            "//button[contains(@aria-label,'Continue to next step')]",
            "//button[contains(@aria-label,'Review your application')]",
            "//button[contains(text(),'Next')]",
            "//button[contains(text(),'Continue')]",
            "//button[contains(text(),'Review')]",
        ]:
            try:
                next_btn = driver.find_element(By.XPATH, xpath)
                break
            except NoSuchElementException:
                continue

        if next_btn:
            safe_click(driver, next_btn)
            random_delay(1, 2)
        else:
            print_lg("  ⚠ No Next/Submit button found — form may be complete or unrecognised")
            return False

    print_lg("  ⚠ Reached max page limit in Easy Apply modal")
    return False


# ── CLOSE EASY APPLY MODAL ─────────────────────────────────────────────────────

def close_easy_apply_modal(driver) -> None:
    '''
    Closes the Easy Apply modal and dismisses any "Discard" confirmation dialog.
    '''
    try:
        close_btn = driver.find_element(
            By.XPATH, "//button[@aria-label='Dismiss' or @data-test-modal-close-btn]"
        )
        safe_click(driver, close_btn)
        random_delay(0.5, 1)
        discard_btn = driver.find_element(
            By.XPATH, "//button[contains(text(),'Discard') or contains(@data-test,'discard-application')]"
        )
        safe_click(driver, discard_btn)
        random_delay(0.5, 1)
    except NoSuchElementException:
        pass
    except Exception as e:
        print_lg(f"[close_modal] {e}")


# ── JOB SEARCH & APPLICATION LOOP ─────────────────────────────────────────────

def apply_to_jobs(driver, search_term: str) -> None:
    '''
    Navigates to LinkedIn Jobs search results for `search_term`,
    iterates through job cards, runs pre-application checks, and applies.
    Updates global counters total_applied / total_skipped / total_failed.
    '''
    global total_applied, total_skipped, total_failed

    print_lg(f"\n{'='*60}")
    print_lg(f"Searching: '{search_term}'")

    # Build search URL with filters
    base_url = "https://www.linkedin.com/jobs/search/?"
    params = [f"keywords={search_term.replace(' ', '%20')}"]
    if search_location:
        params.append(f"location={search_location.replace(' ', '%20')}")
    if easy_apply_only:
        params.append("f_LF=f_AL")

    date_map = {"Past 24 Hours": "r86400", "Past Week": "r604800", "Past Month": "r2592000"}
    if date_posted in date_map:
        params.append(f"f_TPR={date_map[date_posted]}")

    search_url = base_url + "&".join(params)
    driver.get(search_url)
    random_delay(3, 5)

    jobs_applied_this_search = 0
    page = 1

    while True:
        if easy_apply_jobs_limit != -1 and total_applied >= easy_apply_jobs_limit:
            print_lg(f"Reached application limit ({easy_apply_jobs_limit}). Stopping.")
            break

        print_lg(f"  Page {page} — scraping job cards...")

        # Scroll to load all cards
        for _ in range(4):
            driver.execute_script("window.scrollBy(0, 600);")
            random_delay(0.5, 1)
        driver.execute_script("window.scrollTo(0, 0);")
        random_delay(0.5, 1)

        # Get all job cards
        try:
            job_cards = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, ".job-card-container, .jobs-search-results__list-item, [data-job-id]")
                )
            )
        except TimeoutException:
            print_lg("  No job cards found on this page.")
            break

        print_lg(f"  Found {len(job_cards)} job cards")

        for idx, card in enumerate(job_cards):
            if easy_apply_jobs_limit != -1 and total_applied >= easy_apply_jobs_limit:
                break

            try:
                # Click card to load job details panel
                safe_click(driver, card)
                random_delay(1.5, 2.5)

                # Extract job metadata
                try:
                    job_title_el = driver.find_element(
                        By.CSS_SELECTOR,
                        ".job-details-jobs-unified-top-card__job-title, .jobs-unified-top-card__job-title, h1.t-24"
                    )
                    job_title = job_title_el.text.strip()
                except NoSuchElementException:
                    job_title = "Unknown Title"

                try:
                    company_el = driver.find_element(
                        By.CSS_SELECTOR,
                        ".job-details-jobs-unified-top-card__company-name, .jobs-unified-top-card__company-name"
                    )
                    company = company_el.text.strip()
                except NoSuchElementException:
                    company = "Unknown Company"

                try:
                    location_el = driver.find_element(
                        By.CSS_SELECTOR,
                        ".job-details-jobs-unified-top-card__bullet, .jobs-unified-top-card__bullet"
                    )
                    location = location_el.text.strip()
                except NoSuchElementException:
                    location = ""

                job_url = driver.current_url.split("?")[0]
                job_description = get_job_description(driver)

                print_lg(f"\n  [{idx+1}/{len(job_cards)}] {job_title} @ {company} | {location}")

                # ── PRE-APPLICATION CHECKS ────────────────────────────────────
                proceed, reason = pre_apply_checks(
                    job_title, company, location, job_url, job_description
                )

                if not proceed:
                    print_lg(f"  ⏭ Skipping — {reason}")
                    total_skipped += 1
                    record_and_notify(job_title, company, location, job_url, status='skipped', notes=reason)
                    continue

                # ── FIND EASY APPLY BUTTON ─────────────────────────────────────
                easy_apply_btn = None
                for xpath in [
                    "//button[contains(@aria-label,'Easy Apply')]",
                    "//button[contains(@class,'jobs-apply-button') and contains(.,'Easy Apply')]",
                    "//button[span[contains(text(),'Easy Apply')]]",
                ]:
                    try:
                        easy_apply_btn = driver.find_element(By.XPATH, xpath)
                        break
                    except NoSuchElementException:
                        continue

                if not easy_apply_btn:
                    print_lg("  ⏭ No Easy Apply button — skipping")
                    total_skipped += 1
                    record_and_notify(job_title, company, location, job_url, status='skipped', notes='No Easy Apply button')
                    continue

                # ── APPLY ──────────────────────────────────────────────────────
                safe_click(driver, easy_apply_btn)
                random_delay(1.5, 2.5)

                success = handle_easy_apply_form(driver)

                if success:
                    total_applied += 1
                    jobs_applied_this_search += 1
                    print_lg(f"  ✅ Applied! ({total_applied} total)")
                    record_and_notify(
                        job_title, company, location, job_url,
                        status='applied', resume=default_resume_path
                    )
                    if keep_screen_awake:
                        pyautogui.moveRel(1, 0)
                else:
                    total_failed += 1
                    close_easy_apply_modal(driver)
                    print_lg(f"  ❌ Application failed ({total_failed} total)")
                    record_and_notify(job_title, company, location, job_url, status='failed', notes='Form handling failed')

                random_delay(*click_gap)

            except Exception as e:
                total_failed += 1
                print_lg(f"  ❌ Error on job card {idx+1}: {e}")
                try:
                    close_easy_apply_modal(driver)
                except Exception:
                    pass

        # ── PAGINATION ──────────────────────────────────────────────────────────
        try:
            next_page_btn = driver.find_element(
                By.XPATH,
                f"//button[@aria-label='Page {page+1}'] | //li[@data-test-pagination-page-btn='{page+1}']/button"
            )
            safe_click(driver, next_page_btn)
            page += 1
            random_delay(3, 5)
        except NoSuchElementException:
            print_lg(f"  No page {page+1} — search '{search_term}' complete")
            break

    print_lg(f"  Applied {jobs_applied_this_search} jobs for '{search_term}'")


# ── SESSION SUMMARY ────────────────────────────────────────────────────────────

def print_session_summary() -> None:
    '''
    Prints a formatted summary of the bot session at the end of the run.
    Includes original metrics plus new feature stats from SQLite.
    '''
    elapsed = datetime.now() - run_start_time
    mins = int(elapsed.total_seconds() // 60)
    secs = int(elapsed.total_seconds() % 60)

    stats = get_stats()
    by_status = stats.get("by_status", {})

    print_lg("\n" + "="*60)
    print_lg("  LinkedIntel — Session Summary")
    print_lg("="*60)
    print_lg(f"  Run duration         : {mins}m {secs}s")
    print_lg(f"  Applied this session : {total_applied}")
    print_lg(f"  Skipped this session : {total_skipped}")
    print_lg(f"  Failed this session  : {total_failed}")
    print_lg("─"*60)
    print_lg(f"  All-time applied     : {by_status.get('applied', 0)}")
    print_lg(f"  All-time skipped     : {by_status.get('skipped', 0)}")
    print_lg(f"  All-time total       : {stats.get('total', 0)}")
    if stats.get("avg_ai_score"):
        print_lg(f"  Avg AI match score   : {stats['avg_ai_score']}/100")
    print_lg("="*60)

    if total_applied > 0:
        time_per_app = elapsed.total_seconds() / total_applied
        projected_hourly = int(3600 / time_per_app)
        print_lg(f"  Rate: ~{projected_hourly} applications/hour")

    print_lg(f"\n  Dashboard: http://localhost:5000")
    print_lg("="*60 + "\n")


# ── MAIN ───────────────────────────────────────────────────────────────────────

def main() -> None:
    '''
    Main entry point. Initialises all features, logs into LinkedIn,
    iterates through search terms, applies to jobs, and prints session summary.
    '''
    global candidate_profile

    print_lg("="*60)
    print_lg("  LinkedIntel Auto Applier — Starting")
    print_lg("  Fork by Rishabh Jain (github.com/rishabhsj)")
    print_lg("="*60)

    # ── INITIALISE FEATURES ───────────────────────────────────────────────────
    ##> ------ Rishabh Jain : rishabhsj - Feature (Startup initialisation) ------

    # Feature 5: Init SQLite DB
    init_db()
    print_lg("✅ SQLite database ready")

    # Feature 1: Build candidate profile for AI scorer
    candidate_profile = build_candidate_profile({
        "name": name, "current_role": current_role, "education": education,
        "experience_years": experience_years, "skills": skills,
        "preferred_roles": preferred_roles, "profile_summary": profile_summary
    })
    if enable_ai_scoring:
        print_lg(f"🧠 AI scoring ON — threshold {ai_match_threshold}/100 using {ai_scoring_model}")
    if enable_salary_filter:
        ceiling = "unlimited" if max_salary == -1 else f"{max_salary:,}"
        print_lg(f"💰 Salary filter ON — {min_salary:,} to {ceiling}")
    if enable_slack_notifications:
        print_lg("🔔 Slack notifications ON")
    if enable_discord_notifications:
        print_lg("🔔 Discord notifications ON")

    # Feature 3: Start email digest scheduler
    if enable_email_digest and digest_recipient_email and digest_sender_email:
        start_digest_scheduler(
            send_time=digest_send_time,
            sender_email=digest_sender_email,
            sender_password=digest_sender_password,
            recipient_email=digest_recipient_email,
            db_stats_fn=get_stats,
            db_today_fn=get_applications_today,
            smtp_server=digest_smtp_server,
            smtp_port=digest_smtp_port
        )
        print_lg(f"📧 Email digest scheduled daily at {digest_send_time} → {digest_recipient_email}")
    ##<

    # Create 'all resumes/default' folder if missing
    os.makedirs(os.path.join("all resumes", "default"), exist_ok=True)

    # Warn if resume is missing
    if not os.path.exists(default_resume_path):
        pyautogui.alert(
            f'Resume not found at:\n"{default_resume_path}"\n\n'
            'The bot will continue using your previous LinkedIn resume.',
            "Missing Resume", "OK"
        )

    # Launch browser and log in
    driver = create_driver()
    try:
        linkedin_login(driver)

        # Randomise search order if configured
        terms = list(search_terms)
        if randomize_search_order:
            shuffle(terms)

        # Run through all search terms
        for term in terms:
            if easy_apply_jobs_limit != -1 and total_applied >= easy_apply_jobs_limit:
                print_lg(f"Global application limit {easy_apply_jobs_limit} reached — stopping.")
                break
            apply_to_jobs(driver, term)
            random_delay(3, 6)

    except KeyboardInterrupt:
        print_lg("\nBot stopped by user (KeyboardInterrupt).")
    except Exception as e:
        print_lg(f"\nUnexpected error: {e}")
        import traceback; traceback.print_exc()
    finally:
        print_session_summary()
        try:
            driver.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()
