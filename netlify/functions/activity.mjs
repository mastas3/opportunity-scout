import {getStore} from '@netlify/blobs'
import {activity} from '../activity.mjs'
export default async function(request) {
  try {
    return await activity(request,getStore({name:'scout-activity-v1',consistency:'strong'}))
  } catch {
    return Response.json({error:'unavailable'},{status:503,headers:{'Cache-Control':'no-store'}})
  }
}
export const config={path:'/api/activity',rateLimit:{windowLimit:60,windowSize:60,aggregateBy:['ip','domain']}}
