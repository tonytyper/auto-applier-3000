"""Download public internship listings and print the newest open roles."""

import json
import sys
import urllib.request
from datetime import datetime

# Community-maintained list of tech internships, published as a JSON file.
LISTINGS_URL = (
    "https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships"
    "/dev/.github/scripts/listings.json"
)
TIMEOUT_SECONDS = 60
ROLES_TO_SHOW = 10


def fetch_listings(url: str) -> list[dict]:
    """Download every listing, including ones that have closed."""
    with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def newest_open_roles(listings: list[dict]) -> list[dict]:
    """Return only the roles still accepting applications, newest first."""
    # Closed roles stay in the data as inactive, and hidden ones are not meant to be shown.
    open_roles = [job for job in listings if job["active"] and job["is_visible"]]
    return sorted(open_roles, key=lambda job: job["date_posted"], reverse=True)


def format_role(job: dict) -> str:
    """Describe a role on one line: date posted, company, title and locations."""
    # Dates are stored as Unix timestamps (seconds since 1970).
    posted = datetime.fromtimestamp(job["date_posted"]).strftime("%Y-%m-%d")
    locations = ", ".join(job["locations"])
    return f"{posted} | {job['company_name']} | {job['title']} | {locations}"


def main() -> None:
    try:
        listings = fetch_listings(LISTINGS_URL)
    except OSError as error:  # Covers HTTP errors, timeouts and being offline.
        sys.exit(f"Could not download listings, please try again: {error}")

    roles = newest_open_roles(listings)
    print(f"{len(roles)} open roles. Newest {ROLES_TO_SHOW}:\n")
    for job in roles[:ROLES_TO_SHOW]:
        print(format_role(job))


if __name__ == "__main__":
    main()
