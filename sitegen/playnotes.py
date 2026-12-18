"""Four playable experiments in English and Hebrew.

Each page is a short intro, the game, a share row and one takeaway. The games live in
docs/blog/workbench.js (bridge, radius, memory) and docs/blog/invent.js (invent).
Covers are docs/blog/covers/{code}-{lang}.png at 1200x630 for social cards.
Index and next link thumbnails use the {code}-{lang}.webp posters at 600x315.
Both come from sitegen/render_covers.py.
"""
from html import escape

date = '2026-12-18'
# Bump a number when the matching file changes so browsers fetch the new copy.
assets = {'playnote': '1', 'workbench': '2', 'invent': '2', 'share': '2'}
cover_size = (1200, 630)
poster_size = (600, 315)

games = [
    dict(
        code='bridge', slug='who-connects-us', script='workbench',
        label=('Bridge', 'גשר'),
        title=('Who holds the group together?', 'מי מחזיק את הקבוצה?'),
        search=('Who holds the group together? A network puzzle', 'מי מחזיק את הקבוצה? חידה על רשת היכרויות'),
        intro=('Nine local business owners. A line means two of them know each other. '
               'Tap someone to remove them and see who loses touch.',
               'תשעה בעלי עסקים מהשכונה. קו בין שניים אומר שהם מכירים. '
               'הקישו על מישהו כדי להוציא אותו ולראות מי מאבד קשר.'),
        description=('Nine business owners and the lines between them. Remove one person and see who loses touch.',
                     'תשעה בעלי עסקים והקשרים ביניהם. מוציאים אדם אחד ורואים מי מאבד קשר.'),
        fallback=('The puzzle shows two close groups joined through one person who knows only two others. '
                  'Without that person, the groups lose touch.',
                  'בחידה יש שתי קבוצות צפופות שמחוברות דרך אדם אחד שמכיר רק שניים. '
                  'בלעדיו שתי הקבוצות מאבדות קשר.'),
        cover_alt=('Illustration of a person holding up a suspension bridge that joins two groups of people on opposite cliffs',
                   'איור של אדם שתומך בגשר תלוי שמחבר בין שתי קבוצות של אנשים על צוקים משני הצדדים'),
        after_title=('Try it on your own group', 'נסו את זה על הקבוצה שלכם'),
        after=('Write down who knows whom in your group. Find the person every route runs through, '
               'then introduce one person from each side this week.',
               'רשמו מי מכיר את מי אצלכם. מצאו את האדם שכל הדרכים עוברות דרכו, '
               'והכירו השבוע בין שני אנשים, אחד מכל צד שלו.'),
        link=('{local}play/', 'Play Who’s Missing?', 'למשחק מי חסר פה?'),
    ),
    dict(
        code='radius', slug='600-metres', script='workbench',
        label=('Radius', 'טווח'),
        title=('600 metres apart. Why no match?', '600 מטר זה מזה. למה אין התאמה?'),
        search=('600 metres apart. Why no match? A search radius puzzle', '600 מטר זה מזה. למה אין התאמה? חידה על טווח חיפוש'),
        intro=('A baker needs a photographer. There’s one 600 metres down the street. '
               'Both search within 400 metres. Change their limits and find a match.',
               'לקונדיטורית חסר צלם. יש אחד 600 מטר בהמשך הרחוב. '
               'שניהם מחפשים עד 400 מטר. שנו את הטווח ומצאו התאמה.'),
        description=('A baker and a photographer are 600 metres apart, and each searches within 400 metres. '
                     'What does it take to match them?',
                     'קונדיטורית וצלם, 600 מטר אחד מהשני, וכל אחד מחפש עד 400 מטר. מה צריך כדי שתהיה ביניהם התאמה?'),
        fallback=('Each side has to search at least 600 metres. Their circles can touch and they still won’t see each other.',
                  'כל צד צריך לחפש לפחות 600 מטר. המעגלים יכולים לגעת ועדיין הם לא יראו אחד את השני.'),
        cover_alt=('Illustrated street map with a bakery pin and a camera pin, each inside its own search circle, the two circles overlapping',
                   'מפת רחובות מאוירת עם סיכה של מאפייה וסיכה של מצלמה, כל אחת בתוך מעגל חיפוש משלה, ושני המעגלים חופפים'),
        after_title=('Check your own limit', 'בדקו את הטווח שלכם'),
        after=('Open the search settings wherever you look for clients or partners. '
               'Write down your distance limit, then ask one person you’d like to work with about theirs.',
               'פתחו את הגדרות החיפוש בכל מקום שבו אתם מחפשים לקוחות או שותפים. '
               'רשמו את טווח המרחק שלכם ושאלו אדם אחד שהייתם רוצים לעבוד איתו מה הטווח שלו.'),
        link=('{local}#start', 'Try BizCupid with your coding agent', 'לנסות את BizCupid עם סוכן הקוד'),
    ),
    dict(
        code='memory', slug='did-the-agent-forget', script='workbench',
        label=('Memory', 'זיכרון'),
        title=('Did the agent forget?', 'הסוכן שכח?'),
        search=('Did the agent forget? A shift handover puzzle', 'הסוכן שכח? חידה על העברת משמרת'),
        intro=('You’re covering the afternoon shift. A customer calls about her cake. '
               'Answer using only the order slip you were handed.',
               'נכנסתם למשמרת צהריים. לקוחה מתקשרת לגבי העוגה שלה. '
               'ענו רק לפי פתק ההזמנה שקיבלתם.'),
        description=('An afternoon shift, a call about a cake and one order slip. Can you answer the customer?',
                     'משמרת צהריים, שיחה על עוגה ופתק הזמנה אחד. תצליחו לענות ללקוחה?'),
        fallback=('The slip says the new pickup time is confirmed and never gives the time. '
                  'The original messages moved pickup to 16:20.',
                  'בפתק כתוב שהשעה החדשה אושרה, אבל השעה עצמה לא מופיעה. '
                  'בהודעות המקוריות האיסוף נדחה ל־16:20.'),
        cover_alt=('Illustration of a cake beside an order receipt, with a magnifying glass over a missing detail on the slip',
                   'איור של עוגה ליד פתק הזמנה, עם זכוכית מגדלת מעל פרט שחסר בפתק'),
        after_title=('Before you blame memory', 'לפני שמאשימים את הזיכרון'),
        after=('Next time an agent or a colleague misses a detail, open what they were given to read. '
               'If the detail is missing there, add the original message to the handover.',
               'בפעם הבאה שסוכן או עמית מפספסים פרט, פתחו את מה שהם קיבלו לקרוא. '
               'אם הפרט חסר שם, צרפו להעברה את ההודעה המקורית.'),
        link=('../two-agents/', 'What should my agent tell yours?', 'מה הסוכן שלי אמור לספר לשלך?'),
    ),
    dict(
        code='invent', slug='accidental-invention', script='invent',
        label=('Invent', 'המצאה'),
        title=('Invent something by accident', 'להמציא משהו במקרה'),
        search=('Invent something by accident. Two problems, one offer', 'להמציא משהו במקרה. שתי בעיות, הצעה אחת'),
        intro=('Draw two problems from groups that seem unrelated. '
               'Combine them into one offer someone might pay for, then set your bar before the test card flips.',
               'שלפו שתי בעיות של קבוצות שנראות לא קשורות. '
               'חברו אותן להצעה אחת שמישהו אולי ישלם עליה, וקבעו רף לפני שכרטיס הניסוי מתהפך.'),
        description=('Two problem cards from unrelated groups. Join them into one small offer, '
                     'then pick the number that decides whether you run it again.',
                     'שני כרטיסי בעיה מקבוצות שלא קשורות אחת לשנייה. מחברים אותם להצעה קטנה '
                     'ובוחרים את המספר שיקבע אם ממשיכים.'),
        fallback=('Here’s one pair to try on paper. Night-shift nurses have nothing hot to eat after midnight. '
                  'Late kitchens throw out good food at closing time. What could one sell the other, '
                  'and how many sales would make you try it twice?',
                  'הנה זוג לנסות על דף. לאחיות במשמרת לילה אין מה לאכול חם אחרי חצות. '
                  'מטבחים שסוגרים מאוחר זורקים אוכל טוב בסוף הערב. מה אחד יכול למכור לשני, '
                  'וכמה מכירות יצדיקו ניסיון נוסף?'),
        cover_alt=('Illustration of two playing cards side by side, one with a dog for dog owners and one with an armchair for care homes',
                   'איור של שני קלפים זה לצד זה, באחד כלב של בעלי כלבים ובשני כורסה של בתי אבות'),
        after_title=('Try it with problems you know', 'נסו עם בעיות שאתם מכירים'),
        after=('Pick two groups you already know. Write down what each one has spare and what it keeps running out of. '
               'Write down your bar, then offer the smallest paid version to one person this week.',
               'בחרו שתי קבוצות שאתם כבר מכירים. רשמו מה יש לכל אחת בעודף ומה תמיד חסר לה. '
               'רשמו רף, ואז הציעו השבוע לאדם אחד את הגרסה הכי קטנה בתשלום.'),
        link=('../find-a-marketing-partner/', 'Find a marketing partner', 'איך למצוא שותף לשיווק'),
    ),
]

# Short interface words. Kept here so both languages change together.
words = {
    'count': ('Experiment {n} of 4', 'ניסוי {n} מתוך 4'),
    'nojs': ('Turn on JavaScript to play.', 'כדי לשחק צריך להפעיל JavaScript.'),
    'pass': ('Send it to someone', 'שלחו למישהו'),
    'share': ('Share', 'שיתוף'),
    'copy': ('Copy link', 'העתקת קישור'),
    'field': ('Link to this experiment', 'קישור לניסוי'),
    'loop': ('All four experiments', 'כל ארבעת הניסויים'),
    'next': ('Next experiment', 'הניסוי הבא'),
    'shelf': ('Four experiments to play', 'ארבע חידות לשחק בהן'),
    'shelf_note': ('Short puzzles you can play right here. Each one leads to the next.',
                   'חידות קצרות שאפשר לשחק כאן. כל אחת מובילה לבאה.'),
    'play': ('Play', 'לשחק'),
}

icons = {
    'share': '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3v12M7.5 7.5 12 3l4.5 4.5M5 12v7.5h14V12"/></svg>',
    'copy': '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="8.5" y="8.5" width="11" height="11" rx="1.5"/>'
            '<path d="M15.5 8.5V5.5a1 1 0 0 0-1-1h-9a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h3"/></svg>'
            '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
    'arrow': '<svg class="play-arrow" viewBox="0 0 28 28" aria-hidden="true" focusable="false"><path d="M5 14h17M16 8l6 6-6 6"/></svg>',
    'play': '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M3.5 2.2 10 6l-6.5 3.8z"/></svg>',
}


def pick(pair, he):
    return pair[int(he)]


def cover(code, lang):
    return f'blog/covers/{code}-{lang}.png'


def poster(code, lang):
    return f'blog/covers/{code}-{lang}.webp'


def following(game):
    return games[(games.index(game) + 1) % len(games)]


def shelf(he, base):
    """The featured block at the top of each blog index."""
    lang = 'he' if he else 'en'
    w, h = poster_size
    cards = []
    for n, game in enumerate(games, 1):
        cards.append(f'''  <li><a class="play-card" href="{game["slug"]}/" data-game="{game["code"]}">
    <span class="play-cover"><img src="{base}{poster(game["code"], lang)}" width="{w}" height="{h}" alt="" decoding="async"></span>
    <span class="play-card-text"><span class="play-num">{n:02d}</span><h3>{escape(pick(game["title"], he))}</h3><span class="play-cue">{icons["play"]}{pick(words["play"], he)}</span></span>
  </a></li>''')
    return f'''<section class="play-shelf" aria-labelledby="play-shelf-title">
<div class="play-shelf-head"><h2 id="play-shelf-title">{pick(words["shelf"], he)}</h2><p>{pick(words["shelf_note"], he)}</p></div>
<ol class="play-cards">
{chr(10).join(cards)}
</ol>
</section>'''


def page(game, he, origin, brandlink, footer, metrics, blog_label, feed_title):
    """A full playable article page. The caller saves it at {locale}blog/{slug}/."""
    def t(pair):
        return pick(pair, he)

    lang, other = ('he', 'en') if he else ('en', 'he')
    direction = 'rtl' if he else 'ltr'
    locale, alternate = ('he/', '') if he else ('', 'he/')
    suffix = f'blog/{game["slug"]}/'
    route = locale + suffix
    base = '../' * route.count('/')
    local = base + locale
    url = origin + route
    image = origin + cover(game['code'], lang)
    title = t(game['title'])
    description = t(game['description'])
    alt = t(game['cover_alt'])
    n = games.index(game) + 1
    nxt = following(game)
    w, h = cover_size
    pw, ph = poster_size
    href, *labels = game['link']
    related = f'<a href="{href.format(local=local)}">{escape(t(labels))}</a>'
    steps = []
    for i, item in enumerate(games, 1):
        inner = f'<b>{i:02d}</b>{escape(t(item["label"]))}'
        if item is game:
            steps.append(f'<li data-game="{item["code"]}"><span aria-current="page">{inner}</span></li>')
        else:
            steps.append(f'<li data-game="{item["code"]}"><a href="../{item["slug"]}/">{inner}</a></li>')
    script = f'{base}blog/{game["script"]}.js?v={assets[game["script"]]}'
    return f'''<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; script-src 'self'; media-src 'self'; connect-src https://firestore.googleapis.com; style-src 'self'; base-uri 'none'; form-action 'none'">
  <title>{escape(t(game["search"]))} · BizCupid</title>
  <meta name="description" content="{escape(description)}">
  <link rel="icon" href="{base}pair.svg">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="en" href="{origin}{suffix}">
  <link rel="alternate" hreflang="he" href="{origin}he/{suffix}">
  <link rel="alternate" type="application/rss+xml" title="{feed_title}" href="{local}blog/feed.xml">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:image" content="{image}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="{w}">
  <meta property="og:image:height" content="{h}">
  <meta property="og:image:alt" content="{escape(alt)}">
  <meta property="og:url" content="{url}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(description)}">
  <meta name="twitter:image" content="{image}">
  <meta name="twitter:image:alt" content="{escape(alt)}">
  <link rel="stylesheet" href="{base}scout.css?v=95">
  <link rel="stylesheet" href="{base}blog/playnote.css?v={assets["playnote"]}">
  <link rel="stylesheet" href="{base}blog/workbench.css?v={assets["workbench"]}">
  <script defer src="{base}metrics.js?v={metrics}"></script>
  <script defer src="{script}"></script>
  <script defer src="{base}blog/share.js?v={assets["share"]}"></script>
</head>
<body>
  <header class="wrap">
    {brandlink}
    <nav><a href="{local}blog/">{blog_label}</a><a class="language" lang="{other}" hreflang="{other}" href="{base}{alternate}{suffix}">{"English" if he else "עברית"}</a></nav>
  </header>
  <main class="wrap play-main">
<article class="playnote" data-game="{game["code"]}">
  <div class="play-intro">
    <p class="kicker"><span class="play-count">{t(words["count"]).format(n=n)}</span> · <a class="author" data-count="about" href="{local}about/">{"סטס" if he else "Stas"}</a> · <time datetime="{date}">{date}</time></p>
    <h1>{escape(title)}</h1>
    <p class="play-lede">{escape(t(game["intro"]))}</p>
  </div>
  <div id="workbench" data-game="{game["code"]}"><noscript><div class="play-fallback"><p><strong>{t(words["nojs"])}</strong></p><p>{escape(t(game["fallback"]))}</p></div></noscript></div>
  <div class="play-share" data-url="{url}">
    <p class="play-share-label" id="share-label">{t(words["pass"])}</p>
    <div class="play-share-actions" role="group" aria-labelledby="share-label">
      <button type="button" id="share-lab" hidden>{icons["share"]}<span>{t(words["share"])}</span></button>
      <button type="button" id="copy-lab" hidden>{icons["copy"]}<span>{t(words["copy"])}</span></button>
    </div>
    <p class="play-share-status" id="share-status" role="status"></p>
    <input class="play-share-url" id="share-url" type="text" dir="ltr" readonly hidden aria-label="{t(words["field"])}" value="{url}">
    <noscript><p class="play-share-url" dir="ltr">{url}</p></noscript>
  </div>
  <section class="play-after" aria-labelledby="after-title">
    <h2 id="after-title">{escape(t(game["after_title"]))}</h2>
    <p>{escape(t(game["after"]))}</p>
    <p class="play-related">{related}</p>
    <nav class="play-loop" aria-label="{t(words["loop"])}">
      <a class="play-next" data-game="{nxt["code"]}" href="../{nxt["slug"]}/">
        <img src="{base}{poster(nxt["code"], lang)}" width="{pw}" height="{ph}" alt="" loading="lazy" decoding="async">
        <span><span class="play-next-label">{t(words["next"])}</span><strong>{escape(t(nxt["title"]))}</strong></span>
        {icons["arrow"]}
      </a>
      <ol class="play-steps">{"".join(steps)}</ol>
    </nav>
  </section>
</article>
</main>
  {footer}
</body>
</html>'''
