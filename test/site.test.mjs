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
