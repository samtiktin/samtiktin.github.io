(function () {
  var D = window.STACKER;
  if (!D) return;
  var items = D.items, byId = {};
  items.forEach(function (i) { byId[i.slug] = i; });
  var groupName = {};
  D.groups.forEach(function (g) { groupName[g[0]] = g[1]; });
  var state = [];

  var lib = document.getElementById('stk-library');
  var drop = document.getElementById('stk-drop');
  var results = document.getElementById('stk-results');
  var search = document.getElementById('stk-search');
  var count = document.getElementById('stk-count');

  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function has(s) { return state.indexOf(s) !== -1; }

  function add(slug) {
    if (!byId[slug] || has(slug)) return;
    state.push(slug);
    update();
  }
  function remove(slug) {
    state = state.filter(function (s) { return s !== slug; });
    update();
  }

  /* ---------- library ---------- */
  function renderLibrary() {
    var q = search.value.trim().toLowerCase();
    var html = '';
    D.groups.forEach(function (g) {
      var list = items.filter(function (i) {
        return i.group === g[0] && (!q || (i.name + ' ' + i.type).toLowerCase().indexOf(q) !== -1);
      });
      if (!list.length) return;
      html += '<div class="stk-group"><div class="stk-group-title">' + esc(g[1]) + '</div><div class="stk-chips">';
      list.forEach(function (i) {
        var sel = has(i.slug);
        html += '<button type="button" class="stk-chip' + (sel ? ' is-selected' : '') + '" draggable="' + (sel ? 'false' : 'true') +
          '" data-slug="' + i.slug + '"' + (sel ? ' disabled' : '') + ' aria-label="Add ' + esc(i.name) + ' to stack">' +
          '<span class="stk-chip-name">' + esc(i.name) + '</span><span class="stk-chip-plus">' + (sel ? '&#10003;' : '+') + '</span></button>';
      });
      html += '</div></div>';
    });
    lib.innerHTML = html || '<p class="muted">No compounds match.</p>';
  }

  lib.addEventListener('click', function (e) {
    var b = e.target.closest('.stk-chip');
    if (b && !b.disabled) add(b.getAttribute('data-slug'));
  });
  lib.addEventListener('dragstart', function (e) {
    var b = e.target.closest('.stk-chip');
    if (!b) return;
    e.dataTransfer.setData('text/plain', b.getAttribute('data-slug'));
    e.dataTransfer.effectAllowed = 'copy';
  });
  ['dragenter', 'dragover'].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add('is-over'); });
  });
  ['dragleave', 'drop'].forEach(function (ev) {
    drop.addEventListener(ev, function () { drop.classList.remove('is-over'); });
  });
  drop.addEventListener('drop', function (e) {
    e.preventDefault();
    add(e.dataTransfer.getData('text/plain'));
  });
  drop.addEventListener('click', function (e) {
    var b = e.target.closest('.stk-remove');
    if (b) remove(b.getAttribute('data-slug'));
  });
  search.addEventListener('input', renderLibrary);
  document.getElementById('stk-clear').addEventListener('click', function () { state = []; update(); });
  document.getElementById('stk-share').addEventListener('click', function () {
    var btn = this, url = location.href;
    function done() { var t = btn.textContent; btn.textContent = 'Link copied'; setTimeout(function () { btn.textContent = t; }, 1600); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, done);
    else done();
  });

  /* ---------- stack list ---------- */
  function renderStack() {
    if (!state.length) {
      drop.innerHTML = '<p class="stk-empty">Drag compounds here, or click one on the left to add it.</p>';
      count.textContent = '';
      return;
    }
    count.textContent = state.length + (state.length === 1 ? ' compound' : ' compounds');
    drop.innerHTML = state.map(function (s) {
      var i = byId[s];
      return '<div class="stk-item"><img src="' + i.vial + '" alt="" width="34" height="56" loading="lazy">' +
        '<div class="stk-item-body"><strong>' + esc(i.name) + '</strong><span>' + esc(i.type) + '</span></div>' +
        '<button type="button" class="stk-remove" data-slug="' + s + '" aria-label="Remove ' + esc(i.name) + '">&times;</button></div>';
    }).join('');
  }

  /* ---------- analysis ---------- */
  var CONTAINS = { glow: ['ghk-cu', 'bpc-157', 'tb-500'], klow: ['ghk-cu', 'bpc-157', 'tb-500', 'kpv'] };
  var PAIRS = [
    ['melanotan-2', 'pt-141', 'These two are near-identical cyclic peptides about one dalton apart (1,024.2 versus 1,025.2 Da). A mislabeled vial would be hard to spot without a measured mass.'],
    ['melanotan-2', 'kpv', 'Both come from alpha-MSH biology: melanotan II is a stabilised analog of the hormone, KPV is its short tail fragment.'],
    ['cjc-1295', 'ipamorelin', 'These are very commonly sold together as one blend. If you see a blend, ask for a per-component content figure.'],
    ['cjc-1295', 'tesamorelin', 'Both are GHRH analogs acting on the same receptor family. We are not aware of research comparing them in combination.'],
    ['tesamorelin', 'ipamorelin', 'One acts on the GHRH receptor and the other on the ghrelin receptor, two separate routes to growth hormone release. Whether they interact is not established in the public literature.'],
    ['nad', '5-amino-1mq', 'Both relate to NAD+ metabolism: the enzyme NNMT that 5-amino-1MQ inhibits uses nicotinamide, an NAD+ precursor.'],
    ['mots-c', 'nad', 'Both appear in energy-metabolism research, though they work at different levels (a signalling peptide versus a coenzyme).'],
    ['ss-31', 'mots-c', 'Both are studied around mitochondrial function, one as a membrane-targeted peptide and one as a mitochondrial-derived signal.'],
    ['semax', 'selank', 'Both carry a stabilising Pro-Gly-Pro tail and come from the same Russian research tradition.'],
    ['bpc-157', 'tb-500', 'Both are studied in tissue-repair models, mostly in animals, and are commonly sold together in blends.']
  ];

  function analyse() {
    var sel = state.map(function (s) { return byId[s]; });
    var out = { dup: [], pairs: [], groups: {}, notes: [] };

    Object.keys(CONTAINS).forEach(function (b) {
      if (!has(b)) return;
      CONTAINS[b].forEach(function (c) {
        if (has(c)) out.dup.push(byId[c].name + ' is already an ingredient of ' + byId[b].name + ', so this stack counts it twice.');
      });
    });
    if (has('glow') && has('klow')) out.dup.push('KLOW is GLOW plus KPV, so choosing both repeats every GLOW ingredient.');

    PAIRS.forEach(function (p) {
      if (has(p[0]) && has(p[1])) out.pairs.push({ a: byId[p[0]].name, b: byId[p[1]].name, text: p[2] });
    });

    sel.forEach(function (i) { (out.groups[i.group] = out.groups[i.group] || []).push(i); });

    if (has('tb-500')) out.notes.push('TB-500 is a name used for two different molecules (full-length thymosin beta-4 and a short fragment). Confirm which one the product is.');
    if (has('cjc-1295')) out.notes.push('CJC-1295 is sold with and without a DAC modification, which are chemically different compounds.');
    if (has('glow') || has('klow')) out.notes.push('Blends are only as verifiable as their certificate. Look for a measured amount of each component, not one combined purity figure.');
    if (has('nad') || has('5-amino-1mq')) out.notes.push('NAD+ and 5-amino-1MQ are not peptides, so peptide-style purity numbers tell you less. Ask what testing covers content and identity.');
    return out;
  }

  function evCount(sel) {
    var c = { drug: [], clinical: [], pre: [], basic: [], none: [] };
    sel.forEach(function (i) { c[i.ev].push(i.name); });
    return c;
  }

  /* ---------- results ---------- */
  function renderResults() {
    if (!state.length) {
      results.innerHTML = '<div class="stk-card stk-hint"><h2>Your breakdown appears here</h2><p>Add two or more compounds to see overlaps, evidence levels and the documentation to check. Even one compound shows what it is studied for.</p></div>';
      return;
    }
    var sel = state.map(function (s) { return byId[s]; });
    var a = analyse(), ev = evCount(sel);
    var areas = Object.keys(a.groups).length;
    var h = '';

    h += '<div class="stk-card stk-summary"><h2>Breakdown for your stack</h2><p>' + sel.length + (sel.length === 1 ? ' compound' : ' compounds') +
      ' across ' + areas + (areas === 1 ? ' research area' : ' research areas') + '. ';
    var pre = ev.pre.length + ev.none.length;
    h += pre + ' of ' + sel.length + ' rest on preclinical work or have no research on the product itself.</p></div>';

    if (a.dup.length) {
      h += '<div class="stk-card stk-warn"><h3>Repeated ingredients</h3><ul>' + a.dup.map(function (d) { return '<li>' + esc(d) + '</li>'; }).join('') + '</ul></div>';
    }

    h += '<div class="stk-card"><h3>What each compound is studied for</h3><div class="stk-list">' + sel.map(function (i) {
      return '<div class="stk-row"><div class="stk-row-head"><strong>' + esc(i.name) + '</strong><span class="stk-badge stk-ev-' + i.ev + '">' + esc(i.evLabel) + '</span></div>' +
        '<p>' + esc(i.studied) + '</p><p class="stk-check"><span>Check on the COA:</span> ' + esc(i.check) + '</p>' +
        '<a class="stk-link" href="/peptides/' + i.slug + '/">Read the ' + esc(i.name) + ' guide</a></div>';
    }).join('') + '</div></div>';

    h += '<div class="stk-card"><h3>Research areas covered</h3><ul>' + D.groups.filter(function (g) { return a.groups[g[0]]; }).map(function (g) {
      var names = a.groups[g[0]].map(function (i) { return esc(i.name); }).join(', ');
      var extra = a.groups[g[0]].length > 1 ? ' <span class="muted">Several compounds in one area: we are not aware of published work testing them together.</span>' : '';
      return '<li><strong>' + esc(g[1]) + ':</strong> ' + names + extra + '</li>';
    }).join('') + '</ul></div>';

    if (a.pairs.length) {
      h += '<div class="stk-card"><h3>Where they overlap or relate</h3><ul>' + a.pairs.map(function (p) {
        return '<li><strong>' + esc(p.a) + ' and ' + esc(p.b) + '.</strong> ' + esc(p.text) + '</li>';
      }).join('') + '</ul></div>';
    }

    h += '<div class="stk-card"><h3>Evidence snapshot</h3><ul>';
    if (ev.drug.length) h += '<li><strong>Prescription analog exists:</strong> ' + esc(ev.drug.join(', ')) + '. The approved products are separate pharmaceutical products; research-grade vials are an unregulated supply.</li>';
    if (ev.clinical.length) h += '<li><strong>Human research or development program:</strong> ' + esc(ev.clinical.join(', ')) + '. These are academic or company studies, not evidence about research vials.</li>';
    if (ev.pre.length) h += '<li><strong>Preclinical only:</strong> ' + esc(ev.pre.join(', ')) + '. Cell and animal results do not establish effects in people.</li>';
    if (ev.basic.length) h += '<li><strong>Basic-science molecules:</strong> ' + esc(ev.basic.join(', ')) + '. A large literature on the molecule in cells, which is not the same as evidence about supplementing it.</li>';
    if (ev.none.length) h += '<li><strong>No research on the product itself:</strong> ' + esc(ev.none.join(', ')) + '. Only the individual ingredients have been studied.</li>';
    h += '</ul></div>';

    if (a.notes.length) {
      h += '<div class="stk-card"><h3>Identity pitfalls to know about</h3><ul>' + a.notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul></div>';
    }

    h += '<div class="stk-card"><h3>Documentation checklist for this stack</h3><p>For each product, ask for a certificate tied to the exact lot, from a named independent laboratory, showing measured mass, purity and net content. Then compare the mass to the expected value with our <a href="/tools/coa-mass-check/">COA mass checker</a>.</p><ul>' +
      sel.map(function (i) { return '<li><strong>' + esc(i.name) + ':</strong> ' + esc(i.check) + '</li>'; }).join('') + '</ul></div>';

    // vendors
    var vend = D.vendors.map(function (v) {
      var have = sel.filter(function (i) { return D.links[i.slug] && D.links[i.slug][v.id]; });
      return { v: v, have: have };
    }).filter(function (x) { return x.have.length; }).sort(function (x, y) { return y.have.length - x.have.length; });
    h += '<div class="stk-card"><h3>Where you can source these</h3>';
    if (vend.length) {
      h += '<p>Vendors in our directory that list the compounds in your stack. Links are affiliate or sponsored links; we may earn a commission at no cost to you. See our <a href="/disclosure/">disclosure</a>.</p><div class="stk-vendors">';
      vend.forEach(function (x) {
        var all = x.have.length === sel.length;
        h += '<div class="stk-vendor"><div class="stk-row-head"><strong>' + esc(x.v.name) + '</strong><span class="stk-badge ' + (all ? 'stk-ev-all' : 'stk-ev-part') + '">' +
          (all ? 'Lists all ' + sel.length : 'Lists ' + x.have.length + ' of ' + sel.length) + '</span></div><div class="stk-vlinks">' +
          x.have.map(function (i) { return '<a href="' + esc(D.links[i.slug][x.v.id]) + '" target="_blank" rel="sponsored nofollow noopener noreferrer">' + esc(i.name) + '</a>'; }).join('') + '</div></div>';
      });
      h += '</div>';
    } else {
      h += '<p>None of our listed vendors carry these. Use the <a href="/database/">supplier database</a> to search more broadly.</p>';
    }
    h += '</div>';

    h += '<div class="stk-card stk-unknown"><h3>What we cannot tell you</h3><p>Published research almost never tests these compounds in combination, so what they might do together is unknown. Mixing materials also raises questions of stability and compatibility that suppliers do not document. This tool gives no dosing, timing or human-use guidance, and a longer stack only multiplies what has to be verified. If you have a health question, talk to a licensed clinician.</p></div>';

    results.innerHTML = h;
  }

  /* ---------- state / url ---------- */
  function writeHash() {
    var h = state.length ? '#s=' + state.join(',') : '';
    if (history.replaceState) history.replaceState(null, '', location.pathname + h);
  }
  function readHash() {
    var m = location.hash.match(/s=([^&]*)/);
    if (!m) return;
    m[1].split(',').forEach(function (s) { if (byId[s] && !has(s)) state.push(s); });
  }
  function update() {
    renderLibrary();
    renderStack();
    renderResults();
    writeHash();
  }

  readHash();
  update();
})();
