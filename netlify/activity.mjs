import {createHash} from 'node:crypto'
import catalog from '../skills/opportunity-scout/scripts/skills.json' with {type:'json'}

const day = 86400000
const date = t => new Date(t).toISOString().slice(0, 10)
const legacy = /^(\d{4}-\d{2}-\d{2})\/([a-f0-9]{64})$/
const shared = /^skills\/([a-f0-9]{64})\/(\d{4}-\d{2}-\d{2})\/([a-z,]+)$/
const digest = id => createHash('sha256').update('scout-v1:'+id).digest('hex')
const response = (value, status=200) => Response.json(value, {
  status, headers: {'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff'}
})

function valid(tags) {
  return Array.isArray(tags) && tags.length <= 3 && new Set(tags).size === tags.length &&
    tags.every(t => typeof t === 'string' && Object.hasOwn(catalog,t))
}

function parse(key) {
  const old = legacy.exec(key)
  if (old) return {date:old[1], hash:old[2], tags:[]}
  const entry = shared.exec(key)
  if (!entry) return
  const tags = entry[3].split(',')
  if (valid(tags)) return {date:entry[2], hash:entry[1], tags}
}

// The list operation returns keys, so the public read needs no per-install fetches.
// Only a random ID digest, UTC date and fixed category codes enter storage.
async function totals(store, now) {
  const {blobs} = await store.list()
  const first = date(now - 6*day), today = date(now)
  const active = new Map()
  for (const blob of blobs) {
    const item = parse(blob.key)
    if (!item || item.date < first || item.date > today) continue
    const prior = active.get(item.hash)
    if (!prior || prior.date < item.date) active.set(item.hash,item)
    else if (prior.date === item.date) {
      // Concurrent conflicting updates should undercount rather than combine skills.
      prior.tags = prior.tags.filter(tag => item.tags.includes(tag))
    }
  }
  const counts = new Map()
  for (const {tags} of active.values())
    for (const tag of tags) counts.set(tag,(counts.get(tag) || 0)+1)
  const skills = [...counts].map(([id,count]) => ({
    id, en:catalog[id][0], he:catalog[id][1], count
  })).sort((a,b) => b.count-a.count || a.id.localeCompare(b.id))
  return response({count:active.size, from:first, through:today, skills})
}

export async function activity(request, store, now = Date.now()) {
  if (request.method === 'GET') return totals(store,now)
  const remove = request.method === 'DELETE'
  if (request.method !== 'POST' && !remove) return response({error:'method'},405)
  if (request.headers.get('content-type') !== 'application/json' ||
      request.headers.has('origin') || Number(request.headers.get('content-length')||0)>192)
    return response({error:'invalid request'},400)
  let body
  try {
    const raw = await request.text()
    if (raw.length <= 192) body = JSON.parse(raw)
  } catch {}
  if (!body || typeof body.id !== 'string' || !/^[a-f0-9]{64}$/.test(body.id) ||
      !Object.keys(body).every(k => k==='id' || (!remove && k==='skills')) ||
      (Object.hasOwn(body,'skills') && !valid(body.skills)))
    return response({error:'invalid fields'},400)

  const hash = digest(body.id)
  const prefix = 'skills/'+hash+'/'
  if (remove) {
    const {blobs} = await store.list()
    await Promise.all(blobs.filter(b => parse(b.key)?.hash===hash).map(b=>store.delete(b.key)))
    return response({removed:true})
  }
  const tags = (body.skills || []).sort()
  const plain = date(now)+'/'+hash
  const dest = tags.length ? prefix+date(now)+'/'+tags.join(',') : plain
  // Clear old labels on a change, even when there was a check-in earlier today.
  const {blobs} = await store.list({prefix})
  await store.set(dest,'1')
  const stale = blobs.filter(b => b.key.startsWith(prefix) && b.key !== dest).map(b => b.key)
  if (tags.length) stale.push(plain)
  await Promise.all(stale.map(k => store.delete(k)))
  return response({recorded:true})
}

export async function prune(store, now=Date.now()){
  const {blobs}=await store.list()
  const expired=blobs.filter(b=>parse(b.key)?.date < date(now-6*day))
  for(let i=0;i<expired.length;i+=20)
    await Promise.all(expired.slice(i,i+20).map(b=>store.delete(b.key)))
}
