import gspread
from datetime import datetime
from config import CREDENTIALS_PATH, GOOGLE_SHEET_ID, SHEET_NAME

HEADERS = [
    "Date Found", "Source", "Job Title", "Company",
    "Location", "Deadline", "Score (1-10)",
    "Summary", "Compatibility Reason", "URL"
]

def get_sheet():
    """Connect to Google Sheets and return the worksheet."""
    gc = gspread.service_account(filename = CREDENTIALS_PATH)
    spreadsheet = gc.open_by_key(GOOGLE_SHEET_ID)
    try:
        worksheet = spreadsheet.worksheet(SHEET_NAME)
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(title = SHEET_NAME, rows = 500, cols = len(HEADERS))
    return worksheet


def ensure_headers(worksheet):
    """Add header row if the sheet is empty."""
    existing = worksheet.row_values(1)
    if not existing:
        worksheet.append_row(HEADERS)


def get_existing_urls(worksheet):
    """Return all URLs already in the sheet to avoid duplicates."""
    url_col = HEADERS.index("URL") + 1 # 1-indexed
    values = worksheet.col_values(url_col)
    return set(values[1:]) # skip header row


def write_jobs(jobs):
    """Write filtered jobs to the sheet, skipping duplicates."""
    worksheet = get_sheet()
    ensure_headers(worksheet)
    existing_urls = get_existing_urls(worksheet)

    added = 0
    skipped = 0

    for job in jobs:
        if job["url"] in existing_urls:
            skipped += 1
            continue
        
        row = [
            datetime.now().strftime("%Y-%m-%d"),
            job["source"],
            job["title"],
            job["company"],
            job["location"],
            job["deadline"],
            job["compatibility_score"],
            job["summary"],
            job["compatibility_reason"],
            job["url"],
        ]
        worksheet.append_row(row)
        existing_urls.add(job["url"])
        added += 1

    return added, skipped