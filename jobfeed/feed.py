"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import parse_qsl, urlsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums), default=None)

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Keep the first post for each company, title, city, and non-tracking query."""
    seen, out = set(), []
    for j in jobs:
        query = urlsplit(j.get("url") or "").query
        meaningful_params = tuple(
            (name, value)
            for name, value in parse_qsl(query, keep_blank_values=True)
            if not name.casefold().startswith("utm_")
        )
        k = (j["company"], j["title"].casefold(), j["city"].casefold(), meaningful_params)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return matching posts ordered by ISO posting date, newest first."""
    if fresher_only:
        jobs = fresher_feed(jobs)
    city = normalize_city(city) if city else None
    role = role_contains.casefold() if role_contains else None
    matches = (
        job for job in jobs
        if (city is None or normalize_city(job["city"]) == city)
        and (role is None or role in job["title"].casefold())
    )
    return sorted(matches, key=lambda job: job["posted_on"], reverse=True)
