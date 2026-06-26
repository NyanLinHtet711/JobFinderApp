# 💼 Job Application Tracker

A full-featured CLI app built with **Python + SQLite** to manage your entire job search — from wishlist to offer.

---

## 🗂 Project Structure

```
job_tracker/
├── main.py           # Interactive CLI menu (entry point)
├── database.py       # SQLite schema + all CRUD operations
├── stats.py          # Pipeline analytics & dashboard
├── resume_parser.py  # Keyword extraction & resume ↔ JD matching
├── reminders.py      # Terminal & email reminders
├── seed_demo.py      # Populate DB with demo data
├── jobs.db           # SQLite database (auto-created on first run)
└── README.md
```

---

## 🚀 Quick Start

```bash
# 1. No pip installs needed — uses Python stdlib only!

# 2. Run the tracker
python main.py

# 3. (Optional) Load demo data first
python seed_demo.py
python main.py
```

---

## ✨ Features

### Job Management
- Add jobs with company, role, location, URL, salary range, notes, resume version
- Filter & search by status or company
- Full detail view with interviews, contacts, and keywords

### Status Workflow
```
Wishlist → Applied → Phone Screen → Interview → Offer → Accepted
                                              ↘ Rejected / Withdrawn
```

### Interview Tracking
- Log each round (Phone Screen, Technical, System Design, HR, Final…)
- Record interviewer names, duration, notes
- Track outcome: Passed / Failed / Pending
- Auto-updates job status to "Interview" when added

### Contact Management
- Save recruiter/interviewer names, emails, LinkedIn URLs per job

### Resume ↔ Job Matching
- Paste a job description → auto-extracts 60+ known tech & soft skills
- Compare against your resume text → get a match score + missing keywords
- Helps you tailor your resume before applying

### 📊 Dashboard
```
📊  JOB SEARCH DASHBOARD
────────────────────────────────────────────────
🔄  Pipeline Breakdown
  Wishlist        █                     1
  Applied         ██                    2
  Interview       █                     1
  Offer           █                     1
  Rejected        █                     1
  TOTAL                                 6

📈  Key Metrics
  Response Rate       : 66.7%
  Interview Pass Rate : 75.0%
  Avg Days to Offer   : 18.5 days

💰  Salary Insights
  Avg Range   : $146,667 – $183,333

🔑  Top 10 In-Demand Skills
   1. python               × 5
   2. postgresql           × 5
   3. docker               × 5
   ...
```

### 🔔 Reminders
- **Terminal**: upcoming interviews + stale applications (14+ days without update)
- **Email**: daily HTML digest via Gmail SMTP (see config below)

---

## 📧 Email Setup (optional)

Set environment variables before running:

```bash
export SMTP_USER="you@gmail.com"
export SMTP_PASS="your_gmail_app_password"   # Generate at myaccount.google.com/apppasswords
export REMINDER_TO="you@gmail.com"

python main.py   # then choose option 12
```

> **Tip:** Use Gmail's "App Passwords" (not your main password) for SMTP access.

---

## 🗄 Database Schema

```sql
jobs         — core application record
interviews   — rounds per job (FK → jobs)
contacts     — people per job (FK → jobs)
keywords     — extracted skills per job (FK → jobs)
```

All FK relationships cascade on delete — removing a job cleans up its interviews, contacts, and keywords automatically.

---

## 🔧 Extending

| Idea | Where to add |
|------|-------------|
| Export to CSV | `stats.py` — query + `csv.writer` |
| Web UI (Flask) | New `app.py` using `database.py` functions |
| Notion/Airtable sync | `reminders.py` — add API call |
| Chrome extension import | `database.py` — `add_job()` via HTTP |
| GPT cover letter gen | `resume_parser.py` — add OpenAI call |
