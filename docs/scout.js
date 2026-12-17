const he = document.documentElement.lang === 'he'
const localize = (a,b) => he ? a : b
const labels = {
  prompt: localize('הועתק! עכשיו מדביקים בצ׳אט חדש עם ChatGPT, Claude או Gemini ושולחים.', 'Copied. Paste into a new ChatGPT, Claude or Gemini chat and send.'),
  setup: localize('הועתק! עכשיו מדביקים ב־Codex או ב־Claude Code ושולחים.', 'Copied. Paste into Codex or Claude Code and send.')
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

const title = document.querySelector('#live span')
title.parentElement.hidden = false
const list = document.getElementById('skills')
const empty = document.getElementById('empty')
const about = document.getElementById('about-skills')
const standard = about.textContent
const setup = document.getElementById('setup')
const setupText = setup.value
function showAvailability(ready) {
  const info = ready ? standard : localize(
    'שיתוף תחומי ידע עדיין בתצוגה מקדימה. בינתיים אפשר לבקש מהסוכן ״תספור את ההתקנה שלי״ בלי לשתף תחומים.',
    'Skill sharing is still in preview. For now, you can tell your agent “Count this installation” without sharing skills.')
  if (about.textContent !== info) about.textContent = info
  about.nextElementSibling.hidden = !ready
  const text = ready ? setupText : setupText + localize(
    '\n\nשיתוף התחומים עדיין בתצוגה מקדימה. דלג עליו. אל תצרף אותי לספירה בלי הסכמה נפרדת.',
    '\n\nCategory sharing is still in preview. Skip it. Do not join the count without separate approval.')
  if (setup.value !== text) setup.value = text
}
showAvailability(false)
const url = location.hostname === 'mastas3.github.io' ? 'https://whoneedsthis.netlify.app/api/activity' : '/api/activity'
const validCount = n => Number.isSafeInteger(n) && n >= 0
let request, timer
async function update() {
  if (request) return
  request = new AbortController()
  const cancel = setTimeout(() => request.abort(), 10000)
  try {
    const res = await fetch(url, {cache:'no-store', signal:request.signal})
    if (!res.ok) throw Error()
    const data = await res.json()
    const {count,skills = []} = data
    const ready = Array.isArray(data.skills)
    if (!validCount(count) || !Array.isArray(skills)) throw Error()
    const rows = skills.map(skill => {
      const name = skill[he ? 'he' : 'en']
      if (typeof name !== 'string' || !validCount(skill.count) || skill.count < 1 || skill.count > count) throw Error()
      const row = document.createElement('li')
      const amount = document.createElement('b')
      amount.textContent = skill.count.toLocaleString()
      row.append(name,amount)
      return row
    })
    showAvailability(ready)
    const n = count.toLocaleString()
    const label = count === 1 ? localize('התקנה פעילה אחת','1 active installation') :
      localize(n+' התקנות פעילות',n+' active installations')
    if (title.textContent !== label) title.textContent = label
    list.replaceChildren(...rows)
    list.hidden = !rows.length
    empty.hidden = !ready || !!rows.length
  } catch {
    title.textContent = localize('הספירה אינה זמינה כרגע','Activity unavailable right now')
    list.hidden = empty.hidden = true
  } finally {
    clearTimeout(cancel)
    request = null
  }
}
function refresh() {
  clearInterval(timer)
  if (document.hidden) return
  update()
  timer = setInterval(update,60000)
}
document.addEventListener('visibilitychange',refresh)
refresh()
