// Share the canonical page address. On the invention page, add only the current card pair
// that the game publishes on #workbench as data-pair. Nothing else from the page or URL is sent.
// The bar a player picks and the questions they tick stay in the game and are never read here.
;(() => {
  const row = document.querySelector('.play-share')
  const article = document.querySelector('article.playnote')
  if (!row || !article) return
  const he = document.documentElement.lang === 'he'
  const get = id => document.getElementById(id)
  const share = get('share-lab'), copy = get('copy-lab'), status = get('share-status'), field = get('share-url')
  const origin = 'https://bizcupid.com/'
  const pairPattern = /^[a-z]{1,32}\.[a-z]{1,32}$/
  const words = he ? {
    copied: 'הקישור הועתק.',
    manual: 'אפשר להעתיק את הקישור מהשדה.',
    failed: 'השיתוף לא נפתח. אפשר להעתיק את הקישור מהשדה.',
    shared: 'תודה ששיתפתם.'
  } : {
    copied: 'Link copied.',
    manual: 'Copy the link from the box.',
    failed: 'Sharing didn’t open. Copy the link from the box.',
    shared: 'Thanks for sharing.'
  }

  // Page address without query or fragment. Only bizcupid.com addresses are shared.
  function canonical() {
    const link = document.querySelector('link[rel="canonical"]')
    const raw = row.dataset.url || (link && link.getAttribute('href')) || ''
    let parsed
    try { parsed = new URL(raw) } catch { return '' }
    if (parsed.origin + '/' !== origin) return ''
    return parsed.origin + parsed.pathname
  }

  function pair() {
    if (article.dataset.game !== 'invent') return ''
    const value = get('workbench')?.dataset.pair || ''
    return pairPattern.test(value) ? value : ''
  }

  function address() {
    const base = canonical()
    const current = pair()
    return base && current ? base + '#pair=' + current : base
  }

  let timer
  function say(text) {
    clearTimeout(timer)
    status.textContent = ''
    // A short gap lets screen readers announce a repeated message.
    if (text) timer = setTimeout(() => { status.textContent = text }, 60)
  }

  // Each action or pair change bumps the generation, so late completions for an old URL stay silent.
  let generation = 0, doneTimer
  const fresh = (token, url) => token === generation && address() === url

  function reset() {
    generation++
    clearTimeout(doneTimer)
    copy.classList.remove('done')
    field.hidden = true
    field.value = ''
    say('')
  }

  function manual(url, message) {
    field.value = url
    field.hidden = false
    field.focus()
    field.select()
    say(message)
  }

  function done() {
    window.bizCount?.('share')
  }

  copy.addEventListener('click', async () => {
    const url = address()
    if (!url) return
    const token = ++generation
    try {
      if (!navigator.clipboard?.writeText) throw new Error('clipboard')
      await navigator.clipboard.writeText(url)
    } catch {
      if (fresh(token, url)) manual(url, words.manual)
      return
    }
    done()
    if (!fresh(token, url)) return
    field.hidden = true
    field.value = ''
    clearTimeout(doneTimer)
    copy.classList.add('done')
    doneTimer = setTimeout(() => copy.classList.remove('done'), 2400)
    say(words.copied)
  })

  const base = canonical()
  if (!base) return
  let native = false
  try {
    native = typeof navigator.share === 'function' &&
      (typeof navigator.canShare !== 'function' || navigator.canShare({url: base}))
  } catch { native = false }
  if (native) {
    share.hidden = false
    share.addEventListener('click', async () => {
      const url = address()
      if (!url) return
      const token = ++generation
      const title = article.querySelector('h1')?.textContent.trim() || document.title
      try {
        await navigator.share({title, url})
      } catch (error) {
        if (!fresh(token, url)) return
        // Closing the share sheet is a choice. Leave the clipboard alone.
        if (error?.name === 'AbortError') { say(''); return }
        manual(url, words.failed)
        return
      }
      done()
      if (fresh(token, url)) say(words.shared)
    })
  }
  copy.hidden = false

  if (article.dataset.game !== 'invent') return
  // Keep the same card pair when switching language on the invention page.
  const language = document.querySelector('header a.language')
  const plain = language ? language.getAttribute('href').split('#')[0] : ''
  const sync = () => {
    if (!language) return
    const current = pair()
    language.setAttribute('href', current ? plain + '#pair=' + current : plain)
  }
  if (language) for (const type of ['pointerdown', 'focus', 'click', 'contextmenu']) language.addEventListener(type, sync)
  sync()

  // A new pair invalidates any visible field, confirmation or checkmark for the old URL.
  let shown = address()
  new MutationObserver(() => {
    const next = address()
    if (next === shown) return
    shown = next
    reset()
    sync()
  }).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['data-pair']})
})()
