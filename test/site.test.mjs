import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
const read = file => readFileSync(new URL('../'+file,import.meta.url),'utf8')
test('the site and the agent use the same bilingual skills',()=>{
  assert.deepEqual(JSON.parse(read('docs/categories.json')),JSON.parse(read('skills/opportunity-scout/scripts/skills.json')))
})
test('all three paths install the same reviewed skill and start with a coding agent',()=>{
  const hashes = new Set()
  for (const file of ['index.html','en/index.html','he/index.html']){
    const s=read('docs/'+file)
    assert.ok(s.includes(file.startsWith('he/')?'lang="he" dir="rtl"':'lang="en" dir="ltr"'))
    assert.ok(s.indexOf('id="copy"') < s.indexOf('id="try"'))
    assert.ok(s.includes('Claude Code') && s.includes('Codex'))
    const pin=s.match(/\b[a-f0-9]{40}\b/)[0]
    assert.ok(read('README.md').includes(pin))
    hashes.add(pin)
  }
  assert.equal(hashes.size,1)
})
test('project examples are distinct from real network activity and privacy is explicit',()=>{
  for (const file of ['index.html','en/index.html','he/index.html']){
    const markup=read('docs/'+file)
    assert.match(markup,/skills\/opportunity-scout\b/)
    assert.doesNotMatch(markup,/subtitle|כתוביות|scout-facebook-he/i)
    assert.match(markup,/id="confirmed"/)
    assert.match(markup,/id="community"/)
    assert.match(markup,/approval|אישור/)
    assert.ok(markup.indexOf('id="examples"') < markup.indexOf('id="community"'))
    const lang = file.startsWith('he/') ? 'he' : 'en'
    assert.equal(markup.match(/<video /g).length,1)
    assert.ok(markup.includes('story/'+lang+'.mp4"'))
    assert.ok(markup.includes('story/'+lang+'.webp"'))
    assert.match(markup,/controls playsinline muted preload="none"/)
    assert.match(markup,/Fictional example|סיפור להמחשה/)
    assert.match(markup,/aria-describedby="story-text"/)
    assert.ok(markup.includes("media-src 'self'"))
    assert.equal(markup.includes('autoplay'),false)
    assert.ok(markup.includes('id="sky"'))
    assert.ok(markup.includes('<details id="options">'))
    for(const ext of ['mp4','webp']){
      const media = readFileSync(new URL('../docs/story/'+lang+'.'+ext,import.meta.url))
      assert.ok(media.length>1000 && media.length<600000)
    }
    for (const empty of ['<p id="people" hidden></p>','<p id="activity" hidden></p>','<ul id="skills" hidden></ul>','<ul id="wanted" hidden></ul>']){
      assert.ok(markup.includes(empty))
    }
  }
})
test('BizCupid explains the network, first customer, mutual consent and the no-match path',()=>{
  const logo = read('docs/pair.svg')
  assert.ok(logo.includes('#1c5661') && logo.includes('#c44d16'))
  assert.doesNotMatch(read('docs/scout.js'),/Opportunity Scout/)
  for (const file of ['index.html','en/index.html','he/index.html']){
    const markup = read('docs/'+file)
    const he = file.startsWith('he/')
    assert.match(markup,/<title>BizCupid · /)
    assert.doesNotMatch(markup,/Opportunity Scout/)
    assert.ok(markup.includes('<span class="biz">Biz</span><span class="cupid">Cupid</span>'))
    assert.ok(markup.includes(he ? 'כדאי לכם<br><em>להכיר.</em>' : 'You two<br><em>should meet.</em>'))
    assert.ok(markup.includes(he ? 'שידוכים עסקיים דרך סוכני AI' : 'Business matchmaking by AI agents.'))
    assert.ok(markup.includes(he ? 'מה קורה אם אין כרגע התאמה?' : 'What if there’s no match?'))
    assert.match(markup, he ? /לקוח משלם/ : /paying customer/)
    assert.match(markup, he ? /ששניכם אומרים כן/ : /until you both say yes/)
    assert.ok(markup.includes("default-src 'none'") && markup.includes("style-src 'self'") && markup.includes("script-src 'self'"))
    assert.doesNotMatch(markup,/\sstyle=|<style|\son[a-z]+=/)
    const base = file === 'index.html' ? '' : '../'
    for (const asset of ['pair.svg','letter.svg','orbit.js','scout.css','scout.js']){
      assert.ok(markup.includes('"'+base+asset))
    }
  }
})
test('anyone can invite a missing skill with a link that holds only catalog codes',()=>{
  const script = read('docs/scout.js')
  assert.ok(script.includes('/^#need-([a-z]+)$/') && script.includes('/^#pair-([a-z]+)-([a-z]+)$/'))
  assert.ok(script.includes("'#pair-'+offer+'-'+need") && script.includes("'#need-'+need"))
  for (const key of Object.keys(JSON.parse(read('docs/categories.json')))) assert.match(key,/^[a-z]+$/)
  for (const file of ['index.html','en/index.html','he/index.html']){
    const markup = read('docs/'+file)
    for(const id of ['invite','inviter','missing','bring','inviteText','copyInvite','shareInvite']){
      assert.equal(markup.split('id="'+id+'"').length,2)
    }
    assert.ok(markup.includes('href="#invite"'))
    assert.ok(markup.indexOf('id="community"') < markup.indexOf('id="invite"'))
    assert.ok(markup.indexOf('id="invite"') < markup.indexOf('id="guest"'))
  }
})
test('every entry point starts a temporary network check and shows both sides of the exchange',()=>{
  for (const file of ['index.html','en/index.html','he/index.html']){
    const markup = read('docs/'+file)
    const lang = file.startsWith('he/') ? 'he' : 'en'
    const prompt = markup.match(/<textarea id="setup"[^>]*>([\s\S]*?)<\/textarea>/)[1]
    assert.ok(prompt.includes('discover --network'))
    assert.match(prompt, /temporary|זמניים/)
    for(const id of ['skills','wanted','wanted-label']){
      assert.ok(markup.includes('id="'+id+'"'))
    }
    const card = 'share-'+lang+'.png'
    assert.ok(markup.includes('https://bizcupid.com/'+card))
    const png = readFileSync(new URL('../docs/'+card,import.meta.url))
    assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20)],[1200,630])
  }
})
test('network invitations, guest access and the pilot are reachable in each language',()=>{
  for (const file of ['index.html','en/index.html','he/index.html']){
    const markup = read('docs/'+file)
    for(const id of ['invited','guestPrompt','copyGuest','cards','shared','exchange','people']){
      assert.equal(markup.split('id="'+id+'"').length,2)
    }
    assert.ok(markup.includes('pilot compare'))
    const guest=markup.match(/<textarea id="guestPrompt"[^>]*>([\s\S]*?)<\/textarea>/)[1]
    assert.ok(guest.includes('https://github.com/mastas3/opportunity-scout/issues'))
    assert.ok(!guest.includes('discover --network'))
    assert.ok(guest.includes('[Scout] Joined') && !guest.includes('[Scout] Installed'))
    assert.match(guest,/Do not publish|אל תפרסם/)
  }
})
