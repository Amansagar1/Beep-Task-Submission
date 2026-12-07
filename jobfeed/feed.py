"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _clean_url(url):
    if not url:
        return None
    parts = urlparse(url.strip())
    q = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
    return urlunparse(parts._replace(query=urlencode(q)))


def dedupe(jobs):
    """Remove duplicate posts (same company + title + city, or same URL without utm params)."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (
            j["company"].strip().lower(),
            j["title"].strip().lower(),
            normalize_city(j["city"]).lower(),
        )
        u = _clean_url(j.get("url"))
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    results = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        target = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == target]
    if role_contains and role_contains.strip():
        q = role_contains.strip().lower()
        results = [j for j in results if q in j["title"].lower()]
    return sorted(results, key=lambda j: j.get("posted_on", ""), reverse=True)
