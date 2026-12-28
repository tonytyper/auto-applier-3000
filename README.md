# Auto Applier 3000

A Python tool that finds software, AI and machine learning internships that fit me, so I can spend my time on good applications instead of searching.

I'm a computer science student at UNLV, and I'm building this in small steps. Right now it downloads a public list of internships and shows the newest open Summer 2027 roles with a software, AI or machine learning job title.

## Run it

You need Python 3.9 or newer. There is nothing else to install.

```bash
git clone https://github.com/tonytyper/auto-applier-3000.git
cd auto-applier-3000
python main.py
```

Example output, shortened:

```text
1185 of 5732 open roles match. Newest 10:

2026-12-27 | RouteOne | Software Engineer Intern - Java | Farmington Hills, MI
2026-12-26 | Linde | AI/Digital Intern | Tonawanda, NY
2026-12-26 | MedPro Group | Application Developer Intern | Fort Wayne, IN
```

Run the tests with:

```bash
python -m unittest
```

## How it works

All the code is in [main.py](main.py):

1. `fetch_listings` downloads the listings as JSON.
2. `newest_open_roles` removes closed roles and sorts the rest by date.
3. `matches_keywords` keeps roles whose title contains a word like "software" or "AI".
4. `matches_term` keeps roles for Summer 2027.
5. `format_role` turns each role into one readable line.

## Roadmap

- [x] Download open internship listings
- [x] Filter by job title
- [x] Filter by term
- [ ] Filter by degree
- [ ] Rank Las Vegas, UNLV and remote roles first
- [ ] Track what I've applied to
- [ ] Help fill in applications

## Data source

Listings come from the [SimplifyJobs internship list](https://github.com/SimplifyJobs/Summer2027-Internships), which is maintained by the community.
