from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

def scrape_all_universities():
    """Scrape job listings from Funnish university websites."""
    all_jobs = []

    with sync_playwright() as p:
        # headless = True means no browser window appears
        browser = p.chromium.launch(headless=True)

        all_jobs += scrape_helsinki(browser)
        all_jobs += scrape_aalto(browser)
        all_jobs += scrape_academic_positions(browser)

        browser.close()

    return all_jobs

def scrape_helsinki(browser):
    """University of Helsinki - jobs.helsinki.fi (JavaScript-rendered)"""
    print("  Scraping: University of Helsinki")
    jobs = []

    try:
        page = browser.new_page()
        page.goto("https://jobs.helsinki.fi/search", timeout = 30000)

        # Wait until job listings appear in the DOM
        page.wait_for_selector(".job-card, . jobCard, [data-testid = 'job-listing']",
                               timeout = 15000)
        html = page.content()
        page.close()

        soup = BeautifulSoup(html, "html.parser")

        #Helsinki's SAP SuccessFactors renders jobs as cards
        #Try multiple possible selectors since the HTML structure can change
        cards = (soup.select(".job-card") or
                 soup.select(".jobCard") or
                 soup.select("[class*='job']"))
        
        for card in cards[:8]:
            title_el = card.select_one("h2, h3, [class*='title]")
            link_el = card.select_one("a[href]")
            title = title_el.get_text(strip=True) if title_el else "Unknown title"
            url = link_el["href"] if link_el else ""
            if url and not url.startswith("http"):
                url = "https://jobs.helsinki.fi" + url

            jobs.append({
                "source":   "University of Helsinki",
                "title":    title,
                "url":      url,
                "company":  "University of Helsinki",
                "location": "Helsinki, Finland",
                "deadline": "See listing",
                "raw_text": card.get_text(separator = " ", strip = True),
            })

    except Exception as e:
        print(f"  Warning: Helsinki scrape failed - {e}")
    
    print(f"  => {len(jobs)} jobs from University of Helsinki")
    return jobs


def scrape_aalto(browser):
    """Aalto University - aalto.fi/en/open-positions (JavaScript via Workday)"""
    print("  scraping: Aalto University")
    jobs =[]

    try:
        page = browser.new_page()
        page.goto("https://www.aalto.fi/en/open-positions", timeout=30000)
        page.wait_for_load_state("networkidle", timeout=15000)
        html = page.content()
        page.close()

        soup = BeautifulSoup(html, "html.parser")

        # Aalto lists positions as anchor links on this page
        for a in soup.select("a[href*='workday']")[:8]:
            title = a.get_text(strip=True)
            url   = a.get("href", "")
            if not title or len(title) < 5:
                continue

            jobs.append({
                "source":   "Aalto University",
                "title":    title,
                "url":      url,
                "company":  "Aalto University",
                "location": "Espoo, Finland",
                "deadline": "See listing",
                "raw_text": title,
            })

    except Exception as e:
        print(f"  Warning: Aalto scrape failed — {e}")

    print(f"  → {len(jobs)} jobs from Aalto University")
    return jobs

def scrape_academic_positions(browser):
    """Academic Positions — aggregates all Finnish universities (static HTML)"""
    print("  Scraping: Academic Positions Finland")
    jobs = []

    try:
        page = browser.new_page()
        # This page is mostly static HTML — much easier to parse
        page.goto("https://academicpositions.com/jobs/country/finland",
                  timeout=30000)
        page.wait_for_load_state("domcontentloaded", timeout=10000)
        html = page.content()
        page.close()

        soup = BeautifulSoup(html, "html.parser")

        for card in soup.select("article, .job-item, [class*='position']")[:8]:
            title_el = card.select_one("h2, h3, a")
            link_el  = card.select_one("a[href]")
            title = title_el.get_text(strip=True) if title_el else "Unknown"
            url   = link_el["href"] if link_el else ""
            if url and not url.startswith("http"):
                url = "https://academicpositions.com" + url

            jobs.append({
                "source":   "Academic Positions",
                "title":    title,
                "url":      url,
                "company":  "Finnish University",
                "location": "Finland",
                "deadline": "See listing",
                "raw_text": card.get_text(separator=" ", strip=True),
            })

    except Exception as e:
        print(f"  Warning: Academic Positions scrape failed — {e}")

    print(f"  → {len(jobs)} jobs from Academic Positions")
    return jobs