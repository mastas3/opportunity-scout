import {getStore} from '@netlify/blobs'
import {prune} from '../activity.mjs'
export default async function(){
  await prune(getStore({name:'scout-activity-v1',consistency:'strong'}))
}
export const config={schedule:'17 0 * * *'}
