#!/usr/bin/env python3
"""Rank Google Maps places that have no website into a call list.

Input : places.json (a list of Google Maps Scraper items, or {"items": [...]})
Output: WORK/leads.csv, WORK/leads.json and WORK/leads.html, plus a short summary.

Standard library only.
"""
import argparse, csv, html, json, math, os, re, sys, urllib.parse
from datetime import date

CHAINS = [
    "target", "walmart", "costco", "h-e-b", "heb", "central market", "kroger", "safeway", "whole foods",
    "trader joe", "aldi", "publix", "albertsons", "sam's club", "7-eleven", "starbucks", "dunkin",
    "krispy kreme", "paris baguette", "panera", "subway", "mcdonald", "burger king", "wendy", "taco bell",
    "domino", "pizza hut", "papa john", "chick-fil-a", "tim hortons", "great clips", "supercuts",
    "sport clips", "jiffy lube", "midas", "firestone", "pep boys", "valvoline", "walgreens", "cvs",
    "ups store", "fedex", "home depot", "lowe's", "best buy", "petco", "petsmart", "planet fitness",
    "anytime fitness", "orangetheory", "state farm", "allstate", "edward jones", "re/max", "keller williams",
    "coldwell banker", "century 21", "h&r block", "jackson hewitt", "marriott", "hilton", "holiday inn",
]

TOLL_FREE = {"800", "833", "844", "855", "866", "877", "888"}

NOT_A_SHOP = [
    "department store", "grocery store", "supermarket", "shopping mall", "shopping center",
    "business center", "convenience store", "gas station", "park", "senior living", "apartment",
    "school", "university", "hospital", "church", "government", "atm", "bank", "post office",
    "parking", "bus stop", "train station", "airport", "museum", "library",
]


def load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("items") or data.get("data") or []
    return [d for d in data if isinstance(d, dict) and d.get("title")]


def norm_phone(p):
    return re.sub(r"\D", "", p or "")[-10:]


def maps_url(p):
    if p.get("url"):
        return p["url"]
    q = urllib.parse.quote(p.get("title", ""))
    pid = p.get("placeId", "")
    return f"https://www.google.com/maps/search/?api=1&query={q}" + (f"&query_place_id={pid}" if pid else "")


def words(s):
    return [w.strip().lower() for w in (s or "").split(",") if w.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("places", help="places.json from the Google Maps scraper")
    ap.add_argument("--trade", required=True, help="what was searched, e.g. 'bakery'")
    ap.add_argument("--area", required=True, help="where, e.g. 'Austin, TX'")
    ap.add_argument("--match", default="", help="comma list of words that count as the trade "
                    "(in the name or Google category), e.g. 'bakery,donut,cake,pastry'")
    ap.add_argument("--exclude", default="", help="comma list of extra names or categories to drop")
    ap.add_argument("--label", default="", help="plural for the page title, e.g. 'bakeries' or 'plumbers'")
    ap.add_argument("--hot-rating", type=float, default=4.5)
    ap.add_argument("--hot-reviews", type=int, default=50)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    places = load(a.places)
    match = words(a.match) or [a.trade.lower().rstrip("s")]
    exclude = words(a.exclude)

    dropped = {"closed": 0, "has website": 0, "chain": 0, "not the trade": 0, "not a real business": 0,
               "duplicate": 0}
    seen_phone, seen_id, seen_addr, leads = set(), set(), set(), []
    for p in places:
        title = p.get("title", "").strip()
        cats = [c for c in ([p.get("categoryName")] + list(p.get("categories") or [])) if c]
        cat_text = " | ".join(cats).lower()
        t = title.lower()
        if p.get("permanentlyClosed") or p.get("temporarilyClosed"):
            dropped["closed"] += 1; continue
        if (p.get("website") or "").strip():
            dropped["has website"] += 1; continue
        if any(re.search(r"(^|\W)" + re.escape(c) + r"($|\W)", t) for c in CHAINS + exclude):
            dropped["chain"] += 1; continue
        if any(x in cat_text for x in exclude):
            dropped["chain"] += 1; continue
        cat0 = (p.get("categoryName") or "").strip().lower()
        ph_digits = norm_phone(p.get("phone") or p.get("phoneUnformatted"))
        if cat0 in ("", "area", "neighborhood", "neighbourhood", "locality", "route", "street address") or (
                ph_digits[:3] in TOLL_FREE and not p.get("reviewsCount")):
            dropped["not a real business"] += 1; continue
        hit = any(m in t or m in cat_text for m in match)
        if not hit or (any(n in (p.get("categoryName") or "").lower() for n in NOT_A_SHOP) and not any(m in t for m in match) ):
            dropped["not the trade"] += 1; continue
        pid = p.get("placeId") or title
        ph = norm_phone(p.get("phone") or p.get("phoneUnformatted"))
        addr = re.sub(r"\W+", " ", (p.get("address") or "").lower()).strip()
        addr_key = addr if re.match(r"^\d", addr) else ""
        if pid in seen_id or (ph and ph in seen_phone and len(ph) >= 7) or (addr_key and addr_key in seen_addr):
            dropped["duplicate"] += 1; continue
        seen_id.add(pid)
        if addr_key:
            seen_addr.add(addr_key)
        if ph:
            seen_phone.add(ph)

        rating = p.get("totalScore") or 0
        reviews = p.get("reviewsCount") or 0
        phone = (p.get("phone") or "").strip()
        home_based = (not p.get("address")) and (not p.get("neighborhood")) and "service establishment" in cat_text
        score = rating * math.log10(reviews + 1) * (1.0 if phone else 0.4)
        if phone and rating >= a.hot_rating and reviews >= a.hot_reviews:
            tier = "hot"
        elif phone and rating >= 4.0 and reviews >= 10:
            tier = "warm"
        else:
            tier = "cold"
        leads.append({
            "tier": tier,
            "name": title,
            "rating": rating or "",
            "reviews": reviews or 0,
            "phone": phone,
            "category": p.get("categoryName") or "",
            "area": p.get("neighborhood") or p.get("city") or "",
            "address": p.get("address") or "",
            "home_based": "yes" if home_based else "",
            "maps_url": maps_url(p),
            "place_id": p.get("placeId") or "",
            "score": round(score, 2),
        })

    order = {"hot": 0, "warm": 1, "cold": 2}
    leads.sort(key=lambda l: (order[l["tier"]], -l["score"]))
    for i, l in enumerate(leads, 1):
        l["rank"] = i

    cols = ["rank", "tier", "name", "rating", "reviews", "phone", "category", "area", "address",
            "home_based", "maps_url", "place_id", "score"]
    with open(os.path.join(a.out, "leads.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(leads)
    meta = {"trade": a.trade, "label": a.label or f"{a.trade} businesses", "area": a.area, "date": date.today().isoformat(),
            "scanned": len(places), "leads": len(leads),
            "hot": sum(l["tier"] == "hot" for l in leads),
            "warm": sum(l["tier"] == "warm" for l in leads),
            "dropped": dropped}
    with open(os.path.join(a.out, "leads.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "leads": leads}, f, indent=1, ensure_ascii=False)
    write_html(os.path.join(a.out, "leads.html"), meta, leads)

    print(f"Google Maps returned {meta['scanned']} '{a.trade}' listings in {a.area} with no website.")
    print(f"Kept {meta['leads']} real leads: {meta['hot']} hot, {meta['warm']} warm, "
          f"{meta['leads'] - meta['hot'] - meta['warm']} cold.")
    print("Dropped: " + ", ".join(f"{v} {k}" for k, v in dropped.items() if v))
    print("\nTop picks:")
    for l in leads[:8]:
        print(f"  {l['rank']:>2}. [{l['tier']}] {l['name']}  {l['rating']}★ × {l['reviews']}  {l['phone']}" + (f"  ({l['area']})" if l['area'] else ""))
    print(f"\nWrote {a.out}/leads.csv, leads.json, leads.html")


def write_html(path, meta, leads):
    e = html.escape
    hot = [l for l in leads if l["tier"] == "hot"][:6]
    cards = "\n".join(f"""
      <article class="card">
        <div class="rank">#{l['rank']}</div>
        <h3>{e(l['name'])}</h3>
        <p class="meta">{e(' · '.join(x for x in (l['category'], l['area']) if x))}</p>
        <p class="stars"><b>{l['rating']}</b> ★ <span>{l['reviews']:,} reviews</span></p>
        <p class="nosite">No website on Google</p>
        <p class="row"><a href="tel:{e(re.sub(r'[^0-9+]', '', l['phone']))}">{e(l['phone'])}</a>
           <a href="{e(l['maps_url'])}" target="_blank" rel="noopener">Maps ↗</a></p>
      </article>""" for l in hot)
    rows = "\n".join(f"""<tr class="{l['tier']}"><td>{l['rank']}</td>
      <td><a href="{e(l['maps_url'])}" target="_blank" rel="noopener">{e(l['name'])}</a>{' <small>home-based</small>' if l['home_based'] else ''}</td>
      <td>{e(l['phone']) or '<small>no phone</small>'}</td>
      <td class="num">{l['rating'] or '–'}</td><td class="num">{l['reviews'] or '–'}</td>
      <td><span class="pill {l['tier']}">{l['tier']}</span></td><td>{e(l['area'])}</td></tr>""" for l in leads)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(meta['trade'].title())} leads · {e(meta['area'])}</title>
<style>
:root{{--bg:#f6f4ef;--card:#fff;--ink:#17202a;--muted:#646a73;--line:#e6e1d6;--hot:#e2552d;--warm:#d99a1e;--cold:#9aa1ab;--accent:#1f7a5c}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif}}
main{{max-width:1080px;margin:0 auto;padding:32px 20px 60px}}
h1{{font-size:34px;line-height:1.15;margin:0 0 6px;letter-spacing:-.02em}}h1 b{{color:var(--hot)}}
.sub{{color:var(--muted);margin:0 0 26px}}
.stats{{display:flex;gap:12px;flex-wrap:wrap;margin:0 0 28px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;min-width:130px}}
.stat b{{display:block;font-size:26px;font-variant-numeric:tabular-nums}}.stat span{{color:var(--muted);font-size:13px}}
h2{{font-size:18px;margin:28px 0 12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;position:relative;box-shadow:0 6px 20px -12px rgb(23 32 42/.2)}}
.card h3{{margin:0 0 2px;font-size:17px;padding-right:34px}}.rank{{position:absolute;top:14px;right:16px;color:var(--muted);font-weight:600}}
.meta{{margin:0 0 8px;color:var(--muted);font-size:13px}}.stars{{margin:0;font-size:15px}}.stars b{{font-size:20px}}.stars span{{color:var(--muted)}}
.nosite{{display:inline-block;margin:10px 0;padding:3px 10px;border-radius:99px;background:#fde7df;color:#a2361a;font-size:12px;font-weight:600}}
.row{{display:flex;justify-content:space-between;margin:0}}a{{color:var(--accent);text-decoration:none}}a:hover{{text-decoration:underline}}
.tablewrap{{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:16px}}
table{{border-collapse:collapse;width:100%;min-width:640px}}th,td{{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);font-size:14px}}
th{{background:#faf8f4;color:var(--muted);font-weight:600;font-size:12px}}.num{{text-align:right;font-variant-numeric:tabular-nums}}
tr.cold td{{color:var(--muted)}}small{{color:var(--muted)}}
.pill{{padding:2px 8px;border-radius:99px;font-size:12px;font-weight:600;color:#fff}}.pill.hot{{background:var(--hot)}}.pill.warm{{background:var(--warm)}}.pill.cold{{background:var(--cold)}}
.note{{color:var(--muted);font-size:13px;margin-top:18px}}
</style></head><body><main>
<h1><b>{meta['leads']}</b> {e(meta['label'])} in {e(meta['area'])} with no website</h1>
<p class="sub">From Google Maps, {e(meta['date'])}. Hot = highly rated, lots of reviews and a phone number: busy, loved, and invisible online.</p>
<div class="stats">
 <div class="stat"><b>{meta['scanned']}</b><span>listings found</span></div>
 <div class="stat"><b>{meta['leads']}</b><span>real leads kept</span></div>
 <div class="stat"><b>{meta['hot']}</b><span>hot leads</span></div>
 <div class="stat"><b>{meta['warm']}</b><span>warm leads</span></div>
</div>
<h2>Call these first</h2>
<div class="grid">{cards}</div>
<h2>Everyone</h2>
<div class="tablewrap"><table><thead><tr><th>#</th><th>Business</th><th>Phone</th><th class="num">Rating</th><th class="num">Reviews</th><th>Tier</th><th>Area</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="note">"No website" means Google Maps lists none. Check the top picks with a quick search before you call: some have a site Google doesn't show.</p>
</main></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)


if __name__ == "__main__":
    main()
