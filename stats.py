"""
stats.py — Pipeline analytics and reporting
"""

from database import get_conn, top_keywords


def pipeline_summary():
    """Count of jobs per status."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) as count FROM jobs GROUP BY status ORDER BY count DESC"
        ).fetchall()
    return {r["status"]: r["count"] for r in rows}


def response_rate():
    """% of Applied jobs that got at least a Phone Screen or further."""
    with get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        responded = conn.execute(
            """SELECT COUNT(*) FROM jobs
               WHERE status NOT IN ('Applied','Wishlist','Withdrawn')"""
        ).fetchone()[0]
    if total == 0:
        return 0.0
    return round(responded / total * 100, 1)


def avg_days_to_offer():
    """Average calendar days from 'Applied' date to Offer status."""
    with get_conn() as conn:
        row = conn.execute(
            """SELECT AVG(julianday(updated_at) - julianday(applied_at)) as avg_days
               FROM jobs WHERE status IN ('Offer','Accepted')"""
        ).fetchone()
    return round(row["avg_days"] or 0, 1)


def salary_stats():
    with get_conn() as conn:
        row = conn.execute(
            """SELECT
                 AVG(salary_min) as avg_min,
                 AVG(salary_max) as avg_max,
                 MAX(salary_max) as best_max,
                 MIN(salary_min) as lowest_min
               FROM jobs WHERE salary_min IS NOT NULL"""
        ).fetchone()
    return dict(row) if row else {}


def monthly_applications():
    """Applications grouped by month."""
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT strftime('%Y-%m', applied_at) as month, COUNT(*) as count
               FROM jobs GROUP BY month ORDER BY month"""
        ).fetchall()
    return [(r["month"], r["count"]) for r in rows]


def interview_pass_rate():
    """% of interviews with outcome 'Passed'."""
    with get_conn() as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM interviews WHERE outcome != 'Pending'"
        ).fetchone()[0]
        passed = conn.execute(
            "SELECT COUNT(*) FROM interviews WHERE outcome='Passed'"
        ).fetchone()[0]
    if total == 0:
        return 0.0
    return round(passed / total * 100, 1)


def print_dashboard():
    """Pretty-print a full stats dashboard to terminal."""
    sep = "─" * 48

    print(f"\n{'📊  JOB SEARCH DASHBOARD':^48}")
    print(sep)

    # Pipeline
    print("\n🔄  Pipeline Breakdown")
    pipeline = pipeline_summary()
    status_order = [
        "Wishlist", "Applied", "Phone Screen",
        "Interview", "Offer", "Accepted", "Rejected", "Withdrawn"
    ]
    total = sum(pipeline.values())
    for s in status_order:
        count = pipeline.get(s, 0)
        bar = "█" * count
        print(f"  {s:<14} {bar:<20} {count}")
    print(f"  {'TOTAL':<14} {'':20} {total}")

    # Key metrics
    print(f"\n📈  Key Metrics")
    print(f"  Response Rate       : {response_rate()}%")
    print(f"  Interview Pass Rate : {interview_pass_rate()}%")
    print(f"  Avg Days to Offer   : {avg_days_to_offer()} days")

    # Salary
    sal = salary_stats()
    if sal and sal.get("avg_min"):
        print(f"\n💰  Salary Insights (from job listings)")
        print(f"  Avg Range   : ${sal['avg_min']:,.0f} – ${sal['avg_max']:,.0f}")
        print(f"  Best Max    : ${sal['best_max']:,.0f}")

    # Monthly
    monthly = monthly_applications()
    if monthly:
        print(f"\n📅  Applications by Month")
        for month, count in monthly:
            bar = "▪" * count
            print(f"  {month}  {bar} ({count})")

    # Top keywords
    kws = top_keywords(10)
    if kws:
        print(f"\n🔑  Top 10 In-Demand Skills (from your job list)")
        for i, row in enumerate(kws, 1):
            print(f"  {i:>2}. {row['keyword']:<20} × {row['freq']}")

    print(f"\n{sep}\n")
