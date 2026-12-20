"""Static release checks for both blog editions and every shared gallery."""
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
SITE = 'https://bizcupid.com/'
# Kept at its old address and left out of the blog index, the feeds and read next links.
UNLISTED = 'three-agents'
HOMES = ('index.html', 'en/index.html', 'he/index.html')
PROJECTS = 15
PRINT = re.compile(r'blog/prints/([a-z]+)-(en|he)\.(png|webp)')
OLD_ART = re.compile(r'\bmore/[a-z0-9-]+\.(?:webp|png|jpe?g)')


class Links(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.refs = []
        self.ids = []
        self.feed(file.read_text(encoding='utf8'))

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('src', 'poster', 'href') and value:
                self.refs.append(urlsplit(value))
            if key == 'id':
                self.ids.append(value)


def png_size(path):
    data = path.read_bytes()[:24]
    assert data[:8] == b'\x89PNG\r\n\x1a\n' and data[12:16] == b'IHDR', path
    return int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')


def is_webp(path):
    data = path.read_bytes()[:12]
    return data[:4] == b'RIFF' and data[8:12] == b'WEBP'


def destinations(he):
    locale = 'he' if he else 'en'
    return [
        'https://pardes.studio/', 'https://pardes.studio/#/portrait',
        f'https://stasmaksin.netlify.app/{locale}/',
        f'https://stasmaksin.netlify.app/{locale}/learn/',
        'https://bodygraph-taupe.vercel.app/', 'https://2027prophecy.com/',
        'https://hd20270215.netlify.app/' + ('he/' if he else ''),
        'https://2027prophecy.com/radar/',
        'https://github.com/mastas3/portable-intention',
        'https://github.com/mastas3/short-film-director',
        'https://github.com/mastas3/short-film-sfx',
        'https://github.com/mastas3/nano-banana-character-bible',
        'https://falafel-rush.netlify.app/',
        'https://hidden-village-tycoon.netlify.app/',
        'https://playa-the-space-between.netlify.app/',
    ]


def older_posts():
    """Every blog page that is neither an index nor a playable experiment."""
    for prefix, lang in [('', 'en'), ('he/', 'he')]:
        for page in sorted((DOCS / prefix / 'blog').glob('*/index.html')):
            markup = page.read_text(encoding='utf8')
            if '<article class="playnote"' not in markup:
                yield lang, page, markup


class PageTests(unittest.TestCase):
    def test_local_links_and_unique_ids(self):
        pages = list(DOCS.rglob('index.html'))
        self.assertGreaterEqual(len(pages), 35)
        for page in pages:
            markup = page.read_text(encoding='utf8')
            self.assertEqual(markup.count('<footer'), 1, page)
            footer = markup.split('<footer class="studio" id="projects">')[1].split('</footer>')[0]
            # One native shelf holds every project. Nothing else on the page repeats it.
            self.assertNotIn('class="workshop"', markup, page)
            self.assertEqual(markup.count('class="shelf"'), 1, page)
            opening = re.findall(r'<details class="shelf"[^>]*>', footer)
            about = page.parent.name == 'about'
            self.assertEqual(opening, ['<details class="shelf" open>' if about else '<details class="shelf">'], page)
            visible, rest = footer.split(opening[0])
            shelf, end = rest.split('<div class="studio-end">')
            he = page.relative_to(DOCS).parts[0] == 'he'
            # The signature and both GAP links stay in view above the closed shelf.
            self.assertIn('class="signature"', visible, page)
            # Relative links are resolved against the page address, then compared exactly:
            # same site, the page's own language, the right page and the right fragment.
            folder = page.parent.relative_to(DOCS).as_posix()
            here = SITE + ('' if folder == '.' else folder + '/')
            for name, target in [('who', 'about/'), ('work', 'gap/#start'), ('guide', 'gap/#gap')]:
                found = re.findall(f'<a class="{name}"[^>]+href="([^"]+)"', visible)
                self.assertEqual(len(found), 1, (page, name))
                wanted = urlsplit(SITE + ('he/' if he else '') + target)
                got = urlsplit(urljoin(here, found[0]))
                self.assertEqual(
                    (got.scheme, got.netloc, got.path, got.query, got.fragment),
                    (wanted.scheme, wanted.netloc, wanted.path, '', wanted.fragment),
                    (page, found[0]))
            self.assertNotIn('<img', visible, page)
            self.assertNotIn('<details', visible, page)
            # The shelf opens in place with a summary and keeps every project link.
            self.assertTrue(shelf.lstrip().startswith(
                f'<summary>{"פרויקטים נבחרים" if he else "Selected projects"}</summary>'), page)
            self.assertTrue(shelf.rstrip().endswith('</details>'), page)
            self.assertEqual(shelf.count('<details'), 0, page)
            self.assertEqual(shelf.count('</details>'), 1, page)
            self.assertEqual(shelf.count('<summary>'), 1, page)
            self.assertEqual(shelf.count('<a '), PROJECTS, page)
            self.assertEqual(shelf.count('<img '), PROJECTS, page)
            self.assertEqual(shelf.count('loading="lazy"'), PROJECTS, page)
            self.assertEqual(shelf.count(' alt=""'), PROJECTS, page)
            self.assertEqual(shelf.count('<strong><bdi>'), PROJECTS, page)
            keys = re.findall(r'<a data-count="([a-z]+)" href="[^"]+" title="[^"]+"', shelf)
            self.assertEqual(len(keys), PROJECTS, page)
            self.assertEqual(len(set(keys)), PROJECTS, page)
            self.assertEqual(re.findall(r'<a data-count="[a-z]+" href="([^"]+)"', shelf), destinations(he), page)
            self.assertEqual(shelf.count('aria-labelledby="hd-title"'), 1, page)
            self.assertEqual(shelf.count('aria-labelledby="tools-title"'), 1, page)
            # Analytics consent stays outside the shelf, reachable without opening it.
            self.assertEqual(end.count('id="counts-toggle"'), 1, page)
            self.assertEqual(end.count('id="counts-choice"'), 1, page)
            links = Links(page)
            self.assertEqual(len(links.ids), len(set(links.ids)), page)
            for link in links.refs:
                if link.netloc or link.scheme:
                    continue
                path = page.parent / link.path if link.path else page
                if path.is_dir():
                    path = path / 'index.html'
                self.assertTrue(path.is_file(), (page, link.geturl()))
                if link.fragment:
                    self.assertIn(link.fragment, Links(path).ids, (page, link.geturl()))

    def test_rss_and_editions(self):
        for prefix, lang in [('', 'en'), ('he/', 'he')]:
            directory = DOCS / prefix / 'blog'
            feed = ElementTree.parse(directory / 'feed.xml')
            self.assertEqual(feed.findtext('channel/language'), lang)
            posts = feed.findall('channel/item')
            self.assertGreaterEqual(len(posts), 5)
            urls = [item.findtext('link') for item in posts]
            self.assertEqual(len(urls), len(set(urls)))
            # Every post page is in the feed except the one that keeps only its address.
            published = {f'{SITE}{prefix}blog/{page.parent.name}/' for page in directory.glob('*/index.html')}
            hidden = f'{SITE}{prefix}blog/{UNLISTED}/'
            self.assertIn(hidden, published)
            self.assertCountEqual(urls, published - {hidden})
            self.assertEqual(len(urls), 11)
            for url in urls + [hidden]:
                path = urlsplit(url).path.lstrip('/')
                self.assertTrue(path.startswith(prefix + 'blog/'))
                page = (DOCS / path / 'index.html').read_text(encoding='utf8')
                self.assertIn('rel="canonical" href="' + url + '"', page)
                if '<article class="playnote"' in page:
                    # Playable experiments carry a game mount and share row in place of a lab block.
                    self.assertEqual(page.count('<div id="workbench" data-game="'), 1)
                    self.assertEqual(page.count('id="share-status"'), 1)
                else:
                    self.assertIn('class="lab"', page)
                self.assertIn('media-src \'self\'', page)
                self.assertEqual(page.count('id="counts-toggle"'), 1)
                self.assertNotIn('autoplay', page)

    def test_unlisted_post_keeps_its_page_and_leaves_every_list(self):
        for prefix, lang in [('', 'en'), ('he/', 'he')]:
            page = DOCS / prefix / 'blog' / UNLISTED / 'index.html'
            markup = page.read_text(encoding='utf8')
            self.assertIn(f'<html lang="{lang}"', markup)
            self.assertIn(f'<link rel="canonical" href="{SITE}{prefix}blog/{UNLISTED}/">', markup)
            self.assertEqual(markup.count('<figure class="diagram">'), 1)
            self.assertRegex(markup, r'<aside>[^<]+<a href="\.\./empty-network/"')
            other = 'he/' if lang == 'en' else ''
            self.assertRegex(markup, f'<a class="language"[^>]+href="(../)+{other}blog/{UNLISTED}/"')
        for page in DOCS.rglob('index.html'):
            if page.parent.name == UNLISTED:
                continue
            for link in Links(page).refs:
                self.assertNotIn(UNLISTED, link.geturl(), page)
        for prefix in ('', 'he/'):
            self.assertNotIn(UNLISTED, (DOCS / prefix / 'blog' / 'feed.xml').read_text(encoding='utf8'))

    def test_counting_diagram_sits_once_in_each_home_faq(self):
        for home in HOMES:
            with self.subTest(home=home):
                markup = (DOCS / home).read_text(encoding='utf8')
                he = home.startswith('he/')
                self.assertEqual(markup.count('<figure class="diagram">'), 1)
                self.assertEqual(markup.count('<!-- counting -->'), 1)
                self.assertEqual(markup.count('<!-- /counting -->'), 1)
                self.assertEqual(markup.count('<details class="faq"'), 1)
                faq = markup.index('<details class="faq"')
                start, stop = markup.index('<!-- counting -->'), markup.index('<!-- /counting -->')
                figure = markup.index('<figure class="diagram">')
                self.assertTrue(faq < start < figure < stop < markup.index('</main>'))
                block = markup[start:stop]
                self.assertTrue(block.rstrip().endswith('</figure>'))
                # The diagram belongs to the answer about counting, inside that FAQ item.
                item = markup[markup.rindex('<details', 0, start):start]
                self.assertNotIn('</details>', item)
                self.assertRegex(item, r'(?i)id="counting"|<summary>[^<]*(count|סופר|ספיר|נספר)')
                self.assertRegex(markup[stop:], r'^<!-- /counting -->\s*</details>')
                # Names are selectable text under FAQ level headings, in the page language.
                self.assertNotIn('<h2', block)
                self.assertEqual(re.findall(r'<h3>([^<]+)</h3>', block), ['נועה', 'דן'] if he else ['Noa', 'Dan'])
                self.assertEqual(block.count('<figcaption>'), 1)
                self.assertEqual(re.findall(r'<p><strong>(\d+)</strong>', block), ['1', '2'])
                self.assertEqual(block.count('aria-hidden="true"'), 2)
                self.assertNotRegex(block, r'<img|<a |<script|style=')
                self.assertEqual(bool(re.search('[\u0590-\u05ff]', block)), he)
        for page in DOCS.rglob('index.html'):
            rel = page.relative_to(DOCS).as_posix()
            expected = 1 if rel in HOMES or page.parent.name == UNLISTED else 0
            self.assertEqual(page.read_text(encoding='utf8').count('class="diagram"'), expected, rel)

    def test_older_posts_have_their_own_localized_prints(self):
        seen, stems = {}, {}
        for lang, page, markup in older_posts():
            with self.subTest(page=page.relative_to(DOCS).as_posix()):
                slug = page.parent.name
                images = re.findall(r'<meta property="og:image" content="([^"]+)">', markup)
                self.assertEqual(len(images), 1)
                match = re.fullmatch(re.escape(SITE) + PRINT.pattern, images[0])
                self.assertIsNotNone(match, images[0])
                stem, art_lang, kind = match.groups()
                # Social cards need the PNG in the page language.
                self.assertEqual((art_lang, kind), (lang, 'png'))
                self.assertNotIn(images[0], seen, (slug, seen.get(images[0])))
                seen[images[0]] = page
                # Both editions of a post share one print name.
                self.assertEqual(stems.setdefault(slug, stem), stem)
                png = DOCS / 'blog' / 'prints' / f'{stem}-{lang}.png'
                webp = png.with_suffix('.webp')
                self.assertTrue(png.is_file(), png)
                self.assertTrue(webp.is_file(), webp)
                self.assertEqual(png_size(png), (1200, 630))
                self.assertTrue(is_webp(webp), webp)
                # Every print reference on the page is this post's own, in this language.
                self.assertEqual({(s, l) for s, l, _ in PRINT.findall(markup)}, {(stem, lang)})
                body = markup.split('<main')[1].split('</main>')[0]
                covers = re.findall(r'<img class="print" src="([^"]+)" alt="([^"]*)" width="(\d+)" height="(\d+)"', body)
                if 'class="story graphic"' in markup:
                    self.assertEqual(covers, [])
                else:
                    self.assertEqual(len(covers), 1)
                    src, alt, width, height = covers[0]
                    self.assertTrue(src.endswith(f'blog/prints/{stem}-{lang}.webp'), src)
                    self.assertTrue(alt.strip())
                    self.assertEqual((width, height), ('1200', '630'))
                    self.assertEqual(bool(re.search('[\u0590-\u05ff]', alt)), lang == 'he')
        self.assertEqual(len(seen), 16)
        self.assertEqual(len(stems), 8)
        self.assertEqual(len(set(stems.values())), 8)

    def test_blog_indexes_show_each_print_once(self):
        for prefix, lang in [('', 'en'), ('he/', 'he')]:
            with self.subTest(lang=lang):
                markup = (DOCS / prefix / 'blog' / 'index.html').read_text(encoding='utf8')
                cards = re.findall(
                    r'<a class="dispatch" href="([a-z0-9-]+)/"[^>]*>\s*<img class="print" src="([^"]+)" alt="" '
                    r'width="1200" height="630" decoding="async"( loading="lazy")?>', markup)
                self.assertEqual(len(cards), markup.count('class="dispatch"'))
                self.assertEqual(len(cards), 7)
                # Only the lead card loads eagerly.
                self.assertEqual([bool(lazy) for _, _, lazy in cards], [False] + [True] * 6)
                sources = [src for _, src, _ in cards]
                self.assertEqual(len(set(sources)), 7)
                for slug, src, _ in cards:
                    post = (DOCS / prefix / 'blog' / slug / 'index.html').read_text(encoding='utf8')
                    social = re.search(r'<meta property="og:image" content="' + re.escape(SITE) + r'([^"]+)\.png">', post)
                    self.assertEqual(src, ('../../' if prefix else '../') + social.group(1) + '.webp')
                    self.assertTrue((DOCS / (social.group(1) + '.webp')).is_file(), src)
                lead = re.search(r'<meta property="og:image" content="' + re.escape(SITE) + r'([^"]+)">', markup).group(1)
                self.assertEqual(lead, sources[0].lstrip('./')[:-len('webp')] + 'png')
                self.assertTrue((DOCS / lead).is_file(), lead)

    def test_old_gallery_art_stays_in_the_project_shelf(self):
        """Portfolio art under more/ may only appear inside the footer shelf."""
        for page in DOCS.rglob('index.html'):
            if 'blog' not in page.relative_to(DOCS).parts:
                continue
            markup = page.read_text(encoding='utf8')
            outside = markup.split('<footer')[0] + markup.split('</footer>')[1]
            self.assertIsNone(OLD_ART.search(outside), (page, OLD_ART.findall(outside)))
            shelf = markup.split('<details class="shelf"')[1].split('<div class="studio-end">')[0]
            self.assertEqual(len(OLD_ART.findall(shelf)), PROJECTS, page)
            self.assertIsNone(PRINT.search(markup.split('<footer')[1]), page)

    def test_generated_files_are_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            shutil.copytree(ROOT / 'sitegen', target / 'sitegen')
            for page in DOCS.rglob('index.html'):
                if 'blog' in page.relative_to(DOCS).parts:
                    continue
                out = target / page.relative_to(ROOT)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(page, out)
            subprocess.run([sys.executable, '-B', str(target / 'sitegen/build.py')], check=True)
            for file in (target / 'docs').rglob('*'):
                if file.is_file():
                    rel = file.relative_to(target)
                    self.assertEqual(file.read_bytes(), (ROOT / rel).read_bytes(), rel)
