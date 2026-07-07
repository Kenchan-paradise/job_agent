import feedparser
from config import RSS_FEEDS, MAX_JOBS_PER_FEED

#____overall operation____
def fetch_all_jobs():
    """Fetch job listings from all configured RSS feeds."""
    all_jobs =[]
    seen_urls = set() #deduplicate across feeds

    for feed_config in RSS_FEEDS:
        source = feed_config["source"]
        url = feed_config["url"]

        print(f"  Fetching: {source} - {url}")
        feed = feedparser.parse(url)

        if feed.bozo:
            print(f"  Warning: feed may be malformed for {source}")
        
        count = 0
        for entry in feed.entries:
            if count >= MAX_JOBS_PER_FEED:
                break

            job_url = getattr(entry, "link", "")
            if job_url in seen_urls:
                continue
            seen_urls.add(job_url)

            job = {
                "source": source,
                "title": getattr(entry, "title", "No title",),
                "url": job_url,
                "company": _extract_company(entry),
                "location": _extract_location(entry),
                "deadline": _extract_deadline(entry),
                "raw_text": _extract_description(entry),
            }
            all_jobs.append(job)
            count += 1
    
        print(f" => {count} jobs fetched from {source}")

    return all_jobs

#____functions____
def _extract_company(entry):
    # Different feeds put company in different fields
    if hasattr(entry, "author"):
        return entry.author
    if hasattr(entry, "tags") and entry.tags:
        return entry.tags[0].get("term", "Unknown")
    return "Unknown"

def _extract_location(entry):
    if hasattr(entry, "location"):
        return entry.location
    # Try to find location in summary text
    summary = getattr(entry, "summary", "")
    for keyword in ["Helsinki", "Espoo", "Tampere", "Turku", "Oulu", "Joensuu", "Kuopio", "Remote", "Finland"]:
        if keyword.lower() in summary.lower():
            return keyword
    return "Not specified"


def _extract_deadline(entry):
    # Some feeds include deadline, most don't
    if hasattr(entry, "published"):
        return entry.published
    return "Not specified"

def _extract_description(entry):
    # Get raw text for Claude to read
    summary = getattr(entry, "summary", "")
    content = ""
    if hasattr(entry, "content"):
        content = entry.content[0].get("value", "")
    return (summary + " " + content).strip()

