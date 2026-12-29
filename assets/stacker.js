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
    var out = { dup: [], pairs: [], groups: {}, notes: [], edges: [] };

    Object.keys(CONTAINS).forEach(function (b) {
      if (!has(b)) return;
      CONTAINS[b].forEach(function (c) {
        if (has(c)) {
          out.dup.push(byId[c].name + ' is already an ingredient of ' + byId[b].name + ', so this stack counts it twice.');
          out.edges.push({ a: b, b: c, t: 'dup' });
        }
      });
    });
    if (has('glow') && has('klow')) {
      out.dup.push('KLOW is GLOW plus KPV, so choosing both repeats every GLOW ingredient.');
      out.edges.push({ a: 'glow', b: 'klow', t: 'dup' });
    }

    PAIRS.forEach(function (p) {
      if (has(p[0]) && has(p[1])) {
        out.pairs.push({ a: byId[p[0]].name, b: byId[p[1]].name, text: p[2], sa: p[0], sb: p[1] });
        out.edges.push({ a: p[0], b: p[1], t: 'rel' });
      }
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

  /* ---------- visual helpers ---------- */
  var GCOL = { repair: '#0f766e', gh: '#2563eb', melano: '#c2410c', mito: '#7c3aed', neuro: '#be185d', repro: '#b45309', aging: '#4d7c0f', metab: '#0369a1', immune: '#b91c1c' };
  var EVL = [
    ['drug', 'Prescription analog exists'],
    ['clinical', 'Human research or program'],
    ['basic', 'Basic-science molecule'],
    ['pre', 'Preclinical only'],
    ['none', 'Product itself unstudied']
  ];
  function gcol(g) { return GCOL[g] || '#475569'; }

  function evBar(ev, n) {
    var seg = '', leg = '';
    EVL.forEach(function (e) {
      var k = ev[e[0]].length;
      if (!k) return;
      seg += '<div class="stk-seg stk-ev-' + e[0] + '" style="flex:' + k + '" title="' + esc(e[1]) + ': ' + k + '"><span>' + k + '</span></div>';
      leg += '<li><i class="stk-dot stk-ev-' + e[0] + '"></i>' + esc(e[1]) + ' <b>' + k + '</b></li>';
    });
    return '<div class="stk-bar" role="img" aria-label="Evidence mix of the stack">' + seg + '</div><ul class="stk-legend">' + leg + '</ul>';
  }

  function network(sel, edges) {
    var n = sel.length, W = 560, H = 400, cx = W / 2, cy = H / 2, rx = 175, ry = 135, pos = {};
    sel.forEach(function (i, k) {
      if (n === 1) { pos[i.slug] = { x: cx, y: cy, a: 0 }; return; }
      var a = -Math.PI / 2 + (2 * Math.PI * k) / n;
      pos[i.slug] = { x: cx + rx * Math.cos(a), y: cy + ry * Math.sin(a), a: a };
    });
    var s = '<svg class="stk-net" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Relationships between the compounds in your stack">';
    edges.forEach(function (e) {
      var p = pos[e.a], q = pos[e.b];
      if (!p || !q) return;
      s += '<line x1="' + p.x.toFixed(1) + '" y1="' + p.y.toFixed(1) + '" x2="' + q.x.toFixed(1) + '" y2="' + q.y.toFixed(1) + '" class="stk-edge stk-edge-' + e.t + '"/>';
    });
    sel.forEach(function (i) {
      var p = pos[i.slug], cos = Math.cos(p.a), anchor = Math.abs(cos) < 0.25 ? 'middle' : (cos > 0 ? 'start' : 'end');
      var dx = anchor === 'middle' ? 0 : (cos > 0 ? 15 : -15);
      var dy = anchor === 'middle' ? (Math.sin(p.a) > 0 ? 26 : -16) : 4;
      s += '<circle cx="' + p.x.toFixed(1) + '" cy="' + p.y.toFixed(1) + '" r="10" fill="' + gcol(i.group) + '" stroke="#fff" stroke-width="2.5"/>' +
        '<text x="' + (p.x + dx).toFixed(1) + '" y="' + (p.y + dy).toFixed(1) + '" text-anchor="' + anchor + '" class="stk-net-label">' + esc(i.name) + '</text>';
    });
    return s + '</svg>';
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

    var weak = ev.pre.length + ev.none.length;
    h += '<div class="stk-card stk-summary"><h2>Breakdown for your stack</h2>' +
      '<div class="stk-tiles">' +
      '<div class="stk-tile"><b>' + sel.length + '</b><span>' + (sel.length === 1 ? 'compound' : 'compounds') + '</span></div>' +
      '<div class="stk-tile"><b>' + areas + '</b><span>research ' + (areas === 1 ? 'area' : 'areas') + '</span></div>' +
      '<div class="stk-tile' + (a.pairs.length ? '' : ' is-zero') + '"><b>' + a.pairs.length + '</b><span>overlaps</span></div>' +
      '<div class="stk-tile' + (a.dup.length ? ' is-warn' : ' is-zero') + '"><b>' + a.dup.length + '</b><span>repeated</span></div>' +
      '<div class="stk-tile' + (weak ? ' is-warn' : ' is-zero') + '"><b>' + weak + '/' + sel.length + '</b><span>preclinical or unstudied</span></div></div>' +
      '<h3 class="stk-sub">Evidence mix</h3>' + evBar(ev, sel.length) + '</div>';

    if (a.dup.length) {
      h += '<div class="stk-card stk-warn"><h3>Repeated ingredients</h3><ul>' + a.dup.map(function (d) { return '<li>' + esc(d) + '</li>'; }).join('') + '</ul></div>';
    }

    h += '<div class="stk-card"><h3>What each compound is studied for</h3><div class="stk-cgrid">' + sel.map(function (i) {
      return '<div class="stk-cc" style="--gc:' + gcol(i.group) + '"><div class="stk-cc-top"><img src="' + i.vial + '" alt="" width="34" height="56" loading="lazy">' +
        '<div><strong>' + esc(i.name) + '</strong><span class="stk-area">' + esc(groupName[i.group] || '') + '</span>' +
        '<span class="stk-badge stk-ev-' + i.ev + '">' + esc(i.evLabel) + '</span></div></div>' +
        '<p>' + esc(i.studied) + '</p><p class="stk-check"><span>Check on the COA:</span> ' + esc(i.check) + '</p>' +
        '<a class="stk-link" href="/peptides/' + i.slug + '/">Read the ' + esc(i.name) + ' guide</a></div>';
    }).join('') + '</div></div>';

    h += '<div class="stk-card"><h3>Research areas covered</h3><div class="stk-areas">' + D.groups.filter(function (g) { return a.groups[g[0]]; }).map(function (g) {
      var list = a.groups[g[0]];
      return '<div class="stk-area-row" style="--gc:' + gcol(g[0]) + '"><div class="stk-area-name">' + esc(g[1]) + '</div>' +
        '<div class="stk-area-chips">' + list.map(function (i) { return '<span>' + esc(i.name) + '</span>'; }).join('') + '</div>' +
        (list.length > 1 ? '<div class="stk-area-note">' + list.length + ' compounds in one area. We are not aware of published work testing them together.</div>' : '') + '</div>';
    }).join('') + '</div></div>';

    if (sel.length > 1) {
      h += '<div class="stk-card"><h3>How the compounds connect</h3>' + network(sel, a.edges) +
        '<ul class="stk-legend stk-netkey"><li><i class="stk-line stk-edge-rel"></i>Related biology or commonly paired</li><li><i class="stk-line stk-edge-dup"></i>Repeated ingredient</li></ul>' +
        '<ul class="stk-legend">' + D.groups.filter(function (g) { return a.groups[g[0]]; }).map(function (g) {
          return '<li><i class="stk-dot" style="background:' + gcol(g[0]) + '"></i>' + esc(g[1]) + '</li>';
        }).join('') + '</ul>' +
        (a.pairs.length ? '<div class="stk-pairs">' + a.pairs.map(function (p) {
          return '<div class="stk-pair"><strong>' + esc(p.a) + ' + ' + esc(p.b) + '</strong><p>' + esc(p.text) + '</p></div>';
        }).join('') + '</div>' : '<p class="muted">No documented relationships between these compounds in our notes. Unconnected does not mean safe to combine; it means nothing is documented.</p>') +
        '</div>';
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
      h += '<p>Vendors in our directory that list the compounds in your stack. Links are affiliate or sponsored links; we may earn a commission at no cost to you. See our <a href="/disclosure/">disclosure</a>.</p>' +
        '<div class="stk-matrix-wrap"><table class="stk-matrix"><thead><tr><th>Compound</th>' +
        vend.map(function (x) {
          var all = x.have.length === sel.length;
          return '<th>' + esc(x.v.name) + '<small class="' + (all ? 'is-all' : '') + '">' + x.have.length + ' of ' + sel.length + '</small></th>';
        }).join('') + '</tr></thead><tbody>' +
        sel.map(function (i) {
          return '<tr><th scope="row">' + esc(i.name) + '</th>' + vend.map(function (x) {
            var u = D.links[i.slug] && D.links[i.slug][x.v.id];
            return u ? '<td class="yes"><a href="' + esc(u) + '" target="_blank" rel="sponsored nofollow noopener noreferrer" aria-label="' + esc(i.name) + ' at ' + esc(x.v.name) + '">&#10003;</a></td>' : '<td class="no" aria-label="Not listed">&ndash;</td>';
          }).join('') + '</tr>';
        }).join('') + '</tbody></table></div>';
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
