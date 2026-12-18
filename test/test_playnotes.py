"""The four playable experiments: contract, copy, page structure, social cards, index shelf and sharing."""
from html.parser import HTMLParser
import importlib.util
from pathlib import Path
import re
import sys
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
SITE = 'https://bizcupid.com/'
CONTRACT = [
    ('bridge', 'who-connects-us', 'Who holds the group together?', 'workbench'),
    ('radius', '600-metres', '600 metres apart. Why no match?', 'workbench'),
    ('memory', 'did-the-agent-forget', 'Did the agent forget?', 'workbench'),
    ('invent', 'accidental-invention', 'Invent something by accident', 'invent'),
]
LANGS = [('en', ''), ('he', 'he/')]
# The post that leads the blog index, and the one that keeps its address without a listing.
LEAD = 'empty-network'
UNLISTED = 'three-agents'


def load_playnotes():
    spec = importlib.util.spec_from_file_location('playnotes_under_test', ROOT / 'sitegen' / 'playnotes.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Page(HTMLParser):
    """Collect the pieces of a page the tests reason about, in document order."""

    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.markup = markup
        self.meta, self.links, self.scripts, self.styles = {}, [], [], []
        self.order, self.anchors, self.h1, self.ids = [], [], [], []
        self.workbench_children, self.inline_scripts = [], []
        self.depth_in_workbench, self.in_script, self.in_h1 = 0, False, False
        self.html = {}
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.html = a
        if 'id' in a:
            self.ids.append(a['id'])
        if 'style' in a:
            raise AssertionError('inline style attribute on <%s>' % tag)
        if any(k.startswith('on') for k in a):
            raise AssertionError('inline event handler on <%s>' % tag)
        if tag == 'meta':
            self.meta[a.get('property') or a.get('name') or a.get('http-equiv')] = a.get('content')
        elif tag == 'link':
            self.links.append(a)
            if a.get('rel') == 'stylesheet':
                self.styles.append(a['href'])
        elif tag == 'script':
            if a.get('src'):
                self.scripts.append(a)
            elif a.get('type') != 'application/ld+json':
                self.inline_scripts.append(a)
        elif tag == 'a' and 'href' in a:
            self.anchors.append(a)
        elif tag == 'h1':
            self.in_h1 = True
            self.h1.append('')
        classes = a.get('class', '').split()
        for name in ('play-intro', 'play-share', 'play-after', 'play-shelf', 'dispatches'):
            if name in classes:
                self.order.append(name)
        if a.get('id') == 'workbench':
            self.order.append('workbench')
            self.workbench = a
            self.depth_in_workbench = 1
        elif self.depth_in_workbench:
            if self.depth_in_workbench == 1:
                self.workbench_children.append(tag)
            self.depth_in_workbench += 1

    def handle_endtag(self, tag):
        if tag == 'h1':
            self.in_h1 = False
        if self.depth_in_workbench:
            self.depth_in_workbench -= 1

    def handle_data(self, data):
        if self.in_h1:
            self.h1[-1] += data
        if self.depth_in_workbench == 1 and data.strip():
            self.workbench_children.append('#text')


def png_size(path):
    data = path.read_bytes()[:24]
    assert data[:8] == b'\x89PNG\r\n\x1a\n' and data[12:16] == b'IHDR', path
    return int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')


def webp_size(path):
    data = path.read_bytes()[:30]
    assert data[:4] == b'RIFF' and data[8:12] == b'WEBP', path
    kind = data[12:16]
    if kind == b'VP8 ':
        return (int.from_bytes(data[26:28], 'little') & 0x3fff, int.from_bytes(data[28:30], 'little') & 0x3fff)
    if kind == b'VP8L':
        bits = int.from_bytes(data[21:25], 'little')
        return (bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1
    if kind == b'VP8X':
        return int.from_bytes(data[24:27], 'little') + 1, int.from_bytes(data[27:30], 'little') + 1
    raise AssertionError(f'unknown WebP chunk {kind!r} in {path}')


def read(lang_prefix, slug):
    return (DOCS / lang_prefix / 'blog' / slug / 'index.html').read_text(encoding='utf8')


class ContractAndCopyTests(unittest.TestCase):
    """Checks on the generator data. These run without a rebuild."""

    @classmethod
    def setUpClass(cls):
        cls.p = load_playnotes()

    def strings(self):
        for game in self.p.games:
            for key in ('title', 'search', 'intro', 'description', 'fallback', 'after_title', 'after', 'label', 'cover_alt'):
                yield game['code'] + '.' + key, game[key]
            yield game['code'] + '.link', tuple(game['link'][1:])
        for key, pair in self.p.words.items():
            yield 'words.' + key, pair

    def test_exact_codes_slugs_titles_and_scripts(self):
        self.assertEqual([(g['code'], g['slug'], g['title'][0], g['script']) for g in self.p.games], CONTRACT)
        for game in self.p.games:
            self.assertTrue(game['title'][1].strip(), game['code'])
        self.assertEqual(self.p.date, '2026-12-18')
        self.assertEqual(self.p.cover_size, (1200, 630))
        self.assertEqual(self.p.cover('invent', 'he'), 'blog/covers/invent-he.png')
        self.assertEqual(self.p.poster_size, (600, 315))
        self.assertEqual(self.p.poster('invent', 'he'), 'blog/covers/invent-he.webp')

    def test_cover_alt_describes_the_art_without_answers(self):
        alt = {g['code']: g['cover_alt'] for g in self.p.games}
        for part in ('person', 'suspension bridge', 'two groups'):
            self.assertIn(part, alt['bridge'][0])
        for part in ('bakery', 'camera', 'search circle', 'overlapping'):
            self.assertIn(part, alt['radius'][0])
        for part in ('cake', 'receipt', 'magnifying glass', 'missing detail'):
            self.assertIn(part, alt['memory'][0])
        for part in ('two', 'dog owners', 'care homes'):
            self.assertIn(part, alt['invent'][0])
        for part in ('גשר תלוי', 'שתי קבוצות'):
            self.assertIn(part, alt['bridge'][1])
        for part in ('מאפייה', 'מצלמה', 'מעגל חיפוש', 'חופפים'):
            self.assertIn(part, alt['radius'][1])
        for part in ('עוגה', 'פתק הזמנה', 'זכוכית מגדלת', 'חסר'):
            self.assertIn(part, alt['memory'][1])
        for part in ('בעלי כלבים', 'בתי אבות'):
            self.assertIn(part, alt['invent'][1])
        for code, pair in alt.items():
            for text in pair:
                self.assertNotRegex(text, r'\bSam\b|only two|רק שניים|at least|לפחות|600|16:20|4:20|pickup|איסוף', code)
                self.assertLessEqual(len(text), 160, code)

    def test_prose_follows_the_voice_rules(self):
        for name, pair in self.strings():
            self.assertEqual(len(pair), 2, name)
            for text in pair:
                with self.subTest(name=name, text=text):
                    self.assertTrue(text.strip())
                    self.assertNotIn(';', text)
                    self.assertNotRegex(re.sub(r'\d:\d', '', text), ':')
                    self.assertNotRegex(text, '[\u2013\u2014]| -- ')
                    self.assertNotRegex(text, r'(?i)\bnot\b[^.?!]*\bbut\b')
                    self.assertNotRegex(text, r'\bלא\b[^.?!]*\bאלא\b')
            self.assertRegex(pair[1], '[\u0590-\u05ff]|BizCupid|JavaScript', name)

    def test_intros_say_how_to_play_in_a_few_words(self):
        intro = {g['code']: g['intro'][0] for g in self.p.games}
        hebrew = {g['code']: g['intro'][1] for g in self.p.games}
        self.assertIn('know each other', intro['bridge'])
        self.assertRegex(intro['bridge'], r'Tap .*remove')
        for part in ('baker', 'photographer', '600 metres', '400 metres'):
            self.assertIn(part, intro['radius'])
        for part in ('afternoon shift', 'cake', 'order slip'):
            self.assertIn(part, intro['memory'])
        for part in ('two problems', 'one offer'):
            self.assertIn(part, intro['invent'])
        self.assertIn('מכירים', hebrew['bridge'])
        self.assertIn('הקישו', hebrew['bridge'])
        for part in ('צלם', '600', '400'):
            self.assertIn(part, hebrew['radius'])
        for part in ('משמרת צהריים', 'עוגה', 'פתק ההזמנה'):
            self.assertIn(part, hebrew['memory'])
        for part in ('שתי בעיות', 'הצעה אחת'):
            self.assertIn(part, hebrew['invent'])
        for game in self.p.games:
            for text in game['intro']:
                self.assertLessEqual(len(text), 190, game['code'])
            for text in game['after']:
                self.assertLessEqual(len(text), 200, game['code'])

    def test_intros_keep_the_surprise_for_the_game(self):
        bridge, radius, memory = (self.p.games[i]['intro'] for i in range(3))
        for text in bridge:
            self.assertNotRegex(text, r'\bSam\b|only two|רק שניים')
        for text in radius:
            self.assertNotRegex(text, 'at least|לפחות|touch|נוגע')
        for text in memory:
            self.assertNotRegex(text, '16:20|4:20')


class GeneratedPageTests(unittest.TestCase):
    """Checks on the published HTML after a rebuild."""

    @classmethod
    def setUpClass(cls):
        cls.p = load_playnotes()

    def pages(self):
        for code, slug, _, script in CONTRACT:
            for lang, prefix in LANGS:
                yield code, slug, script, lang, prefix, read(prefix, slug)

    def test_each_page_is_an_intro_then_the_workbench(self):
        for code, slug, script, lang, prefix, markup in self.pages():
            with self.subTest(code=code, lang=lang):
                page = Page(markup)
                self.assertEqual(page.html.get('lang'), lang)
                self.assertEqual(page.html.get('dir'), 'rtl' if lang == 'he' else 'ltr')
                self.assertEqual(markup.count(f'<article class="playnote" data-game="{code}">'), 1)
                self.assertEqual(len(page.h1), 1)
                self.assertEqual(page.order, ['play-intro', 'workbench', 'play-share', 'play-after'])
                self.assertEqual(page.workbench.get('data-game'), code)
                self.assertEqual(page.workbench_children, ['noscript'])
                intro = markup.split('class="play-intro"')[1].split('id="workbench"')[0]
                self.assertIn('class="kicker"', intro)
                self.assertIn('class="author"', intro)
                self.assertIn('<time datetime="2026-12-18">', intro)
                self.assertEqual(intro.count('class="play-lede"'), 1)
                self.assertNotIn('<img', intro)
                self.assertEqual(len(page.ids), len(set(page.ids)))

    def test_scripts_styles_and_policy(self):
        for code, slug, script, lang, prefix, markup in self.pages():
            with self.subTest(code=code, lang=lang):
                page = Page(markup)
                base = '../../../' if prefix else '../../'
                policy = page.meta['Content-Security-Policy']
                self.assertIn("script-src 'self'", policy)
                self.assertIn("style-src 'self'", policy)
                self.assertNotIn('unsafe', policy)
                self.assertEqual(page.inline_scripts, [])
                sources = [s['src'].split('?')[0] for s in page.scripts]
                self.assertEqual(sources, [base + 'metrics.js', base + f'blog/{script}.js', base + 'blog/share.js'])
                self.assertTrue(all('defer' in s and s.get('type') is None for s in page.scripts))
                other = 'invent' if script == 'workbench' else 'workbench'
                self.assertNotIn(f'blog/{other}.js', markup)
                styles = [s.split('?')[0] for s in page.styles]
                self.assertEqual(styles, [base + 'scout.css', base + 'blog/playnote.css', base + 'blog/workbench.css'])
                for anchor in page.anchors:
                    self.assertNotRegex(anchor['href'], r'^(?!https?://|\.|#|/)|^http://|localhost|file:')

    def test_social_cards_use_the_exact_cover(self):
        descriptions = set()
        for code, slug, script, lang, prefix, markup in self.pages():
            with self.subTest(code=code, lang=lang):
                meta = Page(markup).meta
                image = f'{SITE}blog/covers/{code}-{lang}.png'
                url = f'{SITE}{prefix}blog/{slug}/'
                self.assertEqual(meta['og:image'], image)
                self.assertEqual(meta['twitter:image'], image)
                self.assertEqual((meta['og:image:width'], meta['og:image:height']), ('1200', '630'))
                self.assertEqual(meta['og:image:type'], 'image/png')
                game = next(g for g in self.p.games if g['code'] == code)
                self.assertEqual(meta['og:image:alt'], game['cover_alt'][int(lang == 'he')])
                self.assertEqual(meta['twitter:image:alt'], meta['og:image:alt'])
                self.assertNotIn('.webp', meta['og:image'] + meta['twitter:image'])
                self.assertEqual(meta['twitter:card'], 'summary_large_image')
                self.assertEqual(meta['og:url'], url)
                self.assertEqual(meta['og:description'], meta['description'])
                self.assertEqual(meta['og:type'], 'article')
                self.assertEqual(markup.count('property="og:description"'), 1)
                self.assertEqual(markup.count('name="twitter:card"'), 1)
                self.assertIn(f'<link rel="canonical" href="{url}">', markup)
                self.assertIn('"@type":"BlogPosting"', markup)
                descriptions.add(meta['description'])
        self.assertEqual(len(descriptions), 8)

    def test_cover_files_exist_at_both_sizes(self):
        for code, _, _, _ in CONTRACT:
            for lang, _ in LANGS:
                with self.subTest(code=code, lang=lang):
                    self.assertEqual(png_size(DOCS / 'blog' / 'covers' / f'{code}-{lang}.png'), (1200, 630))
                    self.assertEqual(webp_size(DOCS / 'blog' / 'covers' / f'{code}-{lang}.webp'), (600, 315))

    def test_share_row_and_fallbacks(self):
        for code, slug, script, lang, prefix, markup in self.pages():
            with self.subTest(code=code, lang=lang):
                url = f'{SITE}{prefix}blog/{slug}/'
                row = markup.split('class="play-share"')[1].split('class="play-after"')[0]
                for ident in ('share-lab', 'copy-lab', 'share-status', 'share-url'):
                    self.assertEqual(markup.count(f'id="{ident}"'), 1, ident)
                self.assertIn(f'data-url="{url}"', row)
                self.assertRegex(row, r'<button type="button" id="share-lab" hidden><svg')
                self.assertRegex(row, r'<button type="button" id="copy-lab" hidden><svg')
                self.assertIn('id="share-status" role="status"', row)
                self.assertRegex(row, r'<input[^>]*id="share-url"[^>]*readonly hidden aria-label="[^"]+" value="' + re.escape(url) + '"')
                self.assertIn(f'<noscript><p class="play-share-url" dir="ltr">{url}</p></noscript>', row)
                self.assertNotIn('#pair=', markup)
                self.assertNotRegex(row, r'facebook|twitter\.com|x\.com|whatsapp|linkedin')

    def test_the_four_pages_form_a_loop_and_link_sparingly(self):
        slugs = [slug for _, slug, _, _ in CONTRACT]
        for code, slug, script, lang, prefix, markup in self.pages():
            with self.subTest(code=code, lang=lang):
                after = markup.split('class="play-after"')[1].split('</article>')[0]
                nxt = slugs[(slugs.index(slug) + 1) % 4]
                self.assertRegex(after, f'<a class="play-next" data-game="[a-z]+" href="../{nxt}/"')
                for other in slugs:
                    if other != slug:
                        self.assertIn(f'href="../{other}/"', after)
                self.assertIn('aria-current="page"', after)
                self.assertIn('blog/covers/', after)
                self.assertIn('loading="lazy"', after)
                base = '../../../' if prefix else '../../'
                nxt_code = CONTRACT[(slugs.index(slug) + 1) % 4][0]
                thumb = f'blog/covers/{nxt_code}-{lang}.webp'
                self.assertIn(f'<img src="{base}{thumb}" width="600" height="315" alt=""', after)
                self.assertNotIn('.png', after)
                self.assertTrue((DOCS / thumb).is_file(), thumb)
                self.assertEqual(after.count('class="play-related"'), 1)
                local = re.findall(r'class="play-related"><a href="([^"]+)"', after)[0]
                self.assertTrue(local.startswith('../') and '://' not in local, local)
                other = '' if lang == 'he' else 'he/'
                self.assertRegex(markup, f'<a class="language" lang="[a-z]+" hreflang="[a-z]+" href="(../)+{other}blog/{slug}/"')

    def test_blog_indexes_lead_with_one_post_then_the_four_together(self):
        for lang, prefix in LANGS:
            with self.subTest(lang=lang):
                markup = (DOCS / prefix / 'blog' / 'index.html').read_text(encoding='utf8')
                page = Page(markup)
                # One lead post, the four experiments in one block, then the older notes.
                self.assertEqual(page.order, ['dispatches', 'play-shelf', 'dispatches'])
                self.assertEqual(markup.count('class="play-shelf"'), 1)
                self.assertEqual(markup.count('class="dispatches feature"'), 1)
                lead = markup.split('class="dispatches feature"')[1].split('class="play-shelf"')[0]
                self.assertEqual(re.findall(r'<a class="dispatch" href="([a-z0-9-]+)/"', lead), [LEAD])
                self.assertEqual(lead.count('<h2>'), 1)
                self.assertRegex(lead, r'</h2><p>[^<]+</p>')
                self.assertNotIn('loading="lazy"', lead)
                self.assertNotIn('play-card', lead)
                older = markup.split('<div class="dispatches">')[1].split('</main>')[0]
                rest = re.findall(r'<a class="dispatch" href="([a-z0-9-]+)/"', older)
                self.assertEqual(len(rest), 6)
                self.assertEqual(len(set(rest) | {LEAD}), 7)
                self.assertNotIn('play-card', older)
                slugs = {slug for _, slug, _, _ in CONTRACT}
                self.assertFalse(slugs & set(rest + [LEAD]))
                for slug in rest + [LEAD]:
                    self.assertNotIn('<article class="playnote"', read(prefix, slug), slug)
                self.assertNotIn(UNLISTED, markup)
                shelf = markup.split('class="play-shelf"')[1].split('class="dispatches"')[0]
                cards = re.findall(r'<a class="play-card" href="([a-z0-9-]+)/" data-game="([a-z]+)"', shelf)
                self.assertEqual(cards, [(slug, code) for code, slug, _, _ in CONTRACT])
                base = '../../' if prefix else '../'
                for code, _, _, _ in CONTRACT:
                    self.assertIn(f'src="{base}blog/covers/{code}-{lang}.webp" width="600" height="315"', shelf)
                    self.assertTrue((DOCS / 'blog' / 'covers' / f'{code}-{lang}.webp').is_file(), code)
                self.assertNotIn('.png', shelf)
                self.assertEqual(shelf.count('class="play-cue"'), 4)
                self.assertEqual(shelf.count('<h3>'), 4)
                self.assertIn('blog/playnote.css?v=', markup)
                self.assertNotIn('workbench.js', markup)
                ld = re.search(r'"itemListElement":\[(.*?)\]\}', markup).group(1)
                urls = re.findall(r'"url":"([^"]+)"', ld)
                # Search metadata follows the order a reader sees.
                self.assertEqual(urls[0], f'{SITE}{prefix}blog/{LEAD}/')
                self.assertEqual(urls[1:5], [f'{SITE}{prefix}blog/{slug}/' for _, slug, _, _ in CONTRACT])
                self.assertEqual(urls[5:], [f'{SITE}{prefix}blog/{slug}/' for slug in rest])
                self.assertEqual(len(urls), 4 + markup.count('class="dispatch"'))
                self.assertEqual(len(urls), 11)
                for code, slug, _, _ in CONTRACT:
                    title = Page(read(prefix, slug)).h1[0]
                    self.assertIn(f'<h3>{title}</h3>', shelf)

    def test_feeds_list_the_experiments(self):
        for lang, prefix in LANGS:
            links = [i.findtext('link') for i in ElementTree.parse(DOCS / prefix / 'blog' / 'feed.xml').findall('channel/item')]
            four = [f'{SITE}{prefix}blog/{slug}/' for _, slug, _, _ in CONTRACT]
            lead = f'{SITE}{prefix}blog/{LEAD}/'
            self.assertEqual(len(links), len(set(links)))
            self.assertEqual(len(links), 11)
            # The four stay together in play order and the lead post comes before every older note.
            start = links.index(four[0])
            self.assertEqual(links[start:start + 4], four)
            self.assertIn(start, (0, 1))
            self.assertEqual([link for link in links if link not in four][0], lead)
            self.assertNotIn(f'{SITE}{prefix}blog/{UNLISTED}/', links)

    def test_unlisted_post_stays_out_of_the_experiment_pages(self):
        for code, slug, script, lang, prefix, markup in self.pages():
            self.assertNotIn(UNLISTED, markup, (code, lang))
        for _, prefix in LANGS:
            self.assertTrue((DOCS / prefix / 'blog' / UNLISTED / 'index.html').is_file())

    def test_sitemap_lists_both_languages(self):
        sitemap = (DOCS / 'sitemap.xml').read_text(encoding='utf8')
        for _, slug, _, _ in CONTRACT:
            for _, prefix in LANGS:
                self.assertIn(f'<loc>{SITE}{prefix}blog/{slug}/</loc>', sitemap)


class ShareScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = (DOCS / 'blog' / 'share.js').read_text(encoding='utf8')
        cls.css = (DOCS / 'blog' / 'playnote.css').read_text(encoding='utf8')

    def test_native_share_and_copy_with_manual_fallback(self):
        js = self.js
        for token in ('share-lab', 'copy-lab', 'share-status', 'share-url',
                      'navigator.share', 'navigator.canShare', 'navigator.clipboard', 'writeText', '.select()',
                      'AbortError', "lang === 'he'"):
            self.assertIn(token, js, token)
        # Cancelling the share sheet returns before any copy or fallback.
        abort = js.split("'AbortError'")[1].split('\n')[0]
        self.assertIn('return', abort)
        self.assertNotIn('writeText', abort)

    def test_only_canonical_and_a_validated_pair_are_shared(self):
        js = self.js
        self.assertIn('dataset.pair', js)
        self.assertIn("'#pair='", js)
        self.assertIn("/^[a-z]{1,32}\\.[a-z]{1,32}$/", js)
        self.assertIn("dataset.game !== 'invent'", js)
        self.assertIn('parsed.origin + parsed.pathname', js)
        for banned in ('location.search', 'location.href', 'location.hash', 'document.URL', 'innerHTML',
                       'replaceState', 'pushState', 'localStorage', 'sessionStorage', 'fetch(', 'eval(',
                       'window.open', 'facebook', 'twitter', 'whatsapp'):
            self.assertNotIn(banned, js, banned)
        self.assertEqual(set(re.findall(r'https?://[^\s\'"`]+', js)), {'https://bizcupid.com/'})

    def test_layout_rules(self):
        css = self.css
        self.assertIn('max-width:850px', css)
        self.assertIn('#workbench{display:block;width:100%', css)
        self.assertIn('prefers-reduced-motion:reduce', css)
        self.assertIn(':root[dir=rtl]', css)
        self.assertNotRegex(css, r'@import|url\(|https?:')
        for code in ('bridge', 'radius', 'memory', 'invent'):
            self.assertIn(f'[data-game={code}]', css)


if __name__ == '__main__':
    sys.exit(unittest.main())
