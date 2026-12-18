(function () {
  'use strict';
  var wb = document.getElementById('workbench');
  if (!wb || wb.getAttribute('data-game') !== 'invent') return;

  var he = /^he/i.test(document.documentElement.getAttribute('lang') || '');
  function t(a, b) { return he ? b : a; }
  var NS = 'http://www.w3.org/2000/svg';
  var motion = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function still() { return !!(motion && motion.matches); }
  var own = Object.prototype.hasOwnProperty;

  var ART = {
    moon: [['path', { d: 'M40 14a19 19 0 1 0 12 31a15 15 0 1 1-12-31z' }], ['path', { d: 'M15 10v11M9.5 15.5h11' }]],
    bowl: [['path', { d: 'M10 34h44a22 22 0 0 1-44 0z' }], ['path', { d: 'M24 26c-3-4 3-6 0-11M32 26c-3-4 3-6 0-11M40 26c-3-4 3-6 0-11' }]],
    wrench: [['path', { d: 'M45 11a11 11 0 0 0-13 14L13 44a4.5 4.5 0 0 0 7 7l19-19a11 11 0 0 0 14-13l-7 7-6-1-1-6z' }]],
    house: [['path', { d: 'M10 30 32 12l22 18M15 26v26h34V26' }], ['path', { d: 'M32 32c-4 5-5.5 7.5-5.5 10a5.5 5.5 0 0 0 11 0c0-2.5-1.5-5-5.5-10z' }]],
    dog: [['circle', { cx: 32, cy: 37, r: 14 }], ['path', { d: 'M20 31 15 15l12 9M44 31l5-16-12 9' }], ['circle', { cx: 27, cy: 35, r: 1.8, fill: 'currentColor', stroke: 'none' }], ['circle', { cx: 37, cy: 35, r: 1.8, fill: 'currentColor', stroke: 'none' }], ['path', { d: 'M29 43q3 3 6 0' }]],
    book: [['path', { d: 'M8 16h18a6 6 0 0 1 6 6v30a5 5 0 0 0-5-5H8zM56 16H38a6 6 0 0 0-6 6v30a5 5 0 0 1 5-5h19z' }], ['circle', { cx: 50, cy: 9, r: 4 }]],
    oven: [['rect', { x: 11, y: 12, width: 42, height: 42, rx: 5 }], ['rect', { x: 18, y: 28, width: 28, height: 18, rx: 3 }], ['circle', { cx: 20, cy: 20, r: 2.2 }], ['circle', { cx: 28, cy: 20, r: 2.2 }], ['path', { d: 'M38 20h8' }]],
    pot: [['path', { d: 'M14 30h36v12a10 10 0 0 1-10 10H24a10 10 0 0 1-10-10z' }], ['path', { d: 'M11 30h42M26 24h12M32 19v5M14 35H8M50 35h6' }]],
    flowers: [['circle', { cx: 23, cy: 19, r: 7 }], ['circle', { cx: 41, cy: 18, r: 7 }], ['circle', { cx: 32, cy: 30, r: 6 }], ['path', { d: 'M23 26l7 20M41 25l-7 21M32 36v10M24 52l8-6 8 6' }]],
    chair: [['path', { d: 'M17 32V22a6 6 0 0 1 6-6h18a6 6 0 0 1 6 6v10M11 32h42v12H11zM16 44v7M48 44v7' }], ['circle', { cx: 52, cy: 9, r: 4 }]],
    talk: [['path', { d: 'M10 12h26a4 4 0 0 1 4 4v12a4 4 0 0 1-4 4H22l-8 6v-6h-4a4 4 0 0 1-4-4V16a4 4 0 0 1 4-4z' }], ['path', { d: 'M46 28h8a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4h-3v6l-8-6H32a4 4 0 0 1-4-4v-4' }]],
    cup: [['path', { d: 'M13 28h30v8a15 15 0 0 1-30 0z' }], ['path', { d: 'M43 31h4a5.5 5.5 0 0 1 0 11h-5M9 55h38M23 21c-3-3 3-5 0-9M33 21c-3-3 3-5 0-9' }]]
  };

  var P = {
    nurses: { h: 228, art: 'moon', who: ['Night-shift nurses', 'צוותי סיעוד במשמרת לילה'], pain: ['Nothing hot to eat after midnight', 'אין מה לאכול חם אחרי חצות'] },
    kitchens: { h: 14, art: 'bowl', who: ['Late kitchens', 'מטבחים שעובדים עד מאוחר'], pain: ['Good food thrown out at closing time', 'אוכל טוב נזרק לפח בסגירה'] },
    trades: { h: 30, art: 'wrench', who: ['Retired tradespeople', 'בעלי מקצוע בפנסיה'], pain: ['Forty years of skill and nobody asking', 'ארבעים שנות ניסיון ואף אחד לא שואל'] },
    owners: { h: 196, art: 'house', who: ['First-time homeowners', 'בעלי דירה בפעם הראשונה'], pain: ['A dripping tap and no idea where to start', 'ברז מטפטף ואין מושג מאיפה מתחילים'] },
    dogs: { h: 42, art: 'dog', who: ['Dog owners on long office days', 'בעלי כלבים עם ימי משרד ארוכים'], pain: ['A lonely dog at home until six', 'כלב בודד בבית עד שש'] },
    students: { h: 262, art: 'book', who: ['Students', 'סטודנטים'], pain: ['Need cash in hours that fit around lectures', 'צריכים כסף בשעות שמסתדרות עם ההרצאות'] },
    bakeries: { h: 24, art: 'oven', who: ['Small bakeries', 'מאפיות קטנות'], pain: ['Ovens sit cold from two until close', 'התנורים עומדים קרים משתיים ועד הסגירה'] },
    cooks: { h: 96, art: 'pot', who: ['Home cooks', 'מבשלים ביתיים'], pain: ['Want to sell food but cannot afford a licensed kitchen', 'רוצים למכור אוכל ואין להם כסף למטבח מורשה'] },
    couples: { h: 334, art: 'flowers', who: ['Couples after a wedding', 'זוגות אחרי החתונה'], pain: ['A room full of flowers that lasts one day', 'אולם מלא פרחים שמחזיקים יום אחד'] },
    homes: { h: 150, art: 'chair', who: ['Care homes', 'בתי אבות'], pain: ['Long quiet afternoons that drag', 'אחרי צהריים ארוכים ושקטים שלא נגמרים'] },
    learners: { h: 176, art: 'talk', who: ['Language learners', 'לומדי שפות'], pain: ['Plenty of apps and nobody real to talk to', 'המון אפליקציות ואף אחד אמיתי לדבר איתו'] },
    alone: { h: 288, art: 'cup', who: ['Older people living alone', 'מבוגרים שגרים לבד'], pain: ['Days can pass without a proper chat', 'עוברים ימים בלי שיחה של ממש'] }
  };

  var COMBOS = [
    ['nurses', 'kitchens', 'Rosa runs a bistro that closes at eleven. She boxes twelve unsold dinners, and nurses on Ward 6 prepay $8 each in their group chat for a 1am drop. Twelve boxes go out and $96 comes in for food that was headed for the bin.',
      'רונית מנהלת ביסטרו שנסגר באחת עשרה. היא אורזת שתים עשרה ארוחות שלא נמכרו, והאחיות במחלקה 6 משלמות מראש ₪30 למנה בקבוצה שלהן, למשלוח באחת בלילה. שתים עשרה קופסאות יוצאות, ונכנסים ₪360 על אוכל שהיה הולך לפח.'],
    ['nurses', 'bakeries', 'Tomas bakes twenty savoury pies at four, when his ovens would sit cold. A ward manager orders them for the 7pm handover at $6 each, and Tomas earns $120 from an empty afternoon.',
      'תומר אופה עשרים בורקסים בארבע, כשהתנורים שלו היו עומדים קרים. מנהלת מחלקה מזמינה אותם לחפיפה של שבע בערב ב־₪22 ליחידה, ותומר מרוויח ₪440 מאחר צהריים ריק.'],
    ['kitchens', 'students', 'Two restaurants pay Lea, a student, $15 an hour to pack unsold food at ten and carry it to her dorm, where meals sell for $4. If the first Friday clears thirty meals, she adds a third restaurant.',
      'שתי מסעדות משלמות לליה, סטודנטית, ₪50 לשעה כדי לארוז בעשר את האוכל שלא נמכר ולהביא אותו למעונות, שם מנה נמכרת ב־₪15. אם ביום שישי הראשון נמכרות שלושים מנות, היא מצרפת מסעדה שלישית.'],
    ['trades', 'owners', 'Frank, a retired plumber, offers fifteen minute video calls for small home problems. He posts in a new estate group chat at $20 a call. Eight calls in the first week means strangers trust him with their sinks.',
      'אבי, אינסטלטור בפנסיה, מציע שיחות וידאו של רבע שעה לתקלות קטנות בבית. הוא מפרסם בקבוצה של שכונה חדשה, ₪70 לשיחה. שמונה שיחות בשבוע הראשון אומרות שזרים סומכים עליו עם הכיורים שלהם.'],
    ['trades', 'students', 'Ana, a retired carpenter, runs a Saturday morning crew of three students fixing fences and shelves. Neighbours pay $45 a job, the students earn $15 an hour, and she books six jobs before the first Saturday.',
      'חנה, נגרית בפנסיה, מובילה בשישי בבוקר צוות של שלושה סטודנטים שמתקנים גדרות ומדפים. השכנים משלמים ₪160 לעבודה, הסטודנטים מרוויחים ₪50 לשעה, והיא סוגרת שש עבודות עוד לפני השישי הראשון.'],
    ['owners', 'alone', 'Joan has looked after the same house for forty years. New neighbours pay $15 for an hour on her porch while she shows them the stopcock, the fuse box and the boiler. Five people book in the first month.',
      'יהודית מטפלת באותו בית כבר ארבעים שנה. שכנים חדשים משלמים ₪50 על שעה במרפסת שלה, והיא מראה להם את הברז הראשי, את לוח החשמל ואת הדוד. חמישה נרשמים בחודש הראשון.'],
    ['dogs', 'students', 'Sam has free afternoons and walks three dogs from one office block at lunch. Each owner pays $14 a walk, booked a week ahead. One full week pays more than a shift at the campus cafe.',
      'לשי יש אחרי צהריים פנויים, והוא מוציא בצהריים שלושה כלבים מאותו בניין משרדים. כל בעלים משלמים ₪50 לטיול, בהזמנה שבוע מראש. שבוע מלא משלם יותר ממשמרת בקפטריה של הקמפוס.'],
    ['dogs', 'homes', 'Maple House lets two calm, vetted dogs spend Tuesdays and Thursdays in the lounge. Owners pay $25 a day, less than daycare, and residents get company. Four owners book within a fortnight.',
      'בית האלון מארח בימי שלישי וחמישי שני כלבים רגועים שעברו בדיקה. הבעלים משלמים ₪90 ליום, פחות מגן כלבים, והדיירים מקבלים חברה. ארבעה בעלי כלבים נרשמים תוך שבועיים.'],
    ['bakeries', 'cooks', 'Priya rents Hollow Bakery ovens from two to six on Wednesdays for $40. Three home cooks share the slot to bake for a weekend market. The bakery earns from cold ovens and the cooks sell from a licensed kitchen.',
      'מיכל שוכרת את התנורים של מאפיית השקד בימי רביעי משתיים עד שש תמורת ₪150. שלושה מבשלים ביתיים חולקים את המשמרת ואופים לשוק של סוף השבוע. המאפייה מרוויחה מתנורים קרים, והמבשלים מוכרים ממטבח מורשה.'],
    ['bakeries', 'homes', 'A care home books Hollow Bakery for an empty afternoon so eight residents can bake bread. The home pays $120 for two hours and carries the loaves back for tea. One booking a month covers the afternoon gas.',
      'בית אבות מזמין את מאפיית השקד לאחר צהריים ריק, ושמונה דיירים אופים לחם. הבית משלם ₪420 על שעתיים ולוקח את הכיכרות לתה של אחר הצהריים. הזמנה אחת בחודש מכסה את הגז של השעות האלה.'],
    ['cooks', 'homes', 'Lina rents the Maple House kitchen from two to five on Fridays for $35 to cook for her Saturday stall. Residents drop in to chop and taste. Four of them come the first week and Lina sells out by noon.',
      'לינה שוכרת את המטבח של בית האלון בימי חמישי משתיים עד חמש תמורת ₪120, ומבשלת לדוכן שלה בשוק של שישי. הדיירים קופצים לקצוץ ולטעום. ארבעה מגיעים בשבוע הראשון, ולינה מוכרת הכול עד הצהריים.'],
    ['couples', 'homes', 'Kemi, a wedding planner, adds a $90 second bloom option. The day after, she carries the flowers to Maple House, where residents arrange them into small vases. Three of her next ten couples tick the box.',
      'קרן, מפיקת חתונות, מוסיפה אפשרות של ״פריחה שנייה״ ב־₪320. למחרת היא מביאה את הפרחים לבית האלון, והדיירים מסדרים אותם באגרטלים קטנים. שלושה מעשרת הזוגות הבאים שלה מסמנים את האפשרות.'],
    ['couples', 'alone', 'A florist collects wedding flowers on Sunday and remakes them into thirty small posies. The couple pays $60 for them to go to older neighbours on the local befriending list, each delivered by a volunteer who stays for tea.',
      'מעצבת פרחים אוספת ביום ראשון את פרחי החתונה והופכת אותם לשלושים זרים קטנים. הזוג משלם ₪220 כדי שיגיעו לשכנים מבוגרים מרשימת הביקורים של השכונה. מתנדב מביא כל זר ונשאר לכוס תה.'],
    ['learners', 'homes', 'Maple House opens Wednesday afternoons to Spanish learners. Each learner pays $12 for an hour of chat with residents who grew up speaking Spanish, and the home puts the money toward outings.',
      'בית האלון פותח את אחר הצהריים של יום רביעי ללומדי ספרדית. כל לומד משלם ₪40 על שעת שיחה עם דיירים שגדלו על ספרדית, והבית משתמש בכסף לטיולים.'],
    ['learners', 'alone', 'Ines is 81, speaks Portuguese and lives alone. Learners pay $40 for four half hour calls with her, and she keeps $30. A language school shares it once and five learners sign up.',
      'אינס בת 81, מדברת פורטוגזית וגרה לבד. לומדים משלמים ₪140 על ארבע שיחות של חצי שעה איתה, ו־₪100 נשארים אצלה. בית ספר לשפות משתף את זה פעם אחת, וחמישה לומדים נרשמים.']
  ];

  var QUESTIONS = he ? [
    function (a, b) { return 'מה יש ל' + a + ' בעודף, שחסר כל הזמן ל' + b + '?'; },
    function (a, b) { return 'מה יש ל' + b + ' בעודף, שחסר כל הזמן ל' + a + '?'; },
    function () { return 'באיזו שעה ביום שני הצרכים מופיעים יחד?'; },
    function () { return 'מי ישמח לשלם ראשון, ועל מה בדיוק?'; },
    function () { return 'מה הגרסה הכי קטנה שאפשר לנסות בשבוע הבא?'; },
    function () { return 'מה יגרום לאחד הצדדים לסרב?'; }
  ] : [
    function (a, b) { return 'What do ' + a + ' have spare that ' + b + ' keep running out of?'; },
    function (a, b) { return 'What do ' + b + ' have spare that ' + a + ' keep running out of?'; },
    function () { return 'When in the day do both needs show up at once?'; },
    function () { return 'Who would happily pay first, and for what exactly?'; },
    function () { return 'What is the smallest version you could try next week?'; },
    function () { return 'What would make either side say no?'; }
  ];

  var SWAP_ICON = '<path d="M4 8h12l-3-3M16 12H4l3 3"/>';

  function h(tag, props, kids) {
    var e = document.createElement(tag);
    if (props) Object.keys(props).forEach(function (k) {
      var v = props[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'text') e.textContent = v;
      else if (k === 'cls') e.className = v;
      else e.setAttribute(k, v === true ? '' : String(v));
    });
    if (kids) kids.forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  function who(k) { return P[k].who[he ? 1 : 0]; }
  function pain(k) { return P[k].pain[he ? 1 : 0]; }
  function lower(s) { return he ? s : s.charAt(0).toLowerCase() + s.slice(1); }
  function pick(list) { return list[Math.floor(Math.random() * list.length)]; }

  function findCombo(a, b) {
    for (var i = 0; i < COMBOS.length; i++) {
      var c = COMBOS[i];
      if ((c[0] === a && c[1] === b) || (c[0] === b && c[1] === a)) return c;
    }
    return null;
  }
  function partners(k) {
    var out = [];
    COMBOS.forEach(function (c) { if (c[0] === k) out.push(c[1]); else if (c[1] === k) out.push(c[0]); });
    return out;
  }

  /* Each icon is printed twice, a coloured pass slightly off register and the ink pass on top. */
  function drawArt(name) {
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 64 64');
    svg.setAttribute('focusable', 'false');
    svg.setAttribute('aria-hidden', 'true');
    ['ghost', 'ink'].forEach(function (pass) {
      var g = document.createElementNS(NS, 'g');
      g.setAttribute('class', pass);
      ART[name].forEach(function (spec) {
        var el = document.createElementNS(NS, spec[0]);
        Object.keys(spec[1]).forEach(function (k) { el.setAttribute(k, String(spec[1][k])); });
        g.appendChild(el);
      });
      svg.appendChild(g);
    });
    return svg;
  }

  /* Build the bench */
  var plate = h('div', { cls: 'wb-plate' });
  plate.appendChild(h('div', { cls: 'wb-marks', 'aria-hidden': 'true' }, [h('i'), h('i'), h('i'), h('b')]));
  var pair = h('div', { cls: 'pair', 'aria-live': 'polite' });
  var cards = [0, 1].map(function (side) {
    var icon = document.createElementNS(NS, 'svg');
    icon.setAttribute('viewBox', '0 0 20 20');
    icon.setAttribute('aria-hidden', 'true');
    icon.setAttribute('focusable', 'false');
    icon.innerHTML = SWAP_ICON;
    var swapBtn = h('button', { type: 'button', cls: 'swap', 'data-swap': side }, [icon, h('span', { text: t('Swap card', 'להחליף כרטיס') })]);
    var card = h('div', { cls: 'card', 'data-side': side }, [
      h('span', { cls: 'card-no', 'aria-hidden': 'true', text: side ? 'B' : 'A' }),
      h('div', { cls: 'art', 'aria-hidden': 'true' }),
      h('p', { cls: 'who' }),
      h('p', { cls: 'pain' }),
      swapBtn
    ]);
    pair.appendChild(card);
    if (!side) pair.appendChild(h('span', { cls: 'plus', 'aria-hidden': 'true', text: '+' }));
    return card;
  });
  var draw = h('button', { type: 'button', cls: 'draw wb-btn main', id: 'draw' }, [t('Draw a new pair', 'לשלוף זוג חדש')]);
  var ask = h('p', { cls: 'ask', id: 'ask', text: t('Which questions would you ask?', 'אילו שאלות הייתם שואלים?') });
  var qs = h('div', { cls: 'qs', id: 'qs', role: 'group', 'aria-labelledby': 'ask' });
  var reveal = h('button', { type: 'button', cls: 'reveal wb-btn', id: 'reveal', 'aria-expanded': 'false', 'aria-controls': 'test' });
  var testText = h('p', { id: 'test-text' });
  var test = h('div', { cls: 'test', id: 'test', hidden: true }, [h('p', { cls: 'tag', text: t('A fictional first test', 'ניסוי ראשון בדוי') }), testText]);

  plate.appendChild(pair);
  plate.appendChild(h('div', { cls: 'inv-draw' }, [draw]));
  plate.appendChild(h('div', { cls: 'inv-ask' }, [ask, qs]));
  plate.appendChild(h('div', { cls: 'inv-test' }, [reveal, test]));
  wb.appendChild(plate);
  wb.classList.add('is-live');

  var cur = [];

  function fillCard(side, animate) {
    var k = cur[side], card = cards[side];
    card.style.setProperty('--h', String(P[k].h));
    card.setAttribute('data-card', k);
    card.querySelector('.art').replaceChildren(drawArt(P[k].art));
    card.querySelector('.who').textContent = who(k);
    card.querySelector('.pain').textContent = pain(k);
    var swapBtn = card.querySelector('.swap');
    swapBtn.setAttribute('aria-label', t('Swap ' + lower(who(k)), 'להחליף את הכרטיס של ' + who(k)));
    swapBtn.disabled = !partners(cur[1 - side]).filter(function (p) { return p !== k; }).length;
    if (animate && !still()) {
      card.classList.remove('turn');
      void card.getBoundingClientRect();
      card.classList.add('turn');
    }
  }

  function buildQuestions() {
    var a = lower(who(cur[0])), b = lower(who(cur[1]));
    qs.replaceChildren.apply(qs, QUESTIONS.map(function (q) {
      return h('button', { type: 'button', cls: 'q', 'aria-pressed': 'false' }, [q(a, b)]);
    }));
  }

  function hideTest() {
    test.hidden = true;
    reveal.setAttribute('aria-expanded', 'false');
    reveal.textContent = t('Show a first paid test', 'להציג ניסוי ראשון בתשלום');
  }

  function sync() {
    var v = cur[0] + '.' + cur[1];
    wb.dataset.pair = v;
    var want = '#pair=' + v;
    if (location.hash !== want) {
      try { history.replaceState(history.state, '', location.pathname + location.search + want); } catch (e) { /* file or sandboxed views */ }
    }
  }

  function render(sides) {
    sides.forEach(function (s) { fillCard(s, true); });
    if (sides.length === 1) fillCard(1 - sides[0], false);
    buildQuestions();
    hideTest();
    sync();
  }

  function fromHash() {
    var m = /^#pair=([a-z]+)\.([a-z]+)$/.exec(location.hash);
    if (!m || m[1] === m[2] || !own.call(P, m[1]) || !own.call(P, m[2]) || !findCombo(m[1], m[2])) return null;
    return [m[1], m[2]];
  }

  function newPair() {
    var now = findCombo(cur[0], cur[1]);
    var c = pick(COMBOS.filter(function (x) { return x !== now; }));
    cur = Math.random() < 0.5 ? [c[0], c[1]] : [c[1], c[0]];
    render([0, 1]);
  }

  function swap(side) {
    var keep = cur[1 - side];
    var options = partners(keep).filter(function (k) { return k !== cur[side]; });
    if (!options.length) return;
    cur[side] = pick(options);
    render([side]);
  }

  wb.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null;
    if (!b || !plate.contains(b) || b.disabled) return;
    if (b === draw) newPair();
    else if (b.hasAttribute('data-swap')) swap(Number(b.getAttribute('data-swap')));
    else if (b.classList.contains('q')) b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
    else if (b === reveal) {
      if (test.hidden) {
        var c = findCombo(cur[0], cur[1]);
        testText.textContent = c[he ? 3 : 2];
        test.hidden = false;
        reveal.setAttribute('aria-expanded', 'true');
        reveal.textContent = t('Hide the test', 'להסתיר את הניסוי');
      } else hideTest();
    }
  });

  window.addEventListener('hashchange', function () {
    var p = fromHash();
    if (!p) { sync(); return; }
    if (p[0] !== cur[0] || p[1] !== cur[1]) { cur = p; render([0, 1]); }
  });

  var start = fromHash();
  if (!start) { var first = pick(COMBOS); start = [first[0], first[1]]; }
  cur = start;
  render([0, 1]);
})();
