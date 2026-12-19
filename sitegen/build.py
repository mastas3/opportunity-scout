"""Rebuild the public blog, feeds and shared gallery with Python 3.9+.

Running the build twice gives the same files. The home pages are kept by hand and the
build only replaces their footer, the counting diagram in the FAQ and asset versions.

Every saved HTML page also gets a stable data-link="link" + 12 letters [a-p]
on each <a>/<area> with an href (generated link codes are recomputed on every
build). The data-link attribute is reserved for the generator.
The code is sha256("{page}|{area}|{href}|{occurrence}") truncated to 12 hex digits and mapped 0-9a-f -> a-p, where page is the public directory
path ('/', '/he/gap/', ...), area is the innermost enclosing header, nav,
main, footer, aside or article ('body' if none), href is the attribute value
as authored and occurrence counts earlier links with the same page, area and
href. analytics/links.json maps each code to editorial metadata only:
{"area", "destination", "label", "page", "target"}. destination drops queries,
userinfo and non-route fragments. The target hash distinguishes different
editorial destinations even when they share a sanitized display address.
"""
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

from discovery import publish_index
from labs import lab
from play import play_page
import playnotes
from portfolio import featured, groups, human_design, more, shelf as shelf_label
from posts import posts

root_dir = Path(__file__).resolve().parents[1]
docs = root_dir / 'docs'
links_file = root_dir / 'analytics' / 'links.json'
origin = 'https://bizcupid.com/'
github = 'https://github.com/mastas3/'
repo = github + 'opportunity-scout/'
footer_pattern = r'<footer class="studio"(?: id="projects")?>.*?</footer>'
# Bump a number when the matching file changes. finish() applies metrics, scout, orbit
# and css to every page, including the pages kept by hand.
versions = {'metrics': '7', 'scout': '96', 'orbit': '2', 'css': '96', 'notes': '3'}
# Each older post has its own print at docs/blog/prints/{metric}-{lang}.png for social
# cards and a .webp twin for the index and the article.
print_size = (1200, 630)
# These posts keep a working address and stay out of the blog index, the feed and the
# read next links. The counting diagram now lives in the home FAQ.
unlisted = {'counting'}
landmarks = ('header', 'nav', 'main', 'footer', 'aside', 'article')
generated = r'\s+data-link="link[a-p]{12}"'
catalog = {}
# Search Console ownership file for https://bizcupid.com/, served byte for byte. Only this exact
# root path with these exact bytes skips analytics; anything else at that path stops the build.
verification_name = 'googlea196e5a3924fb0e1.html'
verification_bytes = b'google-site-verification: googlea196e5a3924fb0e1.html'


def is_verification(path):
    if path.relative_to(docs).as_posix() != verification_name:
        return False
    if not path.is_symlink() and path.read_bytes() == verification_bytes:
        return True
    raise ValueError(f'{verification_name} does not match the Search Console file. Restore it byte for byte.')


def link_action(page, area, href, occurrence):
    digest = sha256(f'{page}|{area}|{href}|{occurrence}'.encode('utf-8')).hexdigest()[:12]
    return 'link' + digest.translate(str.maketrans('0123456789abcdef', 'abcdefghijklmnop'))


def public_path(path):
    rel = path.relative_to(docs).as_posix()
    if rel == 'index.html' or rel.endswith('/index.html'):
        rel = rel[:-len('index.html')]
    return '/' + rel


def destination(href, page):
    try:
        parts = urlsplit(urljoin(origin.rstrip('/') + page, href.strip()))
        port = parts.port
    except ValueError:
        return ''
    if parts.scheme not in ('http', 'https'):
        return parts.scheme + ':' if parts.scheme else ''
    host = (parts.hostname or '') + (f':{port}' if port else '')
    fragment = '#' + parts.fragment if re.fullmatch(r'/?[A-Za-z][\w-]*', parts.fragment) else ''
    target = parts.path or '/'
    if host != urlsplit(origin).hostname:
        target = f'{parts.scheme}://{host}{target}'
    return target + fragment


class LinkTagger(HTMLParser):
    """Find public links, insert missing data-link codes, keep other bytes."""

    def __init__(self, markup, page):
        super().__init__(convert_charrefs=True)
        self.markup, self.page = markup, page
        self.starts = [0] + [m.end() for m in re.finditer('\n', markup)]
        self.stack, self.seen, self.inserts, self.links = [], {}, [], []
        self.current, self.inert = None, 0
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.start(tag, attrs, True)

    def handle_startendtag(self, tag, attrs):
        self.start(tag, attrs, False)

    def start(self, tag, attrs, opens):
        values = dict(attrs)
        if opens and tag in landmarks:
            self.stack.append(tag)
        if tag == 'img' and self.current and values.get('alt'):
            self.current['alt'].append(values['alt'])
        if opens and tag in ('textarea', 'template'):
            self.inert += 1
        if tag not in ('a', 'area') or values.get('href') is None or self.inert:
            return
        href = values['href']
        area = self.stack[-1] if self.stack else 'body'
        occurrence = self.seen.get((area, href), 0)
        self.seen[(area, href)] = occurrence + 1
        if 'data-link' in values:
            raise ValueError(f'reserved data-link attribute on {self.page}. Remove it and rebuild.')
        action = link_action(self.page, area, href, occurrence)
        raw = self.get_starttag_text()
        line, column = self.getpos()
        offset = self.starts[line - 1] + column
        if self.markup[offset:offset + len(raw)] != raw:
            raise ValueError(f'cannot locate link markup on {self.page}: {raw}')
        end = offset + len(raw) - (2 if not opens and raw.endswith('/>') else 1)
        self.inserts.append((end, f' data-link="{action}"'))
        link = {'action': action, 'area': area, 'href': href, 'text': [], 'alt': [],
                'names': [values.get('aria-label'), values.get('title')]}
        self.links.append(link)
        if opens and tag == 'a':
            self.current = link

    def handle_endtag(self, tag):
        if tag == 'a':
            self.current = None
        if tag in ('textarea', 'template') and self.inert:
            self.inert -= 1
        if tag in self.stack:
            del self.stack[len(self.stack) - 1 - self.stack[::-1].index(tag):]

    def handle_data(self, data):
        if self.current:
            self.current['text'].append(data)

    def output(self):
        html = self.markup
        for end, attribute in sorted(self.inserts, reverse=True):
            html = html[:end] + attribute + html[end:]
        return html


def link_label(link):
    aria, title = link['names']
    for name in (aria, ' '.join(link['text']), title, ' '.join(link['alt'])):
        name = ' '.join((name or '').split())
        if name:
            return name[:80].rstrip()
    return ''


def finish(html, path):
    page = public_path(path)
    # Drop generator-owned codes so every build recomputes them (idempotent, never stale).
    html = re.sub(generated, '', html)
    html = re.sub(r'(src="[^"]*?\b(scout|orbit)\.js\?v=)\d+',
                  lambda m: m.group(1) + versions[m.group(2)], html)
    html = re.sub(r'(href="[^"]*?\bscout\.css\?v=)\d+', lambda m: m.group(1) + versions['css'], html)
    # One tracker even for standalone pages added outside the blog templates.
    loader = r"""<script\b[^>]*\bsrc=["'](?:[./]*)metrics\.js(?:\?v=\d+)?["'][^>]*>\s*</script>"""
    script = f'<script defer src="{"../" * (page.count("/") - 1)}metrics.js?v={versions["metrics"]}"></script>'
    html, count = re.subn(loader, script, html, flags=re.I)
    if count > 1:
        raise ValueError(f'duplicate metrics script on {page}')
    if count == 0:
        closing = re.search(r'</head\s*>|</body\s*>', html, re.I)
        pos = closing.start() if closing else len(html)
        html = html[:pos] + '  ' + script + '\n' + html[pos:]
    tagger = LinkTagger(html, page)
    used = set()
    for link in tagger.links:
        action = link['action']
        if action in used:
            raise ValueError(f'duplicate data-link {action} on {page}')
        used.add(action)
        absolute = urljoin(origin.rstrip('/') + page, link['href'].strip())
        target = sha256(absolute.encode('utf-8')).hexdigest()[:16]
        entry = {'target': target, 'area': link['area'], 'destination': destination(link['href'], page),
                 'label': link_label(link), 'page': page}
        if catalog.setdefault(action, entry) != entry:
            raise ValueError(f'data-link collision {action}: {catalog[action]} vs {entry}')
    return tagger.output()


def save(path, body):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(body.rstrip() + '\n', encoding="utf-8")


def save_links():
    catalog.clear()
    for path in sorted(docs.rglob('*.html')):
        if is_verification(path):
            continue
        html = path.read_text(encoding='utf-8')
        tagged = finish(html, path)
        if tagged != html:
            path.write_text(tagged, encoding='utf-8')
    links_file.parent.mkdir(exist_ok=True, parents=True)
    text = json.dumps(catalog, ensure_ascii=False, indent=2, sort_keys=True)
    links_file.write_text(text + '\n', encoding='utf-8')


def counting_faq(html, he):
    """Show the counting diagram inside the home FAQ answer about counting.

    The answer is the FAQ item marked id="counting". Without that mark, the first item
    whose question mentions counting is used. A second run replaces the earlier copy.
    """
    html = re.sub(r'[ \t]*<!-- counting -->.*?<!-- /counting -->\n?', '', html, flags=re.S)
    faq = re.search(r'<details class="faq"[^>]*>', html)
    if not faq:
        return html
    items, depth, opened = [], 0, None
    for tag in re.compile(r'<details\b[^>]*>|</details>').finditer(html, faq.end()):
        if tag.group() != '</details>':
            if depth == 0:
                opened = tag
            depth += 1
        elif depth == 0:
            break
        else:
            depth -= 1
            if depth == 0:
                items.append((opened, tag.start()))

    def question(item):
        found = re.search(r'<summary>(.*?)</summary>', html[item[0].end():item[1]], re.S)
        return found[1] if found else ''

    marked = [item for item in items if re.search(r'\bid="counting"', item[0].group())]
    named = [item for item in items if re.search(r'\bcount|סופר|ספיר|נספר', question(item), re.I)]
    if not marked and not named:
        raise ValueError('No FAQ answer about counting on the home page. '
                         'Add id="counting" to its <details> and rebuild.')
    end = (marked or named)[0][1]
    line = html.rfind('\n', 0, end) + 1
    figure = lab('counting', he, '').replace('<h2>', '<h3>').replace('</h2>', '</h3>')
    if html[line:end].strip():
        # The closing tag shares a line with the answer. Give the diagram its own lines.
        pad = re.match(r'[ \t]*', html[line:]).group()
        block = f'\n{pad}  <!-- counting -->\n{figure}\n{pad}  <!-- /counting -->\n{pad}'
        return html[:end] + block + html[end:]
    pad = html[line:end]
    block = f'{pad}  <!-- counting -->\n{figure}\n{pad}  <!-- /counting -->\n'
    return html[:line] + block + html[line:]


def footer(source, base, local, lang, full=False):
    """The signature and GAP links stay visible. Every project sits behind one summary
    row that opens in place. full shows the gallery open, as on the About pages.
    """
    h = int(lang == 'he')
    # The home page may hold the older open gallery or the shelf from an earlier build.
    head = re.split(r'<details class="shelf"[^>]*>|<div class="prints">', source, maxsplit=1)[0]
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
            links.append(f'''          <a data-count="{key}" href="{escape(target)}" title="{escape(hint)}">
            <img loading="lazy" decoding="async" src="{base}more/{key}.webp" width="{width}" height="{height}" alt="">
            <strong><bdi>{escape(label)}</bdi></strong>
          </a>''')
        return '\n'.join(links)

    count = len(featured) + len(human_design) + len(more)
    return head + f'''<details class="shelf"{' open' if full else ''}>
        <summary>{shelf_label[h].format(n=count)}</summary>
        <div class="prints">
{prints(featured)}
        </div>
        <section class="hd-collection" aria-labelledby="hd-title">
          <h3 id="hd-title">{groups['human_design'][h]}</h3>
          <div class="prints compact">
{prints(human_design, 256, 171)}
          </div>
        </section>
        <section class="hd-collection" aria-labelledby="tools-title">
          <h3 id="tools-title">{groups['more'][h]}</h3>
          <div class="prints">
{prints(more)}
          </div>
        </section>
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
    intro = t("How to find a marketing partner, test a paid pilot and work with coding agents. Plus experiments with games and film.","איך למצוא שותף לשיווק, לנסות פיילוט בתשלום ולעבוד עם סוכני קוד. וגם ניסויים במשחקים ובקולנוע.")
    root = (docs / locale / "index.html").read_text(encoding='utf-8')
    source = re.sub(generated, '', re.search(footer_pattern, root, re.S).group())
    brandmark = re.sub(generated, '', re.search('<a class="brand".*?</a>',root).group())
    homes = [locale] + ([] if he else ['en/'])
    for route in [locale, locale+'gap/', locale+'about/'] + homes[1:]:
        base = '../'*route.count('/')
        local = base+locale
        page = docs / route / 'index.html'
        html = page.read_text(encoding='utf-8')
        # About frames the whole gallery, so it opens there.
        full = route.endswith('about/')
        html = re.sub(footer_pattern, lambda m: footer(source, base, local, lang, full), html, flags=re.S)
        if route in homes:
            html = counting_faq(html, he)
        link = f'<a class="journal-link" data-count="blog" href="{local}blog/">{blog}</a>'
        if 'class="journal-link"' not in html:
            html = html.replace('<a class="language"',link+'\n      <a class="language"')
        save(page,html)

    play_base = '../../' if he else '../'
    brand_html = re.sub('href="[^"]+"', 'href="../"', brandmark)
    brand_html = re.sub('src="[^"]+"', f'src="{play_base}pair.svg"', brand_html)
    save(docs/locale/'play'/'index.html',
         play_page(he, footer(source, play_base, '../', lang), brand_html, origin))

    def article(post, base, local):
        sections = []
        for line in pick(post['body']).splitlines():
            if line == '[lab]':
                sections.append('<section class="lab">'+lab(post['metric'],he,base+'blog/lab/')+'</section>')
            elif line.strip():
                tag = {'# ':'h2','> ':'blockquote'}.get(line[:2], 'p')
                sections.append('<'+tag+'>'+escape(line if tag=='p' else line[2:])+'</'+tag+'>')
        links = {
            'solo': [(repo+'blob/main/test/test_empty_network.py',t('Reproduce the three runs','לקוד של שלוש ההרצות')),
                     (local+'play/',t('Play Who’s Missing?','למשחק מי חסר פה?'))],
            'counting': [(local+'#community',t('See the live network','לרשת בזמן אמת')),
                         (repo+'blob/main/docs/scout.js',t('See the counting code','לקוד הספירה'))],
            'partner': [
                (local+'#start',t('Try BizCupid with your coding agent','לנסות את BizCupid עם סוכן הקוד')),
                ('../time-saved/',t('Check the price of a pilot','לבדיקת מחיר הפיילוט'))],
            'ranking': [(local+'play/',t('Play Who’s Missing?','למשחק מי חסר פה?')), ('../find-a-marketing-partner/',t('Find a marketing partner','איך למצוא שותף לשיווק')), (repo+'blob/main/test/test_context.py',t('Reproduce the test','הקוד של הניסוי'))],
            'remote': [('https://falafel-rush.netlify.app/?tv=1',t('Play Falafel Rush','לשחק בפלאפל בלחץ'))],
            'sound': [(github+'short-film-sfx','Short Film SFX')]+[
              (base+'blog/lab/'+v+'.json', t('Score ','מתכון ')+v.upper()) for v in ('a','b')],
            'handoff': [(local+'gap/',t('Try GAP','לנסות את GAP'))],
            'pricing': [('../find-a-marketing-partner/',t('Test a partnership','איך לבדוק שותפות')), (local+'#examples',t('Watch the 15-second story','לסרטון של 15 שניות'))]
        }
        links = ''.join(f'<a href="{url}">{label}</a>' for url,label in links[post['metric']])
        return '\n'.join(sections) + f'\n<div class="sources">{links}</div>'

    kinds = {'graphic':t("Infographic","אינפוגרפיקה"),'experiment':t("Experiment","ניסוי"),'method':t("Method","שיטה"),'app':t("App","אפליקציה")}
    rss = ET.Element("rss",version="2.0")
    channel = ET.SubElement(rss,"channel")
    for k,v in [('title',title+' · '+brand),('link',origin+locale+'blog/'),('description',intro),('language',lang)]:
        ET.SubElement(channel,k).text=v
    # The four playable experiments come first in the feed. On the index they follow the lead post.
    for game in playnotes.games:
        route = locale+'blog/'+game['slug']+'/'
        base = '../'*route.count('/')
        brandlink = re.sub('href="[^"]+"',f'href="{base+locale}"',brandmark)
        brandlink = re.sub('src="[^"]+"',f'src="{base}pair.svg"',brandlink)
        save(docs/route/'index.html', playnotes.page(
            game, he, origin, brandlink, footer(source,base,base+locale,lang), versions['metrics'], blog, title))
        item = ET.SubElement(channel,'item')
        for k,v in [('title',pick(game['title'])),('link',origin+route),('guid',origin+route),
                    ('description',pick(game['description']))]:
            ET.SubElement(item,k).text=v
    listed = [post for post in posts if post['metric'] not in unlisted]
    pw, ph = print_size

    def print_art(post, kind):
        return f'blog/prints/{post["metric"]}-{lang}.{kind}'

    def print_alt(post):
        # posts.py may describe a print with cover_alt=(en, he). The title is the fallback.
        if 'cover_alt' in post:
            return pick(post['cover_alt'])
        return t('Cover print for “{}”', 'שער הפוסט ״{}״').format(pick(post['title']))

    def card(base, entry, lead=False):
        # The headline beside the print names the post, so the print stays silent here.
        lazy = '' if lead else ' loading="lazy"'
        excerpt = '<p>'+escape(pick(entry['intro']))+'</p>' if lead else ''
        return f'''<a class="dispatch" href="{entry["slug"]}/">
  <img class="print" src="{base}{print_art(entry, "webp")}" alt="" width="{pw}" height="{ph}" decoding="async"{lazy}>
  <div><span class="kicker">{kinds[entry["kind"]]}</span><h2>{escape(pick(entry["title"]))}</h2>{excerpt}</div>
</a>'''

    for post in [None]+posts:
        suffix = 'blog/' + (post['slug']+'/' if post else '')
        route = locale+suffix
        base = '../'*route.count('/')
        local = base+locale
        page_title = pick(post['title']) if post else title
        search_title = pick(post.get('search', post['title'])) if post else t(
            'Finding partners, paid pilots and coding agents', 'שותפים למיזם, פיילוטים בתשלום וסוכני קוד')
        description = pick(post['intro']) if post else intro
        art = print_art(post or listed[0], 'png')
        art_alt = print_alt(post or listed[0])
        brandlink = re.sub('href="[^"]+"',f'href="{local or "./"}"',brandmark)
        brandlink = re.sub('src="[^"]+"',f'src="{base}pair.svg"',brandlink)
        byline = f'<a class="author" data-count="about" href="{local}about/">{brand}</a>'
        nav = f'<a href="{local}blog/">{blog}</a>' if post else f'<a data-count="about" href="{local}about/">{t("About","אודות")}</a>'
        shelf_css = f'\n  <link rel="stylesheet" href="{base}blog/playnote.css?v={playnotes.assets["playnote"]}">'
        # Primary headline and body faces from scout.css, fetched early so the swap lands before first paint.
        font_preloads = '\n'.join(
            f'  <link rel="preload" href="{base}fonts/{name}.woff2" as="font" type="font/woff2" crossorigin>'
            for name in (('suez-one-hebrew-400-normal', 'assistant-hebrew-wght-normal') if he
                         else ('fraunces-latin-wght-normal', 'dm-sans-latin-wght-normal')))
        if post:
            if post in listed:
                item = ET.SubElement(channel,'item')
                for k,v in [('title',page_title),('link',origin+route),('guid',origin+route),('description',description)]:
                    ET.SubElement(item,k).text=v
                nxt = listed[(listed.index(post)+1)%len(listed)]
            else:
                nxt = listed[0]
            next_title = escape(pick(nxt['title']))
            cover = '' if post['kind']=='graphic' else (
                f'<img class="print" src="{base}{print_art(post, "webp")}" alt="{escape(art_alt)}" width="{pw}" height="{ph}" decoding="async">')
            content = f'''<article class="story{'' if cover else ' graphic'}">
  <div class="article-head">
    <div><div class="kicker">{kinds[post["kind"]]} · {byline} · <time datetime="{post["date"]}">{post["date"]}</time></div>
    <h1>{escape(page_title)}</h1></div>
{cover}
  </div>
  <div class="prose">
{article(post,base,local)}
    <aside>{t("Read next","עוד בבלוג")} <a href="../{nxt["slug"]}/">{next_title}</a></aside>
  </div>
</article>'''
        else:
            # The post that answers a first visitor's doubt leads, above the experiments.
            content = f'''<div class="mast"><h1>{title}</h1><span>{t("A blog by","בלוג מאת")} {byline}</span></div>
<div class="dispatches feature">{card(base, listed[0], True)}</div>
{playnotes.shelf(he, base)}
<div class="dispatches">'''+'\n'.join(card(base, entry) for entry in listed[1:])+'</div>\n<a class="feed" href="feed.xml">RSS</a>'
        html = f'''<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; script-src 'self'; media-src 'self'; connect-src https://firestore.googleapis.com; style-src 'self'; base-uri 'none'; form-action 'none'">
  <title>{escape(search_title)} · BizCupid</title>
  <meta name="description" content="{escape(description)}">
  <link rel="icon" href="{base}pair.svg">
  <link rel="canonical" href="{origin}{route}">
  <link rel="alternate" hreflang="en" href="{origin}{suffix}">
  <link rel="alternate" hreflang="he" href="{origin}he/{suffix}">
  <link rel="alternate" type="application/rss+xml" title="{title}" href="{local}blog/feed.xml">
  <meta property="og:title" content="{escape(page_title)}">
  <meta property="og:image" content="{origin}{art}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="{pw}">
  <meta property="og:image:height" content="{ph}">
  <meta property="og:image:alt" content="{escape(art_alt)}">
  <meta property="og:url" content="{origin}{route}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{origin}{art}">
  <meta name="twitter:image:alt" content="{escape(art_alt)}">
{font_preloads}
  <link rel="stylesheet" href="{base}scout.css?v={versions["css"]}">
  <link rel="stylesheet" href="{base}blog/notes.css?v={versions["notes"]}">{'' if post else shelf_css}
  <script defer src="{base}metrics.js?v={versions["metrics"]}"></script>
  <script defer src="{base}blog/notes.js?v=2"></script>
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
    publish_index(docs, origin)
    save_links()
