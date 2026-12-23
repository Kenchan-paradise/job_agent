# Sample output

> **This is sample data.** The companies, listings, links and scores below are
> made up. The replies from Claude and the Google Sheet were simulated, and the
> real `daily_search.py` code processed them, so the format matches a real run.

## Terminal output

```
=== Daily Job Search — 2026-12-23 09:57 ===

Searching for jobs with Claude...

  Searching: EdTech job Finland 2026
  → 1 jobs found
  Searching: project coordinator Finland 2026
  → 1 jobs found
  Searching: quality assurance Finland 2026
  → 0 jobs found
  Searching: remote EdTech job Europe 2026
  → 2 jobs found
  Searching: research assistant doctoral educational psychology Finland 2026
  → 0 jobs found
  Searching: immersive experience project 2026
  → 0 jobs found

Total unique jobs found: 3
Screened out 1 expired job(s):
  - Digital Learning Assistant (deadline: 1 December 2026)
Jobs remaining after expiry screen: 2

Saving to Google Sheets...
Added: 2 new jobs
Skipped: 0 duplicates (already in sheet)

Done. Open your Google Sheet to see today's results.
```

The Learning Designer listing was returned by two searches but counted once, and
the Digital Learning Assistant listing was dropped because its deadline had
passed.

## Rows added to the Google Sheet

| Date Found | Source | Job Title | Company | Location | Deadline | Score (1-10) | Summary | Compatibility Reason | URL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-23 | Example Jobs Board | Learning Designer | Example Learning Oy | Helsinki (hybrid) | 31 January 2027 | 9 | Design online courses for adult learners. | Strong match with an education degree and instructional design background. | https://example.com/jobs/101 |
| 2026-12-23 | Example Jobs Board | Project Coordinator | Sample Education Ltd | Espoo | Rolling | 7 | Coordinate school pilot projects and partners. | Good match on education and coordination; some Finnish is needed. | https://example.com/jobs/102 |
