import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import test from 'node:test'

const read = name=>readFileSync(new URL('../docs/'+name,import.meta.url),'utf8')
const source = read('scout.js')
const catalog = JSON.parse(read('categories.json'))
const guide = JSON.parse(read('invite.json'))
const fragment = source.slice(source.indexOf('const trials ='),source.indexOf('const pitch ='))
const {trials,parseInvitation,invitationPrompts} = runInNewContext(fragment+';({trials,parseInvitation,invitationPrompts})',{localize:(_,en)=>en})

test('the public machine guide and website agree about each invitation shape and experiment',()=>{
  assert.deepEqual(Object.keys(trials),Object.keys(guide.trials))
  assert.equal(guide.requires_install_to_check,false)
  assert.equal(guide.requires_account_to_check,false)
  assert.deepEqual(guide.automatic_actions,[])
  assert.equal(guide.languages.he,'https://bizcupid.com/he/')
  assert.ok(read('llms.txt').includes('https://bizcupid.com/invite.json'))
  assert.ok(parseInvitation(new URL(guide.example).hash,catalog))
  for (const code of Object.keys(catalog)) {
    for (const trial of ['',...Object.keys(trials)]){
      const suffix=trial?'-'+trial:''
      const a=parseInvitation('#need-'+code+suffix,catalog)
      assert.deepEqual({...a},{need:code,trial})
      const b=parseInvitation('#pair-agents-'+code+suffix,catalog)
      assert.deepEqual({...b},{offer:'agents',need:code,trial})
      const c=parseInvitation('#card-999999999'+suffix,catalog)
      assert.deepEqual({...c},{id:999999999,trial})
    }
  }
})
test('only canonical invitation fields reach the guest flow',()=>{
  for(const bad of ['#need-','#{hidden}','#need-unknown','#need-constructor','#pair-agents-secret','#card-0',
    '#card-007-demo','#card-1000000000','#card-1/','%23card-2','#card-1?name=a','#need-sales-buyer#x',
    '#need-data-unknown','#pair-agents-sales-buyer-more','#pair-agents-sales-prototype-demo','#card-9-prototype%20']) {
    assert.equal(parseInvitation(bad,catalog),null,bad)
  }
  assert.equal(parseInvitation('#need-sales',null),null)
})
test('guest, team and install prompts have distinct actions and audiences',()=>{
  for (const he of [false,true]){
    const card='https://github.com/mastas3/opportunity-scout/issues/1'
    const {fit,plan,watch}=invitationPrompts(he,'example offer','example trial',card)
    for(const draft of [fit,plan,watch]){
      assert.ok(draft.includes('example offer') && draft.includes('example trial'))
      assert.ok(!draft.includes('discover --network'))
    }
    assert.ok(fit.includes(card) && fit.includes('30'))
    assert.match(fit,he?/עצור וספר לי/:/tell me and stop/)
    assert.match(fit,he?/אל תשלח/:/Do not send/)
    assert.match(plan,he?/בנפרד/:/independently agreed/)
    assert.match(plan,he?/לעצירה|עוצרים/:/stop rule/)
    assert.match(watch,he?/אישור נפרד/:/separately/)
    assert.ok(!plan.includes(card) && !watch.includes(card))
    assert.ok(!invitationPrompts(he,'sales','','').fit.includes('github.com'))
  }
})
test('all entry points have a private guest path, a separate brief and a portable button',()=>{
  for(const page of ['index.html','en/index.html','he/index.html']){
    const html=read(page)
    for(const id of ['pitch','trial','fit','watchPrompt','plan','copy-fit','copy-plan','copy-watchPrompt','copy-badge','badge','invite-note'])
      assert.equal(html.split('id="'+id+'"').length,2,id)
    assert.ok(html.indexOf('id="pitch"')<html.indexOf('id="start"'))
    assert.ok(html.includes('invitation.css?v=1'))
    assert.ok(html.includes('fit.svg'))
    assert.match(html,/<a class="own-invite" href="#invite" data-link="link[a-p]{12}">/)
  }
  assert.doesNotMatch(read('fit.svg'),/script|href=|url\(/i)
})
