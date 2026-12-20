"""Keep the public index, localized alternates and search metadata in sync."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json
import unittest

DOCS = Path(__file__).resolve().parents[1] / 'docs'
SITE = 'https://bizcupid.com/'
UNLISTED = 'three-agents'
PLAYABLE = ['who-connects-us', '600-metres', 'did-the-agent-forget', 'accidental-invention']


class Head(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = {}
        self.meta = {}
        self.title = ''
        self.inside = None
        self.graph = []
        self.describedby = []
        self.rss = []
        self.feed(path.read_text(encoding='utf8'))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and (a.get('hreflang') or a.get('rel') == 'canonical'):
            key = a.get('hreflang', 'canonical')
            if key in self.links:
                raise ValueError('Repeated ' + key)
            self.links[key] = a['href']
        elif tag == 'link' and a.get('rel') == 'describedby':
            self.describedby.append(a)
        elif tag == 'link' and a.get('type') == 'application/rss+xml':
            self.rss.append(a)
        elif tag == 'meta':
            self.meta[a.get('property', a.get('name'))] = a.get('content')
        elif tag == 'title' or (tag == 'script' and a.get('type') == 'application/ld+json'):
            self.inside = tag
        elif tag == 'html':
            self.lang = a['lang']

    def handle_data(self, data):
        if self.inside == 'script':
            self.graph.extend(json.loads(data)['@graph'])
        elif self.inside == 'title':
            self.title += data

    def handle_endtag(self, tag):
        if self.inside == tag:
            self.inside = None


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.heads = {SITE + file.relative_to(DOCS).as_posix()[:-len('index.html')]: Head(file)
                     for file in DOCS.rglob('index.html')}

    def test_home_invitation_format_and_feed_autodiscovery(self):
        text = (DOCS / 'invite.json').read_text(encoding='utf8')
        json.loads(text)
        self.assertIn('example', text)
        self.assertIn('#pair-', text)
        homes = {SITE: 'en', SITE + 'en/': 'en', SITE + 'he/': 'he'}
        for url, lang in homes.items():
            with self.subTest(url=url):
                head = self.heads[url]
                path = ('' if lang == 'en' else 'he/') + 'blog/feed.xml'
                self.assertEqual(len(head.describedby), 1)
                self.assertEqual(head.describedby[0].get('type'), 'application/json')
                self.assertEqual(head.describedby[0].get('href'), SITE + 'invite.json')
                self.assertTrue(head.describedby[0].get('title'))
                self.assertEqual(len(head.rss), 1)
                self.assertEqual(head.rss[0].get('rel'), 'alternate')
                self.assertEqual(head.rss[0].get('href'), SITE + path)
                self.assertTrue(head.rss[0].get('title'))
                channel = ET.parse(DOCS / path).getroot().find('channel')
                self.assertIsNotNone(channel)
                language = channel.findtext('language') or ''
                self.assertEqual(language.split('-')[0].lower(), lang)

    def test_canonical_sitemap_and_language_pairs(self):
        tree = ET.parse(DOCS/'sitemap.xml')
        urls = tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
        self.assertCountEqual([n.text for n in urls], set(self.heads)-{SITE+'en/'})
        self.assertIn('Sitemap: '+SITE+'sitemap.xml', (DOCS/'robots.txt').read_text())
        for url, head in self.heads.items():
            with self.subTest(url=url):
                canonical = SITE if url == SITE+'en/' else url
                self.assertEqual(head.links['canonical'], canonical)
                self.assertEqual(head.links[head.lang], canonical)
                self.assertEqual(head.links['en'], head.links['x-default'])
                for language in ('en','he'):
                    peer = self.heads[head.links[language]]
                    self.assertEqual(peer.lang, language)
                    self.assertEqual(peer.links[head.lang], canonical)

    def test_unique_titles_and_structured_data(self):
        titles = set()
        for url, head in self.heads.items():
            with self.subTest(url=url):
                website, page = head.graph[:2]
                self.assertEqual(website['@type'], 'WebSite')
                self.assertEqual(page['isPartOf']['@id'], website['@id'])
                self.assertEqual(page['url'], head.links['canonical'])
                self.assertEqual(page['url'], head.meta['og:url'])
                self.assertEqual(page['inLanguage'], head.lang)
                self.assertEqual(page['description'], head.meta['description'])
                self.assertEqual(page['name'], head.title)
                self.assertTrue((DOCS/urlsplit(page['image']).path.lstrip('/')).is_file())
                if url != SITE+'en/':
                    self.assertNotIn(head.title, titles)
                    titles.add(head.title)
                if '/blog/' in url and not url.endswith('/blog/'):
                    self.assertEqual(page['@type'], 'BlogPosting')
                    self.assertIn(page['author']['url'], self.heads)
                    self.assertTrue(page['datePublished'])
                    self.assertTrue(page['headline'])

    def test_blog_lists_and_breadcrumbs_follow_language_and_navigation(self):
        for locale, label in [('', 'Blog'), ('he/', 'בלוג')]:
            home = SITE+locale
            blog = home+'blog/'
            index = self.heads[blog].graph[1]['mainEntity']
            self.assertEqual(index['@type'], 'ItemList')
            cards = index['itemListElement']
            urls = [c['url'] for c in cards]
            pages = [u for u in self.heads if u.startswith(blog) and u != blog]
            # The counting infographic keeps its address and leaves the list. Nothing else may.
            hidden = blog + UNLISTED + '/'
            self.assertIn(hidden, pages)
            self.assertCountEqual(urls, [u for u in pages if u != hidden])
            # The empty-network post leads, the four experiments follow together, then six older notes.
            self.assertEqual(urls[0], blog + 'empty-network/')
            self.assertEqual(urls[1:5], [blog + slug + '/' for slug in PLAYABLE])
            self.assertEqual(len(urls), 11)
            for i, card in enumerate(cards, 1):
                self.assertEqual(card['position'], i)
                _, article, crumbs = self.heads[card['url']].graph
                self.assertEqual(card['name'], article['headline'])
                self.assertEqual(crumbs['@type'], 'BreadcrumbList')
                self.assertEqual([(x['position'], x['name'], x['item'])
                                  for x in crumbs['itemListElement']],
                                 [(1, 'BizCupid', home), (2, label, blog),
                                  (3, card['name'], card['url'])])
            # The unlisted page keeps the same structured data as a listed post.
            _, article, crumbs = self.heads[hidden].graph
            self.assertEqual(article['@type'], 'BlogPosting')
            self.assertEqual(article['mainEntityOfPage'], hidden)
            self.assertEqual(crumbs['@type'], 'BreadcrumbList')
            self.assertEqual([(x['position'], x['name'], x['item']) for x in crumbs['itemListElement']],
                             [(1, 'BizCupid', home), (2, label, blog), (3, article['headline'], hidden)])
            # The feed carries the same posts, with the older notes in index order.
            feed = [n.text for n in ET.parse(DOCS/locale/'blog'/'feed.xml').findall('channel/item/link')]
            self.assertCountEqual(feed, urls)
            playable = set(urls[1:5])
            self.assertEqual([u for u in feed if u not in playable], [u for u in urls if u not in playable])
            self.assertEqual([u for u in feed if u in playable], urls[1:5])

    def test_social_images_are_localized_files(self):
        for url, head in self.heads.items():
            with self.subTest(url=url):
                image = head.meta['og:image']
                self.assertTrue(image.startswith(SITE), image)
                path = urlsplit(image).path.lstrip('/')
                self.assertTrue((DOCS/path).is_file(), path)
                self.assertNotIn('more/', path)
                if '/blog/' in url:
                    # Blog art is drawn per language, as a PNG for social cards.
                    self.assertRegex(path, r'^blog/(prints|covers)/[a-z]+-' + head.lang + r'[.]png$')
        posts = [head.meta['og:image'] for url, head in self.heads.items()
                 if '/blog/' in url and not url.endswith('/blog/')]
        self.assertEqual(len(posts), len(set(posts)))
