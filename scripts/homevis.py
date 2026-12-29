"""Visual building blocks for the home page (stage 1 of the visual refresh)."""
import json
from pathlib import Path
from stacker import GROUPS, ANN

ICONS = {
    "db": '<path d="M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3Z"/><path d="M4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/><path d="M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9Z"/>',
    "flask": '<path d="M9 3h6"/><path d="M10 3v6L4.5 19a1.5 1.5 0 0 0 1.3 2.2h12.4a1.5 1.5 0 0 0 1.3-2.2L14 9V3"/><path d="M7.5 15h9"/>',
    "stack": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 16 9 5 9-5"/>',
    "pen": '<path d="M4 20h4L19 9a2.1 2.1 0 0 0-3-3L5 17v3Z"/><path d="m14 7 3 3"/>',
    "doc": '<path d="M7 3h7l4 4v14H7Z"/><path d="M14 3v4h4"/><path d="M10 12h5M10 16h5"/>',
    "scale": '<path d="M12 4v16"/><path d="M6 20h12"/><path d="M5 7h14"/><path d="m5 7-3 7a3 3 0 0 0 6 0L5 7Z"/><path d="m19 7-3 7a3 3 0 0 0 6 0l-3-7Z"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Z"/><path d="M19 19v2H6a2 2 0 0 1-2-2"/><path d="M9 8h6M9 12h6"/>',
    "box": '<path d="m3 8 9-5 9 5v8l-9 5-9-5V8Z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>',
}


def icon(name):
    return f'<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def hero_art():
    vials = ["bpc-157", "ghk-cu", "tb-500", "ipamorelin", "nad"]
    imgs = "".join(
        f'<img class="vx-vial vx-vial-{i}" src="/assets/peptides/vial-{s}.svg" alt="" width="96" height="160" loading="eager">'
        for i, s in enumerate(vials)
    )
    return f'<div class="vx-art" aria-hidden="true"><div class="vx-art-bg"></div>{imgs}</div>'


def explore(n_sup, n_pep):
    tiles = [
        ("db", "#0f766e", "Supplier database", f"Compare {n_sup} suppliers by compound, COAs and price.", "/database/"),
        ("star", "#c2410c", "Supplier reviews", "Full write-ups with ratings and what we checked.", "/reviews/"),
        ("flask", "#2563eb", "Peptide guides", f"{n_pep} plain-language research guides.", "/peptides/"),
        ("stack", "#7c3aed", "Stack explorer", "Add compounds, see overlaps and evidence at a glance.", "/tools/peptide-stack-explorer/"),
        ("pen", "#be185d", "Blog", "Buying guides, red flags and how to read a COA.", "/blog/"),
    ]
    out = "".join(
        f'<a class="vx-tile" style="--gc:{c}" href="{h}"><span class="vx-ico">{icon(i)}</span><strong>{t}</strong><span>{d}</span><em aria-hidden="true">&rarr;</em></a>'
        for i, c, t, d, h in tiles
    )
    return f'''    <section class="vx-explore">
      <div class="shell"><div class="vx-tiles">{out}</div></div>
    </section>

'''


def promise():
    cards = [
        ("doc", "#0f766e", "We read the lab reports", "We look at who ran each test, whether the report matches a batch, and whether purity, content, endotoxin and sterility are covered."),
        ("scale", "#2563eb", "We read the fine print", "Shipping, refunds, payment options and company details are compared side by side, so you can spot weak policies fast."),
        ("box", "#c2410c", "We order when we can", "Where we have placed an order, we say so and report what arrived. Where we have not, we say that too."),
    ]
    c = "".join(
        f'<div class="vx-promise" style="--gc:{col}"><span class="vx-ico">{icon(i)}</span><strong>{t}</strong><p>{d}</p></div>'
        for i, col, t, d in cards
    )
    return f'''    <section class="research-promise">
      <div class="shell">
        <div class="section-head">
          <div>
            <h2>We do the research on peptide suppliers so you don&rsquo;t have to</h2>
            <p>Every supplier in our database gets the same checks, and we write up what we find in plain language.</p>
          </div>
        </div>
        <div class="vx-promise-grid">{c}</div>
        <p class="promise-link"><a href="/how-we-review-suppliers/">See how we review suppliers</a> &middot; <a href="/blog/peptide-supplier-red-flags-checklist/">Supplier red flags checklist</a></p>
      </div>
    </section>

'''


COLORS = {"repair": "#0f766e", "gh": "#2563eb", "melano": "#c2410c", "mito": "#7c3aed", "neuro": "#be185d", "repro": "#b45309", "aging": "#4d7c0f", "metab": "#0369a1", "immune": "#b91c1c"}


def areas(peptides):
    by = {}
    for p in peptides:
        a = ANN.get(p["slug"])
        if a:
            by.setdefault(a[0], []).append(p)
    cards = []
    for g, name in GROUPS:
        lst = by.get(g, [])
        if not lst:
            continue
        thumbs = "".join(
            f'<img src="/assets/peptides/vial-{p["slug"]}.svg" alt="" width="30" height="50">' for p in lst[:4]
        )
        names = ", ".join(p["name"] for p in lst[:4]) + (f" +{len(lst) - 4} more" if len(lst) > 4 else "")
        cards.append(
            f'<a class="vx-area" style="--gc:{COLORS[g]}" href="/peptides/#{g}"><div class="vx-area-thumbs">{thumbs}</div>'
            f'<strong>{name}</strong><span>{names}</span><em>{len(lst)} {"guide" if len(lst) == 1 else "guides"}</em></a>'
        )
    return f'''    <section>
      <div class="shell">
        <div class="section-head reveal">
          <div>
            <h2>Browse peptides by research area</h2>
            <p>Each guide covers what a compound is studied for, how strong the evidence is, and what to check on a certificate.</p>
          </div>
        </div>
        <div class="vx-areas">{"".join(cards)}</div>
      </div>
    </section>

'''


def stack_cta():
    vials = ["glow", "pt-141", "tesamorelin", "mots-c"]
    imgs = "".join(f'<img src="/assets/peptides/vial-{s}.svg" alt="" width="64" height="106">' for s in vials)
    return f'''    <section>
      <div class="shell">
        <div class="vx-cta">
          <div class="vx-cta-text">
            <div class="vx-cta-kicker">Free research tool</div>
            <h2>Peptide Stack Explorer</h2>
            <p>Drag compounds into a stack and see what each is studied for, where they overlap, how strong the evidence is and which documents to check. Research information only, never dosing or predictions.</p>
            <a class="button vx-cta-btn" href="/tools/peptide-stack-explorer/">Open the explorer</a>
          </div>
          <div class="vx-cta-art" aria-hidden="true">{imgs}</div>
        </div>
      </div>
    </section>

'''


# ---------- peptide hub + pages ----------
def _esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def group_of(slug):
    a = ANN.get(slug)
    return a[0] if a else None


def hub_body(ready, checklist_html):
    by = {}
    for p in ready:
        g = group_of(p["slug"])
        by.setdefault(g, []).append(p)
    jump = "".join(
        f'<a class="vx-jump" style="--gc:{COLORS[g]}" href="#{g}">{_esc(n)} <b>{len(by[g])}</b></a>' for g, n in GROUPS if g in by
    )
    secs = []
    for g, name in GROUPS:
        lst = by.get(g)
        if not lst:
            continue
        cards = "".join(
            f'''<a class="vx-pcard" href="/peptides/{p["slug"]}/"><div class="vx-pcard-top"><img src="/assets/peptides/vial-{p["slug"]}.svg" alt="" width="120" height="200" loading="lazy">
<div><strong>{_esc(p["name"])}</strong><span>{_esc(p["type"])}</span><i class="stk-badge stk-ev-{ANN[p["slug"]][1]}">{_esc(ANN[p["slug"]][2])}</i></div></div>
<p>{_esc(ANN[p["slug"]][3])}</p><em>Read the guide &rarr;</em></a>'''
            for p in lst
        )
        secs.append(
            f'<div class="vx-hub-sec" id="{g}" style="--gc:{COLORS[g]}"><h2>{_esc(name)} <span>{len(lst)}</span></h2><div class="vx-pgrid">{cards}</div></div>'
        )
    return f'''    <section class="page-hero">
      <div class="shell">
        <div class="page-hero-card db-hero">
          <div class="eyebrow">Peptide directory</div>
          <h1 class="page-title">Research peptides: what they are and where to find them</h1>
          <p>In-depth guides to commonly searched compounds: what each one is, what to look for on a certificate of analysis, and links to suppliers we list. For laboratory research only. Supplier links on these pages are affiliate links; see our <a href="/disclosure/">disclosure</a>.</p>
          <div class="vx-jumps">{jump}</div>
          <p class="vx-hub-cta"><a class="button button-primary" href="/tools/peptide-stack-explorer/">Try the Peptide Stack Explorer</a></p>
        </div>
      </div>
    </section>
    <section>
      <div class="shell">
        {"".join(secs)}
        <article class="post post-wide" id="checklist" style="margin-top:32px;">
          <h2>The batch-record checklist for any peptide</h2>
          <p>Whichever compound you are looking at, these are the documents worth having before you trust a vial:</p>
          <ul>
{checklist_html}
          </ul>
          <p>More on our approach in <a href="/how-we-review-suppliers/">how we review suppliers</a>. Looking for more suppliers? Use the <a href="/database/">supplier database</a> and filter by compound.</p>
        </article>
      </div>
    </section>
'''


def pep_panel(p, peps):
    a = ANN.get(p["slug"])
    if not a:
        return ""
    g = a[0]
    gname = dict(GROUPS)[g]
    facts = "".join(
        f'<div class="vx-fact"><span>{_esc(k)}</span><b>{_esc(v)}</b></div>' for k, v in (p.get("facts") or [])[:4]
    )
    rel = [q for q in peps if q["slug"] in (p.get("related") or []) and ANN.get(q["slug"])]
    relh = "".join(
        f'<a class="vx-rel" href="/peptides/{q["slug"]}/"><img src="/assets/peptides/vial-{q["slug"]}.svg" alt="" width="26" height="43" loading="lazy"><span>{_esc(q["name"])}</span></a>'
        for q in rel
    )
    return f'''<div class="vx-panel" style="--gc:{COLORS[g]}">
          <div class="vx-panel-head"><a class="vx-area-tag" href="/peptides/#{g}">{_esc(gname)}</a><span class="stk-badge stk-ev-{a[1]}">{_esc(a[2])}</span></div>
          <p class="vx-studied"><b>Studied for:</b> {_esc(a[3])}</p>
          <div class="vx-facts">{facts}</div>
          <div class="vx-panel-foot">{('<div class="vx-rels"><span>Related</span>' + relh + '</div>') if relh else ''}<a class="button vx-stack-btn" href="/tools/peptide-stack-explorer/#s={p["slug"]}">Add to Stack Explorer</a></div>
        </div>'''


# ---------- supplier review scorecards ----------
COA_METER = {"strong": (3, "Lot-level COAs published", "good"), "visible": (2, "Testing language visible, COAs limited", "mid"), "gated": (1, "COAs gated or on request", "low")}
PRICE_METER = {"budget": (1, "Budget"), "mid": (2, "Mid-range"), "premium": (3, "Premium"), "listed": (2, "Publicly listed"), "unknown": (0, "Price not stated")}


def _meter(n, total, cls):
    return '<span class="vx-meter vx-m-%s">%s</span>' % (cls, "".join('<i class="%s"></i>' % ("on" if k < n else "") for k in range(total)))


def scorecard(s):
    r = s.get("rating")
    star_html = "".join('<span class="%s">&#9733;</span>' % ("on" if k < (r or 0) else "") for k in range(5))
    big = f'<div class="vx-score-big"><b>{r}.0</b><span>out of 5</span><div class="vx-stars">{star_html}</div></div>' if r else '<div class="vx-score-big"><b>&ndash;</b><span>not yet rated</span></div>'
    cn, ctext, ccls = COA_METER.get(s["coa"], (0, "", "low"))
    pn, ptext = PRICE_METER.get(s["price"], (0, ""))
    ordered = s.get("orderedByUs")
    rows = [
        ("Documentation", _meter(cn, 3, ccls), ctext),
        ("Price tier", _meter(pn, 3, "neutral"), ptext),
        ("Hands-on check", _meter(3 if ordered else 1, 3, "good" if ordered else "neutral"), "Ordered and received by us" if ordered else "Reviewed from public pages, not ordered"),
    ]
    rh = "".join(f'<div class="vx-row"><span class="vx-row-l">{a}</span>{m}<span class="vx-row-t">{_esc(t)}</span></div>' for a, m, t in rows)
    chips = [f'Based in {_esc(s["country"])}']
    if s.get("discountCode"):
        chips.append(f'Code {_esc(s["discountCode"])}')
    for pay in (s.get("payments") or [])[:6]:
        chips.append(_esc(pay))
    ch = "".join(f"<span>{c}</span>" for c in chips)
    best = f'<p class="vx-best"><b>Best for:</b> {_esc(s["bestFor"])}</p>' if s.get("bestFor") else ""
    ship = f'<p class="vx-best"><b>Shipping:</b> {_esc(s["shipping"])}</p>' if s.get("shipping") else ""
    return f'''<!--scorecard--><section class="vx-score-sec"><div class="shell"><div class="vx-score">{big}<div class="vx-score-main"><div class="vx-score-title">Scorecard</div>{rh}<div class="vx-chips">{ch}</div>{best}{ship}</div></div></div></section><!--/scorecard-->'''


def apply_scorecards(ROOT, suppliers):
    import re
    for s in suppliers:
        p = ROOT / "suppliers" / s["slug"] / "index.html"
        if not p.exists():
            continue
        h = p.read_text(encoding="utf-8")
        h = re.sub(r"<!--scorecard-->.*?<!--/scorecard-->", "", h, flags=re.S)
        m = h.find("<main>")
        e = h.find("</section>", m) if m != -1 else -1
        if e == -1:
            continue
        e += len("</section>")
        h = h[:e] + scorecard(s) + h[e:]
        p.write_text(h, encoding="utf-8")


def db_meter(s):
    cn, ctext, ccls = COA_METER.get(s["coa"], (0, "", "low"))
    pn, ptext = PRICE_METER.get(s["price"], (0, ""))
    return f'<div class="vx-dbm"><span class="vx-dbm-i" title="{_esc(ctext)}"><em>Documentation</em>{_meter(cn, 3, ccls)}</span><span class="vx-dbm-i" title="{_esc(ptext)}"><em>Price</em>{_meter(pn, 3, "neutral")}</span></div>'


def tools_section():
    cards = [
        ("db", "#c2410c", "Supplier quiz", "Supplier finder", "Answer five quick questions about location, compounds, budget and documentation and get a ranked shortlist with the reasoning shown.", "/tools/supplier-finder/", "Take the quiz"),
        ("stack", "#7c3aed", "Research explorer", "Peptide Stack Explorer", "Drag compounds into a stack to see what each is studied for, where they overlap, the evidence level and what documentation to check.", "/tools/peptide-stack-explorer/", "Open the explorer"),
        ("book", "#b45309", "Evidence checker", "Peptide Evidence Checker", "See how far research on each peptide has progressed: stage, FDA status, amount of human evidence and documented risks, with sources.", "/tools/peptide-evidence/", "Check a peptide"),
        ("scale", "#0f766e", "COA tool", "COA mass checker", "Enter the mass from a certificate of analysis and see which compound it matches, including oxidation and look-alike forms.", "/tools/coa-mass-check/", "Open the checker"),
    ]
    out = "".join(
        f'<a class="vx-tool" style="--gc:{c}" href="{h}"><span class="vx-ico">{icon(i)}</span><div class="vx-tool-k">{k}</div><h3>{t}</h3><p>{d}</p><em>{b} &rarr;</em></a>'
        for i, c, k, t, d, h, b in cards
    )
    return f'<section><div class="shell"><div class="vx-tools">{out}</div><p class="tiny muted" style="margin-top:18px">All tools are free, need no sign-up, and are for reading documentation. We do not build dosing or reconstitution tools.</p></div></section>\n'


# ---------- blog ----------
import re as _re


def _readmins(html):
    words = len(_re.sub(r"<[^>]+>", " ", html).split())
    return max(1, round(words / 220))


def _cat(x):
    t = (x["slug"] + " " + x["title"]).lower()
    if "coa" in t or "certificate" in t or "lab" in t or "purity" in t:
        return ("COA and testing", "#2563eb")
    if "china" in t or "red-flag" in t or "scam" in t or "risk" in t:
        return ("Buying safely", "#c2410c")
    if "compar" in t or "best" in t or "vs" in t:
        return ("Comparisons", "#7c3aed")
    if "polic" in t or "review" in t or "rate" in t or "how-we" in t:
        return ("How we work", "#be185d")
    return ("Guide", "#0f766e")


def blog_index(posts):
    cards = []
    for k, x in enumerate(posts):
        cat, col = _cat(x)
        rm = _readmins(x["body"])
        cls = "vx-post vx-post-feat" if k == 0 else "vx-post"
        cards.append(
            f'<a class="{cls}" style="--gc:{col}" href="/blog/{x["slug"]}/"><div class="vx-post-meta"><span class="vx-post-cat">{_esc(cat)}</span><span>{_esc(x["dateLabel"])} &middot; {rm} min read</span></div>'
            f'<h3>{_esc(x["title"])}</h3><p>{_esc(x["description"])}</p><em>Read the post &rarr;</em></a>'
        )
    return f'<div class="vx-posts">{"".join(cards)}</div>'


def post_meta(x):
    cat, col = _cat(x)
    return f'<span class="vx-post-cat" style="--gc:{col}">{_esc(cat)}</span> <span class="tiny muted">{_readmins(x["body"])} min read</span>'


def post_cta():
    return '''<div class="vx-postcta"><div><strong>Put this into practice</strong><p>Compare suppliers side by side, then check any certificate against what you expect.</p></div><div class="vx-postcta-btns"><a class="button button-primary" href="/database/">Open the database</a><a class="button button-ghost" href="/tools/coa-mass-check/">COA mass checker</a></div></div>'''


def pep_feature(p, sup, rel):
    """One featured vendor shown at the top of each peptide page."""
    order = ("veratis", "iron", "vortex", "ngp")
    if p.get("feature") in p["suppliers"]:
        order = (p["feature"],)
    for key in order:
        if key in p["suppliers"]:
            break
    else:
        return ""
    v = sup[key]
    url = _esc(v["base"].format(h=p["suppliers"][key]))
    label = "Sponsored supplier" if key == "veratis" else "Featured supplier"
    note = v.get("codeNote") or ""
    review = f' <a href="{v["review"]}">Read our review</a>.' if v.get("review") else ""
    code = f"<span class=\"vx-feat-code\">{_esc(note)}</span>" if note else ""
    return f'''<div class="vx-feature"><div class="vx-feat-k">{label}</div><div class="vx-feat-main"><div><strong>{_esc(v["name"])}</strong> lists {_esc(p["name"])}. {code}</div><a class="button button-primary" href="{url}" target="_blank" rel="sponsored nofollow noopener noreferrer">View {_esc(p["name"])} at {_esc(v["name"])}</a></div><p class="vx-feat-note">Affiliate link; we may earn a commission at no cost to you.{review} <a href="/disclosure/">Disclosure</a>. Research use only.</p></div>'''
