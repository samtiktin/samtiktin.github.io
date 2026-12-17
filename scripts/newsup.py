#!/usr/bin/env python3
"""Adds the supplier listings in newsup_data.py: data/suppliers.json entries, cover SVGs, review pages,
reviews hub cards and sitemap entries. Idempotent. Run from repo root, then run build_site.py.

    python scripts/newsup.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from newsup_data import SUPPLIERS as NEW, READ

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://peptidesuppliers.org"
REL = "noopener noreferrer"


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def stars(n):
    return "&#9733;" * n + "&#9734;" * (5 - n)


def cover_svg(s):
    name = esc(s["name"])
    tag = esc(s["tag"]).replace("&amp;middot;", "·")
    size = 52 if len(s["name"]) <= 14 else 42 if len(s["name"]) <= 20 else 34
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 640" role="img" aria-labelledby="title desc">
  <title id="title">{name} supplier cover</title>
  <desc id="desc">Original cover image for {name}, a research peptide supplier.</desc>
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{s["c1"]}"/><stop offset="1" stop-color="{s["c2"]}"/></linearGradient></defs>
  <rect width="640" height="640" rx="36" fill="url(#g)"/>
  <circle cx="520" cy="130" r="150" fill="#fff" opacity="0.06"/>
  <rect x="64" y="70" width="{40 + 12 * len(s["tag"])}" height="54" rx="27" fill="#fff" opacity="0.14"/>
  <text x="{64 + (40 + 12 * len(s["tag"])) // 2}" y="105" text-anchor="middle" fill="#fff" font-size="20" font-family="Arial, sans-serif" font-weight="700" letter-spacing="1.5">{tag}</text>
  <rect x="64" y="190" width="120" height="250" rx="22" fill="#fff" opacity="0.14" stroke="#fff" stroke-opacity="0.4"/>
  <rect x="96" y="160" width="56" height="40" rx="12" fill="#fff" opacity="0.8"/>
  <rect x="220" y="190" width="84" height="250" rx="22" fill="#fff" opacity="0.1" stroke="#fff" stroke-opacity="0.35"/>
  <rect x="236" y="165" width="52" height="30" rx="10" fill="#fff" opacity="0.7"/>
  <rect x="350" y="228" width="226" height="16" rx="8" fill="#fff" opacity="0.85"/>
  <rect x="350" y="262" width="170" height="12" rx="6" fill="#fff" opacity="0.5"/>
  <rect x="350" y="292" width="196" height="12" rx="6" fill="#fff" opacity="0.35"/>
  <text x="64" y="520" fill="#fff" font-size="{size}" font-family="Arial, sans-serif" font-weight="700">{name}</text>
  <text x="64" y="562" fill="#fff" opacity="0.8" font-size="22" font-family="Arial, sans-serif">Supplier review · PeptideSuppliers.org</text>
</svg>
'''


def cards(items, kicker=None):
    out = []
    for i, (t, p) in enumerate(items):
        d = "" if i == 0 else f" delay-{min(i, 2)}"
        out.append(f'<article class="card reveal{d}"><h3>{esc(t)}</h3><p>{esc(p)}</p></article>')
    return "".join(out)


def review_page(s, tpl_head_body, tpl_tail):
    name, url = s["name"], f"/suppliers/{s['slug']}/"
    title = f"{name} Review (2026): COAs, Pricing and Shipping | PeptideSuppliers.org"
    first = re.split(r"(?<=[.!?])\s", s["summary"])[0]
    desc = f"{name} review: {first} Reviewed from public pages; not ordered."
    if len(desc) > 300:
        desc = desc[:297].rstrip() + "..."
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": f"{name} Review", "description": desc,
          "datePublished": "2026-12-15", "dateModified": "2026-12-15", "mainEntityOfPage": SITE + url,
          "about": {"@type": "Organization", "name": name, "url": s.get("base", s["site"])},
          "publisher": {"@type": "Organization", "name": "PeptideSuppliers.org", "url": SITE + "/"}}
    head = (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{esc(title)}</title>'
            f'<meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{SITE}{url}">'
            f'<meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:url" content="{SITE}{url}"><meta property="og:site_name" content="PeptideSuppliers.org"><meta name="twitter:card" content="summary">'
            f'<meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><link rel="icon" type="image/svg+xml" href="/favicon.svg">'
            f'<link rel="stylesheet" href="/styles.css"><script type="application/ld+json">{json.dumps(ld)}</script></head>\n')
    chips = "".join(f'<span class="meta-chip">{esc(c)}</span>' for c in s["chips"])
    bullets = "".join(f"<li>{esc(b)}</li>" for b in s["bullets"])
    meta = "".join(f'<span class="meta-chip">{esc(m)}</span>' for m in s["meta"])
    site = esc(s["site"])
    rel = "sponsored nofollow noopener noreferrer" if s.get("affiliate") else REL
    hero = (f'<main>\n<section class="page-hero"><div class="shell"><div class="page-hero-card"><div class="page-hero-grid"><div class="page-hero-copy reveal">'
            f'<div class="eyebrow">Supplier review</div><h1 class="page-title">{esc(name)} review <span class="stars">{stars(s["rating"])}</span></h1>'
            f'<p class="byline tiny muted">By the PeptideSuppliers.org editorial team &middot; <a href="/how-we-review-suppliers/">How we review</a></p>'
            f'<p>{esc(s["lede"])}</p><div class="meta-row">{chips}</div>'
            f'<div class="button-row"><a class="button button-primary shop-link" href="{site}" target="_blank" rel="{rel}">Visit Supplier</a>'
            f'<a class="button button-ghost" href="/reviews/">Back to Reviews</a></div></div></div></div></div></section>\n')
    notice = (f'<section><div class="shell"><div class="notice reveal"><div class="kicker">How this review was made</div><h3>Public pages only &mdash; not ordered</h3>'
              f'<p>We read {esc(s["host"])} on {READ}: {esc(s["pages"])}. We have <strong>not</strong> placed an order, received product, or confirmed any report with a laboratory. '
              f'Everything below is what the company says and publishes, so check the current pages before ordering. Last updated {READ}.</p></div></div></section>\n')
    aff = ""
    if s.get("affiliate"):
        aff = (f'<section><div class="shell"><div class="notice reveal"><div class="kicker">Affiliate link</div><h3>Referral link and code {esc(s["code"])}</h3>'
               f'<p>The Visit buttons on this page use our referral link. Orders placed through it, and with discount code <strong>{esc(s["code"])}</strong>, may earn us a commission at no cost to you. '
               f'The referral relationship did not change what this page says or the rating. See our <a href="/disclosure/">disclosure</a>.</p></div></div></section>\n')
    jump = ('<section><div class="shell"><div class="jump-nav reveal"><strong>Jump to</strong><div class="jump-links"><a href="#overview">Overview</a><a href="#testing">Testing and COAs</a>'
            '<a href="#catalog">Catalog</a><a href="#shipping">Shipping and policies</a><a href="#watch">What to watch</a><a href="#faq">Questions</a><a href="#verdict">Verdict</a></div></div></div></section>\n')
    overview = (f'<section id="overview"><div class="shell resource-grid"><article class="card reveal"><div class="kicker">{esc(s["so_k"])}</div><h3>{esc(s["so_t"])}</h3>'
                f'<p>{esc(s["so_p"])}</p><ul class="checklist">{bullets}</ul></article>'
                f'<article class="card reveal delay-1"><div class="kicker">Buyer fit</div><h3>Who this may suit</h3><p>{esc(s["fit"])}</p><div class="meta-row">{meta}</div></article></div></section>\n')
    testing = (f'<section id="testing"><div class="shell"><div class="section-head reveal"><div><h2>Testing and COAs in detail</h2><p>What {esc(name)} publishes and what we could not confirm.</p></div></div>'
               f'<div class="resource-grid">{cards(s["testing"])}</div></div></section>\n')
    catalog = (f'<section id="catalog"><div class="shell"><div class="section-head reveal"><div><h2>Catalog</h2><p>What is listed and how it is named.</p></div></div>'
               f'<div class="resource-grid">{cards(s["catalog"])}</div></div></section>\n')
    shipping = (f'<section id="shipping"><div class="shell"><div class="section-head reveal"><div><h2>Shipping and policies</h2><p>Dispatch, payments and refunds as published.</p></div></div>'
                f'<div class="resource-grid">{cards(s["ship"])}</div></div></section>\n')
    watch = (f'<section id="watch"><div class="shell"><div class="section-head reveal"><div><h2>What to watch</h2><p>Points to check before you order.</p></div></div>'
             f'<div class="resource-grid">{cards(s["watch"])}</div></div></section>\n')
    faq = (f'<section id="faq"><div class="shell"><div class="section-head reveal"><div><h2>Questions</h2><p>Quick answers about {esc(name)}.</p></div></div>'
           f'<div class="resource-grid">{cards(s["faq"])}</div></div></section>\n')
    verdict = (f'<section id="verdict"><div class="shell resource-grid">{cards(s["verdict"])}</div></section>\n')
    return head + tpl_head_body + hero + aff + notice + jump + overview + testing + catalog + shipping + watch + faq + verdict + tpl_tail


def main():
    sj = ROOT / "data" / "suppliers.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    have = {x["slug"] for x in data["suppliers"]}
    vt = (ROOT / "suppliers" / "veratis" / "index.html").read_text(encoding="utf-8")
    body_start = vt.index("<body>")
    tpl_head_body = vt[body_start:vt.index("<main>")]
    tpl_tail = vt[vt.index("</main>"):]
    tpl_tail = re.sub(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->", "", tpl_tail, flags=re.S)
    hub = (ROOT / "reviews" / "index.html").read_text(encoding="utf-8")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    added = []
    for s in NEW:
        slug = s["slug"]
        rec = {
            "slug": slug, "name": s["name"], "reviewUrl": f"/suppliers/{slug}/", "website": s["site"], "affiliate": bool(s.get("affiliate")),
            "country": s["country"], "locationLabel": s["loc"], "price": s["price"], "priceLabel": s["priceLabel"], "coa": s["coa"],
            "coaLabel": s["coaLabel"], "shipping": s["shipping"], "shipsOutsideUS": s["ships"], "compounds": s["compounds"],
            "compoundTags": s["tags"], "bestFor": s["bestFor"], "discountCode": s.get("code", ""), "summary": s["summary"],
            "payments": s["payments"], "orderedByUs": False, "orderedNote": "", "rating": s["rating"], "reviewed": READ,
            "sponsored": False, "cover": f"/assets/supplier-{slug}.svg",
        }
        if slug not in have:
            data["suppliers"].append(rec)
            added.append(slug)
        (ROOT / "assets" / f"supplier-{slug}.svg").write_text(cover_svg(s), encoding="utf-8")
        d = ROOT / "suppliers" / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(review_page(s, tpl_head_body, tpl_tail), encoding="utf-8")
        marker = f"<!--newsup:{slug}-->"
        if marker not in hub:
            first = re.split(r"(?<=[.!?])\s", s["summary"])[0]
            lis = "".join(f"<li>{esc(b)}</li>" for b in s["bullets"][:3])
            card_html = f'''          {marker}<article class="review-card reveal">
            <div class="review-media"><img src="/assets/supplier-{slug}.svg" alt="{esc(s["name"])} supplier cover"></div>
            <div class="kicker">Supplier review</div>
            <h3>{esc(s["name"])} <span class="stars">{stars(s["rating"])}</span></h3>
            <span class="badge">{esc(s["chips"][0])}, {esc(s["country"])} based</span>
            <p>{esc(first)} Reviewed from public pages, not ordered.</p>
            <ul class="review-list">{lis}</ul>
            <div class="button-row">
              <a class="button button-primary shop-link" href="{esc(s["site"])}" target="_blank" rel="{"sponsored nofollow noopener noreferrer" if s.get("affiliate") else REL}">Visit Site</a>
              <a class="button button-ghost" href="/suppliers/{slug}/">Read Review</a>
            </div>
          </article>

'''
            anchor = '          <article class="review-card reveal delay-1" id="next-steps">'
            assert anchor in hub
            hub = hub.replace(anchor, card_html + anchor, 1)
        loc = f"{SITE}/suppliers/{slug}/"
        if loc not in sm:
            sm = sm.replace("</urlset>", f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>2026-12-15</lastmod>\n  </url>\n</urlset>")
    sj.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "reviews" / "index.html").write_text(hub, encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("added to suppliers.json:", added)


if __name__ == "__main__":
    main()
