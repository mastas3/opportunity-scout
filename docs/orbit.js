// The chart has a fixed drawing budget. No issue text, account identifiers,
// per-member objects, physics simulation or animation loop reach the SVG.
;(() => {
  const sky = document.getElementById('sky')
  const status = document.getElementById('map-state')
  const rtl = document.documentElement.lang === 'he'
  const local = (a,b) => rtl ? b : a
  const fmt = new Intl.NumberFormat(rtl ? 'he-IL' : 'en-US')
  const ns = 'http://www.w3.org/2000/svg'
  const ink = '#103d46'
  const colors = ['#8ce2c7','#ffb175']
  function put(parent, tag, attrs, value) {
    const node = document.createElementNS(ns,tag)
    for (const [key,val] of Object.entries(attrs)) node.setAttribute(key,String(val))
    if (value !== undefined) node.textContent = value
    parent.append(node)
    return node
  }
  const svg = put(sky,'svg',{viewBox:'0 0 800 478',fill:'none','text-anchor':'middle',direction:'ltr'})
  const defs = put(svg,'defs',{})
  const gradient = put(defs,'radialGradient',{id:'world-light',cx:'.32',cy:'.22',r:'.8'})
  put(gradient,'stop',{offset:0,'stop-color':'#318f8b'})
  put(gradient,'stop',{offset:.65,'stop-color':'#115765'})
  put(gradient,'stop',{offset:1,'stop-color':'#092935'})
  put(svg,'circle',{cx:400,cy:239,r:184,fill:'url(#world-light)',stroke:'#8ed7c6','stroke-width':2})
  const globe = put(svg,'g',{stroke:'#86c6bb','stroke-width':1,opacity:.46})
  const center = {cx:400,cy:239}
  for (const radius of [70,130,184]) {
    put(globe,'ellipse',{...center,rx:radius,ry:184,transform:'rotate(-23 400 239)'})
    put(globe,'ellipse',{...center,rx:184,ry:radius*.57,transform:'rotate(-23 400 239)'})
  }
  for (const angle of [-16,21]) {
    put(globe,'ellipse',{...center,rx:377,ry:132,transform:'rotate('+angle+' 400 239)'})
  }
  put(globe,'circle',{...center,r:215,'stroke-dasharray':'2 10','stroke-width':6})
  put(globe,'circle',{...center,r:200,'stroke-dasharray':'2 4'})
  // Thin instrument markings are decorative. Only the capsules represent data.
  put(svg,'path',{d:'M385 25h30M400 10v30M385 453h30M400 438v30',stroke:'#bce7cc','stroke-width':2})
  put(svg,'ellipse',{...center,rx:379,ry:132,transform:'rotate(-16 400 239)',stroke:'#fabe7d','stroke-width':3,'stroke-dasharray':'58 1652',class:'orbit-trail'})
  const paths = put(svg,'g',{})
  const core = put(svg,'g',{})
  put(core,'circle',{...center,r:107,fill:ink,stroke:'#79b6a3','stroke-width':1})
  put(core,'circle',{...center,r:96,fill:'#f8edcf'})
  const total = put(core,'text',{x:400,y:256,fill:ink,'font-weight':700,class:'orbit-number'},'·')
  put(core,'text',{x:400,y:295,fill:ink,'font-size':25,'font-weight':700},local('active','פעילים'))
  const nodes = put(svg,'g',{})
  let last = ''
  const layout = (group) => Array.from(group, ([key, ids]) => [key,ids.size])
    .sort((a,b)=> b[1] - a[1] || a[0].localeCompare(b[0])).slice(0,3)
  function draw(catalog, offers, needs, n, partial) {
    const rows = [layout(offers),layout(needs)]
    const key = JSON.stringify([rows,n,partial])
    if (last === key) return
    last = key
    nodes.replaceChildren()
    paths.replaceChildren()
    total.textContent = n === null ? '–' : fmt.format(n)+(partial?'+':'')
    total.setAttribute('font-size',Math.min(92,214/Math.max(1,total.textContent.length)))
    status.hidden = n !== null && !!n && !partial && offers.size <= 3 && needs.size <= 3
    status.textContent = n === null ? local('Network unavailable','נתוני הרשת לא זמינים') :
      partial ? local('Partial results','תוצאות חלקיות') :
      !n ? local('No active cards','אין כרטיסים פעילים') :
      local('Most common skills','התחומים המובילים')
    rows.forEach((side,i) => {
      const sign = (i === 0) !== rtl ? -1 : 1
      const color = colors[i]
      const x = 400 + sign*243
      side.forEach(([category,size],j) => {
        const y = side.length === 1 ? (i ? 337 : 141) :
          (side.length === 2 ? [118,360] : [87,239,391])[j]
        const fromX = 400 + sign*(y===239?104:83)
        const fromY = 239 + Math.sign(y-239)*63
        const d = 'M'+x+' '+y+' Q'+(400+sign*102)+' '+(y===239?185:y)+' '+fromX+' '+fromY
        put(paths,'path',{d,stroke:color,'stroke-width':4,'stroke-linecap':'round'})
        put(paths,'path',{d,stroke:'#fff9dd','stroke-width':4,'stroke-dasharray':'8 44',class:'pulse'})
        put(nodes,'circle',{cx:fromX,cy:fromY,r:8,fill:color,stroke:ink,'stroke-width':3})
        const group = put(nodes,'a',{transform:'translate('+x+' '+y+')',href:'#public-board',class:'skill-orbit'})
        if (Object.hasOwn(catalog,category) && /^[a-z]{1,24}$/.test(category))
          group.setAttribute('data-link',(i?'lneed':'loffer')+category)
        group.addEventListener('click',event => {
          event.preventDefault()
          const panel = document.getElementById('public-board')
          const target = document.getElementById((i?'want-':'offer-')+category)
          if (!target || !panel) return
          panel.open = true
          target.focus({preventScroll:true})
          target.scrollIntoView({block:'center'})
        })
        put(group,'rect',{x:-135,y:-51,width:270,height:102,rx:18,fill:ink,stroke:color,'stroke-width':2})
        const name = catalog[category][rtl?1:0]
        group.setAttribute('aria-label',(i?local('Looking for ','מחפשים '):local('Offering ','מציעים '))+name+' · '+fmt.format(size))
        const label = put(group,'text',{x:0,y:-9,fill:'#fff9de','font-size':28,
          'font-weight':650,direction:rtl?'rtl':'ltr'},name)
        if (label.getComputedTextLength() > 240) {
          label.setAttribute('textLength','240')
          label.setAttribute('lengthAdjust','spacingAndGlyphs')
        }
        put(group,'text',{x:0,y:33,fill:color,'font-size':36,'font-weight':750},fmt.format(size))
      })
    })
  }
  window.drawOrbit = draw
})()
