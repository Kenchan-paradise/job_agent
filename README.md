# Job Search Agent

An automated job search assistant built with Python and the Anthropic API. It
finds job listings matching a candidate profile, scores their compatibility,
and saves qualifying results to a shared Google Sheet — with both a fully
automated daily workflow and a manual paste-and-process workflow.

## What this project does

Every morning, `daily_search.py` runs automatically via macOS's `launchd`
scheduler. It uses Claude's web search tool to look for job listings matching
a candidate's CV and stated preferences (defined in `config.py`), scores each
listing's compatibility on a 1-10 scale, and writes any listing scoring 6 or
above to a shared Google Sheet — deduplicated by URL so the same listing is
never recorded twice.

Separately, `processor.py` supports a manual workflow: paste a job listing's
text directly into the terminal, and Claude extracts structured fields, scores
compatibility the same way, saves the result to the same Google Sheet, and can
optionally draft a tailored cover letter.

## Repository structure

```
job_agent/
├── config.py                Candidate preferences, CV path, search queries
├── cv_reader.py                Extracts plain text from the CV PDF (via pdfplumber)
├── sheets_writer.py              Writes rows to Google Sheets; handles deduplication
├── deadline_filter.py               Screens out job listings whose deadline has passed
├── daily_search.py                    Automated morning search (Claude web search tool)
├── processor.py                         Manual paste-and-process workflow
├── cv/your_cv.pdf                         Candidate CV (gitignored)
├── credentials/service_account.json         Google service account key (gitignored)
├── cover_letters/                              Generated cover letter drafts
└── logs/                                         Daily run logs + last-run guard file
```

## How the pieces connect

1. **`config.py`** defines the candidate's search queries and preferences,
   read by both `daily_search.py` and `processor.py`.
2. **`daily_search.py`** sends each search query to Claude with the web search
   tool enabled, asking it to return a fixed JSON schema per listing found
   (title, company, deadline, compatibility score, etc.).
3. Before saving, **`deadline_filter.py`** screens out listings whose
   deadline has already passed. Deadlines arrive as free-text from the model
   (`"Apply by July 15"`, `"2026-06-07"`, `"Rolling"`, etc.), so the filter uses
   fuzzy date parsing and treats anything ambiguous or explicitly open-ended
   ("rolling", "not specified") as non-expiring by default — favouring keeping
   a listing over silently dropping a valid one.
4. Results are deduplicated by URL, then passed to **`sheets_writer.py`**,
   which writes new rows to the shared Google Sheet and skips anything already
   present.
5. **`processor.py`** offers the same scoring and sheet-writing pipeline for
   listings found manually while browsing, rather than via automated search,
   and can additionally draft a cover letter using **`cv_reader.py`**'s
   extracted CV text as context.
6. A guard file in `logs/last_run.txt` prevents the scheduled task from
   accidentally running more than once per day, which matters because each
   run consumes a non-trivial number of API tokens via the web search tool.

## Google Sheets setup

- Sheet name: `Job Search Agent`
- Columns: Date Found, Source, Job Title, Company, Location, Deadline,
  Score (1-10), Summary, Compatibility Reason, URL
- The Google service account (`credentials/service_account.json`) must have
  Editor access to the sheet, and both the Google Sheets API and Google Drive
  API must be enabled in the associated Google Cloud project.

## Scheduling

The daily search runs via a macOS `launchd` agent
(`~/Library/LaunchAgents/com.jobagent.daily.plist`), configured to run
`daily_search.py` at 08:00 every day. Activate with:

```bash
launchctl load ~/Library/LaunchAgents/com.jobagent.daily.plist
```

## Running it

```bash
cd job_agent
python3 -m venv .venv
source .venv/bin/activate
pip install anthropic python-dotenv feedparser pdfplumber gspread beautifulsoup4 requests python-dateutil

# .env must contain: ANTHROPIC_API_KEY=sk-...  and  GOOGLE_SHEET_ID=...

# Automated daily search
python daily_search.py

# Manual paste-and-process
python processor.py
```

## Known constraints

- Web search tool calls consume significantly more tokens than plain text
  generation (roughly 10,000-20,000 tokens per query, since search result
  pages are read in full), which is why search queries are kept to a small,
  consolidated set rather than one query per site or role type.
- Job sites vary considerably in how scrapeable they are — some (e.g.
  University of Helsinki's listings) work reliably with `requests` and
  BeautifulSoup, while others rely on frameworks that block simple scraping,
  which is part of why the manual `processor.py` workflow exists alongside
  full automation.

## Next steps

Planned: a lightweight read-only API endpoint exposing the Google Sheet's
contents, to display results on a personal portfolio site alongside the
customer success agent project.
