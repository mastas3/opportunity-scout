// Each demo is self-contained. Only a fixed interaction name can reach the counters.
const he = document.documentElement.lang === 'he'
const get = id => document.getElementById(id)
const tried = () => window.bizCount?.('explore')

const choices = document.querySelector('.choices')
if (choices) {
  function show(rank) {
    for (const b of choices.querySelectorAll('button')) {
      const on = b.dataset.rank === rank
      b.setAttribute('aria-pressed',String(on))
      get(b.dataset.rank).hidden = !on
    }
  }
  choices.hidden = false
  show('reach')
  for (const b of choices.querySelectorAll('button')) b.addEventListener('click', () => {
    show(b.dataset.rank)
    tried()
  })
}

const counter = get('counter')
if (counter) {
  const items = [...counter.querySelectorAll('.tray span')]
  let presses, position, portions
  function reset() {
    presses = position = portions = 0
    draw()
  }
  function draw() {
    items.forEach((el,i) => el.classList.toggle('chosen', i === position))
    const end = portions === 2 ? (he ? ' · מוכן!' : ' · Served!') : ''
    get('progress').textContent = (he ?
      items[position].textContent+' · לחיצות '+presses+' · טחינה '+portions+' מתוך 2' :
      items[position].textContent+' · '+presses+' presses · Tahini '+portions+'/2') + end
  }
  function press(key) {
    if (key === 'reset') return reset()
    if (portions === 2) return
    tried()
    presses++
    if (key === 'next') position = Math.min(3,position+1)
    if (key === 'prev') position = Math.max(0,position-1)
    if (key === 'ok') {
      if (position === 3) portions++
      if (!get('keep').checked) position = 0
    }
    draw()
  }
  for (const button of counter.querySelectorAll('button')) button.addEventListener('click',()=>press(button.dataset.key))
  counter.addEventListener('keydown', e => {
    if (!['ArrowLeft','ArrowRight'].includes(e.key)) return
    e.preventDefault()
    press((e.key === 'ArrowRight') !== he ? 'next' : 'prev')
  })
  get('keep').addEventListener('change',reset)
  counter.hidden = false
  reset()
}

const calculator = get('calculator')
if (calculator) {
  function calculate() {
    const fields = [...calculator.querySelectorAll('input')]
    if (fields.some(f => f.value === '' || !f.validity.valid)) {
      get('result').textContent = he ? 'יש להזין בכל שדה מספר בין 0 ל־100,000.' : 'Enter a number from 0 to 100,000 in each field.'
      return
    }
    const [before, after, setup, hour, price] = fields.map(f => f.valueAsNumber)
    const minutes = 4 * (before-after) - setup
    const net = minutes * hour / 60 - price
    const format = new Intl.NumberFormat(he?'he-IL':'en-US',{maximumFractionDigits:2})
    const n = x => '\u2066' + format.format(x) + '\u2069'
    get('result').textContent = he ?
      'דקות נטו '+n(minutes)+' · ערך אחרי תשלום '+n(net) :
      'Net minutes '+n(minutes)+' · Value after fee '+n(net)
  }
  calculator.hidden = false
  calculator.addEventListener('input',()=>{calculate();tried()})
  calculate()
}

for (const clip of document.querySelectorAll('audio')) clip.addEventListener('play',()=>{
  for (const other of document.querySelectorAll('audio')) if (other!==clip) other.pause()
  tried()
})
for (const panel of document.querySelectorAll('.lab details')) panel.addEventListener('toggle',()=>{if(panel.open)tried()})

// The same prompt remains readable and selectable without JavaScript.
const pilotCopy = get('pilot-copy')
if (pilotCopy) {
  pilotCopy.hidden = false
  pilotCopy.addEventListener('click', async () => {
    const text = get('pilot-text')
    const status = get('pilot-status')
    try {
      await navigator.clipboard.writeText(text.textContent)
    } catch {
      get('pilot-brief').open = true
      window.getSelection()?.selectAllChildren(text)
      status.textContent = he ? 'אפשר להעתיק את הטקסט למעלה.' : 'Copy the text above.'
      return
    }
    status.textContent = he ? 'הועתק. מדביקים בצ׳אט של הפרויקט.' : 'Copied. Paste it into your project chat.'
    window.bizCount?.('guest')
  })
}
