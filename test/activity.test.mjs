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
