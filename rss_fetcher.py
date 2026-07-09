import feedparser
from config import RSS_FEEDS, MAX_JOBS_PER_FEED

# Browser-like header to avoid blocks
feedparser.USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

#____overall operation____
def fetch_all_jobs():
    all_jobs =[]
    seen_urls = set() #deduplicate across feeds

    for feed_config in RSS_FEEDS:
        source = feed_config["source"]
        url = feed_config["url"]
        print(f"  Fetching RSS: {source}")

        feed = feedparser.parse(url)
        count = 0
        
        for entry in feed.entries:
            if count >= MAX_JOBS_PER_FEED:
                break

            job_url = getattr(entry, "link", "")
            if not job_url or job_url in seen_urls:
                continue
            seen_urls.add(job_url)

            all_jobs.append({
                "source": source,
                "title": getattr(entry, "title", "No title",),
                "url": job_url,
                "company": getattr(entry, "author", "Unknown"),
                "location": _extract_location(entry),
                "deadline": getattr(entry, "published", "Not specified"),
                "raw_text": _extract_description(entry),
            })
            count += 1
    
        print(f" => {count} jobs fetched from {source}")

    return all_jobs

#____functions____
def _extract_location(entry):
    if hasattr(entry, "location"):
        return entry.location
    # Try to find location in summary text
    summary = getattr(entry, "summary", "")
    for keyword in ["Helsinki", "Espoo", "Tampere", "Turku", "Oulu", "Joensuu", "Kuopio", "Remote", "Finland"]:
        if keyword.lower() in summary.lower():
            return keyword
    return "Not specified"

def _extract_description(entry):
    # Get raw text for Claude to read
    summary = getattr(entry, "summary", "")
    content = ""
    if hasattr(entry, "content"):
        content = entry.content[0].get("value", "")
    return (summary + " " + content).strip()