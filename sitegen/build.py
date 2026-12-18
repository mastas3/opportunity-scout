"""Rebuild the public blog, feeds and shared gallery with Python 3.9+."""
from html import escape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from labs import lab
from portfolio import featured, human_design, more
from posts import posts

docs = Path(__file__).resolve().parents[1] / 'docs'
origin = 'https://bizcupid.com/'
github = 'https://github.com/mastas3/'
repo = github + 'opportunity-scout/'
footer_pattern = r'<footer class="studio"(?: id="projects")?>.*?</footer>'


def save(path, body):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(body.rstrip() + '\n', encoding="utf-8")


def footer(source, base, local, lang):
    h = int(lang == 'he')
    head = source.split('<div class="prints">')[0]
    tail = source.split('<div class="studio-end">')[1]
    for name, target in [('who', 'about/'), ('guide', 'gap/#gap'), ('work', 'gap/#start')]:
        head = re.sub('(<a class="'+name+'"[^>]+href=")[^"]+', r'\g<1>'+local+target, head)
    head = head.replace('<footer class="studio">', '<footer class="studio" id="projects">')

    def prints(items, width=640, height=427):
        links = []
        for key, url, title, rtl, caption, rtlcaption in items:
            label = rtl if h else title
            hint = rtlcaption if h else caption
            target = url.format(lang=lang, locale='he/' if h else '')
            links.append(f'''        <a data-count="{key}" href="{escape(target)}" title="{escape(hint)}">
          <img loading="lazy" decoding="async" src="{base}more/{key}.webp" width="{width}" height="{height}" alt="">
          <strong><bdi>{escape(label)}</bdi></strong>
        </a>''')
        return '\n'.join(links)

    hd_title = 'עיצוב אנושי' if h else 'Human Design'
    summary = 'כלים ליוצרים ומשחקים' if h else 'Creative tools and games'
    return head + f'''<div class="prints">
{prints(featured)}
      </div>
      <section class="hd-collection" aria-labelledby="hd-title">
        <h3 id="hd-title">{hd_title}</h3>
        <div class="prints compact">
{prints(human_design, 256, 171)}
        </div>
      </section>
      <details class="workshop">
        <summary>{summary}</summary>
        <div class="prints">
{prints(more)}
        </div>
      </details>
      <div class="studio-end">''' + tail


def build(he):
    lang, other = ('he','en') if he else ('en','he')
    direction = 'rtl' if he else 'ltr'
    locale, alternate = ('he/','') if he else ('','he/')
    def t(a,b):
        return b if he else a
    def pick(pair):
        return pair[int(he)]
    blog = t("Blog","בלוג")
    brand = t("Stas","סטס")
    title = t("Things I tried","דברים שניסיתי")
    intro = t("Small experiments with agents, games and film.","ניסויים קטנים עם סוכנים, משחקים וקולנוע.")
    root = (docs / locale / "index.html").read_text()
    source = re.search(footer_pattern, root, re.S).group()
    brandmark = re.search('<a class="brand".*?</a>',root).group()
    for route in [locale, locale+'gap/', locale+'about/'] + ([] if he else ['en/']):
        base = '../'*route.count('/')
        local = base+locale
        page = docs / route / 'index.html'
        html = page.read_text()
        html = re.sub(footer_pattern, lambda m: footer(source, base, local, lang), html, flags=re.S)
        link = f'<a class="journal-link" data-count="blog" href="{local}blog/">{blog}</a>'
        if 'class="journal-link"' not in html:
            html = html.replace('<a class="language"',link+'\n      <a class="language"')
        save(page,html)

    def article(post, base, local):
        sections = []
        for line in pick(post['body']).splitlines():
            if line == '[lab]':
                sections.append('<section class="lab">'+lab(post['metric'],he,base+'blog/lab/')+'</section>')
            elif line.strip():
                tag = {'# ':'h2','> ':'blockquote'}.get(line[:2], 'p')
                sections.append('<'+tag+'>'+escape(line if tag=='p' else line[2:])+'</'+tag+'>')
        links = {
            'ranking': [(repo+'blob/main/test/test_context.py',t('Reproduce the test','הקוד של הניסוי'))],
            'remote': [('https://falafel-rush.netlify.app/?tv=1',t('Play Falafel Rush','לשחק בפלאפל בלחץ'))],
            'sound': [(github+'short-film-sfx','Short Film SFX')]+[
              (base+'blog/lab/'+v+'.json', t('Score ','מתכון ')+v.upper()) for v in ('a','b')],
            'handoff': [(local+'gap/',t('Try GAP','לנסות את GAP'))],
            'pricing': [(local+'#examples',t('Watch the 15-second story','לסרטון של 15 שניות'))]
        }
        links = ''.join(f'<a href="{url}">{label}</a>' for url,label in links[post['metric']])
        return '\n'.join(sections) + f'\n<div class="sources">{links}</div>'

    kinds = {'experiment':t("Experiment","ניסוי"),'method':t("Method","שיטה"),'app':t("App","אפליקציה")}
    rss = ET.Element("rss",version="2.0")
    channel = ET.SubElement(rss,"channel")
    for k,v in [('title',title+' · '+brand),('link',origin+locale+'blog/'),('description',intro),('language',lang)]:
        ET.SubElement(channel,k).text=v
    for i, post in enumerate([None]+posts):
        suffix = 'blog/' + (post['slug']+'/' if post else '')
        route = locale+suffix
        base = '../'*route.count('/')
        local = base+locale
        page_title = pick(post['title']) if post else title
        description = pick(post['intro']) if post else intro
        art = 'more/'+(post or posts[0])['image']+'.webp'
        brandlink = re.sub('href="[^"]+"',f'href="{local or "./"}"',brandmark)
        brandlink = re.sub('src="[^"]+"',f'src="{base}pair.svg"',brandlink)
        byline = f'<a class="author" data-count="about" href="{local}about/">{brand}</a>'
        nav = f'<a href="{local}blog/">{blog}</a>' if post else f'<a data-count="about" href="{local}about/">{t("About","אודות")}</a>'
        if post:
            item = ET.SubElement(channel,'item')
            for k,v in [('title',page_title),('link',origin+route),('guid',origin+route),('description',description)]:
                ET.SubElement(item,k).text=v
            nxt = posts[i%len(posts)]
            next_title = escape(pick(nxt['title']))
            content = f'''<article class="story">
  <div class="article-head">
    <div><div class="kicker">{kinds[post["kind"]]} · {byline} · <time datetime="{post["date"]}">{post["date"]}</time></div>
    <h1>{escape(page_title)}</h1></div>
    <img class="print" src="{base}{art}" alt="{escape(pick(post["alt"]))}" width="1120" height="747">
  </div>
  <div class="prose">
{article(post,base,local)}
    <aside>{t("Read next","עוד בבלוג")} <a href="../{nxt["slug"]}/">{next_title}</a></aside>
  </div>
</article>'''
        else:
            cards = []
            for j,entry in enumerate(posts):
                lazy = ' loading="lazy"' if j else ''
                excerpt = '<p>'+escape(pick(entry['intro']))+'</p>' if not j else ''
                cards.append(f'''<a class="dispatch" href="{entry["slug"]}/">
  <img class="print" src="{base}more/{entry["image"]}.webp" alt="{escape(pick(entry["alt"]))}" width="1120" height="747"{lazy}>
  <div><span class="kicker">{kinds[entry["kind"]]}</span><h2>{escape(pick(entry["title"]))}</h2>{excerpt}</div>
</a>''')
            content = f'''<div class="mast"><h1>{title}</h1><span>{t("A blog by","בלוג מאת")} {byline}</span></div>
<div class="dispatches">'''+'\n'.join(cards)+'</div>\n<a class="feed" href="feed.xml">RSS</a>'
        html = f'''<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; script-src 'self'; media-src 'self'; connect-src https://firestore.googleapis.com; style-src 'self'; base-uri 'none'; form-action 'none'">
  <title>{escape(page_title)} · BizCupid</title>
  <meta name="description" content="{escape(description)}">
  <link rel="icon" href="{base}pair.svg">
  <link rel="canonical" href="{origin}{route}">
  <link rel="alternate" hreflang="en" href="{origin}{suffix}">
  <link rel="alternate" hreflang="he" href="{origin}he/{suffix}">
  <link rel="alternate" type="application/rss+xml" title="{title}" href="{local}blog/feed.xml">
  <meta property="og:title" content="{escape(page_title)}">
  <meta property="og:image" content="{origin}{art}">
  <meta property="og:url" content="{origin}{route}">
  <link rel="stylesheet" href="{base}scout.css?v=94">
  <link rel="stylesheet" href="{base}blog/notes.css?v=1">
  <script defer src="{base}metrics.js?v=3"></script>
  <script defer src="{base}blog/notes.js?v=1"></script>
</head>
<body>
  <header class="wrap">
    {brandlink}
    <nav>{nav}<a class="language" lang="{other}" hreflang="{other}" href="{base}{alternate}{suffix}">{t("עברית","English")}</a></nav>
  </header>
  <main class="wrap journal">{content}</main>
  {footer(source,base,local,lang)}
</body>
</html>'''
        save(docs/route/'index.html',html)
    ET.indent(rss)
    save(docs/locale/'blog'/'feed.xml',ET.tostring(rss,encoding='unicode',xml_declaration=True))


if __name__ == '__main__':
    build(False)
    build(True)
