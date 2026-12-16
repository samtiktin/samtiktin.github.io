(function () {
  var D = window.FINDER;
  var app = document.getElementById('fnd-app');
  if (!D || !app) return;

  var STEPS = [
    { id: 'where', q: 'Where will the order ship to?', help: 'Some suppliers only ship inside the United States.', type: 'single',
      opts: [['us', 'The United States'], ['intl', 'Outside the US'], ['any', 'Not sure yet']] },
    { id: 'comp', q: 'Which compounds are you looking for?', help: 'Pick any that apply. We only show suppliers that list at least one.', type: 'multi', opts: null, none: 'Show me everything' },
    { id: 'budget', q: 'What matters more on price?', help: 'We use each supplier’s price tier, not a live price check.', type: 'single',
      opts: [['low', 'Keep it low'], ['mid', 'Mid-range is fine'], ['any', 'Price is not a factor']] },
    { id: 'docs', q: 'How much does published documentation matter?', help: 'Certificates of analysis (COAs) show what was tested.', type: 'single',
      opts: [['must', 'Essential: only suppliers that publish COAs'], ['nice', 'Important: rank them higher'], ['any', 'Not a deciding factor']] },
    { id: 'extra', q: 'Anything else that helps?', help: 'Optional. Each one nudges the ranking.', type: 'multi',
      opts: [['code', 'Has a discount code'], ['ordered', 'We placed an order with them'], ['cards', 'Accepts cards or Apple Pay / PayPal'], ['usbased', 'Based in the US']] }
  ];
  STEPS[1].opts = D.compounds.map(function (c) { return [c, c]; });

  var ans = { where: null, comp: [], budget: null, docs: null, extra: [] };
  var step = 0, showAll = false, done = false;

  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function stars(n) { var s = ''; for (var i = 0; i < 5; i++) s += '<span class="' + (i < n ? 'on' : '') + '">&#9733;</span>'; return '<span class="vx-stars">' + s + '</span>'; }

  /* ---------- quiz ---------- */
  function progress() {
    var p = done ? 100 : Math.round((step / STEPS.length) * 100);
    return '<div class="fnd-progress" role="progressbar" aria-valuenow="' + p + '" aria-valuemin="0" aria-valuemax="100"><i style="width:' + p + '%"></i></div>';
  }
  function canNext() {
    var s = STEPS[step];
    if (s.type === 'single') return !!ans[s.id];
    return true;
  }
  function renderStep() {
    var s = STEPS[step];
    var h = progress() + '<div class="fnd-card"><div class="fnd-count">Question ' + (step + 1) + ' of ' + STEPS.length + '</div><h2>' + esc(s.q) + '</h2><p class="muted">' + esc(s.help) + '</p><div class="fnd-opts">';
    s.opts.forEach(function (o) {
      var on = s.type === 'single' ? ans[s.id] === o[0] : ans[s.id].indexOf(o[0]) !== -1;
      h += '<button type="button" class="fnd-opt' + (on ? ' is-on' : '') + '" data-v="' + esc(o[0]) + '" aria-pressed="' + on + '"><span class="fnd-tick">' + (on ? '&#10003;' : '') + '</span>' + esc(o[1]) + '</button>';
    });
    h += '</div>';
    if (s.none) h += '<p class="tiny muted fnd-skip">Leave all unselected to include every compound.</p>';
    h += '<div class="fnd-nav">' + (step > 0 ? '<button type="button" class="button button-ghost" id="fnd-back">Back</button>' : '<span></span>') +
      '<button type="button" class="button button-primary" id="fnd-next"' + (canNext() ? '' : ' disabled') + '>' + (step === STEPS.length - 1 ? 'See my shortlist' : 'Next') + '</button></div></div>';
    app.innerHTML = h;
  }

  /* ---------- scoring ---------- */
  var BUDGET = {
    low: { budget: 15, mid: 8, listed: 6, unknown: 4, premium: 0 },
    mid: { mid: 15, budget: 10, listed: 8, unknown: 5, premium: 5 }
  };
  var PRICE_NAME = { budget: 'budget-tier', mid: 'mid-range', premium: 'premium', listed: 'publicly priced', unknown: 'price not stated' };

  function cardsOk(s) { return s.pay.some(function (p) { return /card|visa|mastercard|apple pay|paypal/i.test(p); }); }

  function score() {
    var wantsDocs = ans.docs === 'must' ? 1 : ans.docs === 'nice' ? 1 : 0.4;
    var max = 40 + (ans.comp.length ? 25 : 0) + 20 * wantsDocs + (BUDGET[ans.budget] ? 15 : 0) + (ans.where === 'us' ? 5 : 0) + ans.extra.length * 4 + (ans.extra.indexOf('ordered') !== -1 ? 1 : 0);
    var out = [], excluded = 0;
    D.suppliers.forEach(function (s) {
      var why = [], warn = [], pts = 0;
      // location
      if (ans.where === 'intl' && s.ships !== 'intl') { excluded++; return; }
      if (ans.where === 'intl') why.push('Ships outside the US');
      if (ans.where === 'us') {
        if (s.country === 'US') { pts += 5; why.push('Based in the US'); }
        else if (s.ships === 'us') warn.push('Based in ' + s.country + ' but lists US-only shipping');
      }
      // compounds
      var matched = [], missing = [];
      if (ans.comp.length) {
        ans.comp.forEach(function (c) { (s.tags.indexOf(c) !== -1 ? matched : missing).push(c); });
        if (!matched.length) { excluded++; return; }
        pts += (matched.length / ans.comp.length) * 25;
        why.push('Lists ' + matched.join(', '));
        if (missing.length) warn.push('Does not highlight ' + missing.join(', '));
      }
      // docs
      if (ans.docs === 'must' && s.coa !== 'strong') { excluded++; return; }
      var coaPts = s.coa === 'strong' ? 20 : s.coa === 'visible' ? 8 : 0;
      pts += coaPts * wantsDocs;
      if (s.coa === 'strong') why.push('Publishes COAs');
      else if (s.coa === 'visible') warn.push('Shows testing language but limited COAs');
      else warn.push('COAs are gated or on request');
      // rating
      var r = s.rating || 2.5;
      pts += (r / 5) * 40;
      if (s.rating) why.push('Rated ' + s.rating + ' of 5 in our reviews'); else warn.push('Not yet rated');
      // budget
      if (BUDGET[ans.budget]) {
        var b = BUDGET[ans.budget][s.price] || 0;
        pts += b;
        if (b >= 10) why.push((s.price === 'budget' ? 'Budget-tier' : 'Mid-range') + ' pricing');
        else if (s.price === 'premium') warn.push('Premium price tier');
        else if (s.price === 'unknown') warn.push('Price not stated');
      }
      // extras
      if (ans.extra.indexOf('code') !== -1 && s.code) { pts += 4; why.push('Discount code ' + s.code); }
      if (ans.extra.indexOf('ordered') !== -1 && s.ordered) { pts += 5; why.push('We ordered and received from them'); }
      if (ans.extra.indexOf('cards') !== -1 && cardsOk(s)) { pts += 4; why.push('Accepts cards or wallet payments'); }
      if (ans.extra.indexOf('usbased') !== -1 && s.country === 'US') { pts += 4; if (why.indexOf('Based in the US') === -1) why.push('Based in the US'); }
      if (!s.ordered) warn.push('Reviewed from public pages, not ordered');
      out.push({ s: s, pts: pts, pct: Math.min(99, Math.round((pts / max) * 100)), why: why, warn: warn });
    });
    out.sort(function (a, b) { return b.pts - a.pts || (b.s.rating || 0) - (a.s.rating || 0) || a.s.name.localeCompare(b.s.name); });
    return { list: out, excluded: excluded };
  }

  /* ---------- results ---------- */
  function summary() {
    var p = [];
    p.push(ans.where === 'us' ? 'shipping to the US' : ans.where === 'intl' ? 'shipping outside the US' : 'any location');
    p.push(ans.comp.length ? ans.comp.join(', ') : 'any compound');
    p.push(ans.budget === 'low' ? 'low price' : ans.budget === 'mid' ? 'mid-range price' : 'price not a factor');
    p.push(ans.docs === 'must' ? 'COAs required' : ans.docs === 'nice' ? 'COAs preferred' : 'documentation flexible');
    return p.join(' · ');
  }
  function renderResults() {
    var r = score(), list = r.list;
    var shown = showAll ? list.slice(0, 12) : list.slice(0, 5);
    var h = progress() + '<div class="fnd-sum"><div><div class="fnd-count">Your shortlist</div><strong>' + list.length + ' of ' + D.suppliers.length + ' suppliers match</strong><span>' + esc(summary()) + '</span></div>' +
      '<div class="fnd-sum-btns"><button type="button" class="button button-ghost" id="fnd-edit">Edit answers</button><button type="button" class="button button-ghost" id="fnd-restart">Start over</button></div></div>';
    if (!list.length) {
      h += '<div class="fnd-card"><h2>No suppliers match every answer</h2><p>Try loosening one answer, for example allow suppliers that do not publish COAs, or pick fewer compounds. You can also filter by hand in the <a href="/database/">supplier database</a>.</p></div>';
    }
    shown.forEach(function (x, i) {
      var s = x.s;
      var link = ans.comp.length ? '/database/?compound=' + encodeURIComponent(ans.comp[0].toLowerCase()) : '/database/';
      h += '<article class="fnd-res' + (i === 0 ? ' is-top' : '') + '"><div class="fnd-rank">' + (i + 1) + '</div><div class="fnd-res-body">' +
        '<div class="fnd-res-head"><h3><a href="' + esc(s.review) + '">' + esc(s.name) + '</a> ' + (s.rating ? stars(s.rating) : '') + '</h3>' +
        '<div class="fnd-match" title="Match score"><b>' + x.pct + '%</b><span>match</span></div></div>' +
        (s.sponsored ? '<span class="fnd-spons">Sponsored listing &middot; no ranking boost</span>' : '') +
        '<div class="fnd-bar"><i style="width:' + x.pct + '%"></i></div>' +
        '<p class="fnd-sum-line">' + esc(s.sum) + '</p>' +
        '<div class="fnd-cols"><div><div class="fnd-h fnd-good">Why it matched</div><ul>' + x.why.map(function (w) { return '<li>' + esc(w) + '</li>'; }).join('') + '</ul></div>' +
        (x.warn.length ? '<div><div class="fnd-h fnd-warn">Keep in mind</div><ul>' + x.warn.slice(0, 4).map(function (w) { return '<li>' + esc(w) + '</li>'; }).join('') + '</ul></div>' : '') + '</div>' +
        '<div class="button-row"><a class="button button-primary" href="' + esc(s.review) + '">Read our review</a><a class="button button-ghost" href="' + esc(s.site) + '" target="_blank" rel="' + esc(s.rel) + '">Visit site</a></div></div></article>';
    });
    if (list.length > 5) {
      h += '<div class="fnd-more"><button type="button" class="button button-ghost" id="fnd-more">' + (showAll ? 'Show fewer' : 'Show more (' + Math.min(12, list.length) + ' total)') + '</button> <a class="button button-ghost" href="' + (ans.comp.length ? '/database/?compound=' + encodeURIComponent(ans.comp[0].toLowerCase()) : '/database/') + '">Open the full database</a></div>';
    }
    h += '<p class="tiny muted fnd-foot">Links to supplier sites may be affiliate or sponsored links; we may earn a commission at no cost to you. Rankings come from our review data and your answers, not from paid placement. Research use only. See our <a href="/disclosure/">disclosure</a>.</p>';
    app.innerHTML = h;
    var top = app.getBoundingClientRect().top + window.pageYOffset - 90;
    if (top < window.pageYOffset) window.scrollTo({ top: top, behavior: 'smooth' });
  }

  function render() { if (done) renderResults(); else renderStep(); }

  app.addEventListener('click', function (e) {
    var t = e.target;
    var opt = t.closest('.fnd-opt');
    if (opt) {
      var s = STEPS[step], v = opt.getAttribute('data-v');
      if (s.type === 'single') ans[s.id] = v;
      else {
        var i = ans[s.id].indexOf(v);
        if (i === -1) ans[s.id].push(v); else ans[s.id].splice(i, 1);
      }
      renderStep();
      return;
    }
    var b = t.closest('button');
    if (!b) return;
    if (b.id === 'fnd-next') { if (!canNext()) return; if (step < STEPS.length - 1) { step++; renderStep(); } else { done = true; showAll = false; render(); } }
    else if (b.id === 'fnd-back') { step = Math.max(0, step - 1); renderStep(); }
    else if (b.id === 'fnd-restart') { ans = { where: null, comp: [], budget: null, docs: null, extra: [] }; step = 0; done = false; render(); }
    else if (b.id === 'fnd-edit') { done = false; step = 0; render(); }
    else if (b.id === 'fnd-more') { showAll = !showAll; renderResults(); }
  });

  render();
})();
