"""Generates /tools/peptide-stack-explorer/ (research-framed stack explorer)."""
import json

GROUPS = [
    ("repair", "Tissue and skin biology"),
    ("gh", "Growth hormone axis"),
    ("melano", "Melanocortin system"),
    ("mito", "Mitochondria, energy and redox"),
    ("neuro", "Neuropeptides and stress"),
    ("repro", "Reproductive signalling"),
    ("aging", "Ageing and telomere biology"),
    ("metab", "Metabolic and incretin signalling"),
    ("immune", "Immune and host defence"),
]

# evidence categories: drug = a prescription/approved analog exists; clinical = human research or development program;
# pre = preclinical (cell/animal); basic = basic-science molecule; none = no research on the product itself
ANN = {
    "bpc-157": ("repair", "pre", "Preclinical, mostly rodent", "Tissue-repair and gut-protection models in rodents.", "Mass about 1,419.5 Da; salt form and net peptide content."),
    "tb-500": ("repair", "pre", "Preclinical; identity varies", "Cell-migration and tissue-repair models linked to thymosin beta-4.", "Which molecule it is: full-length (about 4,963 Da) or the short fragment (about 889 Da)."),
    "ghk-cu": ("repair", "pre", "Cell and tissue models", "Skin, wound-remodelling and gene-expression studies in cells and tissue models.", "Copper content and ratio; about 403 Da as the copper complex."),
    "glow": ("repair", "none", "Blend itself unstudied", "A blend of three peptides (usually GHK-Cu, BPC-157, TB-500), each studied separately.", "A measured amount for every component that reconciles with the label total."),
    "klow": ("repair", "none", "Blend itself unstudied", "The GLOW ingredients plus KPV, each studied separately; the blend itself is unstudied.", "A measured amount for every component, including the small KPV, that reconciles with the label."),
    "tesamorelin": ("gh", "drug", "Prescription analog exists", "Growth-hormone-releasing-hormone receptor signalling. A pharmaceutical version exists; research vials are a separate supply.", "Confirm the modified N-terminus and net peptide content."),
    "ipamorelin": ("gh", "pre", "Preclinical; not an approved drug", "Ghrelin-receptor (GHSR) signalling and growth hormone release in preclinical models.", "Mass about 711.9 Da; confirm the Aib and D-amino-acid sequence."),
    "cjc-1295": ("gh", "pre", "Not an approved drug", "GHRH-receptor signalling; sold with or without a half-life-extending DAC modification.", "With DAC or without, and per-component content if it is a blend with ipamorelin."),
    "melanotan-2": ("melano", "pre", "Not approved; regulator warnings", "A cyclic alpha-MSH analog acting on several melanocortin receptors.", "Mass about 1,024.2 Da; confirm it is not PT-141 or melanotan I."),
    "pt-141": ("melano", "drug", "Prescription analog exists", "A melanocortin receptor agonist; a pharmaceutical version is an approved prescription drug.", "Mass about 1,025.2 Da versus melanotan II at 1,024.2 Da."),
    "kpv": ("melano", "pre", "Preclinical", "The tail fragment of alpha-MSH, studied in inflammation models in cells and mice.", "Mass about 342.4 Da; counter-ion weight and amide versus acid ending."),
    "mots-c": ("mito", "pre", "Preclinical (cell, animal)", "A mitochondrial-derived peptide studied in metabolism and ageing models.", "Mass about 2,174.6 Da; methionine oxidation (+16 Da) and test date."),
    "ss-31": ("mito", "clinical", "Pharmaceutical form in development", "A mitochondria-targeted peptide; a pharmaceutical form, elamipretide, has been in clinical development.", "The modified residues (D-Arg, dimethyl-Tyr), mass and net content."),
    "nad": ("mito", "basic", "Well-studied coenzyme", "A coenzyme in cellular energy metabolism and a substrate for sirtuin and PARP enzymes. Not a peptide.", "Measured content in mg (about 663.4 Da) and water content."),
    "glutathione": ("mito", "basic", "Well-studied in cell biology", "Cellular redox balance, the GSH/GSSG couple.", "Reduced (about 307.3 Da) versus oxidised (about 612.6 Da) and a thiol assay."),
    "5-amino-1mq": ("mito", "pre", "Preclinical (mouse)", "Inhibition of the enzyme NNMT in cell and mouse metabolism studies. Not a peptide.", "Salt form, NMR identity and residual solvents; cation near 159.1 Da."),
    "semax": ("neuro", "pre", "Studied mainly in Russia", "An ACTH-fragment analog studied for neuronal and stress-response effects.", "Mass about 813.9 Da; plain versus N-acetyl form."),
    "selank": ("neuro", "pre", "Studied mainly in Russia", "A tuftsin analog studied for immune and anxiety-related signalling.", "Mass about 751.9 Da; plain versus N-acetyl form."),
    "dsip": ("neuro", "pre", "Evidence mixed; mechanism unresolved", "A 1970s-discovered sleep-related peptide whose mechanism remains unresolved.", "Mass about 848.8 Da; tryptophan oxidation peaks."),
    "kisspeptin": ("repro", "clinical", "Academic human studies; not approved", "KISS1R signalling and the neurons that control gonadotropin-releasing hormone.", "Mass about 1,302.4 Da; which kisspeptin fragment and an amide ending."),
    "retatrutide": ("metab", "clinical", "Phase 3; not yet approved", "Combined GIP, GLP-1 and glucagon receptor signalling; in late-stage sponsor trials. Research vials are not the manufacturer's product.", "Mass about 4.7 kDa, measured content and whether the label uses a code name."),
    "thymosin-alpha-1": ("immune", "clinical", "Approved abroad; not in the US", "Immune signalling, including toll-like receptor pathways in dendritic cells; studied in infection and cancer settings with mixed results.", "Mass about 3,108.3 Da and the N-terminal acetyl group."),
    "ll-37": ("immune", "clinical", "Early human studies; mostly preclinical", "The human cathelicidin host-defence peptide: antimicrobial, immune-signalling and wound-biology studies.", "Mass about 4,493.3 Da; very basic, so counter-ion and content matter."),
    "epithalon": ("aging", "pre", "Cell and animal; no human trials", "Telomerase and ageing biology in cells and rodents, mostly from one research network.", "Mass about 390.4 Da; look for iso-aspartate impurities."),
}

VENDORS = [("iron", "Iron Peptides"), ("ngp", "Next Gen Peps"), ("veratis", "Veratis"), ("vortex", "Vortex Research")]


def stacker_page(ROOT, SITE, HEADER, FOOTER, nav, esc):
    data = json.loads((ROOT / "data" / "peptides.json").read_text(encoding="utf-8"))
    sup = data["suppliers"]
    items, links = [], {}
    for p in data["peptides"]:
        a = ANN.get(p["slug"])
        if not a or not (ROOT / "data" / "peptide-pages" / f"{p['slug']}.html").exists():
            continue
        g, ev, evl, studied, check = a
        items.append({"slug": p["slug"], "name": p["name"], "type": p["type"], "group": g, "ev": ev, "evLabel": evl,
                      "studied": studied, "check": check, "vial": f"/assets/peptides/vial-{p['slug']}.svg"})
        links[p["slug"]] = {k: sup[k]["base"].format(h=p["suppliers"][k]) for k in p["suppliers"] if k in sup}
    payload = {"groups": GROUPS, "items": items, "links": links, "vendors": [{"id": k, "name": n} for k, n in VENDORS]}
    title = "Peptide Stack Explorer: Compare Research Peptides Side by Side | PeptideSuppliers.org"
    desc = "Free tool: pick research peptides, build a stack, and see what each compound is studied for, where they overlap, the evidence level and what documentation to check. Research use only."
    url = "/tools/peptide-stack-explorer/"
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Peptide Stack Explorer", "url": SITE + url,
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
    <section class="page-hero"><div class="shell"><div class="page-hero-card db-hero">
      <div class="eyebrow"><a href="/tools/">Tools</a> &middot; Research explorer</div>
      <h1 class="page-title">Peptide Stack Explorer</h1>
      <p>Drag compounds into your stack, or tap to add them. You get a research breakdown: what each one is studied for, where they overlap, how strong the evidence is, and what documentation to ask for.</p>
      <div class="notice stk-note"><strong>Research use only.</strong> This tool does not predict effects in people, and we do not give dosing, timing or human-use guidance. For almost every combination here, no published research tests them together.</div>
    </div></div></section>
    <section><div class="shell">
      <div class="stk-layout">
        <div class="stk-lib">
          <label class="sr-only" for="stk-search">Search compounds</label>
          <input id="stk-search" class="input" type="search" placeholder="Search compounds" autocomplete="off">
          <div id="stk-library" class="stk-library"></div>
        </div>
        <div class="stk-stack">
          <div class="stk-stack-head"><h2>Your stack</h2><span id="stk-count" class="muted"></span></div>
          <div id="stk-drop" class="stk-drop" aria-label="Drop compounds here" aria-live="polite">
            <p class="stk-empty">Drag compounds here, or click one on the left to add it.</p>
          </div>
          <div class="button-row">
            <button class="button button-ghost" type="button" id="stk-clear">Clear stack</button>
            <button class="button button-ghost" type="button" id="stk-share">Copy link to this stack</button>
          </div>
        </div>
      </div>
    </div></section>
    <section><div class="shell"><div id="stk-results" class="stk-results" aria-live="polite"></div></div></section>
    <section><div class="shell"><article class="post post-wide">
      <h2>How to read this</h2>
      <p>This is a reading aid, not advice. The breakdown draws on the same background as our <a href="/peptides/">peptide guides</a>. Evidence labels describe what the public literature contains: a "preclinical" label means cell or animal work, and a "prescription analog exists" label means a pharmaceutical version of a related molecule has been approved, which says nothing about research-grade vials. Nothing here is medical advice. See the <a href="/medical-disclaimer/">medical disclaimer</a> and our <a href="/how-we-review-suppliers/">review methodology</a>.</p>
    </article></div></section>
  </main>
  <script>window.STACKER = {json.dumps(payload)};</script>
  <script src="/assets/stacker.js" defer></script>
{FOOTER}
  <script src="/assets/site.js" defer></script>
</body>
</html>
"""
    d = ROOT / "tools" / "peptide-stack-explorer"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if SITE + url not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{SITE}{url}</loc>\n    <lastmod>2026-12-12</lastmod>\n  </url>\n</urlset>")
        (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
