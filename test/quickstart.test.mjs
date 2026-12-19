// Quick starts. A private Messenger opener on the GAP guides and a card draft at the end of the install reply.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'

const read = file => readFileSync(new URL('../'+file,import.meta.url),'utf8')
const MESSENGER = 'https://m.me/stas.maksin'
const PROFILE = 'https://www.facebook.com/stas.maksin'
const INTRO = 'https://github.com/mastas3/opportunity-scout/issues/1'
const guides = [
  {file:'docs/gap/index.html',he:false},
  {file:'docs/he/gap/index.html',he:true}
]
const homes = ['docs/index.html','docs/en/index.html','docs/he/index.html']
const anchors = markup => [...markup.matchAll(/<a\b([^>]*)>/g)].map(found => found[1])
const attr = (tag,name) => (tag.match(new RegExp('(?:^|\\s)'+name+'="([^"]*)"')) || [])[1]
const section = (markup,id) => {
  const from = markup.indexOf('<section id="'+id+'"')
  assert.ok(from >= 0,'missing section '+id)
  return markup.slice(from,markup.indexOf('</section>',from))
}
const area = (markup,id) => markup.match(new RegExp('<textarea id="'+id+'"([^>]*)>([\\s\\S]*?)</textarea>'))

test('the GAP intro offers a private Messenger link before the deeper steps',()=>{
  for (const {file} of guides){
    const markup = read(file)
    const intro = markup.slice(markup.indexOf('<div class="intro">'),markup.indexOf('<div id="draft"'))
    assert.equal(markup.split('id="quick"').length,2,file)
    assert.ok(intro.includes('id="quick"'),file+' keeps the shortcut in the top intro')
    assert.ok(intro.indexOf('id="quick"') < intro.indexOf('<ol class="path"'),file)
    const links = anchors(intro)
    const messenger = links.filter(tag => attr(tag,'href') === MESSENGER)
    assert.equal(messenger.length,1,file)
    assert.equal(attr(messenger[0],'data-count'),'contact',file)
    assert.equal(attr(messenger[0],'target'),undefined,file)
    assert.equal(attr(messenger[0],'download'),undefined,file)
    const profile = links.filter(tag => attr(tag,'href') === PROFILE)
    assert.equal(profile.length,1,file+' keeps the profile fallback beside the shortcut')
    assert.equal(attr(profile[0],'data-count'),'contact',file)
    // The public GitHub route stays and comes later.
    assert.ok(markup.indexOf(INTRO) > markup.indexOf('id="quick"'),file)
    assert.ok(section(markup,'hello').includes(INTRO),file)
  }
})

test('Messenger links carry no text, query or fragment',()=>{
  for (const {file} of guides){
    const markup = read(file)
    const found = [...markup.matchAll(/https:\/\/(?:m\.me|www\.messenger\.com|messenger\.com)[^"\s<]*/g)].map(hit => hit[0])
    assert.ok(found.length > 0,file)
    for (const url of found) assert.equal(url,MESSENGER,file)
    for (const tag of anchors(markup)){
      const href = attr(tag,'href') || ''
      if (href.includes('facebook.com') || href.includes('m.me')) assert.doesNotMatch(href,/[?#]/,file)
    }
    assert.doesNotMatch(markup,/http-equiv="refresh"|\sautofocus|<form|<input/i,file)
  }
})

test('the opener is one visible neutral sentence with a progressive copy button',()=>{
  const texts = []
  for (const {file,he} of guides){
    const markup = read(file)
    const found = area(markup,'opener')
    assert.ok(found,file)
    const [,attrs,text] = found
    assert.match(attrs,/\sreadonly\b/,file)
    assert.doesNotMatch(attrs,/\shidden\b|aria-hidden="true"/,file)
    assert.match(attrs,/aria-label="[^"]{8,}"/,file)
    assert.match(attrs,he ? /dir="rtl"/ : /dir="ltr"/,file)
    assert.equal(text,text.trim(),file)
    assert.doesNotMatch(text,/\n/,file)
    assert.equal(text.split(/[.!?]/).filter(part => part.trim()).length,1,file+' opener is one sentence')
    assert.ok(text.length >= 30 && text.length <= 120,file)
    assert.ok(text.includes('GAP'),file)
    assert.match(text,he ? /[\u0590-\u05ff]/ : /^Hi Stas/,file)
    // No project details, links or handles in the ready text.
    assert.doesNotMatch(text,/https?:|www\.|@|#|[:;]/,file)
    texts.push(text)
    const button = markup.match(/<button\b[^>]*data-copy="opener"[^>]*>/g)
    assert.equal(button.length,1,file)
    assert.match(button[0],/type="button"/,file)
    assert.match(button[0],/\shidden>$/,file)
    assert.match(button[0],/aria-describedby="opener-status"/,file)
    assert.match(markup,/<span class="status" role="status" id="opener-status"><\/span>/,file)
    // The manual path and the agreement are stated beside it.
    const quick = markup.slice(markup.indexOf('id="quick"'),markup.indexOf('<ol class="path"'))
    assert.match(quick,he ? /שולחים בעצמכם/ : /send it yourself/,file)
    assert.match(quick,he ? /שום דבר לא נשלח/ : /Nothing is sent/,file)
    assert.match(quick,he ? /רק אם שנינו מסכימים/ : /only if we both agree/,file)
    assert.match(quick,he ? /מסמנים/ : /Select the sentence/,file)
  }
  assert.notEqual(texts[0],texts[1])
})

test('old GAP anchors still resolve and the guide link reaches the shortcut',()=>{
  for (const {file} of guides){
    const markup = read(file)
    for (const id of ['start','draft','hello','gap','example','again','brief','resume','projects']){
      assert.equal(markup.split(' id="'+id+'"').length,2,file+' #'+id)
    }
    assert.ok(markup.indexOf('id="start"') < markup.indexOf('id="quick"'),file)
    assert.ok(section(markup,'start').includes('id="quick"'),file)
    for (const id of ['gap','hello']){
      assert.ok(anchors(section(markup,id)).some(tag => attr(tag,'href') === '#quick'),file+' #'+id+' links to the shortcut')
    }
    // The deeper private agent prompts stay.
    for (const id of ['brief','resume']){
      assert.ok(area(markup,id)[2].trim().length > 200,file+' '+id)
      assert.equal(markup.split('data-copy="'+id+'"').length,2,file)
    }
  }
})

test('the GAP script copies only on a click and counts with allowlisted events',()=>{
  const script = read('docs/gap/gap.js')
  assert.equal(script.split('addEventListener(').length,2)
  assert.match(script,/addEventListener\('click'/)
  assert.equal(script.split('clipboard.writeText').length,2)
  assert.ok(script.indexOf("addEventListener('click'") < script.indexOf('clipboard.writeText'))
  for (const banned of ['window.open','location.','.click()','fetch(','XMLHttpRequest','sendBeacon','m.me','facebook','setTimeout','setInterval','.submit(']){
    assert.ok(!script.includes(banned),banned)
  }
  // Manual fallback selects the visible text.
  assert.ok(script.includes('field.select()'))
  assert.match(script,/opener:\s*'invite'/)
  const events = read('docs/metrics.js').match(/new Set\('([^']+)'\.split/)[1].split(' ')
  for (const name of ['contact','invite','brief','resume','hello']) assert.ok(events.includes(name),name)
  assert.ok(!events.includes('opener') && !events.includes('messenger'))
  const rules = read('analytics/firestore.rules')
  for (const name of events) assert.ok(rules.includes('|'+name+'|') || rules.includes('('+name+'|'),name)
  for (const {file} of guides){
    const counted = [...read(file).matchAll(/data-count="([^"]+)"/g)].map(found => found[1])
    for (const name of counted) assert.ok(events.includes(name),file+' '+name)
  }
})

test('both GAP guides load the same fresh local assets',()=>{
  const versions = guides.map(({file}) => {
    const markup = read(file)
    const css = markup.match(/gap\.css\?v=(\d+)"/)[1]
    const js = markup.match(/gap\.js\?v=(\d+)"/)[1]
    assert.equal(markup.split('gap.css?v=').length,2,file)
    assert.equal(markup.split('gap.js?v=').length,2,file)
    return css+' '+js
  })
  assert.equal(versions[0],versions[1])
  const [css,js] = versions[0].split(' ').map(Number)
  assert.ok(css >= 3 && js >= 2)
  assert.match(read('docs/gap/gap.css'),/\.quick\{/)
})

test('the install prompt asks for a private card draft as part 5 in the same paste',()=>{
  const versions = new Set()
  for (const file of homes){
    const he = file.includes('/he/')
    const markup = read(file)
    const parts = area(markup,'setup')[2].trim().split(/\n\s*\n/)
    assert.equal(parts.length,3,file)
    const [install,first,consent] = parts
    assert.match(first,he ? /חלק 5/ : /part 5/,file)
    assert.match(first,he ? /טיוטה פרטית/ : /private draft/,file)
    assert.match(first,he ? /כרטיס הרשת האופציונלי/ : /optional network card/,file)
    assert.match(first,he ? /לבדיקה שלי/ : /for me to review/,file)
    assert.doesNotMatch(install+consent,/part 5|חלק 5/,file)
    // Publishing still needs its own approval.
    assert.ok(consent.includes(he ? 'פרסום ב־GitHub' : 'publishing anything on GitHub'),file)
    assert.doesNotMatch(parts.join('\n'),/review-link|"kind"/,file)
    const tip = markup.match(/<p class="tip">([\s\S]*?)<\/p>/)[1]
    assert.match(tip,he ? /טיוטה פרטית/ : /private draft/,file)
    assert.match(tip,he ? /לא מפרסמת כלום/ : /posts nothing/,file)
    // The guest prompt keeps working without the helper.
    const guest = area(markup,'guestPrompt')[2]
    assert.ok(guest.includes('[Scout] Joined') && !guest.includes('discover --network'),file)
    versions.add(markup.match(/scout\.js\?v=(\d+)"/)[1])
  }
  assert.equal(versions.size,1)
  assert.ok(Number([...versions][0]) >= 96)
  const script = read('docs/scout.js')
  assert.match(script,/setup: localize\('[^']*טיוטה פרטית[^']*', 'Copied\.[^']*private network card draft[^']*'\)/)
})

test('the skill drafts the card privately and joins only after an approved, verified publish',()=>{
  const skill = read('skills/opportunity-scout/SKILL.md')
  const from = skill.indexOf('### When the install prompt asks for a card draft')
  assert.ok(from > skill.indexOf('## The first reply') && from < skill.indexOf('## First useful result'))
  const part = skill.slice(from,skill.indexOf('## First useful result'))
  for (const phrase of [
    'An ordinary match request keeps part 5',
    'no questionnaire',
    'existing `draft` command locally with JSON on stdin',
    '"guest":true',
    'exact public title and body',
    'GitHub account',
    'visibility',
    'Never guess an account',
    'do not look up accounts, store the draft or send it',
    'skip the duplicate',
    'reuse that card',
    'one focused question',
    'draft --review-link',
    'explicit approval',
    'read the card back',
    'before saying the user joined',
    'invite --card N',
    'stay private'
  ]) assert.ok(part.includes(phrase),phrase)
  assert.doesNotMatch(part,/;/)
  // The ordinary reply and the standing rules are unchanged.
  assert.match(skill,/5\. The next draft, ready and unsent\./)
  assert.match(skill,/Never create a card on install alone\./)
  assert.match(skill,/Never announce an install or imply automatic membership\./)
  for (const doc of [read('docs/llms.txt'),read('README.md')]){
    assert.match(doc,/part 5/)
    assert.match(doc,/private (?:card draft|draft of the optional network card)/)
    assert.match(doc,/existing `?draft`? command/)
    assert.match(doc,/ordinary match request keeps the usual unsent draft/)
    assert.match(doc,/read(?:s|ing) (?:the card|it) back/)
  }
})

test('a mobile handoff requires another tap and transfers only the install text', async () => {
  for (const file of homes) assert.match(read(file),/<button[^>]+id="share-setup"[^>]+hidden>/)
  const {runInNewContext} = await import('node:vm')
  const script = read('docs/scout.js').split('const catalogUrl')[0]
  for (const width of [375,1240]) {
    const listeners = {}, calls = [], counts = [], clipboard = []
    const transfer = {hidden:true,addEventListener:(key,fn)=>{listeners.share=fn}}
    const button = {dataset:{source:'setup'},getAttribute:()=>'m2',querySelector:()=>({textContent:'Copy'}),
      closest:()=>null,classList:{toggle(){}},addEventListener:(key,fn)=>{listeners.copy=fn}}
    const els = {setup:{id:'setup',value:'Install the pinned version'},m2:{},'share-setup':transfer}
    const document = {documentElement:{lang:'en'},getElementById:key=>els[key],querySelectorAll:()=>[button]}
    const navigator = {clipboard:{writeText:async text=>clipboard.push(text)},share:async msg=>calls.push({...msg})}
    runInNewContext(script,{document,navigator,window:{innerWidth:width,bizCount:key=>counts.push(key)},clearTimeout(){},setTimeout(){}})
    await listeners.share()
    assert.deepEqual(calls,[])
    await listeners.copy()
    assert.equal(transfer.hidden,width>=790)
    assert.deepEqual(clipboard,['Install the pinned version'])
    assert.deepEqual(counts,['setup'])
    assert.deepEqual(calls,[])
    if (width<790) {
      els.setup.value='different content after copy'
      navigator.share=async()=>{throw Object.assign(new Error(),{name:'AbortError'})}
      await listeners.share()
      assert.deepEqual(counts,['setup'])
      navigator.share=async msg=>calls.push({...msg})
      await listeners.share()
      assert.deepEqual(calls,[{text:'Install the pinned version'}])
      assert.deepEqual(counts,['setup','share'])
    }
  }
})
