"""
resume_parser.py — Extract keywords from a job description or resume text
and compare overlap.
"""

import re
from collections import Counter

# Common tech + soft skills keyword list (extend as needed)
KNOWN_SKILLS = {
    # Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust",
    "ruby", "php", "swift", "kotlin", "scala", "r", "matlab",
    # Web
    "react", "vue", "angular", "nextjs", "nodejs", "django", "flask",
    "fastapi", "express", "html", "css", "tailwind", "graphql", "rest",
    # Data / ML
    "sql", "postgresql", "mysql", "sqlite", "mongodb", "redis", "elasticsearch",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
    "spark", "hadoop", "dbt", "airflow", "kafka",
    # Cloud / DevOps
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ansible",
    "ci/cd", "github actions", "jenkins", "linux", "bash",
    # Tools
    "git", "jira", "figma", "tableau", "power bi", "excel", "looker",
    # Soft skills
    "communication", "leadership", "teamwork", "agile", "scrum", "kanban",
    "problem solving", "analytical", "collaboration", "mentoring",
}


def _clean(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s/#+]", " ", text)
    return text


def extract_keywords_from_text(text: str) -> list[str]:
    """Return known skills found in the given text (job description or resume)."""
    cleaned = _clean(text)
    found = []
    for skill in KNOWN_SKILLS:
        # Use word-boundary matching for multi-word skills too
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, cleaned):
            found.append(skill)
    return sorted(set(found))


def match_resume_to_job(resume_text: str, job_description: str) -> dict:
    """
    Compare resume vs job description keywords.
    Returns a dict with matched, missing, and match score.
    """
    resume_kws = set(extract_keywords_from_text(resume_text))
    job_kws    = set(extract_keywords_from_text(job_description))

    matched = resume_kws & job_kws
    missing = job_kws - resume_kws
    score   = round(len(matched) / len(job_kws) * 100, 1) if job_kws else 0.0

    return {
        "job_keywords"   : sorted(job_kws),
        "resume_keywords": sorted(resume_kws),
        "matched"        : sorted(matched),
        "missing"        : sorted(missing),
        "score"          : score,
    }


def print_match_report(resume_text: str, job_description: str, company=""):
    result = match_resume_to_job(resume_text, job_description)
    sep = "─" * 48
    title = f"Resume ↔ {company} Match Report" if company else "Resume Match Report"

    print(f"\n{title:^48}")
    print(sep)
    print(f"  Match Score  : {result['score']}%")
    print(f"  Job Keywords : {len(result['job_keywords'])}")
    print(f"  ✅ Matched   : {', '.join(result['matched']) or 'none'}")
    print(f"  ❌ Missing   : {', '.join(result['missing']) or 'none'}")
    print(sep)
    return result
