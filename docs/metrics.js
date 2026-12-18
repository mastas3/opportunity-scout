// Every link activation, plus one increment per summary action per page load. No user ID, session key, raw URL or free text.
;(() => {
  const pages = {'/play/':'play','/he/play/':'play','/':'home','/en/':'home','/he/':'home','/gap/':'gap','/he/gap/':'gap','/about/':'about','/he/about/':'about'}
  const notes = {'':'blog','one-label/':'ranking','falafel-remote/':'remote',
    'sound-of-a-cut/':'sound','two-agents/':'handoff','time-saved/':'pricing','find-a-marketing-partner/':'partner',
    'empty-network/':'solo','three-agents/':'counting',
    'who-connects-us/':'bridge','600-metres/':'radius','did-the-agent-forget/':'memory','accidental-invention/':'invent'}
  for (const [path,code] of Object.entries(notes)) {
    pages['/blog/'+path] = pages['/he/blog/'+path] = code
  }
  // Unknown/new pages use the fixed code 'otherpage' for link activations only; legacy counters stay off there.
  const known = pages[location.pathname.replace(/\/index\.html$/,'/')]
  const page = known || 'otherpage'
  const lang = document.documentElement.lang
  if (location.origin !== 'https://bizcupid.com' || !['en','he'].includes(lang)) return
  const status = document.getElementById('counts-choice')
  const off = navigator.globalPrivacyControl || navigator.doNotTrack === '1' || window.doNotTrack === '1'
  const key = 'bizcupid-counts-off'
  const he = lang === 'he'
  if (off || navigator.webdriver) {
    if (status) status.textContent = he ? 'הספירה כבויה בדפדפן הזה.' : 'Counting is off in this browser.'
    return
  }
  let enabled = true
  try { enabled = !localStorage.getItem(key) } catch { return }
  const toggle = document.getElementById('counts-toggle')
  if (toggle) {
    const show = () => {
      toggle.textContent = enabled ? (he ? 'כיבוי הספירה בדפדפן הזה' : 'Turn counts off here') :
        (he ? 'הפעלת הספירה בדפדפן הזה' : 'Turn counts on here')
    }
    toggle.hidden = false
    show()
    toggle.addEventListener('click', () => {
      enabled = !enabled
      try {
        if (enabled) localStorage.removeItem(key)
        else localStorage.setItem(key,'1')
        show()
        if (enabled) count('view')
      } catch { enabled = false; show() }
    })
  }
  function source() {
    if (/^#(card-|pair-|need-)/.test(location.hash)) return 'invite'
    const tag = new URLSearchParams(location.search).get('utm_source')?.toLowerCase()
    if (['facebook','fb'].includes(tag) || new URLSearchParams(location.search).has('fbclid')) return 'facebook'
    if (['reddit','reddit.com'].includes(tag)) return 'reddit'
    if (['chatgpt','chatgpt.com','perplexity','perplexity.ai','claude.ai','gemini.google.com'].includes(tag)) return 'ai'
    if (['github','search','social','invite'].includes(tag)) return tag
    if (!document.referrer) return 'direct'
    let host
    try { host = new URL(document.referrer).hostname } catch { return 'other' }
    if (/(^|\.)(reddit\.com|redd\.it)$/.test(host)) return 'reddit'
    if (/(^|\.)(chatgpt\.com|chat\.openai\.com|gemini\.google\.com|perplexity\.ai|claude\.ai|copilot\.microsoft\.com|grok\.com)$/.test(host)) return 'ai'
    if (host === location.hostname) return 'internal'
    if (/(^|\.)(facebook\.com|fb\.com|fb\.me|messenger\.com)$/.test(host)) return 'facebook'
    if (/(^|\.)github\.com$/.test(host)) return 'github'
    if (/(^|\.)(google\.(com|co\.il|[a-z]{2})|bing\.com|duckduckgo\.com)$/.test(host)) return 'search'
    if (/(^|\.)(t\.co|x\.com|linkedin\.com|instagram\.com|threads\.net)$/.test(host)) return 'social'
    return 'other'
  }
  const prefix = [page,lang,source(),innerWidth < 790 ? 'small' : 'wide'].join('_')
  const events = new Set('view engaged half end plan build grow setup guest followup invite share card brief resume hello contact start guide about handbook learn intent film playa repo language firstcopy blog explore watch watched falafel sfx village character pardes portrait service graph prophecy fieldnotes radar playstart playfinish challenge'.split(' '))
  const seen = new Set()
  const base = 'projects/bizcupid-metrics-74a6/databases/(default)/documents'
  function count(action) {
    if (!known || !enabled || !events.has(action) || seen.has(action)) return
    try { if (localStorage.getItem(key)) return } catch { return }
    seen.add(action)
    send(action)
    if (['guest','setup'].includes(action)) count('firstcopy')
  }
  function send(action) {
    const now = new Date()
    const day = [now.getUTCFullYear(),now.getUTCMonth()+1,now.getUTCDate()].join('-')
    const document = base + '/days/' + day + '/counts/' + prefix + '_' + action
    const transform = {document, fieldTransforms:[{fieldPath:'n',increment:{integerValue:'1'}}]}
    fetch('https://firestore.googleapis.com/v1/' + base + ':commit', {
      method:'POST', body:JSON.stringify({writes:[{transform}]}), keepalive:true,
      credentials:'omit', referrerPolicy:'no-referrer', redirect:'error'
    }).catch(() => {})
  }
  window.bizCount = count
  // Per-link activations: every activation counts (not once per page). The tag is a fixed
  // data-link code or the link's DOM ordinal; nothing is read from href, text or the URL.
  const linkTag = /^(link[a-p]{12}|lcard[a-z]{1,8}|l(?:offer|need)[a-z]{1,24}|lextra[a-z]{1,6})$/
  const xlink = 'http://www.w3.org/1999/xlink'
  const hasHref = el => el.hasAttribute('href') || !!el.hasAttributeNS?.(xlink,'href')
  const base26 = n => { let s = ''; do { s = String.fromCharCode(97 + n % 26) + s; n = Math.floor(n / 26) } while (n > 0); return s }
  function countLink(e) {
    try {
      if (e.type === 'click' ? e.button !== 0 : e.button !== 1) return
      if (!enabled) return
      try { if (localStorage.getItem(key)) return } catch { return }
      const link = typeof e.target?.closest === 'function' ? e.target.closest('a, area') : null
      if (!link || !hasHref(link)) return
      let action = link.getAttribute('data-link')
      if (!action || !linkTag.test(action)) {
        const ordinal = Array.prototype.filter.call(document.querySelectorAll('a, area'),hasHref).indexOf(link)
        if (ordinal < 0 || ordinal > 26 ** 6 - 1) return
        action = 'lextra' + base26(ordinal)
      }
      if (linkTag.test(action)) send(action)
    } catch {}
  }
  document.addEventListener('click',countLink,{capture:true,passive:true})
  document.addEventListener('auxclick',countLink,{capture:true,passive:true})
  const visit = () => {
    if (document.visibilityState !== 'visible') return
    count('view')
    document.removeEventListener('visibilitychange',visit)
  }
  document.addEventListener('visibilitychange',visit)
  visit()
  let start = 0, remaining = 20000, timer
  function activeTime() {
    if (timer) {
      clearTimeout(timer)
      remaining -= performance.now()-start
      timer = null
    }
    if (document.visibilityState === 'visible') {
      start = performance.now()
      timer = setTimeout(() => {
        count('engaged')
        document.removeEventListener('visibilitychange',activeTime)
      },remaining)
    }
  }
  activeTime()
  document.addEventListener('visibilitychange',activeTime)
  addEventListener('scroll', () => {
    const depth = (scrollY + innerHeight) / document.documentElement.scrollHeight
    if (depth >= .5) count('half')
    if (depth >= .9) count('end')
  },{passive:true})
  document.addEventListener('click', e => {
    const link = e.target.closest('a')
    if (link) count(link.dataset.count || (link.matches('.language') ? 'language' : ''))
  })
})()
