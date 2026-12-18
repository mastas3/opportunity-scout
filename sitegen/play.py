"""The localized game uses the same public navigation, counters and footer."""

def play_page(he, footer, brand, origin):
    def t(en, iw):
        return iw if he else en

    lang, direction = t('en','he'), t('ltr','rtl')
    base, local = t('../','../../'), '../'
    url = origin+t('play/', 'he/play/')
    title = t('Who’s Missing? · A business matchmaking game by BizCupid', 'מי חסר פה? · משחק השידוכים העסקיים של BizCupid')
    intro = t('Three fictional projects. Pick the person who can help each one and gets something in return. Challenge a friend to beat your score.',
              'שלושה פרויקטים מומצאים. בוחרים למי כדאי להכיר את היזמים כדי ששני הצדדים ירוויחו. אפשר לאתגר חברים באותן חידות.')
    # The brand share card in the page language, 1200x630. Portfolio art under more/ stays in the footer shelf.
    card = origin+t('share-en.png', 'share-he.png')
    card_alt = t('BizCupid share card. A hoopoe carries a red envelope over a seaside town, beside the words “You two should meet.”',
                 'כרטיס שיתוף של BizCupid. דוכיפת נושאת מעטפה אדומה מעל עיר על חוף הים, לצד הכותרת ״כדאי לכם להכיר.״')
    return f'''<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; script-src 'self'; connect-src https://firestore.googleapis.com; style-src 'self'; base-uri 'none'; form-action 'none'">
  <title>{title}</title>
  <meta name="description" content="{intro}">
  <meta property="og:title" content="{title}">
  <meta property="og:image" content="{card}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{card_alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{card}">
  <meta name="twitter:image:alt" content="{card_alt}">
  <meta name="referrer" content="same-origin">
  <link rel="icon" href="{base}pair.svg">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="en" href="{origin}play/">
  <link rel="alternate" hreflang="he" href="{origin}he/play/">
  <link rel="stylesheet" href="{base}scout.css?v=96">
  <link rel="stylesheet" href="{base}play/play.css?v=2">
  <script defer src="{base}metrics.js?v=7"></script>
  <script type="module" src="{base}play/play.js?v=2"></script>
</head>
<body>
  <header class="wrap">
    {brand}
    <nav><button type="button" id="sound" aria-pressed="false" hidden>{t('Sound off','צליל כבוי')}</button>
      <a class="language" href="{base}{t('he/','')}play/" hreflang="{t('he','en')}">{t('עברית','English')}</a></nav>
  </header>
  <main class="wrap game">
    <div class="game-title">
      <img src="{base}hoopoe.webp" alt="" width="1400" height="1120" decoding="async">
      <div><h1>{t('Who’s missing?', 'מי חסר פה?')}</h1>
      <p>{t('Three projects. One intro each. Pick the match that helps both sides.', 'שלושה פרויקטים. היכרות אחת לכל פרויקט. בחרו חיבור שיעזור לשני הצדדים.')}</p></div>
    </div>
    <noscript><p>{t('Turn on JavaScript to play or try the matching guide below.', 'כדי לשחק צריך להפעיל JavaScript. אפשר גם לקרוא את המדריך למטה.')}</p></noscript>
    <section id="deck" hidden aria-label="{t('Game','משחק')}">
      <div class="counter">
        <div id="round"></div><div id="stamps" aria-hidden="true"><i></i><i></i><i></i></div>
        <b id="score"></b>
      </div>
      <div class="board" id="board">
        <div class="project" id="project">
          <img id="art" alt="" width="500" height="334">
          <div class="brief">
            <h2 id="case" tabindex="-1"></h2>
            <p id="problem"></p>
          </div>
        </div>
        <div class="replies">
          <div id="picks" role="group" aria-label="{t('Possible introductions','היכרויות אפשריות')}"></div>
          <button type="button" id="clue" aria-controls="hint">{t('Give me a clue (−1 point)','רמז (עולה נקודה)')}</button>
          <p hidden id="hint" role="status"></p>
          <div id="verdict" hidden>
            <h3 id="grade" tabindex="-1"></h3><p id="why"></p>
            <button type="button" id="advance"></button>
          </div>
        </div>
      </div>
      <div id="finish" hidden>
        <h2 id="headline" tabindex="-1"></h2>
        <p id="summary"></p>
        <div class="again">
          <button type="button" id="challenge">{t('Copy challenge','העתקת האתגר')}</button>
          <button type="button" id="replay">{t('Play again','עוד סיבוב')}</button>
        </div>
        <p role="status" id="notice"></p>
        <textarea id="manual" readonly rows="3" aria-label="{t('Challenge text','טקסט לשיתוף')}" hidden></textarea>
        <a class="real" href="{local}#start">{t('Find the missing person for my project','למצוא את החיבור שחסר לפרויקט שלי')} {t('→','←')}</a>
      </div>
    </section>
    <div class="footnote"><span>{t('Fictional cases · 2 points per match, 1 with a clue', 'מקרים מומצאים · 2 נקודות להתאמה, נקודה אחת עם רמז')}</span>
      <a href="{local}blog/find-a-marketing-partner/">{t('Try this with a real project','איך עושים את זה בפרויקט אמיתי?')}</a>
    </div>
  </main>
  {footer}
</body>
</html>'''
