"""Gets the full job description for a role, since the listings only have titles"""

import html
import json
import re
import urllib.request

TIMEOUT_SECONDS = 30

# Ashby blocks Python's default user agent, so requests need some other name
HEADERS = {"User-Agent": "job-description-reader"}


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


# each platform has a free public API, but they all lay out their data differently


def read_greenhouse(company: str, job_id: str) -> str:
    job = fetch_json(f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs/{job_id}")
    # tags come back as &lt;p&gt; instead of <p>, only Greenhouse does this
    return html.unescape(job["content"])


def read_lever(company: str, job_id: str) -> str:
    job = fetch_json(f"https://api.lever.co/v0/postings/{company}/{job_id}")
    # requirements are usually in the lists, the description is mostly just the intro
    lists = [f"{section['text']} {section['content']}" for section in job["lists"]]
    return " ".join([job["description"], *lists, job.get("additional", "")])


def read_ashby(company: str, job_id: str) -> str:
    # no way to ask for a single job here, so this gets all of them and picks one out
    board = fetch_json(f"https://api.ashbyhq.com/posting-api/job-board/{company}")
    return next((job["descriptionHtml"] for job in board["jobs"] if job["id"] == job_id), "")


def read_smartrecruiters(company: str, job_id: str) -> str:
    job = fetch_json(f"https://api.smartrecruiters.com/v1/companies/{company}/postings/{job_id}")
    sections = job["jobAd"]["sections"].values()
    # some sections are only a title or a video, so they don't have any text
    return " ".join(section.get("text", "") for section in sections)


# the two groups in each pattern are the company and the job id
PLATFORMS = {
    r"greenhouse\.io/([^/?]+)/jobs/(\d+)": read_greenhouse,
    r"jobs\.lever\.co/([^/?]+)/([\w-]+)": read_lever,
    r"jobs\.ashbyhq\.com/([^/?]+)/([\w-]+)": read_ashby,
    r"jobs\.smartrecruiters\.com/([^/?]+)/(\d+)": read_smartrecruiters,
}


def html_to_text(content: str) -> str:
    # a space keeps words apart when there's only a tag between them
    text = re.sub(r"<[^>]+>", " ", content)
    # unescape turns &amp; back into &, then split and join clean up the extra spaces
    return " ".join(html.unescape(text).split())


def fetch_description(url: str) -> str | None:
    """Get a job's description as plain text, or None if it's not available"""
    for pattern, read_platform in PLATFORMS.items():
        if match := re.search(pattern, url):
            return html_to_text(read_platform(*match.groups())) or None
    return None
