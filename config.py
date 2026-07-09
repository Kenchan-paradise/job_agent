import os
from dotenv import load_dotenv

load_dotenv()

#____Your CV and preferences____
CV_PATH = "cv/your_cv.pdf"

PREFERENCES = """
- Master's degree in Education from University of Helsinki
- AI agent development using Python and Anthropic's Claude
- Passionate about project management and coordinating teams
- Interested in EdTech, instructional design, learning technology
- Open to quality assurance or UX/UI improvement, as well as project coordination related to education
- Located in Helsinki, open to remote and relocation opportunities in EU
- Languages: Japanese (native), English (fluent), Finnish (basic/A2)
"""

#____RSS feeds to search____
RSS_FEEDS = [
    # Indeed Finland - education
    {
        "source": "Indeed Finland",
        "url": "https://rss.indeed.com/rss?q=education+technology&l=Helsinki%2C+Finland&lang=en"
    },
    {
        "source": "Indeed Finland",
        "url": "https://rss.indeed.com/rss?q=project+coordinator&l=Helsinki%2C+Finland&lang=en"
    },
    {
        "source": "Indeed Finland",
        "url": "https://rss.indeed.com/rss?q=project+manager&l=Helsinki%2C+Finland&lang=en"
    },
    # Reddit -- remote jobs
    {
        "source": "Reddit RemoteJobs",
        "url": "https://www.reddit.com/r/RemoteJobs/search.rss?q=education&restrict_sr=1&sort=new"
    },
    {
        "source": "Reddit RemoteJobs",
        "url": "https://www.reddit.com/r/RemoteJobs/search.rss?q=edtech&restrict_sr=1&sort=new""
    },
    # Remote.co -- remote work listings
    {
        "source": "Remote.co",
        "url": "https://remote.co/feed/?post_type=job_listing"
    },
]

#____Settings____
COMPATIBILITY_THRESHOLD = 6 #out of 10 - skip jobs below this score
MAX_JOBS_PER_FEED = 8 #limit per feed to control API cost
SHEET_NAME = "Job Search Agent"
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
CREDENTIALS_PATH = "credentials/service_account.json"