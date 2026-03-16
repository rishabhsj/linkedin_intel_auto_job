##> ------ Rishabh Jain : rishabhsj - Feature (Notifications: Slack, Discord, Email Digest) ------
'''
modules/notifier.py
Sends Slack/Discord webhook messages after each application attempt,
and a rich HTML email digest at a scheduled time each day.
'''

import json
import smtplib
import threading
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

try:
    import schedule
    SCHEDULE_AVAILABLE = True
except ImportError:
    SCHEDULE_AVAILABLE = False


# ── SLACK ──────────────────────────────────────────────────────────────────────

def send_slack_notification(
    webhook_url: str,
    job_title: str,
    company: str,
    location: str = '',
    status: str = 'applied',
    ai_score: int | None = None,
    job_url: str = ''
) -> bool:
    '''
    Sends a formatted Slack Block Kit message via incoming webhook.
    Returns True on success, False on any error.
    - `webhook_url`: Slack incoming webhook URL (create at api.slack.com/apps)
    - `status`: "applied", "skipped", or "failed"
    '''
    if not REQUESTS_AVAILABLE or not webhook_url:
        return False

    emoji = {"applied": "✅", "skipped": "⏭️", "failed": "❌"}.get(status, "📌")
    score_text = f"   |   🧠 AI: *{ai_score}/100*" if ai_score is not None else ""
    link_text = f"\n<{job_url}|View Job Posting>" if job_url else ""

    payload = {"blocks": [
        {"type": "section", "text": {"type": "mrkdwn",
            "text": (
                f"{emoji} *{status.upper()}* — *{job_title}* at *{company}*\n"
                f"📍 {location or 'Location not specified'}{score_text}{link_text}"
            )}},
        {"type": "divider"}
    ]}

    try:
        r = requests.post(webhook_url, data=json.dumps(payload),
                          headers={"Content-Type": "application/json"}, timeout=5)
        return r.status_code == 200
    except Exception as e:
        print(f"[Notifier] Slack error: {e}")
        return False


# ── DISCORD ────────────────────────────────────────────────────────────────────

def send_discord_notification(
    webhook_url: str,
    job_title: str,
    company: str,
    location: str = '',
    status: str = 'applied',
    ai_score: int | None = None,
    job_url: str = ''
) -> bool:
    '''
    Sends a Discord embed message via webhook.
    Returns True on success, False on any error.
    - `webhook_url`: Discord webhook URL (Server Settings > Integrations > Webhooks)
    - `status`: "applied", "skipped", or "failed"
    '''
    if not REQUESTS_AVAILABLE or not webhook_url:
        return False

    color = {"applied": 3066993, "skipped": 15844367, "failed": 15158332}.get(status, 3447003)
    emoji = {"applied": "✅", "skipped": "⏭️", "failed": "❌"}.get(status, "📌")
    score_line = f"**AI Match Score:** {ai_score}/100\n" if ai_score is not None else ""

    embed = {
        "title": f"{emoji} {status.upper()}: {job_title}",
        "description": f"**Company:** {company}\n**Location:** {location or 'N/A'}\n{score_line}",
        "color": color,
        "timestamp": datetime.utcnow().isoformat(),
        "footer": {"text": "LinkedIntel Auto Applier by rishabhsj"}
    }
    if job_url:
        embed["url"] = job_url

    try:
        r = requests.post(webhook_url, data=json.dumps({"embeds": [embed]}),
                          headers={"Content-Type": "application/json"}, timeout=5)
        return r.status_code in (200, 204)
    except Exception as e:
        print(f"[Notifier] Discord error: {e}")
        return False


# ── UNIFIED DISPATCHER ─────────────────────────────────────────────────────────

def send_notification(
    job_title: str, company: str, location: str = '',
    status: str = 'applied', ai_score: int | None = None, job_url: str = '',
    slack_webhook: str = '', discord_webhook: str = '',
    enable_slack: bool = False, enable_discord: bool = False,
    notification_level: str = 'applied'
) -> None:
    '''
    Unified dispatcher. Sends to Slack and/or Discord based on config flags and level.
    - `notification_level`: "all" | "applied" | "failed"
    '''
    should_notify = (
        notification_level == "all" or
        (notification_level == "applied" and status == "applied") or
        (notification_level == "failed" and status == "failed")
    )
    if not should_notify:
        return
    if enable_slack and slack_webhook:
        send_slack_notification(slack_webhook, job_title, company, location, status, ai_score, job_url)
    if enable_discord and discord_webhook:
        send_discord_notification(discord_webhook, job_title, company, location, status, ai_score, job_url)


# ── EMAIL DIGEST ───────────────────────────────────────────────────────────────

def _build_digest_html(stats: dict, apps_today: list[dict]) -> str:
    '''
    Builds the HTML body for the daily digest email.
    - `stats`: from db_handler.get_stats()
    - `apps_today`: from db_handler.get_applications_today()
    '''
    today_str = datetime.now().strftime("%A, %d %B %Y")
    applied  = [a for a in apps_today if a["status"] == "applied"]
    skipped  = [a for a in apps_today if a["status"] == "skipped"]
    failed   = [a for a in apps_today if a["status"] == "failed"]

    rows = ""
    for a in applied[:25]:
        score = a.get("ai_match_score")
        badge = (
            f'<span style="background:#4CAF50;color:#fff;padding:1px 7px;border-radius:10px;font-size:11px">{score}</span>'
            if score else "—"
        )
        rows += f"""<tr>
            <td style="padding:7px 10px;border-bottom:1px solid #eee">{a.get('job_title','')}</td>
            <td style="padding:7px 10px;border-bottom:1px solid #eee">{a.get('company','')}</td>
            <td style="padding:7px 10px;border-bottom:1px solid #eee">{a.get('location','')}</td>
            <td style="padding:7px 10px;border-bottom:1px solid #eee;text-align:center">{badge}</td>
        </tr>"""
    overflow = f"<p style='color:#aaa;font-size:11px'>...and {len(applied)-25} more</p>" if len(applied) > 25 else ""
    table_html = (
        f"""<table style="width:100%;border-collapse:collapse;font-size:13px">
        <thead><tr style="background:#f5f5f5">
            <th style="padding:8px 10px;text-align:left">Title</th>
            <th style="padding:8px 10px;text-align:left">Company</th>
            <th style="padding:8px 10px;text-align:left">Location</th>
            <th style="padding:8px 10px;text-align:center">AI Score</th>
        </tr></thead><tbody>{rows}</tbody></table>{overflow}"""
        if applied else "<p style='color:#aaa'>No applications today.</p>"
    )

    return f"""<html><body style="font-family:Arial,sans-serif;max-width:680px;margin:auto;color:#333">
<div style="background:#0077B5;padding:20px 28px;border-radius:8px 8px 0 0">
  <h2 style="color:#fff;margin:0">📊 LinkedIntel Daily Digest</h2>
  <p style="color:#cce5ff;margin:4px 0 0;font-size:13px">{today_str}</p>
</div>
<div style="background:#f9f9f9;padding:20px 28px;border:1px solid #ddd;border-top:none">
  <div style="display:flex;gap:12px;flex-wrap:wrap">
    {"".join(f'<div style="background:#fff;border-radius:8px;padding:14px 20px;border-left:4px solid {c};flex:1;min-width:100px;text-align:center"><div style="font-size:30px;font-weight:700;color:{c}">{v}</div><div style="color:#888;font-size:12px;margin-top:4px">{l}</div></div>'
             for c,v,l in [("#4CAF50",len(applied),"Applied"),("#FF9800",len(skipped),"Skipped"),
                            ("#f44336",len(failed),"Failed"),("#0077B5",stats.get("total",0),"All Time")])}
  </div>
</div>
<div style="padding:20px 28px;background:#fff;border:1px solid #ddd;border-top:none">
  <h3 style="margin-top:0">Jobs Applied Today</h3>{table_html}
</div>
<div style="padding:14px 28px;background:#f0f0f0;border-radius:0 0 8px 8px;text-align:center;color:#aaa;font-size:11px">
  LinkedIntel by Rishabh Jain &nbsp;·&nbsp;
  <a href="https://github.com/rishabhsj" style="color:#0077B5">github.com/rishabhsj</a>
</div>
</body></html>"""


def send_email_digest(
    sender_email: str,
    sender_password: str,
    recipient_email: str,
    stats: dict,
    apps_today: list[dict],
    smtp_server: str = "smtp.gmail.com",
    smtp_port: int = 587
) -> bool:
    '''
    Sends the HTML daily digest email via SMTP/TLS.
    For Gmail: enable App Passwords at myaccount.google.com/apppasswords.
    Returns True on success, False on failure.
    '''
    if not all([sender_email, sender_password, recipient_email]):
        print("[Notifier] Email digest: missing credentials — skipping.")
        return False
    try:
        today = datetime.now().strftime("%d %b %Y")
        count = len([a for a in apps_today if a["status"] == "applied"])
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"📊 LinkedIntel Digest — {count} applications · {today}"
        msg["From"] = sender_email
        msg["To"] = recipient_email
        msg.attach(MIMEText(_build_digest_html(stats, apps_today), "html"))
        with smtplib.SMTP(smtp_server, smtp_port) as srv:
            srv.ehlo(); srv.starttls(); srv.login(sender_email, sender_password)
            srv.sendmail(sender_email, recipient_email, msg.as_string())
        print(f"[Notifier] Daily digest sent → {recipient_email}")
        return True
    except Exception as e:
        print(f"[Notifier] Email digest failed: {e}")
        return False


def start_digest_scheduler(
    send_time: str,
    sender_email: str,
    sender_password: str,
    recipient_email: str,
    db_stats_fn,
    db_today_fn,
    smtp_server: str = "smtp.gmail.com",
    smtp_port: int = 587
) -> None:
    '''
    Starts a background daemon thread that fires the email digest at `send_time` each day.
    Requires the `schedule` package (pip install schedule).
    - `send_time`: "HH:MM" 24-hour format, e.g. "18:00"
    - `db_stats_fn`: callable → stats dict  (pass db_handler.get_stats)
    - `db_today_fn`: callable → today list  (pass db_handler.get_applications_today)
    '''
    if not SCHEDULE_AVAILABLE:
        print("[Notifier] 'schedule' package not installed. Run: pip install schedule")
        return

    def job():
        send_email_digest(sender_email, sender_password, recipient_email,
                          db_stats_fn(), db_today_fn(), smtp_server, smtp_port)

    schedule.every().day.at(send_time).do(job)

    def runner():
        print(f"[Notifier] Email digest scheduler started — fires daily at {send_time}")
        while True:
            schedule.run_pending()
            time.sleep(30)

    t = threading.Thread(target=runner, daemon=True)
    t.start()

##<
