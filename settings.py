# settings.py
# This file holds YOUR choices. Change these lists any time.
# The main script (find_jobs.py) reads them. You don't need to touch that file to change your search.

# Also check the big public internship list on GitHub (SimplifyJobs).
# It covers companies the job APIs can't, like the ones on Workday.
USE_SIMPLIFY_LIST = True

# Which internship seasons to keep from that list.
SEASONS = ["summer 2027", "summer 2028"]

# The title must have at least one of these to count as an internship.
INTERN_WORDS = ["intern", "internship", "co-op"]

# The title must also have at least one of these to fit a BAIS major.
ROLE_WORDS = [
    "analyst", "analytics", "data", "business intelligence",
    "consulting", "consultant", "strategy", "advisory",
    "information systems", "technology", "product", "operations",
]

# If the title has any of these, skip it. These jobs don't fit you.
SKIP_WORDS = [
    "engineer", "engineering", "accounting", "sales", "marketing",
    "mba", "phd", "graduate", "design", "master's", "masters",
    "research scientist", "quantitative research", "privacy", "regulatory",
]

# If the location has any of these, skip it. You want U.S. or remote jobs.
SKIP_LOCATIONS = [
    "canada", "toronto", "vancouver", "london", "united kingdom", "uk",
    "ireland", "dublin", "germany", "berlin", "india", "bangalore",
    "singapore", "australia", "sydney", "mexico", "brazil", "japan",
    "france", "paris", "netherlands", "amsterdam", "spain", "poland",
]

# Work authorization checks. The script reads the full job description.
# If it finds one of these, it SKIPS the job.
WORK_AUTH_SKIP = [
    "u.s. citizenship is required", "us citizenship is required",
    "must be a u.s. citizen", "must be a us citizen",
    "u.s. citizens only", "us citizens only",
    "security clearance",
]

# If it finds one of these, it KEEPS the job but flags it so you check it yourself.
WORK_AUTH_FLAG = [
    "sponsorship", "authorized to work", "work authorization",
]
