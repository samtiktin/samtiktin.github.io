"""Generates /tools/peptide-evidence/ and the per-peptide evidence snapshot boxes.

Entries live in scripts/evidence_data.py. LIVE controls which are published; add a slug there to publish more.
"""
import json
import html as _h
from evidence_data import P, VERIFIED, FDA_CAT2

# First release: the 19 peptides that already have a guide page. The rest are researched and parked.
LIVE = ["bpc-157", "tb-500", "ghk-cu", "tesamorelin", "ipamorelin", "cjc-1295", "mots-c", "nad", "semax", "selank", "kpv",
        "ss-31", "pt-141", "melanotan-2", "epithalon", "dsip", "glutathione", "5-amino-1mq", "kisspeptin", "retatrutide", "thymosin-alpha-1", "ll-37"]

STAGES = {
    1: ("Lab only", "Cell or test-tube work only"),
    2: ("Animal studies", "Tested in animals; little or no human data"),
    3: ("Early human", "Small pilots or Phase 1 studies"),
    4: ("Mid-stage trials", "Phase 2-level human studies"),
    5: ("Late-stage", "Phase 3 trials, filed, or approved outside the US"),
    6: ("FDA-approved", "Approved in the US for at least one use"),
}
HUMAN = {"none": 0, "very limited": 1, "limited": 2, "moderate": 3, "extensive": 4}
FDA_CLASS = {"approved": "ok", "approved-other": "ok", "prior": "mid", "investigational": "mid", "not-approved": "no"}
FDA_FILTER = {"approved": "approved", "approved-other": "approved", "prior": "approved", "investigational": "investigational", "not-approved": "not-approved"}


def esc(s):
    return _h.escape(str(s), quote=True)


def entries():
    by = {e["slug"]: e for e in P}
    return [by[s] for s in LIVE if s in by]


def ladder(stage):
    cells = "".join(f'<i class="ev-step{" on" if n <= stage else ""}{" cur" if n == stage else ""}"></i>' for n in range(1, 7))
    return f'<span class="ev-ladder" role="img" aria-label="Stage {stage} of 6: {esc(STAGES[stage][0])}">{cells}</span>'


def human_dots(h):
    n = HUMAN[h]
    return "".join(f'<i class="ev-dot{" on" if k < n else ""}"></i>' for k in range(4))


def card(e, pep_slugs):
    st = STAGES[e["stage"]][0]
    srcs = "".join(f'<a href="{esc(u)}" target="_blank" rel="noopener noreferrer">{esc(l)}</a>' for l, u in e["src"])
    risks = "".join(f"<li>{esc(r)}</li>" for r in e["risks"])
    guide = f'<a class="ev-guide" href="/peptides/{e["slug"]}/">Read our {esc(e["name"].split(" (")[0])} guide &rarr;</a>' if e["slug"] in pep_slugs else ""
    return f'''<article class="ev-card" id="{e["slug"]}" data-name="{esc(e["name"].lower())}" data-stage="{e["stage"]}" data-fda="{FDA_FILTER[e["fda"]]}" data-human="{HUMAN[e["human"]]}" data-text="{esc((e["name"] + " " + e["cls"]).lower())}">
  <header class="ev-head"><div><h3>{esc(e["name"])}</h3><div class="ev-cls">{esc(e["cls"])}</div></div>{ladder(e["stage"])}</header>
  <div class="ev-stagelab"><strong>Stage {e["stage"]} of 6: {esc(st)}</strong></div>
  <div class="ev-badges"><span class="ev-fda ev-fda-{FDA_CLASS[e["fda"]]}">{esc(e["fdaLabel"])}</span><span class="ev-human" title="Amount of human research">Human research: {esc(e["human"])} <span class="ev-dots">{human_dots(e["human"])}</span></span></div>
  <p class="ev-evid">{esc(e["evidence"])}</p>
  <p class="ev-fdanote"><strong>FDA status.</strong> {esc(e["fdaNote"])}</p>
  <details class="ev-risks"><summary>Documented risks and unknowns</summary><ul>{risks}</ul></details>
  <div class="ev-src"><span>Sources:</span>{srcs}</div>
  <div class="ev-foot"><span>Last verified {esc(VERIFIED)}</span>{guide}</div>
</article>'''


def snapshot(slug):
    """Compact box for a peptide guide page. Empty if the peptide is not in the live set."""
    e = next((x for x in entries() if x["slug"] == slug), None)
    if not e:
        return ""
    return (f'<div class="ev-snap"><div class="ev-snap-k">Evidence snapshot</div>'
            f'<div class="ev-snap-row"><div><span class="ev-snap-l">Research stage</span>{ladder(e["stage"])}<strong>{esc(STAGES[e["stage"]][0])}</strong></div>'
            f'<div><span class="ev-snap-l">FDA</span><span class="ev-fda ev-fda-{FDA_CLASS[e["fda"]]}">{esc(e["fdaLabel"])}</span></div>'
            f'<div><span class="ev-snap-l">Human research</span><span class="ev-dots">{human_dots(e["human"])}</span><strong>{esc(e["human"].capitalize())}</strong></div></div>'
            f'<a class="ev-snap-link" href="/tools/peptide-evidence/#{slug}">See risks, sources and how we rate &rarr;</a></div>')


def evidence_page(ROOT, SITE, HEADER, FOOTER, nav, esc_fn, pep_slugs):
    es = entries()
    n = len(es)
    title = "Peptide Evidence Checker: Research Stage, FDA Status and Risks | PeptideSuppliers.org"
    desc = f"Check how far research on {n} popular peptides has actually gone: research stage, FDA status, amount of human evidence and documented risks, with sources. Research use only."
    url = "/tools/peptide-evidence/"
    ladder_legend = "".join(f'<li><span class="ev-lg-n">{k}</span><div><strong>{esc(v[0])}</strong><span>{esc(v[1])}</span></div></li>' for k, v in STAGES.items())
    cards = "\n".join(card(e, pep_slugs) for e in es)
    counts = {"approved": sum(1 for e in es if FDA_FILTER[e["fda"]] == "approved"), "none": sum(1 for e in es if FDA_FILTER[e["fda"]] == "not-approved")}
    faq = [
        ("Does a high stage mean a peptide is safe?", "No. The stage shows how far research has progressed, not whether a compound is safe or effective. Even approved drugs carry risks, and many compounds at early stages simply have not been studied in people."),
        ("What does \"nomination withdrawn\" mean on FDA's page?", "FDA lists some peptides as bulk substances whose nominations for compounding were withdrawn. That removes them from the safety-risk list but is not an approval and not a safety clearance."),
        ("Why is the human research score separate from the stage?", "A compound can have reached a mid-stage trial and still have very few participants, or have many small studies without a formal trial. The dots show the volume of human research, the ladder shows how far it progressed."),
        ("How often is this updated?", f"Each entry shows when it was last verified. FDA positions on peptides changed several times in 2026, so check the linked FDA page before relying on any status."),
    ]
    faq_html = "".join(f'<article class="card reveal"><h3>{esc(q)}</h3><p>{esc(a)}</p></article>' for q, a in faq)
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Peptide Evidence Checker", "url": SITE + url,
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
      <div class="eyebrow"><a href="/tools/">Tools</a> &middot; Evidence checker</div>
      <h1 class="page-title">How much research is behind it?</h1>
      <p>Check {n} peptides for research stage, FDA status, the amount of human evidence and documented risks, each with sources. This is a reading aid for research-use-only material, not medical advice.</p>
    </div></div></section>
    <section><div class="shell">
      <div class="ev-legend"><h2>The six research stages</h2><ol class="ev-lg">{ladder_legend}</ol>
      <p class="tiny muted">The stage is how far formal research has progressed. It is not a safety or effectiveness rating. Compounds sold as research chemicals have not been through FDA review for human use.</p></div>
    </div></section>
    <section><div class="shell">
      <div class="ev-controls db-filters" role="group" aria-label="Filters">
        <label>Search<input type="search" id="ev-q" placeholder="e.g. BPC-157"></label>
        <label>Research stage<select id="ev-stage"><option value="">Any</option>{"".join(f'<option value="{k}">{k}. {esc(v[0])}</option>' for k, v in STAGES.items())}</select></label>
        <label>FDA status<select id="ev-fda"><option value="">Any</option><option value="approved">Approved (or previously)</option><option value="investigational">Investigational</option><option value="not-approved">Not approved</option></select></label>
        <label>Sort by<select id="ev-sort"><option value="stage-desc">Furthest along first</option><option value="stage-asc">Earliest stage first</option><option value="human-desc">Most human research</option><option value="name">Name (A to Z)</option></select></label>
        <button class="button button-ghost" type="button" id="ev-reset">Reset</button>
      </div>
      <p class="ev-count" id="ev-count" aria-live="polite">Showing {n} of {n}</p>
      <div class="ev-grid" id="ev-grid">
{cards}
      </div>
      <p class="ev-empty" id="ev-empty" hidden>No peptides match those filters.</p>
    </div></section>
    <section><div class="shell"><div class="notice reveal"><div class="kicker">Read this first</div><h3>Reference only, research use only</h3><p>This tool summarises public regulatory and research information about compounds sold for laboratory research. It gives no dosing, no instructions for human use and no prediction of effects. Peptides sold as research chemicals are not approved for human use. FDA positions changed several times in 2026; see the <a href="{FDA_CAT2[1]}" target="_blank" rel="noopener noreferrer">FDA safety page</a> and each entry's sources before relying on a status. See our <a href="/medical-disclaimer/">medical disclaimer</a>.</p></div></div></section>
    <section><div class="shell"><div class="section-head reveal"><div><h2>Questions</h2><p>How to read the ratings.</p></div></div><div class="resource-grid">{faq_html}</div></div></section>
  </main>
  <script src="/assets/evidence.js" defer></script>
{FOOTER}
  <script src="/assets/site.js" defer></script>
</body>
</html>
"""
    d = ROOT / "tools" / "peptide-evidence"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if SITE + url not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{SITE}{url}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>")
        (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
