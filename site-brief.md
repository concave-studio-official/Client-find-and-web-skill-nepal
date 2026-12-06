# brief.json for build_site.py

Write one per business at `WORK/sites/<slug>/brief.json`. Everything must come from their Google listing
or their reviews. `slug` = the business name in lowercase with hyphens.

```json
{
  "name": "Rosie's Donuts",                     // exactly as on Google
  "category": "Donut shop",
  "city": "Springfield",
  "area": "Old Town",
  "phone": "(555) 010-2244",
  "country_code": "+1",                         // for the tel: link
  "address": "120 Main St, Springfield",         // leave out if Google shows none
  "mode": "shop",                               // "service" for businesses that come to you (no address shown)
  "service_area": "Springfield and nearby",           // used in service mode
  "maps_url": "<the url field from the listing>",
  "rating": 4.8,
  "reviews": 412,
  "palette": "berry",                           // warm | berry | fresh | bold | calm | slate
  "emoji": "🍩",                                // one emoji for the trade
  "eyebrow": "Donut shop · Old Town",
  "headline": "Springfield's <em>family-run</em> donut shop.",   // 3-7 words, one <em> allowed
  "intro": "Fresh yeast and cake donuts, kolaches and croissants on Main Street, every morning from 6 AM. Closed Mondays.",
  "cta": "Call to order a dozen",               // the action a customer takes: call to book / order / get a quote
  "tag_title": "Open 6 AM – 1 PM",
  "tag_sub": "Tuesday to Sunday",
  "highlights_title": "What people come back for",
  "highlights_sub": "The things 412 Google reviews keep mentioning.",
  "highlights": [                               // 3-4, taken from reviewsTags and the review texts
    {"icon": "🍩", "title": "Yeast and cake donuts", "text": "Glazed, blueberry cake, sprinkle..."}
  ],
  "quotes_title": "412 reviews. 4.8 stars.",
  "quotes": [                                   // 3 short quotes, word for word (trim with … only)
    {"text": "Absolutely best donut spot in town!", "stars": 5, "by": "Google review"}
  ],
  "hours": [["Monday", "Closed"], ["Tuesday", "6 AM – 1 PM"]],
  "visit_sub": "Free parking out front. Dine in, take out or delivery.",   // from additionalInfo
  "area_line": "Old Town, on Main Street. Card, debit and tap to pay.",
  "final_title": "Get there before they sell out.",
  "final_sub": "Doors open at 6. Call ahead for big orders.",
  "footer_note": "Preview site made for Rosie's Donuts by [your name]. Not affiliated with Google."
}
```

## Palette by trade

| trade | palette |
|---|---|
| bakery, cafe, restaurant, food truck | warm (or berry for sweets) |
| cleaning, landscaping, pool, health, dental, vet | fresh |
| auto repair, plumbing, electrical, roofing, construction, movers | bold |
| salon, nails, barber, spa, florist, bridal | calm |
| law, accounting, insurance, real estate, tutoring | slate |

## Writing it

- Headline: what they are + the one thing people love, in the customer's words. Not "Welcome to...".
- Intro: what they sell, where, and when they're open, in one or two sentences.
- Highlights: the most-mentioned things in their reviews, with the real dish/service names.
- Hours: copy `openingHours` exactly. If there are none, leave `hours` empty (the page says "Call to check").
- If a fact isn't in the listing or reviews, leave it out.
- Service mode changes the page to "Where we work", drops "Get directions" and makes the button "Call to book".
- Never use a person's name from a review (reviewer, owner or staff).
