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
    nurses: { h: 228, art: 'moon', who: ['Night-shift nurses', 'אחיות במשמרת לילה'], pain: ['Nothing hot to eat after midnight', 'אין מה לאכול חם אחרי חצות'] },
    kitchens: { h: 14, art: 'bowl', who: ['Late kitchens', 'מטבחים שסוגרים מאוחר'], pain: ['Good food thrown out at closing time', 'אוכל טוב נזרק לפח בסגירה'] },
    trades: { h: 30, art: 'wrench', who: ['Retired tradespeople', 'בעלי מקצוע בפנסיה'], pain: ['Forty years of skill and nobody asking', 'ארבעים שנות ניסיון ואף אחד לא שואל'] },
    owners: { h: 196, art: 'house', who: ['First-time homeowners', 'בעלי דירה ראשונה'], pain: ['A dripping tap and no idea where to start', 'ברז מטפטף ואין מושג מאיפה מתחילים'] },
    dogs: { h: 42, art: 'dog', who: ['Dog owners on long office days', 'בעלי כלבים עם ימי משרד ארוכים'], pain: ['A lonely dog at home until six', 'כלב בודד בבית עד שש'] },
    students: { h: 262, art: 'book', who: ['Students', 'סטודנטים'], pain: ['Need cash in hours that fit around lectures', 'צריכים כסף בשעות שמסתדרות עם ההרצאות'] },
    bakeries: { h: 24, art: 'oven', who: ['Small bakeries', 'מאפיות קטנות'], pain: ['Ovens sit cold from two until close', 'התנורים עומדים קרים משתיים ועד הסגירה'] },
    cooks: { h: 96, art: 'pot', who: ['Home cooks', 'מבשלים ביתיים'], pain: ['Want to sell food but cannot afford a licensed kitchen', 'רוצים למכור אוכל ואין להם כסף למטבח מורשה'] },
    couples: { h: 334, art: 'flowers', who: ['Couples after a wedding', 'זוגות אחרי החתונה'], pain: ['A room full of flowers that lasts one day', 'אולם מלא פרחים שמחזיקים יום אחד'] },
    homes: { h: 150, art: 'chair', who: ['Care homes', 'בתי אבות'], pain: ['Long quiet afternoons that drag', 'אחרי צהריים ארוכים ושקטים שלא נגמרים'] },
    learners: { h: 176, art: 'talk', who: ['Language learners', 'לומדי שפות'], pain: ['Plenty of apps and nobody real to talk to', 'המון אפליקציות ואף אחד אמיתי לדבר איתו'] },
    alone: { h: 288, art: 'cup', who: ['Older people living alone', 'מבוגרים שגרים לבד'], pain: ['Days can pass without a proper chat', 'עוברים ימים בלי שיחה של ממש'] }
  };

  /* Every pairing is a made-up first test with no outcome written in.
     [card, card, bars the player can choose from, English, Hebrew]
     ask   shown before the flip. It gives the scale of the first try and keeps the story hidden.
     setup the made-up test, told as an offer. Nobody in it has paid or agreed yet.
     go    what happens at the chosen bar or above. {n} is the player's number.
     stop  what happens below it. */
  var COMBOS = [
    ['nurses', 'kitchens', [3, 6, 8, 12], {
      ask: 'Say twelve portions are on offer for one night. How many must be paid for up front before there’s a second night?',
      setup: 'Rosa runs a bistro that closes at eleven. She offers Ward 6 twelve boxes of unsold dinner at $8 each, prepaid in the ward’s group chat by ten, for a 1am drop.',
      go: 'If at least {n} boxes are prepaid by ten, Rosa packs them and offers the same next Friday.',
      stop: 'If fewer than {n} are prepaid, she refunds them, skips the run and asks the ward why.'
    }, {
      ask: 'נניח שמציעים שתים עשרה מנות ללילה אחד. כמה צריכות להיות משולמות מראש כדי שיהיה לילה נוסף?',
      setup: 'רונית מנהלת ביסטרו שנסגר באחת עשרה. היא מציעה למחלקה 6 שתים עשרה קופסאות של ארוחות שלא נמכרו, ₪30 לקופסה, בתשלום מראש בקבוצה של המחלקה עד עשר ומשלוח באחת בלילה.',
      go: 'אם עד עשר שולמו לפחות {n} קופסאות, רונית אורזת ומציעה את אותו דבר בשישי הבא.',
      stop: 'אם פחות מ־{n}, היא מחזירה את הכסף, לא אורזת ושואלת את המחלקה למה.'
    }],
    ['nurses', 'bakeries', [5, 10, 15, 20], {
      ask: 'Say up to twenty portions could reach one ward in an evening. How many orders by noon make it worth doing?',
      setup: 'Tomas’s ovens sit cold after two. He offers one ward up to twenty savoury pies for the 7pm handover at $6 each, ordered through the ward manager by noon.',
      go: 'If at least {n} pies are ordered by noon, Tomas lights the ovens at four and offers the same next week.',
      stop: 'If fewer than {n} are ordered, the ovens stay cold and he asks the ward manager what would sell.'
    }, {
      ask: 'נניח שאפשר להכין למחלקה אחת עד עשרים מנות לערב. כמה הזמנות עד הצהריים מצדיקות את זה?',
      setup: 'התנורים של תומר עומדים קרים אחרי שתיים. הוא מציע למחלקה אחת עד עשרים בורקסים לחפיפה של שבע בערב, ₪22 ליחידה, בהזמנה דרך מנהלת המחלקה עד הצהריים.',
      go: 'אם עד הצהריים הוזמנו לפחות {n} בורקסים, תומר מדליק את התנורים בארבע ומציע את אותו דבר בשבוע הבא.',
      stop: 'אם פחות מ־{n}, התנורים נשארים קרים והוא שואל את מנהלת המחלקה מה כן היה נמכר.'
    }],
    ['kitchens', 'students', [10, 20, 30, 40], {
      ask: 'Say forty meals reach a student dorm on one Friday night. How many must sell before there’s a second Friday?',
      setup: 'Lea, a student, asks two restaurants for $15 an hour to pack unsold food at ten and carry it to her dorm, where a meal goes for $4. The first Friday she brings forty meals.',
      go: 'If at least {n} meals sell that night, she runs it again and asks a third restaurant.',
      stop: 'If fewer than {n} sell, she stops and asks the dorm what they would have bought.'
    }, {
      ask: 'נניח שארבעים מנות מגיעות למעונות בערב אחד. כמה צריכות להימכר כדי שיהיה ערב נוסף?',
      setup: 'ליה, סטודנטית, מבקשת משתי מסעדות ₪50 לשעה כדי לארוז בעשר את האוכל שלא נמכר ולהביא אותו למעונות, שם מנה נמכרת ב־₪15. בחמישי הראשון היא מביאה ארבעים מנות.',
      go: 'אם באותו ערב נמכרות לפחות {n} מנות, היא ממשיכה גם בשבוע הבא ופונה למסעדה שלישית.',
      stop: 'אם פחות מ־{n}, היא עוצרת ושואלת במעונות מה כן היו קונים.'
    }],
    ['trades', 'owners', [2, 4, 8, 12], {
      ask: 'Say one post goes to a group chat of new homeowners. How many paid bookings in a week before there’s a second post?',
      setup: 'Frank, a retired plumber, offers fifteen minute video calls for small home problems. He posts once in a new estate’s group chat at $20 a call and leaves the offer open for a week.',
      go: 'If at least {n} calls are booked and paid within the week, Frank posts in a second estate.',
      stop: 'If fewer than {n} are booked, he takes the post down and asks two neighbours what they would pay for.'
    }, {
      ask: 'נניח שפוסט אחד עולה בקבוצה של בעלי דירות חדשים. כמה הזמנות בתשלום תוך שבוע מצדיקות פוסט נוסף?',
      setup: 'אבי, אינסטלטור בפנסיה, מציע שיחות וידאו של רבע שעה לתקלות קטנות בבית. הוא מפרסם פעם אחת בקבוצה של שכונה חדשה, ₪70 לשיחה, ומשאיר את ההצעה פתוחה שבוע.',
      go: 'אם תוך שבוע נקבעו ושולמו לפחות {n} שיחות, אבי מפרסם גם בשכונה שנייה.',
      stop: 'אם פחות מ־{n}, הוא מוריד את הפוסט ושואל שני שכנים על מה כן היו משלמים.'
    }],
    ['trades', 'students', [2, 3, 4, 6], {
      ask: 'Say one Saturday morning has room for six small jobs. How many must be booked by Thursday before the crew turns up?',
      setup: 'Ana, a retired carpenter, plans a Saturday morning crew of three students fixing fences and shelves. Neighbours would pay $45 a job, and $30 of it would go to the student who does it. The morning has room for six jobs.',
      go: 'If at least {n} jobs are booked by Thursday, the crew works Saturday and Ana opens the next one.',
      stop: 'If fewer than {n} are booked, she calls it off before anyone gives up a morning and asks the neighbours what they needed.'
    }, {
      ask: 'נניח שבבוקר אחד של שישי נכנסות שש עבודות קטנות. כמה צריכות להיסגר עד רביעי כדי שהצוות יגיע?',
      setup: 'חנה, נגרית בפנסיה, מתכננת לשישי בבוקר צוות של שלושה סטודנטים שמתקנים גדרות ומדפים. השכנים ישלמו ₪160 לעבודה, ו־₪100 מתוכם יקבל הסטודנט שמבצע אותה. בבוקר אחד נכנסות שש עבודות.',
      go: 'אם עד רביעי נסגרו לפחות {n} עבודות, הצוות יוצא בשישי וחנה פותחת את השישי הבא.',
      stop: 'אם פחות מ־{n}, היא מבטלת לפני שמישהו מוותר על בוקר ושואלת את השכנים מה כן היה חסר להם.'
    }],
    ['owners', 'alone', [2, 3, 5, 8], {
      ask: 'Say a note stays on one street’s board for a month. How many paid bookings before it goes up again?',
      setup: 'Joan has looked after the same house for forty years. She offers new neighbours an hour on her porch for $15, where she shows them the stopcock, the fuse box and the boiler. Her note stays on the street’s board for a month.',
      go: 'If at least {n} neighbours book and pay in the month, Joan pins the note up for a second month.',
      stop: 'If fewer than {n} book, she takes it down and asks a new neighbour what would have made them come.'
    }, {
      ask: 'נניח שמודעה תלויה חודש בלוח של רחוב אחד. כמה הרשמות בתשלום מצדיקות חודש נוסף?',
      setup: 'יהודית מטפלת באותו בית כבר ארבעים שנה. היא מציעה לשכנים חדשים שעה במרפסת שלה ב־₪50, ומראה להם את הברז הראשי, את לוח החשמל ואת הדוד. המודעה שלה תלויה חודש בלוח של הרחוב.',
      go: 'אם תוך חודש נרשמו ושילמו לפחות {n} שכנים, יהודית תולה את המודעה לחודש נוסף.',
      stop: 'אם פחות מ־{n}, היא מורידה אותה ושואלת שכן חדש מה היה גורם לו להגיע.'
    }],
    ['dogs', 'students', [2, 3, 5, 8], {
      ask: 'Say one office block hears about it on a Monday. How many owners must prepay a week before a second week is offered?',
      setup: 'Sam, a student with free afternoons, offers lunchtime walks to dog owners in one office block. A walk costs $14 and the first week is booked and paid ahead.',
      go: 'If at least {n} owners prepay the first week, Sam walks it and offers a second week.',
      stop: 'If fewer than {n} prepay, he refunds them and asks the block what would make them trust a stranger with the dog.'
    }, {
      ask: 'נניח שבניין משרדים אחד שומע על זה ביום ראשון. כמה בעלי כלבים צריכים לשלם מראש על שבוע כדי שיוצע שבוע נוסף?',
      setup: 'לשי, סטודנט, יש שעות פנויות בצהריים. הוא מציע טיולי צהריים לבעלי כלבים בבניין משרדים אחד. טיול עולה ₪50, והשבוע הראשון נסגר ומשולם מראש.',
      go: 'אם לפחות {n} בעלי כלבים משלמים מראש על השבוע הראשון, שי יוצא לדרך ומציע שבוע נוסף.',
      stop: 'אם פחות מ־{n}, הוא מחזיר את הכסף ושואל בבניין מה היה גורם להם לסמוך על זר עם הכלב.'
    }],
    ['dogs', 'homes', [2, 3, 4, 6], {
      ask: 'Say the offer runs in one office newsletter for two weeks. How many owners must book a paid day before it runs again?',
      setup: 'Maple House offers its lounge on Tuesdays and Thursdays to two calm, vetted dogs a day. Owners would pay $25 a day, less than daycare, and residents would get company. The offer runs in one office newsletter for a fortnight.',
      go: 'If at least {n} owners book a paid day in the fortnight, the home keeps both days and starts a waiting list.',
      stop: 'If fewer than {n} book, it closes the offer and asks two owners what held them back.'
    }, {
      ask: 'נניח שההצעה מתפרסמת שבועיים בניוזלטר של בניין משרדים אחד. כמה בעלי כלבים צריכים להזמין יום בתשלום כדי שהיא תתפרסם שוב?',
      setup: 'בית האלון מציע את הלובי שלו בימי שלישי וחמישי לשני כלבים רגועים ביום, אחרי בדיקה. הבעלים ישלמו ₪90 ליום, פחות מגן כלבים, והדיירים יקבלו חברה. ההצעה מתפרסמת שבועיים בניוזלטר של בניין משרדים אחד.',
      go: 'אם תוך שבועיים לפחות {n} בעלי כלבים מזמינים יום בתשלום, הבית ממשיך בשני הימים ופותח רשימת המתנה.',
      stop: 'אם פחות מ־{n}, הוא סוגר את ההצעה ושואל שני בעלי כלבים מה עצר אותם.'
    }],
    ['bakeries', 'cooks', [2, 3, 4], {
      ask: 'Say four home cooks could share one afternoon slot. How many must pay for a place by Monday before it’s booked?',
      setup: 'Hollow Bakery offers its ovens from two to six on Wednesdays at $10 a cook, with room for four. Priya, a home cook, wants to fill the slot with others who bake for the weekend market.',
      go: 'If at least {n} cooks pay their $10 by Monday, Priya books Wednesday and asks the bakery for the week after.',
      stop: 'If fewer than {n} pay, she doesn’t book and asks the others what price would work for them.'
    }, {
      ask: 'נניח שארבעה מבשלים ביתיים יכולים לחלוק אחר צהריים אחד. כמה צריכים לשלם על מקום עד יום שני כדי שיסגרו אותו?',
      setup: 'מאפיית השקד מציעה את התנורים שלה בימי רביעי משתיים עד שש, ₪40 למבשל, ויש מקום לארבעה. מיכל, מבשלת ביתית, רוצה למלא את אחר הצהריים עם עוד מבשלים שמוכרים בשוק של סוף השבוע.',
      go: 'אם עד יום שני לפחות {n} מבשלים משלמים את ה־₪40 שלהם, מיכל סוגרת את יום רביעי ומבקשת מהמאפייה גם את השבוע שאחריו.',
      stop: 'אם פחות מ־{n}, היא לא סוגרת ושואלת את האחרים איזה מחיר כן היה מסתדר להם.'
    }],
    ['bakeries', 'homes', [3, 4, 6, 8], {
      ask: 'Say eight places are open for one afternoon out. How many residents must sign up before the home pays for it?',
      setup: 'Hollow Bakery offers Maple House its empty Tuesday afternoon. Up to eight residents bake bread for two hours and carry the loaves back for tea, for $120. The activities lead puts a sign-up sheet in the lounge.',
      go: 'If at least {n} residents sign up by Friday, the home books the afternoon and asks for a date next month.',
      stop: 'If fewer than {n} sign up, the home doesn’t book and the baker asks the activities lead what residents would rather do.'
    }, {
      ask: 'נניח שיש שמונה מקומות לאחר צהריים אחד מחוץ לבית. כמה דיירים צריכים להירשם כדי שהבית ישלם על זה?',
      setup: 'מאפיית השקד מציעה לבית האלון אחר צהריים ריק ביום שלישי. עד שמונה דיירים אופים לחם שעתיים ולוקחים את הכיכרות לתה של ארבע, ב־₪420. רכזת התרבות תולה דף הרשמה בלובי.',
      go: 'אם עד יום חמישי נרשמו לפחות {n} דיירים, הבית מזמין את אחר הצהריים ומבקש תאריך גם לחודש הבא.',
      stop: 'אם פחות מ־{n}, הבית לא מזמין, והאופה שואל את רכזת התרבות מה הדיירים היו מעדיפים.'
    }],
    ['cooks', 'homes', [2, 4, 6, 8], {
      ask: 'Say a care home opens its kitchen to a cook for one afternoon. How many residents must drop in before the home offers a second one?',
      setup: 'Lina cooks for a Saturday market stall and has no licensed kitchen. Maple House offers her its kitchen on Friday from two to five for $35, a low price with one condition. Residents can drop in to chop and taste.',
      go: 'If at least {n} residents drop in that Friday, the home offers Lina the next Friday at the same $35.',
      stop: 'If fewer than {n} drop in, it stays a one-off and the home asks residents what would have brought them in.'
    }, {
      ask: 'נניח שבית אבות פותח את המטבח שלו למבשלת לאחר צהריים אחד. כמה דיירים צריכים לקפוץ כדי שהבית יציע עוד אחד?',
      setup: 'לינה מבשלת לדוכן בשוק של שישי ואין לה מטבח מורשה. בית האלון מציע לה את המטבח שלו ביום חמישי משתיים עד חמש ב־₪120, מחיר נמוך עם תנאי אחד. הדיירים יכולים לקפוץ לקצוץ ולטעום.',
      go: 'אם באותו חמישי קופצים לפחות {n} דיירים, הבית מציע ללינה גם את חמישי הבא באותו מחיר.',
      stop: 'אם פחות מ־{n}, זה נשאר חד־פעמי והבית שואל את הדיירים מה כן היה מביא אותם.'
    }],
    ['couples', 'homes', [2, 3, 5, 7], {
      ask: 'Say the next ten couples see one new paid option on a booking form. How many must tick it before it stays on the form?',
      setup: 'Kemi, a wedding planner, adds a $90 “second bloom” line to her booking form. The day after the wedding she would carry the flowers to Maple House, where residents arrange them into small vases. Her next ten couples see the option.',
      go: 'If at least {n} of the ten couples tick it, the line stays and Kemi sets a weekly drop with the home.',
      stop: 'If fewer than {n} tick it, she takes the line off and asks two couples what they would want done with the flowers.'
    }, {
      ask: 'נניח שעשרה זוגות רואים אפשרות חדשה בתשלום בטופס הזמנה. כמה צריכים לסמן אותה כדי שהיא תישאר בטופס?',
      setup: 'קרן, מפיקת חתונות, מוסיפה לטופס ההזמנה שלה שורה של ״פריחה שנייה״ ב־₪320. למחרת החתונה היא תביא את הפרחים לבית האלון, והדיירים יסדרו אותם באגרטלים קטנים. עשרת הזוגות הבאים שלה רואים את האפשרות.',
      go: 'אם לפחות {n} מעשרת הזוגות מסמנים אותה, השורה נשארת וקרן קובעת עם הבית יום קבוע בשבוע.',
      stop: 'אם פחות מ־{n}, היא מורידה את השורה ושואלת שני זוגות מה הם היו רוצים שיקרה לפרחים.'
    }],
    ['couples', 'alone', [5, 10, 15, 20], {
      ask: 'Say thirty older neighbours each get a knock on the door on one Sunday. How many must ask the visitor in before there’s a second Sunday?',
      setup: 'A florist asks one couple for $60 to give their wedding flowers a second day. On Sunday she remakes them into thirty small posies for older neighbours on the local befriending list. A volunteer carries each one and offers to stay for tea.',
      go: 'If at least {n} of the thirty neighbours ask the volunteer in, she offers it to her next couple at the same price.',
      stop: 'If fewer than {n} do, she stops and asks whoever runs the befriending list what kind of visit is welcome.'
    }, {
      ask: 'נניח ששלושים שכנים מבוגרים מקבלים דפיקה בדלת ביום אחד. כמה צריכים להזמין את המבקר פנימה כדי שיהיה עוד יום כזה?',
      setup: 'מעצבת פרחים מבקשת מזוג אחד ₪220 כדי לתת לפרחי החתונה שלהם עוד יום. למחרת היא הופכת אותם לשלושים זרים קטנים לשכנים מבוגרים מרשימת הביקורים של השכונה. מתנדב מביא כל זר ומציע להישאר לכוס תה.',
      go: 'אם לפחות {n} מהשלושים מזמינים את המתנדב פנימה, היא מציעה את זה לזוג הבא באותו מחיר.',
      stop: 'אם פחות מ־{n}, היא עוצרת ושואלת את מי שמנהל את רשימת הביקורים איזה ביקור כן מתקבל בברכה.'
    }],
    ['learners', 'homes', [3, 5, 8, 12], {
      ask: 'Say twelve seats are offered to one evening class for a single afternoon. How many must be paid for before there’s a second afternoon?',
      setup: 'Maple House opens one Wednesday afternoon to Spanish learners. A seat costs $12 for an hour of chat with residents who grew up speaking Spanish, and the money would go toward outings. There are twelve seats, booked through one evening class.',
      go: 'If at least {n} seats are paid for by Monday, the home runs the afternoon and sets a date for the next one.',
      stop: 'If fewer than {n} are paid for, it cancels, refunds the class and asks the teacher what her learners would turn up for.'
    }, {
      ask: 'נניח שמציעים שנים עשר מקומות לקורס ערב אחד, לאחר צהריים בודד. כמה צריכים להיות משולמים כדי שיהיה מפגש נוסף?',
      setup: 'בית האלון פותח אחר צהריים אחד ביום רביעי ללומדי ספרדית. מקום עולה ₪40 לשעת שיחה עם דיירים שגדלו על ספרדית, והכסף מיועד לטיולים של הבית. יש שנים עשר מקומות, וההרשמה דרך קורס ערב אחד.',
      go: 'אם עד יום שני שולמו לפחות {n} מקומות, הבית מקיים את המפגש וקובע תאריך לבא.',
      stop: 'אם פחות מ־{n}, הוא מבטל, מחזיר את הכסף ושואל את המורה בשביל מה התלמידים שלה כן היו באים.'
    }],
    ['learners', 'alone', [2, 3, 5, 8], {
      ask: 'Say one language school shares an offer with a single class, once. How many learners must sign up and pay before it’s shared again?',
      setup: 'Ines is 81, speaks Portuguese and lives alone. Learners would pay $40 for four half hour calls with her, and $30 of it would stay with Ines. A language school shares the offer once with its Portuguese class.',
      go: 'If at least {n} learners sign up and pay, Ines starts the calls and the school shares it with a second class.',
      stop: 'If fewer than {n} sign up, the offer closes, the money goes back and the school asks the class what four calls should cost.'
    }, {
      ask: 'נניח שבית ספר לשפות משתף הצעה פעם אחת עם כיתה אחת. כמה לומדים צריכים להירשם ולשלם כדי שישתפו אותה שוב?',
      setup: 'אינס בת 81, מדברת פורטוגזית וגרה לבד. לומדים ישלמו ₪140 על ארבע שיחות של חצי שעה איתה, ו־₪100 מתוכם יישארו אצלה. בית ספר לשפות משתף את ההצעה פעם אחת עם כיתת הפורטוגזית שלו.',
      go: 'אם לפחות {n} לומדים נרשמים ומשלמים, אינס מתחילה בשיחות ובית הספר משתף גם עם כיתה נוספת.',
      stop: 'אם פחות מ־{n}, ההצעה נסגרת, הכסף חוזר ובית הספר שואל את הכיתה כמה ארבע שיחות כן שוות לה.'
    }]
  ];

  var QUESTIONS = he ? [
    function (a, b) { return 'מה יש ל' + a + ' בעודף, שחסר כל הזמן ל' + b + '?'; },
    function (a, b) { return 'מה יש ל' + b + ' בעודף, שחסר כל הזמן ל' + a + '?'; },
    function () { return 'מתי במהלך היום שני הצרכים צצים יחד?'; },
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

  /* The bar. The player commits to a number before the test card flips. */
  var barTitle = h('p', { cls: 'ask', id: 'bar-title', text: t('Set your bar before the card flips', 'קבעו רף לפני שהכרטיס מתהפך') });
  var barQ = h('p', { cls: 'bar-q', id: 'bar-q' });
  var barOpts = h('div', { cls: 'bar-opts', id: 'bar-opts', role: 'group', 'aria-labelledby': 'bar-q' });
  var barHint = h('p', { cls: 'bar-hint', id: 'bar-hint', role: 'status' });

  var reveal = h('button', { type: 'button', cls: 'reveal wb-btn', id: 'reveal', 'aria-expanded': 'false', 'aria-controls': 'test', 'aria-describedby': 'bar-hint', disabled: true });
  var testText = h('p', { id: 'test-text' });
  var barNumber = h('strong', { cls: 'bar-n' });
  var goText = h('dd', { id: 'test-go' });
  var stopText = h('dd', { id: 'test-stop' });
  var barNote = h('p', { cls: 'bar-note', id: 'bar-note', hidden: true });
  var rules = h('dl', { cls: 'rules', id: 'rules' }, [
    h('div', { cls: 'rule go' }, [h('dt', { text: t('Go again', 'ממשיכים') }), goText]),
    h('div', { cls: 'rule stop' }, [h('dt', { text: t('Stop', 'עוצרים') }), stopText])
  ]);
  var test = h('div', { cls: 'test', id: 'test', hidden: true }, [
    h('p', { cls: 'tag', text: t('A made-up first test', 'ניסוי ראשון מומצא') }),
    testText,
    h('p', { cls: 'bar' }, [h('span', { cls: 'bar-k', text: t('Your bar', 'הרף שלכם') }), barNumber]),
    rules,
    barNote
  ]);

  plate.appendChild(pair);
  plate.appendChild(h('div', { cls: 'inv-draw' }, [draw]));
  plate.appendChild(h('div', { cls: 'inv-ask' }, [ask, qs]));
  plate.appendChild(h('div', { cls: 'inv-bar' }, [barTitle, barQ, barOpts]));
  plate.appendChild(h('div', { cls: 'inv-test' }, [reveal, barHint, test]));
  wb.appendChild(plate);
  wb.classList.add('is-live');

  var cur = [];
  /* The chosen bar lives only in this variable. It never reaches the URL, the share link, metrics or storage. */
  var bar = null;

  function copy() { return findCombo(cur[0], cur[1])[he ? 4 : 3]; }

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

  /* A new pair always starts with no bar chosen and the test card face down. */
  function buildBar() {
    bar = null;
    barQ.textContent = copy().ask;
    barOpts.replaceChildren.apply(barOpts, findCombo(cur[0], cur[1])[2].map(function (n) {
      return h('button', { type: 'button', cls: 'bar-opt', 'data-bar': n, 'aria-pressed': 'false' }, [String(n)]);
    }));
    reveal.disabled = true;
    barHint.textContent = t('Pick a number to flip the card.', 'בחרו מספר כדי להפוך את הכרטיס.');
  }

  function fillTest() {
    var c = copy(), options = findCombo(cur[0], cur[1])[2], at = options.indexOf(bar);
    function put(s) { return s.replace(/\{n\}/g, String(bar)); }
    testText.textContent = c.setup;
    barNumber.textContent = String(bar);
    goText.textContent = put(c.go);
    stopText.textContent = put(c.stop);
    var note = at === 0
      ? t('That’s the lowest bar on offer. It asks for the least, so check that a result this small would really be worth a second run.', 'זה הרף הכי נמוך שהוצע. הוא דורש הכי מעט, אז כדאי לבדוק שתוצאה כזאת באמת מצדיקה סיבוב נוסף.')
      : at === options.length - 1
        ? t('That’s the highest bar on offer. A decent first try could still end here.', 'זה הרף הכי גבוה שהוצע. גם ניסיון ראשון סביר יכול להיעצר כאן.')
        : '';
    barNote.textContent = note;
    barNote.hidden = !note;
  }

  function setBar(n) {
    if (findCombo(cur[0], cur[1])[2].indexOf(n) < 0) return;
    bar = n;
    Array.prototype.forEach.call(barOpts.children, function (b) {
      b.setAttribute('aria-pressed', String(Number(b.getAttribute('data-bar')) === n));
    });
    reveal.disabled = false;
    if (test.hidden) {
      barHint.textContent = t('Your bar is ' + n + '. Flip the card when you’re ready.', 'הרף שלכם הוא ' + n + '. אפשר להפוך את הכרטיס.');
    } else {
      fillTest();
      barHint.textContent = t('Your bar is now ' + n + '. The rules on the card changed with it.', 'הרף שלכם עכשיו ' + n + '. הכללים בכרטיס התעדכנו.');
      if (!still()) {
        rules.classList.remove('fresh');
        void rules.getBoundingClientRect();
        rules.classList.add('fresh');
      }
    }
  }

  function hideTest() {
    test.hidden = true;
    rules.classList.remove('fresh');
    reveal.setAttribute('aria-expanded', 'false');
    reveal.textContent = t('Flip the test card', 'להפוך את כרטיס הניסוי');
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
    buildBar();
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
    else if (b.classList.contains('bar-opt')) setBar(Number(b.getAttribute('data-bar')));
    else if (b === reveal) {
      if (bar === null) return;
      if (test.hidden) {
        fillTest();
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
