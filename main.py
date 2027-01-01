"""Find open internships that match my interests and print the best fits first"""

import json
import re
import sqlite3
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

from database import (
    described_ids,
    load_fits,
    open_database,
    save_description,
    save_fit,
    save_roles,
    set_status,
    unreviewed_ids,
    unscored_descriptions,
)
from descriptions import fetch_description
from matching import RESUME_PATH, missing_requirements, read_resume, score_role

# SimplifyJobs keeps this list on GitHub
LISTINGS_URL = (
    "https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships"
    "/dev/.github/scripts/listings.json"
)
TIMEOUT_SECONDS = 60
ROLES_TO_SHOW = 10

# sits next to this file no matter where the command is run from
DATABASE_PATH = Path(__file__).with_name("roles.db")

# a job title only needs one of these to match
TITLE_KEYWORDS = [
    "software",
    "developer",
    "ai",
    "artificial intelligence",
    "ml",
    "machine learning",
]

# these have to be written the same way the listings write them
TERM = "Summer 2027"
DEGREE = "Bachelor's"

# higher scores show up first, anything not listed here gets 0
PRIORITIES = {
    "Las Vegas": 2,
    "UNLV": 2,
    "Remote in USA": 1,
}

# roles the AI hasn't scored go in the middle, above bad fits but below good ones
UNSCORED = 3

# what I can type in review mode, and the status it saves
ANSWERS = {"a": "applied", "s": "skipped"}


def fetch_listings(url: str) -> list[dict]:
    """Grab the full list, closed roles included"""
    with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def newest_open_roles(listings: list[dict]) -> list[dict]:
    """Drop closed and hidden roles, then put the newest first"""
    open_roles = [job for job in listings if job["active"] and job["is_visible"]]
    return sorted(open_roles, key=lambda job: job["date_posted"], reverse=True)


def matches_keywords(title: str) -> bool:
    # \b is a word boundary, without it "ai" also matches stuff like "training" and "brain"
    return any(re.search(rf"\b{keyword}\b", title, re.IGNORECASE) for keyword in TITLE_KEYWORDS)


def matches_term(terms: list[str]) -> bool:
    # some roles list a few terms, so mine only has to be one of them
    return TERM in terms


def matches_degree(degrees: list[str]) -> bool:
    # an empty list means the company didn't say, those are usually still worth a look
    return not degrees or DEGREE in degrees


def score_location(job: dict) -> int:
    # UNLV would be in the company name or title, so this can't only check locations
    text = " ".join([job["company_name"], job["title"], *job["locations"]])
    return max((score for phrase, score in PRIORITIES.items() if phrase in text), default=0)


def rank_roles(roles: list[dict], fits: dict[str, dict]) -> list[dict]:
    """Put the best fits for my resume first, then local and remote roles when those tie"""
    def sort_key(job: dict) -> tuple[int, int]:
        fit = fits[job["id"]]["score"] if job["id"] in fits else UNSCORED
        return fit, score_location(job)

    # sorted keeps ties in the order they came in, so each group stays newest first
    return sorted(roles, key=sort_key, reverse=True)


def format_role(job: dict) -> str:
    # date_posted is a Unix timestamp
    posted = datetime.fromtimestamp(job["date_posted"]).strftime("%Y-%m-%d")
    locations = ", ".join(job["locations"])
    return f"{posted} | {job['company_name']} | {job['title']} | {locations}"


def format_fit(fit: dict | None) -> str:
    if fit is None:
        return "Not scored"
    missing = f"\nMissing: {fit['missing']}" if fit["missing"] else ""
    return f"Fit {fit['score']}/5: {fit['reason']}{missing}"


def save_descriptions(db: sqlite3.Connection, roles: list[dict]) -> int:
    """Download any descriptions that aren't saved yet and return how many were added"""
    saved = described_ids(db)
    added = 0
    for job in roles:
        if job["id"] in saved:
            continue
        try:
            description = fetch_description(job["url"])
        except OSError as error:  # usually a 404 because the job just closed
            print(f"No description for {job['company_name']}, {job['title']}: {error}")
            continue
        # saved one at a time, so stopping halfway keeps the ones it already got
        if description:
            save_description(db, job["id"], description)
            added += 1
    return added


def score_new_roles(db: sqlite3.Connection, roles: list[dict]) -> None:
    """Have the AI score every role that has a description and no score yet"""
    resume = read_resume(RESUME_PATH)
    descriptions = unscored_descriptions(db)
    to_score = [job for job in roles if job["id"] in descriptions]
    for number, job in enumerate(to_score, start=1):
        name = f"{number}/{len(to_score)} | {job['company_name']} | {job['title']}"
        try:
            answer = score_role(resume, job["title"], descriptions[job["id"]])
        except json.JSONDecodeError:  # the answer got cut off, so there's no score to save
            print(f"{name} | no score")
            continue
        save_fit(db, job["id"], answer["score"], answer["reason"], missing_requirements(answer))
        print(f"{name} | {answer['score']}/5")


def review_roles(db: sqlite3.Connection, roles: list[dict], fits: dict[str, dict]) -> None:
    """Show roles one at a time and save what I did with each one"""
    for job in roles:
        print(f"\n{format_role(job)}\n{format_fit(fits.get(job['id']))}\n{job['url']}")
        answer = input("a = applied, s = skip, q = quit, enter = later: ").strip().lower()
        if answer == "q":
            break
        # anything else leaves the role as new, so it shows up again next time
        if answer in ANSWERS:
            set_status(db, job["id"], ANSWERS[answer])


def main() -> None:
    try:
        listings = fetch_listings(LISTINGS_URL)
    except OSError as error:  # HTTP errors and timeouts both count as OSErrors
        sys.exit(f"Could not download listings, please try again: {error}")

    open_roles = newest_open_roles(listings)
    matches = [
        job for job in open_roles
        if matches_keywords(job["title"])
        and matches_term(job["terms"])
        and matches_degree(job["degrees"])
    ]

    db = open_database(DATABASE_PATH)
    new_count = save_roles(db, matches)
    unreviewed = unreviewed_ids(db)
    to_review = [job for job in matches if job["id"] in unreviewed]

    print(f"{len(matches)} of {len(open_roles)} open roles match, {new_count} are new")
    print("Getting job descriptions, this takes longer the first time")
    print(f"{save_descriptions(db, to_review)} new descriptions saved")

    if "--score" in sys.argv:
        print("Scoring roles, press Ctrl+C to stop and pick up from there next time")
        try:
            score_new_roles(db, rank_roles(to_review, load_fits(db)))
        except KeyboardInterrupt:
            print("Stopped, the scores so far are saved")
        except ValueError as error:  # the resume is missing or empty
            sys.exit(str(error))
        except OSError as error:
            sys.exit(f"Could not get a score from Ollama, check that it's running: {error}")

    fits = load_fits(db)
    top_roles = rank_roles(to_review, fits)[:ROLES_TO_SHOW]
    print(f"{len(to_review)} left to review, top {ROLES_TO_SHOW}:\n")
    if "--review" in sys.argv:
        review_roles(db, top_roles, fits)
    else:
        for job in top_roles:
            fit = f"{fits[job['id']]['score']}/5" if job["id"] in fits else "-"
            print(f"{fit} | {format_role(job)}")
    db.close()


if __name__ == "__main__":
    main()
