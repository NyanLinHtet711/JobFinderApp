"""
reminders.py — Email & terminal reminders for upcoming interviews and follow-ups.

Email sending uses Python's built-in smtplib with Gmail (or any SMTP server).
Configure via environment variables or config.py.
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta

from database import upcoming_interviews, list_jobs


# ─── CONFIG ──────────────────────────────────────────────────────────────────
# Set these as environment variables or replace directly for testing:
#   SMTP_USER=you@gmail.com
#   SMTP_PASS=your_app_password
#   REMINDER_TO=you@gmail.com

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
REMINDER_TO = os.getenv("REMINDER_TO", SMTP_USER)


# ─── TERMINAL REMINDERS ───────────────────────────────────────────────────────

def print_reminders(days=3):
    """Print upcoming interviews and stale applications to terminal."""
    sep = "─" * 48
    print(f"\n{'🔔  REMINDERS':^48}")
    print(sep)

    # Upcoming interviews
    interviews = upcoming_interviews(days=days)
    if interviews:
        print(f"\n📅  Interviews in the next {days} day(s):\n")
        for row in interviews:
            dt = row["scheduled_at"]
            print(f"  • {row['company']} — {row['role']}")
            print(f"    Round     : {row['round']}")
            print(f"    When      : {dt}")
            if row["interviewer"]:
                print(f"    With      : {row['interviewer']}")
            print()
    else:
        print(f"\n  No interviews in the next {days} days. 📭")

    # Stale applications (Applied > 14 days, no update)
    stale = _stale_applications(days=14)
    if stale:
        print(f"\n⏳  Applications with no update for 14+ days:\n")
        for row in stale:
            print(f"  • [{row['id']}] {row['company']} — {row['role']}")
            print(f"    Status    : {row['status']}")
            print(f"    Last update : {row['updated_at']}")
            print()

    print(sep)


def _stale_applications(days=14):
    """Jobs in 'Applied' status not updated in N days."""
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    all_jobs = list_jobs(status="Applied")
    return [j for j in all_jobs if j["updated_at"] < cutoff]


# ─── EMAIL REMINDERS ──────────────────────────────────────────────────────────

def _build_email_body(interviews, stale):
    lines = ["<h2>🗓 Job Tracker Reminders</h2>"]

    if interviews:
        lines.append("<h3>📅 Upcoming Interviews</h3><ul>")
        for row in interviews:
            lines.append(
                f"<li><b>{row['company']}</b> — {row['role']}<br>"
                f"Round: {row['round']} | When: {row['scheduled_at']}"
                + (f" | With: {row['interviewer']}" if row['interviewer'] else "")
                + "</li>"
            )
        lines.append("</ul>")
    else:
        lines.append("<p>No upcoming interviews in the next 3 days.</p>")

    if stale:
        lines.append("<h3>⏳ Stale Applications (14+ days)</h3><ul>")
        for row in stale:
            lines.append(
                f"<li><b>{row['company']}</b> — {row['role']} "
                f"[{row['status']}] last updated {row['updated_at']}</li>"
            )
        lines.append("</ul>")

    lines.append("<p><i>Sent by your Job Tracker 🤖</i></p>")
    return "\n".join(lines)


def send_reminder_email():
    """Send an HTML reminder email via SMTP."""
    if not SMTP_USER or not SMTP_PASS:
        print("⚠️  SMTP credentials not configured. Set SMTP_USER and SMTP_PASS env vars.")
        print("   Falling back to terminal reminders.\n")
        print_reminders()
        return

    interviews = upcoming_interviews(days=3)
    stale      = _stale_applications(days=14)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🔔 Job Tracker Daily Reminder — {datetime.now().strftime('%b %d')}"
    msg["From"]    = SMTP_USER
    msg["To"]      = REMINDER_TO

    html_body = _build_email_body(interviews, stale)
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, REMINDER_TO, msg.as_string())
        print(f"✅  Reminder email sent to {REMINDER_TO}")
    except Exception as e:
        print(f"❌  Failed to send email: {e}")
