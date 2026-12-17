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
