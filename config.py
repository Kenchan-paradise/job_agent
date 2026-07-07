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
    #Finnish - education
    {
        "source": "Duunitori",
        "url": "https://duunitori.fi/tyopaikat/?haku=koulutus&format=rss"
    },
    {
        "source": "Duunitori",
        "url": "https://duunitori.fi/tyopaikat/?haku=opetus&format=rss"
    },
    {
        "source": "Duunitori",
        "url": "https://duunitori.fi/tyopaikat/?haku=project&format=rss"
    },
    # Finnish - TE-palvelut
    {
        "source": "TE-palvelut",
        "url": "https://paikat.te-palvelut.fi/tpt/?haku=opettaja&amp;sort=4&format=rss"
    },
    {
        "source": "TE-palvelut",
        "url": "https://paikat.te-palvelut.fi/tpt/?haku=teacher&amp;sort=4&format=rss"
    },
    # International - Indeed Finland
    {
        "source": "Indeed Finland",
        "url": "https://fi.indeed.com/jobs?q=education+technology&l=Finland&format=rss"
    },
    {
        "source": "Indeed Finland",
        "url": "https://fi.indeed.com/jobs?q=project+coordinator&l=Finland&format=rss"
    },
    # International remote
    {
        "source": "RemoteOK",
        "url": "https://remoteok.com/remote-edu-jobs.rss"
    },
    {
        "source": "RemoteOK",
        "url": "https://remoteok.com/remote-project-jobs.rss"
    },
]

#____Settings____
COMPATIBILITY_THRESHOLD = 6 #out of 10 - skip jobs below this score
MAX_JOBS_PER_FEED = 8 #limit per feed to control API cost
SHEET_NAME = "Job Search Agent"
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
CREDENTIALS_PATH = "credentials/service_account.json"