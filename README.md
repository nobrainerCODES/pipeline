# Pipeline

**An internship application agent.** A Python tool I'm building to make my internship search faster. I'm a BAIS major at Penn State looking for Summer 2027 internships.

I'm building it in steps:

- [x] **Step 1:** Find internship postings that match what I'm looking for
- [x] **Step 2:** Save them to a tracker (company, role, location, link, deadline, status)
- [ ] **Step 3:** Draft answers to application questions using only my real resume
- [ ] **Step 4:** Fill in basic fields on Greenhouse, Lever, and Ashby forms
- [ ] **Step 5:** Stop before submitting so I review and submit every application myself

## How it works

1. Reads a list of companies from `companies.csv`
2. Gets each company's open jobs from the public Greenhouse, Lever, or Ashby job board API (no scraping)
3. Puts every job into the same format, since each system sends data differently
4. Keeps jobs that match my keywords in `settings.py` (intern + analytics, consulting, or business tech roles in the U.S.)
5. Checks each job description for work authorization requirements and flags or skips those jobs
6. Adds only new jobs to `tracker.csv` so it never overwrites the status I already updated

## How to run it

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python find_jobs.py
```

Then open `tracker.csv` in Excel.

## Rules I set for this project

- It only uses official public job APIs. It does not get around bot checks.
- It never submits an application. I review and submit every one myself.
- It never makes anything up about me. Later steps use only my real resume.
