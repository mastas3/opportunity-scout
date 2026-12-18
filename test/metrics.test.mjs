import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
const read = file => readFileSync(new URL('../' + file,import.meta.url),'utf8')

function visit(options={}) {
  const calls=[]
  const env={
    window:{}, location:new URL('https://bizcupid.com/he/?fbclid=EXAMPLE&personal=SECRET#private'),
    URLSearchParams,URL,innerWidth:390,
    document:{documentElement:{lang:'he'},referrer:'https://example.com/private',getElementById(){},
      visibilityState:'visible',addEventListener(){},removeEventListener(){}},
    addEventListener(){},navigator:{},localStorage:{getItem(){return null}},
    setTimeout(){},performance:{now(){return 0}},
    fetch:async (url, init) => { calls.push({url,init}) },...options
  }
  runInNewContext(read('docs/metrics.js'),env)
  return {calls,count:env.window.bizCount}
}
test('only known metric buckets leave the site and copies count once per page',()=>{
  const {calls,count}=visit()
  for(const action of ['guest','guest','setup','SECRET','contact']) count(action)
  assert.equal(calls.length,5)
  assert.doesNotMatch(JSON.stringify(calls),/EXAMPLE|SECRET|private|example\.com/)
  for(const {url,init} of calls) {
    assert.equal(new URL(url).origin,'https://firestore.googleapis.com')
    assert.equal(init.credentials,'omit')
    assert.equal(init.referrerPolicy,'no-referrer')
    const {transform} = JSON.parse(init.body).writes[0]
    assert.match(transform.document,/\/counts\/home_he_facebook_small_(guest|view|firstcopy|setup|contact)$/)
    assert.deepEqual(transform.fieldTransforms,[{fieldPath:'n',increment:{integerValue:'1'}}])
  }
})
test('privacy preferences, disabled storage and preview sites suppress metrics',()=>{
  for(const opts of [{navigator:{doNotTrack:'1'}},{navigator:{globalPrivacyControl:true}},
    {localStorage:{getItem(){return '1'}}},{localStorage:{getItem(){throw Error()}}},
    {location:new URL('https://example.com/')}]) {
    const {calls,count}=visit(opts)
    count?.('brief')
    assert.equal(calls.length,0)
  }
})
test('every entry has the same localized gallery and privacy control',()=>{
  for(const page of ['','en/','he/','gap/','he/gap/','about/','he/about/']){
    const html=read('docs/'+page+'index.html')
    const about=html.match(/class="who" data-count="about" href="([^"]+)"/)[1]
    assert.equal(new URL(about,'https://bizcupid.com/'+page).pathname,page.startsWith('he/')?'/he/about/':'/about/')
    assert.equal(html.match(/id="counts-toggle"/g).length,1)
    for(const item of ['learn','film','intent','playa','falafel','sfx','village','character','pardes','portrait','service','graph','prophecy','fieldnotes','radar']){
      assert.ok(html.includes('more/'+item+'.webp'))
      assert.ok(readFileSync(new URL('../docs/more/'+item+'.webp',import.meta.url)).length>0)
    }
  }
})

test('article views use fixed codes and do not expose lab input or search terms',()=>{
  const {calls,count} = visit({location:new URL('https://bizcupid.com/he/blog/time-saved/?fee=72482')})
  count('explore')
  count('explore')
  count('72482')
  assert.equal(calls.length,2)
  assert.doesNotMatch(JSON.stringify(calls),/72482|time-saved/)
  for(const {init} of calls){
    const path = JSON.parse(init.body).writes[0].transform.document
    assert.match(path,/\/counts\/pricing_he_other_small_(view|explore)$/)
  }
  const unknown = visit({location:new URL('https://bizcupid.com/he/blog/private/')})
  assert.equal(unknown.calls.length,0)
})

test('featured products and the Human Design row use anonymous, allowlisted click counters',()=>{
  const {calls,count} = visit()
  const rules=read('analytics/firestore.rules')
  const keys=['pardes','portrait','service','graph','prophecy','fieldnotes','radar']
  for (const key of keys){
    count(key)
    count(key)
    assert.ok(rules.includes('|'+key+'|') || rules.includes('|'+key+')'))
  }
  assert.equal(calls.length,keys.length+1)
  assert.doesNotMatch(JSON.stringify(calls),/pardes\.studio|#\/portrait|2027prophecy|netlify|\.vercel/)
  for (const [idx,key] of keys.entries()) {
    assert.ok(JSON.parse(calls[idx+1].init.body).writes[0].transform.document.endsWith('_'+key))
  }
})

test('guide visits distinguish Reddit, search and AI referrals using fixed codes only',()=>{
  const url='https://bizcupid.com/blog/find-a-marketing-partner/'
  for(const [tag,referrer,expected] of [
    ['reddit','','reddit'],['chatgpt.com','','ai'],['','https://old.reddit.com/r/SideProject','reddit'],
    ['','https://www.perplexity.ai/search/PRIVATE','ai'],['','https://gemini.google.com/app/PRIVATE','ai'],
    ['','https://www.google.co.il/search?q=PRIVATE','search'],['','https://fauxreddit.com','other'],
    ['','https://chatgpt.com.invalid','other'],['','https://bizcupid.com/','internal']
  ]){
    const {calls,count}=visit({location:new URL(url+'?utm_source='+tag+'&q=PRIVATE'),
      document:{documentElement:{lang:'en'},referrer,visibilityState:'visible',getElementById(){},addEventListener(){},removeEventListener(){}}})
    count('guest')
    const codes=calls.map(c=>JSON.parse(c.init.body).writes[0].transform.document.split('/').pop())
    assert.deepEqual(codes,['view','guest','firstcopy'].map(e=>'partner_en_'+expected+'_small_'+e))
    assert.doesNotMatch(JSON.stringify(calls),/PRIVATE|utm_source|SideProject|chatgpt\.com|find-a-marketing-partner/)
  }
})
