// A public challenge contains only a 32-bit shuffle seed.
export function deal(seed, size) {
  if (size < 3) throw new RangeError('Three different projects required')
  let n = seed >>> 0
  function shuffle(a) {
    for (let i = a.length - 1; i; i--) {
      n = (Math.imul(1664525,n) + 1013904223) >>> 0
      const j = Math.floor((n / 4294967296) * (i + 1))
      const tmp = a[i]
      a[i] = a[j]
      a[j] = tmp
    }
    return a
  }
  return shuffle(Array.from({length:size},(_,i)=>i)).slice(0,3)
    .map(id=>({id, order:shuffle([3,4,5])}))
}
export function game(seed,size) {
  const cards=deal(seed,size)
  const scores=[]
  let clue=false, choice=null, index=0
  return {
    get current(){return cards[index]},
    get number(){return index+1},
    get choice(){return choice},
    get clue(){return clue},
    get total(){return scores.reduce((a,b)=>a+b,0)},
    get marks(){return scores.slice()},
    reveal(){
      if(choice!==null || clue)return false
      clue=true
      return true
    },
    play(slot){
      if(choice!==null || !Number.isInteger(slot) || slot<0 || slot>2)return false
      choice=cards[index].order[slot]
      scores.push(choice===5 ? (clue?1:2) : 0)
      return true
    },
    next(){
      if(choice===null || index===2)return false
      index++
      clue=false
      choice=null
      return true
    }
  }
}
