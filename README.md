# Job Search Agent

An automated job search assistant built with Python and the Anthropic API. Once
a day it looks for job listings that match a candidate profile, scores how well
each one fits, and saves the results to a Google Sheet.

See [`examples/sample_output.md`](examples/sample_output.md) for what a run
looks like, using made-up listings.

## What this project does

Every morning, `daily_search.py` runs automatically via macOS's `launchd`
scheduler. It uses Claude's web search tool to look for job listings matching a
short candidate profile, and asks Claude to score each listing from 1 to 10 and
return only those scoring 6 or above. Listings whose deadline has passed are
screened out, and the rest are written to a Google Sheet, deduplicated by URL so
the same listing is not recorded twice.

## Repository structure

```
job_agent/
├── daily_search.py       Automated daily search: profile, queries, main script
├── deadline_filter.py    Screens out listings whose deadline has passed
├── sheets_writer.py      Writes rows to Google Sheets and skips duplicates
├── config.py             Google Sheets settings, plus settings for earlier code
├── analyzer.py           Not used by the daily search (see below)
├── cv_reader.py          Not used by the daily search (see below)
├── requirements.txt      Python dependencies
├── examples/             Sample output with made-up data
└── logs/                 Run logs and last-run guard file (gitignored)
```

You supply these yourself, and they are gitignored: `.env` (API key and sheet
ID) and `credentials/service_account.json` (Google service account key).

`analyzer.py` (scores a single listing against CV text) and `cv_reader.py`
(extracts text from a CV PDF) come from an earlier version that collected
listings from RSS feeds and web scraping. That version was replaced by the web
search approach, and nothing calls these two files at the moment.

## How the pieces connect

1. **`daily_search.py`** holds the candidate profile (`CV_SUMMARY`) and the
   search queries (`SEARCH_QUERIES`). It sends each query to Claude with the web
   search tool enabled, asking for a fixed JSON schema per listing (title,
   company, deadline, compatibility score, etc.).
2. Results are deduplicated by URL within the run.
3. **`deadline_filter.py`** then screens out listings whose deadline has already
   passed. Deadlines arrive as free text from the model (`"Apply by July 15"`,
   `"2026-06-07"`, `"Rolling"`, etc.), so the filter uses fuzzy date parsing and
   treats anything it cannot parse, or that is explicitly open-ended
   ("rolling", "not specified"), as non-expiring. This favours keeping a listing
   over silently dropping a valid one.
4. **`sheets_writer.py`** adds the remaining listings to the Google Sheet and
   skips any URL already there. It reads the sheet name, sheet ID and
   credentials path from **`config.py`**.
5. A guard file, `logs/last_run.txt`, stops the scheduled task from running more
   than once per day, which matters because each run consumes a non-trivial
   number of API tokens via the web search tool.

## Google Sheets setup

- Worksheet (tab) name: `Job Search Agent`, created automatically if missing
- Columns: Date Found, Source, Job Title, Company, Location, Deadline,
  Score (1-10), Summary, Compatibility Reason, URL
- The Google service account (`credentials/service_account.json`) must have
  Editor access to the sheet, and both the Google Sheets API and Google Drive
  API must be enabled in the associated Google Cloud project.

## Scheduling

The daily search runs via a macOS `launchd` agent
(`~/Library/LaunchAgents/com.jobagent.daily.plist`), configured to run
`daily_search.py` at 08:00 every day. The plist contains machine-specific paths,
so it is not included in this repository. Activate with:

```bash
launchctl load ~/Library/LaunchAgents/com.jobagent.daily.plist
```

## Running it

```bash
cd job_agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# .env must contain: ANTHROPIC_API_KEY=sk-...  and  GOOGLE_SHEET_ID=...

python daily_search.py
```

## Known constraints

- Web search tool calls consume significantly more tokens than plain text
  generation (roughly 10,000-20,000 tokens per query, since search result
  pages are read in full), which is why search queries are kept to a small,
  consolidated set rather than one query per site or role type.
- Job sites vary considerably in how scrapeable they are. An earlier version
  used RSS feeds and scraping, and was replaced by Claude's web search tool.
- Listings, deadlines and scores come from a language model, so check the
  original listing before applying.

## Next steps

Planned: a lightweight read-only API endpoint exposing the Google Sheet's
contents, to display results on a personal portfolio site alongside the
customer success agent project.
