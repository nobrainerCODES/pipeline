# find_jobs.py
# Step 1: get internship postings from Greenhouse, Lever, and Ashby.
# Step 2: keep the ones that match settings.py and add them to tracker.csv.
#
# Run it with:  python find_jobs.py

import csv
import html
import re
import time
from datetime import date

import requests

import settings

COMPANIES_FILE = "companies.csv"
TRACKER_FILE = "tracker.csv"
TRACKER_COLUMNS = [
    "company", "role", "location", "link",
    "deadline", "status", "work_auth_note", "date_found",
]


# ---------- Part 1: get jobs from each job system ----------
# Each system sends data in a slightly different shape.
# These 3 functions turn every job into the SAME simple shape:
# {"role": ..., "location": ..., "link": ..., "description": ...}

def get_greenhouse_jobs(slug):
    url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true"
    response = requests.get(url, timeout=30)
    response.raise_for_status()  # stop here if the website says "not found" or errors
    data = response.json()

    jobs = []
    for job in data["jobs"]:
        jobs.append({
            "role": job["title"],
            "location": job["location"]["name"],
            "link": job["absolute_url"],
            "description": html.unescape(job.get("content", "")),
        })
    return jobs


def get_lever_jobs(slug):
    url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()

    jobs = []
    for job in data:
        jobs.append({
            "role": job["text"],
            "location": job["categories"].get("location", ""),
            "link": job["hostedUrl"],
            "description": job.get("descriptionPlain", "") + " " + job.get("additionalPlain", ""),
        })
    return jobs


def get_ashby_jobs(slug):
    url = f"https://api.ashbyhq.com/posting-api/job-board/{slug}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()

    jobs = []
    for job in data["jobs"]:
        jobs.append({
            "role": job["title"],
            "location": job.get("location", ""),
            "link": job["jobUrl"],
            "description": job.get("descriptionPlain", ""),
        })
    return jobs


# ---------- Part 2: decide which jobs to keep ----------

def has_any_word(text, words):
    """True if text has any of the words as a WHOLE word.
    So "intern" matches "Data Intern" but not "Internal Audit"."""
    text = text.lower()
    for word in words:
        # \b means "word edge". It stops "intern" from matching inside "international".
        if re.search(r"\b" + re.escape(word) + r"\b", text):
            return True
    return False


def is_good_match(job):
    title = job["role"]
    if not has_any_word(title, settings.INTERN_WORDS):
        return False
    if not has_any_word(title, settings.ROLE_WORDS):
        return False
    if has_any_word(title, settings.SKIP_WORDS):
        return False
    if has_any_word(job["location"], settings.SKIP_LOCATIONS):
        return False
    return True


def check_work_auth(description):
    """Returns "SKIP", a short note to flag, or "" if nothing was found."""
    text = description.lower()
    for phrase in settings.WORK_AUTH_SKIP:
        if phrase in text:
            return "SKIP"
    for phrase in settings.WORK_AUTH_FLAG:
        if phrase in text:
            return f"CHECK: mentions '{phrase}'"
    return ""


# ---------- Part 3: read and save the tracker ----------

def load_tracker():
    """Read tracker.csv if it exists. If not, start with an empty list."""
    try:
        # utf-8-sig makes the file open cleanly in Excel
        with open(TRACKER_FILE, newline="", encoding="utf-8-sig") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError:
        return []


def save_tracker(rows):
    with open(TRACKER_FILE, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=TRACKER_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


# ---------- Part 4: put it all together ----------

def main():
    rows = load_tracker()
    # A "set" of links we already have, so we never add the same job twice
    # and never overwrite the status you already changed.
    known_links = {row["link"] for row in rows}
    new_count = 0
    skipped_for_auth = 0

    with open(COMPANIES_FILE, newline="", encoding="utf-8-sig") as file:
        companies = list(csv.DictReader(file))

    for company in companies:
        name = company["company"]
        system = company["system"].strip().lower()
        slug = company["slug"].strip()

        try:
            if system == "greenhouse":
                jobs = get_greenhouse_jobs(slug)
            elif system == "lever":
                jobs = get_lever_jobs(slug)
            elif system == "ashby":
                jobs = get_ashby_jobs(slug)
            else:
                print(f"{name}: unknown system '{system}', skipping")
                continue
        except Exception as error:
            # One bad company shouldn't crash the whole run.
            print(f"{name}: could not get jobs ({error})")
            continue

        matches_here = 0
        for job in jobs:
            if not is_good_match(job):
                continue
            if job["link"] in known_links:
                continue

            note = check_work_auth(job["description"])
            if note == "SKIP":
                skipped_for_auth += 1
                continue

            rows.append({
                "company": name,
                "role": job["role"],
                "location": job["location"],
                "link": job["link"],
                "deadline": "",
                "status": "Not applied",
                "work_auth_note": note,
                "date_found": date.today().isoformat(),
            })
            known_links.add(job["link"])
            new_count += 1
            matches_here += 1

        print(f"{name}: checked {len(jobs)} jobs, {matches_here} new matches")
        time.sleep(1)  # wait 1 second between companies to be polite to their servers

    save_tracker(rows)
    print()
    print(f"Done. Added {new_count} new jobs to {TRACKER_FILE}.")
    print(f"Skipped {skipped_for_auth} jobs that require U.S. citizenship or clearance.")


# This line means: only run main() when you run this file directly.
if __name__ == "__main__":
    main()
