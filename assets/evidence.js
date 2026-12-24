(function () {
  var grid = document.getElementById('ev-grid');
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.ev-card'));
  var q = document.getElementById('ev-q'), st = document.getElementById('ev-stage'), fda = document.getElementById('ev-fda'), so = document.getElementById('ev-sort');
  var count = document.getElementById('ev-count'), empty = document.getElementById('ev-empty'), reset = document.getElementById('ev-reset');

  function apply() {
    var term = q.value.trim().toLowerCase(), shown = [];
    cards.forEach(function (c) {
      var ok = (!term || c.dataset.text.indexOf(term) !== -1) && (!st.value || c.dataset.stage === st.value) && (!fda.value || c.dataset.fda === fda.value);
      c.hidden = !ok;
      if (ok) shown.push(c);
    });
    var by = so.value;
    shown.sort(function (a, b) {
      if (by === 'name') return a.dataset.name.localeCompare(b.dataset.name);
      if (by === 'stage-asc') return a.dataset.stage - b.dataset.stage || a.dataset.name.localeCompare(b.dataset.name);
      if (by === 'human-desc') return b.dataset.human - a.dataset.human || a.dataset.name.localeCompare(b.dataset.name);
      return b.dataset.stage - a.dataset.stage || a.dataset.name.localeCompare(b.dataset.name);
    });
    shown.forEach(function (c) { grid.appendChild(c); });
    cards.filter(function (c) { return c.hidden; }).forEach(function (c) { grid.appendChild(c); });
    count.textContent = 'Showing ' + shown.length + ' of ' + cards.length;
    empty.hidden = shown.length !== 0;
  }
  [q, st, fda, so].forEach(function (el) { el.addEventListener('input', apply); el.addEventListener('change', apply); });
  reset.addEventListener('click', function () { q.value = ''; st.value = ''; fda.value = ''; so.value = 'stage-desc'; apply(); });
  apply();

  // open the risks panel when arriving on a #slug link
  function openHash() {
    var id = location.hash.slice(1);
    if (!id) return;
    var c = document.getElementById(id);
    if (c && c.classList.contains('ev-card')) {
      var d = c.querySelector('details'); if (d) d.open = true;
      c.classList.add('ev-hit');
      setTimeout(function () { c.scrollIntoView({ block: 'center' }); }, 50);
    }
  }
  openHash();
  window.addEventListener('hashchange', openHash);
})();
