import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'

const text = name => readFileSync(new URL('../'+name,import.meta.url),'utf8')
test('the public entry points and agent guide agree on BizCupid, version and routes',()=>{
  const guide=text('docs/llms.txt')
  const rev=guide.match(/tree\/([a-f0-9]{40})\/skills\/opportunity-scout/)[1]
  assert.ok(text('README.md').includes(rev))
  assert.ok(guide.includes('discover --network') && guide.includes('[Scout] Joined'))
  assert.match(text('skills/opportunity-scout/agents/openai.yaml'),/display_name: ["']?BizCupid/)
  for(const f of ['docs/index.html','docs/en/index.html','docs/he/index.html']){
    const html=text(f)
    assert.ok(html.includes(rev))
    assert.match(html,/<title>[^<]*BizCupid/)
    assert.doesNotMatch(html,/Opportunity Scout/i)
    for(const id of ['guest','community','install']) assert.ok(html.includes('id="'+id+'"'))
    for(const match of html.matchAll(/(?:src|href)="([^"#:?]+)(?:\?[^"]*)?"/g)) {
      if(!match[1].endsWith('/')) {
        const file=new URL(match[1],new URL('../'+f,import.meta.url))
        assert.ok(readFileSync(file).length>0, match[1])
      }
    }
  }
})
