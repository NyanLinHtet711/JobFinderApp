"""
seed_demo.py — Populate the DB with realistic demo data for testing.
Run: python seed_demo.py
"""

from database import (
    init_db, add_job, update_status, add_interview,
    set_interview_outcome, add_contact, add_keywords
)

init_db()

# ─── JOB 1: Offer stage ──────────────────────────────────────────────────────
j1 = add_job(
    company="Stripe", role="Senior Backend Engineer",
    location="Remote", url="https://stripe.com/jobs/1234",
    salary_min=160000, salary_max=200000,
    notes="Strong culture fit. Referred by ex-colleague.",
    resume_used="resume_v3_backend.pdf"
)
add_keywords(j1, ["python", "go", "postgresql", "kafka", "docker", "kubernetes",
                   "rest", "aws", "distributed systems"])
i1a = add_interview(j1, "Phone Screen", "2025-10-05 10:00", 45, "Sarah (Recruiter)")
set_interview_outcome(i1a, "Passed")
i1b = add_interview(j1, "Technical", "2025-10-12 14:00", 90, "Tom (Staff Eng)")
set_interview_outcome(i1b, "Passed")
i1c = add_interview(j1, "System Design", "2025-10-19 11:00", 60, "Lena (EM)")
set_interview_outcome(i1c, "Passed")
update_status(j1, "Offer")
add_contact(j1, "Sarah Kim", "Recruiter", "sarah.kim@stripe.com")
add_contact(j1, "Tom Richards", "Staff Engineer", "tom@stripe.com", "linkedin.com/in/tomr")

# ─── JOB 2: Interview stage ───────────────────────────────────────────────────
j2 = add_job(
    company="Notion", role="Data Engineer",
    location="San Francisco, CA", url="https://notion.so/careers/5678",
    salary_min=140000, salary_max=175000,
    notes="Exciting data infrastructure role.",
    resume_used="resume_v3_data.pdf"
)
add_keywords(j2, ["python", "sql", "dbt", "airflow", "spark", "bigquery",
                   "postgresql", "docker", "git", "communication"])
i2a = add_interview(j2, "Phone Screen", "2025-10-08 15:00", 30, "HR Team")
set_interview_outcome(i2a, "Passed")
add_interview(j2, "Technical", "2025-10-22 13:00", 90, "Data Platform Team")

# ─── JOB 3: Applied ───────────────────────────────────────────────────────────
j3 = add_job(
    company="Linear", role="Full Stack Engineer",
    location="Remote", url="https://linear.app/jobs",
    salary_min=130000, salary_max=160000,
    notes="Love their product. Cold application.",
    resume_used="resume_v2_fullstack.pdf"
)
add_keywords(j3, ["typescript", "react", "nextjs", "postgresql", "graphql",
                   "docker", "git", "agile"])

# ─── JOB 4: Rejected ──────────────────────────────────────────────────────────
j4 = add_job(
    company="Figma", role="Backend Engineer",
    location="San Francisco, CA",
    salary_min=150000, salary_max=190000,
    notes="Good process, tight competition.",
    resume_used="resume_v3_backend.pdf"
)
add_keywords(j4, ["python", "rust", "postgresql", "redis", "kubernetes", "aws"])
i4a = add_interview(j4, "Phone Screen", "2025-09-20 09:00", 45, "Recruiter")
set_interview_outcome(i4a, "Passed")
i4b = add_interview(j4, "Technical", "2025-09-27 11:00", 120, "Engineering Panel")
set_interview_outcome(i4b, "Failed")
update_status(j4, "Rejected")

# ─── JOB 5: Wishlist ──────────────────────────────────────────────────────────
j5 = add_job(
    company="Vercel", role="Platform Engineer",
    location="Remote", url="https://vercel.com/careers",
    salary_min=145000, salary_max=180000,
    notes="Haven't applied yet — waiting to tailor resume.",
)
add_keywords(j5, ["go", "rust", "kubernetes", "aws", "terraform",
                   "docker", "linux", "bash"])
update_status(j5, "Wishlist")

# ─── JOB 6: Applied (stale) ───────────────────────────────────────────────────
j6 = add_job(
    company="Airtable", role="ML Engineer",
    location="San Francisco, CA",
    salary_min=155000, salary_max=195000,
    notes="Applied weeks ago, no response yet.",
    resume_used="resume_v2_ml.pdf"
)
add_keywords(j6, ["python", "pytorch", "tensorflow", "scikit-learn",
                   "postgresql", "spark", "docker", "aws", "communication"])

print("\n✅  Demo data seeded successfully!")
print("   Run `python main.py` to explore the tracker.\n")
