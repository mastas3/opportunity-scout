"""Build search metadata from each public page and its visible content."""
from html import escape, unescape
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit


def metadata(html, origin):
    """Only emit non-executable JSON. Leave the site's script policy unchanged."""
    def match(pattern):
        found = re.search(pattern, html)
        if not found:
            raise ValueError('Missing search metadata: ' + pattern)
        return unescape(found[1])

    canonical = match(r'<link rel="canonical" href="([^"]+)">')
    if not canonical.startswith(origin):
        raise ValueError('Unexpected canonical domain: ' + canonical)
    path = urlsplit(canonical).path
    lang = match(r'<html lang="(en|he)"')
    local = 'he/' if lang == 'he' else ''
    title = match(r'<title>([^<]+)</title>')
    description = match(r'<meta name="description" content="([^"]+)">')
    picture = match(r'<meta property="og:image" content="([^"]+)">')
    default = match(r'<link rel="alternate" hreflang="en" href="([^"]+)">')
    author = {'@type': 'Person', '@id': origin+'about/#stas',
              'name': 'Stas Maksin', 'url': origin+local+'about/'}
    site = {'@type': 'WebSite', '@id': origin+'#site', 'url': origin,
            'name': 'BizCupid', 'inLanguage': ['en', 'he']}
    page = {'@type': 'WebPage', '@id': canonical+'#page', 'url': canonical,
            'name': title, 'description': description, 'inLanguage': lang,
            'isPartOf': {'@id': site['@id']}, 'image': picture}
    if path == '/'+local:
        page['mainEntity'] = {
            '@type': 'SoftwareSourceCode', '@id': origin+'#skill', 'name': 'BizCupid',
            'description': description, 'programmingLanguage': 'Python', 'author': author,
            'codeRepository': 'https://github.com/mastas3/opportunity-scout',
            'isAccessibleForFree': True,
        }
    elif path == '/'+local+'about/':
        page.update({'@type': 'ProfilePage', 'mainEntity': author})
    elif path == '/'+local+'blog/':
        page['@type'] = 'CollectionPage'
        # Use the card order a reader sees, including translated headlines.
        # The lead post comes first. Playable experiment cards follow and use h3 inside
        # their own section. Posts left out of the index stay out of this list.
        cards = re.findall(r'<a class="(?:dispatch|play-card)" href="([a-z0-9-]+/)"[^>]*>.*?<(h[23])>([^<]+)</\2>', html, re.S)
        cards = [(slug, name) for slug, _, name in cards]
        if not cards or len(cards) != html.count('class="dispatch"') + html.count('class="play-card"'):
            raise ValueError('Incomplete blog index on ' + canonical)
        page['mainEntity'] = {
            '@type': 'ItemList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': i, 'url': canonical+slug, 'name': unescape(name)}
                for i, (slug, name) in enumerate(cards, start=1)
            ],
        }
    elif path == '/'+local+'play/':
        page['mainEntity'] = {'@type': 'Game', 'name': match(r'<h1>([^<]+)</h1>'),
                              'inLanguage': lang, 'description': description,
                              'isAccessibleForFree': True, 'url': canonical}
    elif '<article class="story' in html or '<article class="playnote"' in html:
        page.update({'@type': 'BlogPosting', 'headline': match(r'<h1>([^<]+)</h1>'),
                     'author': author, 'datePublished': match(r'<time datetime="([^"]+)">'),
                     'mainEntityOfPage': canonical})
    elif path == '/'+local+'gap/':
        page.update({'author': author, 'about': {'@type': 'Thing', 'name': 'Guided Agent Protocol'}})

    graph = [site, page]
    if page['@type'] == 'BlogPosting':
        graph.append({
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'BizCupid', 'item': origin+local},
                {'@type': 'ListItem', 'position': 2, 'name': 'בלוג' if local else 'Blog',
                 'item': origin+local+'blog/'},
                {'@type': 'ListItem', 'position': 3, 'name': page['headline'], 'item': canonical},
            ],
        })
    nodes = json.dumps({'@context': 'https://schema.org', '@graph': graph},
                       ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    # The homepage is maintained in place. Remove just this generated block.
    html = re.sub(r'  <!-- discovery -->\n.*?  <!-- /discovery -->\n', '', html, flags=re.S)
    extras = []
    if 'hreflang="x-default"' not in html:
        extras.append(f'<link rel="alternate" hreflang="x-default" href="{escape(default)}">')
    fields = {'og:description': description, 'og:url': canonical, 'og:site_name': 'BizCupid',
              'og:locale': 'he_IL' if lang == 'he' else 'en_US',
              'og:type': 'article' if page['@type'] == 'BlogPosting' else 'website'}
    for key, value in fields.items():
        if f'property="{key}"' not in html:
            extras.append(f'<meta property="{key}" content="{escape(value)}">')
    if 'name="twitter:card"' not in html:
        extras.append('<meta name="twitter:card" content="summary_large_image">')
    extras.append(f'<script type="application/ld+json">{nodes}</script>')
    block = '  <!-- discovery -->\n  ' + '\n  '.join(extras) + '\n  <!-- /discovery -->\n'
    return html.replace('</head>', block+'</head>', 1), canonical


def publish_index(docs, origin):
    pages = set()
    for path in sorted(docs.rglob('index.html')):
        html = path.read_text(encoding='utf8')
        marked, canonical = metadata(html, origin)
        if marked != html:
            path.write_text(marked, encoding='utf8')
        pages.add(canonical)
    root = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for url in sorted(pages):
        ET.SubElement(ET.SubElement(root, 'url'), 'loc').text = url
    ET.indent(root)
    sitemap = ET.tostring(root, encoding='unicode', xml_declaration=True)
    (docs/'sitemap.xml').write_text(sitemap+'\n', encoding='utf8')
    (docs/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {origin}sitemap.xml\n', encoding='utf8')
