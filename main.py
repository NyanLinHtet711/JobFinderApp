"""
main.py — Interactive CLI for the Job Application Tracker
Usage: python main.py
"""

import sys
from database import (
    init_db, add_job, update_status, update_notes, delete_job,
    get_job, list_jobs, add_interview, set_interview_outcome,
    get_interviews, add_contact, get_contacts,
    add_keywords, get_keywords, VALID_STATUSES
)
from stats import print_dashboard
from reminders import print_reminders, send_reminder_email
from resume_parser import extract_keywords_from_text, print_match_report


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def prompt(label, default=""):
    val = input(f"  {label}{f' [{default}]' if default else ''}: ").strip()
    return val if val else default


def choose(label, options):
    print(f"\n  {label}")
    for i, o in enumerate(options, 1):
        print(f"    {i}. {o}")
    while True:
        raw = input("  Pick a number: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print("  Invalid choice, try again.")


def job_row(j):
    sal = ""
    if j["salary_min"]:
        sal = f"  💰 ${j['salary_min']:,}–${j['salary_max']:,}" if j["salary_max"] else f"  💰 ${j['salary_min']:,}+"
    return (
        f"  [{j['id']:>3}] {j['company']:<22} {j['role']:<28} "
        f"{j['status']:<14} {j['applied_at']}{sal}"
    )


# ─── MENU ACTIONS ─────────────────────────────────────────────────────────────

def action_add_job():
    print("\n── Add New Job ──────────────────────────────")
    company  = prompt("Company *")
    role     = prompt("Role *")
    location = prompt("Location")
    url      = prompt("Job URL")
    sal_min  = prompt("Salary min (optional)")
    sal_max  = prompt("Salary max (optional)")
    notes    = prompt("Notes")
    resume   = prompt("Resume version used")

    jd_text  = input("  Paste job description (optional, press Enter twice when done):\n")

    job_id = add_job(
        company, role, location, url,
        int(sal_min) if sal_min else None,
        int(sal_max) if sal_max else None,
        notes, resume
    )

    # Auto-extract keywords from job description
    if jd_text.strip():
        kws = extract_keywords_from_text(jd_text)
        if kws:
            add_keywords(job_id, kws)
            print(f"  🔑  Auto-extracted keywords: {', '.join(kws)}")

    print(f"\n  ✅  Job added (ID {job_id}): {company} — {role}")


def action_list_jobs():
    print("\n── Job List ─────────────────────────────────")
    status_filter = input("  Filter by status (leave blank for all): ").strip() or None
    company_filter = input("  Filter by company name (leave blank for all): ").strip() or None
    jobs = list_jobs(status=status_filter, company=company_filter)
    if not jobs:
        print("  No jobs found.")
        return
    print(f"\n  {'ID':>4}  {'Company':<22} {'Role':<28} {'Status':<14} {'Applied'}")
    print("  " + "─" * 90)
    for j in jobs:
        print(job_row(j))
    print(f"\n  Total: {len(jobs)} job(s)")


def action_view_job():
    print("\n── View Job Detail ──────────────────────────")
    job_id = prompt("Job ID")
    job = get_job(int(job_id))
    if not job:
        print("  Job not found.")
        return

    print(f"\n  {'─'*48}")
    print(f"  🏢  {job['company']}  |  {job['role']}")
    print(f"  📍  {job['location'] or '—'}")
    print(f"  🔗  {job['url'] or '—'}")
    print(f"  📊  Status     : {job['status']}")
    print(f"  📅  Applied    : {job['applied_at']}")
    print(f"  🔄  Updated    : {job['updated_at']}")
    if job['salary_min']:
        print(f"  💰  Salary     : ${job['salary_min']:,} – ${job['salary_max']:,}")
    print(f"  📝  Notes      : {job['notes'] or '—'}")
    print(f"  📄  Resume     : {job['resume_used'] or '—'}")

    interviews = get_interviews(int(job_id))
    if interviews:
        print(f"\n  🗓  Interviews:")
        for i in interviews:
            print(f"    • {i['round']:<20} {i['scheduled_at']}  [{i['outcome']}]"
                  + (f"  with {i['interviewer']}" if i['interviewer'] else ""))

    contacts = get_contacts(int(job_id))
    if contacts:
        print(f"\n  👤  Contacts:")
        for c in contacts:
            print(f"    • {c['name']:<20} {c['title'] or '':<20} {c['email'] or ''}")

    kws = get_keywords(int(job_id))
    if kws:
        print(f"\n  🔑  Keywords: {', '.join(kws)}")

    print(f"  {'─'*48}")


def action_update_status():
    print("\n── Update Job Status ────────────────────────")
    job_id = prompt("Job ID")
    status = choose("New status:", VALID_STATUSES)
    update_status(int(job_id), status)
    print(f"  ✅  Status updated to '{status}'")


def action_update_notes():
    print("\n── Update Notes ─────────────────────────────")
    job_id = prompt("Job ID")
    notes = input("  New notes: ").strip()
    update_notes(int(job_id), notes)
    print("  ✅  Notes updated.")


def action_add_interview():
    print("\n── Add Interview ────────────────────────────")
    job_id      = prompt("Job ID")
    round_name  = choose("Round:", ["Phone Screen", "Technical", "System Design",
                                     "HR", "Take-home", "Final", "Other"])
    scheduled   = prompt("Scheduled date/time (YYYY-MM-DD HH:MM)")
    duration    = prompt("Duration (minutes)", "60")
    interviewer = prompt("Interviewer name(s)")
    notes       = prompt("Notes")
    iid = add_interview(int(job_id), round_name, scheduled,
                        int(duration), interviewer, notes)
    print(f"  ✅  Interview added (ID {iid}), job status → Interview")


def action_interview_outcome():
    print("\n── Set Interview Outcome ────────────────────")
    iid     = prompt("Interview ID")
    outcome = choose("Outcome:", ["Passed", "Failed", "Pending"])
    set_interview_outcome(int(iid), outcome)
    print(f"  ✅  Outcome set to '{outcome}'")


def action_add_contact():
    print("\n── Add Contact ──────────────────────────────")
    job_id   = prompt("Job ID")
    name     = prompt("Name *")
    title    = prompt("Title")
    email    = prompt("Email")
    linkedin = prompt("LinkedIn URL")
    notes    = prompt("Notes")
    add_contact(int(job_id), name, title, email, linkedin, notes)
    print("  ✅  Contact saved.")


def action_resume_match():
    print("\n── Resume vs Job Match ──────────────────────")
    job_id = prompt("Job ID (to pull stored keywords, or 0 to paste JD manually)")
    company = ""

    if int(job_id) > 0:
        job = get_job(int(job_id))
        if job:
            company = job["company"]
        stored_kws = get_keywords(int(job_id))
        job_desc = " ".join(stored_kws) if stored_kws else ""
        if not job_desc:
            print("  No keywords stored. Paste job description instead:")
            job_desc = input("  JD: ")
    else:
        job_desc = input("  Paste job description: ")

    print("  Paste your resume text (press Enter twice when done):")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    resume_text = " ".join(lines)

    print_match_report(resume_text, job_desc, company)


def action_delete_job():
    print("\n── Delete Job ───────────────────────────────")
    job_id = prompt("Job ID to delete")
    job = get_job(int(job_id))
    if not job:
        print("  Job not found.")
        return
    confirm = input(f"  Delete '{job['company']} — {job['role']}'? (yes/no): ")
    if confirm.lower() == "yes":
        delete_job(int(job_id))
        print("  ✅  Job deleted.")
    else:
        print("  Cancelled.")


def action_reminders():
    days = prompt("Check interviews in how many days?", "3")
    print_reminders(days=int(days))


def action_email_reminder():
    send_reminder_email()


# ─── MAIN MENU ────────────────────────────────────────────────────────────────

MENU = [
    ("Add a new job",             action_add_job),
    ("List / filter jobs",        action_list_jobs),
    ("View job detail",           action_view_job),
    ("Update job status",         action_update_status),
    ("Update job notes",          action_update_notes),
    ("Add interview",             action_add_interview),
    ("Set interview outcome",     action_interview_outcome),
    ("Add contact to job",        action_add_contact),
    ("Resume ↔ job match",        action_resume_match),
    ("📊  Dashboard / stats",     print_dashboard),
    ("🔔  Terminal reminders",    action_reminders),
    ("📧  Send email reminder",   action_email_reminder),
    ("Delete a job",              action_delete_job),
    ("Exit",                      None),
]


def main():
    init_db()
    print("\n" + "═" * 48)
    print("   💼  JOB APPLICATION TRACKER")
    print("═" * 48)

    while True:
        print("\n── Main Menu ────────────────────────────────")
        for i, (label, _) in enumerate(MENU, 1):
            print(f"  {i:>2}. {label}")

        raw = input("\n  Choice: ").strip()
        if not raw.isdigit() or not (1 <= int(raw) <= len(MENU)):
            print("  Invalid choice.")
            continue

        label, action = MENU[int(raw) - 1]
        if action is None:
            print("\n  Goodbye! Good luck with your job search. 🍀\n")
            sys.exit(0)

        try:
            action()
        except KeyboardInterrupt:
            print("\n  (cancelled)")
        except Exception as e:
            print(f"\n  ❌  Error: {e}")


if __name__ == "__main__":
    main()
