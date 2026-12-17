import {getStore} from '@netlify/blobs'
import {activity} from '../activity.mjs'
export default async function(request) {
  let result
  try {
    result = await activity(request,getStore({name:new URL(request.url).hostname.includes('--whoneedsthis.netlify.app')?'scout-preview':'scout-activity-v1',consistency:'strong'}))
  } catch {
    result = Response.json({error:'unavailable'},{status:503,headers:{'Cache-Control':'no-store'}})
  }
  if(request.method==='GET') result.headers.set('Access-Control-Allow-Origin','https://mastas3.github.io')
  return result
}
export const config={path:'/api/activity',rateLimit:{windowLimit:60,windowSize:60,aggregateBy:['ip','domain']}}
