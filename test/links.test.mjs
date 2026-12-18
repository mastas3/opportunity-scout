// Behaviour of per-link click counting in docs/metrics.js, using a tiny fake DOM.
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
const read = file => readFileSync(new URL('../' + file,import.meta.url),'utf8')

class Node_ { constructor(){ this.parentNode=null; this.children=[] } }
class Element extends Node_ {
  constructor(tag,attrs={},ns='http://www.w3.org/1999/xhtml'){
    super(); this.tagName=ns.endsWith('svg')?tag:tag.toUpperCase(); this.localName=tag; this.nodeName=this.tagName
    this.namespaceURI=ns; this.attrs={...attrs}; this.nodeType=1; this.isConnected=true
    const self=this
    this.dataset=new Proxy({},{get:(_,k)=>typeof k==='string'?self.attrs['data-'+k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase())]:undefined,
      has:(_,k)=>('data-'+String(k)) in self.attrs})
    this.classList={contains:c=>(self.attrs.class||'').split(/\s+/).includes(c)}
  }
  get parentElement(){ return this.parentNode instanceof Element ? this.parentNode : null }
  get className(){ return this.attrs.class||'' }
  get id(){ return this.attrs.id||'' }
  getAttribute(k){ return k in this.attrs ? this.attrs[k] : null }
  hasAttribute(k){ return k in this.attrs }
  setAttribute(k,v){ this.attrs[k]=String(v) }
  append(...kids){ for(const k of kids){ k.parentNode=this; this.children.push(k) } return this }
  matches(selector){ return selector.split(',').some(s=>simple(this,s.trim().split(/\s+|>/).filter(Boolean).pop()||'')) }
  closest(selector){ for(let n=this;n instanceof Element;n=n.parentNode) if(n.matches(selector)) return n; return null }
  contains(other){ for(let n=other;n;n=n.parentNode) if(n===this) return true; return false }
  get ownerSVGElement(){ return this.namespaceURI.endsWith('svg') ? this : null }
}
class HTMLElement extends Element {}
class HTMLAnchorElement extends HTMLElement {}
class SVGElement extends Element {}
class SVGAElement extends SVGElement {}

function simple(el,sel){
  const m=sel.match(/^([a-zA-Z*]*)((?:[.#][\w-]+|\[[^\]]+\]|:not\([^)]*\))*)$/)
  if(!m) return false
  const [,tag,rest]=m
  if(tag && tag!=='*' && el.localName.toLowerCase()!==tag.toLowerCase()) return false
  for(const part of rest.match(/[.#][\w-]+|\[[^\]]+\]|:not\([^)]*\)/g)||[]){
    if(part[0]==='.' && !el.classList.contains(part.slice(1))) return false
    if(part[0]==='#' && el.id!==part.slice(1)) return false
    if(part[0]==='['){
      const [,k,op,v]=part.match(/^\[([\w-]+)(?:([~^$*|]?=)["']?([^"'\]]*)["']?)?\]$/)||[]
      if(!k || !el.hasAttribute(k)) return false
      const a=el.getAttribute(k)
      if(op==='=' && a!==v) return false
      if(op==='^=' && !a.startsWith(v)) return false
    }
    if(part.startsWith(':not(') && simple(el,part.slice(5,-1))) return false
  }
  return true
}

function page(options={}) {
  const calls=[], listeners=[], timers=[]
  const html=new HTMLElement('html',{lang:'he'}), body=new HTMLElement('body')
  html.lang=html.getAttribute('lang')
  html.append(body)
  const all=()=>{ const out=[]; const walk=n=>{ for(const c of n.children){ out.push(c); walk(c) } }; walk(html); return out }
  const listen=owner=>(type,fn,opts)=>listeners.push({owner,type,fn,capture:opts===true||!!opts?.capture})
  const unlisten=(type,fn)=>{ const i=listeners.findIndex(l=>l.type===type&&l.fn===fn); if(i>=0) listeners.splice(i,1) }
  const document={documentElement:html,body,referrer:'https://example.com/private',visibilityState:'visible',
    getElementById(id){ return all().find(e=>e.id===id)||null },
    querySelectorAll(sel){ return all().filter(e=>e.matches(sel)) },
    querySelector(sel){ return all().find(e=>e.matches(sel))||null },
    getElementsByTagName(tag){ return all().filter(e=>e.localName.toLowerCase()===tag.toLowerCase()) },
    get links(){ return all().filter(e=>e.localName==='a'&&e.hasAttribute('href')) },
    addEventListener:listen('document'),removeEventListener:unlisten}
  html.parentNode=document
  const window={addEventListener:listen('window'),removeEventListener:unlisten}
  const env={
    window,document,location:new URL('https://bizcupid.com/he/?fbclid=EXAMPLE&personal=SECRETQUERY#privatehash'),
    URLSearchParams,URL,innerWidth:390,innerHeight:800,scrollY:0,
    Element,HTMLElement,HTMLAnchorElement,SVGElement,SVGAElement,Node:Node_,
    addEventListener:listen('window'),removeEventListener:unlisten,
    navigator:{sendBeacon(url,data){ calls.push({url,init:{body:String(data)}}); return true }},
    localStorage:{getItem(){return null},setItem(){},removeItem(){}},
    setTimeout(fn){ timers.push(fn); return timers.length },clearTimeout(){},
    queueMicrotask,Promise,Date,Math,JSON,WeakMap,WeakSet,Map,Set,
    performance:{now(){return 0}},
    fetch:async (url,init) => { calls.push({url,init}) },...options
  }
  window.navigator=env.navigator
  runInNewContext(read('docs/metrics.js'),env)
  const fire=(type,target,extra={})=>{
    const path=[]; for(let n=target;n;n=n.parentNode) path.push(n)
    const event={type,target,button:0,buttons:0,detail:1,isTrusted:true,bubbles:true,cancelable:true,
      ctrlKey:false,metaKey:false,shiftKey:false,altKey:false,defaultPrevented:false,
      preventDefault(){ this.defaultPrevented=true },stopPropagation(){},stopImmediatePropagation(){},
      composedPath(){ return [...path,window] },...extra}
    const order=[...listeners.filter(l=>l.type===type&&l.capture),...listeners.filter(l=>l.type===type&&!l.capture)]
    for(const l of order) l.fn.call(l.owner==='document'?document:window,event)
    return event
  }
  const actions=()=>calls.map(({init})=>{
    try { return JSON.parse(init.body).writes[0].transform.document.split('/').pop() } catch { return String(init.body) }
  })
  const flush=async ()=>{
    for(let i=0;i<3;i++){
      await new Promise(r=>setImmediate(r))
      for(const fn of timers.splice(0)) { try { fn() } catch {} }
    }
    await new Promise(r=>setImmediate(r))
  }
  return {body,calls,fire,actions,flush,a:(attrs,parent=body,svg=false)=>{
    const el=svg?new SVGAElement('a',attrs,'http://www.w3.org/2000/svg'):new HTMLAnchorElement('a',attrs)
    parent.append(el); return el
  }}
}

const ofAction=(list,action)=>list.filter(a=>a===action||a.endsWith('_'+action)).length
const CODE='linkabcdefghijkl'

test('every primary or keyboard click on a coded link is counted and navigation is never blocked',async ()=>{
  const p=page()
  const link=p.a({'data-link':CODE,href:'https://example.com/secret?q=PRIVATE#frag'})
  const img=new HTMLElement('img'); link.append(img)
  const events=[p.fire('click',link),p.fire('click',img),p.fire('click',link,{detail:0})]
  await p.flush()
  assert.equal(ofAction(p.actions(),CODE),3)
  for(const e of events) assert.equal(e.defaultPrevented,false)
})

test('middle click counts once through auxclick and right click is ignored',async ()=>{
  const p=page()
  const link=p.a({'data-link':CODE,href:'/x/'})
  p.fire('auxclick',link,{button:1,buttons:4})
  p.fire('auxclick',link,{button:2,buttons:2})
  p.fire('click',link,{button:2})
  p.fire('contextmenu',link,{button:2})
  await p.flush()
  assert.equal(ofAction(p.actions(),CODE),1)
})

test('SVG anchors and dynamic card/orbit codes are counted; invalid codes never leave the page',async ()=>{
  const p=page()
  const svg=new SVGElement('svg',{},'http://www.w3.org/2000/svg'); p.body.append(svg)
  const orbit=p.a({'data-link':'lofferdesign',href:'#public-board'},svg,true)
  const text=new SVGElement('text',{},'http://www.w3.org/2000/svg'); orbit.append(text)
  p.fire('click',text)
  p.fire('click',p.a({'data-link':'lcardba',href:'https://github.com/x/issues/26'}))
  p.fire('click',p.a({'data-link':'lneedvideo',href:'#want-video'}))
  p.fire('click',p.a({'data-link':'EVILCODE',href:'/evil/'}))
  p.fire('click',p.a({'data-link':'link'+'a'.repeat(13),href:'/long/'}))
  await p.flush()
  const list=p.actions()
  for(const action of ['lofferdesign','lcardba','lneedvideo']) assert.equal(ofAction(list,action),1,action)
  assert.doesNotMatch(JSON.stringify(p.calls),/EVILCODE|EVIL|linka{13}/i)
})

test('uncoded links fall back to stable lextra codes without exposing link data',async ()=>{
  const p=page()
  const one=p.a({href:'https://example.com/secret?token=PRIVATE#frag'})
  one.textContent='SECRETTEXT'
  const two=p.a({href:'/other/'})
  p.fire('click',one); p.fire('click',one); p.fire('click',two)
  await p.flush()
  const extra=p.actions().map(a=>a.match(/(?:^|_)(lextra[a-z]*)$/)?.[1]).filter(Boolean)
  assert.equal(extra.length,3)
  for(const code of extra) assert.match(code,/^lextra[a-z]{1,6}$/)
  assert.equal(extra[0],extra[1])
  assert.notEqual(extra[0],extra[2])
  assert.doesNotMatch(JSON.stringify(p.calls),/example\.com|secret|PRIVATE|frag|SECRETTEXT|SECRETQUERY|privatehash|EXAMPLE|other/)
})

test('Do Not Track, Global Privacy Control and opt-out disable link counting',async ()=>{
  for(const opts of [{navigator:{doNotTrack:'1'}},{navigator:{globalPrivacyControl:true}},
    {localStorage:{getItem(){return '1'},setItem(){},removeItem(){}}}]){
    const p=page(opts)
    const link=p.a({'data-link':CODE,href:'/x/'})
    p.fire('click',link); p.fire('auxclick',link,{button:1})
    await p.flush()
    assert.equal(p.calls.length,0)
  }
})

test('a new page tracks link placements before it has any summary actions',async ()=>{
  const p=page({location:new URL('https://bizcupid.com/he/new-page/')})
  const link=p.a({'data-link':CODE,href:'/x/','data-count':'repo'})
  p.fire('click',link)
  await p.flush()
  assert.deepEqual(p.actions(),['otherpage_he_other_small_'+CODE])
})

test('a change of opt-out preference in another tab takes effect on the next click',async ()=>{
  let disabled=null
  const p=page({localStorage:{getItem(){return disabled}}})
  const link=p.a({'data-link':CODE,href:'/x/'})
  p.fire('click',link)
  disabled='1'
  p.fire('click',link)
  p.fire('auxclick',link,{button:1})
  await p.flush()
  assert.equal(ofAction(p.actions(),CODE),1)
})
