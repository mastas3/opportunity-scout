const he = document.documentElement.lang === 'he'
const localize = (a,b) => he ? a : b
const labels = {
  prompt: localize('הועתק! עכשיו מדביקים בסוכן שבו התקנת את Opportunity Scout.', 'Copied. Paste into the coding agent where you installed Opportunity Scout.'),
  setup: localize('הועתק. מדביקים בצ׳אט שבו כבר עובדים ושולחים.', 'Copied. Paste in the chat where you already work and send.')
}

for (const button of document.querySelectorAll('button[data-source]')) {
  const source = document.getElementById(button.dataset.source)
  const status = document.getElementById(button.getAttribute('aria-describedby'))
  const text = button.querySelector('span')
  const original = text.textContent
  let timeout
  button.hidden = false
  button.addEventListener('click',async () => {
    let copied = false
    try {
      await navigator.clipboard.writeText(source.value)
      copied = true
    } catch {
      source.closest('details').open = true
      source.focus()
      source.select()
      source.setSelectionRange(0, source.value.length)
      try { copied = document.execCommand('copy') } catch {}
    }
    clearTimeout(timeout)
    status.textContent = copied ? labels[source.id] : localize('הטקסט מסומן. אפשר להעתיק אותו ידנית ולהדביק בצ׳אט.', 'The text is selected. Copy it manually and paste it into your chat.')
    button.classList.toggle('done',copied)
    text.textContent = copied ? localize('הועתק','Copied') : original
    timeout = setTimeout(() => {
      text.textContent = original
      button.classList.remove('done')
    }, 3000)
  })
}

const catalogUrl = new URL('categories.json', document.currentScript.src)
const summary = document.getElementById('confirmed')
const count = document.getElementById('n')
const activity = document.getElementById('activity')
const list = document.getElementById('skills')
const wanted = document.getElementById('wanted')
const wantedLabel = document.getElementById('wanted-label')
function increment(group, category, id) {
  if (!group.has(category)) group.set(category,new Set())
  group.get(category).add(id)
}
function renderCategories(target, group, catalog) {
  const rows = [...group].sort((a,b)=>b[1].size-a[1].size).map(([key,ids])=>{
    const row = document.createElement('li')
    const value = document.createElement('b')
    value.textContent = ids.size.toLocaleString()
    row.append(catalog[key][he?1:0],value)
    return row
  })
  target.replaceChildren(...rows)
  target.hidden = !rows.length
}
const endpoint = 'https://api.github.com/repos/mastas3/opportunity-scout/issues'
const issues = 'https://github.com/mastas3/opportunity-scout/issues/'
const prefix = '[Scout] Installed'
let timer, busy = false, last = 0
async function read(url, signal) {
  const response = await fetch(url, {credentials:'omit', referrerPolicy:'no-referrer', signal})
  if (!response.ok) throw Error('Unavailable')
  return response.json()
}

async function refresh() {
  if (busy || document.hidden || Date.now() - last < 60000) return
  busy = true
  last = Date.now()
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 18000)
  try {
    const catalog = await read(catalogUrl,controller.signal)
    const members = new Set(), offers = new Map(), needs = new Set(), requests = new Map()
    let partial = false
    for (let page=1; page<=10; page++) {
      const data = await read(endpoint+'?state=open&per_page=100&sort=updated&direction=desc&page='+page,controller.signal)
      if (!Array.isArray(data)) throw Error('Invalid response')
      for (const item of data) {
        if (!item || item.state !== 'open' || 'pull_request' in item || item.user?.type !== 'User' ||
            !Number.isSafeInteger(item.user.id) || item.user.id <= 0 || !Number.isSafeInteger(item.number) ||
            item.number <= 0 || item.html_url !== issues+item.number || typeof item.title !== 'string') continue
        const id = item.user.id
        if (item.title === prefix) { members.add(id); continue }
        const parts = item.title.split(' · ')
        const [, kind, key, need] = parts
        const project = kind === 'project'
        if (parts[0] !== prefix || !Object.hasOwn(catalog,key) ||
            (project ? parts.length !== 4 || !Object.hasOwn(catalog,need)
                     : parts.length !== 3 || !['offer','need'].includes(kind))) continue
        const message = typeof item.body === 'string' ? item.body.trim() : ''
        if ([...message].length < 4 || [...message].length > 160 ||
            /[@<>/]|https?:|www[.]|\d{5}|[a-z0-9]{30}|[\p{C}]|\s\s/iu.test(message)) continue
        members.add(id)
        const age = Date.now()-Date.parse(item.updated_at)
        if (item.locked || !Number.isFinite(age) || age > 30*86400000 || age < -600000) continue
        if (project || kind === 'need') {
          needs.add(item.number)
          increment(requests, project ? need : key, id)
        }
        if (kind === 'need') continue
        increment(offers, key, id)
      }
      if (data.length < 100) break
      if (page===10) partial = true
    }
    const total = members.size
    const numeral = total.toLocaleString(he?'he-IL':'en-US')+(partial?'+':'')
    const label = total===1 && !partial ? localize('חשבון אחד אישר התקנה','1 account confirmed installation') :
      localize(numeral+' חשבונות אישרו התקנה',numeral+' accounts confirmed installation')
    summary.textContent = label
    count.textContent = localize('מה אנשים מציעים','What people offer')
    renderCategories(list, offers, catalog)
    renderCategories(wanted, requests, catalog)
    wantedLabel.hidden = wanted.hidden
    activity.textContent = needs.size===1 ? localize('בקשה פתוחה אחת','1 open request') :
      localize( needs.size+' בקשות פתוחות',needs.size+' open requests')
    if (!offers.size) activity.textContent += localize(' · אין הצעות כרגע',' · No offers yet')
    if (partial) activity.textContent += localize(' · תוצאות חלקיות',' · Partial results')
    activity.hidden = false
  } catch {
    summary.textContent = localize('לנתוני הרשת','See network activity')
    count.textContent = localize('הנתונים זמנית לא זמינים','Live count temporarily unavailable')
    activity.hidden = list.hidden = wanted.hidden = wantedLabel.hidden = true
  } finally {
    clearTimeout(timeout)
    busy = false
  }
}
function visibility() {
  clearInterval(timer)
  if (!document.hidden) {
    refresh()
    timer = setInterval(refresh,125000)
  }
}
document.addEventListener('visibilitychange',visibility)
visibility()

// Leave all three examples readable without JavaScript.
const stages = document.querySelector('.stages')
if (stages) {
  const choices = [...stages.querySelectorAll('button')]
  function selectStage(selected) {
    for (const choice of choices) {
      choice.setAttribute('aria-pressed', String(choice === selected))
      document.getElementById(choice.getAttribute('aria-controls')).hidden = choice !== selected
    }
  }
  for (const choice of choices) choice.addEventListener('click', () => selectStage(choice))
  selectStage(stages.querySelector('[aria-pressed="true"]'))
  stages.hidden = false
}
