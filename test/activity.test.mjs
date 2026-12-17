import assert from 'node:assert/strict'
import test from 'node:test'
import {activity,prune} from '../netlify/activity.mjs'
function fixture(){
  const keys=new Set()
  const store={set:k=>keys.add(k),delete:k=>keys.delete(k),list:()=>({blobs:[...keys].map(key=>({key}))})}
  async function send(method='GET',id,day=1,extra={}){
    const req=new Request('https://example.org/api/activity',{method,headers:{'content-type':'application/json'},
      body:id?JSON.stringify({id,...extra}):undefined})
    return activity(req,store,Date.UTC(2026,0,day))
  }
  const count=async day=>(await (await send('GET',null,day)).json()).count
  return {keys,store,send,count}
}
test('page views never count and check-ins dedupe across days',async()=>{
  const {send,count,keys}=fixture()
  assert.equal(await count(),0)
  assert.equal(keys.size,0)
  const id='a'.repeat(64)
  await Promise.all([send('POST',id),send('POST',id),send('POST','b'.repeat(64))])
  await send('POST',id,2)
  assert.equal(await count(2),2)
  assert.equal(keys.size,3)
  assert.ok([...keys].every(k=>!k.includes(id)))
  assert.equal(await count(8),1)
  assert.equal(await count(9),0)
})
test('opt-out removes only the matching installation',async()=>{
  const {send,count,keys}=fixture()
  await send('POST','a'.repeat(64))
  await send('POST','a'.repeat(64),2)
  await send('POST','c'.repeat(64),2)
  await send('DELETE','a'.repeat(64),2)
  assert.equal(await count(2),1)
  assert.equal(keys.size,1)
})
test('invalid IDs and extra fields do not count',async()=>{
  const {send,count}=fixture()
  assert.equal((await send('POST','bad')).status,400)
  assert.equal((await send('POST','1'.repeat(64),1,{topic:'test'})).status,400)
  assert.equal(await count(),0)
})
test('expiry removes keys after seven UTC dates',async()=>{
  const {send,keys,store}=fixture()
  await send('POST','1'.repeat(64))
  await prune(store,Date.UTC(2026,0,7))
  assert.equal(keys.size,1)
  await prune(store,Date.UTC(2026,0,8))
  assert.equal(keys.size,0)
})
test('only aggregated approved skills, deduped, editable and removable', async()=>{
  const {send,keys}=fixture()
  const a='a'.repeat(64), b='b'.repeat(64)
  const view=async(d=1)=>(await send('GET',null,d)).json()
  const summary=async(d=1)=>(await view(d)).skills.map(s=>[s.id,s.count])
  await send('POST',a)
  assert.deepEqual(await summary(),[])
  await send('POST',a,1,{skills:['agents','automation']})
  await send('POST',b,1,{skills:['agents']})
  await send('POST',a,1,{skills:['automation','agents']})
  assert.deepEqual(await summary(),[['agents',2],['automation',1]])
  const publicData=await view()
  assert.equal(publicData.count,2)
  assert.deepEqual(Object.keys(publicData).sort(),['count','from','skills','through'])
  assert.ok([...keys].every(k=>!JSON.stringify(publicData).includes(k.split('/')[1])))
  await send('POST',a,2,{skills:['writing']})
  assert.deepEqual(await summary(2),[['agents',1],['writing',1]])
  await send('POST',a,2,{skills:[]})
  assert.deepEqual(await summary(2),[['agents',1]])
  assert.equal((await view(2)).count,2)
  await send('DELETE',b,2)
  assert.deepEqual(await summary(2),[])
  assert.equal((await view(2)).count,1)
})
test('no arbitrary strings, hidden fields, repeats or oversized lists',async()=>{
  const {send,count}=fixture()
  const id='a'.repeat(64)
  for(const skills of ['writing',null,{},[2],['my company'],['constructor'],['web','web'],['data','sales','web','mobile']])
    assert.equal((await send('POST',id,1,{skills})).status,400)
  assert.equal((await send('DELETE',id,1,{skills:[]})).status,400)
  assert.equal(await count(),0)
})
test('skill entries expire even if an installation disappears',async()=>{
  const {send,keys,store,count}=fixture()
  await send('POST','b'.repeat(64),1,{skills:['audio']})
  assert.equal(await count(7),1)
  assert.equal(await count(8),0)
  await prune(store,Date.UTC(2026,0,8))
  assert.equal(keys.size,0)
})
