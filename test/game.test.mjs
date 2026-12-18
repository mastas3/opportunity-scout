import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync} from 'node:fs'
import {cases} from '../docs/play/cases.js'
import {deal,game} from '../docs/play/deal.js'

test('every challenge has three distinct playable projects in either language',()=>{
  const used=new Set()
  for(let seed=0;seed<300;seed++){
    const cards=deal(seed,cases.length)
    assert.deepEqual(cards,deal(seed,cases.length))
    assert.equal(new Set(cards.map(c=>c.id)).size,3)
    for(const {id,order} of cards){
      used.add(id)
      assert.deepEqual(order.slice().sort(),[3,4,5])
    }
  }
  assert.equal(used.size,cases.length)
  for(const item of cases){
    assert.ok(existsSync(new URL('../docs/more/'+item.art+'.webp',import.meta.url)))
    for(const lang of ['he','en']){
      assert.equal(item[lang].length,6)
      for(const step of item[lang].slice(3)){
        assert.equal(step.length,3)
        assert.ok(step.every(s=>s.length>1))
      }
    }
  }
})

test('a clue costs one possible point. Only the first tap counts.',()=>{
  const g=game(17,cases.length)
  assert.equal(g.next(),false)
  assert.equal(g.play(4),false)
  assert.equal(g.play(g.current.order.indexOf(5)),true)
  assert.equal(g.reveal(),false)
  assert.equal(g.play(2),false)
  assert.equal(g.total,2)
  assert.equal(g.next(),true)
  assert.equal(g.reveal(),true)
  assert.equal(g.reveal(),false)
  g.play(g.current.order.indexOf(5))
  assert.equal(g.total,3)
  g.next()
  assert.equal(g.clue,false)
  g.play(g.current.order.indexOf(3))
  assert.deepEqual(g.marks,[2,1,0])
  assert.equal(g.next(),false)
  assert.equal(g.total,3)
})
