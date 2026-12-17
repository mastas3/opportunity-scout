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
    for (const stage of ['plan','build','grow']){
      assert.ok(markup.includes('aria-controls="'+stage+'"'))
      assert.ok(markup.includes('<article id="'+stage+'">'))
    }
    assert.equal(markup.match(/aria-pressed="true"/g).length,1)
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
    assert.ok(markup.includes('https://mastas3.github.io/opportunity-scout/'+card))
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
