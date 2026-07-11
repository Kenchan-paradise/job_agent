import re
from datetime import datetime, date
from dateutil import parser as date_parser

NON_EXPIRING_PHRASES = [
    "rolling", "not specified", "open until filled", "ongoing",
    "no deadline", "until filled", "n/a", "unknown", "continuous",
]

def is_job_expired(deadline_text, today=None):
    if today is None:
        today = date.today()

    if not deadline_text or not deadline_text.strip():
        return False

    text = deadline_text.strip().lower()
    if any(phrase in text for phrase in NON_EXPIRING_PHRASES):
        return False

    try:
        parsed = date_parser.parse(deadline_text, fuzzy=True, default=datetime(today.year, 1, 1))
        parsed_date = parsed.date()
    except (ValueError, OverflowError):
        return False

    if parsed_date < today:
        has_year = bool(re.search(r"\b(19|20)\d{2}\b", deadline_text))
        if not has_year:
            parsed_date = parsed_date.replace(year=parsed_date.year + 1)

    return parsed_date < today


def filter_expired_jobs(jobs, deadline_key="deadline"):
    kept, dropped = [], []
    for job in jobs:
        if is_job_expired(job.get(deadline_key, "")):
            dropped.append(job)
        else:
            kept.append(job)

    if dropped:
        print(f"Screened out {len(dropped)} expired job(s):")
        for job in dropped:
            print(f"  - {job.get('title', '?')} (deadline: {job.get(deadline_key)})")

    return kept