# Auto Applier 3000

A Python tool that finds software, AI and machine learning internships that fit me, so I can spend my time on good applications instead of searching.

I'm a computer science student at UNLV, and I'm building this in small steps. Right now it downloads a public list of internships and finds the open Summer 2027 roles that have a software, AI or machine learning job title and are open to bachelor's students. Las Vegas, UNLV and remote roles show up first.

## Run it

You need Python 3.10 or newer. There is nothing else to install.

```bash
git clone https://github.com/tonytyper/auto-applier-3000.git
cd auto-applier-3000
python main.py
```

Example output, shortened:

```text
969 of 5732 open roles match, 969 are new
Getting job descriptions, this takes longer the first time
210 new descriptions saved
969 left to review, top 10:

2026-12-19 | DwyerOmega | Applied AI Intern | Remote in USA
2026-12-14 | BioMarin | AI Data Scientist Intern | Remote in USA
2026-12-07 | Pinterest | Software Engineer Intern | Remote in USA
```

To go through the top roles one at a time and mark them as applied or skipped, run:

```bash
python main.py --review
```

Run the tests with:

```bash
python -m unittest
```

## How it works

[main.py](main.py) finds the roles:

1. `fetch_listings` downloads the listings as JSON.
2. `newest_open_roles` removes closed roles and sorts the rest by date.
3. `matches_keywords` keeps roles whose title contains a word like "software" or "AI".
4. `matches_term` keeps roles for Summer 2027.
5. `matches_degree` removes roles that are only for other degrees, like PhD internships.
6. `rank_roles` puts the highest scores from `score_role` first, and newer roles first when scores tie.
7. `format_role` turns each role into one readable line.
8. `save_descriptions` downloads the full job description for roles that don't have one saved yet.
9. `review_roles` shows roles one at a time with a link, and saves what I did with each one.

[descriptions.py](descriptions.py) gets job descriptions from Greenhouse, Ashby, Lever and SmartRecruiters. That covers a bit over 20% of my matches, and roles on other sites don't have a description yet.

[database.py](database.py) saves the matches, their status and their descriptions to a local SQLite file. Roles I applied to or skipped don't show up again.

## Roadmap

**Find the right roles**

- [x] Download open internship listings
- [x] Filter by job title
- [x] Filter by term
- [x] Filter by degree
- [x] Rank Las Vegas, UNLV and remote roles first
- [x] Save roles and their status in a local database

**Add AI**

- [x] Save full job descriptions for the AI to read
- [ ] Get descriptions from Workday
- [ ] Compare each job description to my resume and explain the match
- [ ] Measure the AI's picks against roles I rated myself
- [ ] Draft answers to written questions using only facts from my resume

**Apply with me in control**

- [ ] Local dashboard to approve, edit or skip each role
- [ ] Fill in Greenhouse applications
- [ ] Submit the ones I approved, and stop to ask me about anything it isn't sure of
- [ ] Track replies and show which kinds of roles respond

## Data source

Listings come from the [SimplifyJobs internship list](https://github.com/SimplifyJobs/Summer2027-Internships), which is maintained by the community.
