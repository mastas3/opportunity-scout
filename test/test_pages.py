"""Static release checks for both blog editions and every shared gallery."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'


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


class PageTests(unittest.TestCase):
    def test_local_links_and_unique_ids(self):
        for page in DOCS.rglob('index.html'):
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
            for item in posts:
                url = item.findtext('link')
                path = urlsplit(url).path.lstrip('/')
                self.assertTrue(path.startswith(prefix + 'blog/'))
                page = (DOCS / path / 'index.html').read_text(encoding='utf8')
                self.assertIn('rel="canonical" href="' + url + '"', page)
                self.assertIn('class="lab"', page)
                self.assertIn('media-src \'self\'', page)
                self.assertEqual(page.count('id="counts-toggle"'), 1)
                self.assertEqual(page.count('loading="lazy"'), 8)
                self.assertNotIn('autoplay', page)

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
