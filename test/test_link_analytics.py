"""Anonymous per-link click analytics: generated codes, links.json, tracker and rules."""
from hashlib import sha256
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
LINKS = ROOT / 'analytics' / 'links.json'
RULES = ROOT / 'analytics' / 'firestore.rules'
CODE = re.compile(r'^link[a-p]{12}$')
HEX = str.maketrans('0123456789abcdef', 'abcdefghijklmnop')


def expected_code(page, area, href, occurrence):
    return 'link' + sha256(f'{page}|{area}|{href}|{occurrence}'.encode()).hexdigest()[:12].translate(HEX)


def base26(n):
    out = ''
    while True:
        n, digit = divmod(n, 26)
        out = chr(97 + digit) + out
        if not n:
            return out


class Anchors(HTMLParser):
    """Every <a> or <area> carrying an href attribute, in document order."""

    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.anchors = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag in ('a', 'area'):
            attrs = dict(attrs)
            if 'href' in attrs:
                self.anchors.append(attrs)

    handle_startendtag = handle_starttag


VERIFICATION = 'googlea196e5a3924fb0e1.html'
VERIFICATION_BYTES = b'google-site-verification: googlea196e5a3924fb0e1.html'


def public_pages(docs):
    return sorted(docs.rglob('*.html'))


def is_verification(docs, file):
    """Only the exact root Search Console file with its exact bytes is exempt."""
    return (file.relative_to(docs).as_posix() == VERIFICATION and not file.is_symlink()
            and file.read_bytes() == VERIFICATION_BYTES)


def covered_pages(docs):
    return [page for page in public_pages(docs) if not is_verification(docs, page)]


def page_url(docs, file):
    return '/' + re.sub(r'(^|/)index\.html$', r'\1', file.relative_to(docs).as_posix())


def build_copy(target):
    """Mirror test_pages: copy the generator and published pages, then build."""
    shutil.copytree(ROOT / 'sitegen', target / 'sitegen')
    if (ROOT / 'analytics').is_dir():
        shutil.copytree(ROOT / 'analytics', target / 'analytics')
        stale = target / 'analytics' / 'links.json'
        if stale.exists():
            stale.unlink()
    for page in public_pages(DOCS):
        out = target / page.relative_to(ROOT)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(page, out)
    subprocess.run([sys.executable, '-B', str(target / 'sitegen/build.py')], check=True)


def snapshot(target):
    files = {}
    for folder in ('docs', 'analytics'):
        for file in (target / folder).rglob('*'):
            if file.is_file():
                files[str(file.relative_to(target))] = file.read_bytes()
    return files


def load_build():
    spec = importlib.util.spec_from_file_location('bizcupid_build_under_test', ROOT / 'sitegen' / 'build.py')
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT / 'sitegen'))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(ROOT / 'sitegen'))
    return module


def codes_in(markup):
    return re.findall(r'data-link="([^"]*)"', markup)


class StaticLinkTests(unittest.TestCase):
    def test_every_public_anchor_has_a_unique_well_formed_code(self):
        pages = covered_pages(DOCS)
        self.assertGreaterEqual(len(pages), 19)
        for page in pages:
            anchors = Anchors(page.read_text(encoding='utf8')).anchors
            self.assertTrue(anchors, page)
            codes = []
            for attrs in anchors:
                code = attrs.get('data-link')
                self.assertIsNotNone(code, (page, attrs.get('href')))
                self.assertRegex(code, CODE, (page, attrs.get('href')))
                codes.append(code)
            self.assertEqual(len(codes), len(set(codes)), page)

    def test_repeated_destinations_get_distinct_codes(self):
        seen_repeat = False
        for page in public_pages(DOCS):
            by_href = {}
            for attrs in Anchors(page.read_text(encoding='utf8')).anchors:
                by_href.setdefault(attrs['href'], []).append(attrs.get('data-link'))
            for href, codes in by_href.items():
                if len(codes) > 1:
                    seen_repeat = True
                    self.assertEqual(len(codes), len(set(codes)), (page, href))
        self.assertTrue(seen_repeat, 'expected at least one repeated destination across pages')

    def test_links_json_matches_generated_html_exactly(self):
        self.assertTrue(LINKS.is_file(), 'analytics/links.json is missing')
        catalog = json.loads(LINKS.read_text(encoding='utf8'))
        self.assertIsInstance(catalog, dict)
        html_codes = {}
        for page in public_pages(DOCS):
            for attrs in Anchors(page.read_text(encoding='utf8')).anchors:
                code = attrs.get('data-link')
                if code and CODE.match(code):
                    self.assertNotIn(code, html_codes, ('code reused across pages', code))
                    html_codes[code] = (page_url(DOCS, page), attrs)
        self.assertEqual(set(catalog) - set(html_codes), set(), 'links.json codes missing from HTML')
        self.assertEqual(set(html_codes) - set(catalog), set(), 'HTML codes missing from links.json')
        for action, entry in catalog.items():
            self.assertRegex(action, CODE)
            self.assertIsInstance(entry, dict, action)
            self.assertTrue({'page', 'label', 'area', 'destination'} <= set(entry), (action, entry))
            for field in ('page', 'label', 'area', 'destination'):
                self.assertIsInstance(entry[field], str, (action, field))
            self.assertTrue(entry['page'].startswith('/'), (action, entry['page']))
            self.assertNotIn('?', entry['destination'], action)
            self.assertTrue(entry['area'], action)
            url, _ = html_codes[action]
            self.assertEqual(re.sub(r'index\.html$', '', entry['page']), url, action)

    def test_codes_follow_the_documented_hash(self):
        """code = link + sha256(page|area|authored_href|occurrence)[:12] mapped 0-f -> a-p."""
        catalog = json.loads(LINKS.read_text(encoding='utf8'))
        for page in public_pages(DOCS):
            url = page_url(DOCS, page)
            seen = {}
            for attrs in Anchors(page.read_text(encoding='utf8')).anchors:
                code = attrs['data-link']
                area, href = catalog[code]['area'], attrs['href']
                n = seen.get((area, href), 0)
                self.assertEqual(code, expected_code(url, area, href, n))
                seen[area, href] = n + 1

    def test_every_public_page_loads_current_scripts(self):
        for page in covered_pages(DOCS):
            markup = page.read_text(encoding='utf8')
            self.assertRegex(markup, r'<html\b[^>]*\blang="(?:en|he)"', page)
            self.assertEqual(markup.count('metrics.js?v='), 1, page)
            self.assertRegex(markup, r'<script defer src="(\.\./)*metrics\.js\?v=7"></script>', page)
            self.assertNotRegex(markup, r'metrics\.js\?v=[0-68-9]', page)
            if re.search(r'<script [^>]*src="[^"]*scout[.]js', markup):
                self.assertIn('scout.js?v=96"', markup, page)
            self.assertEqual(set(re.findall(r'scout[.]js[?]v=(\d+)', markup)) - {'96'}, set(), page)
            if re.search(r'<script [^>]*src="[^"]*orbit[.]js', markup):
                self.assertIn('orbit.js?v=2"', markup, page)
            # Every page that loads the shared stylesheet loads the current copy, once.
            styles = re.findall(r'<link rel="stylesheet" href="(?:\.\./)*scout[.]css[?]v=(\d+)">', markup)
            self.assertEqual(markup.count('scout.css'), len(styles), page)
            self.assertLessEqual(len(styles), 1, page)
            self.assertEqual(set(styles) - {'96'}, set(), page)
            if page.name == 'index.html':
                self.assertEqual(styles, ['96'], page)
        for home in ('index.html', 'en/index.html', 'he/index.html'):
            markup = (DOCS / home).read_text(encoding='utf8')
            self.assertIn('scout.js?v=96"', markup, home)
            self.assertIn('orbit.js?v=2"', markup, home)
            self.assertIn('scout.css?v=96"', markup, home)


class RebuildTests(unittest.TestCase):
    def test_rebuild_is_idempotent_and_links_json_is_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            build_copy(target)
            self.assertTrue((target / 'analytics' / 'links.json').is_file(), 'build did not write analytics/links.json')
            first = snapshot(target)
            subprocess.run([sys.executable, '-B', str(target / 'sitegen/build.py')], check=True)
            second = snapshot(target)
            self.assertEqual(sorted(first), sorted(second))
            for rel in first:
                self.assertEqual(first[rel], second[rel], rel)
            self.assertEqual(second['analytics/links.json'], LINKS.read_bytes(), 'analytics/links.json is stale')
            self.assertEqual(second['docs/' + VERIFICATION], VERIFICATION_BYTES)

    def test_search_console_file_is_exact_and_only_it_is_exempt(self):
        self.assertEqual((DOCS / VERIFICATION).read_bytes(), VERIFICATION_BYTES)
        self.assertIn(DOCS / VERIFICATION, public_pages(DOCS))
        self.assertNotIn(DOCS / VERIFICATION, covered_pages(DOCS))
        self.assertEqual(len(public_pages(DOCS)) - len(covered_pages(DOCS)), 1)
        module = load_build()
        self.assertEqual(module.verification_bytes, VERIFICATION_BYTES)
        with tempfile.TemporaryDirectory() as tmp:
            module.docs = docs = Path(tmp) / 'docs'
            module.links_file = Path(tmp) / 'analytics/links.json'
            exact = docs / VERIFICATION
            body = '<html lang="en"><head></head><body><a href="/">Home</a></body></html>'
            misleading = [docs / 'sub' / VERIFICATION, docs / 'googlea196e5a3924fb0e2.html',
                          docs / ('x-' + VERIFICATION), docs / (VERIFICATION + '.html')]
            for page in misleading:
                page.parent.mkdir(parents=True, exist_ok=True)
                page.write_text(body)
            # Misleading names with verification content must not be exempt in tests either.
            decoy = docs / 'decoy' / VERIFICATION
            decoy.parent.mkdir()
            decoy.write_bytes(VERIFICATION_BYTES)
            exact.write_bytes(VERIFICATION_BYTES)
            self.assertEqual(covered_pages(docs), sorted(misleading + [decoy]))
            decoy.unlink()
            module.save_links()
            self.assertEqual(exact.read_bytes(), VERIFICATION_BYTES)
            for page in misleading:
                markup = page.read_text()
                self.assertIn('metrics.js?v=7', markup, page)
                self.assertEqual(len(codes_in(markup)), 1, page)
            self.assertEqual(len(module.catalog), len(misleading))
            for bad in (VERIFICATION_BYTES + b'\n', b'\xef\xbb\xbf' + VERIFICATION_BYTES,
                        VERIFICATION_BYTES.replace(b'e1', b'e2'), b'', body.encode()):
                exact.write_bytes(bad)
                self.assertIn(exact, covered_pages(docs))
                with self.assertRaisesRegex(ValueError, 'Search Console'):
                    module.save_links()
                self.assertEqual(exact.read_bytes(), bad)

    def test_new_page_new_links_and_changed_destinations(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = load_build()
            module.docs = Path(tmp) / 'docs'
            module.links_file = Path(tmp) / 'analytics/links.json'
            page = module.docs / 'promo/join.html'
            page.parent.mkdir(parents=True)
            page.write_text('<html lang="en"><head></head><body><main>'
                            '<a href="https://pardes.studio/">Studio</a>'
                            '<a href="https://pardes.studio/#/portrait">Portrait</a>'
                            '<area href="/demo?mode=tv" /><a href="/demo">Demo</a>'
                            '<a href="/demo">Repeated</a></main></body></html>')
            module.save_links()
            markup = page.read_text()
            self.assertIn('../metrics.js?v=7', markup)
            ids = codes_in(markup)
            self.assertEqual(len(set(ids)), 5)
            self.assertEqual(len(module.catalog), 5)
            entries = [module.catalog[c] for c in ids]
            self.assertTrue(all(e['page']=='/promo/join.html' for e in entries))
            self.assertNotEqual(entries[0]['target'], entries[1]['target'])
            self.assertNotEqual(entries[2]['target'], entries[3]['target'])
            self.assertEqual(entries[3]['target'], entries[4]['target'])
            self.assertNotIn('mode=tv', module.links_file.read_text())
            page.write_text(markup.replace('Studio', 'Home').replace('#/portrait', '#/new')
                            .replace('<main>', '<main><a href="/new">Added</a>'))
            module.save_links()
            rebuilt = codes_in(page.read_text())
            self.assertEqual(len(rebuilt), 6)
            self.assertEqual(rebuilt[1], ids[0])
            self.assertNotIn(ids[1], module.catalog)
            self.assertEqual(rebuilt[3:], ids[2:])
            self.assertEqual(page.read_text().count('metrics.js'), 1)

    def test_reserved_attribute_cannot_silently_disable_coverage(self):
        module = load_build()
        with self.assertRaisesRegex(ValueError, 'reserved data-link'):
            module.finish('<a href="/" data-link="bad">Bad</a>', module.docs / 'index.html')


class TrackerSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = (DOCS / 'metrics.js').read_text(encoding='utf8')

    def test_delegated_capture_listeners_for_click_and_auxclick(self):
        js = self.js
        self.assertIn("'auxclick'", js.replace('"', "'"))
        self.assertRegex(js, r"document\.addEventListener\(")
        self.assertRegex(js, r"capture\s*:\s*true|,\s*true\s*\)")
        self.assertIn('.button', js)

    def test_tracker_never_blocks_navigation_or_reads_link_content(self):
        js = self.js
        for banned in ('preventDefault', 'stopPropagation', 'stopImmediatePropagation', 'innerText',
                       "getAttribute('href')", 'getAttribute("href")', '.href', 'outerHTML', 'innerHTML'):
            self.assertNotIn(banned, js, banned)
        for match in re.finditer(r'textContent', js):
            self.assertRegex(js[match.end():match.end() + 4], r'^\s*=[^=]', 'textContent may only be written')

    def test_action_whitelist_patterns(self):
        js = self.js
        literals = [m for m in re.findall(r'/(\^[^/\n]+\$)/', js) if re.search('link|lcard|loffer|lneed|lextra', m)]
        self.assertTrue(literals, 'no anchored regex literal for link actions in metrics.js')
        regexes = [re.compile(lit) for lit in literals]
        for name in VALID:
            self.assertTrue(any(r.fullmatch(name) for r in regexes), name)
        for name in INVALID:
            self.assertFalse(any(r.fullmatch(name) for r in regexes), name)

    def test_existing_counters_and_privacy_controls_remain(self):
        for ident in ['bizCount', 'dataset.count', 'doNotTrack', 'globalPrivacyControl', 'bizcupid-counts-off',
                      'counts-toggle', 'counts-choice', 'navigator.webdriver', "credentials:'omit'", 'no-referrer',
                      'keepalive', "redirect:'error'", "'language'", 'visibilitychange', 'firstcopy', 'engaged',
                      'https://bizcupid.com', 'lextra']:
            self.assertIn(ident, self.js, ident)

    def test_dynamic_cards_and_orbit_use_named_link_codes(self):
        scout = (DOCS / 'scout.js').read_text(encoding='utf8')
        orbit = (DOCS / 'orbit.js').read_text(encoding='utf8')
        self.assertIn('lcard', scout)
        self.assertTrue('data-link' in scout or 'dataset.link' in scout, 'scout.js cards need data-link')
        for token in ('loffer', 'lneed', 'data-link'):
            self.assertIn(token, orbit, token)


VALID = ['link' + 'abcdefghijklmnop'[:12], 'link' + 'p' * 12, 'link' + 'a' * 12,
         'lcarda', 'lcard' + 'z' * 8, 'lcard' + base26(1), 'lcard' + base26(26), 'lcard' + base26(999999999),
         'lofferx', 'loffer' + 'a' * 24, 'lneedx', 'lneed' + 'z' * 24,
         'lextraa', 'lextra' + 'z' * 6, 'lextra' + base26(0), 'lextra' + base26(26)]
INVALID = ['link' + 'a' * 13, 'link' + 'a' * 11, 'linkq' + 'a' * 11, 'link' + 'z' * 12, 'linkA' + 'a' * 11,
           'link1' + 'a' * 11, 'LINK' + 'a' * 12, 'lextra' + 'a' * 7, 'lextra', 'lextraA', 'lextra1',
           'lcard', 'lcard' + 'a' * 9, 'lcard1', 'lcardB', 'loffer', 'loffer' + 'a' * 25, 'lneed', 'lneedX',
           'lneed1', 'lother', 'Lextraa', 'link', 'secret', 'link-' + 'a' * 12]


class Base26Tests(unittest.TestCase):
    def test_reference_vectors(self):
        self.assertEqual([base26(0), base26(1), base26(25), base26(26), base26(27), base26(26 * 26)],
                         ['a', 'b', 'z', 'ba', 'bb', 'baa'])
        self.assertLessEqual(len(base26(999999999)), 8)


class RulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rules = RULES.read_text(encoding='utf8')
        found = re.findall(r"\.matches\(\s*'((?:[^'\\]|\\.)*)'\s*\)", rules)
        found += re.findall(r'\.matches\(\s*"((?:[^"\\]|\\.)*)"\s*\)', rules)
        cls.regexes = [re.compile(source.replace('\\\\', '\\')) for source in found]

    def accepts(self, action, prefix='home_en_direct_small_'):
        return any(regex.fullmatch(prefix + action) for regex in self.regexes)

    def test_new_pages_allow_only_links(self):
        for action in VALID:
            self.assertTrue(self.accepts(action, 'otherpage_he_internal_wide_'))
        self.assertFalse(self.accepts('view', 'otherpage_he_internal_wide_'))

    def test_rules_accept_link_actions(self):
        self.assertTrue(self.regexes)
        for name in VALID:
            self.assertTrue(self.accepts(name), name)

    def test_rules_reject_malformed_link_actions(self):
        for name in INVALID:
            self.assertFalse(self.accepts(name), name)

    def test_rules_keep_existing_buckets(self):
        for name in ('view', 'radar', 'language', 'firstcopy'):
            self.assertTrue(self.accepts(name), name)
        self.assertFalse(self.accepts('SECRET'))


if __name__ == '__main__':
    unittest.main()
