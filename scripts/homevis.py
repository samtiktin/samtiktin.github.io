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


COLORS = {"repair": "#0f766e", "gh": "#2563eb", "melano": "#c2410c", "mito": "#7c3aed", "neuro": "#be185d", "repro": "#b45309", "aging": "#4d7c0f"}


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
