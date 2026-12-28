# Auto Applier 3000

A Python tool that finds software, AI and machine learning internships that fit me, so I can spend my time on good applications instead of searching.

I'm a computer science student at UNLV, and I'm building this in small steps. Right now it downloads a public list of internships and shows the newest open roles.

## Run it

You need Python 3.9 or newer. There is nothing else to install.

```bash
git clone https://github.com/tonytyper/auto-applier-3000.git
cd auto-applier-3000
python main.py
```

Example output, shortened:

```text
5734 open roles. Newest 10:

2026-12-27 | RouteOne | Software Engineer Intern - Java | Farmington Hills, MI
2026-12-27 | RouteOne | Software Engineer Intern | Farmington Hills, MI
2026-12-27 | HORIBA | Technical Intern | United States
```

## How it works

All the code is in [main.py](main.py):

1. `fetch_listings` downloads the listings as JSON.
2. `newest_open_roles` removes closed roles and sorts the rest by date.
3. `format_role` turns each role into one readable line.

## Roadmap

- [x] Download open internship listings
- [ ] Filter by role, term and degree
- [ ] Rank Las Vegas, UNLV and remote roles first
- [ ] Track what I've applied to
- [ ] Help fill in applications

## Data source

Listings come from the [SimplifyJobs internship list](https://github.com/SimplifyJobs/Summer2027-Internships), which is maintained by the community.
