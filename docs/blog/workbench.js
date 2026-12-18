(function () {
  'use strict';
  var wb = document.getElementById('workbench');
  if (!wb) return;
  var game = wb.getAttribute('data-game');
  if (game !== 'bridge' && game !== 'radius' && game !== 'memory') return;

  var he = /^he/i.test(document.documentElement.getAttribute('lang') || '');
  function t(a, b) { return he ? b : a; }
  var NS = 'http://www.w3.org/2000/svg';
  var motion = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function still() { return !!(motion && motion.matches); }

  function h(tag, props, kids) {
    var e = document.createElement(tag);
    if (props) Object.keys(props).forEach(function (k) {
      var v = props[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'text') e.textContent = v;
      else if (k === 'cls') e.className = v;
      else e.setAttribute(k, v === true ? '' : String(v));
    });
    if (kids) kids.forEach(function (c) {
      if (c === null || c === undefined) return;
      e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    });
    return e;
  }
  function s(tag, attrs, kids) {
    var e = document.createElementNS(NS, tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { e.setAttribute(k, String(attrs[k])); });
    if (kids) kids.forEach(function (c) { e.appendChild(c); });
    return e;
  }
  function svgText(attrs, text) { var e = s('text', attrs); e.textContent = text; return e; }
  function replay(el, cls) {
    if (still()) return;
    el.classList.remove(cls);
    void el.getBoundingClientRect();
    el.classList.add(cls);
  }

  /* Shared plate. The intro above already names the task, so the plate holds only the play. */
  var plate = h('div', { cls: 'wb-plate' });
  var marks = h('div', { cls: 'wb-marks', 'aria-hidden': 'true' }, [h('i'), h('i'), h('i'), h('b')]);
  var stage = h('div', { cls: 'wb-stage' });
  var readout = h('div', { id: 'result', cls: 'wb-readout', role: 'status' });
  var actions = h('div', { id: 'actions', cls: 'wb-actions' });
  plate.appendChild(marks);
  plate.appendChild(stage);
  plate.appendChild(readout);
  plate.appendChild(actions);
  wb.appendChild(plate);
  wb.classList.add('is-live');

  var lastHead = '';
  function result(head, body) {
    readout.replaceChildren(h('strong', { text: head }), h('p', { text: body }));
    if (head !== lastHead) replay(readout, 'fresh');
    lastHead = head;
  }
  function button(label, fn, primary) {
    var b = h('button', { type: 'button', cls: 'wb-btn' + (primary ? ' main' : '') }, [label]);
    b.addEventListener('click', fn);
    actions.appendChild(b);
    return b;
  }

  /* ---------- Bridge: who holds the group together ---------- */
  var NET_ART =
    '<defs>' +
    '<pattern id="wb-dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r=".9" class="dot"/></pattern>' +
    '<pattern id="wb-hl" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><path d="M0 0V7" class="hatch hatch-l"/></pattern>' +
    '<pattern id="wb-hr" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)"><path d="M0 0V7" class="hatch hatch-r"/></pattern>' +
    '</defs>' +
    '<rect x="-10" y="-12" width="480" height="320" fill="url(#wb-dots)"/>' +
    '<path class="wash wash-l" fill="url(#wb-hl)" d="M-2 150C-4 84 66 14 118 18C166 22 190 104 188 150C186 200 166 280 112 278C56 276 0 214 -2 150Z"/>' +
    '<path class="wash wash-r" fill="url(#wb-hr)" d="M462 150C464 84 394 14 342 18C294 22 270 104 272 150C274 200 294 280 348 278C404 276 460 214 462 150Z"/>' +
    '<g class="bridge-glyph">' +
    '<path class="arch" d="M190 214Q230 186 270 214"/>' +
    '<path class="planks" d="M200 206v10M213 200v16M230 197v19M247 200v16M260 206v10"/>' +
    '<path class="deck" d="M184 216H276"/>' +
    '<path class="crack" d="M226 190l7 8-6 6 7 9"/>' +
    '</g>';

  function bridge() {
    var names = he ? ['גל', 'חן', 'יעל', 'דן', 'ים', 'אור', 'טל', 'נועה', 'בן'] : ['Jo', 'Ari', 'May', 'Dan', 'Sam', 'Lee', 'Tess', 'Zoe', 'Ben'];
    var xy = [[34, 148], [113, 56], [113, 240], [153, 148], [230, 148], [307, 148], [347, 56], [347, 240], [426, 148]];
    var links = [[3, 4], [4, 5]];
    [0, 5].forEach(function (start) {
      for (var a = start; a < start + 4; a++) for (var b = a + 1; b < start + 4; b++) links.push([a, b]);
    });
    var away = -1, repaired = false, touched = false, peek = -1;

    stage.classList.add('wb-net');
    var people = h('div', { id: 'people' });
    var svg = s('svg', { viewBox: '-10 -12 480 320', 'class': 'net-art', 'aria-hidden': 'true', focusable: 'false' });
    svg.innerHTML = NET_ART;
    var lines = s('g', { id: 'lines' });
    svg.appendChild(lines);
    people.appendChild(svg);
    var ticks = h('div', { cls: 'wb-ticks', 'aria-hidden': 'true' });
    var legend = h('p', { id: 'legend', cls: 'legend' });
    stage.appendChild(people);
    stage.appendChild(h('div', { cls: 'net-foot' }, [ticks, legend]));

    var buttons = xy.map(function (p, i) {
      var deg = h('span', { cls: 'deg', 'aria-hidden': 'true' });
      var b = h('button', { type: 'button', cls: 'person ' + (i > 4 ? 'r' : i === 4 ? 'mid' : 'l') }, [h('span', { cls: 'nm', text: names[i] }), deg]);
      b.style.left = ((p[0] + 10) / 4.8) + '%';
      b.style.top = ((p[1] + 12) / 3.2) + '%';
      b.addEventListener('click', function () {
        away = away === i ? -1 : i;
        repaired = false;
        touched = true;
        report();
        replay(b, 'pop');
      });
      function on() { peek = i; lit(); }
      function off() { if (peek === i) { peek = -1; lit(); } }
      b.addEventListener('pointerenter', on);
      b.addEventListener('pointerleave', off);
      b.addEventListener('focus', on);
      b.addEventListener('blur', off);
      people.appendChild(b);
      return b;
    });

    var introduce = button(t('Introduce Ari and Tess', 'להכיר בין חן לטל'), function () { repaired = !repaired; report(); }, true);
    var back = button(t('Bring everyone back', 'להחזיר את כולם'), function () {
      var was = away;
      away = -1; repaired = false; report();
      if (was >= 0) buttons[was].focus();
    });

    function edge(a, b, cls, curve) {
      var p = xy[a], q = xy[b], d;
      if (curve) d = 'M' + p[0] + ' ' + p[1] + 'Q230 -6 ' + q[0] + ' ' + q[1];
      else {
        var dx = q[0] - p[0], dy = q[1] - p[1], len = Math.sqrt(dx * dx + dy * dy) || 1;
        var bend = (((a * 7 + b * 13) % 5) - 2) * 3.4;
        var cx = (p[0] + q[0]) / 2 - dy / len * bend, cy = (p[1] + q[1]) / 2 + dx / len * bend;
        d = 'M' + p[0] + ' ' + p[1] + 'Q' + cx.toFixed(1) + ' ' + cy.toFixed(1) + ' ' + q[0] + ' ' + q[1];
      }
      var g = s('g', { 'class': 'edge ' + cls, 'data-a': a, 'data-b': b });
      g.appendChild(s('path', { d: d, 'class': 'ghost' }));
      var ink = s('path', { d: d, 'class': 'ink' });
      if (curve) ink.setAttribute('pathLength', '1');
      g.appendChild(ink);
      return g;
    }

    function lit() {
      Array.prototype.forEach.call(lines.children, function (g) {
        var on = peek >= 0 && (+g.getAttribute('data-a') === peek || +g.getAttribute('data-b') === peek);
        g.classList.toggle('lit', on);
      });
      svg.classList.toggle('peeking', peek >= 0 && peek !== away);
    }

    function report() {
      var pairs = links.filter(function (pr) { return pr.indexOf(away) < 0; });
      var shortcut = away === 1 ? [0, 6] : away === 6 ? [1, 8] : [1, 6];
      if (repaired) pairs.push(shortcut);

      var remain = [], sizes = [];
      names.forEach(function (_, i) { if (i !== away) remain.push(i); });
      while (remain.length) {
        var q = [remain.shift()];
        for (var k = 0; k < q.length; k++) {
          var v = q[k];
          pairs.forEach(function (e) {
            if (e.indexOf(v) < 0) return;
            e.forEach(function (u) { var at = remain.indexOf(u); if (at >= 0) { remain.splice(at, 1); q.push(u); } });
          });
        }
        sizes.push(q.length);
      }
      var lost = 0;
      sizes.forEach(function (a, i) { sizes.slice(i + 1).forEach(function (b) { lost += a * b; }); });

      lines.replaceChildren();
      links.forEach(function (pr) { if (pr.indexOf(away) >= 0) lines.appendChild(edge(pr[0], pr[1], 'cut')); });
      pairs.forEach(function (pr, i) {
        var added = repaired && i === pairs.length - 1;
        var cls = added ? 'new' : pr[0] >= 5 ? 'r' : pr[1] <= 3 ? 'l' : 'm';
        lines.appendChild(edge(pr[0], pr[1], cls, added));
      });
      svg.classList.toggle('split', lost > 0);
      svg.classList.toggle('mended', repaired);

      buttons.forEach(function (b, i) {
        b.setAttribute('aria-pressed', String(away === i));
        var mine = pairs.filter(function (p) { return p.indexOf(i) >= 0; });
        var friends = mine.map(function (p) { return names[p[0] === i ? p[1] : p[0]]; }).join(', ');
        b.setAttribute('aria-label', names[i] + (i === away ? t(' is out. Tap to bring them back', ' בחוץ. לחצו כדי להחזיר') : t(' knows ', ' בקשר עם ') + friends));
        var dots = b.querySelector('.deg');
        dots.replaceChildren();
        if (i !== away) mine.forEach(function () { dots.appendChild(h('i')); });
        b.classList.toggle('cue', !touched && (i === 3 || i === 4));
      });

      var total = away === -1 ? 36 : 28;
      ticks.replaceChildren();
      for (var n = 0; n < total; n++) ticks.appendChild(h('i', { cls: n >= total - lost ? 'off' : null }));
      legend.textContent = away === -1
        ? t('All 36 pairs can reach each other.', 'כל 36 הזוגות יכולים להגיע אחד לשני.')
        : t(names[away] + ' is out. ' + (28 - lost) + ' of 28 pairs can still reach each other.', names[away] + ' בחוץ. ' + (28 - lost) + ' מתוך 28 הזוגות עדיין יכולים להגיע אחד לשני.');

      introduce.hidden = !(lost || repaired);
      introduce.textContent = repaired ? t('Undo the introduction', 'לבטל את ההיכרות') : t('Introduce Ari and Tess', 'להכיר בין חן לטל');
      introduce.setAttribute('aria-pressed', String(repaired));
      back.hidden = away === -1;
      lit();

      if (away === -1) {
        result(t('Make a guess.', 'מה הניחוש שלכם?'), t('Dan knows four people. Sam knows only two. Try both.', 'דן מכיר ארבעה אנשים. ים מכיר רק שניים. נסו את שניהם.'));
        return;
      }
      var two = t('Two groups are left, one of ' + sizes[0] + ' and one of ' + sizes[1] + '. Nobody on one side can reach the other.', 'נשארו שתי קבוצות, אחת של ' + sizes[0] + ' ואחת של ' + sizes[1] + '. אף אחד בצד אחד לא יכול להגיע לצד השני.');
      result(lost ? t(lost + ' pairs cut off', lost + ' זוגות נותקו') : t('Nobody is cut off', 'אף אחד לא מנותק'),
        repaired ? t('Ari and Tess now know each other. That gives the two groups a second route, so no single person can split them.', 'חן וטל מכירים עכשיו. לשתי הקבוצות יש דרך נוספת, ואף אדם אחד כבר לא יכול לפצל אותן.')
          : lost && away === 4 ? t('Sam knows only two people, yet leaves the biggest gap. Every route between the groups ran through Sam. ', 'ים מכיר רק שניים, ובכל זאת בלעדיו נפער החור הגדול ביותר. כל הדרכים בין הקבוצות עברו דרכו. ') + two
            : lost ? two + t(' Now try Sam.', ' עכשיו נסו את ים.')
              : t('The others can still reach each other. Try Sam next.', 'כל השאר עדיין מחוברים. נסו עכשיו את ים.'));
    }
    report();
  }

  /* ---------- Radius: 600 metres apart ---------- */
  function mapArt() {
    var blocks = '';
    [[60, 40], [142, 40]].forEach(function (row, ri) {
      for (var i = 0; i < 7; i++) {
        var x = 4 + i * 64 + (ri ? 16 : 0), w = 44 + ((i * 5 + ri * 3) % 3) * 3, park = ri === 1 && i === 4;
        blocks += '<rect class="block' + (park ? ' park' : '') + '" x="' + x + '" y="' + row[0] + '" width="' + w + '" height="' + row[1] + '" rx="3"' + (park ? '' : ' fill="url(#wb-hatch)"') + '/>';
      }
    });
    var avenue = 'M-10 30C90 50 170 14 260 30S390 46 450 22';
    return '<defs>' +
      '<pattern id="wb-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V5" class="h"/></pattern>' +
      '<pattern id="wb-ht-a" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="3.5" cy="3.5" r="1.5" class="ht-a"/></pattern>' +
      '<pattern id="wb-ht-b" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="3.5" cy="3.5" r="1.5" class="ht-b"/></pattern>' +
      '</defs>' +
      '<rect width="440" height="240" class="ground"/>' +
      '<path class="river" d="M-10 204C70 188 140 220 220 202S370 188 450 206V250H-10Z"/>' +
      '<path class="wave" d="M70 222q7-4 14 0t14 0M196 228q7-4 14 0t14 0M330 220q7-4 14 0t14 0"/>' +
      '<path class="avenue-edge" d="' + avenue + '"/><path class="avenue" d="' + avenue + '"/><path class="avenue-mid" d="' + avenue + '"/>' +
      blocks +
      '<path class="street-edge" d="M-10 120H450"/><path class="street" d="M-10 120H450"/>' +
      '<g class="trees"><circle cx="292" cy="156" r="7"/><circle cx="309" cy="169" r="6"/><circle cx="318" cy="152" r="5.5"/><circle cx="296" cy="173" r="5"/></g>' +
      '<g class="compass"><path d="M414 66l6 16-6-4-6 4z"/><path d="M414 58v-6"/></g>' +
      '<path class="scale" d="M14 228h30M14 224v8M44 224v8"/>';
  }
  var BAKERY_ICON = '<path d="M-9 4c0-7 4-10 9-10s9 3 9 10z"/><path d="M-4-2l2 3M1-4l2 3M5-1l1.5 2.5"/><path d="M-11 6h22"/>';
  var CAMERA_ICON = '<rect x="-10" y="-5" width="20" height="13" rx="2.5"/><circle cx="0" cy="1.5" r="4"/><path d="M-4-5l2-3h4l2 3"/>';

  function radius() {
    var A = t('Bakery', 'מאפייה'), B = t('Studio', 'סטודיו'), unit = t(' m', ' מ׳');
    stage.classList.add('wb-map');
    var frame = h('div', { cls: 'map-frame' });
    var svg = s('svg', { viewBox: '0 0 440 240', 'class': 'map-art', 'aria-hidden': 'true', focusable: 'false' });
    svg.innerHTML = mapArt();

    function reach(id, cx, side) {
      var wash = s('circle', { cx: cx, cy: 120, r: 120, 'class': 'reach-wash reach-wash-' + side });
      var ring = s('circle', { id: id, cx: cx, cy: 120, r: 120, 'class': 'reach reach-' + side, fill: 'url(#wb-ht-' + side + ')' });
      svg.appendChild(wash);
      svg.appendChild(ring);
      return [wash, ring];
    }
    var circA = reach('ca', 130, 'a'), circB = reach('cb', 310, 'b');

    var ruler = s('g', { 'class': 'ruler' });
    ruler.appendChild(s('path', { d: 'M130 120H310', 'class': 'rule-line' }));
    var tk = '';
    for (var k = 1; k < 6; k++) tk += 'M' + (130 + k * 30) + ' 115v10';
    ruler.appendChild(s('path', { d: tk, 'class': 'rule-ticks' }));
    ruler.appendChild(s('rect', { x: 186, y: 106, width: 68, height: 28, rx: 14, 'class': 'pill' }));
    ruler.appendChild(svgText({ x: 220, y: 125, 'class': 'pill-t' }, '600' + unit));
    svg.appendChild(ruler);

    var seesA = s('circle', { cx: 310, cy: 120, r: 24, 'class': 'sees sees-a' });
    var seesB = s('circle', { cx: 130, cy: 120, r: 24, 'class': 'sees sees-b' });
    svg.appendChild(seesA);
    svg.appendChild(seesB);

    function pin(cx, side, icon, label) {
      var g = s('g', { 'class': 'pin pin-' + side, transform: 'translate(' + cx + ' 120)' });
      g.appendChild(s('circle', { r: 17, 'class': 'badge' }));
      var ic = s('g', { 'class': 'icon' });
      ic.innerHTML = icon;
      g.appendChild(ic);
      svg.appendChild(g);
      svg.appendChild(svgText({ x: cx, y: 94, 'class': 'lbl lbl-' + side }, label));
    }
    pin(130, 'a', BAKERY_ICON, A);
    pin(310, 'b', CAMERA_ICON, B);
    svg.appendChild(svgText({ x: 50, y: 232, 'class': 'scale-t' }, '100' + unit));
    frame.appendChild(svg);

    var ranges = h('div', { cls: 'ranges' });
    var inputs = [], outs = [], notes = [];
    [A, B].forEach(function (name, i) {
      var id = i ? 'rb' : 'ra';
      var out = h('output', { id: 'v' + i, 'for': id });
      var note = h('span', { cls: 'rg-note', id: 'n' + i });
      var input = h('input', {
        type: 'range', min: 100, max: 700, step: 50, value: 400, id: id,
        'aria-label': i ? t('Studio search distance', 'טווח החיפוש של הסטודיו') : t('Bakery search distance', 'טווח החיפוש של המאפייה'),
        'aria-describedby': 'n' + i
      });
      var track = h('span', { cls: 'rg-track' }, [input, h('i', { cls: 'rg-mark', 'aria-hidden': 'true', text: '600' })]);
      ranges.appendChild(h('label', { cls: 'rg rg-' + (i ? 'b' : 'a') }, [h('span', { cls: 'rg-name', text: name }), out, track, note]));
      inputs.push(input); outs.push(out); notes.push(note);
      input.addEventListener('input', report);
    });
    stage.appendChild(frame);
    stage.appendChild(ranges);

    var a = inputs[0], b = inputs[1];
    var widen = button(t('Widen the bakery search', 'להרחיב את החיפוש של המאפייה'), function () {
      if (+a.value < 600) a.value = 600; else b.value = 600;
      report();
      if (widen.hidden) reset.focus();
    }, true);
    var reset = button(t('Reset', 'מהתחלה'), function () { a.value = b.value = 400; report(); });

    function report() {
      var x = +a.value, y = +b.value, ok = Math.min(x, y) >= 600;
      [x, y].forEach(function (v, i) {
        (i ? circB : circA).forEach(function (c) { c.setAttribute('r', v * 0.3); c.style.r = (v * 0.3) + 'px'; });
        outs[i].textContent = v + unit;
        inputs[i].setAttribute('aria-valuetext', v + unit);
        inputs[i].style.setProperty('--p', ((v - 100) / 6) + '%');
        notes[i].textContent = v >= 600
          ? (i ? t('Reaches the bakery', 'מגיע למאפייה') : t('Reaches the studio', 'מגיעה לסטודיו'))
          : t((600 - v) + ' m short', 'חסרים ' + (600 - v) + ' מ׳');
        notes[i].classList.toggle('ok', v >= 600);
      });
      seesA.classList.toggle('on', x >= 600);
      seesB.classList.toggle('on', y >= 600);
      svg.classList.toggle('matched', ok);
      svg.classList.toggle('touching', !ok && x + y >= 600);

      result(ok ? t('Now they can see each other.', 'עכשיו הם רואים אחד את השני.') : x + y >= 600 ? t('The circles touch. Still no match.', 'המעגלים נוגעים. עדיין אין התאמה.') : t('Too far apart.', 'רחוקים מדי.'),
        ok ? t('Each one is inside the other’s circle. Drop either slider below 600 and the match is gone.', 'כל אחד נמצא בתוך המעגל של השני. הורידו צד אחד מתחת ל־600 וההתאמה תיעלם.')
          : Math.max(x, y) >= 600 ? t('The ' + (x < 600 ? 'bakery' : 'studio') + ' still has to search wider. One side can’t decide for both.', (x < 600 ? 'המאפייה עדיין צריכה' : 'הסטודיו עדיין צריך') + ' לחפש רחוק יותר. צד אחד לא יכול להחליט בשביל שניהם.')
            : t('Try widening just one search. Would you want someone else to choose how far you travel?', 'נסו להרחיב רק מעגל אחד. הייתם רוצים שמישהו אחר יחליט כמה רחוק תיסעו?'));
      widen.hidden = ok;
      widen.textContent = Math.max(x, y) < 600 ? t('Widen the bakery search', 'להרחיב את החיפוש של המאפייה') : t('Widen the other search', 'להרחיב גם בצד השני');
    }
    report();
  }

  /* ---------- Memory: did the agent forget ---------- */
  var CAKE_ICON = '<path d="M8 27h32v13H8z"/><path d="M8 33c4 3 8-3 12 0s8 3 12 0 6-2 8 0"/><path d="M11 27c0-7 6-11 13-11s13 4 13 11"/><path d="M24 16v-6"/><path d="M24 10c-2.4-2-1.6-5.2 0-6.6 1.6 1.4 2.4 4.6 0 6.6z"/><circle cx="31" cy="19.5" r="3.6" class="lemon"/><path d="M31 16v7M27.6 19.5h6.8" class="lemon-seg"/>';

  function memory() {
    var full = false;
    stage.classList.add('wb-desk');
    var slip = h('div', { cls: 'paper' });
    var answers = h('div', { cls: 'opts', id: 'answers', role: 'group', 'aria-labelledby': 'slip-q' });
    stage.appendChild(slip);
    stage.appendChild(answers);
    var toggle = button('', function () {
      full = !full;
      render();
      replay(slip, 'turn');
      var first = answers.querySelector('button');
      if (first) first.focus();
    }, true);

    function render() {
      var icon = s('svg', { viewBox: '0 0 48 48', 'class': 'slip-icon', 'aria-hidden': 'true', focusable: 'false' });
      icon.innerHTML = CAKE_ICON;
      var kids = [
        h('div', { cls: 'slip-head' }, [h('span', { cls: 'label', text: full ? t('Original messages', 'ההודעות המקוריות') : t('Shift summary', 'סיכום משמרת') }), icon]),
        h('strong', { cls: 'slip-title', text: t('Order 27 · Thursday', 'הזמנה 27 · יום חמישי') }),
        h('div', { cls: 'slip-rule', 'aria-hidden': 'true' })
      ];
      if (full) {
        var c = t('Customer', 'הלקוחה'), u = t('Us', 'אנחנו');
        var lines = [
          [c, [t('Can I collect the lemon cake at 4pm?', 'אפשר לקחת את עוגת הלימון בארבע?')]],
          [u, [t('Yes. Use the green gate.', 'כן, דרך השער הירוק.')]],
          [c, [t('Actually, could it be ', 'בעצם '), h('mark', { text: t('4:20pm', '16:20') }), t('?', '. מסתדר?')]],
          [u, [t('Sure. See you then.', 'קבענו.')]]
        ];
        kids.push(h('ol', { cls: 'chat' }, lines.map(function (l, i) {
          return h('li', { cls: i % 2 ? 'us' : 'them' }, [h('span', { cls: 'speaker', text: l[0] }), h('span', { cls: 'say' }, l[1])]);
        })));
      } else {
        var items = [
          [t('Lemon cake', 'עוגת לימון'), '1'],
          [t('Pickup', 'איסוף'), t('Thursday afternoon', 'חמישי אחר הצהריים')],
          [t('Gate', 'שער'), t('Green', 'הירוק')],
          [t('New pickup time', 'שעת איסוף חדשה'), t('Confirmed', 'אושרה')]
        ];
        kids.push(h('dl', { cls: 'items' }, items.map(function (it, i) {
          return h('div', { cls: i === 3 ? 'gap' : null }, [h('dt', { text: it[0] }), h('dd', { text: it[1] })]);
        })));
        kids.push(h('span', { cls: 'stamp', 'aria-hidden': 'true', text: t('Confirmed', 'אושר') }));
      }
      kids.push(h('p', { cls: 'slip-q', id: 'slip-q', text: t('What time did we agree on?', 'על איזו שעה סיכמנו?') }));
      slip.replaceChildren.apply(slip, kids);
      slip.classList.toggle('is-full', full);
      slip.classList.remove('solved');

      answers.replaceChildren();
      ['16:00', '16:20', t('I can’t tell from this', 'אין מספיק מידע')].forEach(function (label, i) {
        var mark = h('span', { cls: 'verdict', 'aria-hidden': 'true' });
        var b = h('button', { type: 'button', 'aria-pressed': 'false' }, [h('span', { text: label }), mark]);
        b.addEventListener('click', function () { choose(i); });
        answers.appendChild(b);
      });
      result(full ? t('One line changed the answer.', 'שורה אחת שינתה את התשובה.') : t('Choose an answer.', 'בחרו תשובה.'),
        full ? t('Try again with the actual messages.', 'נסו שוב עם ההודעות המקוריות.') : t('Use only what’s written on the slip.', 'הסתמכו רק על מה שכתוב בפתק.'));
      toggle.hidden = true;
    }

    function choose(i) {
      var correct = i === (full ? 1 : 2);
      Array.prototype.forEach.call(answers.children, function (b, j) {
        b.setAttribute('aria-pressed', String(i === j));
        if (i === j) b.setAttribute('data-verdict', correct ? 'right' : 'wrong');
        else b.removeAttribute('data-verdict');
        b.querySelector('.verdict').textContent = i === j ? (correct ? '✓' : '×') : '';
      });
      slip.classList.toggle('solved', correct);
      result(full ? (correct ? t('Exactly. The time changed.', 'בדיוק. השעה השתנתה.') : t('Read the last two messages.', 'קראו את שתי ההודעות האחרונות.'))
        : (correct ? t('Right. The time is missing.', 'נכון. השעה חסרה.') : t('How could you know?', 'איך אפשר לדעת?')),
        full ? t('The customer moved pickup to 16:20. The summary kept the word “confirmed” and lost the one thing the next shift needed.', 'הלקוחה דחתה את האיסוף ל־16:20. בסיכום נשארה המילה ״אושרה״ ונעלם בדיוק הפרט שהמשמרת הבאה צריכה.')
          : t('You could guess a time, but you couldn’t look it up. Before blaming anyone’s memory, ask for the original messages.', 'אפשר לנחש שעה, אבל אי אפשר למצוא אותה בפתק. לפני שמאשימים את הזיכרון, בקשו את ההודעות המקוריות.'));
      toggle.textContent = full ? t('Read the summary again', 'לחזור לסיכום') : t('Show the messages', 'להציץ בהודעות');
      toggle.hidden = false;
    }
    render();
  }

  if (game === 'bridge') bridge();
  else if (game === 'radius') radius();
  else memory();
})();
