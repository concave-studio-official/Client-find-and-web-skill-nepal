#!/usr/bin/env python3
"""Pull businesses with NO website from Google Maps, using Apify's Google Maps Scraper.

    APIFY_TOKEN=... python3 find_places.py --trade "plumber" --area "Dallas, USA" --max 80 --out WORK
    APIFY_TOKEN=... python3 find_places.py --details ChIJ...,ChIJ... --reviews 12 --out WORK

Writes WORK/places.json (search) or WORK/details.json (details).
Needs a free Apify account token in the APIFY_TOKEN environment variable.
If Claude has the Apify connector instead, Claude runs the same actor itself (see SKILL.md).
Standard library only.
"""
import argparse, json, os, sys, urllib.error, urllib.request

ACTOR = "compass~crawler-google-places"
URL = f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items?format=json&clean=true&timeout=290"

SEARCH_FIELDS = ["placeId", "title", "categoryName", "categories", "totalScore", "reviewsCount", "phone",
                 "address", "neighborhood", "city", "url", "website", "permanentlyClosed", "temporarilyClosed"]


def run(payload, token):
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=320) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:400]
        if e.code == 401:
            sys.exit("Apify said the token is wrong. Copy it again from console.apify.com > Settings > API & Integrations.")
        if e.code == 402:
            sys.exit("Apify says the account is out of credit for this month. It refills monthly, or lower --max.")
        if e.code == 408:
            sys.exit("The search took longer than 5 minutes. Run it again with a smaller --max (e.g. 40).")
        sys.exit(f"Apify error {e.code}: {body}")
    except urllib.error.URLError as e:
        sys.exit(f"Could not reach Apify: {e.reason}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trade", help="what to search on Google Maps, e.g. 'bakery'")
    ap.add_argument("--area", help="one city or region, e.g. 'Austin, USA'")
    ap.add_argument("--max", type=int, default=80, help="places to scan (each costs about $0.005 of Apify credit)")
    ap.add_argument("--language", default="en")
    ap.add_argument("--details", help="comma list of placeIds to fetch hours and reviews for")
    ap.add_argument("--reviews", type=int, default=12)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        sys.exit("APIFY_TOKEN is not set. See reference/setup.md (free Apify account, 2 minutes).")
    os.makedirs(a.out, exist_ok=True)

    if a.details:
        ids = [x.strip() for x in a.details.split(",") if x.strip()]
        items = run({"placeIds": ids, "maxReviews": a.reviews, "reviewsSort": "mostRelevant",
                     "scrapeReviewsPersonalData": False, "language": a.language}, token)
        path = os.path.join(a.out, "details.json")
        json.dump(items, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"Got details for {len(items)} place(s): {path}")
        return

    if not (a.trade and a.area):
        sys.exit("Give --trade and --area (or --details).")
    items = run({"searchStringsArray": [a.trade], "locationQuery": a.area,
                 "maxCrawledPlacesPerSearch": a.max, "language": a.language,
                 "website": "withoutWebsite"}, token)
    slim = [{k: it.get(k) for k in SEARCH_FIELDS} for it in items if isinstance(it, dict)]
    path = os.path.join(a.out, "places.json")
    json.dump(slim, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"Google Maps returned {len(slim)} places with no website for '{a.trade}' in {a.area}: {path}")


if __name__ == "__main__":
    main()
