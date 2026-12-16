"""Generates /tools/supplier-finder/ (supplier finder quiz)."""
import json


def finder_page(ROOT, SITE, HEADER, FOOTER, nav, esc, SUPPLIERS, first_sentence, compound_options, ships_value):
    sups = []
    for s in SUPPLIERS:
        rel = s.get("linkRel") or ("sponsored nofollow noopener noreferrer" if (s.get("affiliate") or s.get("sponsored")) else "noopener noreferrer")
        sups.append({
            "slug": s["slug"], "name": s["name"], "country": s["country"], "ships": ships_value(s), "price": s["price"],
            "coa": s["coa"], "rating": s["rating"], "ordered": bool(s.get("orderedByUs")), "code": s.get("discountCode") or "",
            "tags": s["compoundTags"], "pay": s.get("payments") or [], "review": s["reviewUrl"], "site": s["website"], "rel": rel,
            "sponsored": bool(s.get("sponsored")), "sum": (first_sentence(s["summary"], 170) if len(first_sentence(s["summary"], 170)) >= 60 or not s.get("bestFor") else "Best for: " + s["bestFor"]), "best": s.get("bestFor") or "",
            "coaLabel": s.get("coaLabel") or "",
        })
    comps = [k for k, c in compound_options()[:14]]
    payload = {"suppliers": sups, "compounds": comps}
    title = "Peptide Supplier Finder Quiz: Get a Ranked Shortlist | PeptideSuppliers.org"
    desc = "Answer five quick questions about location, compounds, budget and documentation, and get a ranked shortlist of research peptide suppliers with the reasoning shown."
    url = "/tools/supplier-finder/"
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Peptide Supplier Finder", "url": SITE + url,
          "applicationCategory": "EducationalApplication", "operatingSystem": "Any",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
          "publisher": {"@type": "Organization", "name": "PeptideSuppliers.org", "url": SITE + "/"}}
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="robots" content="index,follow">
  <link rel="canonical" href="{SITE}{url}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{SITE}{url}">
  <meta property="og:site_name" content="PeptideSuppliers.org">
  <meta property="og:image" content="{SITE}/og-image.png">
  <meta name="twitter:card" content="summary">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="stylesheet" href="/styles.css">
  <script type="application/ld+json">{json.dumps(ld)}</script>
</head>
<body>
{HEADER.format(nav=nav("tools"))}
  <main>
    <section class="page-hero"><div class="shell"><div class="page-hero-card db-hero fnd-hero">
      <div class="eyebrow"><a href="/tools/">Tools</a> &middot; Supplier finder</div>
      <h1 class="page-title">Find a supplier in five questions</h1>
      <p>Tell us where you are, which compounds you are researching, your budget and how much documentation you need. We rank the {len(sups)} suppliers in our database and show why each one made the list.</p>
    </div></div></section>
    <section><div class="shell"><div id="fnd-app" class="fnd-app" aria-live="polite"><noscript>This quiz needs JavaScript. You can filter suppliers by hand in the <a href="/database/">supplier database</a>.</noscript></div></div></section>
    <section><div class="shell"><article class="post post-wide">
      <h2>How the ranking works</h2>
      <p>Each supplier starts from our review rating, then gains or loses points for how well it matches your answers: compounds listed, documentation, price tier, location and the extras you tick. Sponsored listings are labeled and get no ranking boost. A match is not an endorsement, and ratings reflect documentation and clarity, not product quality we have tested. Suppliers we have not ordered from are reviewed from public pages and say so. See our <a href="/how-we-review-suppliers/">methodology</a> and <a href="/disclosure/">disclosure</a>. Research use only, not medical advice.</p>
    </article></div></section>
  </main>
  <script>window.FINDER = {json.dumps(payload)};</script>
  <script src="/assets/finder.js" defer></script>
{FOOTER}
  <script src="/assets/site.js" defer></script>
</body>
</html>
"""
    d = ROOT / "tools" / "supplier-finder"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if SITE + url not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{SITE}{url}</loc>\n    <lastmod>2026-12-15</lastmod>\n  </url>\n</urlset>")
        (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
