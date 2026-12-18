"""Keep the public index, localized alternates and search metadata in sync."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json
import unittest

DOCS = Path(__file__).resolve().parents[1] / 'docs'
SITE = 'https://bizcupid.com/'


class Head(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = {}
        self.meta = {}
        self.title = ''
        self.inside = None
        self.graph = []
        self.feed(path.read_text(encoding='utf8'))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and (a.get('hreflang') or a.get('rel') == 'canonical'):
            key = a.get('hreflang', 'canonical')
            if key in self.links:
                raise ValueError('Repeated ' + key)
            self.links[key] = a['href']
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
            self.assertCountEqual([c['url'] for c in cards],
                                  [u for u in self.heads if u.startswith(blog) and u != blog])
            for i, card in enumerate(cards, 1):
                self.assertEqual(card['position'], i)
                _, article, crumbs = self.heads[card['url']].graph
                self.assertEqual(card['name'], article['headline'])
                self.assertEqual(crumbs['@type'], 'BreadcrumbList')
                self.assertEqual([(x['position'], x['name'], x['item'])
                                  for x in crumbs['itemListElement']],
                                 [(1, 'BizCupid', home), (2, label, blog),
                                  (3, card['name'], card['url'])])
