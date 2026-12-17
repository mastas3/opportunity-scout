import {createHash} from 'node:crypto'

const day = 86400000
const date = t => new Date(t).toISOString().slice(0, 10)
const key = /^(\d{4}-\d{2}-\d{2})\/([a-f0-9]{64})$/
const digest = id => createHash('sha256').update('scout-v1:'+id).digest('hex')
const response = (value, status=200) => Response.json(value, {
  status, headers: {'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff'}
})

// A separate key for each consenting install per UTC day makes retries idempotent.
// There is no shared total subject to lost updates from concurrent check-ins.
export async function activity(request, store, now = Date.now()) {
  if (request.method === 'GET') {
    const {blobs} = await store.list()
    const first = date(now - 6*day), today = date(now)
    const active = new Set()
    for (const blob of blobs) {
      const parts = key.exec(blob.key)
      if (parts && parts[1] >= first && parts[1] <= today) active.add(parts[2])
    }
    return response({count:active.size, from:first, through:today})
  }
  if (request.method !== 'POST' && request.method !== 'DELETE') return response({error:'method'},405)
  if (request.headers.get('content-type') !== 'application/json' ||
      request.headers.has('origin') || Number(request.headers.get('content-length')||0)>128)
    return response({error:'invalid request'},400)
  let id
  try {
    const data=await request.json()
    if(Object.keys(data).length===1 && typeof data.id==='string') id=data.id
  } catch {}
  if (!id || !/^[a-f0-9]{64}$/.test(id)) return response({error:'invalid id'},400)
  const suffix = '/'+digest(id)
  if (request.method === 'DELETE') {
    const {blobs}=await store.list()
    await Promise.all(blobs.filter(b=>b.key.endsWith(suffix)).map(b=>store.delete(b.key)))
    return response({removed:true})
  }
  await store.set(date(now)+suffix,'1')
  return response({recorded:true})
}

export async function prune(store, now=Date.now()){
  const {blobs}=await store.list()
  const expired=blobs.filter(b=>key.test(b.key) && b.key.slice(0,10)<date(now-6*day))
  for(let i=0;i<expired.length;i+=20)
    await Promise.all(expired.slice(i,i+20).map(b=>store.delete(b.key)))
}
