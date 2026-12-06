---
name: website-leads
description: Finds local businesses on Google Maps that have no website (great reviews, busy, invisible online), ranks them into a call list, builds each top pick a finished one-page preview website from their real hours and reviews, and writes what to say when you call. Use when someone wants clients for web design, wants to sell websites to local businesses, asks for leads in a city, or says "find me businesses with no website".
---

# Website Leads

One sentence in, three things out:
1. a ranked call list of businesses in a city with **no website on Google Maps**,
2. a **finished preview site** for each top pick, built from their real details,
3. a **call script, text and email** for each one.

`SKILL_DIR` is the folder this file is in. `WORK` is a new folder in the working directory, named after
the search, e.g. `./leads-bakery-austin`. The scripts use only the Python standard library.

## 1. Get the trade and the city

From the request: a trade (`bakery`, `plumber`, `nail salon`, `auto repair`...) and ONE city or region.
If either is missing, ask once in one line. Default to 80 places. Don't ask anything else yet.

## 2. Pull the businesses with no website

Google Maps data comes from Apify's Google Maps Scraper (`compass/crawler-google-places`). It costs about
half a cent a place; a free Apify account has monthly credit for roughly 1,000 places. Use whichever of
these works, in this order:

- **`APIFY_TOKEN` is set** (check with `test -n "$APIFY_TOKEN" && echo yes`):
  `python3 SKILL_DIR/scripts/find_places.py --trade "<trade>" --area "<city, country>" --max 80 --out WORK`
- **Apify connector in this session** (tools named like `call-actor`): run the actor with
  `{"searchStringsArray": ["<trade>"], "locationQuery": "<city, country>", "maxCrawledPlacesPerSearch": 80,
  "language": "en", "website": "withoutWebsite"}`. Read the dataset with only these fields:
  `placeId,title,categoryName,categories,totalScore,reviewsCount,phone,address,neighborhood,city,url,website,permanentlyClosed,temporarilyClosed`
  and write the items, as a JSON list, to `WORK/places.json` with your file-writing tool.
- **Neither:** walk the person through `reference/setup.md` (free account, about 2 minutes). Never ask
  them to paste a token into the chat; it goes in their own terminal or connector settings.

## 3. Rank them

```bash
python3 SKILL_DIR/scripts/rank.py WORK/places.json --trade "<trade>" --area "<city>" \
  --label "<plural, e.g. bakeries>" --match "<words that count as this trade>" --out WORK
```

`--match` is your judgement: every word a real business of this trade might have in its name or Google
category. For bakery: `bakery,bakeshop,donut,pastry,cake,cookie,cupcake,dessert,panaderia,pasteleria,patisserie`.
For plumber: `plumb,drain,water heater,sewer,rooter` with `--exclude "supply,wholesale"` (stores, not
plumbers). Anything that matches none is dropped, along with chains, closed places, duplicates, map areas
and toll-free listings with no reviews (usually lead-gen fakes).

Read the printed summary. Open `WORK/leads.html` for the person: the hot leads first.

## 4. Check the top picks (don't skip)

"No website on Google" is not always "no website". Take the top 5 leads (hot first, then warm if there
are fewer than 5 hot) and do one web search each (`"<name>" <city>`). Mark each as:
- **no website** (only directories, delivery apps or a Facebook page): a real lead;
- **has a site Google doesn't show**: drop it from the site step. Tell the person they can pitch a free
  fix instead ("your Google listing has no website link");
- **couldn't confirm** (the search finds nothing useful): keep it, and say so.

Later, if any of their reviews mentions "your website" or "their website", treat it as having a site.

## 5. Build the preview sites

For the best 3 confirmed leads (or the ones the person picks):

1. Get hours and reviews. Token: `python3 SKILL_DIR/scripts/find_places.py --details <id,id,id> --out WORK`
   (writes `WORK/details.json`). Connector: run the actor with `{"placeIds": ["<id>", ...], "maxReviews": 12,
   "reviewsSort": "mostRelevant", "scrapeReviewsPersonalData": false}`, read `title,address,phone,
   totalScore,reviewsCount,categories,openingHours,reviewsTags,reviews,additionalInfo,url` and save what
   you use to `WORK/details.json`. From `reviews` use **only the text and the stars**: no reviewer, owner or
   staff names (even when a review names them) and no customer photos.
2. Write `WORK/sites/<slug>/brief.json` as described in `reference/site-brief.md`. Everything on the page
   must come from their listing or their reviews: real hours, real phone, what reviewers actually praise.
   Never invent prices, awards, years in business, staff names or menu items nobody mentioned.
   Quote only 4 and 5 star reviews, with their real `stars`. A business that comes to you (plumber,
   cleaner, mobile mechanic) usually hides its address: set `"mode": "service"` and a `service_area`.
3. `python3 SKILL_DIR/scripts/build_site.py WORK/sites/<slug>/brief.json --out WORK/sites/<slug>`
4. Open the page. If you can take a screenshot, look at it at phone width: the owner will open it on a phone.

## 6. Write the pitch

For each site, write `WORK/sites/<slug>/pitch.md` following `reference/pitch.md`: a 20-second call
opener built on their real numbers, a text for after they say "send it", a short email, three replies to
objections, and a follow-up. Use the person's name and price if they gave them; otherwise leave
`[your name]` and `[price]`.

## 7. Hand it over

Tell the person, briefly:
- how many places were scanned, how many have no website, how many are hot;
- the 3 businesses you built sites for, why each one (rating, reviews, what people love);
- where everything is: `leads.html`, `leads.csv`, `sites/<slug>/index.html`, `sites/<slug>/pitch.md`;
- how to put a preview online for free (`reference/setup.md`, "Share a preview");
- the rules in `reference/pitch.md` ("Play it straight"), in two lines.

## Rules

- Only public business listings. Don't collect personal data about owners or reviewers.
- Review quotes on a preview: short, word for word, credited "Google review", never a reviewer's name.
- Every preview says it is a preview made for them and is not live yet. Never pretend to be Google,
  never say the site is already theirs or already live.
- Don't put photos from Google Maps on the page: most are taken by customers. Add the owner's own photos
  after they say yes.
