(function () {
  var state = { lang: 'en', drawing: false, points: [], templates: [], last: null, tmpl: [] };
  var AR = { 'circle': 'دايرة', 'line': 'خط', 'caret': 'قوس', 'zigzag': 'زجزاج',
             'arrow right': 'سهم يمين', 'arrow left': 'سهم شمال', 'check': 'صح',
             'cross': 'غلط', 'rectangle': 'مستطيل', 'triangle': 'مثلث', 'v': 'في', 's curve': 'حرف S' };
  var T = {
    'right first': 'صح من أول مرة', 'accuracy': 'الدقة', 'mean ms': 'مللي ثانية للرسمة',
    'points': 'نقطة'
  };
  function gname(n) { return state.lang === 'ar' ? (AR[n] || n) : n; }
  function tlabel(k) { return state.lang === 'ar' ? (T[k] || k) : k; }
  var canvas = document.getElementById('ink');
  var ctx = canvas.getContext('2d');
  var pad = document.getElementById('pad');
  var hint = document.getElementById('hint');

  function i18n() {
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
    var attr = state.lang === 'ar' ? 'data-ar' : 'data-en';
    [].forEach.call(document.querySelectorAll('[data-en]'), function (el) { el.textContent = el.getAttribute(attr); });
    document.querySelectorAll('.lang button').forEach(function (b) { b.classList.toggle('on', b.dataset.lang === state.lang); });
    if (state.last) render(state.last);
    if (state.tmpl.length) buildGallery();
    if (state.bench) renderBench();
    var meta = document.getElementById('meta');
    if (meta && state.points.length) meta.textContent = state.points.length + ' ' + tlabel('points');
  }

  function pos(e) {
    var r = canvas.getBoundingClientRect();
    var x = (e.clientX - r.left) * canvas.width / r.width;
    var y = (e.clientY - r.top) * canvas.height / r.height;
    return [Math.round(x), Math.round(y)];
  }

  function redraw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (!state.points.length) return;
    ctx.strokeStyle = '#ff7a59';
    ctx.lineWidth = 5;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(state.points[0][0], state.points[0][1]);
    for (var i = 1; i < state.points.length; i++) ctx.lineTo(state.points[i][0], state.points[i][1]);
    ctx.stroke();
  }

  function recognize() {
    if (state.points.length < 3) return;
    fetch('/api/recognize', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ points: state.points })
    }).then(function (r) { return r.json(); }).then(function (res) {
      state.last = res.results;
      render(res.results);
      document.getElementById('meta').textContent = state.points.length + ' ' + tlabel('points');
    });
  }

  function render(list) {
    var box = document.getElementById('list');
    box.innerHTML = '';
    list.forEach(function (hit, i) {
      var row = document.createElement('div');
      row.className = 'hit' + (i === 0 ? ' top' : '');
      var name = document.createElement('span');
      name.className = 'name';
      name.textContent = gname(hit.name);
      var score = document.createElement('span');
      score.className = 'score';
      score.textContent = hit.score.toFixed(2);
      var bar = document.createElement('span');
      bar.className = 'bar';
      var fill = document.createElement('i');
      fill.style.width = Math.round(hit.score * 100) + '%';
      bar.appendChild(fill);
      row.appendChild(name);
      row.appendChild(score);
      row.appendChild(bar);
      box.appendChild(row);
    });
  }

  function pathFor(points, w, h) {
    var xs = points.map(function (p) { return p[0]; });
    var ys = points.map(function (p) { return p[1]; });
    var minx = Math.min.apply(null, xs), maxx = Math.max.apply(null, xs);
    var miny = Math.min.apply(null, ys), maxy = Math.max.apply(null, ys);
    var sx = (w - 8) / Math.max(1, maxx - minx), sy = (h - 8) / Math.max(1, maxy - miny);
    var s = Math.min(sx, sy);
    return points.map(function (p, i) {
      return (i ? 'L' : 'M') + (4 + (p[0] - minx) * s).toFixed(1) + ' ' + (4 + (p[1] - miny) * s).toFixed(1);
    }).join(' ');
  }

  function buildGallery() {
    (function () {
      var box = document.getElementById('gallery');
      box.innerHTML = '';
      state.tmpl.forEach(function (t) {
        var tile = document.createElement('div');
        tile.className = 'tile';
        tile.innerHTML = '<svg viewBox="0 0 44 44"><path d="' + pathFor(t.points, 44, 44) + '"/></svg>';
        var label = document.createElement('span');
        label.textContent = gname(t.name);
        tile.appendChild(label);
        tile.addEventListener('click', function () {
          state.points = t.points.map(function (p) { return [Math.round(p[0]), Math.round(p[1])]; });
          redraw();
          hint.classList.add('off');
          recognize();
        });
        box.appendChild(tile);
      });
    })();
  }

  function gallery() {
    fetch('/api/templates').then(function (r) { return r.json(); }).then(function (res) {
      state.tmpl = res.templates || [];
      buildGallery();
    });
  }

  function bench() {
    fetch('/api/results').then(function (r) { return r.json(); }).then(function (res) {
      state.bench = (res && res.conditions) || {};
      renderBench();
    });
  }

  function renderBench() {
    var c = state.bench || {};
    function rows(o) {
      return [['right first', o.correct + ' / ' + o.trials], ['accuracy', (o.accuracy * 100).toFixed(1) + '%'],
              ['mean ms', o.mean_ms]].map(function (p) {
        return '<dt>' + tlabel(p[0]) + '</dt><dd>' + p[1] + '</dd>';
      }).join('');
    }
    if (c['steady hand']) document.getElementById('b1').innerHTML = rows(c['steady hand']);
    if (c['wild stroke']) document.getElementById('b2').innerHTML = rows(c['wild stroke']);
  }

  canvas.addEventListener('pointerdown', function (e) {
    state.drawing = true;
    state.points = [pos(e)];
    hint.classList.add('off');
    canvas.setPointerCapture(e.pointerId);
    redraw();
  });
  canvas.addEventListener('pointermove', function (e) {
    if (!state.drawing) return;
    var p = pos(e);
    var last = state.points[state.points.length - 1];
    if (Math.hypot(p[0] - last[0], p[1] - last[1]) < 1) return;
    state.points.push(p);
    redraw();
  });
  window.addEventListener('pointerup', function () {
    if (!state.drawing) return;
    state.drawing = false;
    recognize();
  });
  document.getElementById('clear').addEventListener('click', function () {
    state.points = [];
    redraw();
    document.getElementById('list').innerHTML = '<p class="empty">' +
      (state.lang === 'ar' ? 'لسه مرسمتش.' : 'Nothing drawn yet.') + '</p>';
    document.getElementById('meta').textContent = '';
    hint.classList.remove('off');
  });
  document.querySelectorAll('.lang button').forEach(function (b) {
    b.addEventListener('click', function () { state.lang = b.dataset.lang; i18n(); });
  });

  i18n();
  gallery();
  bench();
})();
