import os
import json
from datetime import datetime
from dotenv import load_dotenv
from anthropic import Anthropic
from sheets_writer import write_jobs
from deadline_filter import filter_expired_jobs

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

CV_SUMMARY = """
Candidate profile:
- Master's degree in Education, University of Helsinki
- Learning React and Python powered by Claude Code for daily task automation (beginner-intermediate)
- Background in instructional design and digital learning
- Located in Helsinki, open to hybrid or remote
- Languages: Japanese (native), English (fluent), Finnish (A2)
- Targeting: EdTech roles, instructional designer, learning technology,
  junior frontend developer, education coordinator
- Making sales pithes in start-up communities like Maria01 and Startup Sauna
- Open to: Finnish organisations, international remote roles
"""

SEARCH_QUERIES = [
    "EdTech job Finland 2026",
    "project coordinator Finland 2026",
    "quality assurance Finland 2026",
    "remote EdTech job Europe 2026",
    "research assistant doctoral educational psychology Finland 2026",
    "immersive experience project 2026"
]

def search_jobs_with_claude():
    """Use Claude's web search tool to find relevant job listings."""

    all_jobs = []

    for query in SEARCH_QUERIES:
        print(f"  Searching: {query}")

        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=600,
            tools=[{
                "type": "web_search_20250305",
                "name": "web_search"
            }],
            messages=[{
                "role": "user",
                "content": f"""Search for job listings using this query: "{query}"

Then extract up to 3 relevant job listings from the results.

My profile:
{CV_SUMMARY}

For each job found, respond with a JSON array only, no other text:
[
  {{
    "source": "<website name>",
    "title": "<job title>",
    "company": "<company name>",
    "location": "<location or Remote>",
    "url": "<direct link to the listing>",
    "deadline": "<application deadline if found, else Not specified>",
    "summary": "<what this role involves in under 100 words>",
    "compatibility_score": <integer 1-10 based on my profile>,
    "compatibility_reason": "<one sentence explaining the score>",
    "raw_text": "<key requirements from the listing>"
  }}
]

Only include jobs with compatibility_score 6 or above.
If no relevant jobs are found, return an empty array: []"""
            }]
        )

        # Extract text from response — handle tool use blocks
        text_content = ""
        for block in response.content:
            if hasattr(block, "text"):
                text_content += block.text

        if not text_content.strip():
            print(f"  No text response for: {query}")
            continue

        try:
            # Strip markdown fences if present
            clean = text_content.strip()
            clean = clean.replace("```json", "").replace("```", "").strip()

            # Find the JSON array in the response
            start = clean.find("[")
            end   = clean.rfind("]") + 1
            if start == -1 or end == 0:
                print(f"  No JSON array found for: {query}")
                continue

            jobs = json.loads(clean[start:end])
            print(f"  → {len(jobs)} jobs found")
            all_jobs.extend(jobs)

        except json.JSONDecodeError as e:
            print(f"  JSON parse error for '{query}': {e}")
            continue

    return all_jobs


def deduplicate(jobs):
    """Remove duplicate jobs by URL."""
    seen = set()
    unique = []
    for job in jobs:
        url = job.get("url", "")
        if url and url not in seen:
            seen.add(url)
            unique.append(job)
    return unique

def already_ran_today():
    """Check if the script already ran today."""
    flag_file = "logs/last_run.txt"
    os.makedirs("logs", exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    if os.path.exists(flag_file):
        with open(flag_file) as f:
            last_run = f.read().strip()
        if last_run == today:
            return True
    with open(flag_file, "w") as f:
        f.write(today)
    return False

def main():
    if already_ran_today():
        print("Already ran today. Skipping.")
        return
    
    print(f"=== Daily Job Search — {datetime.now().strftime('%Y-%m-%d %H:%M')} ===\n")

    print("Searching for jobs with Claude...\n")
    jobs = search_jobs_with_claude()

    jobs = deduplicate(jobs)
    print(f"\nTotal unique jobs found: {len(jobs)}")

    jobs = filter_expired_jobs(jobs)
    print(f"Jobs remaining after expiry screen: {len(jobs)}")

    if not jobs:
        print("No jobs found today.")
        return

    print("\nSaving to Google Sheets...")
    added, skipped = write_jobs(jobs)
    print(f"Added: {added} new jobs")
    print(f"Skipped: {skipped} duplicates (already in sheet)")
    print("\nDone. Open your Google Sheet to see today's results.")


if __name__ == "__main__":
    main()