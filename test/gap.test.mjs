// Regression checks for the gap guide pages and the landing page footer links.
// Run with node --test using only Node builtins.

import { describe, test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'

const SITE = new URL('https://bizcupid.com/')
const DOCS = new URL('../docs/', import.meta.url)
const INTRO_ISSUE = 'https://github.com/mastas3/opportunity-scout/issues/1'
const WORK_WITH = '/gap/WORK-WITH-STAS.md'

const LANDINGS = [
  { file: 'index.html', url: 'https://bizcupid.com/', gap: '/gap/' },
  { file: 'en/index.html', url: 'https://bizcupid.com/en/', gap: '/gap/' },
  { file: 'he/index.html', url: 'https://bizcupid.com/he/', gap: '/he/gap/' },
]

const GUIDES = [
  {
    file: 'gap/index.html',
    url: 'https://bizcupid.com/gap/',
    lang: 'en',
    dir: 'ltr',
    sibling: { lang: 'he', path: '/he/gap/' },
    notice: /\bpublic/i,
  },
  {
    file: 'he/gap/index.html',
    url: 'https://bizcupid.com/he/gap/',
    lang: 'he',
    dir: 'rtl',
    sibling: { lang: 'en', path: '/gap/' },
    notice: /פומבי|ציבורי/,
  },
]

const ASSET_RELS = new Set([
  'stylesheet', 'icon', 'preload', 'modulepreload', 'prefetch',
  'manifest', 'apple-touch-icon', 'mask-icon',
])

const ASSET_ATTRS = {
  script: ['src'],
  img: ['src', 'srcset'],
  source: ['src', 'srcset'],
  video: ['src', 'poster'],
  audio: ['src'],
  track: ['src'],
  iframe: ['src'],
  embed: ['src'],
  object: ['data'],
  input: ['src'],
}

// Small HTML helpers

const read = (rel) => readFileSync(new URL(rel, DOCS), 'utf8')

const ENTITIES = { amp: '&', quot: '"', apos: "'", lt: '<', gt: '>', nbsp: '\u00a0' }

function decode (s) {
  return s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (whole, ent) => {
    if (ent[0] === '#') {
      const code = ent[1] === 'x' || ent[1] === 'X'
        ? parseInt(ent.slice(2), 16)
        : parseInt(ent.slice(1), 10)
      return Number.isFinite(code) ? String.fromCodePoint(code) : whole
    }
    return ENTITIES[ent.toLowerCase()] ?? whole
  })
}

const stripComments = (html) => html.replace(/<!--[\s\S]*?-->/g, '')

// Removes comments and blanks raw text content so markup scans see only real tags.
const sanitize = (html) =>
  stripComments(html).replace(
    /(<(script|style|textarea)\b[^>]*>)[\s\S]*?(<\/\2\s*>)/gi,
    '$1$3',
  )

const textOf = (html) => decode(html.replace(/<[^>]*>/g, ' ')).replace(/\s+/g, ' ').trim()

function parseAttrs (src = '') {
  const attrs = new Map()
  const re = /([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g
  for (const m of src.matchAll(re)) {
    const key = m[1].toLowerCase()
    if (!attrs.has(key)) attrs.set(key, decode(m[2] ?? m[3] ?? m[4] ?? ''))
  }
  return attrs
}

function tagsOf (html) {
  const re = /<([a-zA-Z][a-zA-Z0-9-]*)((?:\s+[^\s=/>]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*)\s*\/?>/g
  return [...html.matchAll(re)].map((m) => ({
    name: m[1].toLowerCase(),
    attrs: parseAttrs(m[2]),
    index: m.index,
  }))
}

function anchorsOf (html) {
  return [...html.matchAll(/<a\b([^>]*)>([\s\S]*?)<\/a\s*>/gi)].map((m) => {
    const attrs = parseAttrs(m[1])
    return { attrs, text: textOf(m[2]) || attrs.get('aria-label') || '', index: m.index }
  })
}

function resolve (href, base) {
  try {
    return new URL(href, base)
  } catch {
    return null
  }
}

const isSameSite = (url) => url !== null && url.origin === SITE.origin

const isVisible = (el) => !el.attrs.has('hidden') && el.attrs.get('aria-hidden') !== 'true'

const isRealLink = (a) =>
  isVisible(a) && a.text.length > 0 && (a.attrs.get('href') ?? '').trim().length > 0

function fileForUrl (url) {
  let path = decodeURIComponent(url.pathname)
  if (path.endsWith('/')) path += 'index.html'
  return new URL(`.${path}`, DOCS)
}

function idsOf (tags) {
  return tags.filter((t) => t.attrs.has('id')).map((t) => t.attrs.get('id'))
}

function load (page) {
  const raw = read(page.file)
  const clean = sanitize(raw)
  return {
    raw,
    clean,
    tags: tagsOf(clean),
    anchors: anchorsOf(clean),
    base: new URL(page.url),
  }
}

function assetRefs (tags) {
  const refs = []
  for (const tag of tags) {
    const names = tag.name === 'link'
      ? ((tag.attrs.get('rel') ?? '').toLowerCase().split(/\s+/).some((r) => ASSET_RELS.has(r)) ? ['href'] : [])
      : ASSET_ATTRS[tag.name] ?? []
    for (const name of names) {
      const value = tag.attrs.get(name)
      if (value === undefined) continue
      const values = name === 'srcset'
        ? value.split(',').map((part) => part.trim().split(/\s+/)[0]).filter(Boolean)
        : [value.trim()]
      for (const v of values) refs.push({ tag: tag.name, attr: name, value: v })
    }
  }
  return refs
}

// Landing pages

describe('landing page footers', () => {
  for (const page of LANDINGS) {
    test(`${page.file} links to ${page.gap} and ${page.gap}#start from the footer`, () => {
      const { clean, base } = load(page)
      const footers = [...clean.matchAll(/<footer\b[^>]*>([\s\S]*?)<\/footer\s*>/gi)].map((m) => m[1])
      assert.ok(footers.length > 0, `${page.file} has no footer`)

      const links = anchorsOf(footers.join('\n'))
        .filter(isRealLink)
        .map((a) => resolve(a.attrs.get('href'), base))
        .filter(isSameSite)

      const guide = links.find((u) => u.pathname === page.gap && u.hash === '#gap')
      const start = links.find((u) => u.pathname === page.gap && u.hash === '#start')
      assert.ok(guide, `${page.file} footer lacks a visible link to ${page.gap}`)
      assert.ok(start, `${page.file} footer lacks a visible link to ${page.gap}#start`)

      const target = fileForUrl(start)
      assert.ok(existsSync(target), `${page.gap} has no page in docs`)
      const ids = idsOf(tagsOf(sanitize(readFileSync(target, 'utf8'))))
      assert.ok(ids.includes('start'), `${page.gap} has no element with id start`)
    })
  }
})

// Guide pages

describe('gap guide pages', () => {
  for (const page of GUIDES) {
    describe(page.file, () => {
      const present = existsSync(new URL(page.file, DOCS))
      test('exists in docs', () => assert.ok(present, `${page.file} is missing`))
      if (!present) return

      const doc = load(page)
      const { tags, anchors, base, raw, clean } = doc
      const byId = (id) => tags.filter((t) => t.attrs.get('id') === id)

      test('declares language and direction', () => {
        const html = tags.find((t) => t.name === 'html')
        assert.ok(html, 'missing html element')
        assert.equal(html.attrs.get('lang'), page.lang)
        assert.equal(html.attrs.get('dir'), page.dir)
      })

      test('declares its canonical URL', () => {
        const canon = tags.filter((t) =>
          t.name === 'link' && (t.attrs.get('rel') ?? '').toLowerCase().split(/\s+/).includes('canonical'))
        assert.equal(canon.length, 1, 'expected exactly one canonical link')
        assert.equal(resolve(canon[0].attrs.get('href'), base)?.href, page.url)
      })

      test('loads only relative assets that exist in docs', () => {
        const refs = assetRefs(tags)
        assert.ok(refs.length > 0, 'expected at least one local asset')
        for (const ref of refs) {
          const label = `${ref.tag} ${ref.attr} ${ref.value}`
          assert.ok(!/^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(ref.value), `asset must be relative (${label})`)
          const url = resolve(ref.value, base)
          assert.ok(isSameSite(url), `asset must stay on the site (${label})`)
          assert.ok(existsSync(fileForUrl(url)), `asset file is missing (${label})`)
        }
      })

      test('pulls no external resources from styles or frames', () => {
        const styles = stripComments(raw)
        assert.doesNotMatch(styles, /url\(\s*['"]?\s*(?:https?:)?\/\//i, 'external url() reference')
        assert.doesNotMatch(styles, /@import\s+(?:url\()?\s*['"]?\s*(?:https?:)?\/\//i, 'external style import')
        assert.equal(tags.filter((t) => t.name === 'iframe').length, 0, 'iframes are not allowed')
      })

      test('switches language to the sibling guide', () => {
        const swap = anchors.filter(isRealLink).find((a) => {
          const lang = (a.attrs.get('lang') ?? a.attrs.get('hreflang') ?? '').toLowerCase()
          const url = resolve(a.attrs.get('href'), base)
          return lang.split('-')[0] === page.sibling.lang && isSameSite(url) && url.pathname === page.sibling.path
        })
        assert.ok(swap, `missing ${page.sibling.lang} link to ${page.sibling.path}`)
        assert.ok(existsSync(fileForUrl(new URL(page.sibling.path, SITE))), `${page.sibling.path} has no page in docs`)
      })

      test('has unique ids including start and valid in-page fragments', () => {
        const ids = idsOf(tags)
        assert.ok(ids.includes('start'), 'missing element with id start')
        const dupes = ids.filter((id, i) => ids.indexOf(id) !== i)
        assert.deepEqual(dupes, [], 'duplicate ids')
        for (const a of anchors) {
          const url = resolve(a.attrs.get('href') ?? '', base)
          if (!isSameSite(url) || url.pathname !== base.pathname || url.hash.length < 2) continue
          const id = decodeURIComponent(url.hash.slice(1))
          assert.ok(ids.includes(id), `fragment #${id} has no target`)
        }
      })

      test('links to the public GitHub intro with a nearby public notice', () => {
        const intro = anchors.filter(isRealLink).filter((a) => {
          const url = resolve(a.attrs.get('href'), base)
          if (!url) return false
          url.hash = ''
          return url.href === INTRO_ISSUE
        })
        assert.ok(intro.length > 0, 'missing visible link to the GitHub intro issue')
        const noticed = intro.some((a) => {
          const near = textOf(clean.slice(Math.max(0, a.index - 1200), a.index + 1200))
          return page.notice.test(near)
        })
        assert.ok(noticed, `no ${page.lang} public notice near the GitHub intro link`)
      })

      test('links to the work with Stas brief', () => {
        const link = anchors.filter(isRealLink).find((a) => {
          const url = resolve(a.attrs.get('href'), base)
          return isSameSite(url) && url.pathname === WORK_WITH
        })
        assert.ok(link, `missing visible link to ${WORK_WITH}`)
        assert.ok(existsSync(fileForUrl(new URL(WORK_WITH, SITE))), `${WORK_WITH} is missing from docs`)
      })

      for (const id of ['brief', 'resume']) {
        test(`offers ${id} as readonly text with a progressive copy button`, () => {
          const areas = [...stripComments(raw).matchAll(/<textarea\b([^>]*)>([\s\S]*?)<\/textarea\s*>/gi)]
            .map((m) => ({ attrs: parseAttrs(m[1]), text: decode(m[2]).trim() }))
            .filter((t) => t.attrs.get('id') === id)
          assert.equal(areas.length, 1, `expected one textarea with id ${id}`)
          assert.ok(areas[0].attrs.has('readonly'), `textarea ${id} must be readonly`)
          assert.ok(isVisible(areas[0]), `textarea ${id} must stay visible for manual copy`)
          assert.ok(areas[0].text.length > 0, `textarea ${id} must not be empty`)

          const buttons = tags.filter((t) => t.name === 'button' && t.attrs.get('data-copy') === id)
          assert.equal(buttons.length, 1, `expected one copy button for ${id}`)
          assert.ok(buttons[0].attrs.has('hidden'), `copy button for ${id} must start hidden`)
          assert.equal(buttons[0].attrs.get('type'), 'button', `copy button for ${id} must not submit`)

          assert.equal(byId(`${id}-status`).length, 1, `expected one element with id ${id}-status`)
        })
      }

      test('has no editable fields or form submissions', () => {
        const forbidden = new Set(['form', 'input', 'select'])
        for (const t of tags) {
          assert.ok(!forbidden.has(t.name), `unexpected ${t.name} element`)
          for (const attr of ['action', 'formaction', 'method']) {
            assert.ok(!t.attrs.has(attr), `unexpected ${attr} attribute on ${t.name}`)
          }
          if (t.name === 'textarea') assert.ok(t.attrs.has('readonly'), 'every textarea must be readonly')
          if (t.name === 'button') assert.equal(t.attrs.get('type'), 'button', 'every button must be type button')
          if (t.attrs.has('contenteditable')) {
            assert.equal(t.attrs.get('contenteditable'), 'false', `editable ${t.name} is not allowed`)
          }
        }
      })
    })
  }
})
