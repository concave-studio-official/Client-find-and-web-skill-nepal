#!/usr/bin/env python3
"""Build a one-page preview website for a business from a short brief.

    python3 build_site.py brief.json --out WORK/sites/<slug>

The brief format is in reference/site-brief.md. Standard library only.
"""
import argparse, html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "site-template.html")

PALETTES = {
    # bg, ink, muted, card, line, soft, accent, accent-ink, accent-2 (art gradient)
    # every accent passes 4.5:1 for white button text and for accent text on the page
    "warm":  ("#fff8f1", "#2a1b12", "#6f5b4e", "#ffffff", "#f0e2d4", "#ffe4d2", "#c4411c", "#9a3214", "#ffb48f"),
    "berry": ("#fff6f8", "#2b1420", "#74596a", "#ffffff", "#f3dde6", "#ffdbe8", "#c02c66", "#962653", "#ff9fc2"),
    "fresh": ("#f3fbf7", "#0f2a21", "#55706a", "#ffffff", "#d9ece3", "#d4f3e5", "#0a7a56", "#08603f", "#8ae0bf"),
    "bold":  ("#f6f6f3", "#121418", "#5d6168", "#ffffff", "#e4e4de", "#ffe8d2", "#b8430a", "#8a3207", "#ffbf80"),
    "calm":  ("#f8f5f2", "#2b2326", "#6e6267", "#ffffff", "#ebe3dd", "#f3e1e4", "#9a4259", "#7a3346", "#e6b3bf"),
    "slate": ("#f5f7fb", "#121a2f", "#5b6479", "#ffffff", "#e1e6f0", "#dfe6ff", "#3550e8", "#2638b5", "#a9b8ff"),
}
DOT_COLORS = ["#ffffff", "var(--accent)", "var(--ink)", "#ffd84d", "#7fd3ff"]


def e(s):
    return html.escape(str(s or ""), quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "site").lower()).strip("-") or "site"


def stars(r):
    try:
        r = float(r)
    except (TypeError, ValueError):
        return ""
    full = int(round(r))
    return "★" * full + "☆" * (5 - full)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    b = json.load(open(a.brief, encoding="utf-8"))

    need = ["name", "phone", "headline", "intro"]
    missing = [k for k in need if not b.get(k)]
    if missing:
        sys.exit("brief.json is missing: " + ", ".join(missing))

    pal = PALETTES.get(b.get("palette", "warm"), PALETTES["warm"])
    keys = ["bg", "ink", "muted", "card", "line", "soft", "accent", "accent-ink", "accent-2"]
    palette = ";".join(f"--{k}:{v}" for k, v in zip(keys, pal))

    tel = re.sub(r"[^0-9+]", "", b["phone"])
    if tel and not tel.startswith("+") and b.get("country_code"):
        tel = b["country_code"] + tel

    rating, reviews = b.get("rating"), b.get("reviews")
    proof = ""
    if rating and reviews:
        proof = (f'<div class="proof"><div class="score">{e(rating)}</div><div>'
                 f'<div class="stars">{stars(rating)}</div>'
                 f'<small>from {int(reviews):,} Google reviews</small></div></div>')

    dots = []
    import random
    rnd = random.Random(b["name"])
    for i in range(9):
        s = rnd.randint(10, 26)
        dots.append(f'<span class="dot" style="width:{s}px;height:{s//2 if i % 2 else s}px;'
                    f'left:{rnd.randint(6, 88)}%;top:{rnd.randint(6, 86)}%;'
                    f'background:{DOT_COLORS[i % len(DOT_COLORS)]};transform:rotate({rnd.randint(0, 170)}deg)"></span>')

    highlights = "\n".join(
        f'<div class="card"><div class="ico">{e(h.get("icon", "✦"))}</div><h3>{e(h["title"])}</h3><p>{e(h.get("text", ""))}</p></div>'
        for h in b.get("highlights", [])[:6])

    quotes = b.get("quotes", [])[:3]
    quotes_section = ""
    if quotes:
        qs = "\n".join(
            f'<blockquote class="quote"><div class="stars">{stars(q.get("stars", 5))}</div><p>“{e(q["text"])}”</p>'
            f'<footer>{e(q.get("by") or "Google review")}</footer></blockquote>' for q in quotes)
        quotes_section = (f'<section class="band"><div class="wrap"><h2>{e(b.get("quotes_title") or "What people say")}</h2>'
                          f'<p class="sub">{e(b.get("quotes_sub") or "Straight from Google reviews.")}</p>'
                          f'<div class="quotes">{qs}</div></div></section>')

    hours = "".join(
        f'<tr data-day="{e(h[0])}"><td>{e(h[0])}</td><td>{e(h[1])}</td></tr>' for h in b.get("hours", []))
    if not hours:
        hours = '<tr><td>Hours</td><td>Call to check</td></tr>'

    shop = bool(b.get("address")) and b.get("mode", "shop") != "service"
    vals = {
        "PALETTE": palette,
        "NAME": e(b["name"]),
        "CITY": e(b.get("city", "")),
        "META_DESC": e(b.get("meta_description") or b["intro"]),
        "EMOJI": e(b.get("emoji", "⭐")),
        "TEL": e(tel),
        "PHONE": e(b["phone"]),
        "EYEBROW": e(b.get("eyebrow") or b.get("category", "")),
        "HEADLINE": b["headline"] if "<em>" in b["headline"] and "<" not in b["headline"].replace("<em>", "").replace("</em>", "") else e(b["headline"]),
        "INTRO": e(b["intro"]),
        "CTA": e(b.get("cta") or ("Call us" if shop else "Call to book")),
        "MAPS_URL": e(b.get("maps_url") or ("https://www.google.com/maps/search/?api=1&query=" + b["name"])),
        "PROOF": proof,
        "DOTS": "".join(dots),
        "TAG_TITLE": e(b.get("tag_title") or b.get("category", "")),
        "TAG_SUB": e(b.get("tag_sub") or b.get("area", "")),
        "HIGHLIGHTS_TITLE": e(b.get("highlights_title") or "What we're known for"),
        "HIGHLIGHTS_SUB": e(b.get("highlights_sub") or ""),
        "HIGHLIGHTS": highlights,
        "QUOTES_SECTION": quotes_section,
        "VISIT_TITLE": e(b.get("visit_title") or ("Come by" if shop else "Where we work")),
        "VISIT_SUB": e(b.get("visit_sub") or ""),
        "MAPS_LABEL": "Get directions" if shop else "See our Google reviews",
        "MAPS_LABEL_2": "Open in Google Maps" if shop else "Read the reviews",
        "HOURS": hours,
        "ADDRESS": e(b.get("address") or b.get("service_area") or (b.get("city", "") and "Serving " + b["city"] + " and nearby")),
        "AREA_LINE": e(b.get("area_line") or ""),
        "FINAL_TITLE": e(b.get("final_title") or "See you soon"),
        "FINAL_SUB": e(b.get("final_sub") or ""),
        "YEAR": str(date.today().year),
        "FOOTER_NOTE": e(b.get("footer_note") or "Preview site. Not affiliated with Google."),
    }
    page = open(TEMPLATE, encoding="utf-8").read()
    for k, v in vals.items():
        page = page.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", page)
    if left:
        sys.exit("template slots not filled: " + ", ".join(sorted(set(left))))

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "index.html")
    open(path, "w", encoding="utf-8").write(page)
    print(f"Built {path}")


if __name__ == "__main__":
    main()
