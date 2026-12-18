import {cases} from './cases.js?v=2'
import {game} from './deal.js'

const by = id => document.getElementById(id)
const he = document.documentElement.lang === 'he'
const t = (a,b) => he ? b : a
const letters = t('ABC','אבג')
const reduce = matchMedia('(prefers-reduced-motion: reduce)')
const alternative = document.querySelector('.language')
const readDeal = () => /^#deal-([0-9a-f]{8})$/.exec(location.hash)
const random = () => crypto.getRandomValues(new Uint32Array(1))[0]
let state, seed, scene, audio
const sound = by('sound')
let enabled = false
try { enabled = localStorage.getItem('bizcupid-play-sound') === 'on' } catch {}
function soundLabel(){
  sound.hidden = typeof AudioContext === 'undefined'
  sound.setAttribute('aria-pressed', String(enabled))
  sound.textContent = enabled ? t('Sound on','צליל פעיל') : t('Sound off','צליל כבוי')
}
function chime(notes) {
  if (!enabled) return
  try {
    audio ||= new AudioContext()
    audio.resume().catch(()=>{})
    notes.forEach((hz,index)=>{
      const wave=audio.createOscillator(), gain=audio.createGain()
      const time=audio.currentTime+index*.086
      wave.frequency.value=hz
      gain.gain.setValueAtTime(.0001,time)
      gain.gain.exponentialRampToValueAtTime(.046,time+.012)
      gain.gain.exponentialRampToValueAtTime(.0001,time+.32)
      wave.connect(gain).connect(audio.destination)
      wave.start(time)
      wave.stop(time+.34)
    })
  } catch {}
}
sound.addEventListener('click',()=>{
  enabled=!enabled
  try { localStorage.setItem('bizcupid-play-sound',enabled?'on':'off') } catch {}
  soundLabel()
  chime([440,660])
})
soundLabel()

function score(){
  by('round').textContent=t('Round '+state.number+' / 3','סיבוב '+state.number+' מתוך 3')
  by('score').textContent=t('Score '+state.total+' / 6','ניקוד '+state.total+' מתוך 6')
  Array.from(by('stamps').querySelectorAll('i')).forEach((el,i)=>{
    const mark=state.marks[i]
    el.textContent = mark===undefined ? String(i+1) : mark ? '♥' : '×'
    el.className = mark===undefined ? (i===state.number-1?'current':'') : mark?'win':'miss'
  })
}
function focus(id,scrollTarget){
  by(id).focus({preventScroll:true})
  const el=by(scrollTarget)
  const rect=el.getBoundingClientRect()
  if (rect.top<0 || rect.bottom>innerHeight) {
    el.scrollIntoView({block:'start',behavior:'instant'})
  }
}
function pop(){
  if(reduce.matches)return
  const parent=by('stamps')
  for(let i=0;i<16;i++){
    const angle=(i/16)*Math.PI*2
    const heart=document.createElement('span')
    heart.textContent = i%3?'♥':'✦'
    parent.append(heart)
    const tx=Math.round(105*Math.cos(angle)), ty=Math.round(74*Math.sin(angle))
    const anim=heart.animate([{transform:'scale(.3)'},{transform:'translate('+tx+'px,'+ty+'px) scale(1.2)',offset:.62},
      {transform:'translate('+tx+'px,'+(ty+36)+'px) scale(.8)',opacity:0}],{duration:720+i*12,easing:'ease-out'})
    anim.onfinish=()=>heart.remove()
  }
}
const buttons = Array.from(letters,(letter,i)=>{
  const btn=document.createElement('button')
  btn.type='button'
  const a=document.createElement('b'), label=document.createElement('span')
  a.textContent=letter
  label.append(document.createElement('strong'),document.createElement('span'))
  btn.append(a,label)
  by('picks').append(btn)
  btn.addEventListener('click',()=>pick(i))
  return btn
})

function draw(first=false){
  score()
  const card=cases[state.current.id]
  scene=card[t('en','he')]
  by('art').src=new URL('../more/'+card.art+'.webp',import.meta.url)
  by('case').textContent=scene[0]
  by('problem').textContent=scene[1]
  by('clue').hidden=false
  by('hint').hidden=true
  by('verdict').hidden=true
  by('project').className='project'
  buttons.forEach((button,index)=>{
    const [name,speech]=scene[state.current.order[index]]
    button.disabled=false
    button.hidden=false
    button.className=''
    button.querySelector('strong').textContent=name
    button.querySelector('span span').textContent=speech
    button.firstChild.textContent=letters[index]
  })
  if(!first)focus('case','deck')
}
function start(n,first=false){
  seed=n.toString(16).padStart(8,'0')
  state=game(n,cases.length)
  alternative.hash='deal-'+seed
  by('deck').hidden=false
  by('board').hidden=false
  by('finish').hidden=true
  by('manual').hidden=true
  by('notice').textContent=''
  draw(first)
}
by('clue').onclick=()=>{
  if(!state.reveal())return
  by('clue').hidden=true
  by('hint').textContent=scene[2]
  by('hint').hidden=false
  chime([392,523])
  focusHint()
}
function focusHint(){
  if(by('hint').getBoundingClientRect().bottom>innerHeight)
    by('hint').scrollIntoView({block:'nearest',behavior:'instant'})
  buttons[0].focus({preventScroll:true})
}
function pick(slot){
  if(!state.play(slot))return
  by('clue').hidden=true
  by('hint').hidden=true
  const hit=state.choice===5
  for (const [i,b] of buttons.entries()){
    b.disabled=true
    const best=state.current.order[i]===5
    b.hidden=!best && i!==slot
    b.className=best?'best':'wrong'
    b.firstChild.textContent=best?'✓':'×'
  }
  score()
  by('verdict').hidden=false
  by('grade').textContent=hit ? t('It’s a match!','יש התאמה!')+' \u2066+'+state.marks.at(-1)+'\u2069'
    : t('A better fit · ','חיבור מתאים יותר · ')+scene[5][0]
  by('why').textContent=(hit?'':scene[state.choice][2]+' ')+scene[5][2]
  by('advance').textContent=state.number===3 ? t('See my score','לתוצאה שלי') : t('Next project →','לפרויקט הבא ←')
  by('project').classList.add(hit?'matched':'passed')
  focus('grade','verdict')
  if(hit)pop()
  chime(hit?[523,659,784]:[392,311])
  window.bizCount?.('playstart')
}
by('advance').onclick=()=>{
  if(state.next()){draw();return}
  by('board').hidden=true
  by('finish').hidden=false
  const hits=state.marks.filter(Boolean).length
  by('headline').textContent=hits===3?t('Cupid would hire you.','קופידון היה מגייס אותך.') :
    hits===0?t('Another shot?','עוד ניסיון?'):t('A good eye for a match.','יש לך עין לחיבורים.')
  by('summary').textContent=t('Matches ','התאמות ')+hits+'/3 · '+t('Score ','ניקוד ')+state.total+'/6'
  focus('headline','deck')
  if(hits)pop()
  chime([392,523,659,784])
  window.bizCount?.('playfinish')
}
by('replay').onclick=()=>{
  let n=random()
  while(game(n,cases.length).current.id===state.current.id)n=(n+31)>>>0
  if(location.hash)history.replaceState(null,'',location.pathname+location.search)
  start(n)
}
by('challenge').onclick=async()=>{
  const url='https://bizcupid.com/'+(he?'he/':'')+'play/#deal-'+seed
  const msg=t('Who’s missing? I scored ','מי חסר פה? קיבלתי ')+state.total+'/6 '+
    state.marks.map(m=>m===2?'🧡':m===1?'💛':'◯').join('')+'\n'+t('Try my three projects','נסו את שלושת הפרויקטים שלי')+'\n'+url
  const round=state
  try {
    await navigator.clipboard.writeText(msg)
    if(round!==state)return
    by('notice').textContent=t('Copied. Send it to a friend.','הועתק. אפשר לשלוח לחברים.')
    by('manual').hidden=true
    window.bizCount?.('challenge')
  }catch{
    if(round!==state)return
    by('manual').hidden=false
    by('manual').value=msg
    by('manual').select()
    by('notice').textContent=t('Copy the selected challenge.','אפשר להעתיק את האתגר המסומן.')
  }
}
function loadDeal(){
  const shared=readDeal()
  start(shared?parseInt(shared[1],16):random(),true)
}
window.addEventListener('hashchange',loadDeal)
loadDeal()
