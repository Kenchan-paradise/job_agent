import os
from config import CV_PATH, PREFERENCES
from cv_reader import load_cv
from rss_fetcher import fetch_all_jobs
from analyzer import filter_and_analyze
from sheets_writer import write_jobs
from scraper import scrape_all_universities

def main():
    print("=== Job Search Agent ===\n")

    # Step 1: Load CV
    print("1. Loading CV...")
    if not os.path.exists(CV_PATH):
        print(f"Error: CV not found at '{CV_PATH}'")
        print("Place your PDF CV in the cv/ folder and rename it to your_cv.pdf")
        return
    cv_text = load_cv(CV_PATH)
    print(f"  CV loaded ({len(cv_text)} characters)\n")

    # Step 2: Fetch jobs from RSS feeds
    print("2. Fetching jobs...")

    print("  RSS feeds:")
    rss_jobs = fetch_all_jobs()

    print("\n  University websites:")
    uni_jobs = scrape_all_universities()

    jobs = rss_jobs + uni_jobs
    seen = set()
    jobs = [j for j in jobs if j["url"] not in seen and not seen.add(j["url"])]
    print(f"\n  Total jobs fetched: {len(jobs)}")

    if not jobs:
        print("No jobs found. Check your RSS feedURLs in config.py.")
        return
    
    # Step 3: Analyze Compatibility with Claude
    print("3. Analyzing compatibility with Claude...")
    matched_jobs = filter_and_analyze(jobs, cv_text, PREFERENCES)
    print(f"\n  Matched jobs (above threshold): {len(matched_jobs)}\n")

    if not matched_jobs:
        print("No jobs passed the compatibility threshold.")
        print("Try lowering COMPATIBILITY_THRESHOLD in config.py")
        return
    
    # Step 4: Write to Google Sheets
    print("4. Writing to Google Sheets...")
    added, skipped = write_jobs(matched_jobs)
    print(f"   Added: {added} new jobs")
    print(f"   Skpped: {skipped} duplicates\n")

    print("=== Done. Open your Google Sheet to see results. ===")

if __name__ == "__main__":
    main()