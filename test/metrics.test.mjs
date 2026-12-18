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

const labs = {'who-connects-us':'bridge','600-metres':'radius','did-the-agent-forget':'memory','accidental-invention':'invent'}
const page = (lang,referrer='') => ({documentElement:{lang},referrer,visibilityState:'visible',
  getElementById(){},addEventListener(){},removeEventListener(){}})
const buckets = calls => calls.map(c=>JSON.parse(c.init.body).writes[0].transform.document.split('/').pop())
const pageRule = () => {
  const found = [...read('analytics/firestore.rules').matchAll(/\.matches\('([^']+)'\)/g)].map(m=>new RegExp(m[1]))
  assert.equal(found.length,2)
  return found
}

test('lab views and shares use fixed page codes in both languages without leaking slug, query or pair',()=>{
  for (const [slug,code] of Object.entries(labs)) {
    for (const lang of ['en','he']) {
      for (const tail of ['','index.html']) {
        const prefix = lang==='he' ? '/he' : ''
        const {calls,count} = visit({innerWidth:1280,document:page(lang),
          location:new URL('https://bizcupid.com'+prefix+'/blog/'+slug+'/'+tail+'?q=PRIVATE&utm_medium=SECRET#pair=moon.dog')})
        count('share')
        count('share')
        count('moon')
        count('pair')
        assert.deepEqual(buckets(calls),['view','share'].map(e=>code+'_'+lang+'_direct_wide_'+e),slug+lang+tail)
        assert.doesNotMatch(JSON.stringify(calls),/PRIVATE|SECRET|moon|dog|pair|blog|metres|forget|connects|accidental/)
        for (const {url,init} of calls) {
          assert.equal(url,'https://firestore.googleapis.com/v1/projects/bizcupid-metrics-74a6/databases/(default)/documents:commit')
          assert.equal(init.credentials,'omit')
          assert.equal(init.referrerPolicy,'no-referrer')
          assert.equal(init.redirect,'error')
          assert.deepEqual(Object.keys(JSON.parse(init.body).writes[0].transform),['document','fieldTransforms'])
        }
      }
    }
  }
})

test('shared invent pairs arrive as ordinary visits and never as an invite source',()=>{
  const {calls} = visit({document:page('en','https://www.facebook.com/PRIVATE'),
    location:new URL('https://bizcupid.com/blog/accidental-invention/#pair=nurses.kitchens')})
  assert.deepEqual(buckets(calls),['invent_en_facebook_small_view'])
  assert.doesNotMatch(JSON.stringify(calls),/nurses|kitchens|PRIVATE/)
})

test('near miss lab paths and other origins send no counters',()=>{
  for (const href of ['https://bizcupid.com/blog/who-connects-us','https://bizcupid.com/en/blog/600-metres/',
    'https://bizcupid.com/blog/did-the-agent-forget/extra/','https://bizcupid.com/he/blog/Accidental-Invention/',
    'https://bizcupid.com/blog/accidental-invention.html','https://bizcupid.com/blog/600-metres/x/index.html',
    'https://www.bizcupid.com/blog/who-connects-us/','http://bizcupid.com/blog/600-metres/']) {
    const {calls,count} = visit({document:page('en'),location:new URL(href)})
    count?.('share')
    assert.equal(calls.length,0,href)
  }
})

test('lab privacy preferences suppress views and shares',()=>{
  for (const opts of [{navigator:{doNotTrack:'1'}},{navigator:{globalPrivacyControl:true}},{navigator:{webdriver:true}},
    {window:{doNotTrack:'1'}},{localStorage:{getItem(){return '1'}}},{localStorage:{getItem(){throw Error()}}}]) {
    const {calls,count} = visit({document:page('he'),location:new URL('https://bizcupid.com/he/blog/600-metres/'),...opts})
    count?.('share')
    assert.equal(calls.length,0,JSON.stringify(opts))
  }
})

test('rules accept lab page codes with the unchanged event list only',()=>{
  const [links,pages] = pageRule()
  const src = read('docs/metrics.js')
  const events = src.match(/const events = new Set\('([a-z ]+)'\.split/)[1].split(' ')
  assert.equal(events.length,46)
  const ruleEvents = pages.source.split(')_(')[4].replace(/\)\$$/,'').split('|').filter(x=>/^[a-z]+$/.test(x))
  assert.deepEqual([...ruleEvents].sort(),[...events].sort())
  for (const code of Object.values(labs)) {
    assert.ok(!events.includes(code))
    for (const lang of ['en','he']) {
      for (const action of ['view','share','engaged','half','end','lextraa','linkabcdefghijkl']) {
        assert.ok(pages.test(code+'_'+lang+'_invite_small_'+action),code+action)
      }
      for (const bad of ['pair','moon','nurses','view_x','SECRET','']) {
        assert.ok(!pages.test(code+'_'+lang+'_direct_wide_'+bad),code+bad)
        assert.ok(!links.test(code+'_'+lang+'_direct_wide_'+bad),code+bad)
      }
      assert.ok(!pages.test(code+'x_'+lang+'_direct_wide_view'))
      assert.ok(!pages.test(code+'_fr_direct_wide_view'))
    }
  }
  for (const code of ['inventx','bridges','who-connects-us','600-metres']) assert.ok(!pages.test(code+'_en_direct_wide_view'),code)
  for (const [slug,code] of Object.entries(labs)) assert.ok(src.includes("'"+slug+"/':'"+code+"'"),slug)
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
